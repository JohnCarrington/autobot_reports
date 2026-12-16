# DeMark, TDST, Fibonacci and AB=CD: what the research has shown, and a plan to bring them into STP (16 December 2026)

This is a review and a plan only. Nothing was built, configured, deployed or run.

**Ongoing work is untouched.** That includes the projection programme's stage 2 C6 chain, the integration suite,
the all-on replay and the termination recorder.

**Status words** are used as the matrix defines them: approved, implemented, deployed, enabled, operational.

**Production** is `5b5019e` (PID 2229529).

## 1. Summary

The owner's aim is better STP predictions and, in the end, better trading. Across nine pieces of completed research
(4–16 December), the four techniques fall into three groups.

| Technique | Demonstrated value | Where | Best use in STP | Can be used now? |
|---|---|---|---|---|
| **Fibonacci extension** (1-hour swings) | **Prospective lead**: median error 5.8 pips on 13 live 1-hour swing ends since 6 Dec; beats "the move ends here" in 57 of 72 forecasts. Historically it added nothing on top of the geometry model (2026 test) | 1-hour swing scale only. Not 4-hour (21.1 pips, 0 of 14 within 5) and not the FX day | Destination and target **candidates**, intermediate and near-term | **Yes, recorded beside STP's destinations.** Trading use waits for more live terminations and needs P6-D3 amended |
| **Fibonacci retracement** | Fixed 0.382/0.5/0.618 retracements are **beaten** by the termination model's reversal-extent model (frozen 2026 test, 1h and 4h: 0.614 vs 0.700–0.768 ATR) | Corrective moves, measured at the confirmed turn | For a corrective plan, check whether the destination lies within the projected extent of the new move | **Yes, recorded**, using the reversal-extent model rather than fixed ratios |
| **AB=CD / equal leg** | 1-hour swing prospective: 4.7 pips median, but only **5 terminations**. Day scale: poor (32.8 pips). Historical: 16.4% zone hits vs 17.8% shuffled; the 15 Dec reference fit reproduced 0 of 9 earlier levels | Possibly 1-hour swings; not the day | As for the Fibonacci extension | **Yes, recorded.** Too few cases to judge |
| **TDST** (setup 9 support/resistance) | Development period (2024 – mid 2025): a test of TDST produces **larger excursions in both directions** than matched controls (M5/M15 +0.2 to +0.46 ATR, n 250–753). **No directional edge** | M5–M15. Not tested on H1/H4 with enough events | **Invalidation and stop placement** (expect wider swings at TDST), not direction or destination | **Yes, recorded.** Use for stops after validation (V) |
| **DeMark setup 9 / countdown 13 / risk levels** | Unconditional: none (4–5 Dec, 6 Dec, stage 2). **Conditional candidates** (development data only): a perfected 9 while the analyser reads an emerging trend *against* the prior move gives more turn on M5, M15 and M30 (e.g. M15 buy 3-bar return +0.55 ATR, n 37). Countdown 13s are fragile: bid vs mid agree 40–53%; the H4 22:00 grid agrees 8% | Early corrective moves, as confirming evidence | Evidence that a **corrective move is under way** (design question Q2), and risk levels as the turn's invalidation | **Recorded only.** Rules wait for the stage 2 V run |

**What can be incorporated now, without amending any approved decision.**
- **(1)** A record-only "projection evidence" block on every STP recommendation. It holds:
  - the Fibonacci-extension and equal-leg targets of the current 1-hour swing;
  - the reversal-extent projection for a corrective plan;
  - the nearest TDST levels;
  - the DeMark count and risk-level state.

  This follows the SR D-24 A precedent ("record, not filter") and design question Q2-B. It is an observation
  field, not a rule.
- **(2)** Score STP's own destinations against those projections prospectively. This can start today from data the
  termination recorder already writes, with no AutoBot change.

**What needs an owner decision.** Any use that changes a destination, an entry or an authorisation is predictive. It
would need P6-D3 ("No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold)") to be
amended, and it should wait for the stage 2 V run or enough live terminations (section 6).

**What needs no further work.** These have failed repeatedly and will not be pursued as destination sources:
- TD Range Projection (it equals the classic pivot);
- the day-scale equal leg;
- fixed Fibonacci retracements as targets;
- Sequential 13 on H4 as a rule (feed- and grid-fragile).

## 2. What STP has today and where a technique can plug in

From production code at `5b5019e` (file:line):

| STP function | Where | Today's inputs | Neutral hook (no behaviour change) |
|---|---|---|---|
| **Recommendation generation** | `planner/assess.py:354` `assess()`; `condition()` :175 (returns `facts`: impulse start/extreme, divergence); bidirectional plans `planner/opportunities.py:281` | 4h/daily/1h swings (`planner/structure.py:87`), direction :145, condition classes | `plan.observations` (`observations()` :573, "context only"; copied wholesale on update, `keeper.py:231`) |
| **Entry zones** | `level_map()` `planner/zones.py:222`; `zones()` :382; `classify` :280 (Major = ≥3 families incl. daily/weekly); `choose_zone` `assess.py:281` | pivots, previous day/week, rounds, sessions, hourly turns, 4h/daily/historical swings, averages | `Zone.notes` or the `info` dict in `choose_zone` (:309). **Adding a new level family to `level_map` is not neutral**: it changes Major/Moderate classification |
| **Destinations** | `assess.py:450-485` (intermediate = first zone beyond, primary = first Major, extended = second Major, priced at the near edge); D-1 `reached()` `zones.py:331` | the zone map only | a `plan.destinations["projections"]` sub-key. Consumers (`strategies/stp_structural/strategy.py:137, :166, :258`) read only the three `price` keys |
| **Invalidation** | `assess.py:486-506`: zone break (1h close ±3), structure break (4h swing ±3, 4h close); stop = zone break ± buffer (`strategy.py:119`) | swings, zones | extra fields in `plan.invalidation` marked "observed only". Consumers read only `zone_break_close` and `structure_break_close` |
| **Technical forecaster** (observe only, enabled) | `planner/technical.py:662`; evidence scoring `Opportunity.add` :257, `min_evidence` 4 | EMA, RSI, ranges | `o.add()` evidence, or a key in `technical.json` |

**Not in production:**
- No DeMark, TDST, Fibonacci, AB=CD or measured-move code exists in `planner/`, `analyser/`, `strategies/`,
  `trading/`, `stp/` or `levels/`. The nearest is `analyser/journey.py`, which records the retracement share of a
  move.
- The tested implementations live in research:
  - `td.py`, accepted in stage 1: 21,239 events agree with an independent implementation; causality checks found 0
    mismatches.
  - The termination recorder's `observe.py` (branch `research/termination-model-20261206`), which already computes
    every projection family hourly.

**Two side findings from the code map, outside this plan:**
- **STP_OBSERVED_EXTREME_REFERENCE (Bi)** is approved and retained but **not deployed**. It is only on
  `stp-observed-extreme-20261215` (`3480bdb`) and absent from `.env`.
- **`LEVEL_STOPS=on`** is set in `.env`, but no Python file reads it. This should go to the matrix's discrepancy list
  (section 5). Nothing was changed.

## 3. The evidence, technique by technique

The sources, in date order:
- R6 trend exhaustion and its TD Sequential extension (4 Dec);
- the structural projection study (5 Dec, `20dac6d`);
- the DeMark methodology and its frozen validation (5 Dec, `1dc1fb0`);
- the trend-termination (Elliott/Fibonacci) methodology and its validation (5 Dec, `da64867`);
- the termination model (6 Dec, `cf4cbe3`) and its prospective recorder (6–16 Dec);
- the STP technical forecaster (20 Nov, observe only);
- the 15 Dec reference-forecast validation (`9d1f50d`);
- the projection programme's stage 1 (`668a4c8`) and stage 2/3 draft (development period D only, 16 Dec);
- the 15 Dec two-sells DeMark check.

### 3.1 DeMark setup 9, countdown 13 and TD risk levels

**Demonstrated.**
- **Unconditionally, nothing.** 9s and 13s on 15m/1h/4h are no better than ordinary bars at the same pullback, and
  give no advance warning: price runs about 26–30 pips further either way (4 Dec). Remaining travel at stage 13
  equals stage 9 equals controls, and risk levels are no different from controls (5 Dec). Counts add nothing inside
  the combined termination model (6 Dec). In stage 2, no setup-9 or Sequential-13 reference row passes the
  false-discovery test on any timeframe.
- **Conditionally, candidates exist** (development period only; 47 distinct cells passed the stage 2 tests, with
  88,748 tests in the family). The most coherent group:
  - A **perfected setup 9 that completes while the analyser already reads an emerging trend against the prior move**
    gives more turn on three timeframes:
    - M15 buy: 3-bar return +0.55 ATR [+0.31, +0.79], n 37;
    - M30 buy: 6-bar MAE −0.49 [−0.74, −0.23], n 34;
    - M5 sell: 12-bar MAE −0.69 [−1.03, −0.36], n 59.

    The unconditional M15 row is +0.00.
  - The opposite group: **unperfected 9s in high volatility or high stretch during London** mean *more
    continuation*. M5 12-bar return −1.13 to −1.30 ATR, n 53. Fading them is what fails.
  - Countdown 13 on M5 with high stretch in the London/New York overlap gives more turn (MAE12 −0.68, travel −0.58,
    n 91), robust on mid prices.
- **Fragility.**
  - 13s depend on the price feed: on M15–H1, bid and mid agree on the same bar only 40–53% of the time.
  - H4 13s depend on the bar grid: only 8% agree between the UTC and 22:00 grids.
  - So the 4 Dec "4h countdown 13 fade, +160.7 on 27 trades" lead, already one of about 84 rows tested, cannot
    become a rule.
- **Reference cases.**
  - 15 Dec: the H4 buy setup 9 (risk 12823.7) and the H1/M30 13s (risk 12828.5) were invalidated by 07:00, before
    either sell. The M5 and M15 13s were still intact.
  - 4 Dec: the 4h 13 was stale (from 18 Nov).

  Risk levels did their stated job of telling when a count no longer applies.

**Conditions where it adds value (candidate).** Early corrective moves that the analyser has already recognised
(emerging trend against the prior move), on M5–M30. It is confirming evidence that a turn is under way, not a
forecast of where a move will end.

**How it could improve STP.**
- **Recommendation generation:** a corrective-opportunity marker. This is the evidence that design question Q2
  (16 Dec) lacks: "a zone where price might turn" vs "a corrective move under way". A completed, perfected 9 in that
  analyser state is an *event*, not a projection threshold.
- **Invalidation:** the 9's or 13's risk level is a natural "turn thesis invalidated" level. Recorded beside STP's
  structure break, it shows whether the two disagree (Q1, zone vs invalidation).
- **Entry zones and destinations:** none supported.

**Now:** record the count state (setup/countdown/Combo on M5–H4, perfected or not) and the active risk levels on
each recommendation.

**Research still needed:**
- the stage 2 V run of the draft cells (after the owner's B6 review);
- then a check that the event-based use fits P6-D3 as worded (a completed count read as an event, not a threshold).

### 3.2 TDST (setup 9 support and resistance)

**Demonstrated.**
- It was never tested alone before the programme.
- In the development period, **every unconditional stage 2 row that passed false-discovery control is a TDST test.**
- Both a close through TDST and a hold at TDST are followed by **larger excursions** than controls:
  - through, M5 MFE12 +0.35 ATR [+0.17, +0.55], n 752;
  - through, M15 MFE6 +0.46, n 250;
  - hold, M5 MAE12 +0.33 [+0.16, +0.51], n 734.
- Close-to-close returns are not significant either way. TDST marks where price **swings more**, not which way it
  goes.
- The 15 Dec external target was near an H1 TDST (12919), but not uniquely so. One case is anecdote.

**Conditions where it adds value.** All conditions on M5/M15. It is stronger in the late session (21–24 UTC) and
with an emerging trend with the prior move (draft cells). H1/H4 have too few events in D (n 17–63).

**How it could improve STP.**
- **Invalidation and stops:** a TDST level between the entry and the zone break predicts a wider adverse swing.
  This is the Q1 problem, where entries sit 0.2–0.6 pips from the structure break and three trades went to the
  broker stop on 14 Dec.
- **Entry zones:** a TDST inside or next to a zone shows where a wick sweep is more likely (SR D-24 records sweeps
  already).
- **Destinations:** not supported. No directional effect.

**Now:** record the nearest active TDST above and below, with its timeframe, on each recommendation and in
`plan.invalidation` as "observed only".

**Research still needed:**
- V confirmation;
- a dedicated question: "does a TDST between entry and the zone break predict stop-outs that later reach the
  primary?";
- on H1/H4, the larger V+H sample.

### 3.3 Fibonacci (extension and retracement)

**Demonstrated.**
- **Historical** (2026 frozen test): the Fibonacci family adds nothing measurable inside the combined model.
  Elliott/Fibonacci zones scored 18.8% hits with a median error of 27.6 pips, against baselines of 12.0–12.3. The
  reversal-extent model **beats fixed retracements** (1h: 0.614 ATR vs 0.708/0.726/0.768 for 0.382/0.5/0.618; 4h
  likewise).
- **Prospective** (recorder, 6–16 Dec, advance records only, i.e. made before the swing ended):

| Scale | Fibonacci extension | Fibonacci retracement | Swings ended | "Ends here" baseline |
|---|---|---|---|---|
| 1-hour swing | median **5.8** pips; 50% within 5; beats baseline 57/72 | 11.5 pips; beats baseline 12/12 | 13 (ext.), 12 (retr.) | 10.3 / 16.1 |
| 4-hour swing | 21.1 pips; 0 of 14 within 5 | 1 case | 4 | 15.8 |

The historical result and the live record disagree on 1-hour swings. Possible reasons:
- the historical test measured the *marginal* contribution inside a model that already had the geometry;
- the live record measures Fibonacci *alone*;
- 13 swing ends in a ranging December could be luck.

The live record is the judge, but it needs more swings.

**Conditions where it adds value.** 1-hour swings, as a stand-alone projection. Not 4-hour swings, not the day.

**How it could improve STP.**
- **Destinations:** the intermediate destination and the near-term take-profit come from the zone map only, and
  zone-map targets are no better than random distances (14 Dec). A 1-hour Fibonacci extension is the one projection
  with a live lead at that horizon. Recorded as a candidate beside the zone-based intermediate, it lets STP's
  targets be scored against it.
- **Corrective plans:** use the **reversal-extent model** instead of fixed retracements. Its projected extent tells
  whether the plan's primary lies inside or beyond the likely corrective move. That is a plausibility reading for
  Bi's observed-extreme BUYs.
- **Entry zones:** no evidence. Snapping projections to levels made them worse (6 Dec).

**Now:** record both on each recommendation (`plan.destinations["projections"]`). The recorder's code already
computes them every hour.

**Research still needed:**
- **Prospective:** at least 40 more scored 1-hour swing ends, with a shuffled-distance control added to the
  recorder's scoring. The recorder has seen 46 swing ends since 4 Dec; 13 had an advance Fibonacci-extension
  projection, about 1.6 per trading day. That makes about 5 trading weeks, so late January with the holidays.
- **Stage 5** of the programme (Fibonacci/AB=CD by condition), not built yet.

### 3.4 AB=CD and the equal-leg measured move

**Demonstrated.**
- **Historical:**
  - equal-leg and pivot levels turn price at about 25%, the same as at offset levels (5 Dec);
  - 33 measured-move candidates could be drawn across 12850–12943 on 4 Dec;
  - the 15 Dec reference fit (AB=CD entry within 2 pips) used a frozen protocol that reproduced 0 of 9 earlier
    levels (mean absolute error 88.1).
- **Prospective:**
  - 1-hour swings: median 4.7 pips per swing end, but **5 swing ends**;
  - 4-hour swings: 17.5 (2);
  - day: 32.8 (162 records, the worst day method).

**Conditions where it adds value.** Possibly 1-hour swings. Unproven.

**How it could improve STP.** The same as the Fibonacci extension: a destination candidate. Leg choice, the "A" in
AB=CD, is the method's weak point, and the 5 Dec counting showed how many legs fit after the event. STP's own swing
machinery (`planner/structure.py`) gives a fixed, causal leg definition, so it should be used and not a discretionary
zigzag.

**Now:** record it, using STP's own 1-hour swings for A–B–C.

**Research still needed:** stage 5 and the prospective record. No trading use before both.

## 4. Constraints that shape the plan

1. **P6-D3 (8 Dec):** "No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold)".
   - Record-only use is outside it.
   - Event-based use (a completed count read with the analyser's state) arguably fits it.
   - A projected target that changes a destination or a take-profit is predictive and needs P6-D3 amended.
2. **The STP decisions of 16 Dec:**
   - STP historical-performance research is closed, and replay P&L is not a ground for design choices.
   - Q2-B (record a turning-location vs corrective-opportunity classification) is the only Q2 option that amends
     nothing.
3. **O-2 ownership:** each result goes to one owning component. Destinations, zones and invalidation belong to C3 STP.
   Exhaustion as an event belongs to C2 or C1 (roadmap W-7/W-8/W-9). No new classifier.
4. **Governance:** every switch is off if left out and byte-identical when off. The matrix is updated in the same
   change. Nothing deploys without the owner.

## 5. Prioritised incorporation plan

| # | Item | Technique | STP function | Type | Owner decision | Effort and risk | When |
|---|---|---|---|---|---|---|---|
| **P1** | **Projection evidence record** on every STP recommendation and trade record:<br>- 1h Fibonacci extension and equal-leg targets;<br>- reversal-extent projection (corrective plans);<br>- nearest TDST above and below (M15–H4);<br>- DeMark count state and active risk levels.<br>Reuses frozen `td.py` and the recorder's projection code, behind a new switch (e.g. `STP_PROJECTION_EVIDENCE`, off if left out) | all four | recommendation (`plan.observations`), destinations (`["projections"]`), invalidation ("observed only") | **Record only** (D-24 A precedent, like Q2-B) | Approve the record and its switch. No decision is amended | Small and isolated: planner only, read by no decision; switch-off identity tests | Build after the current integrated suite, on its own branch |
| **P2** | **Prospective scoring of STP's own destinations against the projections.** For each recommendation, record whether price reached each of: STP intermediate, primary, Fibonacci extension, equal leg, reversal extent. Add a shuffled-distance control to the recorder's score | Fibonacci, AB=CD, reversal model | destinations | Research (no AutoBot change) | none | Light; runs on recorder and planner files | **Can start now** (daytime-light; no replay) |
| **P3** | **Q2-B classification with DeMark evidence:** "corrective opportunity" also when a perfected 9 completes, in the plan's direction, while the analyser reads an emerging trend against the prior move. Recorded, not authorising | DeMark | recommendation generation | Record only | The owner's Q2 choice; this adds one evidence item to Q2-B | Small: the P1 data plus the analyser state | With P1, if Q2-B is chosen |
| **P4** | **TDST and the stop question:** from P1 records and the 14–15 Dec cases, does a TDST between entry and the zone break go with stop-outs that later reach the primary? | TDST | invalidation, stops | Research | none | Light | After 2–3 weeks of P1 records; a historical version in stage 2 V/H |
| **P5** | **Stage 2 V run, and stages 4–6** (combinations, AB=CD/Fibonacci by condition, confluence) | all | evidence | Research (programme, approved methodology) | B6: the owner reviews the draft hypothesis list before V | Programme's own plan; heavy steps out of hours | Continuing (C6 chain running now) |
| **P6** | **Destination candidate in use:** when P2 shows a projection beats STP's zone-based intermediate on enough live recommendations (at least 40 swing ends, with a control), use it as an additional intermediate destination: break-even or half-close timing (`trade_exits`, `strategy.py:258`). The primary stays zone-based | Fibonacci extension (or equal leg) | destinations, management | **Predictive** | **P6-D3 amendment**, plus approval of the rule | Medium; behind a switch | Not before late January at the present rate (section 6) |
| **P7** | **Event-based corrective authorisation** (only if Q2-C/Q2-D are taken up and P5 V confirms the 9 + emerging-against cells): the DeMark event as an alternative piece of corrective evidence | DeMark | authorisation | Event-based, arguably within P6-D3 | Q2 decision; P6-D3 wording check | Medium | After V |
| **P8** | **TDST-aware stop buffer**, only if P4 and V show the effect at STP's timeframes | TDST | invalidation | Structural / risk | Owner approval; amends the D-4 stop rule | Small | After P4 and V |

**Not proposed, on current evidence:**
- TD Range Projection or classic-pivot projections as destinations: they equal the pivot and are null at every
  scale;
- equal leg at the day scale;
- fixed Fibonacci retracements as targets: the reversal-extent model replaces them;
- Sequential 13 on H4 as any rule: feed- and grid-fragile;
- adding TDST or Fibonacci levels as a new **family** in `level_map`: it would change Major/Moderate classification
  for every zone, with no evidence that confluence counting improves turns (snapping was worse).

## 6. What genuinely needs more research, and how much

| Question | Evidence now | What would settle it | Where |
|---|---|---|---|
| Is the 1-hour Fibonacci-extension lead real? | 13 swing ends, live; historical says no marginal value | At least 40 more live swing ends, scored against a shuffled-distance control (P2); stage 5 on D, then V | recorder; programme stage 5 |
| Does AB=CD/equal leg work on 1-hour swings? | 5 swing ends | As above | as above |
| Do the DeMark conditional cells hold? | development period only; 47 cells, many on M5 near n 30 | Stage 2 V run with the frozen list (same sign, CI excludes 0) | programme (B6, then V) |
| Is TDST useful for stops at STP's timeframes? | M5/M15 excursion effect; H1/H4 thin | P4 on live records; V+H for H1/H4 | P4; programme |
| Does a completed count fit P6-D3 as an "event"? | wording question | Owner's reading | owner |

## 7. Decisions for the owner

1. **Approve P1** (the record-only projection evidence on STP recommendations and trade records, behind its own
   switch, off if left out).
2. **Note P2** (prospective scoring, no AutoBot change). It starts unless the owner objects.
3. **Q2:** if Q2-B is chosen, include the DeMark corrective-move evidence (P3).
4. **P6-D3:** say whether a completed, perfected setup 9 read together with the analyser's state counts as an *event*
   (inside P6-D3) or a *prediction* (needs an amendment). This decides how far P7 can go.
5. **B6** (already pending): review the stage 2 draft hypothesis list. The V run waits for it.

## 8. Sources

- `trend_exhaustion_reversal_20261204.md` and `td_sequential_exhaustion_20261204.md` (branch
  `research/trend-exhaustion-20261204`).
- Structural projection REPORT (`20dac6d`).
- DeMark METHOD/VALIDATION (`1dc1fb0`).
- Trend-termination VALIDATION_REPORT (`da64867`).
- Termination model REPORT (`cf4cbe3`).
- Recorder `~/research/termination_observation` (review 16 Dec 11:04 UTC, `resolutions.jsonl`, 542 records). The
  per-swing figures in 3.3 and 3.4 are recomputed from `resolutions.jsonl` (advance records only).
- `reference_forecast_validation_20261215.md` (`9d1f50d`).
- `projection_techniques_research_methodology_20261215.md` (`ad636a8`).
- `projection_techniques_stage1_validation_20261215.md` (`668a4c8`).
- Stage 2 draft `~/research/projection_techniques_20261215/stage2/REPORT.md` and
  `results/noC6/HYPOTHESES_DRAFT_stage2.md` (D only; superseded when C6 completes).
- `stp_predictive_accuracy_20261214.md` (`c442e39`).
- `stp_four_design_questions_options_20261216.md` (`acf2214`).
- `autobot_master_architecture_roadmap.md` (W-7..W-9, P6-D3, O-2).
- STP code map at `5b5019e` (file:line in section 2).
