# DEX SMA Trading Bot

A deterministic, sheet-driven paper-trading program for spot longs on DEX pairs. Configuration lives in a spreadsheet the process reloads on its own. Market prices and aggregator quotes are read from public APIs. No model chooses trades.

This public repository is a **portfolio snapshot**. It shows the architecture, adapters, config schema, operator controls, and tests. The production entry, exit, take-profit, attempt, and indicator-alignment rules are **not included**. Those modules are replaced by explicit stubs so this tree cannot be copied as a working strategy. See [LICENSE](LICENSE) — all rights reserved.

Paper mode is the default. The engine never loads a wallet key and never builds, signs, or sends a transaction.

## Features

- **Sheet-driven config** — strategies and settings reload automatically; enable, pause, or edit a row without restarting the process
- **Multi-chain** — Solana, Base, Ethereum, Arbitrum, and Robinhood Chain in the chain registry
- **Paper mode** — simulated fills from live read-only quotes (Jupiter on Solana, KyberSwap on EVM)
- **Telegram controls** — live commands in one private group (status, pause, kill switch, manual take profit); alerts tagged `[PAPER]` (token supplied only via environment)
- **Supervisor** — keeps the process up and restarts it if the heartbeat file goes stale
- **Auto-bridge (planned)** — when a fill would need funds on another chain, pick the cheaper of supported bridge routes (for example Relay or Across)
- **Structured logs** — every paper fill (or skip) is appended to a trade CSV; alerts go to a log and, optionally, Telegram

## Architecture

```mermaid
flowchart LR
  Sheet[Google Sheet / local CSV] --> Loader[Sheet loader]
  TG[Telegram commands] --> Engine
  Loader --> Engine[Engine loop]
  Engine --> Prices[Price feed]
  Prices --> DS[DEX Screener API]
  Engine --> Indicators[Indicator feed]
  Engine --> Strategy[Strategy interface]
  Strategy --> Engine
  Engine --> Quotes[Quote adapters]
  Quotes --> Jupiter[Jupiter]
  Quotes --> Kyber[KyberSwap]
  Engine --> Bridge[Bridge planner]
  Engine --> Store[State store]
  Engine --> Logs[Trade log and alerts]
```

The public tree ships a `BuyNever` example strategy and a stub indicator feed. A private checkout replaces those two modules with the production implementations. The rest of the pipeline — config, feeds, quotes, state, logging, supervisor — is shared.

```
Config reload  →  resolve pair  →  poll price  →  ask strategy  →  quote  →  paper fill  →  persist + log
```

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.11+, standard library only |
| Config | Google Sheets (public CSV export) or local CSV / YAML-like settings file |
| Live price | DEX Screener pairs API |
| Indicators | Stub in this repo; production uses pool OHLCV from a public market-data API |
| Solana quotes | Jupiter quote API (read-only) |
| EVM quotes | KyberSwap aggregator routes API (GET only) |
| Alerts / commands | Telegram Bot API |
| Process | Bash supervisor with a heartbeat file |
| Bridging | Planned: compare Relay and Across style quotes, pick the cheaper route |

## Project layout

```
.
├── run_bot.py              # entry point
├── scripts/                # start, stop, status, supervisor
├── examples/               # sample settings and strategy rows
├── bot/
│   ├── app.py              # engine loop (orchestration only)
│   ├── strategy/           # Strategy interface + BuyNever example
│   ├── feeds/              # live price + stub indicator feed
│   ├── quotes/             # Jupiter and KyberSwap adapters
│   ├── sheet/              # loader + schema
│   ├── store/              # durable state and status snapshots
│   ├── logging/            # trade CSV and alerts
│   ├── telegram/           # command parser
│   └── bridge/             # auto-bridge planner (interface)
└── tests/                  # offline unit tests
```

## Config schema

The loader accepts a strategies table with **generic column names** (a Google Sheet or the example CSV). Production column letters are irrelevant; only these names matter.

### Strategies

| Column | Meaning |
|---|---|
| `status` | `Enabled`, `Paused`, or `Example` (watched, not traded) |
| `strategy_name` | Human label used in logs and Telegram (`/tp` refers to this name) |
| `contract_address` | Token being traded |
| `chart_url` | Public pair chart URL |
| `pair_address` | Liquidity-pool / pair address |
| `direction` | `LONG` in v1 (spot only) |
| `entry_timeframe` | Chart timeframe for the entry indicator (`1h`, `4h`, `1d`, …) |
| `entry_ma_period` | Entry moving-average period |
| `position_size_usd` | Notional size of each entry, in USD |
| `max_attempts` | Cap on entries for this row |
| `leverage` | Must be `1` in v1 |
| `tpN_type` | Take-profit slot `1`–`5`: `percentage` or `moving_average` |
| `tpN_profit_pct` | Target profit percent (percentage slots) |
| `tpN_ma_timeframe` | Indicator timeframe (moving-average slots) |
| `tpN_ma_period` | Indicator period (moving-average slots) |
| `tpN_close_pct` | Percent of the original position to close at that slot |
| `max_slippage_pct` | Per-row slippage cap versus the signal price |
| `max_basis_pct` | Optional extra basis cap |
| `reset_attempts` | Operator flag to clear a row's counters |
| `notes` | Free text; ignored by the engine |

### Settings

| Key | Meaning |
|---|---|
| `trading_mode` | `Paper` (default) or `Live` (live path is not in this snapshot) |
| `kill_switch` | When on, new entries are blocked |
| `telegram_alerts_enabled` | `TRUE` / `FALSE` |
| `telegram_chat_id` | Destination chat (the bot token is **never** read from the sheet) |
| `default_max_slippage_pct` | Fallback when a row leaves slippage blank |
| `solana_gas_reserve` | SOL kept back for fees |
| `ethereum_gas_reserve` | ETH kept back on L1 |
| `l2_gas_reserve` | ETH kept back on each L2 |
| `eth_max_gas_usd` | Skip an L1 trade if quoted gas exceeds this USD cap |

A token or private key in the sheet is ignored. Copy `examples/settings.example.yaml` and `examples/strategies.example.csv` to get started without a sheet.

## Telegram

The paper bot long-polls the Telegram Bot API. Commands are accepted only from one configured group chat, from any member of that group. The `/command@BotUsername` form is also accepted (Telegram adds the mention when more than one bot is in the group).

The bot token is supplied only via the `TELEGRAM_BOT_TOKEN` environment variable, never from the config sheet, and is never logged.

### Commands

Anyone in the configured group can run every command.

| Command | Effect |
|---|---|
| `/status` | Paper mode, pause and kill overrides, and each strategy row |
| `/pause` | Block new paper entries; does not close open positions |
| `/resume` | Clear the pause override |
| `/kill` | Bot-side kill switch: block new entries, do not close positions |
| `/unkill` | Clear the bot-side kill switch (the sheet `kill_switch` still applies if it is ON) |
| `/tp NAME PCT` | Manual take profit of `PCT`% of the remaining position (`100` closes it). Example: `/tp EXAMPLE 50`. A manual `/tp` counts as a take profit. |
| `/help` | List these commands |

Command parsing and this help text are in this tree. How a manual `/tp` interacts with the rest of a row's lifecycle is part of the private strategy and is not included.

### Alerts

Alerts are prefixed with `[PAPER]` and are sent for entries, exits, take profits, skipped entries, chart failures, and validation problems. Examples with fake values:

```
[PAPER] PAPER BUY EXAMPLE row 3 attempt 1/3: $100 at $1.2500 (chart $1.2490, slip 0.08%, Jupiter)
[PAPER] PAPER TP1 EXAMPLE row 3: sold 40 at $1.5000 for $60.00 (P&L +$10.00).
[PAPER] PAPER EXIT EXAMPLE row 3: sold 40 at $1.1000 for $44.00 (P&L -$6.00).
[PAPER] PAPER BUY EXAMPLE row 3: SKIPPED — quoted fill is 0.9% through the $1.2490 chart price, above the 0.5% slippage cap.
[PAPER] Row 3 EXAMPLE: chart data unavailable (no live price). Open positions are left in place; new entries are skipped until the chart is back.
[PAPER] Row 3 EXAMPLE has a validation problem and will not enter: pair address does not match the chart URL.
```

## Run

Python 3.11 or newer. No third-party packages.

```bash
python3 -m unittest discover -s tests -v
./scripts/start.sh      # supervisor + engine, paper mode
./scripts/status.sh
./scripts/stop.sh
```

`start.sh` is safe to run again: it will not launch a second supervisor. If the host reboots, run `start.sh` again.

Set `TELEGRAM_BOT_TOKEN` in the environment if you want alerts delivered. Do not put the token in the sheet, in git, or in a screenshot.

## What is omitted

The following are proprietary and are stubbed or removed from this snapshot:

- Entry and exit signal rules
- Cross / re-entry / attempt-reset behaviour
- The take-profit engine
- The moving-average and candle-alignment method
- Tuned parameters, private config IDs, wallet addresses, and operator research notes

`bot.strategy.ProprietaryStrategy` and `bot.feeds.ProprietaryIndicatorFeed` raise `NotImplementedError` if called. The runnable default is `BuyNeverStrategy`, which watches prices and never enters.

## Roadmap

1. **Feeds** — reliable live price and indicator readings against public APIs
2. **Paper trading** — sheet config, supervisor, simulated fills from real quotes (this snapshot)
3. **Telegram** — live operator commands and `[PAPER]` alerts in a private group (this snapshot documents the command surface)
4. **Auto-bridge** — move USDC (or equivalent) to the venue chain when a paper or live fill needs it, choosing the cheaper supported route
5. **Live mode** — dedicated bot wallets, still spot longs only, behind an explicit settings switch

## License

All rights reserved. This repository is published so the work can be shown, not so the system can be copied. See [LICENSE](LICENSE).
