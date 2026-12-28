import unittest, json
from pathlib import Path
from src.portfolio import load,validate,normalize,score,rank,optimize,scenario,sensitivity
ROOT=Path(__file__).resolve().parents[1]
class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load();cls.w={c['id']:c['weight'] for c in cls.data['criteria']};cls.c=cls.data['default_constraints']
    def test_input_integrity(self):
        self.assertEqual(len(self.data['opportunities']),6)
        self.assertTrue(validate(self.data))
    def test_weight_validation(self):
        self.assertAlmostEqual(sum(normalize(self.w).values()),1)
        for bad in ({'fit':0},{'fit':-1},{'fit':float('nan')}):
            with self.assertRaises(ValueError):normalize(bad)
    def test_score_and_scale_invariance(self):
        ink=self.data['opportunities'][0]
        self.assertAlmostEqual(score(ink,self.w),89)
        self.assertAlmostEqual(score(ink,{k:2*v for k,v in self.w.items()}),89)
    def test_baseline_exact(self):
        r=optimize(self.data,self.w,self.c)
        self.assertEqual(r['ids'],['ink','matter']);self.assertEqual(r['cost_kusd'],125)
        self.assertEqual(r['engineer_weeks'],20);self.assertAlmostEqual(r['score'],171)
        self.assertEqual(r['runner_up']['ids'],['matter','ocr'])
    def test_trivial_empty(self):
        for k in ['budget_kusd','engineer_weeks','max_projects']:
            self.assertEqual(optimize(self.data,self.w,{**self.c,k:0})['ids'],[])
    def test_constraints(self):
        r=optimize(self.data,self.w,{**self.c,'budget_kusd':300,'engineer_weeks':50,'max_sensitive':0,'minimum_risk_score':4})
        self.assertEqual(r['sensitive_count'],0)
        self.assertTrue(all(o['scores']['risk']>=4 for o in self.data['opportunities'] if o['id'] in r['ids']))
        self.assertLessEqual(r['cost_kusd'],300);self.assertLessEqual(r['engineer_weeks'],50)
    def test_invalid_constraints(self):
        with self.assertRaises(ValueError):optimize(self.data,self.w,{**self.c,'budget_kusd':-1})
    def test_deterministic_sensitivity(self):
        a=sensitivity(self.data,self.w,self.c,n=50,seed=42);b=sensitivity(self.data,self.w,self.c,n=50,seed=42)
        self.assertEqual(a,b);self.assertEqual(sum(a['portfolio_frequency'].values()),50)
    def test_results_match(self):
        saved=json.loads((ROOT/'results'/'analysis.json').read_text())
        for s in saved['scenarios'].values():
            self.assertEqual(scenario(self.data,s['weights'],s['constraints'])['portfolio'],s['portfolio'])
if __name__=='__main__':unittest.main()
