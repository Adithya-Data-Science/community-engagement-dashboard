import json
import unittest
from pathlib import Path
import numpy as np
from src.experiment import probabilities, valid_input, shift, selective, wilson
ROOT=Path(__file__).resolve().parents[1]
class TestModel(unittest.TestCase):
    def test_input_guard(self):
        for x in [np.zeros(64), np.ones(63),np.full(64,17),np.full(64,np.nan)]:
            self.assertFalse(valid_input(x))
        self.assertTrue(valid_input(np.ones(64)))
    def test_shift_no_wraparound(self):
        x=np.zeros((1,64)); x[0,7]=16; self.assertEqual(shift(x,dx=1).sum(),0)
        x[0,0]=16;self.assertEqual(shift(x,dx=1)[0,1],16)
    def test_artifact_parity(self):
        model=json.loads((ROOT/'web/model.json').read_text())
        examples=json.loads((ROOT/'web/examples.json').read_text())
        for example in examples:
            p=probabilities(example['pixels'],model)[0]
            self.assertAlmostEqual(p.sum(),1)
            self.assertEqual(int(p.argmax()),example['expected_prediction'])
            self.assertAlmostEqual(float(p.max()),example['expected_confidence'])
            for layer in model['layers']:
                self.assertTrue(all(-127<=w<=127 for row in layer['weights'] for w in row))
    def test_selective_metrics(self):
        r=selective(np.array([[.9,.1],[.6,.4]]),np.array([0,1]),.8)
        self.assertEqual(r['coverage'],.5);self.assertEqual(r['accepted_accuracy'],1)
    def test_interval(self):
        lo,hi=wilson(95,100);self.assertLess(lo,.95);self.assertGreater(hi,.95)
    def test_results_consistency(self):
        r=json.loads((ROOT/'results/metrics.json').read_text())
        self.assertEqual(sum(r['split'].values()),1797)
        self.assertEqual(sum(map(sum,r['confusion_matrix'])),r['split']['test'])
        self.assertEqual(r['models'][-1]['json_bytes'],(ROOT/'web/model.json').stat().st_size)
if __name__=='__main__':unittest.main()
