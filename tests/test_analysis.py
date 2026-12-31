import unittest
from src.analysis import ols,predict,read_rows,summarize
class TestForecast(unittest.TestCase):
    def test_exact_line(self):
        self.assertAlmostEqual(predict(ols([(2020,10),(2021,15),(2022,20)]),2023),25)
    def test_bounds(self):
        self.assertEqual(predict((0,100),2),100)
    def test_data(self):
        report=summarize(read_rows())
        self.assertEqual(len(report),8)
        self.assertTrue(all(len(s['forecast'])==3 and s['trend_error']>=0 for s in report.values()))
