"""Local transcription of bounded mono PCM. No recordings are saved."""
import json
import re
from functools import lru_cache
from typing import Literal
from pathlib import Path
from threading import Lock

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

router = APIRouter()
MODEL_PATH = Path(__file__).parent / "models" / "faster-whisper-small.en"
LEGACY_PATH = MODEL_PATH.parent / "vosk-model-small-en-in-0.4"
RATE = 16000
LIMIT = RATE * 2 * 30
_lock = Lock()
_model = None
_load_lock = Lock()


MULTILINGUAL = MODEL_PATH.parent / "faster-whisper-small"
_multilingual = None


def load_recognizer(language="en"):
    if language != "en":
        from faster_whisper import WhisperModel
        return WhisperModel(str(MULTILINGUAL), device="cpu", compute_type="int8",
                            cpu_threads=4, local_files_only=True)
    if (MODEL_PATH / "model.bin").is_file():
        from faster_whisper import WhisperModel
        model = WhisperModel(str(MODEL_PATH), device="cpu", compute_type="int8",
                             cpu_threads=4, local_files_only=True)
        return lambda audio: whisper_text(model, audio)
    import vosk
    vosk.SetLogLevel(-1)
    model = vosk.Model(str(LEGACY_PATH))
    return lambda audio: legacy_text(model, audio)


def transcript_loop(text):
    words = re.findall(r"\w+", text.casefold())
    for size in range(1, min(12, len(words) // 4) + 1):
        for start in range(len(words) - 4 * size + 1):
            if words[start:start + size] * 4 == words[start:start + 4 * size]:
                return True
    return False


def whisper_text(model, audio, language="en"):
    import numpy as np
    samples = np.frombuffer(audio, dtype="<i2").astype(np.float32) / 32768
    # Avoid priming short utterances with a list of unrelated technology names.
    def decode(beam):
        segments, _ = model.transcribe(
            samples, language=language, beam_size=beam, temperature=0,
            condition_on_previous_text=False, vad_filter=True,
            vad_parameters={"threshold": 0.35, "speech_pad_ms": 400, "min_silence_duration_ms": 800},
        )
        return " ".join(s.text.strip() for s in segments if s.text.strip())

    text = decode(1 if language == "en" else 3)
    if language == "en" and transcript_loop(text):
        text = decode(3)
    return text


def legacy_text(model, audio):
    import vosk
    decoder = vosk.KaldiRecognizer(model, RATE)
    parts = []
    for offset in range(0, len(audio), 8000):
        if decoder.AcceptWaveform(audio[offset:offset+8000]):
            parts.append(json.loads(decoder.Result())["text"])
    parts.append(json.loads(decoder.FinalResult())["text"])
    return " ".join(filter(None, parts))


def english_recognizer():
    global _model
    with _load_lock:
        if _model is None:
            _model = load_recognizer()
        return _model


@router.post("/api/transcribe/prepare", status_code=204)
def prepare_recognizer():
    try:
        english_recognizer()
    except Exception:
        raise HTTPException(503, "Local speech unavailable.") from None


def transcribe(audio, language="en"):
    global _model, _multilingual
    if not _lock.acquire(blocking=False):
        raise HTTPException(429, "Transcription busy. Try again shortly.")
    try:
        if language != "en":
            if _multilingual is None:
                _multilingual = load_recognizer(language)
            return whisper_text(_multilingual, audio, language)
        text = english_recognizer()(audio)
        if transcript_loop(text):
            raise HTTPException(422, "Repeated speech detected. Nothing sent. Please ask again.")
        return text
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "Local speech unavailable. Check the speech model installation.") from None
    finally:
        _lock.release()



@router.post("/api/transcribe")
async def recognize(request: Request, language: Literal["en","hi","mr"]="en"):
    if request.headers.get("content-type") != "application/octet-stream":
        raise HTTPException(415, "Expected mono 16 kHz PCM.")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > LIMIT:
            raise HTTPException(413, "Recording exceeds 30 seconds.")
        data.extend(chunk)
    if not data or len(data) % 2:
        raise HTTPException(422, "Invalid audio length.")
    return {"text": await run_in_threadpool(transcribe, bytes(data), language)}


def detected_end(data):
    import numpy as np
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    samples = np.frombuffer(data, dtype="<i2").astype(np.float32) / 32768
    spans = get_speech_timestamps(samples, VadOptions(threshold=.45, min_speech_duration_ms=96,
                                 min_silence_duration_ms=128, speech_pad_ms=0))
    return (int(spans[-1]["end"])+319)//320 if spans else 0


@router.post("/api/speech/activity")
async def activity(request: Request):
    audio = bytearray()
    async for block in request.stream():
        if len(audio)+len(block) > 90*640:
            raise HTTPException(413, "Speech window too long.")
        audio.extend(block)
    if not audio or len(audio)%640:
        raise HTTPException(422, "Expected whole 20 ms frames.")
    return {"end":await run_in_threadpool(detected_end, bytes(audio))}


@lru_cache(maxsize=1)
def wake_model():
    import vosk
    vosk.SetLogLevel(-1)
    return vosk.Model(str(LEGACY_PATH))


def wake_command(audio):
    import vosk
    phrases = ["athena", "hey athena", "turn off athena", "athena turn off", "[unk]"]
    decoder = vosk.KaldiRecognizer(wake_model(), RATE, json.dumps(phrases))
    decoder.SetWords(True)
    decoder.AcceptWaveform(audio)
    result = json.loads(decoder.FinalResult())
    text = result.get("text", "")
    if text in phrases[2:4]:
        return "off"
    if text in phrases[:2] and result.get("result", [{}])[-1].get("conf", 0) >= .85:
        return "wake"
    return ""


@router.post("/api/speech/wake")
async def wake(request: Request):
    audio = bytearray()
    async for block in request.stream():
        if len(audio)+len(block) > 160*640:
            raise HTTPException(413, "Wake phrase too long.")
        audio.extend(block)
    if len(audio)%640:
        raise HTTPException(422, "Expected whole 20 ms frames.")
    try:
        if not audio:
            await run_in_threadpool(wake_model)
            return {"command": ""}
        return {"command": await run_in_threadpool(wake_command, bytes(audio))}
    except Exception:
        raise HTTPException(503, "Local wake model unavailable.") from None
