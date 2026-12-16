import unittest
import numpy as np
from unittest.mock import patch, Mock
from neural_voice import compact_pauses
import speech


class SpeechTiming(unittest.TestCase):
    def test_loop_retries_original_audio_once(self):
        model = Mock()
        model.transcribe.side_effect = [
            ([Mock(text="Spring Boot, Spring Boot, Java, Java, " + "Mac, " * 80)], None),
            ([Mock(text="Explain Spring Boot.")], None),
        ]
        self.assertEqual(speech.whisper_text(model, bytes(32000)), "Explain Spring Boot.")
        self.assertEqual([c.kwargs["beam_size"] for c in model.transcribe.call_args_list], [1, 3])
        self.assertIs(model.transcribe.call_args_list[0].args[0], model.transcribe.call_args.args[0])
        self.assertNotIn("hotwords", model.transcribe.call_args.kwargs)

    def test_reject_loop_and_release_recognizer(self):
        recognizer = Mock(side_effect=["Spring Boot, " * 5, "Compare Java and JavaScript."])
        with patch.object(speech, "_model", recognizer):
            with self.assertRaises(speech.HTTPException) as error:
                speech.transcribe(b"test")
            self.assertEqual(error.exception.status_code, 422)
            self.assertEqual(speech.transcribe(b"test"), "Compare Java and JavaScript.")
        self.assertFalse(speech.transcript_loop("Very, very simple. Explain Spring Boot and Spring Boot starters."))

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
