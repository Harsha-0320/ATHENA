import unittest
import json
from unittest.mock import patch, Mock
from coaching import choose, summary, instruction
from mastery import observe
from main import app, chat, ChatRequest


def profile(*marks):
    skills = {}
    for i, mark in enumerate(marks):
        observe(skills, 1, 'DataFrame', str(i), mark)
    if skills:
        next(iter(skills.values()))["label"] = "DataFrame"
    return {"_bkt": skills, "_learner": {"remember": True}}


class CoachingTests(unittest.TestCase):
    def test_same_question(self):
        q = 'Teach me GroupBy'
        a, b = [choose(p, q) for p in [profile(False), profile(True, True)]]
        self.assertEqual((a['percent'], b['percent']), (15, 92))
        self.assertNotEqual(a['task'], b['task'])
        self.assertNotEqual(instruction(a), instruction(b))
        self.assertEqual(choose(profile(True), q)['state'], 'practice')
        self.assertIsNone(choose(profile(), q))
        self.assertIsNone(choose(profile(False), 'Teach me SQL JOIN'))
        self.assertEqual(choose(profile(False),'What should I study next?')['topic'],'DataFrame')

    def test_no_labels(self):
        p = profile(False)
        self.assertIn('DataFrame', summary(p))
        p['_learner']['remember'] = False
        self.assertNotIn('DataFrame', summary(p))
        self.assertIsNone(choose(p, 'Teach me GroupBy'))
        self.assertEqual(summary(profile()), '')

    def test_private_stream(self):
        provider = Mock()
        provider.stream.return_value = iter(['answer'])
        decision = choose(profile(False), 'Teach me GroupBy')
        with patch.object(app.state,'provider',provider,create=True), patch.object(app.state,'failed',False,create=True), patch('main.coaching.for_account',return_value=decision), patch('main.cloud_tutor.generate') as cloud:
            response = chat(ChatRequest(message='Teach me GroupBy',provider='auto',stream=True),'Bearer test')
            end = json.loads(list(response.events)[-1])
            self.assertEqual(end['lesson'], decision)
            self.assertIn('DataFrame',provider.stream.call_args.args[0][-1]['content'])
            self.assertNotIn('seen',str(end))
            cloud.assert_not_called()
