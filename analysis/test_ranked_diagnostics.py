import unittest
from collections import Counter
from build_dashboard import build, read
from ranked_diagnostics import comparison, gap, sample, strata


class RankedDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.rows = read("reviews.csv")

    def test_scope_and_topic_counts(self):
        self.assertEqual({k: len(v) for k, v in strata(self.rows).items()},
                         {"specific": 71, "broad_only": 294, "untagged": 836})
        for flag, count in (("bots", 56), ("solo_party", 14), ("queue_wait", 3), ("rank_gap", 1)):
            self.assertEqual(comparison(self.rows, flag)[0], [count, 365])

    def test_leave_one_out(self):
        gaps = [gap(*comparison([r for r in self.rows if r["storefront"] != m], "bots"))
                for m in {r["storefront"] for r in self.rows}]
        self.assertEqual(len(gaps), 8)
        self.assertAlmostEqual(min(gaps), 5.3450141597, places=6)
        self.assertTrue(all(d > 0 for d in gaps))
        self.assertIsNone(gap((0, 0), (3, 7)))

    def test_audit_sample(self):
        batch = sample(self.rows)
        self.assertEqual(batch, sample(list(reversed(self.rows))))
        self.assertEqual(len({row[0] for row in batch}), 120)
        self.assertEqual(Counter(row[1] for row in batch),
                         {"specific": 30, "broad_only": 45, "untagged": 45})
        with self.assertRaises(ValueError):
            sample(self.rows + self.rows[:1])

    def test_dashboard_contains_evidence(self):
        doc = build()
        for marker in ('id="ranked-evidence"', '71 of 365', 'Excluding US',
                       'Excluding MY', '30–50-attempt'):
            self.assertIn(marker, doc)

