"""Market-data adapters. Yahoo Finance is optional and may be delayed/rate-limited."""
from __future__ import annotations
import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED = ("date", "open", "high", "low", "close", "volume")

def load_csv(path: str | Path) -> list[dict[str, Any]]:
    rows = []
    with Path(path).open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV must have a header row")
        names = {name.lower().strip(): name for name in reader.fieldnames}
        missing = [name for name in REQUIRED if name not in names]
        if missing:
            raise ValueError("Missing CSV columns: " + ", ".join(missing))
        for raw in reader:
            row = {"date": raw[names["date"]]}
            for key in REQUIRED[1:]:
                row[key] = float(raw[names[key]])
            _validate_bar(row)
            rows.append(row)
    return validate_rows(rows)

def _validate_bar(row: dict[str, Any]) -> None:
    values = [float(row[k]) for k in ("open", "high", "low", "close", "volume")]
    if any(v < 0 for v in values) or min(values[:4]) <= 0:
        raise ValueError("OHLC prices must be positive and volume non-negative")
    if float(row["high"]) < max(float(row["open"]), float(row["close"]), float(row["low"])):
        raise ValueError("High is inconsistent with OHLC values")
    if float(row["low"]) > min(float(row["open"]), float(row["close"]), float(row["high"])):
        raise ValueError("Low is inconsistent with OHLC values")

def validate_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows:
        raise ValueError("No price bars supplied")
    clean = sorted(rows, key=lambda x: str(x["date"]))
    seen = set()
    for row in clean:
        _validate_bar(row)
        key = str(row["date"])
        if key in seen:
            raise ValueError("Duplicate bar date: " + key)
        seen.add(key)
    return clean

def fetch_yahoo(symbol: str, period: str = "2y", interval: str = "1d") -> list[dict[str, Any]]:
    """Fetch public Yahoo Finance history through yfinance; data is not guaranteed real-time."""
    if not symbol or not symbol.replace(".", "").replace("-", "").isalnum():
        raise ValueError("Invalid ticker symbol")
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("Install optional data dependency: pip install -r requirements-data.txt") from exc
    frame = yf.download(symbol.upper(), period=period, interval=interval, auto_adjust=True, progress=False, threads=False)
    if frame is None or frame.empty:
        raise ValueError(f"No Yahoo Finance data returned for {symbol}")
    if hasattr(frame.columns, "nlevels") and frame.columns.nlevels > 1:
        frame.columns = frame.columns.get_level_values(0)
    rows = []
    for index, item in frame.iterrows():
        rows.append({
            "date": index.isoformat(),
            "open": float(item["Open"]), "high": float(item["High"]),
            "low": float(item["Low"]), "close": float(item["Close"]),
            "volume": float(item["Volume"]),
        })
    return validate_rows(rows)
