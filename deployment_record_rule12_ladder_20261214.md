# Deployment record: rule 12 and the emerging-trend ladder restored (RST-01), 14 December 2026

AutoBot, London (`/opt/autobot`), IG DEMO. Not AutoBot 161.

## 1. What was approved

The owner approved restoring two controls on 14 Dec 2026. The 6 Dec restoration R had switched both off (functional
matrix DX-01 and DX-02; forensic audit O-1 and O-2).

1. `OPPOSITE_POSITION_RULE=all`: rule 12, Option A of 3 Dec 2026.
   - LSR and Momentum are included. This resolves D-22.
   - STP structural's existing exemption is kept in both directions (D-10).
2. `EMERGING_LADDER=on`, with all existing strategy applicability and exemptions.

Also part of the approval:
- no new code;
- no STP zone-entry deployment;
- no other configuration change;
- no backtesting.

## 2. Before the restart (14 Dec, 20:07–20:09 UTC)

| Check | Result |
|---|---|
| Production commit | `f8760c0` (`git rev-parse`). No tracked file modified; untracked research files only, none loaded by the service |
| Running process | PID 2175679, started 08:39:44 UTC |
| Open positions | 2: breakout sell `AB261214171208-7681e322` (opened 17:12:07) and EMA pullback sell `AB261214193802-2be02d6b` (opened 19:38:01). Both were recorded as opened in "emerging trend down" |
| `.env` backup | `/opt/autobot/.env.bak-20261214-rule12-ladder`: mode 600, original timestamp 13 Dec 22:42 kept, SHA-256 prefix `b058965d` |
| Exact change | `.env` line 68 `EMERGING_LADDER=off` → `on`; line 89 `OPPOSITE_POSITION_RULE=off` → `all`. `diff` of the backup against the new file shows these two lines only |
| Only these two settings changed | `read_switches` of the backup and of the new file: the only differences are `emerging_ladder` False→True and `opposite_position_rule` off→all. No problems reported. `load_settings(switches_from='.env')` loads cleanly |
| Rule 12 dry run (production `_opposite_position`, no order sent) | LSR buy vs open breakout sell: **refused**. Momentum sell vs open EMA pullback buy: **refused**. Level reversal buy vs open sell: **refused**. STP structural buy vs open breakout sell: **allowed**. EMA pullback buy vs open STP structural sell: **allowed**. LSR sell vs open sell: **allowed** |
| Ladder dry run (production `plan` + `ladder_applies`) | EMA pullback, breakout and level reversal opened in "emerging trend": **applies** (best +16 → stop +10). EMA pullback opened in "trend": not applied. LSR, Momentum, STP structural: **not applied** (existing exemptions) |
| Restart method | This session has no sudo, so the owner restarted with `sudo systemctl restart autobot-prices.service` |

## 3. Restart

- **Owner's restart:** old process stopped 20:09:27 UTC (SIGTERM, logged out of IG). New process **PID 2214063**,
  started **20:09:26 UTC** (systemd ActiveEnterTimestamp 20:09:27, NRestarts 0), user `autobot`.
- **Trading back on:** 20:10:49 UTC.
- **Gap:** the restart was inside one 5-minute candle (20:05–20:10). The store reported "No gap since the last stored
  candle".

## 4. Verification after the restart

| Check | Evidence | Result |
|---|---|---|
| Code | HEAD `f8760c0` at 20:09:42 | Unchanged |
| Loaded configuration | `.env` last written 20:08:04, before the start. The app reads `.env` itself at start-up (matrix §2.1) | The new process loaded the changed file |
| Both controls enabled | The configuration loads with `opposite_position_rule = all` and `emerging_ladder = True` (same loader as the service). The running process does not log these two switches. Their in-memory values are therefore shown by file timestamp and loader, not by a log line | Enabled |
| Approved exemptions intact | Code `f8760c0` unchanged. STP structural is left out of rule 12 both ways (`safety/rules.py` `_opposite_position`). The ladder is off for the tick strategies and STP structural (`trade_manager/manager.py:276`, `strategies/stp_structural` `ladder: False`). Dry runs in §2 | Intact |
| Existing positions reconciled | 20:10:42 "Order record: found at IG" for both trades; 20:10:49 "Trading ON: 2 open trade(s) taken over" | Both found at the broker |
| Existing positions managed | `open_trades.json` and `status.json` (20:10:57) keep each trade's state from before the restart: breakout best 6.8, stop 12, TP 50; EMA pullback best 1.4, stop 12, TP 30; both "hold". Both opened in "emerging trend down", so the ladder now covers them (from +10) | Restored |
| DEMO | `config/settings.toml` `account_type = "demo"`, demo API URL; login to the same DEMO account as before (20:10:41) | DEMO |
| Trading operational | "Trading ON", "Tick strategies on: LSR, Momentum" (warmed up from 3,514 logged ticks), price stream connected, tick and 5-minute subscriptions; `status.json` `trading_on: true`, `paused: false`, `warnings: []`; 0 ERROR/Traceback lines since 20:09:27 | Operational |
| No unrelated configuration change | `.env` diff = the two lines; `settings.toml` last written 13 Dec 22:42:08; strategy switches in `status.json` the same as before (STP structural, LSR, Momentum on; hourly bounce, ARB, sweep, NYOR off) | None |

## 5. Operational status

Neither control is marked operational:
- **Rule 12:** UNVERIFIED until a live refusal "opposite an open position" is recorded in
  `data/records/GBPUSD/decisions.jsonl`.
- **Emerging-trend ladder:** UNVERIFIED until a stop move "emerging ladder" is recorded in
  `data/trade_manager/GBPUSD/decisions.jsonl`.

## 6. Undo

Copy `.env.bak-20261214-rule12-ladder` back to `.env` and restart (the owner). No code to roll back.

## 7. Records updated

- `autobot_functional_configuration_matrix.md`: SF-09, MG-07, ST-05, ST-12, ND-08, section 4 (rule 12 and ladder
  rows), DX-01, DX-02, section 2, change log.
- `market_intelligence_decision_register.md`: RST-01, D-22 resolved.

## 8. Addendum: first scheduled close after the restart (14 Dec, 20:32 UTC)

The EMA pullback sell `AB261214193802-2be02d6b` was closed by the new process (PID 2214063) at the mandatory 20:30 UK
close:
- trade manager decision at 20:30:03 UTC, "forced close", "20:30 UK close";
- order log 20:30:03: "close sending" then "closed";
- closed record: close price 12849.2 (the broker's confirmation), −4.7 pips (−£47.00), best +1.4, `closed_by: bot`;
- alert sent.

The breakout sell `AB261214171208-7681e322` stays open as designed (breakouts close at 20:30 on Friday only).
`status.json` at 20:32:24 shows 1 open trade and no warnings.
