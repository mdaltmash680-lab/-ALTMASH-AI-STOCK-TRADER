"""Small dependency-free technical indicators."""
from __future__ import annotations

def ema(values: list[float], period: int) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be positive")
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    seed = sum(values[:period]) / period
    out[period - 1] = seed
    alpha = 2 / (period + 1)
    current = seed
    for i in range(period, len(values)):
        current = values[i] * alpha + current * (1 - alpha)
        out[i] = current
    return out

def rsi(values: list[float], period: int = 14) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be positive")
    out: list[float | None] = [None] * len(values)
    if len(values) <= period:
        return out
    gains = [max(values[i] - values[i-1], 0.0) for i in range(1, len(values))]
    losses = [max(values[i-1] - values[i], 0.0) for i in range(1, len(values))]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    def value(g: float, l: float) -> float:
        if l == 0:
            return 100.0 if g > 0 else 50.0
        return 100 - 100 / (1 + g / l)
    out[period] = value(avg_gain, avg_loss)
    for i in range(period + 1, len(values)):
        j = i - 1
        avg_gain = (avg_gain * (period - 1) + gains[j]) / period
        avg_loss = (avg_loss * (period - 1) + losses[j]) / period
        out[i] = value(avg_gain, avg_loss)
    return out

def atr(rows: list[dict], period: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(rows)
    if period < 1:
        raise ValueError("period must be positive")
    trs = []
    for i, row in enumerate(rows):
        high, low = float(row["high"]), float(row["low"])
        prev = float(rows[i-1]["close"]) if i else float(row["close"])
        trs.append(max(high-low, abs(high-prev), abs(low-prev)))
    if len(trs) < period:
        return out
    current = sum(trs[:period]) / period
    out[period-1] = current
    for i in range(period, len(trs)):
        current = (current * (period-1) + trs[i]) / period
        out[i] = current
    return out
