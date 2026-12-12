# STP entry timing: the 11 December -151 SELL, and three timing remedies tested on replay

Research only: owner briefs of 11 and 12 December 2026. Nothing in production was changed, deployed or restarted, and nothing contacted IG DEMO. UK time equals UTC in December.

**Every figure from section 3 onward is a replay, not a broker result.** The replays drive production's code (810ce30) over IG DEMO bid/ask candles and production's own planner journal. The engine reads STP state 15 s after each 5-minute close. The history runs from 17 Nov 21:00 to 11 Dec 17:30. The only broker result cited is the 11 Dec 08:45 SELL (−13.0 at IG; −12.9 in the replay).

## Summary

- **The suspected H1-vs-M5 publication gap did not cause this miss.** The -151 SELL zone (12917.3–12919) could not exist before 15:00:00. Its last input was the low of the 14:55 5-minute candle. The planner published it 7–13 s later. No plan rebuilt at any 5-minute close from 14:05 to 14:55, using finished candles only, contains it.
- **First visit (15:00–15:30): no trade was missed.** The rejection sequence completed only at 15:50, at 12927.9. That is beyond the 12922 zone-break price, so it was correctly refused. A SELL in the zone would have been stopped out.
- **Second visit (16:15–17:15): the move to the 12907.1 target was missed for two reasons, both proven with the deployed code:**
  1. **The broken zone is restored only at an hourly close.** The first 5-minute close back inside was available at 16:20, but production restored -151 at 17:00. For those 40 minutes the strategy watched no zone.
  2. **An in-place edge revision silently discards setups.** At 17:00:09 the planner kept -151 but moved its edges to 12912.6–12918.1. STP structural matches a trigger to a recommendation only by the exact zone edges the setup pierced (`strategies/stp_structural/strategy.py:104-108`, `rejection/watch.py:248`). Under the 5-minute reclaim, setups #64 and #66 pierced the old zone at 16:45 and 16:50. They triggered at **17:10 at bid 12913.2**, inside the revised zone, and were dropped without a record.
- **The same discarding affects other recommendations, but it cost no trade in the history.** Production revised zone edges in place, keeping the same ID, 23 times on 13 recommendations. Five revisions discarded a triggered setup (8 triggers). Three of those triggers were inside the revised zone. All three would still have been refused by existing rules: two by one-trade-per-test (D-8) and one by at most one sell open. **None became an executable trade under the production rules.** Only together with the 5-minute reclaim does one appear: 11 Dec 17:10, **+4.3 pips**.
- **Results (replay, whole period; the baseline is confirmed at 27 trades, +44.8):**
  - R1 early arming: **+4.2**, with a larger drawdown (52.0 against 41.5).
  - R2s strict 5-minute reclaim: **−20.0** (two added losers, nothing recovered; drawdown 61.5).
  - R3 keeping the setup across a revision: **+0.0** (no trade changed).
  - R2s + R3: −15.7. It recovers the 11 Dec 17:10 SELL (+4.3) but keeps R2s's two losers.
  - R1 + R2s + R3: **−0.8** (38 trades, drawdown 60.8). No combination without look-ahead beats R1 alone.
  - Excluding 11 December: R1 +4.2, R2s −20.0, R3 0.0, R1 + R2s + R3 −5.1.

  Every difference rests on a handful of trades, and none is clear of noise.
- **Recommendation: change no trading rule on this evidence.** R1's gain is marginal, unconfirmed by most of its provisional zones, and costs drawdown. R2s loses. R3 is neutral, because existing rules would have refused every eligible discarded trigger. An observation-only log of discarded triggers is optional.

## 1. Incident timeline (UK time = UTC)

The recommendation is **STP-GBPUSD-20261211-1500-151**: a **SELL**, Major class, NEAR, "containing price".

- Entry zone **12917.3–12919**. Its supports are the previous week low, the daily, 4-hour and hourly swing low 12917.3, the hourly swing high 12918.1, and the New York session low (so far) 12919.
- Primary destination **12907.1**; zone-break price **12922**, the far edge plus 3 pips.
- From 17:00:09 the edges were 12912.6–12918.1.

The executable price for a SELL is the **bid**. Prices below are IG DEMO bid/ask 5-minute candles from production's candle store. **There is no tick store.** Where an event falls inside a 5-minute candle, only the candle's interval is known.

| Time | Event | Source |
|---|---|---|
| 14:00:00 | The 14:00 hourly candle opens. | candles |
| 14:00:07 | Hourly analysis. The live SELL is -150, zone 12950–12960.3. | recommendations.jsonl |
| 14:05:07–14:45:07 | Rebuilt plans at each 5-minute close, from finished candles only: still -150's zone 12950–12960.3. | replay sweep (plan_at) |
| 14:50:07, 14:55:07 | Rebuilt plans: no SELL zone, because the destination was reached. **No 12917.3–12919 zone exists yet.** | replay sweep |
| 14:55–15:00 | The 14:55 5-minute candle: bid H 12926.1, L **12919.0**, C 12919.3; ask L 12920.5. Its low creates the "New York session low 12919" level and touches the zone top. **The bid first entered the future zone here, before the zone existed.** | candles |
| 15:00:00 | The 14:00 hourly candle **closes and is available** ("Built 1h" logged 15:00:00): bid O 12945, H 12947.4, L 12919, C 12919.3. -150 COMPLETED, because its primary 12918.1 was reached. **Every input of the -151 zone now exists. This is the earliest moment the zone could be known.** | prices.log, recommendations.jsonl |
| 15:00:07 | Planner run after the 14:55 candle: -151 **calculated and created**, WAITING ("issued on the first analysis with all the evidence"); "in zone at creation" (the 14:55 candle). | recommendations.jsonl |
| 15:00:07–15:00:13 | **Published.** current.json is written at the end of the opportunity step. The technical forecast written after it carries as_of 15:00:13. | current.json / forecast |
| about 15:00:14 | **The executor could first see it**, at its next tick read of current.json (about 1.5 ticks a second). No log records the exact read. | inferred |
| 15:00–15:05 | 15:00 candle: bid O 12919.4, **L 12917.2**, H 12928.3, C 12924.6. The bid was inside the zone at some point in this candle. **Unknown order:** whether the 12917.2 low came before or after publication (15:00:07–13). | candles |
| 15:05:00 | "ambiguous": the 15:00 candle began before the recommendation. | recommendations.jsonl |
| 15:05–15:20 | Bid lows 12919.9, 12921.5, 12919.1: just above the zone. | candles |
| 15:20–15:25 | The bid re-enters the zone: L 12918.3 in the 15:20 candle. **It leaves the zone in the same candle** (H 12924.6, C 12924.3). Pierce of setup #32. | candles, replay watcher |
| 15:25:00 | ACTIVE: the 15:20 candle reached the zone. | recommendations.jsonl |
| 15:30 | Bid high 12935.5, 16.5 pips above the zone and above any stop (about 12926). | candles |
| 15:35 / 15:45 | Reversal candle (low 12930.4), then confirmation close 12928.8. | live decisions, replay |
| **15:50:18** | **Trigger at 12927.9, refused**: at or beyond the zone-break price 12922 (FC-07). Production's only STP decision on -151. | decisions.jsonl |
| 16:00:00 | The 15:00 hourly candle closes at 12924.2, 5.2 pips beyond the top: -151 **BROKEN**. The watcher has no zone. | recommendations.jsonl |
| 16:15–16:20 | The bid comes back: 16:15 candle L 12915.6, **C 12917.9, the first 5-minute close back inside** (available 16:20:00). | candles |
| 16:15–17:00 | The bid trades inside and below the zone, lows 12912.6–12915.6. Rebuilt plans at the 5-minute closes keep the same identity, with the lower edge following the session low (12917.2, 12915.6, 12915.3, 12914.5, 12912.6). They are missing at 16:25 and 16:40. | candles, replay sweep |
| 17:00:00 | The 16:00 hourly candle closes back below 12919: **"failed breakout", ACTIVE again**. | recommendations.jsonl |
| 17:00:09 | Same opportunity, **edges changed** to 12912.6–12918.1. | recommendations.jsonl |
| 17:05–17:15 | Bid C 12914.1, 12913.3, then 17:15 L **12906.5**. | candles |
| 17:20:00 | -151 **COMPLETED**: the primary 12907.1 was reached in the 17:15 candle. Ask lows: 17:15 12908.0, 17:20 **12907.1**, 17:25 12901.9. | recommendations.jsonl, candles |
| 16:00–17:30 | **No STP structural decision at all in production.** | decisions.jsonl |

The BUY side all day: "no defensible entry zone".

**Housekeeping:** during the study a replay script wrote one stray output file, `t.jsonl.gz`, into the production working folder. It was moved out at once. It was untracked, git showed no change, and nothing read it. The script now writes only to absolute research paths.

## 2. Root cause: what held up the entry

The code path, read rather than assumed:

- **Planner refresh schedule.** `python -m planner run` starts after **every 5-minute candle** (PlannerUpdater, nice 10), not hourly. On each run the opportunity keeper (`planner/keeper.py`):
  - runs the 5-minute lifecycle checks;
  - re-plans, creating new opportunities, **only when a new completed hourly candle exists** (or at rollover);
  - runs the hourly break and reclaim handling on the completed hourly candle.
- **Rule requiring a completed hourly candle.** Two rules depend on it:
  - Creation: a zone can be **created only at the hourly re-plan**.
  - Reclaim: a BROKEN opportunity is restored only at an **hourly close** back inside (OD-31, up to 3 hourly candles).
- **Publication and executor visibility.** current.json is written at the end of the run. The strategy reads it through `stp.source` on its next tick or candle.
- **M5 trigger confirmation.** STP structural's own rejection watcher (design_only bounce) needs four steps:
  1. a pierce;
  2. a reversal candle within 3 candles;
  3. a confirmation close within 3 candles;
  4. then the live bid through the confirmation low.

  At the trigger come Stage B's checks (FC-07 zone break, D-8 key) and the bid must be inside the entry zone. **The trigger is accepted only for an opportunity whose zone edges equal the edges the setup pierced.**

Delays the evidence supports, for -151:

| Delay | From → to | Size | Did it cost a trade? |
|---|---|---|---|
| Inputs complete → calculation | 15:00:00 → 15:00:07 | 7 s | No |
| Calculation → publication | 15:00:07 → by 15:00:13 | ≤ 6 s | No |
| Publication → executor sees it | → about 15:00:14 | about 1 s (inferred) | No |
| Hourly creation rule | none: the zone was not in any 5-minute plan before 15:00:07 | 0 | No |
| First visit: M5 confirmation | 15:20 pierce → 15:50 trigger | 30 min | No. The trigger was 8.9 pips above the zone top, and refusing it was correct. |
| Second visit: hourly reclaim rule | 16:20:00 (first close back inside available) → 17:00:00 | **40 min** | Contributed (see R2) |
| Second visit: zone edges changed in place | 17:00:09 | — | **Yes, under R2**: the 17:10 trigger inside the zone was dropped |
| Second visit after 17:00: M5 confirmation | 17:00 pierce → 17:15 confirmation → trigger below 12906.5 at 17:20 | 20 min | Target already reached (COMPLETED 17:20:00) |

**Would on-time publication under the existing rules have allowed the trade? No.** The zone was published 7 to 13 seconds after its inputs existed, and the only executable dip into it after that, the 15:00 low (order unknown) and the 15:20 low, was not followed by a rejection that the existing trigger rules would act on inside the zone.

**The one event whose order cannot be established:** the 15:00 candle's bid low of 12917.2, against publication at 15:00:07–13. It does not change the verdict. A setup pierced in that candle needs a reversal and a confirmation in later candles, and the 15:00 setup was cancelled at 15:10 when price rose above its reversal high.

## 3. Remedies tested

**What every variant shares.** Every variant changes one timing rule and nothing else. The entry rules, the order-time checks (freshness, catch-up, FC-07 zone break, D-8 one trade per test, executable price inside the zone), at most one open each way, the frozen stop and target, and trade management are production's, unchanged. Each variant uses only information available at its decision time:
- **R1:** plans built from finished candles at close + 7 s.
- **R2s:** a 5-minute close once that candle has finished.
- **R3:** the recommendation IDs recorded when the setup pierced.

The first-built R2 looked ahead, so it is reported only as a reference.

### R1: arm the zone at 5-minute closes inside the hour

This answers the brief's question about zones that depend on the forming hourly candle.
- **Method.** At every completed 5-minute close, the planner's own `plan_at` was run read-only on **finished candles only**, so the hour's final high, low and close are never used early. 3,222 closes were swept, from 18 Nov to 11 Dec.
  - A zone not already tracked is armed as a provisional opportunity, WAITING, at close + 7 s. It follows later plans of the same identity, so its edges can move.
  - It is disarmed when the plan stops proposing it.
  - At the hourly analysis it is confirmed if production issued that identity, and takes production's ID; otherwise it is dropped.
- **Coverage.** Arming was allowed only in hours where the rebuilt plans reproduce production's recorded hourly analysis, at both that hour and the next: 197 of 267 trading hours (74%). Planner versions before 1 Dec are only partly reproduced (18 Nov 0/15, 19 Nov 5/15, 20 Nov 3/15, 24 Nov 5/15, 30 Nov 4/15); 1–11 Dec is 158/162.
- **-151.** Never provisionally available before 15:00:07, so R1 cannot change the incident.
- **The 149 provisional zones:**

| Outcome | Count |
|---|---|
| Confirmed by production at the next hourly analysis | 30 (armed 5 to 55 minutes earlier, median 25) |
| Disappeared within the hour (the 5-minute plan stopped proposing it) | 70 |
| Dropped at the hourly analysis (production never issued it) | 17 |
| Primary destination reached before the hour | 32 |
| Edges moved while armed | 15 |

So 4 in 5 provisional zones were never confirmed.

### R2: restore a broken zone at the first 5-minute close back inside

Production restores a BROKEN opportunity only at an hourly close back inside (OD-31).
- **R2s (strict, no look-ahead)** restores every BROKEN opportunity from the first completed 5-minute close back inside its far edge. An hourly close at or beyond the zone-break price breaks it again, as production's break rule would. A later 5-minute close back inside restores it again. Each restore window ends with the recorded end of the BROKEN period.
  - The journal holds 41 breaks: 16 restored by production, 21 invalidated, 3 completed and 1 revised.
  - R2s has 28 restore windows on 19 recommendations.
- **R2 (as first built)** restored only the 16 breaks production later restored (16 windows on 14 recommendations). That choice uses the later hourly outcome, which is look-ahead. It is shown for reference only.

### R3: keep an eligible setup across an in-place edge revision

**The rule.** When no live recommendation has the exact edges a setup pierced, the setup may qualify for the **same recommendation ID** it formed against when it pierced, if three conditions hold:
- the planner has since revised that recommendation's edges in place;
- the recommendation is still live (WAITING or ACTIVE) at the trigger;
- the executable price (bid for a SELL, ask for a BUY) is inside the **revised** zone.

**What stays production's.** The order-time checks run unchanged against the revised zone: the rejection candle must reach it, FC-07 is measured from the revised far edge, and the D-8 key is taken on the revised zone. This is a replay-only patch in the harness (`qualify.py`, mode R3). STP structural's own code is untouched.

**The 23 in-place revisions, with the production rules (R3 alone):**

| Revision (UTC) | Recommendation | Edges before → after | Setup discarded? | Price inside the revised zone? | Executable? | Outcome |
|---|---|---|---|---|---|---|
| 23 Nov 04:00 | -10 SELL | 13113.2–13121.9 → 13113.2–13123.7 | yes, trigger 04:00 | no (bid 13105.5, below) | no | — |
| 27 Nov 09:00 | -56 BUY | …13130.5 → …13130.4 | yes, trigger 09:05 | yes (ask 13129.1) | **no: D-8**, -56#t1 already traded at 06:55 (−10.5) | — |
| 27 Nov 11:00 | -56 BUY | …13130.3 → …13131.4 | yes, 2 triggers at 11:00 | one yes (ask 13130.6), one no (13132.9) | **no: D-8** (the same #t1) | — |
| 2 Dec 10:00 | -89 SELL | 13013.9–13024 → 13013.9–13024.7 | yes, trigger 10:05 | yes (bid 13015.1) | **no: at most one sell open** (the 09:00 SELL, closed 10:20) | — |
| 4 Dec 21:00 | -100 SELL | …13001.5 → …13001.2 | yes, triggers 21:00, 21:05, 21:30 | no (below the zone) | no | — |
| 11 Dec 17:00 | -151 SELL | 12917.3–12919 → 12912.6–12918.1 | only with the 5-minute reclaim (no live zone 16:00–17:00 in production) | yes (bid 12913.2) | **yes, with R2/R2s** | SELL 17:10, fill 12912.9, stop 13.5 pips, target 12907.1, closed 17:15 **+4.3** |
| the other 17 | | | no setup in flight triggered afterwards | | | |

**Answers to the brief:**
- **Revisions that discarded an otherwise eligible setup:** 3 of 23 (27 Nov 09:00 and 11:00, 2 Dec 10:00). That rises to 4 with the 5-minute reclaim (11 Dec 17:00).
- **Revisions that would have produced an executable trade:** 0 with the production rules; 1 with the reclaim (11 Dec, +4.3).
- **R3 combined with R1:** it also acts on R1's provisional zones, whose edges move between 5-minute plans. That adds one trade: 2 Dec 07:30 SELL on -88, −0.5, stop trailed.

## 4. Results (replay)

All configurations were run on the identical snapshot, journal, settings and code. 46 replay runs completed, all with exit code 0. One R1 week, interrupted when the session ended, was rerun. Full per-variant trade lists are in `timing/report_tables.md`. The baseline is confirmed: **27 trades, +44.8 pips**, exactly as in the earlier qualification study.

### Replay: 11 December (incident day, to 17:30 UTC)

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross winning pips | Gross losing pips | Net pips | Change vs baseline | Max drawdown |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (production rules) | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R1 early arming | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R2s M5 reclaim, strict (no look-ahead) | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R2 M5 reclaim (as first built: only where production later restored; look-ahead) | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R3 keep setup across revision | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R2s + R3 | 2 | 1 | 1 | 0 | 50% | +4.3 | -12.9 | -8.6 | +4.3 | 12.9 |
| R2 + R3 (look-ahead) | 2 | 1 | 1 | 0 | 50% | +4.3 | -12.9 | -8.6 | +4.3 | 12.9 |
| R1 + R3 | 1 | 0 | 1 | 0 | 0% | +0.0 | -12.9 | -12.9 | +0.0 | 12.9 |
| R1 + R2s + R3 | 2 | 1 | 1 | 0 | 50% | +4.3 | -12.9 | -8.6 | +4.3 | 12.9 |
| R1 + R2 + R3 (look-ahead) | 2 | 1 | 1 | 0 | 50% | +4.3 | -12.9 | -8.6 | +4.3 | 12.9 |

### Replay: Excluding 11 December (17 Nov 21:00 - 10 Dec 21:00 UTC)

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross winning pips | Gross losing pips | Net pips | Change vs baseline | Max drawdown |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (production rules) | 26 | 9 | 13 | 4 | 35% | +173.6 | -115.9 | +57.7 | +0.0 | 41.5 |
| R1 early arming | 34 | 14 | 15 | 5 | 41% | +209.3 | -147.4 | +61.9 | +4.2 | 52.0 |
| R2s M5 reclaim, strict (no look-ahead) | 28 | 9 | 15 | 4 | 32% | +173.6 | -135.9 | +37.7 | -20.0 | 61.5 |
| R2 M5 reclaim (as first built: only where production later restored; look-ahead) | 27 | 9 | 14 | 4 | 33% | +173.6 | -127.1 | +46.5 | -11.2 | 52.7 |
| R3 keep setup across revision | 26 | 9 | 13 | 4 | 35% | +173.6 | -115.9 | +57.7 | +0.0 | 41.5 |
| R2s + R3 | 28 | 9 | 15 | 4 | 32% | +173.6 | -135.9 | +37.7 | -20.0 | 61.5 |
| R2 + R3 (look-ahead) | 27 | 9 | 14 | 4 | 33% | +173.6 | -127.1 | +46.5 | -11.2 | 52.7 |
| R1 + R3 | 35 | 14 | 16 | 5 | 40% | +209.3 | -147.9 | +61.4 | +3.7 | 52.0 |
| R1 + R2s + R3 | 36 | 14 | 17 | 5 | 39% | +209.3 | -156.7 | +52.6 | -5.1 | 60.8 |
| R1 + R2 + R3 (look-ahead) | 35 | 14 | 16 | 5 | 40% | +209.3 | -147.9 | +61.4 | +3.7 | 52.0 |

### Replay: Whole period (17 Nov 21:00 - 11 Dec 17:30 UTC)

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross winning pips | Gross losing pips | Net pips | Change vs baseline | Max drawdown |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (production rules) | 27 | 9 | 14 | 4 | 33% | +173.6 | -128.8 | +44.8 | +0.0 | 41.5 |
| R1 early arming | 35 | 14 | 16 | 5 | 40% | +209.3 | -160.3 | +49.0 | +4.2 | 52.0 |
| R2s M5 reclaim, strict (no look-ahead) | 29 | 9 | 16 | 4 | 31% | +173.6 | -148.8 | +24.8 | -20.0 | 61.5 |
| R2 M5 reclaim (as first built: only where production later restored; look-ahead) | 28 | 9 | 15 | 4 | 32% | +173.6 | -140.0 | +33.6 | -11.2 | 52.7 |
| R3 keep setup across revision | 27 | 9 | 14 | 4 | 33% | +173.6 | -128.8 | +44.8 | +0.0 | 41.5 |
| R2s + R3 | 30 | 10 | 16 | 4 | 33% | +177.9 | -148.8 | +29.1 | -15.7 | 61.5 |
| R2 + R3 (look-ahead) | 29 | 10 | 15 | 4 | 34% | +177.9 | -140.0 | +37.9 | -6.9 | 52.7 |
| R1 + R3 | 36 | 14 | 17 | 5 | 39% | +209.3 | -160.8 | +48.5 | +3.7 | 52.0 |
| R1 + R2s + R3 | 38 | 15 | 18 | 5 | 39% | +213.6 | -169.6 | +44.0 | -0.8 | 60.8 |
| R1 + R2 + R3 (look-ahead) | 37 | 15 | 17 | 5 | 41% | +213.6 | -160.8 | +52.8 | +8.0 | 52.0 |

### Missed trades recovered, losing trades added, winners displaced

Each line is a trade that differs from the baseline (replay pips). "Recovered" means a move the production rules missed that the variant trades at a valid zone. "Added loser" means a losing trade the baseline does not have. "Displaced" means a baseline trade the variant no longer takes, always because of the at-most-one-open-each-way rule or one trade per test key (D-8).

**R1, early arming (+4.2 whole period, +4.2 excluding 11 Dec, 0 on 11 Dec).** 12 trades added and 4 displaced.
- *Recovered (earlier entry on a zone production issued later):*
  - 27 Nov 14:25 SELL -59: +2.5.
  - 27 Nov 16:35 BUY -62: 0.0.
  - 10 Dec 08:00 SELL -141: +6.8. This is a genuine miss that production armed too late.
- *From provisional zones production never issued:*
  - 23 Nov 14:35 SELL: +13.4.
  - 26 Nov 11:50 SELL: **−11.2**.
  - 27 Nov 15:50 SELL: **−2.5**.
  - 7 Dec 06:25 BUY: +5.8.
  - 7 Dec 13:35 BUY: **−14.2**.
- *Knock-ons (recorded opportunities reached because an earlier trade changed):*
  - 2 Dec 12:10 SELL: +3.5.
  - 4 Dec 17:10 BUY: **−14.9**.
  - 7 Dec 09:15 SELL: +3.4.
  - 7 Dec 15:20 BUY: +9.4.
- *Displaced baseline trades:*
  - 27 Nov 17:40 SELL: −0.7.
  - 7 Dec 08:00 BUY: **+6.2 (a winner lost)**.
  - 7 Dec 09:20 SELL: +2.9 (replaced by 09:15, +3.4).
  - 7 Dec 14:45 BUY: −10.6 (replaced by 15:20, +9.4).
- *Net effect:* 4 added losers (−42.8) and 1 displaced winner (+6.2). The gain rests on the 23 Nov +13.4 and the 7 Dec 15:20 replacement.

**R2s, strict 5-minute reclaim (−20.0 whole period, −20.0 excluding 11 Dec, 0 on 11 Dec).** It recovers nothing, adds 2 losers and displaces none.
- 26 Nov 11:50 SELL -38#t2: **−11.2**, stopped. The window was restored 11:20–12:00, and production never restored this zone.
- 27 Nov 08:40 SELL -53: **−8.8**, stopped at 08:45. The window was restored 07:35–09:00, and production never restored this zone. Both are zones whose hourly break held: the market went on through them.
- On 11 Dec alone, R2s restores -151 from 16:20, but without R3 the 17:10 trigger is still lost to the revision.

**R2, look-ahead reference (−11.2).** It adds only 26 Nov 11:50, −11.2. Even with hindsight about which breaks production later restored, the earlier reclaim lost.

**R3, keep the setup across a revision (0.0 in every period).** It recovers nothing, adds nothing and displaces nothing. The 3 eligible discarded triggers were all refused by existing rules (section 3).

**R2s + R3 (−15.7 whole period, −20.0 excluding 11 Dec, +4.3 on 11 Dec).**
- Recovered: **11 Dec 17:10 SELL -151, fill 12912.9, stop 13.5, +4.3**. This is the incident trade.
- Added losers: the two R2s losers above (−20.0).
- Displaced: none.

**R2 + R3, look-ahead (−6.9).** It has the 11 Dec +4.3 and the 26 Nov −11.2.

**R1 + R3 (+3.7).** It is R1 plus 2 Dec 07:30 SELL -88, **−0.5** (R3 acting on a provisional zone's moving edges), with the same 4 trades displaced as R1.

**R1 + R2s + R3 (−0.8 whole period, −5.1 excluding 11 Dec, +4.3 on 11 Dec).** It is R1's 12 additions plus 2 Dec 07:30 (−0.5), the two R2s losers (−20.0) and 11 Dec 17:10 (+4.3), with R1's 4 displacements. It has 38 trades and a drawdown of 60.8 against 41.5.

**R1 + R2 + R3, look-ahead (+8.0).** It is the best figure only because R2's look-ahead keeps out the 27 Nov −8.8. It cannot be achieved live.

## 5. Recommendation

**Change no trading rule on this evidence.**

- **R1 (early arming on provisional zones):** +4.2 pips over 27 trading days, from 8 more trades. Drawdown rises from 41.5 to 52.0.
  - 80% of provisional windows were never confirmed: 70 disappeared and 17 were dropped, out of 149.
  - Three of the four larger added losers come from such zones or their knock-ons.
  - Only one added trade is a clean recovered miss (10 Dec 08:00, +6.8).
  - The gain is within the noise of single trades.
- **R2s (5-minute reclaim of a broken zone):** −20.0 pips, with drawdown up to 61.5.
  - It recovers no trade on its own, and its only two new trades are losers at zones whose hourly break held.
  - The 11 Dec +4.3 needs R3 as well. Even then, R2s + R3 is −15.7.
  - The hourly confirmation in OD-31 is doing its job. Do not adopt R2s.
- **R3 (keep a triggered setup across an in-place edge revision):** neutral in history.
  - The discarding is real and proven: 5 of 23 revisions discarded 8 triggers.
  - But existing rules would have refused every eligible one, except where R2s re-armed the zone first.
  - It has no cost on this history, but there is also no demonstrated gain to justify touching STP structural code.
- **Optional, observation only (owner's decision):** have STP structural log a trigger it discards because the zone edges no longer match. Today these are dropped without any record. Nothing in this report depends on it, and nothing has been built.

## Files

Harness `~/research/stp_sg_20261210`, commit 60aedb0 (local research repository, no remote):
- `timing/sweep.py`: the read-only 5-minute plan sweep.
- `timing/consistency.py`, `consistency.txt`: hours reproduced.
- `timing/build_prov.py`, `timing/prov.json`: R1's provisional windows.
- `provisional.py`: the R1 overlay.
- `reclaim.py`: R2 and R2s (`REPLAY_STP_R2=1|strict`).
- `qualify.py`: R3 (`REPLAY_STP_QUALIFY=R3`).
- `stpsrc.py`: the switches.
- `jobs_timing*.json`: the 41 jobs.
- `timing_report.py`, `timing/report_tables.md`: the tables.

**Housekeeping:** during the study a replay script wrote one stray output file into the production working folder. It was untracked and was moved out at once; git showed no change. The script now writes only to absolute research paths.
