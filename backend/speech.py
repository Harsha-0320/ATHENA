"""Local transcription of bounded mono PCM. No recordings are saved."""
import json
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


def whisper_text(model, audio, language="en"):
    import numpy as np
    samples = np.frombuffer(audio, dtype="<i2").astype(np.float32) / 32768
    segments, _ = model.transcribe(
        samples, language=language, beam_size=3, temperature=0,
        hotwords="Spring Boot, ZIP, Maven, Gradle, Java, Python, MySQL, React, FastAPI, Git" if language=="en" else None,
        condition_on_previous_text=False, vad_filter=True,
        vad_parameters={"threshold": 0.35, "speech_pad_ms": 400, "min_silence_duration_ms": 800},
    )
    return " ".join(s.text.strip() for s in segments if s.text.strip())


def legacy_text(model, audio):
    import vosk
    decoder = vosk.KaldiRecognizer(model, RATE)
    parts = []
    for offset in range(0, len(audio), 8000):
        if decoder.AcceptWaveform(audio[offset:offset+8000]):
            parts.append(json.loads(decoder.Result())["text"])
    parts.append(json.loads(decoder.FinalResult())["text"])
    return " ".join(filter(None, parts))


def transcribe(audio, language="en"):
    global _model, _multilingual
    if not _lock.acquire(blocking=False):
        raise HTTPException(429, "Transcription busy. Try again shortly.")
    try:
        if language != "en":
            if _multilingual is None:
                _multilingual = load_recognizer(language)
            return whisper_text(_multilingual, audio, language)
        if _model is None:
            _model = load_recognizer()
        return _model(audio)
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
