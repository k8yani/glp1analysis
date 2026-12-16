"""Run python -m unittest. SciPy provides an independent Fisher reference."""
import unittest
try:
    from scipy.stats import fisher_exact, binomtest
except ModuleNotFoundError as exc:
    if exc.name != 'scipy':
        raise
    fisher_exact = binomtest = None
from research.glp1.analysis import N, M, calculate, fisher, wilson, difference


class Checks(unittest.TestCase):
    @unittest.skipIf(fisher_exact is None, "Requires SciPy")
    def test_exact(self):
        for row in calculate():
            a,b = int(row['drug']),int(row['placebo'])
            if row['table']=='4':
                ref = fisher_exact([[a,N-a],[b,M-b]]).pvalue
                self.assertAlmostEqual(row['fisher_p']/ref,1,places=7)
        self.assertEqual(fisher(0,0,3,5),1)
        self.assertAlmostEqual(fisher(9,8,10,10),1)

    @unittest.skipIf(binomtest is None, "Requires SciPy")
    def test_score(self):
        for a in (0,17,569,N):
            ref = binomtest(a,N).proportion_ci(method='wilson')
            for x,y in zip(wilson(a,N),ref):
                self.assertAlmostEqual(x,y,12)

    def test_difference(self):
        d,l,u = difference(569,701)
        for x,y in zip((-d,-u,-l),difference(701,569,M,N)):
            self.assertAlmostEqual(x,y,12)
        self.assertLess(l,d)
        self.assertLess(d,u)
        self.assertLess(u,0)

    def test_partition(self):
        rows = {r['id']:r for r in calculate()}
        rest = rows['remaining']
        self.assertEqual((rest['drug'],rest['placebo']),(581,546))
        self.assertLess(rest['lower'],0)
        self.assertGreater(rest['upper'],0)
        self.assertAlmostEqual(rows['gi']['per1000']+rest['per1000'],rows['stop']['per1000'])
