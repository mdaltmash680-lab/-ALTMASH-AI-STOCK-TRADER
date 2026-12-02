"""Conservative intraday watch filter using public Yahoo bars; not a real-time feed."""
from __future__ import annotations
from .indicators import ema
from .data import validate_rows

def scan_intraday(symbol: str, raw_rows: list[dict], min_bars: int = 30) -> dict:
    rows = validate_rows(raw_rows)
    if len(rows) < min_bars:
        return {"symbol": symbol.upper(), "eligible": False, "reason": f"Need at least {min_bars} intraday bars"}
    # Restrict VWAP and volume comparison to the most recent session date.
    session = str(rows[-1]["date"])[:10]
    day = [r for r in rows if str(r["date"])[:10] == session]
    if len(day) < min_bars:
        return {"symbol": symbol.upper(), "eligible": False, "reason": "Not enough bars in latest session"}
    closes = [float(r["close"]) for r in day]
    volumes = [float(r["volume"]) for r in day]
    e9, e20 = ema(closes, 9), ema(closes, 20)
    total_volume = sum(volumes)
    vwap = (sum(((float(r["high"])+float(r["low"])+float(r["close"]))/3)*float(r["volume"])
                 for r in day) / total_volume) if total_volume else 0.0
    recent_avg = sum(volumes[-6:-1]) / max(1, len(volumes[-6:-1]))
    relative_volume = volumes[-1] / recent_avg if recent_avg else 0.0
    price = closes[-1]
    eligible = bool(e9[-1] is not None and e20[-1] is not None and price > vwap and e9[-1] > e20[-1])
    return {
        "symbol": symbol.upper(), "session_date": session, "eligible": eligible,
        "signal": "WATCH" if eligible and relative_volume >= 1.2 else "NO_SETUP",
        "price": round(price, 4), "session_vwap": round(vwap, 4),
        "ema9": round(e9[-1], 4) if e9[-1] is not None else None,
        "ema20": round(e20[-1], 4) if e20[-1] is not None else None,
        "relative_volume_last_bar": round(relative_volume, 2),
        "note": "Intraday watch filter only. Yahoo bars may be delayed, incomplete or rate-limited; not a trade instruction."
    }
