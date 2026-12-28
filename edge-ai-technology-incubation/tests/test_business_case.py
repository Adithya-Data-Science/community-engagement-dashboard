import unittest
from src.business_case import SCENARIOS,evaluate
class TestBusinessCase(unittest.TestCase):
    def test_base_case(self):
        r=evaluate(SCENARIOS[1])
        self.assertEqual(r['annual_replaced_cloud_requests'],4320000)
        self.assertEqual(r['year_1_net_avoided_cost_usd'],-54080)
        self.assertAlmostEqual(r['break_even_adopters'],92592.59,places=2)
    def test_no_cloud_replacement(self):
        r=evaluate({**SCENARIOS[1],'share_replacing_cloud':0})
        self.assertEqual(r['annual_avoided_cost_usd'],0)
        self.assertIsNone(r['break_even_adopters'])
