# Sequential STP, 7–18 Dec: independent verification with the amended current-plan rules, compared with the committed build

20 Dec 2026. Research only. Nothing is deployed, and production and its .env are unchanged. There are no profit figures (owner's rule).

**Owner, 20 Dec:** *"Approve option B: rerun both versions using the amended current-plan rules."*
The rules are:
- no new recommendation: retain the existing valid current plan;
- duplicate of a live plan: use the identified live plan;
- duplicate of an ended plan: never resurrect it.

## 1. What was compared

| | Independent harness (this report) | Committed implementation (movement-led session) |
|---|---|---|
| Code | Research movement layer written from design fa2786e and the owner's three rules, on the cadence unit's planner/executor (8c62d56 on efc7754) | Build 2 **73d126d** (`stp/movement.py`), report f0e6f15 |
| Runs | **FP_A** (failed passage on) and **NOFP_A** (off): one **continuous** run each, 6 Dec 22:00 → 18 Dec 22:00 | **FP** only: **day windows**, each 22:00 → 22:00 from fresh state (`amend/out/FP_w07…w18`) |
| Completed | 20 Dec 17:41 UTC: 2870 candles each; 0 keeper errors; executor never disabled | 20 Dec 02:08 UTC: 10 days; rc=0 |
| Prices | Same recorded inputs in both: broker ticks from 14 Dec 08:40; before that, 4 synthetic ticks per 5m candle | same |

**Principal movements** are scored against 35 legs. They come from 1h swings (3 bars each side, ≥20 pips), timed to the 5m candle (`movements.py`). They are known only after the fact and are used for scoring, never by either implementation.

**Code check.** On reading, my `_current_amended` and Build 2's `current_plans` decide every case identically:
- issued or kept → that plan;
- withheld duplicate of a WAITING/ACTIVE plan → that plan;
- no recommendation, or a duplicate of an ended plan, at a 15-minute evaluation → the previous plan, while it is still WAITING/ACTIVE;
- at the hourly re-plan → no current plan.

The planner always writes both directions to `last_plans`, so no direction can be missing.

## 2. Verdict on discrepancies: none attributable to implementation rules

Each difference between the continuous harness and the day-window build has one of three causes.

| Cause | Where | Effect |
|---|---|---|
| **Continuous vs daily restart: movement carried over** | 8, 9, 10, 14 and 16 Dec. In my continuous run a movement M from the previous day is still active at 22:00; the day window starts with none. | Differences run from 22:05 until that carried M ends (16:20 on 9 Dec, 17:25 on 10 Dec, 12:15 on 14 Dec, 04:55 on 16 Dec; all of 8 Dec). After that the two runs **re-converge exactly**. |
| **Continuous vs daily restart: planner history** | Around each window start: 161 of 2852 five-minute samples (5.6%) have different current-plan zones. | The day-window planner issues different plans after a cold start. On 18 Dec 07:45, for example, it withholds a duplicate of a plan created at 22:45 that does not exist in the continuous history. On every day both harnesses still reach the same movement sequence. |
| **Recording order on the hour** | 10 Dec 21:00, 14 Dec 19:00, 16 Dec 10:00 and 19:00, 17 Dec 12:00 | Both invalidate at the same second on the same close. My 5m sample is taken after the hourly check, Build 2's before it. One sample differs; behaviour does not. |
| **Price data** | 7–11 Dec, and 14 Dec before 08:40 | Identical in both harnesses, so it causes **no** difference between them. It does limit timing accuracy on those days for both: for example, 10 Dec 14:22 shows a half close stamped after the stop. |

**Days with no difference at all:** 7, 11, 15 and 18 Dec. 17 Dec differs only in one recording-order sample. On 18 Dec the entire sequence matches event for event:
- 06:12:07 SELL;
- 07:25 at destination;
- 09:01:04 terminal arrival → BUY;
- 10:14 stop;
- **14:00 failed passage → SELL**;
- **14:38 terminal arrival → BUY** (completion close at 12778.7);
- 20:30 forced close.

My harness was written separately, from the design and the owner's words. It independently reproduces Build 2's 14:38 departure from the hourly walkthrough, which supports the build's explanation: the planner's own 15-minute re-selection of the BUY plan.

**The amendment in use.** My runs record 19 current-plan changes where a plan was retained. These include:
- 17 Dec 09:30, BUY retained;
- 18 Dec, SELL plan 1000 retained through 13:45, which is what makes the 14:00 failed passage possible.

Neither harness made a COMPLETED, INVALIDATED or SUPERSEDED plan current again.

## 3. Recognition, timing, coverage: the methodology on 7–18 Dec

The figures below are for both harnesses, unless one is named. "M with/against/none" is the share of 5-minute samples inside each principal leg. A leg is the stretch between two consecutive turning points.

| | FP_A (continuous) | NOFP_A (continuous) | Build 2 (day windows) |
|---|---|---|---|
| M in the leg's direction | 33% | 34% | 19% |
| M against the leg | 31% | 31% | 17% |
| No M | 34% | 33% | 62% |
| **Positioned with the leg** | **7%** | **7%** | **8%** |
| Positioned against the leg | 4% | 4% | 4% |

Of the 21 legs of 40 pips or more, positions were held in the leg's direction in only 5 or 6. Only one was covered throughout: 18 Dec 06:45–09:00, 44 pips down, 100%. The open BUY leg from 18 Dec 15:35 was 78% covered.

**Where it worked (both harnesses):**
- **18 Dec:**
  - SELL selected 06:12, before the 06:45 high: entry, half close and completion close at the terminal BUY at 09:01, 1 minute after the 09:00 low.
  - The BUY was held through the 09:00–13:45 up leg (98% M with).
  - The failed passage turned it SELL at 14:00, 15 minutes after the 13:45 high.
  - BUY again from 14:38, positioned for 78% of the final up leg.
  - This is the day the design was built around, and both implementations deliver it.
- **11 Dec:** SELL 07:47, two hours before the 10:05 high of a 75-pip up leg, which was early; that entry was stopped at 08:57. M SELL was then held for 100% of the 74-pip down leg, with a re-entry at 11:00.
- **7 Dec** (afternoon up leg) and **17 Dec** (10:40–12:00 down leg): M was already in the right direction, 100% of the leg.

**Missed movements and why (approved rules, both harnesses):**
- **Initial direction undetermined (I2).** No M forms where every candidate's approach is undetermined. Examples: 8 Dec, the 7 Dec morning (45 pips up), and the 17 Dec 12:00–20:10 rally (89 pips up), with no movement after the 12:00 invalidation.
- **Only the origin enters (E1–E4).** M can be right with no position. On 17 Dec the SELL entered 08:35 was stopped at 08:37. M SELL then held for 100% of the 83-pip fall to 12:00, unpositioned. In the continuous run on 14 Dec, the carried SELL M (origin from 11 Dec) blocked the 07:02 SELL that the day window took, because the new plan is only "aligned".
- **Ranges.** On 7–10 Dec, opposing plans overlapping the origin zone count as alternatives, not reversals. The continuous BUY M was held for long stretches with no position and against several down legs: 100% "against" on legs 4, 6, 8 and 12.

**Incorrect or premature reversals during sustained trends (approved rules):**
- **10 Dec, 147-pip fall, 10:15 → 22:55.** All three runs turn BUY mid-trend, and each of those BUYs was stopped:
  - FP_A by failed passage at 17:00;
  - NOFP_A by terminal arrival at 19:02;
  - Build 2 by terminal arrival at 15:04.
- **14 Dec, 111-pip fall to 15 Dec.** Terminal arrival BUY at 12:18 in all three. The opposite zone lay beyond the primary destination once M was at destination (v1 pattern, confirmed).
- **15–16 Dec, 128-pip fall.** Never SELL. Three BUY initiations (15 Dec 19:00, 16 Dec 06:00 and 10:52) were all invalidated (v1 pattern, confirmed). The first-direction rule picks counter-trend zones while price falls.
- **9 Dec.** In the continuous run, three terminal-arrival reversals between 08:01 and 12:22 inside a 63-pip up leg (72% against). In the day window: four BUY entries on one plan (15:51 to 20:27) from the per-version re-arm, as already reported in f0e6f15.
- **18 Dec 14:38.** The BUY came 22 minutes before the 15:35 low, about 15 pips early (premature), but it then held the next up leg.

## 4. Effect of failed-passage recognition (FP_A vs NOFP_A, same continuous history)

The two continuous runs differ on only two days. Everything else is identical.

| Day | FP_A | NOFP_A | Assessment |
|---|---|---|---|
| 10 Dec | 17:00 failed passage → BUY (12950–12956.7), stopped 17:27; the fall continued to 12897.8 | 19:02 terminal arrival → BUY (12917.3–12925), stopped 19:41 | Both reverse against the sustained fall; failed passage does it two hours earlier. Not a correct call. Present only in the continuous history: the day window had a different M by then. |
| 18 Dec | 14:00 failed passage → SELL, 15 min after the 13:45 high; positioned 32% of the 45-pip down leg | No reversal: BUY held against the whole down leg (100% against); re-entered BUY at 14:38 | The case the rule was designed for; correct and timely. |

The only effect in the period is two firings: one correct (18 Dec) and one against the trend (10 Dec). Nothing has been tuned on the strength of this.

## 5. Strengths and failures against the original brief

**Strengths:**
- The sequential logic does what it was designed to do. It holds one movement and reverses on structural evidence: terminal arrival, failed passage, or invalidation.
- It uses only information available at each moment.
- Two separate implementations agree on every event once their histories are the same.
- The amendment is necessary for 18 Dec, and it never resurrected an ended plan.

**Failures:**
- Coverage of principal movements is low: positioned with the move 7–8% of the time.
- Large trends are missed or reversed into, for the reasons in §3:
  - undetermined first direction;
  - origin-only entry;
  - terminal arrival beyond P after the destination is reached;
  - counter-trend first selection after invalidation.
- Most days show the brief's "remained positioned throughout each movement" requirement is not met.

These are properties of the approved rules, confirmed by both implementations. No filter, parameter or rule change is proposed here.

## 6. Limitations

- Synthetic ticks before 14 Dec 08:40 make tick timing on 7–11 Dec and 14 Dec (morning) approximate.
- STP-only engine; the replay planner starts from 6 Dec state.
- The executor reads the planner file on the first tick after each planner run.
- Day-window and continuous runs have different planner histories, so plan IDs differ; matching is by zone and time.

**Files:**
- `~/research/stp_seq_verify_20261218`:
  - `sim.py` (FP_A/NOFP_A);
  - `sim_v2.py` (pre-amendment);
  - `compare.py` → `compare_A.md`;
  - `tables_FP_A.md`;
  - `tables_NOFP_A.md`;
  - `out/FP_A`, `out/NOFP_A`;
  - the pre-amendment `out/*_v2`.
