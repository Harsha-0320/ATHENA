import unittest
from roadmap import curriculum, plan


def result(name, probability, category):
    return dict(name=name, probability=probability, category=category)


class TestRoadmap(unittest.TestCase):
    def test_cycle_and_missing(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            curriculum([("A",["B"],(),""),("B",["A"],(),"")])
        with self.assertRaisesRegex(ValueError, "Unknown"):
            curriculum([("A",["B"],(),"")])

    def test_two_learners(self):
        weak = result("groupby()", .15, "review")
        a = plan("Learn pandas", [weak])
        b = plan("Learn pandas", [weak, result("DataFrame",.9,"strong")])
        self.assertEqual(a["target"],"GroupBy")
        self.assertEqual([s["state"] for s in a["steps"]],["untested","untested","review"])
        self.assertIsNone(a["steps"][0]["probability"])
        self.assertEqual(next(s["name"] for s in b["steps"] if s["state"]!="strong"),"Column selection")
        improved = plan("", [result("GroupBy",.91,"strong"),result("Series",.35,"review")])
        self.assertEqual(improved["target"],"Series")

    def test_branching(self):
        path=plan("Learn JdbcTemplate", [result("SQL SELECT",.2,"review")])
        seen=[]
        for s in path["steps"]:
            self.assertTrue(set(s["requires"]).issubset(seen))
            seen.append(s["name"])
        self.assertEqual(seen[0],"SQL SELECT")
        self.assertEqual(seen[-1],"JdbcTemplate")
        self.assertEqual(set(path["steps"][-1]["requires"]),{"Spring Boot","JDBC"})

    def test_context(self):
        self.assertEqual(plan("Pandas group by",[])["target"],"GroupBy")
        self.assertEqual(plan("SQL groupby",[])["target"],"SQL GROUP BY")

    def test_unknown(self):
        self.assertIsNone(plan("Learn poetry",[]))
        path=plan("Learn poetry",[result("Concept 7",.2,"review")])
        self.assertFalse(path["mapped"])
        self.assertEqual(path["steps"][0]["requires"],[])
