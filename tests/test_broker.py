import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from _load import load

ticket = load("trader-broker", "ticket")


class PaperLedger(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.portfolio = os.path.join(self.folder, "portfolio.json")
        self.state = os.path.join(self.folder, "paper.json")
        self.orders = os.path.join(self.folder, "orders.json")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.folder)

    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ticket.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_show_is_explicitly_simulation_only(self):
        with open(self.orders, "w", encoding="utf-8") as fh:
            json.dump({"orders": [{"symbol": "TSLA", "side": "buy", "qty": 2}]}, fh)
        code, output, _ = self.run_cli(["show", "--orders", self.orders])
        self.assertEqual(code, 0)
        self.assertIn("SIMULATION PROPOSALS ONLY", output)
        self.assertIn("NOTHING WILL BE SENT TO A BROKER", output)
        self.assertNotIn("place_stock_order", output)

    def test_hypothetical_buy_and_sell_update_local_portfolio(self):
        code, out, _ = self.run_cli(["fill", "--symbol", "TSLA", "--side", "buy", "--qty", "2",
                                     "--price", "100", "--portfolio", self.portfolio, "--state", self.state,
                                     "--date", "2026-12-02"])
        self.assertEqual(code, 0)
        self.assertIn("SIMULATED BUY", out)
        with open(self.portfolio, encoding="utf-8") as fh:
            portfolio = json.load(fh)
        self.assertEqual(portfolio["cash"], 4800)
        self.assertEqual(portfolio["positions"][0]["shares"], 2)
        code, _, _ = self.run_cli(["fill", "--symbol", "TSLA", "--side", "sell", "--qty", "1",
                                   "--price", "110", "--portfolio", self.portfolio, "--state", self.state,
                                   "--date", "2026-12-02"])
        self.assertEqual(code, 0)
        with open(self.portfolio, encoding="utf-8") as fh:
            portfolio = json.load(fh)
        self.assertEqual(portfolio["cash"], 4910)
        self.assertEqual(portfolio["positions"][0]["shares"], 1)

    def test_insufficient_cash_and_shares_are_rejected(self):
        code, _, err = self.run_cli(["fill", "--symbol", "TSLA", "--side", "buy", "--qty", "100",
                                     "--price", "100", "--portfolio", self.portfolio, "--state", self.state])
        self.assertEqual(code, 1)
        self.assertIn("insufficient simulated cash", err)
        code, _, err = self.run_cli(["fill", "--symbol", "TSLA", "--side", "sell", "--qty", "1",
                                     "--price", "100", "--portfolio", self.portfolio, "--state", self.state])
        self.assertEqual(code, 1)
        self.assertIn("only 0 shares", err)

    def test_no_live_execution_commands_exist(self):
        for command in ("approve", "result", "flatten"):
            with redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    ticket.main([command])
            self.assertEqual(raised.exception.code, 2)
        source = open(os.path.join(os.path.dirname(ticket.__file__), "ticket.py"), encoding="utf-8").read()
        self.assertNotIn("place_stock_order", source)
        self.assertNotIn("alpaca", source.lower())
        self.assertNotIn("ibkr", source.lower())


if __name__ == "__main__":
    unittest.main()
