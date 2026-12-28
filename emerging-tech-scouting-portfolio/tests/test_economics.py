import unittest
from src.economics import SCENARIOS,evaluate
class EconomicsTests(unittest.TestCase):
    def test_ink_not_company_revenue(self):
        r=evaluate(SCENARIOS[1]);self.assertEqual(r['annual_user_hours_saved'],10000)
        self.assertIsNone(r['annual_support_cost_avoided_usd'])
    def test_matter_base(self):
        r=evaluate(SCENARIOS[4]);self.assertEqual(r['annual_support_cost_avoided_usd'],30000)
        self.assertEqual(r['net_support_cost_avoided_less_pilot_usd'],-40000)
        self.assertAlmostEqual(r['break_even_setup_attempts'],233333.33,places=2)
    def test_zero_reduction(self):
        r=evaluate({**SCENARIOS[4],'support_rate_reduction':0});self.assertIsNone(r['break_even_setup_attempts'])
if __name__=='__main__':unittest.main()
