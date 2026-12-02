# ALTMASH AI Stock Trader

US-stock research and trading-strategy simulation toolkit, adapted from
[Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill).
The original MIT License is preserved.

> [!IMPORTANT]
> **Simulation and research only.** This repository has no broker connection or real order placement. Never add broker API keys or live-trading credentials. Signals and backtests are not recommendations and do not guarantee results.

Read [ALTMASH-SAFETY.md](ALTMASH-SAFETY.md) before use.

## What it includes

Eleven research skills from the upstream project plus a new dependency-light Python toolkit:

- US-stock scanner skills, company news and SEC filing research
- Entry/exit planning, risk sizing and local paper ledger
- Technical indicators (EMA, RSI, ATR), liquidity and relative-volume filters
- Daily watchlist scanner and mobile-friendly HTML report
- Long-only historical backtester with next-open entries, stop/target rules, commission and slippage assumptions
- Offline unit tests and GitHub Actions validation

The project targets US stocks and ETFs. It is not a Forex bot and should not be connected to the separate ALTMASH Forex project.

## Quick start

Python 3.10+:

```bash
python -m unittest discover -s tests -v
python -m pip install -e .
```

For optional Yahoo Finance historical data:

```bash
python -m pip install -r requirements-data.txt
```

Yahoo Finance via yfinance is an unofficial public data source. It may be delayed, rate-limited, incomplete or unavailable; it is not an exchange-grade real-time feed.

## Stock research commands

```bash
# Scan one ticker
python -m stocklab.cli scan AAPL --period 1y

# Backtest one ticker (daily bars)
python -m stocklab.cli backtest AAPL --period 5y

# Scan tickers listed in config/watchlist.txt
python -m stocklab.cli watchlist --period 6mo

# Check configured daily-close price levels (copy the example JSON first)
cp config/price_alerts.example.json config/price_alerts.json
python -m stocklab.cli alerts

# Use your own OHLCV CSV (date,open,high,low,close,volume)
python -m stocklab.cli backtest AAPL --csv data/AAPL.csv
```

Watchlist outputs are saved in `reports/watchlist.json` and `reports/watchlist.html`. The HTML report is suitable for opening in a mobile browser. The initial watchlist is illustrative and can be edited. A weekday GitHub Actions workflow also attempts to generate a daily report and store it as a 14-day artifact; Yahoo data can fail or be rate-limited. It does not send phone notifications.

Price-level checks compare the latest available daily close with your configured thresholds. They are on-demand checks, not intraday alerts or push notifications. Backtest reports compare the strategy with a simple buy-and-hold benchmark using the same stated cost assumptions.

## Backtest design and limitations

- Long-only; signals use the previous completed daily close and entries occur at the next bar open.
- Stop/target checks use daily high/low; if both touch in one daily bar, stop is assumed first.
- Commission and slippage are explicit basis-point assumptions.
- Position size is limited by a per-trade risk budget and maximum capital allocation.
- Daily bars do not model premarket, after-hours, queue position, partial fills or actual broker execution.
- Results do not automatically correct survivorship bias, missing data, corporate-action errors, taxes or overfitting.
- Validate on multiple tickers and strictly out-of-sample periods before drawing conclusions.

## Original skill workflow

```text
scanner -> news -> entry -> exit -> time machine -> budget -> risk
                                                        |
                                             local paper ledger
```

Run the original skills from the repository root. Tests are offline and GitHub Actions runs them on Python 3.10, 3.11 and 3.12.

**Not financial advice.** Day trading can result in substantial losses. Use this software for education, research and simulation only.
