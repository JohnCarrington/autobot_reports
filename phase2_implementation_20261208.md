# Phase 2 implementation: the price journey in the Market Context

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 2 of 6, price journey and projected destination.
**Status: built and functionally verified, awaiting integration** (branch `market-context-phase1`; not deployed;
P1-D8 and P2-D5).
**Date:** Tuesday 8 December 2026.
**Approval:** P2-D1 to P2-D6 (owner, 8 December 2026). Design: `phase2_price_journey_design_20261208.md`.
**Production:** unchanged (`92dc2be`).

---

## 1. What was built

`analyser/journey.py` is stepped by the Market Context engine on every 5-minute candle, after the hourly layer.
It is part of `MARKET_CONTEXT`, with no switch, file or process of its own. Trading code will read:
- `ctx.journey`: the active journey (rules J-1 to J-9);
- `ctx.h4_journey`: the 4-hour journey (J-10);
- the questions `journey_for("buy"/"sell")`, `remaining(...)`, `at_destination()`, `rejected_at()` and
  `passed_destinations()`.

Changes go to the existing `context_changes.jsonl` as layer `journey`, with a reason in words, and to the daily
review and the `timeline` command.

| File | Change |
|---|---|
| `analyser/journey.py` | New: J-1 to J-10, the frozen views the context carries |
| `analyser/context.py` | The journey fields and questions; the engine steps the journey; the hourly re-plan is memoised |
| `analyser/context_report.py` | The journey in the timeline and the daily review |
| `docs/ANALYSER.md` | Documented |
| `tests/technical/test_journey.py` | 12 tests: the rules on made-up candles; nothing in trading reads the journey |
| `tests/functional/test_market_context_real_candles.py` | 7 Phase 2 acceptance tests on the stored candles (21 in the file) |

No strategy, STP, planner or recorder code changed. No new number.

---

## 2. Acceptance criteria

All checked on the stored candles of 2–8 December 2026.

| Criterion | Result | Evidence |
|---|---|---|
| P2-FAC-1 determinism | **Pass** | Live steps, a restart part-way through and a replay give identical contexts, journey included |
| P2-FAC-2 known at the time | **Pass** | Identical with the store cut off at the moment. The up journey's origin 12917.3 (Fri 10:15) is available at 12:50, before the hourly swing is confirmed at 14:00 |
| P2-FAC-3 Friday's down journey | **Pass** (see §3, item 1) | Origin 13035.6; extreme 12917.3, 118.3 pips, 1.53 ADR; PAUSED 12:15; REVERSED 12:50 |
| P2-FAC-4 Friday's rally | **Pass** (§3, item 3) | Origin 12917.3, against the 4-hour direction, limit 13038.6. Primary 12989.9–13000 with 35.7 pips remaining at 12:50. Arrived 13:30; passed 13:35. ARRIVED at 13003.8–13014.2 (13:35); extreme 13012.7, 95.4 pips, 1.23 ADR; REJECTED 13:50 |
| P2-FAC-5 weekend | **Pass** | Fri 21:55 and Sun 21:00: same direction, origin, extreme, status and test count. The destination is redrawn as 13009.7–13018: the same zone by identity. Not invalidated by 12972.8 |
| P2-FAC-6 Monday | **Pass** (§3, items 2 and 4) | Remaining 14.4 / 24.8 / 45.4 pips at 07:55. Arrived 08:05 (**test 6**). Resumed 08:40 with origin 12917.3, not through the zone, 19.1 pips to the limit, 103.2 pips (1.36 ADR). **REJECTED at 09:40** (test 6) |
| P2-FAC-7 4-hour journey | **Pass** | Down from 13035.6, CORRECTION_ACTIVE. At Tue 00:05 its origin is 13020.5 and the invalidation 13023.5; the active journey's limit follows |
| P2-FAC-8 explanation | **Pass** | Every journey change carries its reason; the journey is in `as_dict()` and `current.json` |
| P2-FAC-9 no effect on trading | **Pass** | No trading, STP or planner module reads the journey (test). It fails safe with the context (Phase 1) |
| P2-FAC-10 synthetic cases | **Pass** | Invalidation; continuation then arrival; crossing a zone without a touch; redraw identity; no Major ahead; resume, reverse, false breakout; the structural limit; replay from creation |

---

## 3. Where the implementation differs from the design's hand-worked figures

The rules are the approved ones. These points correct my hand working in the design, or make a rule precise where
the stored candles showed it was needed (P2-I1 to P2-I5 in the register).

1. **Friday's down journey began on Wednesday.** Under J-1 and P2-D4 it was created at Wed 2 Dec 15:15 and
   resumed at Fri 05:35, not started there. The origin is the same (13035.6).
2. **The resistance was tested 5 times on Friday.** By the approved touch rule, price came within 3 pips of
   13003.8–13014.2 four more times on Friday afternoon (15:00, 15:50, 16:00 and 16:40), each followed by a
   rejection. Monday 08:05 is therefore **test 6**, not test 2. Monday 11:15 and 11:35 are tests 7 and 8.
3. **Remaining travel is measured from price.** At 13:35 Friday it is 31.7 pips to the 4-hour limit, from the
   13006.9 close. The design's 25.9 was measured from the extreme.
4. **P2-I2, rejection needs closes outside the 3-pip arrival distance.**
   - Without this, a touch from just below followed by two closes still just below the zone counts as a rejection.
     On Monday that would have read "rejected" at 08:10, while price was about to go through the zone.
   - With it, Friday's rejection is unchanged (13:50). Monday's comes at **09:40** (closes 13004.0 and 13002.5)
     rather than 09:25.
   - The hourly layer's false breakout at 09:20 is recorded as well, as a rejection at the range boundary.
5. **P2-I1, "not yet behind price".** The primary destination is the first Major zone ahead of price *or
   containing it*. Friday's continuation at 13:35 ended inside the next zone (13003.8–13014.2), which is where the
   journey arrived. The 4-hour journey keeps the planner's "wholly ahead".
6. **P2-I3, crossing a zone passes it.** Closes beyond the far edge count whether or not the journey was marked as
   arrived there. Price can cross a zone in one candle, or after a rejection.
7. **P2-I4, a false breakout does not cancel the zone's own outcome.** It sets REJECTED at the range boundary.
   Arrival, continuation or rejection at the destination still follow.
8. **Friday morning's destination came and went.** The down journey's destination appeared in the 08:00 re-plan
   (Major 12938.7–12950) and price arrived at 08:15. The zone then dropped out of the next re-plan's Major list, so
   the journey went back to "no Major destination in the map" for the 12917.3 low. That is the J-4 identity rule
   working as approved.

**Journey events, Fri 00:00 to Tue 06:35:** 33. The hourly layer made 10 state changes; the analyser made 87.

---

## 4. Cost

- **Per 5-minute candle:** about 0.08 s, and about 1.5 s once an hour for the re-plan; unchanged from Phase 1.
- **Start-up:**
  - the journey's arrivals and rejections are worked out again from the journey's creation, re-planning each of
    its hours once;
  - a start-up on Monday at 10:00, during Friday's journey, took **38 s** in the price service, before the engine;
  - live candles are not affected once it is running, and replays share the memoised re-plans.

**P2-I5 (for the owner):**
- (a) accept the start-up time (restarts are rare and approved); or
- (b) at start-up, resume the journey from the existing `current.json` when it matches the replayed structure, and
  re-plan only the hours since.

**Owner's decision (8 December 2026): (a), accept the start-up time.**

---

## 5. Tests

- **Journey technical tests:** 12 passed.
- **Real-candle functional tests:** 21 passed (Phase 1 and Phase 2).
- **Full suite (pre-commit, Phase 2 commit `c98969e`):** 3,119 passed, 3 skipped (41 min). Branch pushed.

## 6. Next step

Phase 1 and Phase 2 are built and functionally verified, awaiting integration (commits `109f28d`, `c98969e`). Under PD-08 and P1-D8 they go live
together with their first trading consumer. Phase 3 (classification and transitions) does not start without
approval.
