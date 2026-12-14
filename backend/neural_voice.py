"""In-memory synthesis with the pinned Voice Lab models."""
import ctypes as c
import io
import json
import re
import wave
from functools import lru_cache
from threading import Lock

import numpy as np
import onnxruntime as ort
from local_voice import engine, _lock
from setup_voice_lab import ROOT

VOICES = {"af_heart":"en", "am_michael":"en", "hf_alpha":"hi", "hm_omega":"hi", "mms":"mr"}
_inference = Lock()

def phonemes(language, text):
    lib, _, _, _ = engine()
    if lib.espeak_SetVoiceByName(language.encode()):
        raise RuntimeError(language)
    lib.espeak_TextToPhonemes.restype = c.c_char_p
    pieces = []
    for part in re.split(r"([,.?!।])",text):
        if not part.strip():
            continue
        if part in ",.?!।":
            pieces.append("." if part=="।" else part)
            continue
        data = c.c_char_p(part.strip().encode())
        while data.value:
            part_ipa = lib.espeak_TextToPhonemes(c.byref(data),1,2)
            if not part_ipa:
                break
            pieces.append(" "+part_ipa.decode())
    ipa = "".join(pieces).strip().replace("ɬ","l").replace("ʲ","j").replace("ɚ","əɹ").replace("͡","").replace("\u200d","")

    # Kokoro has one token for the voiced J affricate. Keep other words intact.
    if language == "en-us":
        ipa = ipa.replace("dʒˈɑːvə", "ʤˈɑvə")
    return ipa


def load(path):
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=6
    opts.add_session_config_entry("session.intra_op.allow_spinning","0")
    return ort.InferenceSession(str(path/"model_quantized.onnx"),opts,providers=["CPUExecutionProvider"])



@lru_cache(maxsize=2)
def resources(group):
    directory = ROOT/group
    if group == "kokoro":
        vocab = json.loads((directory/"tokenizer.json").read_text(encoding="utf8"))["model"]["vocab"]
    else:
        vocab = json.loads((directory/"vocab.json").read_text(encoding="utf8"))
    return load(directory), vocab


def render(voice, text, pace):
    if not re.search(r"\w",text):
        return 24000, np.zeros(2400, dtype=np.float32)
    if voice=="mms":
        model,vocab=resources("mar")
        chars=[vocab[x] for x in text if x in vocab]
        ids=np.zeros((1,2*len(chars)+1),np.int64)
        ids[0,1::2]=chars
        return 16000,model.run(None,dict(input_ids=ids,attention_mask=np.ones_like(ids)))[0].flatten()
    model,vocab=resources("kokoro")
    with _lock:
        ipa=phonemes("en-us" if VOICES[voice]=="en" else "hi",text)
    tokens=[vocab[x] for x in ipa if x in vocab]
    style=np.fromfile(ROOT/"kokoro"/(voice+".bin"),np.float32).reshape(-1,256)
    speed={"Slow":0.8,"Medium":1.0,"Fast":1.22}[pace]
    segments=[]
    for offset in range(0,len(tokens),480):
        part=tokens[offset:offset+480]
        inputs=dict(input_ids=np.array([[0,*part,0]],np.int64),
                    style=style[[len(part)]],speed=np.array([speed],np.float32))
        segments.append(model.run(None,inputs)[0].flatten())
    return 24000, np.concatenate(segments) if segments else np.zeros(2400)


def compact_pauses(samples, rate=24000):
    """Keep speech edges intact. Shorten only sustained near-silence in generated audio."""
    frame = rate // 100
    n = len(samples) // frame
    if n < 20:
        return samples
    peaks = np.max(np.abs(samples[:n*frame].reshape(n, frame)), axis=1)
    edges = np.flatnonzero(np.diff(np.r_[False, peaks < .001, False].astype(np.int8)))
    pieces, cursor = [], 0
    for start, end in edges.reshape(-1, 2):
        if end - start < 20:
            continue
        # Leave 70 ms on each side of every internal pause.
        pieces.append(samples[cursor:(start+7)*frame])
        cursor = (end-7)*frame
    return np.concatenate([*pieces, samples[cursor:]]) if pieces else samples


def synthesize_neural(body):
    # Keep Latin technical terms audible within Marathi sentences.
    parts=re.split(r"([A-Za-z][A-Za-z0-9.+#_-]*(?: +[A-Za-z][A-Za-z0-9.+#_-]*)*)",body.text) if body.voice=="mms" else [body.text]
    audio=[]
    with _inference:
        for i,part in enumerate(parts):
            if not part.strip():
                continue
            voice="af_heart" if i%2 else body.voice
            rate,x=render(voice,part,body.pace)
            if rate!=24000:
                x=np.interp(np.arange(0,len(x),rate/24000),np.arange(len(x)),x)
            if not np.isfinite(x).all():
                raise ValueError("Invalid waveform")
            normalized = np.clip(x*0.09/max(0.001,np.sqrt(np.mean(x*x))),-.96,.96)
            audio.append(compact_pauses(normalized) if body.language == "en" else normalized)
    buffer=io.BytesIO()
    with wave.open(buffer,"wb") as dest:
        dest.setparams((1,2,24000,0,"NONE",""))
        dest.writeframes((np.concatenate(audio)*32767).astype("<i2").tobytes())
    return buffer.getvalue()
