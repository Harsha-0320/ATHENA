"""Run from backend with python -m unittest -v."""
from unittest.mock import patch, Mock
import json
import socket
import threading
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn
from main import app


class DiagnosticAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enterClassContext(patch("main.load_provider", return_value=None))
        sock = socket.socket()
        cls.addClassCleanup(sock.close)
        sock.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)
        for _ in range(100):
            if server.started:
                return
            time.sleep(0.05)
        raise RuntimeError("Test API did not start")

    def post(self, **body):
        req = Request(self.url + "/api/chat", json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req, timeout=3) as response:
            return json.load(response)

    def test_cloud_scope(self):
        with patch("cloud_tutor.generate", return_value="lesson") as tutor:
            result = self.post(message="Explain classes", provider="cloud", stream=True,
                               learning_note="private", history=[dict(question="old", answer="old")])
            tutor.assert_called_once_with("Explain classes", "Friendly")
            self.assertEqual("Cloud", result["source"])

    def test_routing(self):
        from cloud_tutor import CloudUnavailable
        with patch.object(app.state, "provider", Mock()) as local, patch(
                "cloud_tutor.generate", side_effect=CloudUnavailable) as tutor:
            local.generate.return_value = "local"
            self.assertEqual(self.post(message="Hello", provider="auto")["reply"], "local")
            tutor.assert_not_called()
            self.assertEqual(self.post(message="Compare stacks and queues", provider="auto")["reply"], "local")
            tutor.assert_called_once()
            with self.assertRaises(HTTPError) as error:
                self.post(message="Hello", provider="cloud")
            self.assertEqual(error.exception.code, 503)

    def test_auto_lessons(self):
        from cloud_tutor import route
        for question in ("Teach me Spring Boot", "How does recursion work?", "Explain JDBC", "How are you?"):
            self.assertEqual(route("auto", question), "cloud")
            self.assertEqual(route("local", question), "local")
        for question in ("Hello", "I like Java"):
            self.assertEqual(route("auto", question), "local")

    def test_hybrid_turn_boundaries(self):
        history=[dict(question="private question",answer="private answer")]
        question="I usually install the ZIP file from Spring Initializr. Is that correct?"
        with patch.object(app.state,"provider",Mock()) as local, patch("cloud_tutor.generate",return_value="feedback") as cloud:
            local.generate.return_value="local"
            self.post(message=question)
            self.post(message="Explain that again",history=history,provider="auto")
            self.post(message="Explain step 2",history=history,provider="auto")
            cloud.assert_not_called()
            answer=self.post(message=question,history=history,learning_note="private note",provider="auto",stream=True)
            self.assertEqual(answer["source"],"Cloud")
            cloud.assert_called_once_with(question,"Friendly")

    def test_stream_fallback(self):
        from cloud_tutor import CloudUnavailable
        with patch.object(app.state,"provider",Mock()) as local, patch("cloud_tutor.generate",side_effect=CloudUnavailable):
            local.stream.return_value=iter(["Local reply"])
            req=Request(self.url+"/api/chat",json.dumps(dict(message="Explain recursion",provider="auto",stream=True)).encode(),
                        {"Content-Type":"application/json"})
            with urlopen(req,timeout=3) as response:
                self.assertEqual(response.headers["X-Athena-Fallback"],"local")
                self.assertEqual(json.loads(response.readline())["text"],"Local reply")

    def test_general_and_emotional_routing(self):
        with patch("cloud_tutor.generate",return_value="fixture") as tutor:
            for text in ("How are you, Athena?", "Who invented the telephone?", "I feel anxious before exams."):
                self.assertEqual(self.post(provider="auto",message=text)["source"], "Cloud")
                tutor.assert_called_with(text,"Friendly")
            self.post(provider="auto",message="Can you explain that again?",history=[dict(question="a",answer="b")])
            self.assertEqual(tutor.call_count,3)

    def test_weather_precedes_ai(self):
        with patch("weather.fetch") as fetch, patch("cloud_tutor.generate") as tutor:
            result=self.post(message="What is today's weather?",provider="auto")
            self.assertTrue(result["needs_city"])
            self.assertEqual(result["mode"],"weather")
            tutor.assert_not_called()
            fetch.assert_not_called()

    def test_local_time(self):
        from datetime import datetime
        with patch("main.datetime") as clock, patch("cloud_tutor.generate") as tutor:
            clock.now.return_value = datetime(2026, 12, 13, 17, 9)
            for question in ("What time is it?", "Tell me the current time", "Date and time"):
                result = self.post(message=question, provider="cloud")
                self.assertEqual(result["mode"], "clock")
                self.assertIn("05:09 PM", result["reply"])
            tutor.assert_not_called()
            self.assertEqual(self.post(message="What time is it in Tokyo?")["mode"], "diagnostic")

    def test_document_session(self):
        from io import BytesIO
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
        import study
        writer = PdfWriter()
        for text in ("Intro", "Semaphore controls access"):
            page = writer.add_blank_page(width=300, height=300)
            font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                     NameObject("/Subtype"): NameObject("/Type1"),
                                     NameObject("/BaseFont"): NameObject("/Helvetica")})
            page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"):font})
            content = DecodedStreamObject()
            content.set_data(f"BT /F1 12 Tf 10 100 Td ({text}) Tj ET".encode())
            page[NameObject("/Contents")] = writer._add_object(content)
        pdf = BytesIO()
        writer.write(pdf)

        def post(path, body=b"", token="one"):
            req = Request(self.url+"/api/study/"+path, body,
                          {"Authorization":token if token.startswith("Guest ") else "Bearer "+token, "Content-Type":"application/json" if path.endswith(("ask","check")) else "application/octet-stream"})
            with urlopen(req, timeout=5) as response:
                if response.headers.get_content_type() == "application/x-ndjson":
                    return [json.loads(line) for line in response]
                return json.load(response)

        self.assertEqual(study.extract(b"sample", "txt")[0]["text"], "sample")
        with patch("accounts.database"), patch("accounts.identify",return_value=(1,)), patch("accounts.locked_profile",return_value={}), patch("mastery.record", return_value={"count":1}) as record, patch.object(app.state,"provider",Mock()) as model:
            model.generate.return_value = "fixture"
            uid = post("upload?kind=pdf",pdf.getvalue())["id"]
            attached = post("upload?kind=txt", b"Queue uses FIFO.")
            self.assertEqual(attached["info"],dict(pages=1,topics=["Queue"],sections=0))
            second = attached["id"]
            self.assertNotEqual(second, uid)
            guest = "Guest " + "a"*32
            other = "Guest " + "b"*32
            image = post("upload?kind=ocr", b"DebugPress\nPort 8080 already in use.", guest)["id"]
            read = b'{"message":"What does this image say?","stream":true,"general":true}'
            result = post(image+"/ask", read, guest)
            self.assertEqual(result["mode"], "ocr")
            self.assertEqual(result["reply"], "DebugPress\nPort 8080 already in use.")
            self.assertEqual(result["sources"][0]["page"], 1)
            model.generate.assert_not_called()
            with self.assertRaises(HTTPError) as denied:
                post(image+"/ask", read, other)
            self.assertEqual(denied.exception.code, 404)
            result = post(image+"/ask", b'{"message":"Explain this screenshot"}', guest)
            self.assertIn("Port 8080", result["sources"][0]["text"])
            self.assertIn("OCR text", model.generate.call_args.args[0][0]["content"])
            model.reset_mock()
            post(image+"/remove", token=guest)
            with self.assertRaises(HTTPError) as removed:
                post(image+"/ask", read, guest)
            self.assertEqual(removed.exception.code, 404)
            temporary = post("upload?kind=txt", b"Queue uses FIFO.", guest)["id"]
            with self.assertRaises(HTTPError) as denied:
                post(temporary+"/remove", token=other)
            self.assertEqual(denied.exception.code, 404)
            post(temporary+"/remove", token=guest)
            question = b'{"message":"What is a semaphore?"}'
            for path in ("ask","remove","practice","check"):
                with self.assertRaises(HTTPError) as error:
                    post(uid+"/"+path, b'{"index":0,"answer":"guess"}' if path=="check" else question, "two")
                self.assertEqual(error.exception.code,404)
            result = post(uid+"/ask",b'{"message":"Volcano?"}')
            self.assertEqual(result["sources"], [])
            model.generate.assert_not_called()
            overview = post(uid+"/ask",b'{"message":"Tell me what concepts are in the pdf"}')
            self.assertEqual([s["page"] for s in overview["sources"]], [1, 2])
            self.assertIn("numbered overview", model.generate.call_args.args[0][0]["content"])
            result = post(uid+"/ask",question)
            self.assertEqual(result["sources"], [dict(page=2,text="Semaphore controls access")])
            self.assertIn("Semaphore controls access",model.generate.call_args.args[0][-1]["content"])
            model.stream.return_value = iter(["First. ", "Second."])
            events = post(uid+"/ask", b'{"message":"What is a semaphore?", "stream":true}')
            self.assertEqual(events[:-1], [{"text":"First. "}, {"text":"Second."}])
            self.assertTrue(events[-1]["done"])
            self.assertEqual(events[-1]["sources"], result["sources"])
            quiz = post(uid+"/practice")["questions"]
            self.assertEqual(quiz, [dict(prompt="What controls access?", page=2)])
            with patch.object(model,"generate") as repeat:
                self.assertEqual(post(uid+"/practice")["questions"],quiz)
                repeat.assert_not_called()
            wrong = post(uid+"/check", b'{"index":0,"answer":"wrong"}')
            self.assertFalse(wrong["correct"])
            self.assertEqual(wrong["excerpt"], "Semaphore controls access")
            right = post(uid+"/check", b'{"index":0,"answer":" semaphore "}')
            self.assertTrue(right["correct"])
            self.assertEqual(right["progress"]["count"],1)
            self.assertEqual([c.args[-1] for c in record.call_args_list],[False,True])
            with self.assertRaises(HTTPError) as bad:
                post(uid+"/check", b'{"index":1,"answer":"guess"}')
            self.assertEqual(bad.exception.code,404)
            post(uid+"/remove")
            post(second+"/remove")
            with self.assertRaises(HTTPError) as deleted:
                post(uid+"/practice")
            self.assertEqual(deleted.exception.code,404)
            with self.assertRaises(HTTPError) as error:
                post(uid+"/ask",question)
            self.assertEqual(error.exception.code,404)

    def test_practice_selection(self):
        from practice import passages, build, normalize
        self.assertEqual(passages([dict(page=1,text="x = 1")]),[])
        chunks = [dict(page=i+1, text=f"{term} organizes {topic}.")
                  for i,(term,topic) in enumerate(zip("Pandas Series DataFrame Tables Arrays Records Queries".split(),
                  ["tabular datasets","labeled values","columns and rows","database records","numeric elements","individual fields","search results"]))]
        chunks.append(dict(page=8,text="Submitted by Student. The library closes at five every evening."))
        rows = passages(chunks)
        self.assertFalse(any(page==8 for page,_ in rows))
        model = Mock()
        model.generate.return_value = "bad output"
        items=build(rows,model)
        repeated = [(1,"Table organizes similar rows."),(2,"Record organizes similar rows.")]
        self.assertEqual(len(build(repeated,model)),1)
        self.assertEqual(len(items),5)
        self.assertEqual(len({c["answer"] for c in items}),5)
        for c in items:
            self.assertTrue(c["prompt"].endswith("?"))
            self.assertNotIn("____",c["prompt"])
            self.assertIn(c["answer"],c["excerpt"])
        self.assertEqual(normalize(" The dropna(). "), "dropna")
        rows=[(3,"Use dropna to remove missing values.")]
        model.generate.return_value=json.dumps([
            dict(id=1,question="What does dropna do?",answer="dropna"),
            dict(id=1,question="Which method removes null values?",answer="fake"),
            dict(id=1,question="Which operation removes incomplete rows?",answer="dropna")])
        self.assertEqual(build(rows,model),[dict(prompt="Which operation removes incomplete rows?",
                         answer="dropna",page=3,excerpt=rows[0][1])])

    def test_overview_retrieval(self):
        import study
        pages = [dict(page=i,text="Pandas DataFrames and Series "*30) for i in range(1, 17)]
        for question in ("Tell me what concepts are in the pdf", "List the main topics.",
                         "What is this PDF about?", "Summarize this document", "What does it cover?"):
            sources = study.retrieve(pages, question)
            self.assertEqual(len(sources),8,question)
            self.assertEqual((sources[0]["page"],sources[-1]["page"]),(1,16))
            self.assertLessEqual(sum(len(s["text"]) for s in sources),3200)
        self.assertFalse(study.retrieve(pages, "What concepts about volcanoes are in the PDF?"))
        self.assertEqual(len(study.retrieve(pages, "Explain DataFrames")),3)

    def test_health(self):
        with urlopen(self.url + "/api/health", timeout=3) as response:
            self.assertEqual(json.load(response), {"status": "online", "ai_connected": False, "mode": "diagnostic"})

    def test_diagnostic(self):
        self.assertEqual(self.post(message="Hello")["mode"], "diagnostic")
        result = self.post(message="Hello", preferences=dict(identity="Neutral", tone="Strict", pace="Fast"))
        self.assertIn("Neutral, Strict, Fast", result["reply"])

    def test_validation(self):
        for body in [dict(message=""), dict(message="x"*12001),
                     dict(message="Hi", preferences={"tone": "Unknown"})]:
            with self.assertRaises(HTTPError) as error:
                self.post(**body)
            self.assertEqual(error.exception.code, 422)

    def test_browser_preflight(self):
        for origin in ["http://localhost:5173", "http://127.0.0.1:5173"]:
            req = Request(self.url + "/api/chat", method="OPTIONS", headers={
                "Origin": origin, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"})
            with urlopen(req, timeout=3) as response:
                self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)


    def test_context_and_tones(self):
        from brain import TONES
        provider = Mock()
        provider.generate.return_value = "fixture"
        with patch.object(app.state, "provider", provider):
            for tone, instruction in TONES.items():
                result = self.post(message="Next", preferences={"tone": tone},
                                   history=[{"question":"First", "answer":"Previous"}])
                self.assertEqual(result["mode"], "ai")
                messages = provider.generate.call_args.args[0]
                self.assertIn(instruction, messages[0]["content"])
                self.assertEqual([m["content"] for m in messages[1:]], ["First","Previous","Next"])
            self.post(message="Reset")
            self.assertEqual(len(provider.generate.call_args.args[0]), 2)

    def test_history_validation(self):
        for history in [[{"role":"system","content":"x"}], [{"question":"a","answer":"b"}]*7]:
            with self.assertRaises(HTTPError) as error:
                self.post(message="Next", history=history)
            self.assertEqual(error.exception.code,422)

    def test_provider_errors(self):
        from brain import Busy, TooLong
        provider = Mock()
        with patch.object(app.state, "provider", provider):
            for failure, code in [(Busy(),429),(TooLong(),413),(RuntimeError("secret"),502)]:
                provider.generate.side_effect = failure
                with self.assertRaises(HTTPError) as error:
                    self.post(message="Hi")
                self.assertEqual(error.exception.code,code)
                self.assertNotIn(b"secret",error.exception.read())
        with patch.object(app.state, "failed", True):
            with self.assertRaises(HTTPError) as error:
                self.post(message="Hi")
            self.assertEqual(error.exception.code,503)

    def test_local_date_rollover(self):
        from datetime import date
        provider = Mock()
        provider.generate.return_value = "fixture"
        with patch.object(app.state, "provider", provider), patch("main.date") as clock:
            clock.today.side_effect = [date(2026,12,31), date(2027,1,1), date(2027,1,1)]
            first = self.post(message="What is today's date?")
            self.assertEqual(first["mode"], "clock")
            self.assertIn("31 December 2026", first["reply"])
            second = self.post(message="Whats todays date?")
            self.assertIn("01 January 2027", second["reply"])
            provider.generate.assert_not_called()
            self.post(message="What is today's date in Tokyo?")
            self.assertIn("2027-01-01",provider.generate.call_args.args[0][0]["content"])

    def test_stream_events(self):
        from main import stream_reply
        provider = Mock()
        provider.stream.return_value = iter(["One", " two"])
        events = [json.loads(line) for line in stream_reply(provider, [])]
        self.assertEqual(events, [{"text":"One"},{"text":" two"},{"done":True}])
        provider.stream.side_effect = RuntimeError("secret")
        self.assertNotIn("secret", "".join(stream_reply(provider, [])))

    def test_transcription(self):
        def send(data, mime="application/octet-stream"):
            req = Request(self.url + "/api/transcribe", data, {"Content-Type": mime})
            with urlopen(req, timeout=5) as response:
                if response.headers.get_content_type() == "application/x-ndjson":
                    return [json.loads(line) for line in response]
                return json.load(response)
        for data, mime, code in [(b"x","text/plain",415), (b"x","application/octet-stream",422),
                                 (bytes(960002),"application/octet-stream",413)]:
            with self.assertRaises(HTTPError) as error:
                send(data,mime)
            self.assertEqual(error.exception.code,code)
        with patch("speech.transcribe", return_value="hello"):
            self.assertEqual(send(bytes(32000)), {"text":"hello"})

    def test_whisper_preserves_segments(self):
        from speech import whisper_text
        model = Mock()
        model.transcribe.return_value = (iter([Mock(text=" First step."), Mock(text=" Next step.")]), None)
        self.assertEqual(whisper_text(model, bytes(32000)), "First step. Next step.")
        self.assertEqual(len(model.transcribe.call_args.args[0]), 16000)
        model.transcribe.return_value = (iter([]), None)
        self.assertEqual(whisper_text(model, bytes(32000)), "")

    def test_cancel_releases_provider_iterator(self):
        from main import stream_reply
        released = threading.Event()
        def tokens():
            try:
                yield "first"
                yield "next"
            finally:
                released.set()
        provider = Mock()
        source = tokens()
        provider.stream.return_value = source
        events = stream_reply(provider, [])
        next(events)
        events.close()
        self.assertTrue(released.is_set())

    def test_automatic_continuation(self):
        from brain import LocalQwen
        from main import stream_reply
        provider = LocalQwen.__new__(LocalQwen)
        provider.lock = threading.Lock()
        provider.model = Mock()
        provider.model.tokenize.return_value = [1]
        provider.model.side_effect = [
            [{"choices":[{"text":part,"finish_reason":"length"}]}]
            for part in ["import MyEntity;\n    ", "public class MyService {}"]]
        events = list(map(json.loads, stream_reply(provider,[{"role":"user","content":"Write Java"}])))
        self.assertEqual(events[-1], {"done":True,"limited":True})
        self.assertTrue(provider.model.call_args.args[0].endswith("import MyEntity;\n    "))
        self.assertFalse(provider.lock.locked())

    def test_offline_voices(self):
        import io
        import wave
        for lang, text in [('hi','नमस्ते, आप कैसे हैं?'), ('mr','नमस्कार, तुम्ही कसे आहात?')]:
            req = Request(self.url+'/api/speech',json.dumps(dict(language=lang,text=text)).encode(),
                          {'Content-Type':'application/json'})
            with urlopen(req,timeout=10) as response:
                self.assertEqual(response.headers.get_content_type(), 'audio/wav')
                with wave.open(io.BytesIO(response.read())) as wav:
                    self.assertGreater(wav.getnframes(), wav.getframerate()//3)
                    self.assertTrue(any(wav.readframes(wav.getnframes())))
                    print(lang, wav.getnframes(), 'samples')

    def test_new_language_lesson_after_quiz(self):
        from main import ChatRequest, conversation, date
        for language, question in [('mr','मला जावा स्प्रिंगबूट शिकवा'), ('mr','मला जावा सिंगबूट शिका'),
                                   ('hi','मुझे जावा स्प्रिंग बूट सिखाओ')]:
            req = ChatRequest(language=language, message=question, history=[
                dict(question="Explain stacks",answer="Which item comes out first?")])
            prompt = conversation(req,date.today())[-1]["content"]
            self.assertIn("Java Spring Boot",prompt)
            self.assertNotIn("Hint:",prompt)
            self.assertNotIn("Try this:",prompt)

    def test_translation_preserves_code(self):
        from translation import translated_stream
        with patch("translation.translate", side_effect=lambda text,*args: text.upper()):
            result = "".join(translated_stream(iter(["First. Second.\n``"," `".strip()+"java\nint i = 0;\n```\nEnd."]), "hi"))
        self.assertEqual(result, "FIRST. SECOND.\n```java\nint i = 0;\n```\nEND.")

    def test_translation_failure_is_explicit(self):
        with patch.object(app.state,"provider",Mock()), patch("translation.english_request",side_effect=RuntimeError):
            with self.assertRaises(HTTPError) as error:
                self.post(message="Java",language="mr")
            self.assertEqual(error.exception.code,503)

    def test_wake_only_reports_control_events(self):
        endpoint = self.url + "/api/speech/wake"
        with patch("speech.wake_command",return_value="off") as detect:
            with urlopen(Request(endpoint,data=bytes(640)),timeout=4) as response:
                self.assertEqual(json.load(response), {"command":"off"})
            for size,code in [(639,422),(161*640,413)]:
                with self.assertRaises(HTTPError) as error:
                    urlopen(Request(endpoint,data=bytes(size)),timeout=4)
                self.assertEqual(error.exception.code,code)
            detect.assert_called_once()

    def test_prepare_english_without_audio(self):
        with patch("neural_voice.resources") as load, patch("neural_voice.render") as render:
            with urlopen(Request(self.url+"/api/speech/prepare",data=b""),timeout=4) as res:
                self.assertEqual(res.status,204)
                self.assertEqual(res.read(),b"")
            load.assert_called_once_with("kokoro")
            render.assert_not_called()

    def test_voice_lab_live(self):
        import io
        import wave
        for lang,voice,text in [('en','af_heart','Learn Java with a practical example.'),
                                ('en','am_michael','Welcome to your next lesson.'),
                                ('hi','hf_alpha','आज हम एक नया विषय सीखेंगे।'),
                                ('hi','hm_omega','आज हम एक नया विषय सीखेंगे।'),
                                ('mr','mms','आज आपण एक नवीन विषय शिकूया.')]:
            body=json.dumps(dict(language=lang,voice=voice,text=text)).encode()
            req=Request(self.url+'/api/speech',body,{'Content-Type':'application/json'})
            start=time.monotonic()
            with urlopen(req,timeout=40) as response:
                with wave.open(io.BytesIO(response.read())) as wav:
                    self.assertTrue(any(wav.readframes(wav.getnframes())))
                    print(voice,round(wav.getnframes()/wav.getframerate(),2),round(time.monotonic()-start,2))
        with self.assertRaises(HTTPError) as err:
            req=Request(self.url+'/api/speech',b'{"language":"en","voice":"mms","text":"test"}',
                        {'Content-Type':'application/json'})
            urlopen(req,timeout=5)
        self.assertEqual(err.exception.code,422)
