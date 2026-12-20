# Sequential STP with the current-plan amendment: verification on 17–18 Dec and 7–18 Dec

20 Dec 2026. Build only: nothing is deployed, and production and its .env are unchanged. No profit figures (owner's rule).

## 1. What was built and committed

**Branch:** `stp-sequential-movement-20261219`, commit **73d126d** (pushed), on e6e8fad + the queued cadence unit 8c62d56.
It contains:
- ID-1..ID-5 (design fa2786e);
- the current-plan amendment.

**Owner, 19 Dec:** *"An intra-hour evaluation that produces no new recommendation must not withdraw an existing valid
current plan. A completed, invalidated or superseded plan must never be resurrected."*

**Switches:** STP_SEQUENTIAL_MOVEMENT and STP_SEQUENTIAL_FAILED_PASSAGE, both off if left out.

**Tests:**
- full suite before the commit: **4289 passed, 6 skipped, 0 failed** (3 h 42 min at lowest priority);
- the sequential test file: 29 passed.

**The current plan in each direction (`stp/movement.py` `current_plans`):** these are the four cases the owner asked to
be kept apart. No confirmation, filter, threshold or restriction was added.

| case | what the planner's evaluation said | current plan afterwards |
|---|---|---|
| a new opportunity is published | issued | the new plan |
| an existing opportunity remains valid | kept; or withheld as the duplicate of a plan still WAITING/ACTIVE | that plan |
| no new opportunity identified (15-minute evaluation) | no recommendation, or withheld as the duplicate of an ended plan | **the previous current plan, if it is still WAITING/ACTIVE** (the amendment) |
| an existing opportunity genuinely ends | its plan is COMPLETED, INVALIDATED, SUPERSEDED or gone | none: **never resurrected** |

The hourly re-plan is unchanged: no recommendation there still means no current plan (the approved definition).

## 2. 18 December: the missed 14:00 SELL reversal is now produced

Run: replay of 18 Dec 05:00–22:00 on the recorded ticks and planner input, with both switches on (`amend/out/FP_d18`).

| design walkthrough (fa2786e §13.1) | amended build | same? |
|---|---|---|
| 06:12:07 I4 → M1 SELL, origin 197 (12810.5–12817.2, P 12800.6) | 06:12:07 initiated SELL 0600-3, same zone and P, entry 12810.8 | yes |
| 07:20 primary reached, half close, M1 at destination | at destination 07:25 | yes |
| 09:01:04 terminal BUY 201: completion close of M1, M2 BUY | 09:01:04 completion close 12778.7; M2 BUY 0815-7 (12767.6–12778.7, P 12810.5), entry 12778.7 | yes |
| 10:14:11 break-even stop; M2 continues | same | yes |
| **14:00 failed passage on 202 → M3 SELL** | **14:00:00 concluded by failed passage at 1000-8; M3 SELL 1000-8 (12792.2–12803.2, P 12776.2), entry 12800.3** | **yes, which before the amendment was no** |
| 14:38:23 offer inside 201, "201 superseded: not a transition" | 14:38:23 **terminal arrival** at 0815-7: completion close of M3 at 12778.7, then M4 BUY 0815-7#t2 at 12778.7 | differs (see below) |
| 15:00:14 terminal BUY 205 → completion close of M3, M4 BUY | M4 already exists, so 1500-11 is aligned with it | follows from 14:38 |

**Why 14:00 now fires:**
- The 13:45 evaluation had no recommendation in either direction ("primary destination already reached").
- Under the amendment, the SELL plan 1000-8, still WAITING, remains current through 13:45, so F2 holds when the 13:00
  candle ends.
- At 14:00 the sweep (extreme 12809.2, close 12800.2, edge 12803.2) is a failed passage, as in the walkthrough.

**Why 14:38 differs.** This is not a defect.
- At its 14:15 15-minute evaluation the planner itself re-selected 0815-7 as the BUY plan. The record reads "kept"
  (`movement.jsonl` 14:15, `why: {BUY: kept}`): this is the planner's own choice, not the amendment.
- 0815-7 then lies beyond M3's primary 12776.2, so the approved terminal-arrival rule applies at 14:38:23.
- The walkthrough was worked from the hourly records, where the current BUY was 203 until 15:00. Its own §13.4 says that
  15-minute evaluations could change this and that only running the planner can show it.
- So M3's completion close and M4 come 22 minutes earlier, and 13 pips higher, than in the walkthrough: at 0815-7's
  12778.7 instead of 205's 12765.1–12776.2.

**After 14:38:** M4 BUY continues; 21:00 break pending on 0815-7. The 18 Dec day window from 17 Dec 22:00 (w18)
reproduces the same sequence event for event. Only the planner's IDs are numbered differently.

## 3. 17 December

Both windows give the same sequence on the same zone. The plan ID differs because the planner starts at a different
time.

| window | sequence |
|---|---|
| 05:00–22:00 (d17) | 08:35:11 M SELL, origin 0505-1 (12774.2–12776.2, P 12750.3), entry 12774.2 |
| from 16 Dec 22:00 (w17) | entry 12774.2 on 0145-7, same zone |

In both:
- stopped 08:37:55;
- break pending 09:00;
- invalidated 12:00.
- No further movement: as before, every later candidate's approach was undetermined (I2).

## 4. The wider period, 7–18 December (10 trading days)

**How it was run:** each day from 22:00 the evening before to 22:00, both switches on, with the planner run in the
sandbox. All 12 runs rc=0 (`amend/out/FP_w07…w18`).

**Ticks:** broker ticks are recorded only from 14 Dec 08:40. For 7–11 Dec, and 14 Dec before 08:40, each 5-minute
candle gives four synthetic ticks (the parity harness's rule). This is why those entry times fall on 15-second marks.
Tick-level timing on those days is approximate.

**Integrity checks over all ten days** (`assess/assess.py`):

| check | result |
|---|---|
| a COMPLETED / INVALIDATED / SUPERSEDED plan made current again | **0** |
| an order sent on such a plan | **0** |
| the amendment kept a plan current through a 15-minute evaluation with no new recommendation | 64 times (6, 10, 11, 16, 4, 3, 4, 3, 6, 1 per day) |
| a "withheld as the duplicate of a live plan" case (the last code correction) | 0, so these runs represent the committed code exactly |

BROKEN plans that were current are inside the hourly break window. The planner can restore them, and on 7 and 10 Dec it
did ("failed breakout → ACTIVE"). They are break pending, not ended, and the amendment never keeps a BROKEN plan; only
WAITING/ACTIVE.

**Events per day:**

| day | movements and transitions |
|---|---|
| 7 Dec | M BUY 1000-10, entry 12996.6; break pending 13:00, restored 14:00; forced close 20:30 |
| 8 Dec | no movement: no plan was entered |
| 9 Dec | M BUY 1245-15. Four entries 15:51, 16:20, 20:01, 20:27 as the plan's version changed (v4–v7). The existing zone-entry rule (live since 14 Dec) re-arms one entry per new authorised version. The first three closed at their stops, the last at the 20:30 close. |
| 10 Dec | M SELL 0930-16, at destination 13:00; **terminal arrival 15:04:55**, M BUY 1500-23; break pending / restored / pending; invalidated 21:00 |
| 11 Dec | M SELL 0730-9; break pending 09:00, restored 11:00 with a re-entry; pending 13:00, restored 14:00; at destination 15:05 |
| 14 Dec | M SELL 0000-4, at destination 07:35; **terminal arrival 12:18:05**, M BUY 1200-8; at destination 14:20; break pending 16:00; invalidated 19:00 |
| 15 Dec | M BUY 1600-9 from 19:00, at destination 19:20 |
| 16 Dec | M BUY 0400-8, invalidated 10:00; new M BUY 0900-9 10:52; break pending / restored / pending; invalidated 19:00 |
| 17 Dec | as section 3 |
| 18 Dec | as section 2: terminal arrival 09:01, **failed passage 14:00**, terminal arrival 14:38 |

**Transitions in the period:**
- terminal arrival: 4 (10, 14 and 18 Dec ×2);
- failed passage: 1 (18 Dec);
- invalidation by the hourly break rule: 5.

None was produced by the amendment except the 18 Dec failed passage, which the amendment exists to make possible.

## 5. Remaining points (no rule changed)

1. **18 Dec 14:38.** Under the approved rules, the planner's own 15-minute re-selection of 0815-7 makes it terminal for
   M3. This is earlier than the hourly walkthrough. It is a consequence of the approved cadence and terminal-arrival rule,
   not of the amendment. It is recorded here for the owner and nothing was changed.
2. **9 Dec.** Four entries on one plan came from the existing per-version re-arm of zone entry. Build 2 does not change
   it.
3. **Approach undetermined (I2) on 17 Dec.** Reported in the Build 2 demonstration (0c6142b) and unchanged.

**Next step:** the build is complete and verified. Deployment needs the owner's separate approval and a restart by the
owner. Both switches stay off if left out.
