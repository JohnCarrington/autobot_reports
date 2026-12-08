# Phase 3 design: market classification and transitions

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 3 of 6. **Status:** **approved (owner, 8 December 2026: P3-D1 to P3-D5, including P3-FAC-9 to P3-FAC-12); in implementation.** Amended 8 December for the owner's ranging-market
requirements (PD-09): Tuesday 07:45 example in §4, P3-FAC-9 to P3-FAC-12.
**Date:** Tuesday 8 December 2026.
**Builds on:** Phase 1, the Market Context, and Phase 2, the price journey. Both are built and functionally verified
on branch `market-context-phase1`, and await integration (P1-D8, P2-D5).
**Bounds:** PD-02 to PD-08. This phase adds no new governing component, recorder, shadow mode or observation period.
It does no profitability backtesting and no parameter optimisation, and makes no production change.
(Not to be confused with the earlier "Phase 3 structural coherence" work of 28 November–3 December, which belonged
to a different programme.)

---

## 1. Summary

Today the Market Analyser classifies the market from 5-minute candles alone, into five states: trend, emerging trend,
ranging, consolidation and possible reversal. Those states decide which strategies may trade and in which direction
(`ALLOWED_IN` in `strategies/common.py`).

The earlier evidence is consistent:
- about 38 state changes a trading day;
- every type of trend call is right about as often as chance (3 December);
- "emerging trend" is re-called by level rejections of 0.2 to 4 pips (6 December);
- consolidation and ranging alternate every 10 minutes, because bands 6 to 14 pips wide satisfy both (2–3 December).

Phase 3 gives the analyser a **market regime** built from the structure Phases 1 and 2 already work out:
- the hourly layer: trending, correcting, reversing or ranging, between which boundaries;
- the journey: under way, at its destination, rejected there;
- the 4-hour journey: whether the regime is with it or against it.

The regime changes **only** through the confirmation rules those layers already have:
- 2 closes for an hourly breakout or false breakout;
- the 24-candle stall;
- the 3-pip touch for arrival;
- 2 closes for continuation or rejection.

A 5-minute reading never changes the regime. The five 5-minute states are kept unchanged, as the **timing** layer
inside the regime.

On 4–8 December the regime changed **16 times** where the analyser changed 87 times. On Monday the analyser called
emerging or trending, up and down in turn, across 12 live trades. The regime read **one range**, 12972.8–13020.5,
whose top was the Major resistance 13007.6–13018. That zone was tested 6 to 8 times that day, after rejecting the
journey on Friday.

**Integration (PD-08).** The regime is the classification that **strategy admission (Phase 4)** will use in place of
the 5-minute state when it decides which strategies may trade and in which direction. Phase 3 defines the regime
and its transitions, and publishes them in the context with a map to the five state names that `ALLOWED_IN` already
uses. Phase 4 decides, with the owner, how admission switches to it. Phase 3 changes no admission itself.

---

## 2. What exists, and the gaps

| Capability | Where | Its part in Phase 3 |
|---|---|---|
| Five 5-minute states, about 38 changes a day | `analyser/states.py` | Kept unchanged as the timing layer (5-minute) |
| Hourly states: established trend, emerging trend, temporary correction, developing reversal, ranging (2-close confirmation, 24-candle stall, H-1 to H-3) | Phase 1 `analyser/context_hourly.py` | The regime's backbone (R-2) |
| Journey: UNDER WAY, ARRIVED, REJECTED, PAUSED; destination, tests, structural limit | Phase 2 `analyser/journey.py` | At the barrier, reversal risk (R-3) |
| 4-hour direction and condition (CONTINUATION, CORRECTION_ACTIVE, REVERSAL_RISK, ...) | Phase 1 4-hour layer (STP, context only) | With or against (R-4) |
| Compression reading | `analyser/states.py` (consolidation) | A condition inside the regime, never a regime change (as Phase 1) |
| Strategy gate by state and direction | `strategies/common.py` `allowed()`, `ALLOWED_IN` | The trading decision the regime is built for (Phase 4) |

**Gaps:**

- **G-1. The governing classification is 5-minute only.** A 0.2-pip rejection at a level, or one candle closing
  through a 5-pip band, changes which strategies may trade.
- **G-2. No structural location in the classification.** On Monday the analyser called "emerging trend up" at 08:22
  and 11:24, at a Major resistance already tested 6 and 7 times, and "emerging trend down" at 10:46, 12:50 and 15:58
  in the middle of the same range.
- **G-3. No arrival or rejection state.** The analyser has no state for "a move has reached its structural
  destination and is being tested" (Friday 13:35, Monday 08:40), or "it has been rejected there" (Friday 13:50,
  Monday 09:40).
- **G-4. Transitions carry no cause.** A state change records its 5-minute trigger, not the structural event behind
  it. Later phases cannot ask "why did the market stop trending?"

The proposals handed to this phase earlier (structure methodology Q1–Q4 and classification proposals S1–S4,
6 December) are covered in §6.

---

## 3. The regime

### Regimes

| Regime | Meaning | Comes from |
|---|---|---|
| **TREND** (up / down) | An established hourly trend, the journey with it, not at or rejected at its destination | Hourly established trend; journey UNDER WAY |
| **EMERGING** (up / down) | A confirmed hourly breakout (or a resumed journey), not yet established, not at its destination | Hourly emerging trend; journey started, resumed or under way |
| **AT BARRIER** (up / down) | The journey has arrived at its destination and is being tested; neither through it nor rejected yet | Journey ARRIVED while the hourly layer is directional |
| **REVERSAL RISK** (the direction at risk) | Rejected at the destination while the hourly layer is still directional, or a developing hourly reversal | Journey REJECTED at destination; hourly developing reversal |
| **CORRECTION** (the trend's direction) | A temporary correction inside an established hourly trend (H-1) | Hourly temporary correction |
| **RANGING** | No confirmed hourly direction. Carries its boundaries, price's position in the range (0–100) and the barrier at each edge | Hourly ranging (including a paused or rejected journey) |
| **UNKNOWN** | Not enough structure yet | Hourly "not enough structure" |

**Conditions carried with every regime, not regimes themselves:**
- **compression:** the analyser's consolidation reading;
- **relation to the 4-hour journey:** with, against or none;
- **the 4-hour condition**, for example CORRECTION_ACTIVE or REVERSAL_RISK;
- **the journey's remaining travel and structural limit.**

### Rules (proposed)

- **R-1. One regime at a time, worked out after the hourly layer and the journey on every 5-minute candle.** It is
  part of the Market Context (`ctx.regime`), with no switch, file or process of its own.
- **R-2. The hourly layer decides the family.**
  - ranging gives RANGING;
  - temporary correction gives CORRECTION;
  - developing reversal gives REVERSAL RISK;
  - emerging or established trend gives EMERGING or TREND, unless R-3 applies;
  - not enough structure gives UNKNOWN.
- **R-3. The journey refines a directional regime.**
  - Journey ARRIVED (same direction): AT BARRIER.
  - Journey REJECTED at its destination since its latest start or resumption: REVERSAL RISK.
  - A continuation through the destination returns the regime to EMERGING or TREND.
  - Inside RANGING, arrivals and rejections at an edge are recorded as "testing the top / bottom" and do **not**
    change the regime.
- **R-4. The 4-hour journey qualifies, never decides.** Each regime carries "with" or "against" the 4-hour
  direction. For example, Friday 12:50 is "EMERGING up, against the 4-hour journey (a correction of it)". A 4-hour
  REVERSAL_RISK condition is carried as a condition.
- **R-5. The 5-minute state is timing within the regime.** It is published beside the regime and never changes it.
  The context also records when the two disagree, for example "5-minute emerging trend down inside RANGING, at mid-range".
- **R-6. Every transition carries its cause.** The record gives the regime from and to, and the structural event
  that caused it (hourly breakout, false breakout, stall, arrival, rejection, continuation, reversal, invalidation),
  with that event's own reason. Changes go to the existing `context_changes.jsonl` (layer `regime`), the daily
  review and the timeline.
- **R-7. A map to the five state names, for Phase 4.** `ALLOWED_IN` and the direction checks use the five names.
  The context publishes the regime's equivalent name, so Phase 4 can adopt the regime without rewriting the strategy
  table:

| Regime | Five-state equivalent (proposed) | Direction |
|---|---|---|
| TREND | trend | the trend's |
| EMERGING | emerging trend | the breakout's |
| AT BARRIER | possible reversal | the journey's (Phase 4 decides "trend" or "against" use) |
| REVERSAL RISK | possible reversal | the journey's |
| CORRECTION | trend | the trend's (the correction is against it) |
| RANGING | ranging; consolidation when compression is on | none |
| UNKNOWN | (none: Phase 4 decides) | none |

The map is a proposal for Phase 4. Phase 3 publishes it and decides nothing with it.

No new number: R-1 to R-7 use only the confirmation rules of Phases 1 and 2.

---

## 4. Worked example: Friday 4 to Tuesday 8 December 2026

This is from a prototype of R-2 and R-3 over the stored candles, stepped as the live engine would. It is not branch
code. Times UTC; sell prices.

| Time | Regime | Cause | Analyser (5-minute) at the time |
|---|---|---|---|
| Fri 00:05 | RANGING 12951.5–13018 | hourly range; the down journey rejected (Thursday's false breakout) | trend down |
| 05:35 | **EMERGING down**, with the 4-hour journey | hourly breakout below 12951.5 | |
| 06:05 | RANGING | hourly false breakout | |
| 06:20 | EMERGING down | breakout confirmed again (journey resumed) | |
| 08:15 | AT BARRIER down | journey arrived at Major 12938.7–12950 | |
| 09:00 | EMERGING down | that zone left the Major list at the re-plan; no Major destination below | |
| 12:15 | RANGING 12917.3–12951.5 | hourly stall (journey paused) | |
| 12:50 | **EMERGING up, against the 4-hour journey** | hourly breakout above 12951.5 (journey reversed) | |
| 13:05 | RANGING | hourly false breakout | emerging trend down (13:45–19:25) |
| 13:35 | **AT BARRIER up** | through 12989.9–13000, arrived at 13003.8–13014.2 | |
| 13:50 | **REVERSAL RISK up** | rejected at 13003.8–13014.2 | |
| 15:00 / 15:05 | AT BARRIER, then REVERSAL RISK | test 2 and its rejection | |
| 15:35 | **RANGING 12951.5–13012.7** | hourly stall; holds through the weekend | |
| Mon 08:40 | **AT BARRIER up** | hourly breakout above 13012.7 **into** the destination (test 6), 19 pips under the 4-hour limit | emerging trend up |
| 09:20 | **RANGING** 12917.3–13012.7 (then 12972.8–13020.5) | hourly false breakout; zone rejection 09:40 | trend up, then 30 more changes |
| to Tue 06:35 | RANGING | — | |

**16 regime changes, against 87 analyser changes.**

### The live trades of 4–8 December, by regime and analyser state

This is descriptive only. It shows where the two classifications disagree; Phase 4 decides what admission does
about it.

| Opened (UTC) | Strategy | Side | Analyser state | Regime | Journey at entry |
|---|---|---|---|---|---|
| Fri 01:08 | slow grind | sell | trend down | RANGING | down, rejected |
| Fri 07:10 | Asian range breakout | sell | emerging down | EMERGING down | under way, no Major destination |
| Fri 07:40, 07:45 | EMA pullback, slow grind | sell | trend down | EMERGING down | under way, 1.4+ ADR travelled |
| Fri 08:50 | EMA pullback | sell | trend down | AT BARRIER down | arrived, Major 12938.7–12950 |
| Fri 09:29 | slow grind | sell | trend down | EMERGING down | under way, no Major destination |
| Fri 14:17 | bounce 5m | sell | emerging down | REVERSAL RISK up | rejected at 13003.8–13014.2 |
| Fri 17:11 | bounce 5m | buy | emerging down | RANGING (top) | arrived, test 5 |
| Mon 06:20, 08:02 | EMA pullback | buy | emerging up | RANGING | rejected, 19.3 / 14.4 pips below the destination |
| Mon 08:22 | level reversal | buy | emerging up | RANGING (top) | arrived, test 6 |
| Mon 09:40 | bounce 5m | sell | trend up | RANGING | rejected |
| Mon 10:46, 12:50, 15:58 | level reversal | sell | emerging down | RANGING (mid) | up journey rejected |
| Mon 11:24 | breakout, level reversal | buy | emerging up | RANGING (top) | arrived, test 7 |
| Mon 11:35 | range trade | sell | ranging | RANGING | rejected |
| Mon 13:15 | bounce 5m | buy | trend down | RANGING | rejected |
| Mon 17:10 | breakout | buy | emerging up | RANGING | rejected |

**Two observations for Phase 4, stated without totals (PD-05, CF-05):**
- The Monday trend and breakout buys at the twice-rejected resistance were admitted by "emerging trend up". Under
  the regime the market was RANGING, with price at its top.
- **Monday's two EMA pullback buys at 06:20 and 08:02 were also inside that range, and both were winners.**
  Adopting the regime for admission could refuse trades like them. This is the PD-04 risk Phase 4 must design
  around: the regime should change *how* trades are admitted inside a range, not simply refuse trend strategies
  there.

Friday's early sells (07:40–09:29) were in EMERGING down, with the regime and the 4-hour journey both agreeing. The
regime does not explain those losses. They came late in a move of 1.4–1.5 ADR with no Major destination in the map:
exhaustion, which is Phase 6.

---

### Tuesday 8 December, 07:45: two sells in mid-range (owner's acceptance example, PD-09)

| | Reading at 07:45 (the 07:40 candle) |
|---|---|
| Trades | **Level reversal** sell 12990.8 (stop 13004.0, target 12970.8): reversal of a pierce of the upper Bollinger band 12997.0, pivot 12997.9 and London high 12998.7 at 07:25. **STP structural** sell 12990.1 (stop 13006.1, target 12917.3): confirmed rejection at its own SELL zone 12989.9–13000.9 (Friday 14:00 opportunity, test 3). Both still open at 08:25 |
| Analyser (5-minute) | emerging trend down |
| Regime (prototype) | **RANGING 12975.3–13007.0**, since Mon 09:20 (hourly false breakout); position **51** |
| Barriers | **Inside** the Major zone 12987.9–12997.9 (daily pivot, London low, hourly swing high 12990.5). Above: Major 12999.1–13010.1 (round 13000, weekly pivot), 7.6 pips. Below: Major 12972.8–12979.8 (daily S1), 11.7 pips |
| Journey | Up journey from 12917.3, REJECTED at 13007.6–13018 (test 8, Mon 11:50); 4-hour journey down from the new lower high 13020.5 (CORRECTION_ACTIVE), destination 12972.8–12979.8 |
| Reading | The morning's rejection (07:00 and 07:25 highs at 12998.7 and 12998.1) touched the bottom of the range-top resistance zone. **Both sells were entered about 8 pips lower, in the middle of the range and inside a Major zone**: not at resistance. The analyser's "emerging trend down" was a move within the range (RB-4). |

## 5. Timing: does a structural regime arrive too late?

The 6 December study found that gating on the **40-pip 4-hour** structure delayed genuine trend calls by 5–14 hours.
For that reason the regime is built on the **hourly** layer, whose breakouts are confirmed by 2 five-minute closes
beyond the hourly range. In the example:
- Friday's down breakout was confirmed at 05:35, two hours before the first trend sell at 07:40;
- Friday's rally was confirmed at 12:50 and again at 13:35, five minutes after the payrolls candle.

The risk remains for trends that start from inside a wide hourly range, before its boundary breaks. Monday 06:20 is
such a case (an up move from 12972.8 toward the range top). That is why R-5 keeps the 5-minute state as the timing
layer, and why §4 leaves the admission choice to Phase 4.

---

## 6. Earlier proposals handed to this phase

| Item | Status under this design |
|---|---|
| Structure methodology Q1 (range-breakout confirmation) | Covered: the hourly 2-close confirmation and H-3 (Phase 1) |
| Q2 (definitions) | Covered: the regimes in §3 |
| Q3 (classification check over all weeks) | Not proposed: PD-08 rules out extra validation phases. The acceptance criteria below check the rules on 2–8 December |
| Q4 (observe-only recorder) | Withdrawn by PD-08; the regime is part of the context |
| S1–S4 (an against-structure trigger becomes "possible reversal" until the 40-pip structure turns) | Superseded by R-3 and R-4: rejection at the destination gives REVERSAL RISK; "against the 4-hour journey" is carried as a condition. No 40-pip gate (the 6 December delay finding) |
| F-7 (the analyser's strong levels leave out the planner's zones) | Resolved for classification: a level rejection no longer changes the governing classification. The 5-minute timing layer is unchanged |

---

## 7. Which trading decisions will use the regime (PD-08)

| Consumer | Use |
|---|---|
| **Phase 4, strategy admission** | `allowed()` reads the regime (through the R-7 map, or a revised table) instead of the 5-minute state, with the 5-minute state kept for timing. Which strategies trade in RANGING at the top or bottom, in AT BARRIER and in REVERSAL RISK is Phase 4's design, under PD-04 |
| **Phase 5, trade management** | A transition (EMERGING to AT BARRIER, AT BARRIER to REVERSAL RISK, TREND to RANGING) is the event that open trades are managed on |
| **Phase 6, exhaustion** | Exhaustion evidence refines EMERGING and TREND late in a long journey (Friday 07:40–09:29) |

---

## 8. Implementation (on approval)

- A new `analyser/regime.py`: the R-2 and R-3 classification and R-6 transitions, stepped by the context engine
  after the journey.
- New fields: `ctx.regime` (regime, direction, relation to the 4-hour journey, conditions, range boundaries and
  position, the five-state equivalent, the cause, since when) and `ctx.timing` (the 5-minute state and whether it
  disagrees).
- Records: the regime's changes in `context_changes.jsonl`, the daily review and the timeline.
- No new switch (part of `MARKET_CONTEXT`). No change to `analyser/states.py`, strategies, STP, the planner or the
  recorder.
- Cost: negligible (it reads layers already worked out).

## 9. Functional acceptance criteria (stored candles of 2–8 December 2026)

| ID | Criterion |
|---|---|
| P3-FAC-1 | Determinism and known-at-time, as P2-FAC-1 and P2-FAC-2 (the regime is in `as_dict()`) |
| P3-FAC-2 | Friday: RANGING to 05:35; EMERGING down 05:35 (with the 4-hour journey); RANGING 06:05; EMERGING down 06:20; AT BARRIER down 08:15; RANGING 12:15 |
| P3-FAC-3 | Friday's rally: EMERGING up against the 4-hour journey at 12:50; AT BARRIER up at 13:35 (13003.8–13014.2); REVERSAL RISK up at 13:50; RANGING 12951.5–13012.7 from 15:35, held through the weekend |
| P3-FAC-4 | Monday: RANGING with no change from Sun 21:00 to 08:40 (the analyser changed 24 times); AT BARRIER up at 08:40 (test 6, 19.1 pips to the 4-hour limit); RANGING from 09:20 to Tue 06:35 |
| P3-FAC-5 | 16 regime changes from Fri 00:00 to Tue 06:35, each with its cause (R-6) |
| P3-FAC-6 | Inside RANGING, arrivals and rejections at the range top on Monday (tests 7 and 8) are recorded as "testing the top" and do not change the regime |
| P3-FAC-7 | The five-state equivalent follows the R-7 map at every change; the 5-minute state is published beside it, and disagreements are flagged (e.g. Mon 10:46: 5-minute emerging trend down inside RANGING at mid-range) |
| P3-FAC-8 | No trading module reads the regime until Phase 4 is approved; a regime failure withdraws the context, as in Phase 1 |
| P3-FAC-9 | **RB-1, RB-4 (Tue 8 Dec 07:45):** RANGING 12975.3–13007.0, held unchanged from Mon 09:20; position 51; price inside the Major zone 12987.9–12997.9; the 5-minute "emerging trend down" flagged as a move within the range, with no regime change |
| P3-FAC-10 | **RB-4 (Monday):** none of Monday's 5-minute trend calls inside the range (emerging up at 06:20, 08:02, 08:22, 11:24 and 17:10; emerging down at 10:46, 12:50 and 15:58; trend up at 09:40; trend down at 13:15) changes the regime |
| P3-FAC-11 | **RB-6:** the confirmed hourly breakouts (Fri 05:35 and 06:20 down; Fri 12:50 and 13:35 up; Mon 08:40 up) change the regime when they happen; the false breakouts (Fri 06:05, 13:05; Mon 09:20) return it to RANGING |
| P3-FAC-12 | For each acceptance example in the roadmap (Mon 7 and Tue 8 Dec), the context publishes what Phase 4 needs: regime, range boundaries, position in the range, the barrier at each edge with its distance, and the latest rejection at an edge |

## 10. Decisions for the owner

| ID | Question | Recommendation |
|---|---|---|
| P3-D1 | Adopt the regimes and rules R-1 to R-6: the hourly layer decides the family, the journey refines it, the 4-hour journey qualifies it, the 5-minute state is timing only | Yes |
| P3-D2 | Inside RANGING, arrivals and rejections at an edge do not change the regime (R-3) | Yes: it keeps Monday's range as one regime |
| P3-D3 | Publish the R-7 map to the five state names, as a proposal for Phase 4 | Yes |
| P3-D4 | Q1, Q2 covered; Q3 and Q4 withdrawn (PD-08); S1–S4 superseded; F-7 resolved for classification (§6) | Yes |
| P3-D5 | P3-FAC-1 to P3-FAC-12 as Phase 3's completion test (P3-FAC-9 to P3-FAC-12 added for PD-09) | Yes |

On approval, the regime is built on the branch `market-context-phase1` with its tests, followed by a short
implementation note. Phase 4, which puts the regime to work in admission, is designed next, and only with approval.
