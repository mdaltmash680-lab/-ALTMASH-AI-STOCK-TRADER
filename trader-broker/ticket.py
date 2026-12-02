#!/usr/bin/env python3
"""ALTMASH paper ledger. This module has no broker client and cannot place orders.

Commands:
  show  - display proposed orders as simulation-only ideas
  fill  - record a manually entered simulated fill in a local paper portfolio
  log   - show simulated fills

No network, broker SDK, approval bridge, or order-submission API is used.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import sys


class SimulationError(Exception):
    pass


ALPACA_FIELDS = ("symbol", "side", "qty", "notional", "type", "time_in_force", "limit_price",
                 "stop_price", "trail_price", "trail_percent", "extended_hours", "client_order_id",
                 "order_class", "take_profit_limit_price", "stop_loss_stop_price",
                 "stop_loss_limit_price", "advanced_instructions")


def fingerprint(order):
    """Stable identifier for a proposed scenario; this does not submit an order."""
    core = {key: order[key] for key in ALPACA_FIELDS if key in order and order[key] is not None}
    payload = json.dumps(core, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def read_json(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise SimulationError("%s: %s" % (path, exc))


def write_json(path, value):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(value, fh, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def positive_number(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise SimulationError("%s must be a number" % label)
    if not math.isfinite(number) or number <= 0:
        raise SimulationError("%s must be finite and greater than zero" % label)
    return number


def apply_simulated_fill(portfolio_path, symbol, side, qty, price, date):
    symbol = str(symbol).upper().strip()
    if not re.match(r"^[A-Z][A-Z0-9.-]{0,9}$", symbol):
        raise SimulationError("invalid US stock ticker")
    if side not in ("buy", "sell"):
        raise SimulationError("side must be buy or sell")
    qty = positive_number(qty, "quantity")
    price = positive_number(price, "price")
    portfolio = read_json(portfolio_path, {"cash": 5000.0, "positions": []})
    if not isinstance(portfolio, dict):
        raise SimulationError("portfolio must be a JSON object")
    cash = float(portfolio.get("cash", 0))
    positions = portfolio.setdefault("positions", [])
    position = next((p for p in positions if str(p.get("ticker", "")).upper() == symbol), None)
    gross = round(qty * price, 2)

    if side == "buy":
        if gross > cash + 1e-9:
            raise SimulationError("insufficient simulated cash: need %.2f, have %.2f" % (gross, cash))
        if position is None:
            position = {"ticker": symbol, "shares": 0.0, "lots": []}
            positions.append(position)
        lots = position.setdefault("lots", [])
        lots.append({"id": "%s-%d" % (symbol, len(lots) + 1), "date": date,
                     "shares": qty, "cost": gross})
        position["shares"] = round(float(position.get("shares", 0)) + qty, 6)
        portfolio["cash"] = round(cash - gross, 2)
    else:
        held = float(position.get("shares", 0)) if position else 0.0
        if held + 1e-9 < qty:
            raise SimulationError("cannot simulate selling %.6g %s: only %.6g shares are held" %
                                  (qty, symbol, held))
        remaining = qty
        for lot in sorted(position.get("lots", []), key=lambda item: item.get("date", "")):
            if remaining <= 1e-9:
                break
            lot_shares = float(lot.get("shares", 0))
            take = min(remaining, lot_shares)
            per_share = float(lot.get("cost", 0)) / lot_shares if lot_shares else 0
            lot["shares"] = round(lot_shares - take, 6)
            lot["cost"] = round(float(lot.get("cost", 0)) - per_share * take, 2)
            remaining -= take
        position["lots"] = [lot for lot in position.get("lots", []) if float(lot.get("shares", 0)) > 1e-9]
        position["shares"] = round(held - qty, 6)
        if position["shares"] <= 1e-9:
            positions.remove(position)
        portfolio["cash"] = round(cash + gross, 2)

    write_json(portfolio_path, portfolio)
    return portfolio


def cmd_show(args):
    doc = read_json(args.orders, None)
    if doc is None:
        raise SimulationError("no proposed orders at %s; run the scanner and budget tools first" % args.orders)
    orders = doc.get("orders", doc) if isinstance(doc, dict) else doc
    if not isinstance(orders, list) or not orders:
        raise SimulationError("there are no proposed orders to display")
    print("SIMULATION PROPOSALS ONLY - NOTHING WILL BE SENT TO A BROKER")
    for index, order in enumerate(orders, 1):
        symbol = str(order.get("symbol", "?")).upper()
        side = str(order.get("side", "?")).upper()
        amount = order.get("qty", order.get("notional", "?"))
        print("%d. %s %s %s | type=%s | time_in_force=%s" %
              (index, side, amount, symbol, order.get("type", "market"), order.get("time_in_force", "day")))
        if order.get("why"):
            print("   Note: %s" % order["why"])
    print("No approval step exists. Use fill only to record a hypothetical paper fill.")
    return 0


def cmd_fill(args):
    date = args.date or datetime.date.today().isoformat()
    portfolio = apply_simulated_fill(args.portfolio, args.symbol, args.side, args.qty, args.price, date)
    state = read_json(args.state, {"fills": []})
    fill_record = {
        "date": date, "symbol": args.symbol.upper(), "side": args.side,
        "qty": float(args.qty), "price": float(args.price),
        "gross": round(float(args.qty) * float(args.price), 2),
        "mode": "SIMULATION", "status": "filled"
    }
    state.setdefault("fills", []).append(fill_record)
    state.setdefault("orders", []).append(dict(fill_record))
    write_json(args.state, state)
    print("SIMULATED %s: %s %s at %.2f. No broker was contacted." %
          (args.side.upper(), args.qty, args.symbol.upper(), float(args.price)))
    print("Simulated cash: %.2f" % float(portfolio.get("cash", 0)))
    return 0


def cmd_log(args):
    state = read_json(args.state, {"fills": []})
    fills = state.get("fills", [])
    if not fills:
        print("No simulated fills recorded.")
        return 0
    for item in fills:
        print("%s %s %s %s at %s (%s)" %
              (item.get("date", ""), item.get("side", "").upper(), item.get("qty", ""),
               item.get("symbol", ""), item.get("price", ""), item.get("mode", "SIMULATION")))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="ALTMASH simulation-only paper portfolio ledger")
    sub = parser.add_subparsers(dest="command")
    show = sub.add_parser("show", help="display proposed orders without sending them")
    show.add_argument("--orders", default="trader/orders.json")
    fill = sub.add_parser("fill", help="record a hypothetical fill in the local paper portfolio")
    fill.add_argument("--symbol", required=True)
    fill.add_argument("--side", choices=("buy", "sell"), required=True)
    fill.add_argument("--qty", required=True)
    fill.add_argument("--price", required=True)
    fill.add_argument("--date")
    fill.add_argument("--portfolio", default="trader/portfolio.json")
    fill.add_argument("--state", default="trader/state/paper.json")
    log = sub.add_parser("log", help="show local simulated fills")
    log.add_argument("--state", default="trader/state/paper.json")
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    try:
        return {"show": cmd_show, "fill": cmd_fill, "log": cmd_log}[args.command](args)
    except (SimulationError, OSError, ValueError) as exc:
        print("paper.py: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
