"""On-demand daily-close price-level checks; this module does not send push notifications."""
from __future__ import annotations

def evaluate_price_alerts(prices: dict[str, float], rules: dict[str, dict]) -> list[dict]:
    events = []
    for symbol, levels in rules.items():
        if symbol not in prices:
            continue
        price = float(prices[symbol])
        if price <= 0:
            continue
        above = levels.get("above")
        below = levels.get("below")
        if above is not None and price >= float(above):
            events.append({"symbol": symbol, "condition": "above_or_at", "level": float(above), "price": price})
        if below is not None and price <= float(below):
            events.append({"symbol": symbol, "condition": "below_or_at", "level": float(below), "price": price})
    return events
