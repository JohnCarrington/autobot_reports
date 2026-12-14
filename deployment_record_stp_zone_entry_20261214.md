# Deployment record: STP zone entry `6fb56da` (DEP-STPZ), 14 December 2026

AutoBot, London (`/opt/autobot`), IG DEMO. Not AutoBot 161.

## 1. What was approved

The owner approved deploying the completed STP zone-entry implementation:
- commit **`6fb56da`**, branch `stp-zone-entry-20261214`;
- the decisions OD-Z1..OD-Z9 (register; `stp_zone_entry_implementation_20261214.md` revision 3, `d146510`).

Configuration:

| `.env` line | Decision |
|---|---|
| `STP_STRUCTURAL_ZONE_ENTRY=on` | the direct zone entry (OD-Z2, Z5, Z6, Z7) |
| `STP_EXACT_DESTINATION=on` | OD-Z8 |
| `STP_ZONE_ENTRY_VISIT_DEPARTURE=on` | OD-Z1 |
| `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION=on` | OD-Z4 |
| `STP_MINIMUM_ZONE_WIDTH=off` | OD-Z3 (off until the owner says otherwise) |

To be preserved:
- `OPPOSITE_POSITION_RULE=all` and `EMERGING_LADDER=on` (RST-01, earlier this evening);
- every approved exemption;
- every other setting.

Excluded: no other functionality, no backtesting, no optimisation.

## 2. Before deployment (14 Dec, 20:34–20:35 UTC)

| Check | Result |
|---|---|
| Matrix read | `autobot_functional_configuration_matrix.md` at `982b5af`; ND-02, DX-11, ST-11, SF-09, MG-07 |
| Production commit | `f8760c0`, PID 2214063 (RST-01), no tracked file modified |
| OD-Z decisions | All nine decided by the owner (report rev 3 §7 table): Z1, Z2, Z6, Z7 accepted as built; Z3, Z4, Z5 implemented (`af5e1e1`, `e73dfb9`, `a068678`); Z8, Z9 = this configuration and the kept legacy path. **No design approval outstanding** |
| Regression | Report §8a: complete suite on `6fb56da`, **3,862 passed, 6 skipped, 0 failed** (1:43:29, pre-commit hook). Mandatory 9 Dec 07:07 regression 8/8 passed as built and under this configuration. Not re-run here |
| Lineage | `6fb56da` descends from `f8760c0` (10 commits). Outside tests and the planner/STP: `orders/sender.py` (`safety_reasons`, the same `decide`), `trading/engine.py` (zone entry on every tick), `prices/service.py` (log line), `strategies/replay.py` (legacy candle executor not built while the switch is on), config and docs. No change to `safety/rules.py`, `trade_manager/` or any other strategy |
| Configuration backup | `/opt/autobot/.env.bak-20261214-pre-stp-zone-entry` (mode 600). Identical to `.env` before the change (SHA-256 prefix `74391a79`); contains `OPPOSITE_POSITION_RULE=all` and `EMERGING_LADDER=on` |
| Code rollback tag | `pre-deploy-stp-zone-entry-20261214` = `f8760c0`, pushed to origin |
| Existing breakout position (20:34:45) | `AB261214171208-7681e322`, breakout sell, opened 17:12:08 at 12847.9 in "emerging trend down". Stop 12 (12859.9), TP 50 (12797.9), live −1.7, best +6.8, no stop moves, no half close, "hold", no premise (TSI). Snapshot of `open_trades.json` kept in the session scratchpad |

## 3. Deployment (14 Dec, 20:35 UTC)

1. `git checkout --detach 6fb56da` in `/opt/autobot`. HEAD `6fb56da`; no tracked file modified.
2. Five lines appended to `.env` in one write (20:35:01), with one comment line. `diff` against the backup shows only
   these lines.
3. `read_switches` of the backup vs the new file: the only changes are `stp_structural_zone_entry`,
   `stp_exact_destination`, `stp_zone_entry_visit_departure` and `stp_zone_entry_bollinger_exception` (False → True).
   `stp_minimum_zone_width` stays False, as its default. `load_settings` on the new code is clean.
   Preserved: `opposite_position_rule = all`, `emerging_ladder = True`, `stp_structural = True`,
   `stp_authorises_entries = False`, LSR and Momentum on.
4. The owner restarted `autobot-prices`. Old process stopped 20:36:50. New process **PID 2214924**, started
   **20:36:49 UTC** (ActiveEnterTimestamp 20:36:50, NRestarts 0).

## 4. Event before the restart: the breakout was closed at the broker

- The breakout sell `AB261214171208-7681e322` was closed **at the broker at 20:32:06 UTC** through IG's channel
  SYSTEM, at 12849.9, −2.0 pips (−£20.00), best +6.8. It was not at its stop or take profit.
- The old process detected it at 20:35:01 and recorded it as "closed by owner", excluded from the bot's results, with
  an alert.
- The 20:34:45 snapshot above came from `status.json` written at 20:34:33, before that detection.
- This session did not close it, and nothing in the deployment did.
- **If the owner did not close it by hand, this needs the owner's attention:** the SYSTEM channel is treated as an
  owner close.

## 5. Verification after the restart

| Check | Evidence | Result |
|---|---|---|
| Production commit | HEAD `6fb56da` at 20:37:08 | Correct |
| Configuration | `.env` written 20:35:01, before the start; the app reads it at start-up. Loader on the deployed code: the five STP values as approved, rule 12 `all`, ladder on, STP authority off | Correct |
| New zone executor enabled | Log 20:38:08 "Every tick to the engine: LSR, Momentum, STP zone entry"; decision record 20:37:59 `"kind": "STP zone entry", "event": "started"` ("no setup is rebuilt from past prices"); `status.json` `stp_zone_entry: {"on": true, "stopped": null, "recommendations": []}` (20:38:24, 20:41:28) | Enabled, running, no live recommendation now |
| Legacy executor inactive | `strategies/replay.py:150`: the STP structural candle strategy is built only while `stp_structural_zone_entry` is off. No "STP structural" candle idea recorded after the restart, through the 20:40 candle (checked 20:41:30) | Inactive (code + no records). The legacy code stays in the tree (OD-Z9) |
| Planner on the new code | `data/planner/GBPUSD/current.json` written 20:40:02: `current: true`, `data_fresh: true`, no not-current reasons, mode `opportunities`, no live recommendation | Running |
| Existing positions | The breakout was already closed at the broker (§4). Start-up: "Trading ON: 0 open trade(s) taken over"; `open_trades.json` empty; `status.json` 0 open trades; no unknown-position warning | Reconciled: no position open at the broker or in the bot |
| STP independence and exemptions | Dry runs on the deployed code. Rule 12: LSR buy vs open sell **refused**; Momentum sell vs open buy **refused**; STP structural buy vs open sell **allowed**; EMA pullback buy vs open STP sell **allowed**. Ladder: EMA pullback opened in emerging trend applies; LSR and STP structural not. `regime_admission` for STP structural: "not applied: STP structural is independent of the Market Intelligence programme". `INDEPENDENT_OF_MARKET_INTELLIGENCE` = STP structural, LSR, Momentum. TSI exempts the EMA pullback. STP authority off. Zone-entry orders go through `orders/sender.py` `safety_reasons`/`place` (the same `decide`), and their trades use STP's own exits (`stp_plan` in the idea's context → `trade_exits`, `ladder: False`) | Preserved |
| DEMO | `account_type = "demo"`, demo API URL; login to the same DEMO account at 20:37:58 | DEMO |
| Trading operational | "Trading ON"; LSR and Momentum warmed up (3,209 logged ticks); stream connected (tick + 5-minute); `status.json` `trading_on: true`, `paused: false`, `warnings: []` | Operational |
| No unexpected errors | 0 ERROR/Traceback/CRITICAL lines from 20:36:49 to 20:41:30; no "stopped after a problem" alert | None |
| No unexpected configuration change | `.env` diff = the five lines; strategy switches in `status.json` unchanged (STP structural, LSR, Momentum on; hourly bounce, ARB, sweep, NYOR off) | None |

## 6. Enabled vs demonstrated live

- **Enabled and started:** STP zone entry, exact destination, visit departure, Bollinger exception.
- **Off:** minimum zone width.
- **Not yet demonstrated in live trading:** none of them. No live recommendation, zone visit, order or destination
  event has happened since the restart. The matrix marks STP-10..STP-13 as **UNVERIFIED** in its O column until a
  live zone-entry trade on DEMO (OD-Z9 keeps the legacy executor in the code until then).
- **Rule 12 and the ladder** (RST-01) also remain UNVERIFIED until live action.

## 7. Rollback (preserves RST-01)

- **(a) Switches only:** set the five STP zone-entry lines to `off` (or remove them) and restart. This gives
  `f8760c0`'s behaviour on `6fb56da` (the report's §9); rule 12 and the ladder stay as they are.
- **(b) Code:** `git -C /opt/autobot checkout --detach pre-deploy-stp-zone-entry-20261214` (= `f8760c0`), copy
  `.env.bak-20261214-pre-stp-zone-entry` to `.env`, and restart. That backup includes `OPPOSITE_POSITION_RULE=all`
  and `EMERGING_LADDER=on`.
- **Do not** use `.env.bak-20261214-rule12-ladder` or older backups: they predate RST-01.
- **Either way:**
  - `stp_zone_entry.json` is ignored;
  - any open zone-entry trade keeps its stop at the broker and is managed from its frozen plan.
- Restarts are the owner's.

## 8. Records updated

- `autobot_functional_configuration_matrix.md`:
  - section 2 snapshot and undo point;
  - ST-11;
  - new rows STP-10..STP-14;
  - ND-02, DX-09, DX-11;
  - change log.
- `market_intelligence_decision_register.md`: OD-Z1..Z9 and DEP-STPZ.
