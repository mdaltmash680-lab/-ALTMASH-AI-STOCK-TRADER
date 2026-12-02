"""Long-only daily-bar backtester with next-open entries and explicit trading costs."""
from __future__ import annotations
from math import sqrt
from .indicators import ema, rsi
from .data import validate_rows

def run_backtest(rows: list[dict], initial_cash: float = 10_000.0,
                 risk_per_trade: float = 0.01, max_allocation: float = 0.95,
                 stop_pct: float = 0.03, target_pct: float = 0.06,
                 commission_bps: float = 1.0, slippage_bps: float = 5.0, start_index: int = 0) -> dict:
    if len(rows) < 55:
        raise ValueError("Backtest needs at least 55 daily bars")
    if initial_cash <= 0 or not (0 < risk_per_trade <= 0.05) or not (0 < max_allocation <= 1):
        raise ValueError("Invalid capital or risk settings")
    if not (0 < stop_pct < 1 and target_pct > 0):
        raise ValueError("Invalid stop/target settings")
    if commission_bps < 0 or slippage_bps < 0:
        raise ValueError("Costs cannot be negative")
    rows = validate_rows(rows)
    if not isinstance(start_index, int) or start_index < 0 or start_index >= len(rows) - 1:\n        raise ValueError("start_index must leave at least two evaluation bars")\n    closes = [float(r["close"]) for r in rows]
    e20, e50, rs = ema(closes, 20), ema(closes, 50), rsi(closes, 14)
    cash, qty, entry, entry_date = float(initial_cash), 0.0, 0.0, None
    trades, equity = [], []
    costs_rate = (commission_bps + slippage_bps) / 10_000

    def close_position(date, raw_price, reason):
        nonlocal cash, qty, entry, entry_date
        fill = raw_price * (1 - slippage_bps/10_000)
        gross = qty * fill
        fee = gross * commission_bps/10_000
        cash += gross - fee
        pnl = (fill - entry) * qty - fee - (entry * qty * commission_bps/10_000)
        trades.append({"entry_date": entry_date, "exit_date": date, "entry": round(entry,4),
                       "exit": round(fill,4), "quantity": round(qty,6), "pnl": round(pnl,2),
                       "return_pct": round(pnl/(entry*qty)*100,3) if qty else 0, "reason": reason})
        qty, entry, entry_date = 0.0, 0.0, None

    for i, bar in enumerate(rows):
        date = str(bar["date"])\n        if i < start_index:\n            equity.append({"date": date, "equity": round(float(initial_cash), 2)})\n            continue
        op, hi, lo, cl = (float(bar[k]) for k in ("open","high","low","close"))
        if qty:
            stop, target = entry*(1-stop_pct), entry*(1+target_pct)
            if lo <= stop:
                close_position(date, min(op, stop), "stop")
            elif hi >= target:
                close_position(date, max(op, target), "target")
            elif i > 0 and e20[i-1] is not None and closes[i-1] < e20[i-1]:
                close_position(date, op, "ema_exit")
        # Only the previous completed daily bar can generate this session's entry.
        if not qty and i > 0 and e20[i-1] is not None and e50[i-1] is not None and rs[i-1] is not None:
            signal = closes[i-1] > e20[i-1] > e50[i-1] and 50 <= rs[i-1] <= 70
            if signal and op > 0:
                fill = op * (1 + slippage_bps/10_000)
                risk_budget = cash * risk_per_trade
                risk_qty = risk_budget / (fill * stop_pct)
                allocation_qty = cash * max_allocation / (fill * (1+costs_rate))
                qty = max(0.0, min(risk_qty, allocation_qty))
                if qty > 0:
                    entry = fill
                    entry_date = date
                    cash -= qty * fill + qty*fill*commission_bps/10_000
        equity.append({"date": date, "equity": round(cash + qty*cl, 2)})
    if qty:
        close_position(str(rows[-1]["date"]), float(rows[-1]["close"]), "end_of_test")
        equity[-1]["equity"] = round(cash, 2)

    first_fill = float(rows[start_index]["open"]) * (1 + slippage_bps/10_000)
    last_fill = float(rows[-1]["close"]) * (1 - slippage_bps/10_000)
    benchmark_qty = initial_cash / (first_fill * (1 + commission_bps/10_000))
    benchmark_final = benchmark_qty * last_fill * (1 - commission_bps/10_000)
    return {"initial_cash": round(initial_cash,2), "final_equity": round(cash,2),
            "buy_and_hold_final_equity": round(benchmark_final,2),
            "buy_and_hold_return_pct": round((benchmark_final/initial_cash-1)*100,3),
            "strategy_minus_buy_hold_pct_points": round((cash-benchmark_final)/initial_cash*100,3),
            "total_return_pct": round((cash/initial_cash-1)*100,3),
            "max_drawdown_pct": _max_drawdown(equity),
            "sharpe_daily_annualized": _sharpe(equity),
            "trade_count": len(trades),
            "win_rate_pct": round(100*sum(t["pnl"]>0 for t in trades)/len(trades),2) if trades else 0.0,
            "profit_factor": _profit_factor(trades),
            "cost_assumption_bps_per_side": commission_bps+slippage_bps,
            "trades": trades, "equity_curve": equity,
            "evaluation_start_index": start_index,\n            "warning": "Illustrative daily-bar simulation; not a forecast. No survivorship-bias, corporate-action, tax or intraday-fill guarantee."}

def _max_drawdown(points):
    peak, worst = 0.0, 0.0
    for p in points:
        value = float(p["equity"])
        peak = max(peak, value)
        if peak:
            worst = min(worst, value/peak-1)
    return round(worst*100,3)

def _sharpe(points):
    values = [float(p["equity"]) for p in points]
    returns = [values[i]/values[i-1]-1 for i in range(1,len(values)) if values[i-1]]
    if len(returns)<2:
        return 0.0
    mean = sum(returns)/len(returns)
    variance = sum((x-mean)**2 for x in returns)/(len(returns)-1)
    return round(mean/sqrt(variance)*sqrt(252),3) if variance>0 else 0.0

def _profit_factor(trades):
    gains = sum(max(0,t["pnl"]) for t in trades)
    losses = abs(sum(min(0,t["pnl"]) for t in trades))
    return round(gains/losses,3) if losses else (None if gains == 0 else "inf")
