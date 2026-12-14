import unittest
import numpy as np
from unittest.mock import patch
from neural_voice import compact_pauses
import speech


class SpeechTiming(unittest.TestCase):
    def test_silence_only(self):
        words = np.linspace(.01, .8, 2400)
        x = np.r_[words, np.zeros(12000), words, np.zeros(2400), words]
        output = compact_pauses(x)
        np.testing.assert_array_equal(output, np.r_[words, np.zeros(3360), words, np.zeros(2400), words])

    def test_preload_shared(self):
        with patch.object(speech, "_model", None), patch.object(speech,"load_recognizer") as load:
            load.return_value.return_value = "sample"
            speech.prepare_recognizer()
            self.assertEqual(speech.transcribe(b"test"), "sample")
            load.assert_called_once()

    def test_speech_detection(self):
        import wave
        from pathlib import Path
        with wave.open(str(Path(__file__).resolve().parents[1]/"frontend/public/voice-lab/af_heart.wav")) as wav:
            samples = np.frombuffer(wav.readframes(wav.getnframes()),dtype="<i2")
            audio = np.interp(np.arange(0,len(samples),1.5),np.arange(len(samples)),samples).astype("<i2")
        self.assertGreater(speech.detected_end(audio[:28800].tobytes()), 0)
        self.assertEqual(speech.detected_end(bytes(57600)),0)
