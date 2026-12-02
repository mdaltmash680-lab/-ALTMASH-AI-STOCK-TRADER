# ALTMASH AI Stock Trader — Safety Policy

## Current operating mode

**Research and simulation only. No live trading.**

This repository is a copy/adaptation of [Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill), distributed under the MIT License. The upstream project includes an order-ticket workflow and instructions for connecting broker tools. Those instructions are not approved for this project.

## Rules for this repository

1. Do not connect Alpaca, Interactive Brokers, or any live brokerage account.
2. Do not store broker API keys, passwords, access tokens, or other credentials in this repository, GitHub Actions, chat, or source files.
3. Do not call broker order-placement, cancellation, position-closing, or account-transfer APIs.
4. Keep all order examples as mock data. Any future execution-like feature must be a local simulation with no broker network connection.
5. Display market-data timestamps, source, delayed/real-time status, and missing-data warnings.
6. Backtests must model fees, spread, slippage, and survivorship/look-ahead bias where applicable. Historical performance is not a promise of future results.
7. Treat every signal as research output, not a guaranteed buy/sell instruction. The user makes independent decisions.

## Important module warning

The copied `trader-broker/` folder is upstream code and documentation. Its Python ticket builder says it does not directly contact a broker, but its skill documentation describes external broker-tool workflows. **Do not install or use that broker skill as an execution agent.** It must be replaced with a simulation-only module and tested before any integration.

## License and attribution

The original project is MIT-licensed. Its original `LICENSE` file is preserved. This safety policy is an ALTMASH project-level addition and does not change the upstream license.
