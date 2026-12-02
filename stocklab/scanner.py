"""Rule-based US equity watchlist scanner; scores are research filters, not predictions."""
from __future__ import annotations
from .indicators import ema, rsi, atr

def scan_symbol(symbol: str, rows: list[dict], min_price: float = 5.0,
                min_avg_dollar_volume: float = 5_000_000) -> dict:
    if len(rows) < 55:
        return {"symbol": symbol.upper(), "eligible": False, "reason": "Need at least 55 daily bars"}
    rows = sorted(rows, key=lambda x: str(x["date"]))
    closes = [float(x["close"]) for x in rows]
    volumes = [float(x["volume"]) for x in rows]
    e20, e50, rs, ats = ema(closes, 20), ema(closes, 50), rsi(closes, 14), atr(rows, 14)
    price = closes[-1]
    avg_dollar = sum(closes[i]*volumes[i] for i in range(-20, 0))/20
    avg_vol = sum(volumes[-20:])/20
    rel_vol = volumes[-1]/avg_vol if avg_vol else 0.0
    if price < min_price or avg_dollar < min_avg_dollar_volume:
        return {"symbol": symbol.upper(), "eligible": False, "reason": "Price/liquidity filter failed",
                "price": round(price, 4), "avg_dollar_volume_20d": round(avg_dollar, 2)}
    score = 0
    score += 30 if e20[-1] and e50[-1] and price > e20[-1] > e50[-1] else 0
    score += 20 if rs[-1] is not None and 50 <= rs[-1] <= 70 else 0
    score += 20 if rel_vol >= 1.5 else (10 if rel_vol >= 1.2 else 0)
    score += 15 if closes[-1] > closes[-2] else 0
    score += 15 if e20[-1] and e20[-2] and e20[-1] > e20[-2] else 0
    return {"symbol": symbol.upper(), "eligible": True, "score": score,
            "price": round(price, 4), "rsi14": round(rs[-1], 2) if rs[-1] is not None else None,
            "ema20": round(e20[-1], 4), "ema50": round(e50[-1], 4),
            "relative_volume": round(rel_vol, 2), "avg_dollar_volume_20d": round(avg_dollar, 2),
            "atr14": round(ats[-1], 4) if ats[-1] is not None else None,
            "signal": "WATCH" if score >= 60 else "NO_SETUP",
            "note": "Daily-bar filter only; not an entry instruction."}

def scan_universe(universe: dict[str, list[dict]], **filters) -> list[dict]:
    results = [scan_symbol(symbol, rows, **filters) for symbol, rows in universe.items()]
    return sorted(results, key=lambda x: (x.get("eligible", False), x.get("score", -1)), reverse=True)
