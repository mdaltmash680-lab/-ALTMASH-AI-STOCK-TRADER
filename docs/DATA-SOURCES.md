# Data-source policy

| Source | Use | Limitations |
|---|---|---|
| Local OHLCV CSV | Reproducible research/backtests | User must verify provenance, adjustments, timezone and completeness |
| Yahoo Finance via optional yfinance | Convenience historical/daily data | May be delayed, rate-limited, revised or unavailable; not guaranteed real-time |

No API keys are embedded. No brokerage SDK, broker credentials, or order-routing integration is included. The initial release intentionally avoids live execution.
