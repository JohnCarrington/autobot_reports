# Deployment record: rule 3 restored and entry controls decided (RST-02, E-1..E-6), 14 December 2026

AutoBot, London (`/opt/autobot`), IG DEMO. Not AutoBot 161.

## 1. Approval

The owner approved E-1 to E-6 of `dx03_dx05_entry_controls_review_20261214.md` as recommended:

| # | Decision |
|---|---|
| E-1 | Restore rule 3: `COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING` and `COUNTER_TREND_HOURLY_CONFIRMED` on |
| E-2 | `EMA_PULLBACK_TREND_ONLY` retained off by decision |
| E-3 | `EMA_PULLBACK_NO_R3_S3` retained off by decision |
| E-5 | `RSI_STRETCH` and `TREND_DAY_RSI_OFF` retained off by decision |
| E-4 | `EMA_PULLBACK_SLOPE_DIRECTION` withdrawn as superseded |
| E-6 | `HOURLY_CONTEXT` withdrawn as superseded |

The code of E-4 and E-6 is not removed. Every one of tonight's earlier approved changes is kept.

## 2. Before the change (21:09 UTC)

| Check | Result |
|---|---|
| Production code | `6fb56da`, no tracked file modified; PID 2215892 (ACT-ST) |
| D-MI-1 build / regression suite | No test-suite or pre-commit process and no D-MI-1 branch on this host at 21:09:25. Nothing to interrupt |
| Backup | `/opt/autobot/.env.bak-20261214-pre-rule3` (mode 600). It contains RST-01, DEP-STPZ and ACT-ST |
| Change | Three existing lines, off → on (21:09:31). `read_switches` before vs after: only `counter_trend_tiring`, `counter_trend_emerging` and `counter_trend_hourly_confirmed` changed |
| Preserved | `OPPOSITE_POSITION_RULE=all` and `EMERGING_LADDER=on` (RST-01); the STP zone entry's 4 switches on and minimum width off (DEP-STPZ); `ANALYSER_SLOW_TREND=on` (ACT-ST); `TREND_STRATEGIES_INDEPENDENT=on`; trend-only, R3/S3, slope direction, RSI, the trend day and the hourly context all off |
| Approved controls off afterwards (governance rule 3) | E-2, E-3, E-5 (retained off by decision); the DX-04 analyser controls (undecided). E-4 and E-6 are withdrawn. No approved control is switched off by this change |
| Open trades | 0 |
| Scope | Rule 3 applies to the reversal-type strategies. Of them only the level reversal is on now. STP structural, STP zone entry and the tick strategies do not pass the entry filters |

## 3. Restart and verification

The owner restarted `autobot-prices`. New process **PID 2216900**, started **21:11:23 UTC** (ActiveEnterTimestamp
21:11:24, NRestarts 0).

| Check | Evidence | Result |
|---|---|---|
| Production commit | HEAD `6fb56da` | Correct |
| Configuration | `.env` written 21:09:31, before the start. Loader: all three rule 3 switches on; rule 12 `all`, ladder on, slow trend on, STP zone entry on | Correct |
| Rule 3 acting (dry run on the deployed configuration, no order) | Level reversal buy in "trend down" at 14 Dec 12:00: **refused**, because the hourly MACD histogram was −0.89 against −0.70 (not shrinking). Sell with the trend: allowed. Buy in consolidation: allowed | As designed |
| Analyser | Week replay with no new differences (the states already include ACT-ST); emerging trend down since 17:25 | Consistent |
| DEMO, trading | DEMO login 21:12:29; 21:12:36 "Trading ON: 0 open trade(s) taken over"; "Every tick to the engine: LSR, Momentum, STP zone entry"; stream connected; `status.json` 21:12:51 trading on, not paused, no warnings | Operational |
| Errors | 0 ERROR/Traceback/CRITICAL lines after the start | None |

Rule 3's O column stays **UNVERIFIED** until a live level reversal is checked by it.

## 4. Rollback

- Copy `.env.bak-20261214-pre-rule3` back and restart. This keeps RST-01, DEP-STPZ and ACT-ST.
- Do not use older backups.
