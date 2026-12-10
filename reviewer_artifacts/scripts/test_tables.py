"""Independent checks for tied-rank statistics and recovered paper tables."""
import math,random,runpy,unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ordinal=runpy.run_path(str(ROOT/"scripts/rebuild_tables.py"))["ordinal"]
class StatisticalChecks(unittest.TestCase):
    def test_pair_reference_with_ties(self):
        rng=random.Random(42)
        for _ in range(100):
            x=[rng.randrange(5) for _ in range(16)]
            y=[rng.randrange(5) for _ in range(16)]
            c=d=tx=ty=0
            for i in range(len(x)):
                for j in range(i):
                    dx=x[i]-x[j];dy=y[i]-y[j]
                    c+=dx*dy>0;d+=dx*dy<0;tx+=dx==0;ty+=dy==0
            n0=len(x)*(len(x)-1)//2
            expected=(c-d)/math.sqrt((n0-tx)*(n0-ty))
            self.assertAlmostEqual(ordinal(x,y)["tau_b"],expected,places=12)
            self.assertAlmostEqual(ordinal(x,y)["gamma"],(c-d)/(c+d),places=12)
    def test_undefined_is_missing(self):
        self.assertIsNone(ordinal([],[])["tau_b"])
        self.assertIsNone(ordinal([1,1],[1,2])["tau_b"])
        self.assertIsNone(ordinal([1,1],[1,2])["gamma"])
    def test_recovered_paper_values(self):
        k=pd.read_csv(ROOT/"results/rebuilt/kendall_yearly_vs_master.csv")
        self.assertEqual(len(k),11)
        for row in k.itertuples():
            self.assertAlmostEqual(row.legacy_positional_tau,row.paper_tau,delta=.00005)
            self.assertAlmostEqual(row.matched_company_tau,row.legacy_positional_tau,places=9)
        g=pd.read_csv(ROOT/"results/rebuilt/official_grade_agreement.csv")
        for row in g[g.year>=2013].itertuples():
            self.assertAlmostEqual(row.tau_b_continuous_total,row.paper_tau,delta=.00005)
            self.assertAlmostEqual(row.gamma_continuous_total,row.paper_gamma,delta=.00005)
        row=g[g.year==2020].iloc[0]
        self.assertEqual(int(row.legacy_reported_n),925)
        self.assertEqual(int(row.valid_letter_n),913)
if __name__=="__main__":
    unittest.main(verbosity=2)
