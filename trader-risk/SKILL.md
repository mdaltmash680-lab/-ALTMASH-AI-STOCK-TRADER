---
name: trader-risk
description: >-
  Simulation Risk Checker. Reviews proposed US-stock scenarios against
  configured loss limits, position size, cash buffer, stops, reward/risk,
  trading windows, duplicate scenarios and the local paper ledger. It records
  PASS or BLOCK results for research and simulation only. It has no broker
  connection and cannot place, cancel or route orders. Use before reviewing a
  proposed scenario in trader-broker, or when checking configured risk limits.
argument-hint: "[path to orders.json]"
---

# trader-risk

## ALTMASH mode: simulation only

The Risk Checker evaluates hypothetical orders. A PASS means only that a
proposal meets the configured simulation rules. It is not a recommendation,
not a guarantee, and not permission to trade. Nothing is sent to a broker.

Run from the repository root:

```bash
python3 "${CLAUDE_SKILL_DIR}/check.py"
python3 "${CLAUDE_SKILL_DIR}/check.py" --json
python3 "${CLAUDE_SKILL_DIR}/check.py" --no-write
python3 "${CLAUDE_SKILL_DIR}/check.py" --now "2026-10-19 10:15"
```

The CLI refuses configurations that set `broker` to anything other than
`simulation` or `paper` to anything other than `true`.

## Files

| file | purpose |
| --- | --- |
| `trader/orders.json` | proposed scenarios from trader-budget |
| `trader/config.json` | risk limits and simulation mode |
| `trader/portfolio.json` | local paper cash and holdings |
| `trader/prices.json` | optional public market prices and timestamps |
| `trader/state/paper.json` | manually entered hypothetical fills |
| `trader/state/risk.json` | recorded verdicts and fingerprints |

## Main checks

- Format: symbol, side, quantity/notional, order type and bracket fields.
- Asset: US-stock or ETF ticker only; options are disabled by default.
- Short sales: disabled by default and sells cannot exceed simulated holdings.
- Size and position: minimum/maximum order and maximum position percentage.
- Cash: simulated buys must respect the cash buffer and available paper cash.
- Stop: a stop is required by default and must be on the correct side.
- Loss: estimated loss at the stop must fit the per-trade limit.
- Reward/risk: proposed reward must meet the configured minimum.
- Daily limits: simulated fills, max loss, trades and order counts.
- Time window: New York market hours, weekends and exchange holidays.
- Duplicate: repeated symbols and sides are flagged.

The configured defaults include a $50 max loss per trade, $150 max daily
loss, three entries per day, a 10% cash buffer, no short selling, no margin,
no options and a required stop. Adjust these only after understanding the
effect on the simulation.

## How to read results

- **PASS** means the hypothetical scenario met the configured checks.
- **BLOCK** means at least one configured rule was violated.
- **Warnings** identify missing or stale data and assumptions that the
  checker cannot fully verify.
- A missing max-loss value for a manually entered paper fill is not treated
  as a measured loss; the report warns that it cannot be counted.

A simulated fill is not an exchange fill. Public prices can be delayed,
incomplete or inaccurate. A stop price does not guarantee an exit at that
price, and this paper ledger does not model all commissions, taxes, spreads
or market impact.

## Workflow

1. Run scanner and news research for the selected symbol.
2. Check the entry condition and create an exit plan.
3. Use trader-timemachine to inspect historical and simulated outcomes.
4. Use trader-budget to calculate a hypothetical position size.
5. Run this risk checker and read every PASS, BLOCK and warning.
6. If desired, use trader-broker to record a hypothetical paper fill only.
7. Re-run the checks after changing any input or risk limit.

## Safety

- Education and tooling, not financial advice. A PASS is a simulation rules check, not a recommendation.
- ALTMASH supports simulation only (`"broker": "simulation"`, `"paper": true`).
- No module in this repository connects to a broker, places orders or sends money.
- No options, margin or short selling are enabled in the example configuration.
- Never add brokerage keys, passwords or tokens to this repository or to chat.
