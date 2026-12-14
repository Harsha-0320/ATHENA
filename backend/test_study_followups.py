import json
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace

from chat_stream import stream_reply, guarded
from study import study_context, Question, ask


class FollowupTests(unittest.TestCase):
    def test_numbered_loop(self):
        released = []
        item = "Write a program to create a Set containing a list of items."
        def tokens():
            try:
                yield from "8. " + item + "\n9. " + item + "\n"
                self.fail("Generator kept running")
            finally:
                released.append(True)
        provider = Mock()
        provider.stream.return_value = tokens()
        events = list(map(json.loads, stream_reply(provider, [], [{"page": 1}])))
        self.assertEqual("".join(e.get("text","") for e in events), "8. "+item+"\n")
        self.assertTrue(events[-1]["repeated"])
        self.assertEqual(events[-1]["sources"], [{"page": 1}])
        self.assertTrue(released)

    def test_page_loop_before_narration(self):
        body = "The controller has getProduct() and addProduct(). It returns the selected product."
        for label in ["Page 2: ", "Page 1: ", "**Page 3:** ", "[Page 12] "]:
            provider = Mock()
            provider.stream.return_value = iter("Page 1: " + body + "\n" + label + body + "\n")
            events = list(map(json.loads, stream_reply(provider, [], [{"page":1}])))
            self.assertEqual("".join(e.get("text","") for e in events), "Page 1: " + body + "\n")
            self.assertTrue(events[-1]["repeated"])
            self.assertEqual(events[-1]["sources"], [{"page":1}])

    def test_same_prefix_and_code(self):
        line = "The controller has getProduct() and addProduct()."
        text = f"Page 1: {line} Status 200\nPage 2: {line} Status 201\n~~~\n{line}\n{line}\n~~~"
        self.assertEqual("".join(guarded(iter(text))), text)

    def test_distinct_questions(self):
        text = "1. Write a program to count letters in a string.\n2. Write a program to count words in a string."
        self.assertEqual("".join(guarded(iter(text))), text)

    def test_other_modules(self):
        chunks = [dict(page=1, text="Module 1 Strings Module 2 Collections"),
                  dict(page=2, text="Module 3 Methods and classes")]
        first = Question(message="Give priority wise programs for the exam.")
        self.assertEqual(len(study_context(chunks, first)[0]), 3)
        follow = Question(message="What about the other modules?", previous=first.message,
                          covered=["module 1"])
        hits, previous, exhausted = study_context(chunks, follow)
        self.assertEqual([s["section"] for s in hits], ["module 2", "module 3"])
        self.assertEqual(previous, first.message)
        self.assertFalse(exhausted)
        requested = Question(message="Give exam practice for Module 3")
        self.assertEqual([s["section"] for s in study_context(chunks, requested)[0]], ["module 3"])
        follow.covered.extend(["module 2","module 3"])
        self.assertTrue(study_context(chunks, follow)[2])

    def test_general_is_distinct(self):
        model = Mock()
        model.generate.return_value = "fixture"
        req = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(provider=model)))
        with patch("study.lookup", return_value=[dict(page=1,text="Private notes on Java")]):
            result = ask("id",Question(message="Volcanoes?", general=True),req,"key")
        self.assertEqual(result["sources"], [])
        self.assertIn("General knowledge",result["source"])
        self.assertNotIn("Private notes",str(model.generate.call_args))
