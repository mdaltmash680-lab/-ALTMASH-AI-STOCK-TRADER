import math, unittest
from stocklab.indicators import ema, rsi, atr
from stocklab.scanner import scan_symbol
from stocklab.backtest import run_backtest
from stocklab.data import validate_rows
from stocklab.dashboard import render_dashboard
from stocklab.alerts import evaluate_price_alerts

def bars(n=100):
    out=[]
    for i in range(n):
        close=20+i*0.15+math.sin(i/3)*0.2
        out.append({"date":f"2025-{1+i//28:02d}-{1+i%28:02d}","open":close-0.05,
                    "high":close+0.3,"low":close-0.3,"close":close,"volume":200000+i*1000})
    return out

class StockLabTests(unittest.TestCase):
    def test_ema_seed_and_length(self):
        result=ema([1,2,3,4,5],3)
        self.assertEqual(len(result),5); self.assertIsNone(result[1]); self.assertEqual(result[2],2)
    def test_rsi_uptrend(self):
        result=rsi(list(range(1,30)),14)
        self.assertEqual(result[-1],100)
    def test_atr_positive(self):
        result=atr(bars(),14)
        self.assertGreater(result[-1],0)
    def test_scanner_output(self):
        result=scan_symbol("DEMO",bars())
        self.assertTrue(result["eligible"]); self.assertIn("score",result)
    def test_backtest_accounting_and_costs(self):
        result=run_backtest(bars(), commission_bps=2, slippage_bps=5)
        self.assertEqual(len(result["equity_curve"]),100)
        self.assertGreater(result["final_equity"],0)
        self.assertEqual(result["cost_assumption_bps_per_side"],7)
        self.assertIn("buy_and_hold_return_pct",result)
        self.assertIn("warning",result)
    def test_bad_rows_rejected(self):
        with self.assertRaises(ValueError):
            validate_rows([{"date":"x","open":10,"high":9,"low":8,"close":10,"volume":1}])
    def test_price_alert_rules(self):
        events=evaluate_price_alerts({"AAPL":255,"MSFT":90},{"AAPL":{"above":250},"MSFT":{"below":100}})
        self.assertEqual(len(events),2)
    def test_negative_costs_rejected(self):
        with self.assertRaises(ValueError):
            run_backtest(bars(), commission_bps=-1)
    def test_dashboard_escapes_untrusted_values(self):
        page=render_dashboard([{"symbol":"<script>","signal":"WATCH","score":80}])
        self.assertNotIn("<script>",page)
        self.assertIn("&lt;script&gt;",page)

if __name__ == "__main__":
    unittest.main()
