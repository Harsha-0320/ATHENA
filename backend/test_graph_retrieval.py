import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import study
from demo_notes import sample_pdf


class GraphRetrieval(unittest.TestCase):
    def setUp(self):
        self.pages = study.extract(sample_pdf(), "pdf")

    def test_grounded_context(self):
        model = Mock()
        model.generate.return_value = "test output"
        request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(provider=model)))
        with patch("study.lookup", return_value=self.pages):
            result = study.ask("doc", study.Question(message="Which key does GroupBy use in our exercise?"), request, "session")
        self.assertEqual([s["page"] for s in result["sources"]], [3, 2, 1])
        system, prompt = model.generate.call_args.args[0]
        self.assertIn("Column selection, DataFrame", system["content"])
        for page in self.pages:
            self.assertIn(page["text"], prompt["content"])
            self.assertNotIn("topic", page)

    def test_missing_evidence(self):
        self.assertFalse(study.retrieve(self.pages[:2], "GroupBy?"))
        self.assertFalse(study.retrieve(self.pages, "Volcanoes?"))
        self.assertEqual(study.retrieve(self.pages[2:], "GroupBy?"), self.pages[2:])
