---
name: trader-broker
description: >-
  Paper Portfolio Ledger. Displays proposed US-stock trades and records
  hypothetical fills in a local simulated portfolio. It has no broker
  connection, no order-placement tool, no approval bridge and no live-trading
  mode. Use only for simulation records after trader-risk has checked a
  proposal. Never connect Alpaca, Interactive Brokers or another brokerage.
argument-hint: "show | fill | log"
---

# trader-broker

## ALTMASH mode: simulation only

This module is a local paper ledger. It does not connect to a brokerage,
send orders, cancel orders, fetch account positions, or transmit money.
There is no command to approve or execute a trade.

**Do not add broker credentials or install a broker MCP server for this
repository. Do not turn a paper proposal into a live order.**

## Commands

Display proposals written by the budget module:

```bash
python3 "${CLAUDE_SKILL_DIR}/ticket.py" show
```

Record a hypothetical fill. This changes only the local paper portfolio:

```bash
python3 "${CLAUDE_SKILL_DIR}/ticket.py" fill --symbol TSLA --side buy --qty 2 --price 250
```

Display the local simulation history:

```bash
python3 "${CLAUDE_SKILL_DIR}/ticket.py" log
```

The default paper portfolio starts with $5,000 when no portfolio file exists.
Buys reduce simulated cash; sells require shares to exist and increase cash.
The ledger uses FIFO cost lots. It does not model commissions, taxes, partial
fills, market impact or slippage; use trader-timemachine and risk tools for
their own estimates, and do not mistake this ledger for a broker statement.

## Data files

| file | purpose |
| --- | --- |
| `trader/orders.json` | proposed orders shown by `show` |
| `trader/portfolio.json` | local simulated cash and holdings |
| `trader/state/paper.json` | hypothetical fills only |

## Safety guarantees

- No broker SDK or broker API is imported.
- No HTTP or network client is used by this module.
- No order-submission command exists. No `approve`, `result` or `flatten` command exists.
- A simulated fill is manually entered and clearly labelled SIMULATION.
- Insufficient simulated cash and insufficient shares are rejected.
- The module cannot confirm a real fill or the status of a real account.

## Workflow

1. Run scanner, news, entry, exit, time machine, budget and risk checks.
2. Read the risk result as a research/simulation result, not an instruction.
3. Run `show` to inspect the proposed hypothetical order.
4. If testing a scenario, use `fill` with a hypothetical quantity and price.
5. Review the local paper ledger with `log` and inspect portfolio.json.
6. Keep all real brokerage activity outside this repository.

**Not financial advice.** Day trading is high risk and simulated results do
not predict future performance. No signal is a guarantee and no trade is
placed by this project.
