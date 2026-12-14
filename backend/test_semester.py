import unittest

from semantic import ROOT, Passages
from study import Question, study_context
from practice import prioritize
from learner import snapshot, number_skills
from mastery import observe
from roadmap import plan
from main import ChatRequest
from brain import conversation
from datetime import date


class SemesterTests(unittest.TestCase):
    @unittest.skipUnless((ROOT / "model_quantized.onnx").exists(), "run setup_search.py")
    def test_semantic(self):
        chunks = Passages([dict(page=1,text="A mutex prevents simultaneous access to a shared resource."),
                           dict(page=2,text="The customer can get a refund within fourteen days of purchase.")])
        for question, expected in [("How long do buyers have to get their money back?", [2]),
                                   ("What stops concurrent use of a common resource?", [1]),
                                   ("Volcanoes?", [])]:
            hits = study_context(chunks,Question(message=question))[0]
            self.assertEqual([h["page"] for h in hits], expected)
        self.assertIsNotNone(chunks.vectors)

    def test_adaptive(self):
        rows = [(1,"Queue stores entries in arrival order."),(2,"Stack stores entries in reverse order.")]
        skills = {}
        observe(skills, 1, "Stack", "A prior example", False)
        self.assertEqual(prioritize(rows,1,skills)[0],rows[1])
        self.assertEqual(prioritize(rows,2,skills),rows)
        observe(skills,1,"Stack",rows[1][1],False)
        self.assertEqual(prioritize(rows,1,skills)[0],rows[0])
        number_skills(skills)
        events = [dict(key=next(iter(skills)),correct=False,at="today")]*2
        gaps = snapshot({"_bkt":skills,"_recent":events})["gaps"]
        self.assertEqual(gaps[0]["reason"],"Repeated misses")
        self.assertEqual(gaps[0]["name"],"Concept 1")
        self.assertNotIn(next(iter(skills)),str(gaps))
        self.assertEqual([x["name"] for x in plan("Learn BFS",[])["steps"]],["Queue","Breadth first search"])

    def test_java_voice(self):
        from neural_voice import phonemes
        self.assertIn("ʤˈɑvə", phonemes("en-us","Learn Java Spring Boot."))

    def test_main_chat(self):
        req = ChatRequest(message="How does ATHENA adapt to a learner?")
        self.assertIn("two-sentence",conversation(req,date.today())[-1]["content"])
        called = ChatRequest(message="Athena, explain Java arrays")
        self.assertNotIn("ATHENA project facts", conversation(called,date.today())[-1]["content"])
        req = ChatRequest(message="Why does that work?", history=[dict(question="Describe FIFO",answer="A queue preserves arrival order.")])
        self.assertIn("recent conversation", conversation(req,date.today())[0]["content"])
