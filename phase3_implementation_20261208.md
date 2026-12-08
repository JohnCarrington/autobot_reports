# Phase 3 implementation: the market regime in the Market Context

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 3 of 6, market classification and transitions.
**Status: built and functionally verified, awaiting integration** (branch `market-context-phase1`; not deployed;
PD-08 and P1-D8: it goes live with its first trading consumer, Phase 4).
**Date:** Tuesday 8 December 2026.
**Approval:** P3-D1 to P3-D5, including P3-FAC-9 to P3-FAC-12 (owner, 8 December 2026). Design:
`phase3_classification_transitions_design_20261208.md`. Requirements: PD-09 (RB-1 to RB-6), P4-Q1, P4-R1.
**Production:** unchanged (`92dc2be`).

---

## 1. What was built

`analyser/regime.py` is stepped by the Market Context engine on every 5-minute candle, after the journey. Trading code
will read `ctx.regime`:
- the regime and its direction, since when, and its cause;
- its relation to the 4-hour journey, and the 4-hour condition;
- the five-state equivalent (R-7);
- compression;
- in RANGING: the boundaries, price's position, the structural zone at each edge, and the latest test or rejection
  at an edge;
- the analyser's 5-minute state as timing, and a note when it disagrees with the regime.

Changes go to `context_changes.jsonl` as layer `regime`, and to the daily review and the timeline.

| File | Change |
|---|---|
| `analyser/regime.py` | New: R-2, R-3, R-4, R-6, R-7, the range edges, the frozen view |
| `analyser/context.py` | The `regime` field; the engine steps the regime after the journey; edges tracked from the start of the live range |
| `analyser/journey.py` | A destination leaving the Major zones at the re-plan is now explained (P2-FAC-8: it was silent) |
| `analyser/context_report.py` | The regime in the daily review |
| `docs/ANALYSER.md` | Documented |
| `tests/technical/test_regime.py` | 16 tests: the rules on made-up inputs; nothing in trading reads the regime |
| `tests/functional/test_market_context_real_candles.py` | Phase 3 acceptance tests on the stored candles (41 tests in the file) |
| `tests/technical/test_planner.py` | `analyser/regime.py` allowed to use the planner's touch rules, under the same conditions as the journey |

No strategy, STP, planner or recorder code changed. No new number.

---

## 2. The range edges (for RB-1, P3-FAC-12 and Phase 4)

In RANGING the regime watches each edge of the hourly range:
- **The edge's zone:** the Major (else Moderate) zone holding the boundary, otherwise the boundary itself. It is
  redrawn at each hourly re-plan.
- **Test:** a candle within 3 pips of the zone, coming from inside the range (`planner/zones.py interacts`).
- **Rejection:** after a test, 2 closes in a row more than 3 pips back inside. The test's own candle counts.
- **New test:** needs a candle wholly clear of the zone first (`wholly_clear`).
- **Close beyond the edge:** ends the test; the hourly layer judges whether the breakout is genuine.
- **A boundary that moves inside its own zone keeps the edge's test count.** On Monday evening the bottom moved
  from 12972.8 to 12975.3, inside the same support zone.

These are the facts Phase 4's admission method will use to admit a sell only at the resistance boundary after
rejection, and a buy only at the support boundary (P4-R1). Phase 3 decides nothing with them.

---

## 3. Acceptance criteria

All checked on the stored candles of 4–8 December 2026.

| Criterion | Result | Evidence |
|---|---|---|
| P3-FAC-1 determinism, known at the time | **Pass** | FAC-1 and FAC-2: identical contexts live, after a restart and in a replay, and with the store cut at the moment; `as_dict()` carries the regime |
| P3-FAC-2 Friday morning | **Pass** | EMERGING down 05:35 (breakout); RANGING 06:05 (false breakout); EMERGING down 06:20; AT BARRIER down 08:15 (arrival, 12938.7–12950); EMERGING down 08:55 (destination re-planned); RANGING 12:15 (stall) |
| P3-FAC-3 Friday's rally | **Pass** (§4, item 2) | EMERGING up **against** the 4-hour journey 12:50; RANGING 13:05 (false breakout); AT BARRIER up 13:35 (13003.8–13014.2); REVERSAL RISK up 13:50; again at 15:00 and 15:05 (test 2); RANGING from 15:35, held to Sunday 21:00 |
| P3-FAC-4 Monday | **Pass** | No change from Sunday 21:00 to 08:40; AT BARRIER up 08:40 (breakout into the destination); RANGING from 09:20, no change to Tuesday 07:50 |
| P3-FAC-5 changes with causes | **Pass** (§4, item 1) | 15 changes from Friday's opening range to Tuesday 07:50, each with a structural cause |
| P3-FAC-6 edge events do not change the regime | **Pass** (§4, item 3) | Monday 09:40 and 11:30 rejections at the top, 11:15 test, 13:10 rejection at the bottom: recorded, no regime change |
| P3-FAC-7 five-state map, timing | **Pass** | Monday 10:50: RANGING, five-state "ranging", 5-minute "emerging trend down", flagged "a move within the range, not a new trend". Friday 13:40: AT BARRIER up maps to "possible reversal" down |
| P3-FAC-8 no effect on trading | **Pass** | No trading, STP or planner module reads the regime (test). It fails safe with the context |
| **P3-FAC-9 Tuesday 07:45** | **Pass** | RANGING 12975.3–13007.0 since Monday 09:20; position 51; price inside the Major zone 12987.9–12997.9; top zone 12999.1–13010.1, bottom zone 12972.8–12979.8; **rejected at the top at 07:30 (test 2, extreme 12998.1)**; 5-minute "emerging trend down" flagged as a move within the range |
| **P3-FAC-10 Monday's trend calls** | **Pass** | None of the analyser's trend calls inside Monday's range changed the regime |
| **P3-FAC-11 genuine breakouts** | **Pass** | Friday 05:35, 06:20, 12:50, 13:35 and Monday 08:40 change the regime as breakouts; the false breakouts at Friday 06:05, 13:05 and Monday 09:20 return it to RANGING |
| **P3-FAC-12 what Phase 4 needs** | **Pass** | At all 12 acceptance example times (Monday 06:20 to Tuesday 07:45): RANGING, the position in the roadmap table, both edge zones, the latest edge event |

### Tuesday 8 December, as the regime records it

| Time | Event |
|---|---|
| 07:00 | testing the top, Major 12999.1–13010.1 (weekly pivot), test 1: high 12998.7 |
| 07:10 | rejected at the top (test 1): 2 closes back below 12996.1 |
| 07:25 | testing the top, test 2: high 12998.1 |
| 07:30 | **rejected at the top (test 2)** |
| **07:45** | **the level reversal and STP structural sells, at 12990.8 and 12990.1**: 5 to 6 pips under the rejection line (12996.1), 7 to 8 pips under the test's extreme, in the middle of the range, inside the Major zone 12987.9–12997.9 |
| 07:50 / 08:00 | test 3 and its rejection (extreme 12998.9) |
| 08:10 / 08:15 | test 4 and its rejection |

Before 07:00, the bottom of the range (12972.8–12979.8, daily S1) was tested and rejected 7 times between 22:45 Monday
and 06:05 Tuesday.

---

## 4. Where the implementation differs from the design

1. **15 changes, not 16.** The design counted Friday's opening range as a change. The timeline starts inside that
   range, so there are 15 changes after it: the same states at the same times.
2. **Friday's range widened at 16:55.** The stall at 15:35 began the range 12951.5–13012.7. At 16:55 the hourly layer
   widened it to 12917.3–13012.7. The regime stayed RANGING from 15:35; only its boundaries changed. The design gave
   the first boundaries.
3. **Edge test numbers count per range, not per journey.** The design's "tests 7 and 8" at the Monday top are the
   journey's test numbers. The range that began at Monday 09:20 counts its own: the 11:15 test is the top's test 2.
4. **Friday 08:55 is now caused by "destination re-planned".** The journey used to drop its destination at the
   re-plan without saying so. It now records it (a Phase 2 explanation fix; no behaviour change).

---

## 5. Cost

- **Per candle:** negligible. The regime reads layers already worked out, and the edges reuse the journey's memoised
  re-plans.
- **Start-up:** the edges are tracked from the start of the live range. A cold start at Tuesday 07:45 took 67 s,
  most of it the journey's own re-plan of a journey alive since Friday 12:50. Under P2-I5 (a) the owner accepted
  the start-up time.

---

## 6. Tests

- **Regime technical tests:** 16 passed.
- **Real-candle functional tests:** 41 passed (Phases 1 to 3).
- **Journey technical tests:** 12 passed.
- **Full suite (pre-commit, Phase 3 commit `1700584`):** 3,155 passed, 3 skipped (49 min). Branch pushed.

## 7. Next step

Phases 1, 2 and 3 are built and functionally verified, awaiting integration. They go live with their first trading
consumer. Phase 4 (strategy admission) is designed next, for approval. It will carry:
- **PD-09 (RB-1 to RB-6):** the ranging-market requirements;
- **P4-Q1:** they apply to all strategies, including STP structural;
- **P4-R1:**
  - in a confirmed range, a sell is associated with rejection at the resistance boundary and a buy with rejection at
    the support boundary;
  - the entry is positioned relative to that boundary, without chasing;
  - the method uses the existing structural analysis, not arbitrary distance thresholds;
  - genuine breakouts stay tradable;
  - it reinstates no STP authority, no C2 and no universal restriction on trend trading.
