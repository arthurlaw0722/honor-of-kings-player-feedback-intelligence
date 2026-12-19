from decimal import Decimal
from io import StringIO
import unittest
from build_dashboard import read, pricing, build
from prepare_reviews import START, END
from ranked_log import summarize

class ContentTests(unittest.TestCase):
    def test_review_cutoff_and_scope(self):
        rows=read("reviews.csv")
        self.assertEqual(len(rows),259)
        self.assertEqual(len({r["sample_key"] for r in rows}),259)
        self.assertEqual(sum(r["storefront"]=="UK" for r in rows),25)
        self.assertTrue(all(str(START)<=r["updated_utc"]<=str(END) for r in rows))
        self.assertEqual(sum(int(r["ranked_matchmaking"]) for r in rows),95)
        self.assertNotIn("text",rows[0])
        self.assertNotIn("author",rows[0])

    def test_matched_sku_prices(self):
        items=pricing(read("token_prices.csv"))
        self.assertEqual([x[0] for x in items],[23,80,240,400,800,1200])
        self.assertEqual(items[1],(80,Decimal("0.99"),Decimal("0.99")))

    def test_render(self):
        h=build()
        self.assertIn("95 of 259",h)
        self.assertIn("No observed match log",h)
        self.assertIn("Simulated · Not game telemetry",h)
        self.assertEqual(h.count("data-market="),3)
        self.assertNotIn("@@",h)

    def test_ranked_log_censoring(self):
        hdr="queued_utc,wait_seconds,status,party_size,tier_spread,source\n"
        examples=("2026-12-19T12:00:00Z,22,matched,1,1,self_observed\n"
                  "2026-12-19T12:12:00Z,91,cancelled,1,,self_observed\n"
                  "2026-12-19T12:30:00Z,30,matched,1,,self_observed\n")
        a=summarize(StringIO(hdr+examples))[1]
        self.assertEqual((a["attempts"],a["matched"],a["matched_p90_seconds"],a["visible_spread_known"]),(3,2,30,1))
        with self.assertRaises(ValueError):
            summarize(StringIO(hdr+"2026-12-19T12:00:00Z,nan,matched,1,1,self_observed\n"))
