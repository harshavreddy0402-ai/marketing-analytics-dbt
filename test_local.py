import sqlite3,unittest
from local_demo import load,results,ROOT,render
class TestModels(unittest.TestCase):
    def test_fanout_and_zero_denominator(self):
        with sqlite3.connect(":memory:") as c:
            load(c)
            _,r=results(c); by={v[0]:v for v in r}
            self.assertEqual(by["search"][3:6],(200000,3,325000))
            self.assertEqual(by["display"][4:6],(0,0))
            self.assertIsNone(by["display"][8])
            self.assertAlmostEqual(by["email"][9],6)
            self.assertEqual(sum(v[4] for v in r),7)
    def test_singular_quality_tests_detect_invalid(self):
        with sqlite3.connect(":memory:") as c:
            load(c)
            c.execute("INSERT INTO campaign_spend VALUES ('2026-12-03','C4','display',1,5,1)")
            self.assertTrue(c.execute(render(ROOT/"tests/spend_grain.sql")).fetchone())
            self.assertTrue(c.execute(render(ROOT/"tests/spend_valid.sql")).fetchone())
