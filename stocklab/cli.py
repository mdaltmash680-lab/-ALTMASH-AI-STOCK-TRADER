"""Command line entry point for ALTMASH stock research."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
from .data import load_csv, fetch_yahoo
from .scanner import scan_symbol
from .backtest import run_backtest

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
    args = parser.parse_args()
    rows = load_csv(args.csv) if args.csv else fetch_yahoo(args.symbol, args.period, args.interval)
    if args.command == "scan":
        result = scan_symbol(args.symbol, rows)
        filename = f"{args.symbol.upper()}-scan.json"
    else:
        result = run_backtest(rows)
        filename = f"{args.symbol.upper()}-backtest.json"
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    target = out / filename
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved: {target}")

if __name__ == "__main__":
    main()
