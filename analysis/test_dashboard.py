from decimal import Decimal
from io import StringIO
import unittest
from drivers import review_contrasts, cheapest
from build_dashboard import read, pricing, build
from prepare_reviews import START, END
from ranked_log import summarize

class ContentTests(unittest.TestCase):
    def test_review_cutoff_and_scope(self):
        rows=read("reviews.csv")
        self.assertEqual(len(rows),1201)
        self.assertEqual(len({r["sample_key"] for r in rows}),1201)
        self.assertEqual(sum(r["storefront"]=="UK" for r in rows),47)
        self.assertTrue(all(str(START)<=r["updated_utc"]<=str(END) for r in rows))
        self.assertEqual(sum(int(r["ranked_matchmaking"]) for r in rows),365)
        self.assertNotIn("text",rows[0])
        self.assertNotIn("author",rows[0])

    def test_matched_sku_prices(self):
        items=pricing(read("token_prices.csv"))
        self.assertEqual([x[0] for x in items],[23,80,240,400,800,1200])
        self.assertEqual(items[1],(80,Decimal("0.99"),Decimal("0.99")))

    def test_diagnostic(self):
        results=review_contrasts(read("reviews.csv"),"bots")
        self.assertEqual(results["raw"],[(56,365),(70,836)])
        self.assertEqual(results["common"],1153)
        self.assertAlmostEqual(results["adjusted"][0],13.002564,places=4)
        p=[(int(r["tokens"]),Decimal(r["listed_price"])) for r in read("token_prices.csv") if r["storefront"]=="UK"]
        self.assertEqual(cheapest(1200,p),Decimal("14.85"))
        self.assertEqual(cheapest(1600,p),Decimal("19.80"))

    def test_render(self):
        h=build()
        self.assertIn("365 of 1,201",h)
        self.assertIn("No in-game match log",h)
        self.assertIn("This is not game telemetry",h)
        self.assertEqual(h.count("data-market="),9)
        self.assertNotIn("@@",h)
        self.assertEqual(h.count('https://www.reddit.com/r/honorofkings/comments/'),7)
        self.assertIn("Wait time</b> starts",h)
        self.assertIn("Tokens are the game’s virtual currency",h)
        self.assertIn("Original",h.replace("original","Original"))
        self.assertNotIn('id="community"',h)
        self.assertIn("1,201",h)
        self.assertIn('id="price-chart"',h)

    def test_ranked_log_censoring(self):
        hdr="queued_utc,wait_seconds,status,party_size,tier_spread,source\n"
        examples=("2026-12-19T12:00:00Z,22,matched,1,1,self_observed\n"
                  "2026-12-19T12:12:00Z,91,cancelled,1,,self_observed\n"
                  "2026-12-19T12:30:00Z,30,matched,1,,self_observed\n")
        a=summarize(StringIO(hdr+examples))[1]
        self.assertEqual((a["attempts"],a["matched"],a["matched_p90_seconds"],a["visible_spread_known"]),(3,2,30,1))
        with self.assertRaises(ValueError):
            summarize(StringIO(hdr+"2026-12-19T12:00:00Z,nan,matched,1,1,self_observed\n"))
