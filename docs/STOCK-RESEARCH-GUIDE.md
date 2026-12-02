# ALTMASH US Stock Research Guide

## Scope
This repository is for US-listed equities research and paper simulation. It does not connect to a broker, place orders, or provide investment advice.

## Data
- Local CSV is the reproducible option. Required columns: `date,open,high,low,close,volume`.
- Optional Yahoo Finance history: install `requirements-data.txt` and use the CLI. Public Yahoo data can be delayed, adjusted, incomplete, rate-limited, or unavailable. It is not an exchange-grade real-time feed.
- Daily bars only in this first research release. Premarket/after-hours and tick-level execution are not modeled.

## Install
```bash
python -m pip install -r requirements-data.txt
```
The core indicators, scanner, and backtester use Python standard library only.

## Run
```bash
python -m stocklab.cli scan AAPL --period 1y
python -m stocklab.cli backtest AAPL --period 5y
python -m stocklab.cli scan AAPL --csv data/AAPL.csv
python -m stocklab.cli backtest AAPL --csv data/AAPL.csv
```
Reports are written to `reports/`.

## Scanner
The rule-based watchlist score checks trend alignment (price > EMA20 > EMA50), RSI range, relative volume, recent momentum and EMA20 slope. Price and 20-day average dollar-volume filters screen illiquid names. A WATCH label is a research prompt, not a buy recommendation.

## Backtest assumptions
- Long-only; signal uses the previous completed daily close and entry is at the next bar open.
- Stop/target checks use daily high/low; if both touch on one bar, stop is assumed first (conservative).
- Commission and slippage are configurable basis points per side.
- Position size is limited by risk budget and maximum capital allocation.
- Final open position is marked to the last close and closed for reporting.
- Daily-bar simulations cannot establish actual fill quality. Results can be distorted by survivorship bias, symbol selection, corporate actions, missing bars, and overfitting.

## Validation checklist before trusting results
1. Use adjusted prices and verify split/dividend treatment.
2. Include delisted stocks to reduce survivorship bias.
3. Keep a strictly out-of-sample period; do not tune on it.
4. Test bull, bear, sideways, high-volatility and low-volatility regimes.
5. Stress costs at multiple levels and compare with buy-and-hold.
6. Paper-observe signals across multiple weeks; record discrepancies.
7. Never infer profitability from unit tests or a single ticker/backtest.


## Watchlist and price-level checks
The default universe is in `config/watchlist.txt`. Run `python -m stocklab.cli watchlist` to produce JSON and a mobile-friendly HTML report. A weekday GitHub Actions workflow stores an attempted daily report as a 14-day artifact. It does not send push notifications, and public data requests may be rate-limited.

Copy `config/price_alerts.example.json` to `config/price_alerts.json`, edit the levels, and run `python -m stocklab.cli alerts`. This checks the latest available daily close only. It is not an intraday alert service.
