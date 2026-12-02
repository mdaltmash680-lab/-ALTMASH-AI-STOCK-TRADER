"""Chronological out-of-sample validation across multiple symbols."""
from __future__ import annotations
from .backtest import run_backtest
from .data import validate_rows

def validate_universe(universe: dict[str, list[dict]], test_fraction: float = 0.30,
                      initial_cash: float = 10_000.0) -> dict:
    if not 0.15 <= test_fraction <= 0.5:
        raise ValueError("test_fraction must be between 0.15 and 0.50")
    results, errors = [], {}
    for symbol, raw_rows in universe.items():
        try:
            rows = validate_rows(raw_rows)
            split = round(len(rows) * (1.0 - test_fraction))
            if split < 55 or len(rows) - split < 20:
                raise ValueError("Need at least 55 warm-up bars and 20 out-of-sample bars")
            result = run_backtest(rows, initial_cash=initial_cash, start_index=split)
            results.append({
                "symbol": symbol.upper(),
                "train_bars_used_for_warmup": split,
                "out_of_sample_bars": len(rows) - split,
                "out_of_sample_start": rows[split]["date"],
                "out_of_sample_end": rows[-1]["date"],
                "return_pct": result["total_return_pct"],
                "buy_and_hold_return_pct": result["buy_and_hold_return_pct"],
                "excess_vs_buy_hold_pct_points": result["strategy_minus_buy_hold_pct_points"],
                "max_drawdown_pct": result["max_drawdown_pct"],
                "sharpe_daily_annualized": result["sharpe_daily_annualized"],
                "trade_count": result["trade_count"],
                "win_rate_pct": result["win_rate_pct"],
                "profit_factor": result["profit_factor"],
            })
        except Exception as exc:
            errors[symbol.upper()] = str(exc)
    returns = [x["return_pct"] for x in results]
    excess = [x["excess_vs_buy_hold_pct_points"] for x in results]
    return {
        "method": "Chronological holdout; first 70% used only for indicator warm-up, last 30% evaluated",
        "symbols_tested": len(results),
        "symbols_failed": len(errors),
        "median_oos_return_pct": _median(returns),
        "median_excess_vs_buy_hold_pct_points": _median(excess),
        "symbols_beating_buy_hold": sum(x > 0 for x in excess),
        "results": results,
        "errors": errors,
        "warning": "This is a simple holdout, not proof of a persistent edge. Universe selection, survivorship bias, corporate actions, market regimes and data quality can distort results. Do not use as a live-trading claim."
    }

def _median(values: list[float]):
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    return round(ordered[mid], 3) if len(ordered) % 2 else round((ordered[mid-1] + ordered[mid]) / 2, 3)
