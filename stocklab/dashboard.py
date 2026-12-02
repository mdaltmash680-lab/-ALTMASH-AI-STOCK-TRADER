"""Dependency-free, mobile-friendly HTML report generator."""
from __future__ import annotations
import html
from pathlib import Path

def render_dashboard(results: list[dict]) -> str:
    rows = []
    for item in results:
        rows.append("<tr>" + "".join("<td>" + html.escape(str(item.get(key, "—"))) + "</td>"
                     for key in ("symbol", "signal", "score", "price", "rsi14", "relative_volume",
                                 "avg_dollar_volume_20d", "reason")) + "</tr>")
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ALTMASH US Stock Watchlist</title>
<style>
body{font:15px system-ui,sans-serif;margin:0;padding:18px;background:#f5f7fa;color:#172033}
main{max-width:1100px;margin:auto}h1{font-size:1.5rem}p{color:#4b5563}
.wrap{overflow-x:auto;background:white;border-radius:12px;padding:8px}
table{border-collapse:collapse;width:100%;min-width:760px}th,td{text-align:left;padding:10px;border-bottom:1px solid #e5e7eb}
th{background:#eef2f7}tr:last-child td{border:0}.notice{font-size:12px}
</style><main><h1>ALTMASH US Stock Watchlist</h1>
<p>Rules-based daily-bar research screen. A WATCH score is not a buy/sell instruction.</p>
<div class="wrap"><table><thead><tr><th>Symbol</th><th>Signal</th><th>Score</th><th>Price</th><th>RSI</th><th>Rel. volume</th><th>Avg $ volume (20d)</th><th>Note</th></tr></thead>
<tbody>""" + "".join(rows) + """</tbody></table></div>
<p class="notice">Data may be delayed, incomplete or unavailable. For research and paper simulation only; no broker connection or live execution.</p>
</main></html>"""

def write_dashboard(results: list[dict], path: str | Path) -> None:
    Path(path).write_text(render_dashboard(results), encoding="utf-8")
