# ALTMASH AI Stock Trader - Safety Policy

## Operating mode

**Research and simulation only. No live trading.**

This repository is an adapted copy of
[Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill),
distributed under the MIT License. The upstream MIT license and attribution
are preserved.

## Mandatory rules

1. Do not connect Alpaca, Interactive Brokers, or any live brokerage account.
2. Do not store broker API keys, passwords, access tokens, or credentials in
   this repository, GitHub Actions, chat, or source files.
3. Do not call broker order-placement, cancellation, position-closing, or
   account-transfer APIs.
4. Keep all order examples as mock data. The `trader-broker` module is a
   local paper ledger only.
5. Do not interpret a scanner signal, risk PASS, or backtest as a guaranteed
   buy/sell recommendation.
6. Show market-data source, timestamp, and data-quality warnings where
   available.
7. Backtests must account for spread, slippage, fees and data limitations
   where supported. Historical performance is not a promise of future
   performance.

## What the paper ledger can do

- Display proposed trades from local JSON files.
- Record manually entered hypothetical fills in a local paper portfolio.
- Reject a hypothetical buy when simulated cash is insufficient.
- Reject a hypothetical sell when simulated shares are insufficient.
- Keep a local history marked `SIMULATION`.

It cannot connect to a broker, submit/cancel orders, fetch account positions,
or verify real fills. The basic paper ledger does not model commissions,
taxes, market impact, partial fills or slippage.

## Configuration

The example configuration sets `broker` to `simulation`, `paper` to
`true`, and disables short selling, margin and options. Do not add a broker
server to the example desktop configuration.

## Testing

Run the offline tests:

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the same suite on pushes and pull requests. A passing
test suite verifies code behavior, not investment performance or safety
against every possible future code change.

## License and attribution

The original project's MIT License is retained. This safety policy is an
ALTMASH project-level addition and does not change the upstream license.
