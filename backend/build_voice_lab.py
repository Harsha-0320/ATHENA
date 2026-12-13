"""Generate fixed comparison clips without playing audio or touching chat."""
import ctypes as c
import io
import json
import re
import time
import wave
import numpy as np
import onnxruntime as ort
from local_voice import engine, Speech, synthesize
from setup_voice_lab import ROOT

OUT = ROOT.parents[2]/"frontend"/"public"/"voice-lab"
OUT.mkdir(exist_ok=True,parents=True)
LINES = {
    "en": "Hello, Harsha. Today we will learn Java Spring Boot with a simple example.",
    "hi": "नमस्ते हर्ष। आज हम एक आसान उदाहरण से जावा स्प्रिंग बूट सीखेंगे।",
    "mr": "नमस्कार हर्ष. आज आपण एका सोप्या उदाहरणातून जावा स्प्रिंग बूट शिकूया.",
}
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
    return "".join(pieces).strip().replace("ɬ","l").replace("ʲ","j").replace("ɚ","əɹ").replace("͡","").replace("\u200d","")

def load(path):
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=4
    return ort.InferenceSession(str(path/"model_quantized.onnx"),opts,providers=["CPUExecutionProvider"])


def generate():
    results=[]
    for group,lang,names in [
        ("kokoro","en",["af_heart","am_michael"]),
        ("kokoro","hi",["hf_alpha","hm_omega"]),
        ("mar","mr",["mms"]),
        ("espeak","hi",["espeak-hi"]),
        ("espeak","mr",["espeak-mr"])
    ]:
        d=ROOT/group
        if group!="espeak":
            model=load(d)
        for name in names:
            start=time.perf_counter()
            phrase=LINES[lang]
            if group=="kokoro":
                vocab=json.loads((d/"tokenizer.json").read_text(encoding="utf8"))["model"]["vocab"]
                ipa=phonemes("en-us" if lang=="en" else "hi",phrase)
                print(ascii(ipa),ascii(set(ipa)-vocab.keys()),flush=True)
                tokens=[vocab[x] for x in ipa if x in vocab]
                style=np.fromfile(d/(name+".bin"),np.float32).reshape(-1,256)
                inputs=dict(input_ids=np.array([[0,*tokens,0]],np.int64),
                            style=style[[len(tokens)]],speed=np.ones(1,np.float32))
                rate=24000
            elif group=="mar":
                vocab=json.loads((d/"vocab.json").read_text(encoding="utf8"))
                chars=[vocab[x] for x in phrase if x in vocab]
                ids=np.zeros((1,2*len(chars)+1),np.int64)
                ids[0,1::2]=chars
                inputs=dict(input_ids=ids,attention_mask=np.ones_like(ids))
                rate=16000
            else:
                with wave.open(io.BytesIO(synthesize(Speech(text=phrase,language=lang))),"rb") as src:
                    rate=src.getframerate()
                    audio=np.frombuffer(src.readframes(src.getnframes()),'<i2').astype(np.float32)/32768
            if group!="espeak":
                audio=model.run(None,inputs)[0].flatten()
            elapsed=time.perf_counter()-start
            assert np.isfinite(audio).all() and np.max(abs(audio))>0.001
            duration=len(audio)/rate
            assert 1<duration<30
            normalized=np.clip(audio*0.09/np.sqrt(np.mean(audio**2)),-0.96,0.96)
            with wave.open(str(OUT/(name+".wav")),"wb") as dest:
                dest.setparams((1,2,rate,0,"NONE",""))
                dest.writeframes((normalized*32767).astype("<i2").tobytes())
            print(name,round(duration,2),round(elapsed,2),flush=True)
            results.append(dict(id=name,lang=lang,text=phrase,duration=round(duration,2),seconds=round(elapsed,2)))
        if group!="espeak":
            del model
    (OUT/"clips.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    generate()
