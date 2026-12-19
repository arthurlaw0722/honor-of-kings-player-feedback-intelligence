from decimal import Decimal
import unittest
from build_decision import audit,prices

class DecisionTests(unittest.TestCase):
    def test_blind_audit(self):
        hit,miss,p,r,n=audit()
        self.assertEqual((hit,miss,n),(15,3,1189))
        self.assertAlmostEqual(p,88.846685,places=4)
        self.assertAlmostEqual(r,64.389389,places=4)

    def test_cost_illustration(self):
        p=prices()
        self.assertEqual(p["UK",990],Decimal("12.34"))
        self.assertEqual(p["UK",1688],Decimal("20.96"))
        self.assertEqual(p["US",1688]-p["US",990],Decimal("8.62"))
