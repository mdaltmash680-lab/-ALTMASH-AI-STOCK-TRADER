# ALTMASH US Stock Research Guide

## Scope
This repository is for US-listed equities research and paper simulation. It does not connect to a broker, place orders, or provide investment advice.

## Data
- Local CSV is the reproducible option. Required columns: `date,open,high,low,close,volume`.
- Optional Yahoo Finance history: install `requirements-data.txt` and use the CLI. Public Yahoo data can be delayed, adjusted, incomplete, rate-limited, or unavailable. It is not an exchange-grade real-time feed.
- Daily bars are used for strategy backtests. A separate optional 5-minute Yahoo data scanner is available for intraday observation; Yahoo bars are not guaranteed real-time. Premarket/after-hours, tick-level execution and exchange-grade feeds are not modeled.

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


## Intraday watch scan
Install the optional Yahoo adapter and run:
```bash
python -m stocklab.cli intraday --period 5d --interval 5m
```
The filter looks at the latest session's VWAP, EMA9/EMA20 and last-bar relative volume. It creates a report only; it does not place orders or send push alerts. The manual GitHub Actions workflow can generate the same report artifact.

## Multi-symbol out-of-sample holdout
```bash
python -m stocklab.cli validate --period 5y
```
For each ticker, the first 70% of bars are indicator warm-up only and the final 30% is the test window. Each ticker is tested independently with a fresh starting balance; this is not a combined portfolio simulation. The report includes buy-and-hold comparison, drawdown, Sharpe estimate and trade count. A simple holdout does not remove survivorship bias or prove future profitability.

## Mobile report viewer
The installable PWA is in `webapp/`. Host it on HTTPS (such as GitHub Pages when enabled), open it on the phone, add it to the home screen, then import the `watchlist.json` artifact manually. It is a report viewer, not a live trading app or push-notification service.


## Optional webhook notifications
The alert CLI can POST matching threshold events to an HTTPS webhook when `ALTMASH_NOTIFY_URL` is set. The GitHub Actions alert workflow reads this value from the repository Actions secret with the same name. Configure a compatible notification endpoint yourself; never commit tokens or private URLs. The workflow is manual and is not a guaranteed real-time monitoring service.
