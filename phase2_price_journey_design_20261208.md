# Phase 2 design: price journey and projected destination

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 2 of 6. **Status:** approved (P2-D1 to P2-D6, 8 December 2026) and built. The implementation note
`phase2_implementation_20261208.md` §3 corrects some of the hand-worked figures in section 4 below (test numbers,
Monday's rejection time) and makes four rules precise (P2-I1 to P2-I4).
**Date:** Tuesday 8 December 2026.
**Builds on:** Phase 1, the Market Context (`phase1_market_context_timeframes_20261208.md`,
`phase1_implementation_20261208.md`). Phase 1 is built and functionally verified, and awaits integration (P1-D8).
**Bounds:** PD-02 to PD-08. This phase adds no new governing component, no recorder, no shadow mode and no observation
period. It does no profitability backtesting and optimises no parameter. Production is unchanged.

---

## 1. Summary

Phase 2 adds a **price journey** to the Market Analyser's context. On every 5-minute candle the context will say:

- **origin:** where the active directional move started;
- **direction and distance:** which way it is going and how far it has come, in pips and as a share of the ADR;
- **destination:** the structural zone it is heading for, and the 4-hour limit beyond which the larger structure
  breaks;
- **remaining travel:** how far is left to the destination and to that limit;
- **arrival:** whether price has reached the destination;
- **outcome:** whether the journey has continued through the destination, been rejected there, or been invalidated.

Every rule reuses something that already exists:
- the Phase 1 hourly layer's confirmed breakouts, false breakouts and stalls;
- the planner's zone map and its destination rule (intermediate, primary, extended);
- the planner's 3-pip touch rule for arrival;
- the analyser's 2-close confirmation;
- STP's zone-break and structure-break invalidation conventions.

No new number is introduced.

**Integration (PD-08).** The journey is part of the context that trading reads (`analyser.context.current()`). It
has no separate switch, file or process. It is built to answer the questions that Phase 4 (admission) and Phase 5
(trade management) will ask in trading; section 7 names them. Phase 1 and Phase 2 go live together with the first
of those consumers, not on their own.

**What it does not claim.** The STP validation of 20 November 2026 found that structural destinations are reached at
about the rate a random walk would give. The destination is therefore **where price will meet structure**, the
place where a journey continues, stalls or is rejected. It is not a forecast that price will get there. Phase 2's
value is in recognising arrival, continuation and rejection at the time, which the bot does not do today.

---

## 2. What exists today, and the gaps

| Capability | Where | Used for Phase 2 as |
|---|---|---|
| Hourly confirmed breakout (2 closes), false breakout, stall (24 candles), equal swings, failed-breakout extremes | Phase 1 `analyser/context_hourly.py` | What starts, pauses or reverses a journey (J-1, J-9) |
| 4-hour direction, condition, move start, move size, invalidation | Phase 1 4-hour layer (STP's `planner/assess.py`) | The 4-hour journey and the structural limit (J-4, J-10) |
| Zone map: Major / Moderate / Minor zones from every level family | `planner/zones.py` (Phase 1 barriers) | Destinations (J-4) |
| Destination rule: intermediate = nearest zone beyond, primary = first Major, extended = second Major | `planner/assess.py` | The same rule, from price in the journey's direction (J-4) |
| Touch rule: within 3 pips, coming from the right side | `planner/zones.py` `interacts` / `reached` | Arrival (J-6) |
| "Wholly clear" of a zone; zone test count | `planner/zones.py` | Rejection re-arming; tests at a destination (J-8) |
| Zone break (hourly close 3 pips beyond); structure break (4-hour close 3 pips beyond the last swing) | `planner/assess.py` invalidation | Invalidation (J-9, J-10) |
| ADR (20 weekdays) | `planner/measure.py` | Distance as a share of ADR, reported only (FC-03: ADR never rules a destination out) |

**Gaps:**

- **G-1. No journey.** The bot has no record of the current move: where it started, how far it has come, where it
  is heading or what happened when it got there. The planner works out destinations only for STP's entry plans,
  not for the move price is actually making.
- **G-2. The origin is known late.** An hourly swing low is confirmed up to 4 hours after it forms; Friday's 12917.3
  low was confirmed at 14:00, after the rally had begun. A journey needs its origin as soon as the move is
  confirmed.
- **G-3. No arrival, continuation or rejection.** On Monday at 08:40 the hourly layer confirmed a breakout up.
  Nothing said that price was at the same Major zone that had rejected it on Friday, was being tested for the second
  time, and was 19 pips below the 4-hour invalidation.
- **G-4. Destinations jump between hourly re-plans.** The zone map is rebuilt every hour, and the same resistance
  appears as 13003.5–13014.2, 13003.8–13014.2, then 13007.6–13018. A journey must keep its destination through
  those small redraws.
- **G-5. Room is measured to the nearest barrier, not the destination.** Phase 1's `room()` gives the nearest zone of
  any class. The breakout strategies' `room_to_level` uses daily pivots only. Neither says how far is left to the
  place the journey is heading.

---

## 3. Definitions

### Two journeys

- **The active journey (hourly scale)** is the move price is making now. It is started and ended by the Phase 1
  hourly layer.
- **The 4-hour journey** is the larger move it sits inside. It comes from the Phase 1 4-hour layer (STP's
  calculations, read as context only), with a destination and remaining travel added by the same rules.

The active journey is **with** or **against** the 4-hour journey. An active journey against it (Friday's rally inside
a bearish 4-hour move) is a correction or a reversal attempt. Its **structural limit** is the 4-hour invalidation:
beyond it, the 4-hour journey breaks.

### Rules (proposed)

- **J-1. Start.** A journey starts when the hourly layer confirms a move: a breakout confirmed by 2 closes, or an
  established trend.
  - A confirmation in the **same** direction as the current journey resumes that journey. It keeps its origin; this
    is a **continuation**.
  - A confirmation in the **opposite** direction ends the current journey as REVERSED and starts a new one.

- **J-2. Origin.** The most extreme price against the journey's direction since the hourly layer last confirmed a
  move the other way. It is read from finished 5-minute candles, so it is known at once (G-2). It is labelled with
  the hourly or 4-hour swing when that swing is later confirmed. It never moves while the journey lives.

- **J-3. Distance.** From the origin to the journey's extreme so far, in pips and as a share of the ADR. After the
  extreme, the **retracement**: pips back from it, and the share of the distance travelled.

- **J-4. Destinations.** The planner's own rule, applied from price in the journey's direction:
  - **intermediate:** the nearest Moderate or Major zone wholly ahead;
  - **primary:** the first Major zone wholly ahead;
  - **extended:** the second Major zone ahead;
  - **structural limit:** the 4-hour invalidation, for a journey against the 4-hour direction.

  When the hourly re-plan redraws the zone map, a destination keeps its identity while the new zone overlaps the old
  one (G-4); otherwise it is chosen again. If there is no Major zone ahead in the map, the primary destination is
  "none in the map" and that is reported. No distance or ADR limit is applied (FC-03; owner, 20 November 2026).

- **J-5. Remaining travel.** From price to the primary destination's near edge and far edge, and to the structural
  limit, in pips and as a share of the ADR. It is 0 at or inside the destination.

- **J-6. Arrival.** A finished 5-minute candle reaches the primary destination by the planner's touch rule (within 3
  pips, from the journey's side). Status ARRIVED. The arrival is counted as a test of that zone.

- **J-7. Continuation through the destination.** After arrival, 2 finished 5-minute closes beyond the destination's
  far edge (the analyser's 2-close confirmation). The destination is recorded as **passed** and the next zone ahead
  becomes primary (J-4). Status UNDER WAY.

- **J-8. Rejection.** After arrival, 2 finished 5-minute closes back beyond the destination's near edge, on the side
  the journey came from. Status REJECTED, with the zone and the journey's extreme recorded. A later return to the
  same zone is a **retest** (ARRIVED again, test 2, 3, ...). A rejection does not end the journey: only J-1 or J-9
  does.

- **J-9. Pause, reversal and invalidation.**
  - **Pause:** the hourly layer's stall (no new extreme for 24 candles) sets PAUSED; origin, extreme and
    destination are kept.
  - **Reversal:** an opposite confirmation ends the journey as REVERSED (J-1).
  - **Invalidation:** a finished hourly close 3 pips beyond the **origin** ends it as INVALIDATED. This is STP's
    zone-break convention applied to the origin.
  - A false breakout that the hourly layer calls back sets the journey that breakout started (or resumed) to
    REJECTED at the range boundary.

- **J-10. The 4-hour journey.**
  - Origin and direction: the Phase 1 4-hour layer (the last opposite 4-hour swing).
  - Destination and remaining travel: J-4 and J-5.
  - Arrival: J-6.
  - Condition (CONTINUATION, CORRECTION_ACTIVE, ...): STP's, unchanged.
  - Invalidation: STP's 4-hour close 3 pips beyond the last swing.
  - When a new 4-hour swing is confirmed (Tuesday 00:00), the 4-hour journey's origin moves to it, as Phase 1
    already does.

**Statuses:** UNDER WAY, ARRIVED, REJECTED, PAUSED (live); REVERSED, INVALIDATED (ended). Each change carries its
reason in words, like every other context layer.

---

## 4. Worked example: Friday 4 to Tuesday 8 December 2026

The figures below were worked by hand against rules J-1 to J-10 from the stored candles, the Phase 1 hourly layer's
recorded changes, and the Phase 1 zone map at each moment. The implementation must reproduce them (section 8).
Sell prices; times UTC. ADR 77.4 pips on Friday and 76.1 on Monday.

### Friday: the bearish journey ends; the reversal rally to resistance

| Time | Active journey | 4-hour journey |
|---|---|---|
| 05:35 | **Down journey starts** (2 closes below the range floor 12951.5). Origin **13035.6** (Wed 02 Dec 11:45: the highest price since the last confirmed up move, Wed 11:25). No Major zone below in the map: primary "none in the map". Intermediate: Moderate 12938.7–12950 | BEARISH, CONTINUATION from 05:55; origin 4-hour swing high 13035.6; invalidation 13038.6 |
| 06:05 / 06:20 | Rejected at the range floor (false breakout); resumed at 06:20 | — |
| 10:15 | Extreme **12917.3**: travelled **118.3 pips (1.53 ADR)**. Arrives at the Moderate zone 12912.6–12922.5 (intermediate) | Move 118.3 pips, 1.53 ADR |
| 12:15 | **PAUSED**: the hourly layer's stall (no new low for 24 candles) | — |
| 12:50 | **REVERSED**: up confirmed above 12951.5. **Up journey starts**: origin **12917.3** (known at once; the hourly swing low is only confirmed at 14:00). Against the 4-hour direction: structural limit **13038.6**. Primary: Major **12989.9–13000**; extended: Major 13003.5–13014.2 (redrawn 13003.8–13014.2 at the 13:00 re-plan: same destination by J-4). Remaining: **35.7 pips** to the primary destination, 84.4 to the limit | 12:55: CORRECTION_ACTIVE |
| 13:05 | Rejected at the range boundary 12951.5 (false breakout); journey kept | — |
| 13:30 | **ARRIVED** at the primary destination 12989.9–13000 (the payrolls candle: high 13005.9, close 13004.4) | — |
| 13:35 | Resumed (2 closes above 12951.5). **Continued through 12989.9–13000** (2 closes beyond 13000: 13004.4, 13006.9); it is passed. **ARRIVED** at the next Major, 13003.8–13014.2, extreme **13012.7**: travelled **95.4 pips (1.23 ADR)**. Remaining to the structural limit **25.9 pips** | — |
| 13:50 | **REJECTED** at Major 13003.8–13014.2 (2 closes back below 13003.8: 12993.9, 12987.8) | — |
| 15:35 | PAUSED (hourly stall; the hourly layer reads ranging). Retracement so far 35.9 pips (38%) | — |

The hourly layer called the end of the rally at 15:35. The journey shows it at **13:50**, with the reason: rejected
at the second Major zone, 25.9 pips short of the 4-hour limit, after 1.23 ADR.

### Weekend and Monday: the continuation back to the same resistance, and the second rejection

| Time | Active journey | 4-hour journey |
|---|---|---|
| Fri close – Sun 21:00 | **Up journey held**: REJECTED / PAUSED; origin 12917.3, extreme 13012.7, destination Major 13007.6–13018 (the same resistance, redrawn: J-4 identity), structural limit 13038.6 | BEARISH, CORRECTION_ACTIVE; held |
| Sun 21:55 | Retracement low **12972.8**: 39.9 pips (42% of the travel). No hourly close below the origin: the journey is not invalidated | — |
| Mon 07:55 | Price 12993.2. Remaining: **14.4 pips** to the destination's near edge (13007.6), 24.8 to its far edge, 45.4 to the structural limit | — |
| Mon 08:05 | **ARRIVED again: retest (test 2)** of Major 13007.6–13018 (high 13006.3, within 3 pips) | — |
| Mon 08:40 | Hourly breakout above 13012.7: **the journey resumes (continuation)**, origin still 12917.3. Price 13019.5, **one** close beyond the zone (not 2): **not through it**. Remaining to the structural limit **19.1 pips**; travelled 103.2 pips (1.36 ADR) to 13020.5 | — |
| Mon 09:25 | **REJECTED a second time** at Major 13007.6–13018 (2 closes back below 13007.6: 13005.3, 13007.5). The hourly layer called its false breakout at 09:20 | — |
| Mon 13:00 | Retracement low 12977.1: 43.4 pips (42%) | — |
| Tue 00:00 | — | **New 4-hour swing high 13020.5** (a lower high): the 4-hour journey's origin moves to 13020.5; invalidation **13023.5**. The up journey's structural limit is now **3 pips** above its extreme |

**What the journey adds over Phase 1 at 08:40 on Monday.** The hourly layer reads "emerging trend up, breakout".
The journey reads:
- this is the continuation of Friday's rally from 12917.3;
- it is at the Major zone that rejected it on Friday, and this is test 2;
- it is not through the zone (one close beyond, not 2);
- the 4-hour invalidation is 19 pips away;
- it has travelled 1.36 ADR.

Those are the facts that Phase 4 (should a continuation buy be admitted here?) and Phase 5 (should open buys keep
their profit at this zone, which reached +28.2 on 7 December?) need.

---

## 5. What the context will carry

New fields in `MarketContext`, part of `as_dict()`, `current.json`, `context_changes.jsonl` and the daily review:

- **`journey`, the active journey:**
  - direction, status, start time and how it started;
  - origin: price, time, and its swing label once confirmed;
  - extreme: price and time;
  - travelled: pips and share of ADR;
  - retracement: pips and share of the travel;
  - relation to the 4-hour journey (with / against);
  - destinations: intermediate, primary and extended zones; the structural limit;
  - zones passed;
  - remaining travel: to the primary's near and far edges and to the limit, in pips and ADR;
  - arrivals and rejections, with the test number;
  - the reason for the latest change.
- **`h4_journey`:** the Phase 1 4-hour layer plus a destination, remaining travel and arrival.
- **Questions for the consumers:**
  - `journey_for("buy"/"sell")`: the journey if it is in that direction, otherwise `None`;
  - `remaining("buy"/"sell")`;
  - `at_destination()`;
  - `rejected_at()`: the zone and test number;
  - `beyond_destination()`.

**Implementation:** a new `analyser/journey.py`, stepped by the existing `ContextEngine` on each 5-minute candle, after
the hourly layer. It is rebuilt from the same weekly anchor, so a live run, a restart and a replay agree.
- No new switch: it is part of `MARKET_CONTEXT`.
- No new file and no new process.
- No change to any strategy, to STP, to the planner, or to the recorder.

Expected cost: below the 0.15 s per candle of Phase 1 (one pass over a candle; zone overlap checks at the hourly
re-plan).

---

## 6. Interaction with the earlier evidence

- **Remaining travel against risk (4 December 2026, closed).** No cut-off on travel or room improved the replays,
  and the owner kept the existing rules. Phase 2 therefore proposes **no admission rule**. It supplies the journey's
  facts. Whether and how admission uses them is Phase 4's decision, under PD-05 (no speculative restrictions).
- **STP destinations (20 November 2026).** Destinations are reached at about random-walk rates (section 1). Phase 2
  uses them as the place where structure is met, and acts on what happens there (J-6 to J-8), not on a prediction
  that price will arrive.
- **Destination take-profit study (3 December 2026).** STP's primary destination as a take-profit, with the level
  exit kept, was the only exit variant that helped, on thin evidence (3 trades). It is noted for Phase 5. It is not
  adopted here.

---

## 7. Which trading decisions will use the journey (PD-08)

| Consumer (phase) | Question it will ask | Journey fields | 4–8 Dec example |
|---|---|---|---|
| Phase 4: admission of with-journey continuation entries | Is the move at, or rejected from, its destination? How much is left before the destination and the 4-hour limit? | status, `rejected_at`, `remaining`, relation to 4-hour | Mon 08:22–08:40 buys at the twice-tested Major zone, 19 pips under the 4-hour limit |
| Phase 4: admission of reversal / fade entries | Has the journey arrived at a Major destination and been rejected there? | ARRIVED / REJECTED, test number, travelled ADR | Fri 13:50 and Mon 09:25 rejections |
| Phase 5: management of open trades with the journey | Has the journey arrived at its destination, or been rejected there, while the trade is in profit? | ARRIVED / REJECTED, destination edges | 7 Dec open buys up to +28.2 at 13007.6–13018 |
| Phase 5: management of open trades against the journey | Has the journey continued through the zone that was supposed to stop it? | passed zones, UNDER WAY after a destination | — |
| Phase 3: classification | A journey PAUSED or REJECTED versus UNDER WAY | status | Mon 09:25 to Tue: ranging after the second rejection |
| Phase 6: exhaustion | Distance travelled against the ADR at a Major destination | travelled ADR, arrivals | 1.53 ADR on Fri 10:15; 1.36 ADR at Mon 08:40 |

Each of those uses will be designed and approved in its own phase. Phase 2 makes no trading decision. It is built
so that each of them is one call on the context, with no new analysis.

---

## 8. Functional acceptance criteria (on the stored candles of 2–8 December 2026)

| ID | Criterion |
|---|---|
| P2-FAC-1 | **Determinism.** Live steps, a restart part-way through and `context_at()` give identical journeys (as Phase 1 FAC-1) |
| P2-FAC-2 | **Known at the time.** With the store cut off at the moment, the journey is identical (as Phase 1 FAC-2). The Friday up journey's origin 12917.3 is available at 12:50, before the hourly swing is confirmed at 14:00 |
| P2-FAC-3 | **Friday's down journey.** Started 05:35, origin 13035.6; extreme 12917.3, 118.3 pips, 1.53 ADR; no Major destination in the map; PAUSED at 12:15; REVERSED at 12:50 |
| P2-FAC-4 | **Friday's up journey.** Origin 12917.3, against the 4-hour direction, structural limit 13038.6; primary destination 12989.9–13000 at 12:50 with 35.7 pips remaining; arrival 13:30; that zone passed at 13:35; ARRIVED at 13003.8–13014.2 (13:35); REJECTED at 13:50; extreme 13012.7, 95.4 pips, 1.23 ADR |
| P2-FAC-5 | **Weekend persistence.** At Sun 21:00 the up journey, its origin, extreme, rejection and destination (13007.6–13018 by identity) are as at Friday's close; not invalidated by the 12972.8 low |
| P2-FAC-6 | **Monday's continuation.** Remaining 14.4 pips at 07:55; retest (test 2) at 08:05; resumed at 08:40 with origin 12917.3; not through the zone at 08:40 (one close beyond); structural limit 19.1 pips away; REJECTED (test 2) at 09:25 |
| P2-FAC-7 | **The 4-hour journey.** BEARISH from 13035.6; correction from 12:55 Friday; at Tue 00:00 its origin becomes 13020.5 and the invalidation 13023.5, and the active up journey's structural limit follows |
| P2-FAC-8 | **Every change explains itself** in words, in `current.json`, `context_changes.jsonl` and the daily review |
| P2-FAC-9 | **No effect on trading.** No trading module reads the journey until Phase 4 or 5 is approved; the price service is unaffected by a journey failure (the context is withdrawn, as in Phase 1) |
| P2-FAC-10 | **Synthetic cases** (technical tests): invalidation by an hourly close 3 pips beyond the origin; continuation through a destination then arrival at the next; a destination redrawn by the hourly re-plan keeps its identity while it overlaps; no Major ahead gives "none in the map" |

---

## 9. Decisions for the owner

| ID | Question | Recommendation |
|---|---|---|
| P2-D1 | Adopt the journey definitions J-1 to J-10, with the two journeys (active hourly journey inside the 4-hour journey) | Yes |
| P2-D2 | Destinations by the planner's existing rule (intermediate, primary = first Major, extended = second Major) plus the 4-hour invalidation as the structural limit for a journey against the 4-hour direction; no distance or ADR limit | Yes |
| P2-D3 | Arrival by the existing 3-pip touch rule; continuation and rejection by 2 finished 5-minute closes beyond the far or near edge; invalidation by an hourly close 3 pips beyond the origin | Yes (all existing numbers) |
| P2-D4 | A same-direction confirmation after a pause or rejection resumes the same journey (Monday continues Friday's rally from 12917.3), rather than starting a new one from the range low | Yes: it keeps the whole move's distance and the zone's test count |
| P2-D5 | The journey is part of the Market Context: no switch, file or process of its own; it goes live with Phase 1 and the first Phase 4 or 5 consumer | Yes (PD-08, P1-D8) |
| P2-D6 | Acceptance criteria P2-FAC-1 to P2-FAC-10 as Phase 2's completion test | Yes |

On approval, implementation is on the branch `market-context-phase1`, followed by the tests in section 8 and a short
implementation note. Phase 3 does not start without approval.
