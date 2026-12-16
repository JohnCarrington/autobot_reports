# STP projection techniques: functional design, step 1 (draft as option sets), 16 December 2026

**Status: DRAFT for the owner's step 0.** This is step 1 of `stp_projection_techniques_earliest_route_20261216.md`
(60788ec, addendum §8 d166d41). Each use, R1 to R6, is written as an option set keyed to the step 0 questions. The
owner's answers drop straight in: strike the options not chosen and the rest is the build specification.

Nothing is built, configured, deployed or run. The build (step 2) starts only after the owner approves step 0. It goes
on a branch from the Stage 1 deployable commit `a81e9ce`. Ownership was agreed between the sessions on 16 Dec: the
roadmap session owns step 0, the register and sequencing; this session owns steps 1–3; the projection programme owns
stages 4–6, V/H after B6, and the `td.py` reference.

Not reopened here:
- A1–A3;
- the 60788ec §3 exclusions (H4 13 rules, TD Range Projection, day-scale equal leg, new `level_map` families);
- Bi (off);
- the Q1–Q4 decisions. Q2's answer is consumed by R3 and R5 when the owner gives it.

## 0. The owner's objective, and how the six uses cover it

> "…incorporate the predictive capabilities of DeMark, TDST, AB=CD and Fibonacci into STP, not simply record their
> outputs or improve existing trade management. Particular emphasis is on anticipating future turning locations,
> entry zones, structural invalidation and subsequent destinations."

| STP function the owner named | Uses | Predictive (changes what STP publishes or does) when |
|---|---|---|
| Turning locations | R5, R3 | R5 marking or projection zones on; R3 under Q2-B (recorded marker) or Q2-C/D (evidence) |
| Entry zones | R5 | R5 option R5-b (stand-alone projection zones that can be recommended) |
| Structural invalidation | R2, R3 | R2 on (stop beyond TDST); R3-inv on (risk-level exit) |
| Destinations | R6, R1, R4 | R6 form (a)/(b)/(c); R1 (intermediate); R4 (corrective take-profit) |

R1, R2 and R4 mainly change management and stops. R3, R5 and R6 change what STP anticipates and publishes. A first build
that meets the owner's emphasis needs **at least R5 and R6**, plus R3 as Q2 allows.

## 1. Foundations shared by every use (built once, used by R1–R6)

### F1. Where the code lives

- A new package, `planner/projection/`. It is pure Python with no research imports, using the same Decimal arithmetic
  and the same candle store reads as the rest of `planner/`.
  - `td.py`: TD setup 9 (perfected, deferred perfection under A1), countdown 13, TDST, TD risk level. It is ported
    line by line from the stage 1 reference (`worktrees/autobot-demark-method/research/demark_methodology_20261205/td.py`,
    187 lines of pure Python), with the stage 1 defaults (`cancel=true`, `recycle=perl2008`, Combo not ported).
  - `swings.py`: the 1-hour move (A, B, C, extreme so far) on the basis the owner chooses in F2.
  - `levels.py`: Fibonacci extensions F0.618 … F2.618 of the previous leg from C; the equal leg (F1.000 = AB=CD).
  - `extent.py`: the reversal-extent projection (only if R4 or R6-corrective is chosen; see F3).
  - `block.py`: the record block (F4).
- `planner/assess.py` calls `projection.block(...)` once per plan, after the destinations are set. Nothing else in
  `assess()` changes unless a use's switch is on.
- STP Structural (`strategies/stp_structural/strategy.py`) reads only what the plan publishes. It never computes a
  projection itself. `frozen_plan()` copies the fields its switches need.

### F2. Swing basis for Fibonacci and AB=CD (owner choice: S1 or S2)

The two candidate bases differ, and the evidence was gathered on only one of them.

| | **S1: the recorder's move** | **S2: STP's own hourly swings** |
|---|---|---|
| Definition | Zigzag on 1-hour candles, reversal 1.5 × ATR14(1h) (`termination_model_20261206/dataset.py`, K = 1.5) | `planner/structure.py swings()` on 1h: 3 candles each side, 20-pip move within 6 candles (`[levels] turning_*`) |
| Evidence | **The 5.8-pip median on 13 live swing ends and 57/72 are on S1** | None. Never scored |
| Architecture | A second hourly swing reader inside the planner | The planner's own swings (60788ec §2 condition) |
| Agreement test | Exact against the recorder's hourly values for 6–16 Dec | Not possible (no reference) |

**Recommendation: S1 for every use, with S2's values recorded beside it** in the record block, so DEMO shows whether S2
would have done as well. This keeps the build on the basis the evidence comes from. 60788ec §2 named S2. Choosing S1
is a step 0 decision, not a reopening of an exclusion.

### F3. Reversal-extent model (only for R4, R6-corrective and R5 corrective candidates)

The frozen model (`cf4cbe3`, `model_1h_R.pkl`, `model_4h_R.pkl`) is a scikit-learn HistGradientBoosting quantile
model. **The production environment has neither numpy nor scikit-learn.**

| Option | What | Verdict |
|---|---|---|
| **M1** | Export the fitted trees once to a JSON file and evaluate them in pure Python in `extent.py`. The agreement test runs against scikit-learn in research (difference ≤ 1e-9 on the 6–16 Dec recorder rows) | **Recommended**: no new production dependency, and the frozen model is preserved exactly |
| M2 | Add numpy and scikit-learn to the production environment and load the pickle | A deployment change (dependency and pickle-version risk); the owner's approval would be needed separately |
| M3 | STP reads the recorder's hourly output file | **Not recommended**: production would depend on research code that is outside the functional matrix |

Its features include TD counts and RSI divergence. M1 computes them with F1's `td.py` and the planner's indicators.
The feature agreement test is part of step 3.

### F4. The record block (on every recommendation, every opportunity and every STP Structural trade)

The block is written whenever any projection switch is on. With all switches off, it is absent (switch-off identity).

```
projection:
  basis: S1|S2
  move_1h: {dir, A, B, C, extreme, extreme_utc, atr}
  move_1h_s2: {...}                                  # S2 recorded beside S1 (F2)
  fib_ext: {F0.618.., ahead: [..], next}             # the levels still ahead of the extreme
  equal_leg: price
  reversal_extent: {q10..q90, projected} | null       # only when a reversal is confirmed (F3)
  td: {tf: {setup: {side, n, perfected, tdst, risk}, cd13: {...}, tdst_active: {buy, sell}}}   # M5, M15, M30, H1
  td_mid_agrees: {tf: bool}                          # A3-style robustness, recorded for 9s and 13s
  uses: {R1..R6: {on, applied, effect, counterfactual}}  # what each switch changed and what off would have done
```

`uses.*.counterfactual` holds the switch-off value: the zone-based intermediate, the unwidened stop, and so on. The
weekly DEMO review (60788ec step 5) compares each use with the trade as it would have been, straight from the record,
with no replay.

### F5. Switches and settings

- One switch per use: `STP_PROJECTED_INTERMEDIATE` (R1), `STP_TDST_STOP` (R2), `STP_DEMARK_CORRECTIVE` (R3),
  `STP_REVERSAL_EXTENT` (R4), `STP_PROJECTION_ZONES` (R5), `STP_PROJECTED_DESTINATIONS` (R6).
- Each switch is off if left out, and identical to `a81e9ce` when off.
- All numbers go in a new `[stp_projection]` settings section, each with a settings-test entry and a matrix row
  ("implemented, not deployed").

### F6. Boundary (O-2)

- Only C3 (the planner and STP Structural) reads `planner/projection/`. A boundary test fails if `analyser/`,
  `trading/` admission or regime code imports it. This is P6-D3 as amended in 60788ec §4.1.
- R3 reads the analyser's emerging-trend state inside STP. This is recorded as an owner-approved dependency, as O-1 was.

## 2. The uses, as option sets

Each use states:
- **Rule**: the options keyed to step 0;
- **Inputs**;
- **Publishes / does**;
- **Off**: the behaviour today;
- **Golden cases**.

### R1: projected intermediate destination (1h Fibonacci extension or equal leg)

- **Inputs:** F2 move; `fib_ext.ahead` and `equal_leg` between the fill and the primary destination.
- **Projected intermediate:** the nearest of those levels lying beyond the fill by at least
  `[stp_projection] min_projected_intermediate_pips` (proposed 5, roughly the live median error), and before the
  primary by at least the same distance.
- **Rule: the owner chooses one action.**
  - **R1-a, break-even:** D-6 break-even triggers at the nearer of the zone-based intermediate and the projected
    intermediate.
  - **R1-b, part-close:** close [x]% at the projected intermediate (D-5 gains "and [x]% at the projected intermediate").
    The half at the primary is unchanged and applies to the remainder.
  - **R1-c, both:** part-close [x]% and break-even at the projected intermediate.
- **Does:** `trade_exits()` gains `projected_intermediate_pips` and the action. The trade manager acts on it as it does
  on `break_even_after` today. STP_BREAK_EVEN_STEPPING room-wait applies unchanged.
- **Off:** D-6 unchanged.
- **Golden cases:**
  - the 16 Dec STP trades that reached the first destination and surrendered the profit;
  - a trade with no level between the fill and the primary (R1 not applied, recorded).

### R2: TDST widens the stop

- **Inputs:** active M15 and H1 TDST lines on the trade's adverse side (for a SELL, a sell-setup TDST above the entry),
  at the trigger.
- **Rule:** if an active TDST lies between the entry and the D-4 stop, or within the stop buffer beyond it, the stop
  goes to the TDST plus the buffer.
- **Owner chooses:**
  - the maximum widening, [y] pips;
  - whether to use M15 and H1 or H1 only.
- **Beyond the maximum:** the stop stays as today and the case is recorded (`uses.R2.applied=false, reason=max`).
- **Exits unchanged:** the hourly zone-break close exit and the 4h structure-break exit stay as they are, so R2 changes
  only the broker stop. It does not change the thesis invalidation.
- **Position size:** the risk per trade is unchanged if sizing reads the stop distance. If it does not, the owner
  decides whether a wider stop keeps the size (to be confirmed in step 2 against `orders/`).
- **Off:** D-4 B unchanged.
- **Golden case:** 14 Dec, the three stop-outs with entries 0.2–0.6 pips from the zone break.

### R3: DeMark corrective evidence and risk-level invalidation

- **Inputs:** a perfected setup 9 (M5, M15, M30; A1 deferred-perfection rule) in the plan's direction, completed within
  `[stp_projection] demark_recent_candles` (proposed 12 candles of its timeframe) before the plan time; the analyser's
  emerging-trend direction against the prior move (the only cell with a development-period result).
- **Rule: the owner's Q2 answer selects the option.**
  - **R3-B (Q2-B):** the plan records `corrective_marker = demark` with the timeframe, the count and the risk level.
    Nothing else changes.
  - **R3-C/D (Q2-C/D):** the marker becomes one admissible piece of corrective evidence. Exactly what it admits follows
    the owner's Q2-C/D wording, which is not yet given.
  - **R3-inv (independent, own sub-switch `STP_DEMARK_RISK_EXIT`):** for a trade opened with the marker, an hourly
    close beyond the 9's TD risk level is an added exit ("turn thesis invalidated"). It does not replace D-20.
- **Not used:** 13s and H4 counts. 13s are recorded only, with `td_mid_agrees` (A3).
- **Off:** today's plan.
- **Golden case:** 15 Dec, where the H4, H1 and M30 risk levels were invalidated by 07:00 while the M5 and M15 13s
  stayed intact (R3-inv would have fired on the lower-timeframe 9s only).

### R4: reversal-extent take-profit for corrective plans

- **Inputs:** F3 model output, once the F2 move has a confirmed reversal; plans labelled "corrective reversal" or
  "countertrend reversal".
- **Rule:**
  - the take-profit of the half closed at the primary becomes the nearer of the primary and the q50 projection;
  - the owner may choose q25 (more conservative) instead.
- **Published destinations:** unchanged under R4 alone. R6 governs publication.
- **Off:** D-5 unchanged.
- **Golden case:** one corrective Bi BUY, 15 Dec 12812–12817.6 → 12839.6 (Bi itself stays off; the case runs with Bi on
  in the test only).

### R5: projection-sourced turning locations and entry zones (§8)

- **Candidates (all from F1):**
  - each 1h Fibonacci extension or equal-leg level still ahead of the current move;
  - each active M15 or H1 TDST;
  - each active M5–H1 TD risk level;
  - each reversal-extent q25–q75 band (corrective only).
- Candidates within `[levels] line_up_within_pips` (5) of each other group into one projection candidate, recording
  its sources.
- **Not fed into** `level_map`, `zones()` or `classify()`. The Major/Moderate/Minor classes are untouched. This is the
  60788ec §3 exclusion, kept.
- **Option R5-a, marking only:** a published zone that contains or lies within 5 pips of a projection candidate gets
  `projected_turn = {sources, timeframes}` and the dashboard marks it. The choice of entry zone, the destinations and
  the invalidation are unchanged. Under Q2-B this mark is the turning-location classification.
- **Option R5-b, also stand-alone projection zones:** a candidate that is not inside a published zone, is reachable by
  today's reachability rule, and has at least `[stp_projection] min_sources` (proposed 2) independent sources is
  published as a zone of class `Projection`, outside Major/Moderate. The zone-source amendment is as worded in §8.
- **R5-b owner sub-choices:**
  1. Whether a `Projection` zone may be chosen as the entry zone:
     - only when no Major/Moderate zone qualifies; or
     - also ahead of a Moderate one.
     Recommendation: only when none qualifies, so today's recommendations are never displaced.
  2. Its width: candidate ± max(STP's `min_executable_zone_pips` 3, half the group's spread).
  3. Its invalidation: an hourly close 3 pips beyond the zone, as D-20, and a 4h structure break unchanged.
- **Destinations of a Projection-zone plan:** R6 if on; otherwise the zone-based rule unchanged.
- **STP Structural:** it trades a Projection zone exactly as any other STP zone (same rejection rule, same zone
  boundary, same key rule). `stp/levels.py` lists its edges.
- **Golden cases:**
  - 15 Dec 15:33 (the two SELLs): would a BUY projection zone have been published near 12812?
  - 16 Dec silent periods (no Major support below at a fresh low): would R5-b give a plan?

### R6: projection-sourced primary and extended destinations (§8)

- **Candidates:** 1h Fibonacci extension or equal-leg levels beyond the entry zone. For corrective plans, also the
  reversal-extent q50 (and q75 for the extended destination).
- **Owner chooses a form:**
  - **R6-a, published beside:** `destinations.projected = {primary, extended, sources}`. The take-profit and the
    half-close are unchanged.
  - **R6-b, the nearer governs:** the take-profit and half-close use the nearer of the zone-based and projected
    primary or extended. The zone-based values are still published, and both appear in the record.
  - **R6-c, fills gaps:** when no Major zone lies within [z] pips, the projection becomes the primary and extended.
    This removes the "no Major zone beyond: no recommendation" refusal in that case only.
- **R6-c knock-on:**
  - R6-c changes recommendation generation (more plans).
  - The "destination reached first" invalidation and the D-1 reached check apply to the projected primary exactly as
    to a zone-based one.
  - [z] is the owner's choice; the proposal is 1 ADR.
- **Off:** D-18 and D-19 unchanged.
- **Golden case:** a 16 Dec plan with the primary far beyond the 1h projections (R6-b effect), and one refused for
  no Major zone beyond (R6-c effect).

## 3. Step 3 verification (functional, no profitability condition)

1. **Switch-off identity.** All six switches off gives byte-identical plans, opportunities, orders and trades against
   `a81e9ce`, using the Stage 1 state-level parity method. Each switch on alone changes only its own fields.
2. **Agreement.**
   - `planner/projection/td.py` against the stage 1 reference on the stage 1 sample (21,239 events).
   - F2 S1 levels against the recorder's hourly records for 6–16 Dec (exact to 0.1 pip).
   - F3 M1 against scikit-learn (≤ 1e-9).
3. **Causality.** Closed candles only. There is a dedicated test for the one-candle look-ahead trap (a state change
   time is the candle start, known at its end).
4. **Golden cases** as listed per use.
5. **Boundary tests (F6).**
6. **Settings, matrix and docs tests** for the six switches and the `[stp_projection]` section.
7. **Full suite** in the hook. It needs a CPU slot from the roadmap session; about 1 h on 8 CPUs is expected, against
   about 3 h before the resize (to be confirmed).

## 4. What the owner decides at step 0 (consolidated, so the answers drop into §2)

| # | Decision | Options | Recommendation |
|---|---|---|---|
| 0.1 | P6-D3 amendment | 60788ec §4.1 wording | Approve. Every use here needs it |
| 0.2 | Uses in the first build | R1–R6 | R5, R6, R3 at least, for the owner's emphasis. R1, R2 and R4 are cheap add-ons on the same foundations |
| 0.3 | Swing basis (F2) | S1 recorder move / S2 STP swings | S1, with S2 recorded |
| 0.4 | Reversal-extent model (F3) | M1 / M2 / M3 | M1 |
| 0.5 | R1 action | a break-even / b part-close [x]% / c both | Owner. Note: b and c change D-5 |
| 0.6 | R2 maximum widening [y]; timeframes | pips; M15+H1 or H1 | Owner (risk policy) |
| 0.7 | R3 | Q2-B / Q2-C/D; R3-inv on or off | Follows Q2 |
| 0.8 | R4 quantile | q50 / q25 | q50 |
| 0.9 | R5 | a marking / b plus projection zones; b sub-choices 1–3 | b, entry only when no Major/Moderate zone qualifies |
| 0.10 | R6 form | a / b / c, [z] | Owner. a is the lowest risk; c changes how many plans STP issues |

## 5. Effort (60788ec step 2, unchanged timeline)

- F1–F6: about 1 working day. The `td.py` port is the largest part, and its agreement test exists.
- R1, R2, R4: about half a day together.
- R3, R5, R6: about 1–1.5 days. R5-b and R6-c touch recommendation generation and have the most tests.
- Within 60788ec's 18–21 Dec window if step 0 is decided on 17 Dec.

## Sources

- `stp_projection_techniques_earliest_route_20261216.md` (60788ec, §8 d166d41).
- `stp_projection_techniques_incorporation_plan_20261216.md` (44cd2d4/ccff487): evidence detail.
- Code at `a81e9ce`:
  - `planner/assess.py:401-572` (destinations 535-539, invalidation 542-563);
  - `planner/zones.py` (Zone :244, classify :280);
  - `planner/structure.py swings` :87;
  - `strategies/stp_structural/strategy.py` (stop_buffer :119, frozen_plan :137, trade_exits :258).
- Recorder: `termination_model_20261206/observe.py`, `dataset.py` (K = 1.5; F levels = C ± r × |AB|).
- DeMark reference: `demark_methodology_20261205/td.py`. Stage 1 `668a4c8`.
