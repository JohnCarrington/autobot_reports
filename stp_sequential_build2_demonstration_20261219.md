# Sequential STP (Build 2): demonstration on 17 and 18 December 2026

Owner, 19 Dec 2026, item 1: *"When the five runs finish, write the report and push it to autobot_reports. Show the 18
December sequence against the design walkthrough, the 17 December result, where your build and the reference harness
differ, and the cause of the 5-minute harness delay."*

This is the production code on branch `stp-sequential-movement-20261219`, built on e6e8fad plus the queued c31d3b9 and
8c62d56, implementing design fa2786e (ID-1..ID-5 approved 18 Dec). Both new switches default off when left out of
`.env`:
- `STP_SEQUENTIAL_MOVEMENT`;
- `STP_SEQUENTIAL_FAILED_PASSAGE`.

How it was demonstrated:
- The production `ZoneEntry` and the planner were driven over stored broker ticks with both switches on. The harness is
  the other session's `sim.py` loop, unchanged except that it builds `ZoneEntry` itself, because the engine builds it
  only for live runs.
- The planner ran the cadence build and re-planned every 15 minutes, as it does live.
- It was paper only and touched nothing live:
  - no `.env` or `/opt/autobot` change;
  - no restart;
  - no profit totals (the owner's rule).
- Code tests:
  - 25 new acceptance tests, including the 06:00:03 approach case the other session asked for;
  - 87 existing zone-entry, one-per-visit and cadence tests;
  - all 112 pass.
- The commit carrying the full-suite pre-commit check is running detached. The branch is pushed when it passes.

## 1. Summary

1. **The build and the reference harness agree.**
   - On the same 18 Dec input, every movement event, entry and close is identical in time, plan and price. That covers
     8 of 9 events.
   - The only difference is the broker reference of one trade (`AB…-156e26e3` against `AB…-8ca4586c`). That string is
     generated at random per run.
   - The other session's reference harness is an independent reading of the same design, so this is a cross-check of
     the build.
2. **18 Dec matches the design walkthrough up to 13:45.**
   - The SELL movement started at 06:12:07 at 12810.8, half closed at its primary, and was marked at destination.
   - At 09:01:04, terminal arrival in the BUY plan closed the SELL's remainder at 12778.7 and started the BUY movement
     at 12778.7.
3. **From 14:00 it departs from the walkthrough, for a reason the walkthrough could not see.**
   - The walkthrough expected failed passage at 14:00 on SELL 202: the BUY movement ends and a SELL movement starts at
     14:00:14.
   - In the run, the planner's 13:45 evaluation had no current plan in either direction, because both new candidates'
     destinations were already reached.
   - F2 reads the latest evaluation before the candle's end (the other session's clarification), so the swept SELL
     zone was not current at 14:00 and failed passage did not fire.
   - The BUY movement continued. It re-entered its own origin plan at 14:38:23 and was force-closed at the 20:30 UK
     close.
   - **This is a reading question for the owner (§3, decision 1).**
4. **17 Dec:**
   - One SELL movement started at 08:35:11. It was stopped at 08:37:55, put on break watch at 09:00 and invalidated at
     12:00.
   - Nothing qualified for the rest of the day. Every later candidate's approach was undetermined, because price was
     already inside the zone when the plan was published and no 5-minute candle wholly clear of it had finished since
     (I2).
   - The cadence planner also repeatedly withheld SELL plans as duplicates of ended plans. Under the interpretation
     already flagged, that leaves no current SELL plan (§3, decision 2).
5. **The 5-minute harness delay is in the harness, not the bot.**
   - The stored 5-minute candle 06:15–06:20 on 18 Dec is missing, because the price service restarted at 06:15:51.
   - The harness feeds ticks candle by candle, so it skipped the 63 ticks recorded inside that candle. It first saw the
     06:15:03 planner file at 06:20:13.
   - The live executor read the same file at 06:15:09: `data/records/GBPUSD/decisions.jsonl` has "ended" records at
     2026-12-18T06:15:09Z.
   - 14–18 Dec has 7 such gaps, all 5–10 minutes. 17 Dec has none.

## 2. 18 December against the design walkthrough (fa2786e §13.1)

| walkthrough (§13.1) | build run (FP) | same? |
|---|---|---|
| 06:12:07 I4 → M1 SELL, origin 197 (12810.5–12817.2, P 12800.6), entry 12810.7 | 06:12:07 initiated SELL, origin 0600-3 (12810.5–12817.2, P 12800.6), entry 12810.8 | yes (planner IDs differ under the cadence build; same zone) |
| 07:05 BUY 198 overlaps Z_O → alternative, not entered | no BUY entered | yes |
| 07:20 primary reached, half close, M1 at destination | half close 07:22:47 at 12802.1; at destination 07:25:00 (5-minute close) | yes |
| 09:01:04 terminal BUY 201 (12767.6–12778.7): completion close of M1, M2 BUY, P 12810.5 | 09:01:04 completion close 12778.7; concluded by terminal arrival; M2 BUY origin 0815-7 (12767.6–12778.7, P 12810.5), entry 12778.7 | yes |
| 10:14:11 break-even stop; M2 continues (P-2) | stopped 10:14:11 at 12778.6; M2 continues | yes |
| 11:49 / 12:00 obstacle arrival and superseded sweep do nothing | nothing | yes |
| **14:00 failed passage on 202 (F1–F5) → M3 SELL; entry 14:00:14 at 12801.2** | 14:00 sweep on 1000-8 (zone 12792.2–12803.2, high 12809.2, close 12800.2): F1 yes, **F2 no** (no current SELL at the 13:45 evaluation), F3 no, F4 yes, F5 yes → no failed passage | **no** |
| 14:38:23 BUY 201 superseded: not a transition | 14:38:23 BUY re-entry on M2's own origin 0815-7#t2 at 12778.7 (0815-7 is current BUY again at 14:15, origin class) | **differs, follows from 14:00** |
| 15:00:14 terminal BUY 205 → completion close of M3, M4 BUY | M2 is BUY, so the 15:00 BUY 1500-11 is aligned, not terminal | **differs, follows from 14:00** |
| – | 20:30 forced close of the 14:38 BUY at 12782.9 (UK close); 21:00 break pending on M2 | – |

The 14:00 record (`movement.jsonl`, build FP):
```
wick sweep  opportunity 1000-8 SELL  candle 13:00–14:00  extreme 12809.2  close 12800.2  edge 12803.2
F1 true  F2 false  F3 false  F4 true  F5 true  class obstacle  current_at_candle_end null
```
The 13:45:03 planner analysis, as recorded in the planner's own file:
- SELL: "the primary destination 12803.2 is already reached … no recommendation";
- BUY: "the primary destination 12808.3 is already reached … no recommendation".

At 14:00:03 the planner kept 1000-8 as the current SELL again. The walkthrough worked from hourly records, without
15-minute evaluations, as its own §13.4 says.

## 3. Decisions for the owner (interpretation only; no rule has been changed)

1. **A brief gap in the current plan before a sweep candle ends.** On 18 Dec the 13:45 evaluation had no current
   plan; 14:00:03 restored 1000-8.
   - **As built:** F2 counts only the plan that is current at the latest evaluation before the candle ends, so no
     failed passage fires.
   - **The alternative:** read F2 as the plan current through the candle, ignoring evaluations with no recommendation.
     Failed passage would then have fired at 14:00, as in the walkthrough.
2. **"Withheld, duplicate of an ended plan".** On 17 Dec this left no current SELL plan from 13:00 to 22:00, apart
   from 14:15–15:15 and 15:30–16:00.
   - **As built:** no current plan, with a record each time.
   - This is the interpretation point flagged earlier, now shown on real days.

## 4. Production build vs reference harness (18 Dec, same input)

Identical: 8 events (time, event, plan). The only difference is the trade reference string of the 09:01:04 completion
close, which is generated at random per run.

## 5. Event tables (production build)
### 18 Dec FP: production build

| time UTC | event | dir | plan / trade | cause | detail |
|---|---|---|---|---|---|
| 2026-12-18T06:12:07 | initiated | SELL | STP-GBPUSD-20261218-0600-3 | initial selection | zone 12810.5-12817.2 P 12800.6 |
| 2026-12-18T06:12:07 | order opened | SELL | STP-GBPUSD-20261218-0600-3 | STP-GBPUSD-20261218-0600-3#t1 | level 12810.8 |
| 2026-12-18T07:25:00 | at destination |  | STP-GBPUSD-20261218-0600-3 |  |  |
| 2026-12-18T09:01:04 | completion close | SELL | AB261218061207-156e26e3 | done | price 12778.7 |
| 2026-12-18T09:01:04 | concluded | SELL | STP-GBPUSD-20261218-0600-3 | terminal arrival | at STP-GBPUSD-20261218-0815-7 |
| 2026-12-18T09:01:04 | initiated | BUY | STP-GBPUSD-20261218-0815-7 | terminal arrival | zone 12767.6-12778.7 P 12810.5 |
| 2026-12-18T09:01:04 | order opened | BUY | STP-GBPUSD-20261218-0815-7 | STP-GBPUSD-20261218-0815-7#t1 | level 12778.7 |
| 2026-12-18T14:38:23 | order opened | BUY | STP-GBPUSD-20261218-0815-7 | STP-GBPUSD-20261218-0815-7#t2 | level 12778.7 |
| 2026-12-18T21:00:00 | break pending |  | STP-GBPUSD-20261218-0815-7 |  | 12763.6 |

### STP trades

| opened | dir | plan | fill | stop | primary |  | exits |
|---|---|---|---|---|---|---|---|
| 2026-12-18T06:12:07 | sell | STP-GBPUSD-20261218-0600-3 | 12810.8 | 12824.8 | 12800.6 |  | half close 07:22:47 12802.1; close 09:01:04 12778.7 |
| 2026-12-18T09:01:04 | buy | STP-GBPUSD-20261218-0815-7 | 12778.7 | 12760.0 | 12810.5 |  | stopped by IG 10:14:11 12778.6 |
| 2026-12-18T14:38:23 | buy | STP-GBPUSD-20261218-0815-7 | 12778.7 | 12759.9 | 12810.5 |  | forced close 20:30:00 12782.9 |


18 Dec without failed passage (STP_SEQUENTIAL_FAILED_PASSAGE off): identical events and trades, as expected because failed passage never fired on this input.

### 17 Dec FP: production build

| time UTC | event | dir | plan / trade | cause | detail |
|---|---|---|---|---|---|
| 2026-12-17T08:35:11 | initiated | SELL | STP-GBPUSD-20261217-0505-1 | initial selection | zone 12774.2-12776.2 P 12750.3 |
| 2026-12-17T08:35:11 | order opened | SELL | STP-GBPUSD-20261217-0505-1 | STP-GBPUSD-20261217-0505-1#t1.v2 | level 12774.2 |
| 2026-12-17T09:00:00 | break pending |  | STP-GBPUSD-20261217-0505-1 |  | 12781.2 |
| 2026-12-17T12:00:00 | invalidated |  | STP-GBPUSD-20261217-0505-1 |  | 12781.3 |

### STP trades

| opened | dir | plan | fill | stop | primary |  | exits |
|---|---|---|---|---|---|---|---|
| 2026-12-17T08:35:11 | sell | STP-GBPUSD-20261217-0505-1 | 12774.2 | 12782.2 | 12750.3 |  | stopped by IG 08:37:55 12783.1 |


17 Dec, why nothing qualified after 12:00 (selection records):

| first checked | plan | side | approach | qualifies | checks |
|---|---|---|---|---|---|
| 12:30:04 | 1230-6 (12740.7–12750.3) | SELL | undetermined | no | 17 |
| 12:30:04 | 1230-7 (same zone) | BUY | undetermined | no | 7 |
| 14:30:03 | 1430-8 (12726.7–12734.8) | SELL | undetermined | no | 229 |
| 14:30:04 | 1430-9 (same zone) | BUY | undetermined | no | 153 |
| 16:00–20:00 | 1600-10, 1645-11, 2000-12 | BUY | undetermined | no | 14 |

Example: 1430-8/9 was published at 14:30:03 with price inside its zone. Every finished 5-minute candle overlapped the
zone until the 15:50 candle, which closed wholly above it. Price never came back inside after that. So no approach
direction could be determined (I1–I4), and nothing was entered.

## 6. The 5-minute harness delay: evidence

| place | what happened at 06:15 on 18 Dec |
|---|---|
| planner | wrote the evaluation at 06:15:03 |
| live executor | read it at 06:15:09 ("ended" records, `data/records/GBPUSD/decisions.jsonl`) |
| price service | restarted 06:15:51; no stored 06:15–06:20 candle (`data/candles/GBPUSD/5m/2026-12-18.csv` jumps from 06:10 to 06:20) |
| harness | iterates candles and replays each candle's ticks; with no 06:15 candle it skipped that candle's 63 ticks. Its debug reads show 06:05:01 and 06:10:00, then nothing until the 06:20 candle, where `_sync` saw the 06:15:03 file at 06:20:13 |

Stored-candle gaps with ticks inside them, 14–18 Dec:
- 14 Dec 08:35 (no ticks), 20:05 (157 ticks), 20:50 (174);
- 15 Dec 08:50 (273);
- 16 Dec 18:05–18:15 (140), 20:30 (114);
- 18 Dec 06:15 (63).

None affects a decision in these runs. The 06:12:07 initiation is before the gap, and the next decision is at 07:22.

## 7. Where things are

- **Build:**
  - Location: `~/dev/stp-sequential-20261219`, branch `stp-sequential-movement-20261219`.
  - Changed files:
    - `stp/movement.py`;
    - `trading/stp_zone_entry.py`;
    - `planner/opportunities.py` (structured sweep fields and current IDs, only when the switch is on);
    - `config/switches.py`, `.env.example`, `docs/SETTINGS.md`;
    - `tests/functional/test_stp_sequential_movement_20261219.py`.
- **Runs:** `~/research/stp_seq_build2_20261219/`:
  - `build/out/FP`, `build/out/NOFP`, `build17/out/FP`;
  - `ref/out/FP` (the reference harness);
  - `dbg` (the delay diagnosis);
  - comparison: `compare.py` → `tables.md`.
- **Not deployed.** Deployment needs the owner's separate approval and an owner restart.
