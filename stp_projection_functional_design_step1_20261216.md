# STP projection techniques: functional design, step 1, revision 2 (16 December 2026)

**Status: revision 2, for the owner's approval.**
- Revision 1 (`4636e0f`) gave R1–R6 as option sets.
- The owner's step 0 decisions (16 Dec, relayed by the roadmap session) are now applied.
- This revision answers the owner's items 5, 6, 7, 9 and 10, which asked for mechanics, risk controls and credibility
  rules before implementation.
- Nothing is built, configured, deployed or run. The build (step 2, a branch from the Stage 1 commit `a81e9ce`) starts
  only after the owner approves this note and the final P6-D3 wording, which the roadmap session drafts.

**Limits kept (the owner's general rules).**
- Existing evidence and existing machinery only. No new research workstream.
- Where a credibility rule would need research it is shown as an option and **flagged RESEARCH-NEEDED**. Nothing is
  commissioned.
- No capability is dropped on historical profitability.
- Every approved decision a mechanic amends is named.
- The projection programme's V run is separate. Nothing here waits for it.

**Not reopened.**
- A1–A3.
- The 60788ec §3 exclusions: H4 13 rules, TD Range Projection, day-scale equal leg, new `level_map` families.
- Bi (off).
- Q1, Q3, Q4 (their answers are consumed when given). Q2 is touched only as R3 states.

## 0. The owner's step 0 decisions, and where each is applied

| # | Owner's words (16 Dec) | Applied in |
|---|---|---|
| 1 | "Approve in principle the P6-D3 amendment permitting predictive use within STP. Provide the exact replacement wording for final approval." | All uses. The wording is drafted by the roadmap session |
| 2 | "Include R1–R6 in the first build, with independently controlled switches." | F5 |
| 3 | "Approve the projection recorder's swing methodology, recording STP's own swings alongside it for comparison." | F2 = S1, with S2 recorded |
| 4 | "Approve converting the reversal-extent model to plain production code, subject to numerical equivalence testing." | F3 = M1 |
| 5 | "For R1, partial profit retention and protection of the remaining position are preferred. Present the detailed mechanics before implementation." | §2 R1 |
| 6 | "For R2, invalidation must remain structurally meaningful. Explain the resulting risk implications and propose appropriate controls rather than selecting an arbitrary additional stop distance." | §2 R2 |
| 7 | "For R3, DeMark must be capable of contributing to actionable recommendations, not merely recording observations." | §2 R3 |
| 8 | "Approve the middle estimate of the reversal-extent model." | R4/R6: q50 |
| 9 | "For R5, permit separate projection zones capable of generating STP recommendations. Do not automatically subordinate them to existing structural zones. Explain how STP will assess their relative credibility." | §1 F7, §2 R5 |
| 10 | "For R6, projections must be capable of influencing actual destinations. Do not automatically choose the nearest destination. Explain how the planner determines the most credible destination." | §1 F7, §2 R6 |
| 12 | "Continue functional design independently of the validation research." | This note |

## 1. Foundations (built once, used by R1–R6)

### F1. Where the code lives

- A new package, `planner/projection/`. It is pure Python, with no research imports and no numpy.
  - `td.py`: TD setup 9 (perfected; deferred perfection under A1), countdown 13, TDST, TD risk level. It is ported line
    by line from the stage 1 reference (`demark_methodology_20261205/td.py`, 187 lines of pure Python, defaults
    `cancel=true`, `recycle=perl2008`). Combo is not ported.
  - `swings.py`: the 1-hour move (A, B, C, extreme so far): S1 primary, S2 recorded (F2).
  - `levels.py`: Fibonacci extensions of the previous leg from C (F0.618, F1.000, F1.272, F1.618, F2.000, F2.618). F1.000
    is the equal leg (AB=CD): **the same anchor and the same family**, so they never count as two sources.
  - `extent.py`: the reversal-extent model (F3).
  - `credibility.py`: the projection credibility rule (F7).
  - `block.py`: the record block (F4).
- `planner/assess.py` calls the projection code once per plan. Each use changes `assess()` only while its switch is on.
- STP Structural and the zone-entry executor (`trading/stp_zone_entry.py`) read only what the plan publishes.
  `frozen_plan()` copies the fields each switch needs.

### F2. Swing basis: S1 (owner, item 3)

| Basis | Definition | Role |
|---|---|---|
| **S1**, the recorder's move | 1-hour zigzag, reversal 1.5 × ATR14(1h) (`termination_model_20261206/dataset.py`, K = 1.5). The prospective evidence (5.8-pip median, 57 of 72) was gathered on this basis | Used by every rule |
| S2, STP's own hourly swings | `planner/structure.py swings()`: 3 candles each side, 20 pips within 6 | Recorded beside S1 for comparison only |

### F3. Reversal-extent model: M1 (owner, items 4 and 8)

- The frozen `cf4cbe3` 1h and 4h reversal models are exported once to JSON trees.
- `extent.py` evaluates them in pure Python.
- Numerical equivalence with scikit-learn is required to ≤ 1e-9 on the 6–16 Dec recorder rows, as a step 3 condition.
- The middle estimate (q50) is the projection used. q10–q90 are recorded.
- The features (TD counts, RSI, divergence, ATR ratios) are computed with F1's `td.py` and the planner's indicators.
  Feature equivalence is tested the same way.

### F4. The record block

The block is written on every recommendation, opportunity and STP Structural trade while any projection switch is on.
It is absent when all switches are off.

```
projection:
  basis: S1;  move_1h: {dir, A, B, C, extreme, extreme_utc, atr};  move_1h_s2: {...}
  fib_ext: {F0.618..F2.618, ahead: [...]};  reversal_extent: {q10..q90} | null
  td: {M5|M15|M30|H1: {setup9: {side, perfected, completed_utc, tdst, risk}, cd13: {...}, tdst_active: {buy, sell}}}
  td_mid_agrees: {tf: bool}                     # A3-style robustness, recorded
  candidates: [{price, low, high, sources, families, tier, credibility, structural_confluence}]   # F7
  uses: {R1..R6: {on, applied, effect, counterfactual, reason}}   # what the switch changed; what off would have done
```

`uses.*.counterfactual` lets each DEMO weekly review compare a use with the switch-off behaviour from the records
alone, with no replay.

### F5. Switches

Each switch is off if left out, and off is identical to `a81e9ce`.

| Use | Switch |
|---|---|
| R1 | `STP_PROJECTED_INTERMEDIATE` |
| R2 | `STP_TDST_STOP` |
| R3 | `STP_DEMARK_EVIDENCE`, plus the sub-switch `STP_DEMARK_RISK_EXIT` |
| R4 | `STP_REVERSAL_EXTENT` |
| R5 | `STP_PROJECTION_ZONES` |
| R6 | `STP_PROJECTED_DESTINATIONS` |

- All numbers live in a new `[stp_projection]` settings section.
- Every number this note uses is an existing approved number, unless it is marked **NEW NUMBER (owner)**.

### F6. Boundary (O-2)

- Only C3 reads `planner/projection/`. A boundary test fails if analyser, Market Context, admission or regime code
  imports it. This is the amended P6-D3.
- R3 reads the analyser's emerging-trend state inside C3. That is recorded as an **owner-approved dependency**, as was
  done for O-1.

### F7. Projection credibility (the shared rule behind R5 and R6, owner items 9 and 10)

**Principle.**
- STP already judges a zone's credibility by **independent confluence**: `classify()` (`planner/zones.py:280`) makes a
  zone Major at 3 or more level families including a daily or weekly level, and Moderate at 2 or more.
- F7 applies **the same principle and the same approved numbers** (`[planner] major_min_families = 3`,
  `moderate_min_families = 2`) to projection candidates.
- The role a daily or weekly level plays in Major is taken by a technique with **prospective or out-of-sample
  support**.
- `classify()` itself is untouched (the §3 exclusion is kept). F7 is a parallel classifier on the same scale, so a
  projection zone is **never automatically ranked below** a structural zone.

**Step 1: the evidence tier of each source.** Tiers come only from completed research, with nothing new.

| Tier | Source | Completed evidence |
|---|---|---|
| **T1** prospective or out-of-sample support | 1h Fibonacci extension (S1) | Live recorder: median 5.8 pips on 13 swing ends, beats "ends here" 57/72 (44cd2d4) |
| **T1** | Reversal-extent q50 (corrective moves only) | Frozen out-of-sample test, 1h and 4h: 0.614 ATR vs 0.708–0.768 for fixed retracements (`cf4cbe3`) |
| **T2** defined structural significance | TDST, M15/H1 (active: not yet closed through) | Larger excursions both ways at a TDST test, M5/M15, false-discovery controlled (stage 2 D). A significance level, with no direction |
| **T2** | TD risk level of a perfected setup 9, M5–H1 | Definitional: it marks where the count stops applying (15 Dec cases) |
| **T3** computed, evidence thin | 1h equal leg, when it is not also an F1.000 used above | 5 live swing ends |
| **T3** | Perfected 9 + analyser emerging trend against the prior move (M5–M30) | Development period only, V not run |

**Step 2: grouping.**
- Candidates within `[levels] line_up_within_pips` (5) of each other form one projection candidate.
- Its **families** are the distinct techniques among the four: {Fibonacci/equal leg}, {reversal extent}, {TDST},
  {TD risk level}. Timeframes of the same technique count once.

**Step 3: projection class, on the same scale as STP's classes.**

| Class | Rule (mirrors `classify()`) |
|---|---|
| **Major** (projection) | At least `major_min_families` (3) families, at least one T1 |
| **Moderate** (projection) | At least `moderate_min_families` (2) families |
| **Minor** (projection) | One family: published as a marking (R5) only, never an entry zone or destination |

- **Structural confluence** is recorded with no effect on the class. A projection candidate inside, or within 5 pips
  of, a structural zone is recorded as `structural_confluence = <zone>`.
- Options for how confluence counts (owner):
  - **F7-c0:** the two zones stay separate and each keeps its own class. *Recommended for the first build: it amends
    nothing in `classify()`.*
  - **F7-c1:** the structural zone gains one class step (a Moderate zone with a projection Moderate or Major becomes
    Major-equivalent for selection). This changes which zone is chosen. It amends D-16's tie-breaking reading of
    "strongest class".

**What F7 deliberately does not do.**
- It does not weight techniques numerically.
- It does not estimate a probability of turning.
- It does not compare a projection Major with a structural Major beyond equality.

Any such calibration would need new research, and is **flagged RESEARCH-NEEDED; not proposed**. Live DEMO judges the
tiers, through `candidates[*].tier` and the outcome records.

## 2. The uses: mechanics for approval

### R1: partial profit retention at the projected intermediate, and protection of the rest (owner item 5)

**Projected intermediate (PI).**
- The nearest F7 candidate of Moderate or above (projection class), or the nearest T1 single source, lying ahead of
  the fill.
- It must be at least STP's stop buffer beyond the fill, and at least the stop buffer short of the primary.
- The stop buffer (`stop_buffer`, `strategy.py:119`) is the existing structural distance, so no new pip number is
  added.
- PI is fixed at entry and carried in the frozen plan.

**Mechanics, in order.** Each step is done once, survives a restart, and is persisted in `open_trades.json`.

| Step | Trigger | Action | Protection of the remainder |
|---|---|---|---|
| 1 | PI reached: chart price for a BUY; the bid for a SELL under `STP_SPREAD_AWARE_EXITS`, as targets are today | Close **one third** | The stop moves to **break-even** (the existing `_break_even` path, with `room_wait` stepping under `STP_BREAK_EVEN_STEPPING`) |
| 2 | An **hourly close** at least `break_beyond_pips` (3) beyond PI | – | The stop moves to **PI less STP's stop buffer**. The passed projection becomes the floor, in the D-20 close form. A wick never moves it. The stop is never moved backwards (`_closer`) |
| 3 | Primary reached | Close **one half of the remainder** (one third of the original) | The stop stays where step 2 or step 1 left it |
| 4 | Extended reached | The broker take-profit closes the last third | – |

- **Without an extended destination:** step 3 closes the whole remainder at the primary (the broker take-profit there,
  as D-5 today).
- **Close shares:** thirds are proposed so that the original D-5 structure (part at the primary, rest to the extended)
  keeps an equal weight. This is a **NEW NUMBER (owner)**, with no evidence behind any particular share. Alternatives:
  - a quarter at PI;
  - a half at PI, then the remainder by D-5.
- **Broker minimum:** the stake is £10 per pip, so a third is £3.33. Step 2 confirms the broker's minimum and size step.
  If a third cannot be sent, the share rounds down to the step, and the reason is recorded.

**Code impact.**
- The trade manager supports a single partial today (`half_done`, `half_share`, `manager.py:171-173`). R1 generalises it
  to an ordered list of partial steps, each with its own done flag and retry timer, as `half_retry_at` is today.
- Step 2 is a new hourly-close stop step through `_move_stop`, the same footprint as Q3-C.

**Amends.**
- STRAT **D-5**: the half at the primary becomes "a third at PI, a third at the primary, the rest at the extended".
- STRAT **D-6**: break-even at PI, the nearer of PI and the zone-based intermediate.
- **EC D-3 C**: the owner declined a partial close before the primary on 9 Dec ("changes the objective rather than
  protecting it"). Item 5 now prefers partial retention. With R1 on, EC D-3 C's refusal is superseded **for the
  projected intermediate only**. It is the owner's call whether the zone-based intermediate (Q3) follows.
- **Q3**: R1 applies the Q3-C protection mechanism to the PI. It does not decide Q3 for zone-based intermediates.

**Off:** D-5 and D-6 unchanged.

**Golden cases.**
- The 16 Dec trades that reached the first destination and surrendered the profit.
- A trade with no PI (recorded as not applied).
- A restart between steps 1 and 2.

### R2: TDST and the stop, with invalidation kept structural (owner item 6)

**What changes, and the risk it brings.**
- Today the broker stop sits at the zone break plus STP's buffer (D-4 B). The bot also exits on an hourly close at or
  beyond the zone break (D-20).
- A TDST just beyond the zone break is where DeMark says the setup would fail. A stop between the zone break and the
  TDST can be taken by a probe that the TDST then holds. This is the 14 Dec pattern: three stop-outs with entries
  0.2–0.6 pips from the zone break.

| Risk implication | Today | With R2 |
|---|---|---|
| Worst intrabar loss | Zone break + buffer | TDST + buffer |
| Loss at an hourly-close exit | Close beyond the zone break: usually before the stop | **R2-a:** unchanged. **R2-b:** a close beyond TDST, larger |
| Money per pip | Fixed £10 per pip (`size_gbp_per_pip`), so the loss scales with the distance | Same, unless control C4 |
| Stops taken by probes inside the TDST | Yes | No, by design |
| News and the 20:30 close | Unchanged | Unchanged |

**Two forms (owner chooses one).**
- **R2-a, broker stop only.**
  - The thesis invalidation stays the hourly close beyond the zone break (D-20).
  - The broker stop moves to TDST plus the buffer, as catastrophe protection.
  - Structurally, the zone still defines the trade. The TDST only stops a wick from closing it.
- **R2-b, invalidation moves to the TDST.**
  - The hourly close test and the broker stop both use TDST plus the 3-pip break distance and the buffer.
  - Structurally, the trade's invalidation becomes "the DeMark setup failed", not "the zone broke".
  - **Recommended:** both rules then describe the same structural event, which is what item 6 asks.

**Structural controls.** None of them is a pip number.
- **C1, the structure ceiling.**
  - R2 applies only when the TDST lies **between the zone break and the plan's 4-hour structure break**. That span is
    the plan's own outermost invalidation (D-20).
  - A TDST at or beyond the structure break is not used, and the reason is recorded.
  - This is the ceiling the owner asked for: the thesis's own limit, not an arbitrary distance.
- **C2, active and timely only.**
  - The TDST must belong to the latest same-side setup on M15 or H1. It must not have been closed through since the
    setup completed (td.py's own cancel rule).
  - It must be on the trade's adverse side.
  - M5 TDSTs are not used. Their excursion effect is the noisiest, and M5 sits below STP's hourly structure.
- **C3, reward stays at least the risk.**
  - With the moved stop, the distance from the entry-zone reference to the primary destination must still be at least
    the risk distance: `reward_to_invalidation` ≥ 1. This uses STP's own existing observation (`assess.py:567`).
  - Otherwise R2 is not applied, and the reason is recorded.
  - The 1 is a structural ratio, not a pip amount, but it is a **NEW NUMBER (owner)**.
- **C4, money risk (owner chooses one).**
  - **C4-a:** keep £10 per pip. The money risk rises with the distance and is recorded.
  - **C4-b:** scale the stake so the money at risk equals the stake times the switch-off stop distance. This needs an
    order sender change, and the result must respect the broker's minimum size. It amends the fixed-size rule for STP
    Structural only.

**Amends.**
- STRAT **D-4 B** (the stop) under R2-a.
- **D-4 B and D-20's** hourly zone-break exit for the traded plan under R2-b. The published invalidation of the
  recommendation is unchanged; only the trade's exit test moves.
- C4-b also amends the **fixed `size_gbp_per_pip`** for STP Structural.

**Off:** D-4 B unchanged.

**Golden cases.**
- 14 Dec: the three stop-outs.
- A TDST beyond the structure break (C1 refuses).
- A TDST closed through before entry (C2 refuses).

### R3: DeMark as actionable evidence (owner item 7)

**The evidence.**
- A perfected setup 9 (M5, M15 or M30; A1 deferred perfection) in the plan's direction, completed within the last
  `demark_recent_candles` candles of its timeframe. This is a **NEW NUMBER (owner)**; the proposal is the setup's own
  9-candle span.
- Together with the analyser's emerging trend against the prior move. This is the only cell with a result, and it is
  development period only (T3 in F7).
- 13s and H4 counts are recorded only (A3).

**Under today's approved design every published zone is already actionable** (OD-06, OD-16, the 14 Dec direct-entry
intent). So "actionable" has to come from one of the routes below. They are not exclusive, and the owner chooses which
are built.

| Route | What DeMark does | Actionable how | Amends |
|---|---|---|---|
| **R3-1, location** | The 9's TDST and risk level are F7 candidates (T2), and the 9 itself is T3 evidence. Together with a Fibonacci level (T1) they can make a projection zone Moderate or Major | Through R5: a projection zone can generate a recommendation | P6-D3 (amended), D-16 via R5 |
| **R3-2, authorisation (Q2-C)** | For a counter-H4 plan, the marker is **admissible corrective evidence alongside** STP's 4-hour condition classes | If the owner adopts Q2-C: the plan authorises when the condition qualifies **or** the DeMark marker is present | OD-06/OD-16 (the no-gate amendment of D-10), STRAT D-2 "no extra filter" (both reversed by Q2-C itself; R3-2 widens Q2-C's evidence) |
| **R3-3, turn confirmation (Q2-D)** | For an observed-extreme recommendation, a perfected M15 or M30 9 completed **at or inside the zone** counts as the turn, as an alternative to a confirmed hourly swing (which takes 3 hours or more, and by which time price may have left the zone, per the Q2-D note) | If the owner adopts Q2-D: authorises the earlier of the swing and the 9 | The 14 Dec direct-entry intent and STP-Bi (both through Q2-D itself) |
| **R3-4, invalidation** (`STP_DEMARK_RISK_EXIT`) | For a trade whose plan carried the marker, an hourly close beyond the 9's TD risk level closes it ("the turn thesis failed") | Exit | Adds to D-20; replaces nothing |

**Recommendation.** Build R3-1 and R3-4 unconditionally. Build R3-2 and R3-3 behind their own sub-switches, activated
only with the owner's Q2-C or Q2-D answer.

R3-2 and R3-3 do not decide Q2. They define what the DeMark evidence does once Q2 is decided. Under Q2-B, which only
records, R3-2 and R3-3 stay off, and DeMark is actionable through R3-1.

**Golden cases.**
- 15 Dec: the H4, H1 and M30 risk levels were invalidated by 07:00 while the M5 and M15 13s stayed intact (R3-4 fires
  only on the 9s used).
- 19 Nov 1600-54, and 14 Dec 1600-12 under R3-2/R3-3 with Q2-C/D on.

### R4: reversal-extent take-profit for corrective plans (owner item 8: q50)

- **Folded into R6** for corrective plans: the q50 is a T1 destination candidate, and it is chosen by the R6 rule, not
  "the nearer of the primary and q50".
- Reason: 60788ec's R4 wording was "the nearer of", and item 10 says "do not automatically choose the nearest". The two
  conflict.
- **Option R4-n (owner):** keep 60788ec's "nearer" form for the corrective half's take-profit only.
- Recommendation: fold into R6.
- **Amends:** D-5 (through R6).
- **Golden case:** one corrective Bi BUY (Bi on in the test only).

### R5: projection zones that can generate recommendations (owner item 9)

**Publication.**
- Each F7 candidate of **Moderate or Major** projection class that is not already inside a structural zone is published
  as a zone with `class = Moderate|Major`, `source = projection`, its families, tiers and timeframes.
- **Width:** the candidate group's own span, widened to at least `planner.min_executable_zone_pips` (3), as OD-Z3 does.
- Minor candidates are markings only.
- The zone is not added to `level_map` or `zones()`. Structural zones are unchanged.

**Entry-zone choice, without automatic subordination.**
- `choose_zone()` (`assess.py:281`) today picks, among NEAR or PLAUSIBLE zones of at least `min_entry_class`, the
  strongest class, and the nearer of equals (D-16).
- With R5 on, projection zones enter that list with their F7 class, on the **same scale**:
  - a projection Major beats a structural Moderate;
  - a structural Major beats a projection Moderate;
  - equal classes go to the nearer (D-16's existing tie-break).
- So which zone is chosen follows credibility, not the source.

**Reachability:** D-14 applies unchanged: UNLIKELY beyond the last 4-hour swing (or the observed extreme under Bi),
EXTENDED behind a Major (either source), NEAR, PLAUSIBLE.

**Alternative (owner): R5-p, parallel publication.**
- The best projection zone is published as **its own recommendation**, with its own ID and lineage, alongside the
  structural one.
- Neither displaces the other, and the executor trades whichever zone price visits.
- This removes competition altogether, but it can produce two same-direction recommendations. OD-17 allows one new
  opportunity per direction per hour, so R5-p **amends OD-17** to "one per direction per source".
- Recommended: the single shared ranking above, because it keeps OD-17 and is the closest to D-16.

**Invalidation of a projection-zone plan.**
- An hourly close 3 pips beyond the zone (D-20 form), and the 4-hour structure break, as for any plan.
- R2 and R3-4 apply when on.

**Destinations:** by R6 when on; otherwise the zone-based rule.

**Execution:** the zone-entry executor trades it as any STP zone (identity, visits, D-8 keys, exact boundary). Its
edges are listed by `stp/levels.py`.

**Amends.**
- D-16 (entry zone among "zones": now includes projection zones of equal scale).
- ARCH zone-source rule (zones only from the level map), with the §8 wording in 60788ec.
- OD-17 only under R5-p.
- F7-c1 (if chosen) amends D-16's "strongest class" reading.

**Golden cases.**
- 15 Dec 15:33: would a BUY projection zone near 12812 have been published, with what class and sources?
- The 15–16 Dec silent periods (no Major support below at a fresh low): what would R5 publish?
- A projection Major against a structural Moderate (projection chosen), and the reverse.

### R6: the most credible destination, not simply the nearest (owner item 10)

**Candidates in the trade's direction beyond the entry zone.**
- Structural zones (today's), with their class.
- F7 projection candidates, with their projection class.
- For corrective plans (labelled corrective reversal or countertrend reversal), the reversal-extent q50 as a T1 source
  in F7.

**Selection.** This mirrors D-18/D-19: today primary = the first Major, so credibility first and distance only within
it.

1. **Credibility rank:**
   - (i) **confluent Major**: a structural Major zone with a projection candidate of Moderate or above within 5 pips,
     or a projection Major inside a structural Moderate or above;
   - (ii) Major of either source;
   - (iii) Moderate of either source.
2. **Within reach of the move:**
   - A candidate beyond the reversal-extent **q90** (corrective plans) is ranked below every candidate inside q90 of
     the same rank. It stays published.
   - For non-corrective plans there is no extent test. The 1h extension model passed only marginally and 4h failed, so
     it is **not used**, which would otherwise be a RESEARCH-NEEDED calibration.
3. **Primary** = the highest-ranked candidate. Ties go to the nearer (D-18's existing tie-break).
4. **Extended** = the next highest-ranked candidate beyond the primary.
5. **Intermediate** = unchanged (the first zone beyond the entry), or PI under R1.

**Why this is not "the nearest".**
- A nearer Moderate projection never displaces a farther confluent Major.
- A farther projection Major can be chosen ahead of a nearer structural Major only when it is confluent (rank i) and the
  structural one is not.
- Distance decides only between equals, as today.

**Effect on generation.**
- Today "no Major zone beyond: no recommendation" (`assess.py:507-512`).
- With R6, a projection Major beyond the entry zone counts as a primary. Some plans that are silent today will be
  issued.
- D-1 (primary already reached), destination-first (D-20) and executable width apply unchanged to the chosen primary.

**Published.**
- `destinations.primary/extended` = the R6 choice.
- `destinations.structural_*` = what D-18/D-19 alone would give, as the counterfactual.
- The rank and the sources of each.

**Amends.**
- STRAT D-18/D-19 (destination rule).
- D-5 (take-profit and half at the R6 primary and extended).
- The "no Major: no recommendation" rule.
- R4 as above.

**Golden cases.**
- A 16 Dec plan whose primary is far beyond the 1h projections.
- One refused today for no Major beyond.
- A corrective plan with the q50 inside the structural primary.

## 3. Step 3 verification (functional; no profitability condition)

1. **Switch-off identity.** All six switches off gives byte-identical plans, opportunities, orders and trades against
   `a81e9ce` (the Stage 1 state-level parity method). Each switch on alone changes only its own fields.
2. **Equivalence.**
   - Ported `td.py` against the stage 1 reference (21,239 events).
   - S1 levels against the recorder's hourly records for 6–16 Dec (0.1 pip).
   - M1 against scikit-learn (≤ 1e-9; owner item 4).
3. **Causality.** Closed candles only. There is a dedicated test for the one-candle look-ahead trap.
4. **Mechanics.**
   - R1 steps 1–4: each once, restart in between, broker size rounding.
   - R2 controls C1–C3 refusals, and C4.
   - R3 routes 1–4 each behind its switch.
   - R5 ranking both ways.
   - R6 ranks (i)–(iii) and the q90 rule.
5. **Golden cases** as listed per use.
6. **Boundary (F6), settings, matrix and documentation tests.**
7. **Full suite:** a slot reserved by the roadmap session, with no other pytest running.

## 4. What the owner approves now (revision 2)

| # | Item | Proposal | Alternatives |
|---|---|---|---|
| A | R1 mechanics | Thirds: PI / primary / extended. Break-even at PI. Stop to PI less buffer after an hourly close beyond PI | A quarter at PI; a half at PI |
| B | R2 form | **R2-b** (invalidation moves to TDST), controls C1–C3 | R2-a (broker stop only) |
| C | R2 money risk | C4-a (fixed £10 per pip, recorded) | C4-b (constant money risk) |
| D | R3 routes | R3-1 + R3-4 now; R3-2 / R3-3 built, activated only with Q2-C / Q2-D | – |
| E | F7 confluence | F7-c0 (separate) | F7-c1 (one class step) |
| F | R5 | One shared ranking (keeps OD-17) | R5-p, parallel publication (amends OD-17) |
| G | R4 | Folded into R6 | R4-n ("nearer" for the corrective half) |
| H | NEW NUMBERS | R1 shares; R2 C3 ratio 1; R3 recency 9 candles | – |
| I | P6-D3 final wording | Drafted by the roadmap session | – |

**Flagged RESEARCH-NEEDED (not proposed, not commissioned):**
- numeric weighting between techniques;
- a probability-of-turn score;
- an extent test for non-corrective destinations.

## Sources

- `stp_projection_techniques_earliest_route_20261216.md` (60788ec, §8 d166d41).
- Revision 1 of this note (`4636e0f`); `stp_projection_techniques_incorporation_plan_20261216.md` (44cd2d4/ccff487).
- `stp_four_design_questions_options_20261216.md` (acf2214): Q2-B/C/D, Q3-B/C/D, EC D-3 C.
- Code at `a81e9ce`:
  - `planner/assess.py` (choose_zone :281, assess :401, no-Major refusal :507-512, destinations :535-539,
    invalidation :542-563, reward_to_invalidation :567);
  - `planner/zones.py` (Zone :244, classify :280);
  - `strategies/stp_structural/strategy.py` (stop_buffer :119, frozen_plan :137, trade_exits :258);
  - `trade_manager/manager.py` (single partial :171-173, `_break_even` :709, `_move_stop` :751, `_closer` :346);
  - `trading/stp_zone_entry.py`;
  - `config/settings.toml` (`size_gbp_per_pip` 10, `major_min_families` 3, `moderate_min_families` 2).
- Recorder `termination_model_20261206/` (`dataset.py` K = 1.5; F levels = C ± r × |AB|; models `model_*_R.pkl`,
  sklearn HistGradientBoosting).
- DeMark reference `demark_methodology_20261205/td.py`. Stage 1 `668a4c8`.
