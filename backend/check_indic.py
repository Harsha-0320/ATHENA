"""Silent Hindi and Marathi speech smoke test. Requires espeakng-loader."""
import ctypes as c
from pathlib import Path
import numpy as np
import espeakng_loader as loader

lib = loader.load_library()
rate = lib.espeak_Initialize(2, 0, str(Path(loader.get_data_path()).parent).encode(), 0x8000)
assert rate > 0
pcm = bytearray()


@c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
def capture(samples, size, events):
    if samples and size:
        pcm.extend(c.string_at(samples, size*2))
    return 0


lib.espeak_SetSynthCallback(capture)
lib.espeak_SetParameter(1, 135, 0)
for lang, phrase in [('hi','भारत की राजधानी क्या है?'), ('mr','महाराष्ट्राची राजधानी कोणती आहे?')]:
    pcm.clear()
    status = lib.espeak_SetVoiceByName(lang.encode())
    print(lang, 'voice', status)
    if status:
        continue
    data = phrase.encode()
    assert lib.espeak_Synth(data, c.c_size_t(len(data)+1), 0, 1, 0, 1, None, None) == 0
    print(len(pcm))
    samples = np.frombuffer(bytes(pcm),dtype='<i2')
    audio = np.interp(np.arange(0,len(samples),rate/16000), np.arange(len(samples)), samples).astype('<i2').tobytes()
    from speech import transcribe
    print(lang, ascii(transcribe(audio, lang)))
lib.espeak_Terminate()
