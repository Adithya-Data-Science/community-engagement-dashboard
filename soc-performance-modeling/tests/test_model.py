import csv, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import build, simulate, generate, HEADER, ROOT
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.exe=build()
    def test_analytic(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'trace.csv'
            with path.open('w') as f:
                w=csv.writer(f,lineterminator='\n');w.writerow(HEADER);w.writerows([['a','test',0,'CPU',1800,12000,0],['b','test',0,'CPU',1800,12000,0]])
            rows,u=simulate(self.exe,path,(12000,12000,1))
            self.assertAlmostEqual(float(rows[0]['latency_us']),3)
            self.assertAlmostEqual(float(rows[1]['latency_us']),4)
            self.assertAlmostEqual(u['CPU'],.5)
    def test_repeatable_and_valid(self):
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'trace.csv';generate(t)
            first,u=simulate(self.exe,t,(18000,12000,1))
            self.assertEqual((first,u),simulate(self.exe,t,(18000,12000,1)))
            self.assertEqual(len(first),120)
            self.assertTrue(all(0<=x<=1 for x in u.values()))
            self.assertTrue(all(float(x['latency_us'])>=float(x['queue_us'])>=0 for x in first))
    def test_single_job_bandwidth(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'trace.csv'
            path.write_text(','.join(HEADER)+'\na,test,0,CPU,1800,12000,0\n')
            slow,_=simulate(self.exe,path,(12000,12000,1))
            fast,_=simulate(self.exe,path,(24000,24000,1))
            self.assertAlmostEqual(float(fast[0]['latency_us']),2)
            self.assertLess(float(fast[0]['latency_us']),float(slow[0]['latency_us']))
if __name__=='__main__': unittest.main()
