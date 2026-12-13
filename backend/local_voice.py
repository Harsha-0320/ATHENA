"""Offline eSpeak NG synthesis. Return WAV bytes, never play server audio."""
import ctypes as c
import io
import wave
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Literal

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field

router = APIRouter()
_lock = Lock()


class Speech(BaseModel):
    language: Literal["en", "hi", "mr"]
    voice: str | None = None
    text: str = Field(min_length=1, max_length=16000)
    pace: Literal["Slow", "Medium", "Fast"] = "Medium"


@lru_cache(maxsize=1)
def engine():
    import espeakng_loader as loader
    lib = loader.load_library()
    rate = lib.espeak_Initialize(2, 0, str(Path(loader.get_data_path()).parent).encode(), 0x8000)
    if rate <= 0:
        raise RuntimeError("Speech initialization failed")
    pcm = bytearray()

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
    def capture(samples, size, events):
        if samples and size:
            pcm.extend(c.string_at(samples, size*2))
        return 0

    lib.espeak_SetSynthCallback(capture)
    return lib, rate, pcm, capture


def synthesize(body):
    # The native engine shares a voice and callback across requests.
    with _lock:
        lib, rate, pcm, callback = engine()
        if lib.espeak_SetVoiceByName(body.language.encode()):
            raise RuntimeError("Voice unavailable")
        lib.espeak_SetParameter(1, {"Slow":110, "Medium":155, "Fast":195}[body.pace], 0)
        data = body.text.replace("\x00", " ").encode()
        try:
            if lib.espeak_Synth(data, c.c_size_t(len(data)+1), 0, 1, 0, 1, None, None) or not pcm:
                raise RuntimeError("No audio")
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as output:
                output.setparams((1, 2, rate, 0, "NONE", ""))
                output.writeframes(pcm)
            return buffer.getvalue()
        finally:
            pcm.clear()


@router.post("/api/speech")
def speech(body: Speech):
    from neural_voice import VOICES, synthesize_neural
    if body.voice and VOICES.get(body.voice) != body.language:
        raise HTTPException(422, "Unknown voice for this language.")
    if body.language == "en" and not body.voice:
        raise HTTPException(422, "Select an English voice.")
    if body.voice and len(body.text)>500:
        raise HTTPException(413, "Split long voice requests into smaller passages.")
    try:
        audio = synthesize_neural(body) if body.voice else synthesize(body)
        return Response(audio, media_type="audio/wav", headers={"Cache-Control":"no-store"})
    except Exception:
        raise HTTPException(503, "Local voice unavailable.") from None

@router.post("/api/speech/prepare", status_code=204)
def prepare_english():
    """Load the shared English model without generating or playing speech."""
    from neural_voice import resources, _inference
    try:
        with _inference:
            resources("kokoro")
    except Exception:
        raise HTTPException(503, "Local voice unavailable.") from None
