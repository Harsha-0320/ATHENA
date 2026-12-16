import unittest
from datetime import date
from brain import conversation
from main import ChatRequest


class ConversationTests(unittest.TestCase):
    def test_engagement_respects_user_intent(self):
        for text in ("Explain GroupBy", "I usually install the zip first."):
            messages = self.build(text)
            self.assertIn("End with one short, natural question", messages[0]["content"])
            self.assertNotIn("No follow-up question", messages[-1]["content"])
        for text in ("Stop asking me questions.", "Code only", "Explain in two sentences."):
            self.assertIn("Skip any extra follow-up", self.build(text)[0]["content"])

    def build(self, message):
        return conversation(ChatRequest(message=message, history=[dict(
            question="How do I create a Spring Boot project?",
            answer="Hint: Think about the first step.\n\nTry this: How would you start?")]),date.today())

    def test_opinion_after_question(self):
        text="I usually install the zip file from the Spring Initializer website."
        messages=self.build(text)
        self.assertTrue(messages[-1]["content"].startswith(text))
        self.assertEqual(messages[-2]["content"],"How would you start?")
        self.assertNotIn("Try this:", str(messages))
        self.assertNotIn("Do not grade",str(messages))

    def test_instruction_overrides_lesson(self):
        for text in ("Explain this in one sentence.", "Give me the code instead.",
                     "I think I understand. Show me an example.", "Repeat that.", "Stop asking me questions."):
            self.assertEqual(self.build(text)[-1]["content"],text)

    def test_frustration(self):
        text = "I'm frustrated. I already did that. Just tell me the next step."
        messages=self.build(text)
        self.assertIn("calm",messages[0]["content"])
        self.assertEqual(messages[-1]["content"],text)

    def test_examiner(self):
        req = ChatRequest(message="How does ATHENA adapt to a learner?", preferences={
            "identity": "Female", "tone": "Professional", "pace": "Medium"})
        prompt = conversation(req, date.today())[0]["content"]
        self.assertIn("examiner", prompt)
        self.assertIn("Bayesian Knowledge Tracing", prompt)
        self.assertNotIn("capstone", self.build("What is a compiler?")[0]["content"])
