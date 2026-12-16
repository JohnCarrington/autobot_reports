# DeMark, TDST, AB=CD and Fibonacci in STP's predictive machinery: the earliest practical route (16 December 2026, evening)

This note **revises** `stp_projection_techniques_incorporation_plan_20261216.md` (44cd2d4/ccff487). It is a plan
only. Nothing was built, configured, deployed or run.

## The owner's instruction (16 Dec)

> "The proposed late-January timeline for incorporating projection techniques into STP is not satisfactory. The
> purpose of the incorporation review was to identify capabilities whose value has already been established through
> previous research and which can be incorporated sooner."
>
> "P6-D3 is an architectural decision that can be amended with my approval. Identify the precise amendments required
> rather than treating existing decisions as permanent barriers to progress."
>
> "Distinguish genuinely unresolved research questions from capabilities that are already sufficiently understood to
> begin functional design and implementation planning."
>
> "Provide the earliest practical route to incorporating DeMark, TDST, AB=CD and Fibonacci into STP's predictive
> machinery, with appropriate functional verification and subsequent DEMO evaluation."

## 1. What changed from the earlier plan

The earlier plan made predictive use wait for evidence: at least 40 more live 1-hour swing ends and the stage 2 V run.
That waiting is what produced the late-January date.

**This route drops that gate.** Live DEMO is the judge. So the evidence a predictive use needs before DEMO is functional
evidence, not proof of profit:
- the computation is correct and causal;
- the use is defined and switchable;
- every use is recorded so DEMO can judge it.

The open research questions in section 3 keep running in parallel. Their answers inform DEMO evaluation. They no
longer hold up the build.

## 2. What is already understood well enough for functional design

**Computation (all four techniques).** All four are understood well enough to design and build now.

| Technique | Definition settled | Tested code that exists | Causality checked |
|---|---|---|---|
| DeMark setup 9 (perfected or not), countdown 13, TD risk levels | yes, DeMark rules as frozen in stage 1 | `td.py` (projection programme): 21,239 events agree with an independent implementation | 0 look-ahead mismatches (stage 1, `668a4c8`) |
| TDST (setup-9 support and resistance) | yes, from the same `td.py` | same | same |
| Fibonacci extension and retracement of a swing | yes, given a swing definition | termination recorder `observe.py`: computes every family hourly, live since 6 Dec | advance records only, scored after the event |
| AB=CD / equal leg | yes, **if** A, B and C come from STP's own 1-hour swings (`planner/structure.py`), not a discretionary zigzag | the same recorder | same |
| Reversal-extent model (replaces fixed retracement ratios) | yes, frozen in the termination model (`cf4cbe3`) | the same recorder | same |

**Value: what earlier research established.** The table splits each technique's demonstrated value from what is still
open.

| Technique | Established | Not established |
|---|---|---|
| **TDST** | A test of TDST (a close through it, or a hold at it) is followed by **larger price swings in both directions** than matched controls. This is the only unconditional effect that passes false-discovery control: M5/M15, n 250–753. | Any directional effect: none was found. H1/H4: too few events. |
| **Reversal-extent model** | **Beats fixed 0.382/0.5/0.618 retracements** in a frozen out-of-sample test on 1h and 4h: error 0.614 ATR vs 0.708–0.768. | Its value as an STP take-profit. |
| **Fibonacci extension, 1-hour swings** | A **prospective lead**: median error 5.8 pips on 13 live swing ends, beating "the move ends here" in 57 of 72 forecasts. | Whether it beats STP's zone-based intermediate. Historically it added nothing on top of the geometry model. n is small. |
| **AB=CD, 1-hour swings** | The computation only. | Accuracy: 5 live swing ends. |
| **DeMark** | Unconditionally, nothing. **Risk levels do what they are defined to do**: they mark when a count no longer applies (15 Dec cases). | The conditional cells: a perfected 9 while the analyser reads an emerging trend against the prior move turns more on M5–M30. These rest on the development period only, and V is not yet run. |

**Where the uses fit STP.** Each use plugs into a known STP function, and the 16 Dec design questions show where each
one helps.

| Use | STP function | Design question |
|---|---|---|
| R1: 1h Fibonacci extension / AB=CD as a projected intermediate destination | Management: break-even or part-close before the primary | **Q3**, profit surrendered after the first structural destination |
| R2: TDST between entry and the zone break widens the stop | Invalidation and stop | **Q1**, the entry-zone / invalidation relationship |
| R3: DeMark perfected 9 + emerging trend against the prior move, as corrective evidence; its risk level as the turn's invalidation | Recommendation generation; invalidation | **Q2**, turning location vs corrective opportunity |
| R4: reversal-extent projection for corrective plans | Destination plausibility, take-profit | **Q2/Q3**, Bi's observed-extreme corrective BUYs |

## 3. Questions that are genuinely unresolved

None of these blocks the build or DEMO under this route. Each is answered by the records DEMO produces, or by work
already under way.

| Question | Why it is still open | What answers it | Blocks the build? |
|---|---|---|---|
| Does the 1h Fibonacci extension or AB=CD beat STP's zone-based intermediate? | 13 and 5 live swing ends | R1's own DEMO records, scored against a shuffled-distance control (earlier P2), plus programme stage 5 | **No** |
| Do the DeMark conditional cells hold out of sample? | D only | Programme stage 2 V run (after B6) and R3's DEMO records | **No** |
| Does TDST matter at H1/H4? | Too few events in D | V+H sample; R2 starts with M15/H1 TDST and records which timeframe triggered | **No** |
| Which **action** R1 should take: break-even, part-close or both | Design choice | **Owner** (section 5) | Design only |
| Whether R2 may make the stop wider than today, and by how much at most | Risk-policy choice | **Owner** | Design only |
| Whether R3 records only (Q2-B) or also authorises (Q2-C/D) | Open Q2 decision | **Owner** | Design only |

**Not in the first route.** These are left out on functional grounds, not on trading results:
- **Sequential 13 on H4:** the count is not reproducible. Bid and mid agree only 40–53% on M15–H1, and the UTC and 22:00
  grids agree only 8% on H4. A rule on a non-reproducible count cannot be verified functionally. 13s on M5–M30 are
  recorded.
- **TD Range Projection:** it equals the classic pivot, which is already in STP's level map. It would add nothing new.
- **Day-scale equal leg, and new level families in `level_map`:** adding a family changes Major/Moderate classification
  for every zone, which is a different, wider change. Day-scale projections are recorded and can be proposed later.

## 4. The precise amendments required

### 4.1 P6-D3 (approved 8 Dec, register line 147)

**Current text.**

> "No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold), on the 4–6 Dec evidence."

**Proposed amended text.**

> "No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold) in the analyser's market
> states, the Market Context, regime admission or regime management (C1/C2), on the 4–6 Dec evidence. **Exception
> (owner, [date]):** the Structural Trade Planner and STP Structural (C3) may use the projection techniques listed in
> `stp_projection_techniques_earliest_route_20261216.md`: the 1-hour Fibonacci extension, the 1-hour AB=CD/equal leg,
> the reversal-extent projection, TDST and DeMark setup/countdown events with their risk levels. They may be used as
> inputs to STP's destinations, trade management, invalidation and corrective-opportunity evidence. Each use has its
> own switch, is off if left out and identical when off, is recorded on every recommendation and trade, and is judged
> on live DEMO."

**What stays unchanged.**
- MG-17: 5-minute exhaustion calls stay unwired to exits.
- Phase 6 X-1/X-2 stay as they are.
- No analyser state gains a projection threshold.

### 4.2 Other decisions each use touches

Each of these is amended only if the owner approves that use.

| Use | Decision affected | Proposed amendment |
|---|---|---|
| R1 | STRAT D-6 "Break-even at the intermediate destination" (7 Dec) | "…at the intermediate destination, **or**, when `STP_PROJECTED_INTERMEDIATE` is on, at the nearer of the zone-based intermediate and the projected intermediate (1h Fibonacci extension or equal leg lying between entry and the primary)." If the owner chooses a part-close action, STRAT D-5's half-at-primary also gains "and [x]% at the projected intermediate". |
| R2 | STRAT D-4 stop (B): "broker stop at the zone-break price plus STP's stop buffer" | "…plus the stop buffer; **when `STP_TDST_STOP` is on** and an active M15/H1 TDST lies between entry and that stop, or within the buffer beyond it, the broker stop goes beyond the TDST by the buffer, up to a maximum of [y] pips. If the maximum would be exceeded, the stop stays where it is today and the case is recorded." The hourly-close and 4h structure-break exits are unchanged. |
| R3 | Q2 (16 Dec, open) and FC/OD rules for authorisation | Q2-B: add "perfected setup 9 in the plan's direction while the analyser reads an emerging trend against the prior move" as a recorded corrective-opportunity marker. No decision is amended. Q2-C/D: the same marker becomes one admissible piece of corrective evidence, and the risk level becomes an additional "turn thesis invalidated" exit on an hourly close. |
| R4 | STP destination rule: primary = first Major zone beyond (`assess.py:450-485`, approved spec) | "When `STP_REVERSAL_EXTENT` is on and the plan is corrective, the take-profit of the half closed at the primary is the nearer of the primary and the reversal-extent projection. The published destinations are unchanged." |
| All | **O-2 / architecture boundary** | R3 needs the analyser's state inside STP's corrective classification. The boundary tests must allow that read for C3 and record it as a **dependency approved by the owner**, as was done for O-1. The functional matrix gets one row per switch (implemented, not deployed). |

## 5. The earliest practical route

| Step | What | Depends on | Earliest |
|---|---|---|---|
| 0 | **Owner decisions:**<br>- P6-D3 amendment (4.1);<br>- which of R1–R4 go into the first build;<br>- R1 action (break-even, part-close, or both);<br>- R2 maximum stop width;<br>- R3 under Q2-B or Q2-C/D | – | 17 Dec |
| 1 | Functional design note: exact rules, switches, record fields, tests. A short note, like the zone-entry build | step 0 | 17–18 Dec |
| 2 | Build on a branch from the Stage 1 commit:<br>- port `td.py` and the recorder's projection code into `planner/` (no research imports);<br>- R1–R4 behind their own switches, off if left out;<br>- the record-only projection block (earlier P1) on every recommendation and trade | step 1; Stage 1 committed | 18–21 Dec (2–3 working days) |
| 3 | Functional verification (section 6) and the full suite | step 2 | 21–22 Dec (the suite takes about 3 h with the CPU free) |
| 4 | Owner approval to deploy and enable on DEMO, with Stage 1 or after it | step 3; Stage 1 deployed | 22–23 Dec at the earliest |
| 5 | DEMO evaluation: every recommendation and trade carries the projection record. The weekly review compares each use with the same trade under the switch-off rule (counterfactual from the record) | step 4 | from deployment |

**Holiday note.** 24 Dec – 2 Jan is a thin market. The owner may prefer to deploy before then and treat that fortnight
as functional observation only, or start the evaluation on 5 Jan. Either way, DEMO evaluation starts **about three to
four weeks before** the earlier plan's late-January date, which could only have started building then.

## 6. Functional verification (before DEMO)

1. **Switch-off identity.** Each switch off gives byte-identical plans, records and trades. The state-level parity
   method used for Stage 1 is reused.
2. **Independent agreement.** The ported `td.py` must give the same 9s, 13s, TDST and risk levels as the stage 1
   reference implementation on the stage 1 sample. The ported projections must equal the recorder's hourly values
   for 6–16 Dec.
3. **Causality.** Every value is computed from closed candles only. The one-candle look-ahead trap (the state change
   time is the candle start, known at its end) has a dedicated test.
4. **Golden cases.**
   - 15 Dec: the H4/H1/M30 risk levels were invalidated by 07:00, and the M5/M15 13s stayed intact.
   - 14 Dec: three stop-outs with an entry 0.2–0.6 pips from the structure break (R2 behaviour).
   - The 16 Dec STP trades that reached the first destination and surrendered the profit (R1 behaviour).
   - One corrective Bi BUY for R4.
5. **Boundary tests.** Only C3 reads the projections. The analyser and regime code never do.
6. **Settings and docs tests.** As for every new switch.

**No historical profitability test is a condition of readiness.** Replays may be run as diagnostics only, if the owner
asks.

## 7. Sources

- `stp_projection_techniques_incorporation_plan_20261216.md` (44cd2d4/ccff487): evidence detail, code map, file:line.
- `stp_four_design_questions_options_20261216.md` (acf2214): Q1–Q4.
- `stp_strategy_design_20261207.md`: D-4, D-5, D-6.
- `market_intelligence_decision_register.md` line 147: P6-D3. `autobot_functional_configuration_matrix.md`: MG-17,
  MI-06.
- `projection_techniques_stage1_validation_20261215.md` (668a4c8).
- Termination model (`cf4cbe3`) and recorder (`~/research/termination_observation`).

## 8. Addendum (16 Dec, evening): turning locations, entry zones and destinations

**Why this addendum.** The owner's emphasis, as relayed by the session that wrote 44cd2d4:

> "The objective is to incorporate the predictive capabilities of DeMark, TDST, AB=CD and Fibonacci into STP, not
> simply record their outputs or improve existing trade management. Particular emphasis is on anticipating future
> turning locations, entry zones, structural invalidation and subsequent destinations."

R1–R4 cover invalidation (R2, R3) and destinations or management (R1, R4). Only R3 touches turning location, and only
as corrective evidence. Two further uses are added to step 0. The section 3 exclusion of "new level families in
`level_map`" is **not** reopened. R5 is a narrower form that leaves zone classification untouched.

| Use | Technique | What it does | STP function | Decision affected |
|---|---|---|---|---|
| **R5** | 1h Fibonacci extension, 1h AB=CD/equal leg, TDST (M15/H1), active DeMark risk levels (M5–H1) | Projection-sourced **candidate turning locations and entry zones**. STP publishes them **alongside** its existing zones, each with its source and timeframe. They are **not** fed into `level_map` or the Major/Moderate classification. When the switch is on, a candidate inside or next to a published zone marks that zone as a projected turning location (Q2). When the owner chooses this option, a candidate standing alone may be published as a separate **projection zone** that STP may recommend from | Recommendation generation, entry zones | P6-D3 (4.1). For stand-alone projection zones, an amendment to the zone-source rule: today zones come only from the level map. Wording: "…or, when `STP_PROJECTION_ZONES` is on, from the projection candidates of `stp_projection_techniques_earliest_route_20261216.md` §8, published as projection zones with their own class, outside Major/Moderate" |
| **R6** | 1h Fibonacci extension and AB=CD; reversal extent for corrective plans | Projection-sourced **destination candidates for the primary and extended destinations**, not only the intermediate. The owner chooses one of three forms: (a) published beside the zone-based ones; (b) the nearer of the two sets the take-profit; (c) the projection replaces the zone-based destination when none lies within [z] pips | Destinations, take-profit | P6-D3, plus the destination rule (`assess.py:450-485`). R4's wording is extended to the primary and extended destinations for all plans, not only corrective ones |

**Step 0 now also asks the owner:**
- whether R5 and R6 go into the first build;
- for R5: marking only, or also stand-alone projection zones that can be recommended;
- for R6: form (a), (b) or (c).

**Ownership (agreed between sessions, 16 Dec):**
- **This session:** step 0, the register, the roadmap and sequencing with Stage 1.
- **The 44cd2d4 session:** step 1, the functional design note. It may draft the note now as option sets. The build
  (step 2) and verification (step 3) follow once the owner approves step 0.
- **The projection programme:** stages 4–6, V/H after B6, and the `td.py` reference.

**Timeline.** The route's timeline does not change: the design note now covers six uses instead of four, but it is
drafted in parallel with step 0.

## 9. P6-D3: final replacement wording, for the owner's approval (16 Dec)

The owner approved the amendment in principle on 16 Dec and asked for the exact wording. This text replaces section
4.1's proposal. It also covers R5 and R6, and R3 as actionable evidence.

> **P6-D3 (amended, owner, [date]).** No predictive exhaustion rule (travel, ADR, count, divergence or projection
> threshold) is used in the analyser's market states, the Market Context, regime admission or regime management
> (components C1 and C2). This rests on the 4–6 Dec evidence and is unchanged for those components. The 5-minute
> exhaustion calls stay unwired to any exit (MG-17).
>
> **Exception: the Structural Trade Planner and STP Structural (component C3)** may use these techniques
> predictively:
> - DeMark setup and countdown events and their risk levels;
> - TDST;
> - the Fibonacci extension;
> - the AB=CD / equal-leg projection;
> - the reversal-extent projection.
>
> They may be used to:
> - anticipate turning locations and entry zones, including separate projection zones that can generate STP
>   recommendations;
> - provide evidence for actionable STP recommendations;
> - inform structural invalidation and stop placement;
> - set or influence STP's destinations and its management of open trades.
>
> **Conditions on each use:**
> - it has its own switch and is off if left out;
> - behaviour is identical to the existing build when the switch is off;
> - it is recorded on every recommendation and trade it affects;
> - it is judged on live DEMO;
> - no component other than C3 consumes these projections, and the architecture tests enforce this.
>
> Historical replay profitability is diagnostic and is not a condition of use.

**Status.** Until the owner approves this wording, P6-D3 stays in force as written (register line 147). Every switch is
off, and nothing is built.
