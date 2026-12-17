"""Boundary cases for Break-even analysis."""
import unittest
import portal


class DecisionTests(unittest.TestCase):
    def test_empty_snapshot(self):
        self.assertEqual(list(portal.decision_rows([])), [])

    def test_boundary_and_render(self):
        rows = [dict(channel="ads", campaign_id="A", spend_cents=c, revenue_cents=s) for c,s in [(100,0),(0,250)]]
        result = list(portal.decision_rows(rows))
        self.assertEqual(result[0]["contribution_usd"], 0)
        self.assertEqual(result[0]["required_margin"], "40.0%")
        app = portal.project("Test", "", "#000", "fixture", {
            "campaigns": portal.page("Source", "", rows=rows)})
        portal.add_analysis(app)
        self.assertIn("Break-even analysis", portal.render(app, {"page":"analysis"}))


if __name__ == "__main__":
    unittest.main()
