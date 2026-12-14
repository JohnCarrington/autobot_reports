# Deployment record: slow trend recognition activated (ACT-ST), 14 December 2026

AutoBot, London (`/opt/autobot`), IG DEMO. Not AutoBot 161.

## 1. Approval

The owner approved item 1 of `analyser_completion_dx04_dx12_20261214.md` (commit `05d77c3`): switch on
`ANALYSER_SLOW_TREND` (ST-1/ST-2, design approved and built 9 December, activation on hold since 9 December).
Items 2–4 of that report (DX-04 controls, P2, S-A) were not decided.

## 2. Before the change (20:53:55 UTC)

| Check | Result |
|---|---|
| Production code | `6fb56da`, no tracked file modified; PID 2214924 (DEP-STPZ) |
| Code | ST-1/ST-2 are in `6fb56da` (`analyser/states.py`, `analyser/features.py`); tests in the suite (3,862 passed) |
| Backup | `/opt/autobot/.env.bak-20261214-pre-slow-trend` (mode 600): includes RST-01 (rule 12 `all`, ladder on) and DEP-STPZ (STP zone entry) |
| Change | One line appended, with a comment: `ANALYSER_SLOW_TREND=on`. `read_switches` before vs after: only `analyser_slow_trend` changed (False → True) |
| Preserved | `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_TREND_HOLDS_TO_100EMA`, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` off; `OPPOSITE_POSITION_RULE=all`; `EMERGING_LADDER=on`; STP zone entry on; `TREND_STRATEGIES_INDEPENDENT=on` |
| Approved controls still off afterwards (governance rule 3) | The three DX-04 controls, rule 3 (`COUNTER_TREND_TIRING`, DX-05) and the EMA pullback trend-only rule (DX-03). No approved control is switched off by this change |
| Open trades | 0 |
| STP planner | Does not use the analyser's states (it imports only indicators, data status and direction), so it is not affected |

## 3. Restart

The owner restarted `autobot-prices`. New process **PID 2215892**, started **20:54:58 UTC** (ActiveEnterTimestamp
20:54:59, NRestarts 0).

## 4. Verification

| Check | Evidence | Result |
|---|---|---|
| Production commit | HEAD `6fb56da` | Correct |
| Configuration | `.env` written 20:53:55, before the start; the app reads it at start-up | Correct |
| Switch acting | 20:55:04: "The week's replay differs from the live record in 22 state change(s)". The analyser replays the week from its open with the loaded switches; the differences file `data/analyser/GBPUSD/replay_differences_2026-12-14.jsonl` has ST-1's reason at 05:25 ("trend up, slow grind … band sloping −0.3 pips/candle; held above the 100 EMA for 20 candles (ANALYSER_SLOW_TREND)"). `data/analyser/GBPUSD/current.json` has ST-2's: "19:10 the consolidation reading does not end the down emerging trend: the last pullback's high 12851.9 holds (ANALYSER_SLOW_TREND)" | Enabled and in effect |
| Current state | Emerging trend down since 17:25 (live record before the restart: consolidation at 19:15, 20:00 and 20:30, each followed by a new emerging trend down) | As expected for ST-2 |
| DEMO | Login to the same DEMO account at 20:56:13; `account_type = "demo"` | DEMO |
| Trading | 20:56:21 "Trading ON: 0 open trade(s) taken over"; "Every tick to the engine: LSR, Momentum, STP zone entry"; stream connected; `status.json` trading on, not paused, no warnings | Operational |
| Errors | 0 ERROR/Traceback/CRITICAL lines after the start | None |

## 5. What today's replayed states show (replay of today's candles, not live trading)

The 22 differences show the expected effects and the risks named in the assessment:
- **Earlier recognition:** trend up (slow grind) at 05:25 through the persistence route. It ended at 06:05 on 2 closes
  below the 100 EMA.
- **Trends kept longer:** the 10:15 "ran out of steam" consolidation, and the 13:25 one, did not happen. The down
  trend was held (with a brief possible reversal 12:25–12:40) until a possible reversal at 13:15, triggered to an emerging up trend at 13:20 (live: 13:45).
- **Longer emerging trends:** 17:25–20:56 stays one emerging trend down, where the live record had three
  consolidation spells (from 19:15, 20:00 and 20:30), each followed by a new emerging trend down. This is the prolonged-emerging effect flagged as UNVERIFIED in
  the assessment §6, item 1.

## 6. Enabled vs demonstrated live

- **Enabled:** ST-1 and ST-2. Their reasons appear in the analyser's replay of today's candles.
- **Not yet demonstrated in live operation:** a live 5-minute candle decided by ST-1 or ST-2. MI-12's O column stays
  **UNVERIFIED** until such a decision appears in the live state changes.
- **To review afterwards from live records** (assessment §7 item 5):
  - slow grind ideas admitted through the persistence route;
  - the trades those ideas opened;
  - trades that lost the ladder because they opened in "trend";
  - level reversals admitted where ST-2 kept "trend".

## 7. Rollback

- Remove the `ANALYSER_SLOW_TREND` line, or copy `.env.bak-20261214-pre-slow-trend` back, then restart.
- Both keep RST-01 and DEP-STPZ.
- Do not use older backups.

## 8. Records updated

- `autobot_functional_configuration_matrix.md`:
  - section 2;
  - MI-12;
  - DX-12 (resolved);
  - DX-04 (not decided);
  - change log.
- `market_intelligence_decision_register.md`:
  - ACT-ST;
  - the open item for report items 2–4.
