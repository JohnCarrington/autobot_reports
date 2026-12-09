# Deployment request: slow trend recognition ST-1 and ST-2 (`ANALYSER_SLOW_TREND`)

**CONFIRMED by the owner directly, 9 Dec ~19:58 UTC.** Once dabf194 is deployed and verified, autobot-28 is notified so it can deploy STP exit corrections 5f7365f. **OWNER'S DECISION 9 Dec (~15:40 UTC, relayed by autobot-28):** deploy `dabf194` after 20:30 UK, subject to the restart-safety checks, with **`ANALYSER_SLOW_TREND` off** (no line in `.env`) and `TREND_STRATEGIES_INDEPENDENT=on`. This deploys the tested crash correction **without activating ST-1/ST-2**. ST activation stays on hold until the requested assessment of how the existing M5 state machine can be simplified. No other implementation, patches, exemptions or switches. **Step 4 (the `.env` line) is therefore not done; `.env` is unchanged.**

**Candidate changed, awaiting the owner's confirmation (9 Dec ~15:20 UTC):** `dabf194` = `9826bb5` + the half-close restart fix. Your instruction (relayed by autobot-28) was to deploy only once that fix was merged in and tested. **Earlier approval** (~11:35 UTC): deploy `9826bb5` after 20:30 UK with `ANALYSER_SLOW_TREND=on`, keeping `TREND_STRATEGIES_INDEPENDENT=on`; all other code and configuration preserved; restart safety to be confirmed before the owner restarts. **Not yet deployed.**
**Date:** Wednesday 9 December 2026. **Target:** after today's 20:30 UK close (owner's decision, 9 Dec ~09:05 UTC).
**What:** ST-1 and ST-2 of `slow_trend_recognition_design_20261209.md`, as approved on 9 December, behind
`ANALYSER_SLOW_TREND` (off if left out).
**On top of C-1.** C-1 (`TREND_STRATEGIES_INDEPENDENT`, 5f329da) is deployed separately, with its own request
(d14f512), restart and checks, by autobot-e7. Each keeps its own rollback switch.

**Release candidate:** **`dabf194`** on branch `analyser-slow-trend-on-c1` (pushed), a fast-forward of `9826bb5`:
- `9826bb5` merges ST-1/ST-2 (`e78336b`, built on f01367a) onto C-1 (`5f329da`), with no conflicts and no other change;
- `dabf194` (autobot-28, owner-approved priority fix) restores a half-closed trade's half close at a restart. Today's 11:56 UTC crash (`StopIteration`, `trading/engine.py`) stopped trading until the 14:30 restart. It changes `trading/engine.py` and `orders/sender.py` and adds `tests/functional/test_half_close_restart_20261209.py`; no settings or record-format change.
**Tests:**
- `dabf194`'s full suite (pre-commit check, autobot-28): **3,569 passed, 3 skipped** (1 h 24 min); 6 more tests than `9826bb5`;
- my rerun on `dabf194` of the half-close, order recovery, engine, trading and ST technical tests: 132 passed;
- `9826bb5`'s full suite (technical, functional and regression): 3,563 passed, 3 skipped (1 h 17 min);
- ST alone (`e78336b`): 3,484 passed, 3 skipped;
- C-1 alone (`5f329da`): 3,524 passed, 3 skipped.

---

## 1. What changes

With `ANALYSER_SLOW_TREND=on`, the 5-minute analyser (`analyser/states.py`, `analyser/features.py`) changes in two ways:

- **ST-1, recognising a slow trend.** The trend proof's "outer band sloping at least 0.5 pips a candle" may instead
  be persistence: each of the last 12 candles (`ema100_flat_candles`) closed beyond the 100 EMA on the trend's side.
  - Every other part of the proof is still needed: the failed bounce first, the new extreme on the outer band, the
    stacked EMAs and the close beyond all four EMAs.
  - The reason says which route was used: "... held above the 100 EMA for N candles (ANALYSER_SLOW_TREND)".
- **ST-2, keeping a slow trend.** The consolidation and ranging readings do not end an emerging trend or a trend
  while the close holds at or beyond the far end of its last pullback (for an up trend, the low of the failed bounce
  before the latest new high).
  - The state's evidence notes this once per pullback.
  - Once a close breaks that level, both readings apply as before.

**Unchanged:**
- every strategy's entry, stop, target and management rules, including slow grind's;
- the 5-minute state table and the direction rule;
- the Market Intelligence programme (admission and management), STP structural, the planner, the order sender and
  the engine;
- the settings files (no new values);
- the analyser's other rules: the 100 EMA exit, fading, the cancel rules, the possible reversal, a replacing
  rejection and the strong-push typing.

**What it means for trading:** slow grind, EMA pullback and breakout see the state "trend" in slow trends where
today they see "emerging trend", "consolidation" or "ranging". The Market Intelligence admission still applies to
them unless C-1 is also on. On 8 December the 18:00 and 19:15 slow grind buy ideas would pass the 5-minute state
table with ST on, but the regime refused both; only with C-1 as well would they reach slow grind's own checks.

**Cost (design section 3):** over 2 Nov–9 Dec it adds 22 trend calls or earlier starts. About 8 came before a
sustained move; the rest were in quiet markets, and the existing exits ended most of them within 1.5 hours.

---

## 2. Acceptance tests (passed)

These are real stored candles through the analyser's own replay, with production's switches. States only: no
trades, no results. Files: `tests/functional/test_slow_trend_real_candles.py` (18) and
`tests/technical/test_slow_trend.py` (21).

| Check | Result |
|---|---|
| 8 Dec, off | no trend up; the "trend down" at 22:30 (rollover) as live |
| 8 Dec, on | trend up (slow grind) from 17:20 by persistence (held 22 candles; upper band −1.0/candle); in force for the 18:00 and 19:15 ideas; ends 21:55; no 22:30 trend down |
| Slow trends, on only | up 9 Nov 06:25 and 7 Dec 06:10; down 30 Nov 12:30, 3 Dec 02:15 and 19 Nov 17:00 |
| Strong trends | 10 Nov 13:10, 11 Nov 14:10, 19 Nov 07:30, 1 Dec 13:25 and 4 Dec 11:30 start and end exactly as with the switch off; the 7 Dec strong push is still typed |
| Genuine ranges, on | no trend: 8 Dec 02:00–08:00, 9 Dec 01:45–04:15, 1 Dec 03:45–06:30 |
| Restart | a stopped-and-restarted run gives exactly the states of one that never stopped |
| Off | exactly the state changes production recorded on 7–9 Dec; over 2 Nov–9 Dec every week's states are identical to `f01367a` |

Not fixed by ST (design section 4, owner's decision): the 8 Dec 15:35 impulse, the rollover's sell-price drop, and
the quiet 23:00–03:00 continuation.

---

## 3. Production now

| Item | State |
|---|---|
| Checked | 9 Dec, 15:10 UTC |
| `/opt/autobot` | branch `deploy-23nov` at `5f329da` (C-1), no tracked changes |
| `autobot-prices` | **C-1 live** since 09:35 UTC (verification 4764d46). Trading stopped 11:56:25 UTC (half-close crash, reports 90a7ce0). Restarted 14:30:41 UTC on the same code: PID 1974146, trading on 14:34:07, 0 open trades taken over |
| `.env` | `TREND_STRATEGIES_INDEPENDENT=on` (backup `.env.bak-20261209-trend-independent`); no `ANALYSER_SLOW_TREND` line (off) |
| Open trade | none at 15:10 (the 07:07 buy closed at TP at 11:56, booked +£150 by autobot-28, 619da0b) |

---

## 4. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:**
   - `/opt/autobot` still at `5f329da` with no tracked changes and no other session's uncommitted bot code;
   - C-1's post-checks reported passed by autobot-e7.
   - no half-closed trade open. Until the fix is running, a restart with one open would repeat today's crash.
2. **Undo point:** tag `pre-deploy-slow-trend-20261209` at `5f329da`; back up `.env` as
   `.env.bak-20261209-slow-trend`.
3. **Code:** `git merge --ff-only dabf194` on `deploy-23nov` (a fast-forward from 5f329da), then push it and the tag.
4. **`.env`:** ~~add one line and its comment~~ **not done (owner, 9 Dec): ST stays off; `.env` unchanged.** Originally:
   ```
   # Slow trend recognition ST-1/ST-2 (owner, 9 December 2026)
   ANALYSER_SLOW_TREND=on
   ```
5. **Check before restart:** the settings load with `TREND_STRATEGIES_INDEPENDENT` on, `ANALYSER_SLOW_TREND` off and
   every other switch as before; `.env` identical to `.env.bak-20261209-slow-trend`; before the stop (old code
   5f329da still running) no half-closed trade open.
6. **Owner restarts `autobot-prices`** after 20:30 UK. The dashboard does not need a restart.
7. **Post-deploy checks** (section 5).

**When:** after today's 20:30 UK close (owner). The analyser replays the week from Sunday's open at start-up, so after a mid-week
restart the week's states are worked out as if ST had been on since the open:
- the current state can differ at once from the one before the restart (for example a trend instead of
  consolidation);
- a warning is logged, and the earlier differences go to `data/analyser/GBPUSD/replay_differences_<date>.jsonl`. The
  live journal is not rewritten.

Expect this. After 20:30 UK no new trade opens until the strategies' usual hours (slow grind from midnight UK).

---

## 5. Post-deploy checks

| Check | Expect |
|---|---|
| Service | active, new PID; no traceback |
| Switch | the settings report `ANALYSER_SLOW_TREND` on |
| Analyser | `current.json` updated each candle; the state the same as a replay of the stored candles with the switch on |
| Replay differences | only the expected earlier-week differences (a mid-week restart), written once |
| First persistence proof | a change "the rejection became a trend: ... held above/below the 100 EMA for N candles (ANALYSER_SLOW_TREND)" |
| First ST-2 deferral | the evidence line "the consolidation (ranging) reading does not end the ... trend: the last pullback's ... holds (ANALYSER_SLOW_TREND)" |
| Unchanged | strategy decisions other than the state they read; Market Intelligence refusals and actions; STP structural |

I will report each check, and the first ST-1 proof and ST-2 deferral when they happen.

---

## 6. Undo

| Need | How | Restart |
|---|---|---|
| Stop ST, keep C-1 | `ANALYSER_SLOW_TREND=off` | owner |
| Stop C-1, keep ST | `TREND_STRATEGIES_INDEPENDENT=off` | owner |
| Back to C-1's code (without the half-close fix) | `git checkout pre-deploy-slow-trend-20261209` (5f329da), restore `.env.bak-20261209-slow-trend` | owner |
| Back to before both | tag `pre-deploy-trend-independent-20261209` (f01367a), restore `.env.bak-20261209-trend-independent` | owner |

With `ANALYSER_SLOW_TREND` off, the analyser behaves exactly as before (acceptance test f, and every week
2 Nov–9 Dec identical). With both switches off, the code behaves as f01367a.

## 7. After deployment

Once both deployments are verified, development is frozen. My work is then only the actual IG DEMO trading
performance.

## 8. Deployment log (9 Dec)

- 20:31 UTC: open trades none (the trade manager's open_trades.json `{}`, status.json `open_trades: []`; the 20:15 trade closed by the 20:30 close). `/opt/autobot` at 5f329da with no tracked changes.
- 20:31:22 UTC: tag `pre-deploy-slow-trend-20261209` at 5f329da (pushed); `.env.bak-20261209-slow-trend` (identical to `.env`); `deploy-23nov` fast-forwarded to `dabf194` (pushed). `.env` not changed.
- 20:33 UTC: settings check passed. Every switch is as under 5f329da, apart from the new `ANALYSER_SLOW_TREND` = off; `TREND_STRATEGIES_INDEPENDENT` = on.
- Restart safe; the owner's restart was requested.
- **21:18:47 UTC: the owner restarted `autobot-prices`** (PID 1982914) on `dabf194`.

### Post-deploy checks (passed)

| Check | Result |
|---|---|
| Service | active, PID 1982914; no traceback or error since the restart |
| Code / `.env` | `dabf194`, no tracked changes; `.env` identical to `.env.bak-20261209-slow-trend` |
| Switches | `ANALYSER_SLOW_TREND` off, `TREND_STRATEGIES_INDEPENDENT` on, every other switch as before |
| Trading | ON at 21:20:27 UTC, 0 open trades taken over; IG login, price stream connected and subscribed at 21:20:28 |
| Analyser | week replayed (859 candles): emerging trend up since 20:25, the same as before the restart; **no replay differences file** (the replay matches the live record, as expected with ST off); `current.json` updated at 21:25:01 |
| Half-close fix | in place; no half-closed trade open, so first exercised at the next restart with one open |

**dabf194 deployed and verified, 9 Dec 21:25 UTC.** ST-1/ST-2 stays inactive (switch off), on hold pending the M5 simplification assessment. autobot-28 was told it can go on with the STP exit corrections (5f7365f).
