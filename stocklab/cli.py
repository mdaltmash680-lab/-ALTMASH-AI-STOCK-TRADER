"""Command line entry point for ALTMASH US stock research."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .data import load_csv, fetch_yahoo
from .scanner import scan_symbol, scan_universe
from .intraday import scan_intraday
from .validation import validate_universe
from .backtest import run_backtest
from .dashboard import write_dashboard
from .alerts import evaluate_price_alerts
from .notify import send_alert_webhook

def _symbols(path):
    return [x.strip().upper() for x in Path(path).read_text(encoding="utf-8").splitlines()
            if x.strip() and not x.strip().startswith("#")]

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
    for name, period, interval in (("intraday", "5d", "5m"), ("validate", "5y", "1d")):
        p = sub.add_parser(name)
        p.add_argument("--tickers", default="config/watchlist.txt")
        p.add_argument("--period", default=period)
        p.add_argument("--interval", default=interval)
        p.add_argument("--output", default="reports")
    a = sub.add_parser("alerts", help="Check configured levels against latest available bars")
    a.add_argument("--rules", default="config/price_alerts.json")
    a.add_argument("--period", default="5d")
    a.add_argument("--interval", default="1d", help="Use 5m for latest available intraday-bar checks")
    a.add_argument("--output", default="reports")
    w = sub.add_parser("watchlist", help="Scan a list of US ticker symbols on daily bars")
    w.add_argument("--tickers", default="config/watchlist.txt")
    w.add_argument("--period", default="6mo")
    w.add_argument("--output", default="reports")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    if args.command == "validate":
        universe, errors = {}, {}
        for symbol in _symbols(args.tickers):
            try:
                universe[symbol] = fetch_yahoo(symbol, args.period, args.interval)
            except Exception as exc:
                errors[symbol] = str(exc)
        report = validate_universe(universe)
        report["data_fetch_errors"] = errors
        target = out / "out-of-sample-validation.json"
        target.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        print(f"Saved: {target}")
        return

    if args.command == "intraday":
        results, errors = [], {}
        for symbol in _symbols(args.tickers):
            try:
                results.append(scan_intraday(symbol, fetch_yahoo(symbol, args.period, args.interval)))
            except Exception as exc:
                errors[symbol] = str(exc)
        payload = {"results": results, "data_errors": errors,
                   "note": "Public Yahoo intraday bars are not guaranteed real-time; no execution or push alerts."}
        target = out / "intraday-watchlist.json"
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(json.dumps(payload, indent=2))
        print(f"Saved: {target}")
        return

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
                prices[symbol] = fetch_yahoo(symbol, args.period, args.interval)[-1]["close"]
            except Exception as exc:
                errors[symbol] = str(exc)
        events = evaluate_price_alerts(prices, rules)
        notification = send_alert_webhook(events)
        payload = {"events": events, "notification": notification, "latest_available_closes": prices, "data_errors": errors,
                   "interval": args.interval,
                   "note": "On-demand check only; Yahoo data may be delayed. Optional HTTPS webhook notification is sent only when ALTMASH_NOTIFY_URL is configured."}
        target = out / "price-alerts.json"
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(json.dumps(payload, indent=2))
        print(f"Saved: {target}")
        return

    if args.command == "watchlist":
        universe, errors = {}, {}
        for symbol in _symbols(args.tickers):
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
