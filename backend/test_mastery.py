import unittest
from mastery import observe, update


class MasteryTest(unittest.TestCase):
    def test_bayes_then_learning(self):
        self.assertAlmostEqual(update(.30, True), .1 + .9 * 27/41)
        self.assertAlmostEqual(update(.30, False), .1 + .9 * 3/59)

    def test_evidence_and_skills(self):
        skills = {}
        first = observe(skills, 7, "Series", "Source A.", False)
        retry = observe(skills, 7, "series", " source   A ", True)
        self.assertFalse(retry["counted"])
        self.assertEqual(first["probability"], retry["probability"])
        second = observe(skills, 7, "Series", "Source B", True)
        self.assertEqual(second["count"], 2)
        self.assertGreater(second["probability"], first["probability"])
        self.assertEqual(observe(skills, 7, "DataFrame", "Source A.", True)["before"], .3)
        self.assertNotIn("Source", str(skills))
        self.assertNotIn("Series", str(skills))


    def test_learner_summary(self):
        from learner import snapshot, number_skills
        skills = {"old":{"p":.8,"seen":["a"]},"high":{"p":.9,"seen":["b","c"]},
                  "low":{"p":.15,"seen":["d"],"number":4}}
        number_skills(skills)
        summary = snapshot({"_bkt":skills})
        self.assertEqual([c["category"] for c in summary["concepts"]],["review","practice","strong"])
        self.assertEqual(summary["total"],4)
        self.assertEqual(summary["concepts"][0]["name"],"Concept 4")
        self.assertEqual(len({c["name"] for c in summary["concepts"]}),3)
        self.assertNotIn("seen",str(summary))
        self.assertEqual(snapshot({})["history"],[])
