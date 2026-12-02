"""Command line entry point for ALTMASH stock research."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .data import load_csv, fetch_yahoo
from .scanner import scan_symbol, scan_universe
from .backtest import run_backtest
from .dashboard import write_dashboard
from .alerts import evaluate_price_alerts

def main():
    parser = argparse.ArgumentParser(description="ALTMASH US stock research (simulation only)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("scan", "backtest"):
        p = sub.add_parser(name)
        p.add_argument("symbol")
        p.add_argument("--csv", help="Use a local OHLCV CSV instead of Yahoo Finance")
        p.add_argument("--period", default="2y")
        p.add_argument("--interval", default="1d")
        p.add_argument("--output", default="reports")
    a = sub.add_parser("alerts", help="Check configured price levels against latest daily closes")
    a.add_argument("--rules", default="config/price_alerts.json")
    a.add_argument("--period", default="5d")
    a.add_argument("--output", default="reports")
    w = sub.add_parser("watchlist", help="Scan a list of US ticker symbols")
    w.add_argument("--tickers", default="config/watchlist.txt")
    w.add_argument("--period", default="6mo")
    w.add_argument("--output", default="reports")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    if args.command == "alerts":
        rules_path = Path(args.rules)
        if not rules_path.exists():
            raise SystemExit("Create config/price_alerts.json using config/price_alerts.example.json")
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        prices, errors = {}, {}
        for symbol in rules:
            if symbol.startswith("_"):
                continue
            try:
                prices[symbol] = fetch_yahoo(symbol, args.period, "1d")[-1]["close"]
            except Exception as exc:
                errors[symbol] = str(exc)
        events = evaluate_price_alerts(prices, rules)
        payload = {"events": events, "latest_daily_closes": prices, "data_errors": errors,
                   "note": "On-demand daily-close check only; no background or push notification."}
        target = out / "price-alerts.json"
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(json.dumps(payload, indent=2))
        print(f"Saved: {target}")
        return
    if args.command == "watchlist":
        symbols = [x.strip().upper() for x in Path(args.tickers).read_text(encoding="utf-8").splitlines()
                   if x.strip() and not x.strip().startswith("#")]
        universe, errors = {}, {}
        for symbol in symbols:
            try:
                universe[symbol] = fetch_yahoo(symbol, args.period, "1d")
            except Exception as exc:
                errors[symbol] = str(exc)
        results = scan_universe(universe)
        payload = {"results": results, "data_errors": errors,
                   "note": "Rules-based daily watchlist; not a recommendation or real-time feed."}
        (out / "watchlist.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        write_dashboard(results, out / "watchlist.html")
        print(json.dumps(payload, indent=2))
        print(f"Saved: {out / 'watchlist.html'}")
        return
    rows = load_csv(args.csv) if args.csv else fetch_yahoo(args.symbol, args.period, args.interval)
    if args.command == "scan":
        result = scan_symbol(args.symbol, rows)
        filename = f"{args.symbol.upper()}-scan.json"
    else:
        result = run_backtest(rows)
        filename = f"{args.symbol.upper()}-backtest.json"
    target = out / filename
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved: {target}")

if __name__ == "__main__":
    main()
