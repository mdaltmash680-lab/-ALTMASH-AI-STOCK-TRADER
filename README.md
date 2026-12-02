# ALTMASH AI Stock Trader

US-stock research and trading-strategy simulation toolkit, adapted from
[Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill).
The original MIT License is preserved.

> [!IMPORTANT]
> **Simulation only.** This repository does not support live brokerage
> connections or real order placement. Never add broker API keys, broker MCP
> servers, or live-trading credentials. Signals and backtests are not
> recommendations and do not guarantee results.

Read [ALTMASH-SAFETY.md](ALTMASH-SAFETY.md) before use.

## What it includes

Eleven focused tools for US-listed stocks:

| Module | Purpose |
| --- | --- |
| trader-scanner | Scans a US-stock universe for configurable chart setups |
| trader-news | Collects company headlines and SEC filing information |
| trader-entry | Checks completed bars for an entry condition |
| trader-exit | Calculates a proposed stop, target and reward/risk |
| trader-timemachine | Replays historical bars and simulated outcomes |
| trader-budget | Sizes hypothetical positions against configured limits |
| trader-risk | Checks proposed scenarios against risk rules |
| trader-broker | Local paper portfolio ledger only; no broker connectivity |
| trader-alerts | Tracks local price and plan alerts |
| trader-analyst | Summarizes company filings and financial facts |
| trader-pelosi | Parses publicly disclosed congressional trade reports |

The project targets US stocks and ETFs. It is not a Forex trading bot and
should not be connected to the separate ALTMASH Forex project.

## Requirements

- Python 3.8 or newer
- Internet access for live public market/news data
- No paid API key is required for the basic public-data tools
- Tests use local fixtures and run offline

## Quick start

Clone the repository and copy the example configuration:

```bash
git clone https://github.com/mdaltmash680-lab/-ALTMASH-AI-STOCK-TRADER.git
cd -ALTMASH-AI-STOCK-TRADER
cp trader-budget/config.example.json trader/config.json
```

Run the modules from the repository root so their default `trader/` paths
resolve correctly.

## Typical research workflow

```text
scanner -> news -> entry -> exit -> time machine -> budget -> risk
                                                        |
                                             paper ledger (optional)
```

Example commands:

```bash
python3 trader-scanner/scan.py universe
python3 trader-scanner/scan.py daily
python3 trader-scanner/scan.py orb --at 10:15
python3 trader-news/news.py --tickers TSLA --hours 12
python3 trader-entry/entry.py check TSLA --setup orb
python3 trader-exit/exit.py plan --symbol TSLA --entry 250 --setup level --stop pct:1 --target 2R --write
python3 trader-timemachine/timemachine.py run --write
python3 trader-budget/size.py --write
python3 trader-risk/check.py
python3 trader-broker/ticket.py show
```

To record a hypothetical fill in the local paper portfolio:

```bash
python3 trader-broker/ticket.py fill --symbol TSLA --side buy --qty 2 --price 250
python3 trader-broker/ticket.py log
```

The paper ledger starts with the configured budget (or $5,000 if no portfolio
file exists). It updates local JSON files only. It does not connect to a
broker, send/cancel orders, or confirm real fills. Its basic ledger does not
include commissions, taxes, partial fills or slippage.

## Configuration

Edit `trader/config.json` after copying the example. Important defaults:

- `broker`: `simulation`
- `paper`: `true`
- `allow_short`: `false`
- `allow_margin`: `false`
- `allow_options`: `false`
- `require_stop`: `true`
- `max_loss_per_trade_usd`: $50
- `max_daily_loss_usd`: $150

Change risk limits only after understanding what each one controls. A passing
risk check means only that the proposed scenario met the configured rules; it
does not mean the trade is safe or likely to profit.

## Tests

Run the full offline test suite:

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the same suite on pushes and pull requests.

## Data and limitations

- Yahoo Finance endpoints are unofficial and may be delayed, incomplete,
  rate-limited or unavailable.
- SEC and public disclosure data can be amended or published late.
- Historical data may contain survivorship bias, missing bars or corporate
  action issues.
- Backtests and Monte Carlo replays depend on assumptions and are not
  forecasts.
- Stops cannot guarantee a fill at the requested price during gaps or fast
  markets.
- No strategy can guarantee a profit. Day trading can result in substantial
  losses.

## License and attribution

The original upstream project is MIT-licensed. The original `LICENSE` file
is retained. This repository is an adapted copy; see the upstream project for
the original author and project history.

**Not financial advice.** Use this software for education, research and
simulation only.
