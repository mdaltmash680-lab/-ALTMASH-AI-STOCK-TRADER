import math, unittest
from stocklab.validation import validate_universe
from stocklab.intraday import scan_intraday

def make_bars(n=180):
    rows=[]
    for i in range(n):
        close=40 + i*0.08 + math.sin(i/4)*0.25
        rows.append({"date":f"2025-{1+i//28:02d}-{1+i%28:02d}",
                     "open":close-0.03,"high":close+0.2,"low":close-0.2,
                     "close":close,"volume":300000+i*250})
    return rows

class ValidationTests(unittest.TestCase):
    def test_holdout_starts_after_warmup(self):
        report=validate_universe({"TEST":make_bars()})
        self.assertEqual(report["symbols_tested"],1)
        item=report["results"][0]
        self.assertEqual(item["train_bars_used_for_warmup"],126)
        self.assertEqual(item["out_of_sample_bars"],54)
    def test_short_series_reported_as_error(self):
        report=validate_universe({"SHORT":make_bars(60)})
        self.assertEqual(report["symbols_failed"],1)
    def test_bad_fraction_rejected(self):
        with self.assertRaises(ValueError):
            validate_universe({"TEST":make_bars()},test_fraction=0.8)
    def test_intraday_filter_uses_latest_session(self):
        rows=[]
        for day in ("2026-11-30","2026-12-01"):
            for i in range(35):
                close=20+i*0.05
                rows.append({"date":f"{day}T14:{i:02d}:00-05:00","open":close-0.01,
                             "high":close+0.1,"low":close-0.1,"close":close,
                             "volume":10000+i*100})
        result=scan_intraday("TEST",rows)
        self.assertEqual(result["session_date"],"2026-12-01")
        self.assertIn("signal",result)

if __name__ == "__main__": unittest.main()
