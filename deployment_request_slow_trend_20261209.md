# Deployment request: slow trend recognition ST-1 and ST-2 (`ANALYSER_SLOW_TREND`)

**For:** the owner's approval. **Nothing has been deployed.**
**Date:** Wednesday 9 December 2026.
**What:** ST-1 and ST-2 of `slow_trend_recognition_design_20261209.md`, as approved on 9 December, behind
`ANALYSER_SLOW_TREND` (off if left out).
**Separate from C-1.** C-1 (`TREND_STRATEGIES_INDEPENDENT`, P-TREND-IND) has its own deployment request, prepared by
the session that built it. Either can be approved without the other.

**Commit:** `e78336b` on branch `analyser-slow-trend` (pushed), directly on production's `f01367a`.
**Tests:** full suite under the pre-commit check: 3,484 passed, 3 skipped (1 h 13 min).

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
| Checked | 9 Dec, 08:31 UTC |
| `/opt/autobot` | branch `deploy-23nov` at `f01367a`, no tracked changes |
| `autobot-prices` | active since 8 Dec 22:02:49 UTC, PID 1906008 |
| `.env` | no `ANALYSER_SLOW_TREND` line (off) and no `TREND_STRATEGIES_INDEPENDENT` line |

---

## 4. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:** `/opt/autobot` still at the expected commit with no tracked changes; no other
   session's uncommitted edits to bot code.
2. **Undo point:** tag `pre-deploy-slow-trend-20261209` at the commit in production; back up `.env` as
   `.env.bak-20261209-slow-trend`.
3. **Code:**
   - if C-1 is not deployed first: fast-forward `deploy-23nov` to `e78336b`;
   - if C-1 is deployed first: merge `analyser-slow-trend` onto it. `git merge-tree` against C-1's `5f329da` gives a clean merge, with no conflicts;
     only the switch list, `.env.example`, `SETTINGS.md` and `ANALYSER.md` are touched by both, with additions side by side. Then run the full suite again and send you
     the merged commit before going on.
   
   Push the branch and the tag.
4. **`.env`:** add one line and its comment:
   ```
   # Slow trend recognition ST-1/ST-2 (owner, 9 December 2026)
   ANALYSER_SLOW_TREND=on
   ```
5. **Check before restart:** the settings load with `ANALYSER_SLOW_TREND` on; the `.env` diff against the backup is
   exactly that line and its comment.
6. **Owner restarts `autobot-prices`.** The dashboard does not need a restart.
7. **Post-deploy checks** (section 5).

**When:** at the owner's choice. The analyser replays the week from Sunday's open at start-up, so after a mid-week
restart the week's states are worked out as if ST had been on since the open:
- the current state can differ at once from the one before the restart (for example a trend instead of
  consolidation);
- a warning is logged, and the earlier differences go to `data/analyser/GBPUSD/replay_differences_<date>.jsonl`. The
  live journal is not rewritten.

Expect this. A restart after the 20:30 UK close, or over the weekend, gives the cleanest start.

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
| Stop ST, keep the code | `ANALYSER_SLOW_TREND=off` | owner |
| Back to the code before | `git checkout pre-deploy-slow-trend-20261209`, restore `.env.bak-20261209-slow-trend` | owner |

With the switch off, the new code behaves exactly as `f01367a` (acceptance test f, and every week 2 Nov–9 Dec
identical).
