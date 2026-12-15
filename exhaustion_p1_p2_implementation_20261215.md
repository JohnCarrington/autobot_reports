# Exhaustion P-1 and P-2: implementation and testing report

**AutoBot, server 167 (London), GBP/USD, 15 December 2026.**

- **Brief:** "AUTOBOT — EXHAUSTION IMPLEMENTATION".
- **Source:** `exhaustion_continuation_reversal_investigation_20261215.md` (reports `f7889b8`).
- **Development branch:** `analyser-exhaustion-p1-p2-20261215`, not committed (see `exhaustion_pec_implementation_20261215.md` section 8).
- **Not deployed. Neither switch is active. Production is unchanged.**

## Summary

**P-2 (`ANALYSER_SLOW_TREND_FAILED_EXTENSION`) works as intended and passes every acceptance item that applies to it.**
- On 14 Dec, with slow trend on, it recognises the consolidation after the 18:00 low at **19:15**. Production keeps "emerging trend down" until 21:00.
- It changes no trade's entry state on any reference day.
- ST-2's own slow-trend case (8 Dec) is untouched.
- It needs no new number: the failed-extension evidence is the trend proof's own failure.

**P-1 (`ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART`) is built to the approved rule but FAILS three acceptance items.** It is **not ready for deployment** without an owner decision (section 9).
1. **14 Dec 19:25.** The restart is not prevented. The 12850 rejection lines up with **weekly S1 12852.5**, an approved "significant weekly" level, so it qualifies through that level, as the rule says. The **19:38 EMA pullback sell is therefore still admitted.** The 20:10 and 20:45 round-number restarts are prevented.
2. **23 Nov.** The 04:50 and 05:05 restarts at round number 13100 and **daily R1** are refused, as the rule says. The later analysis then runs differently: the **10:57 slow grind (+20) would be refused** (state "emerging trend up" instead of "trend down").
3. **8 Dec.** The 16:45 restart at round number 13000 is refused. **ST-2's own reference slow trend (trend up 17:20–21:55) is lost.**

Results are given as PASS, FAIL or UNVERIFIED in section 6.

**Full regression suite:** integrated full suite on 874f8d4 (15 Dec 20:13–21:57 UTC): **3 failed, 3998 passed, 6 skipped**. One failure is this patch's: `test_planner.py::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet`, because `analyser/structural_levels.py` (P-1 only) imports the planner's 4-hour swing code. The architecture rule says no trading part may use the planner. The other two failures (`test_the_trade_manager_still_never_names_stp`, `test_T49_the_analyser_never_sees_stp_levels`) come from PR-2's `trade_manager/manager.py` docstring. All three tests pass on production `5b5019e` (re-run separately); the first one fails in this worktree alone. **FAIL: not amended; owner decision required**.

## 1. Baseline (confirmed before branching)

| Item | Verified 15 Dec, about 09:58 UTC |
|---|---|
| Service | `autobot-prices` active, PID **2229529**, started 08:54:37 UTC, 0 restarts, 0 errors since start |
| Running commit | `/opt/autobot` detached at **`5b5019e`**, no tracked changes |
| `.env` | unchanged since 08:53:06 (`MOMENTUM_NEWS_NO_OPENS=on` the last change); switches as in the investigation report section 1 (`ANALYSER_SLOW_TREND=on`; DX-04 three off; P2 off; `EMA_PULLBACK_NO_R3_S3` off) |
| Subsequent changes | none since the investigation; nothing to reconcile |
| Branch | `analyser-exhaustion-p1-p2-20261215` created from `5b5019e` in a separate worktree. **Production untouched** |

## 2. Owner decisions recorded (not reopened)

| Decision | Disposition | Status |
|---|---|---|
| D-A | (i): continuation strategies stay independent (C-1); develop the M5 analyser | Approved; nothing to build |
| P-1 | Approved for implementation (detailed requirements) | **Built, off; acceptance FAILs (section 6); not ready** |
| P-2 | Approved in principle, existing machinery first | **Built, off; acceptance PASS** |
| P-3 | Deferred (separate profit-retention investigation) | Not built |
| P-4 | `EMA_PULLBACK_NO_R3_S3` stays OFF | Unchanged |
| DX-04 | TEIC, CF, H100 unchanged | Unchanged |
| M5 S-A..S-E | Deferred | Unchanged |
| `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` | Stays OFF | Unchanged |

These are recorded in `market_intelligence_decision_register.md` ("Exhaustion P-1/P-2 (15 Dec 2026)") and in the matrix (MI-17, MI-18, DX-17).

## 3. What was implemented

### P-1: consolidation restarts only at significant structural levels

**Behaviour before (production).**
- In consolidation, any confirmed bounce rejection at a *strong* level restarts an emerging trend in its direction.
- Strong levels: the daily pivot, R1–R3, S1–S3, round numbers 00/50, the previous day's high or low, or a turning level lined up with one of those.

**Behaviour after (switch on).**
- In consolidation only, a confirmed bounce rejection restarts an emerging trend only when it was at a qualifying structural level.
- The reason reads "rejected at a structural level (…)". The trend's origin, used for its cancel rule, is the qualifying level nearest the piercing candle's edge.
- A rejection at strong levels alone (round number, pivot, R1, S1) does not restart. The state's evidence records once: "a level rejection at … is not at a significant structural level: the consolidation holds".
- Unchanged:
  - breakouts (a close beyond a band);
  - ranging;
  - emerging-trend starts and replacements outside consolidation;
  - possible reversals;
  - the trend proof;
  - every other use of the strong-level list;
  - the rejection watcher;
  - the strategies.
- The existing confirmation is still required. A qualifying level only qualifies the rejection for consideration; it authorises no trade.

**How existing structural levels were reused (no new swing rule, threshold or distance).**

| Approved level | Existing definition reused | Where |
|---|---|---|
| Daily R2, R3, S2, S3 | the 5-minute level list's floor pivots (`levels/rules.py daily_pivots`), already in the rejection setup's pierced levels | `analyser/structural_levels.py in_level_list` |
| Previous day's high and low | the level list's `previous_day_high/low` | same |
| Established hourly structural highs and lows | the level list's **turning levels**: the hourly swing rule `[levels] turning_candles_each_side` 3, `turning_min_move_pips` 20, `turning_move_within_candles` 6, 2-week look-back. Under P-1 a turning level qualifies **on its own**; under the strong-level rule it needed a lined-up strong level | same |
| Significant weekly support and resistance | the planner's weekly levels (`planner/zones.py weekly_levels`) from the last finished weekly candle: **weekly R1–R3, S1–S3** ("weekly R/S") and the **previous week's high and low**. The weekly pivot is left out, as the daily pivot is | `StructuralLevels.higher` |
| Established 4-hour structural highs and lows | the planner's 4-hour swings (`planner/structure.py swings`, `[planner] h4_swing_*`: 3 each side, 40 pips, within 6), made from finished hourly candles as the planner makes them (`four_hour_from_hourly`), confirmed (`known_utc`) by the decision time, kept for `h4_swing_lookback_weeks` (8) | `StructuralLevels.higher` |
| "At" a weekly or 4-hour level | the rejection watcher's own pierce rule for the level list (from the setup's side, through the level or within `near_level_within_pips` 3), applied to the setup's pierce candle (`RejectionWatcher.pierces`, the same rule as `_pierced`; equivalence tested) | `rejection/watch.py` |

**Round numbers.**
- On their own they never qualify.
- A round number coinciding with a qualifying level qualifies through that level, because that level is pierced too. Example: 14 Dec 12850 against weekly S1 12852.5.

**Design point for the owner (not a new number).** Whether *weekly* R1/S1 are "significant" is a definitional choice. Daily R1/S1 are excluded by the owner's rule. I included weekly R1/S1 because the planner's existing classification lists them as "weekly R/S", and the 14 Dec barrier the investigation discussed was weekly S1. This choice decides the 14 Dec 19:25 outcome (section 6, item 14-F; section 9, decision 1).

### P-2: ST-2 does not hold an emerging trend after a failed extension

**Behaviour before (production, ST on).**
- ST-2: in an emerging trend *or* a trend, the consolidation and ranging readings do not end it while the close holds beyond the last pullback's far end.

**Behaviour after (switch on, with ST on).**
- ST-2 holds only a **proved trend**.
- In an **emerging trend** the readings apply as without ST-2. The evidence notes once: "the consolidation reading applies although the last pullback's high … holds: the extension after it did not prove the trend (ANALYSER_SLOW_TREND_FAILED_EXTENSION)".

**How it distinguishes failed extension from healthy slow-trend persistence, using existing machinery only.**
- ST-2 records a pullback only when a new extreme follows a failed bounce (`states.py`, the `pull`/`pullback` tracking).
- On that same candle the analyser tests the **trend proof** (`proof`: failed bounce before, new extreme on the outer band, EMAs 7/13/21 stacked for 3 candles, close beyond them and the 100 EMA, band sloping or, with ST-1, persistence).
- If the proof passes, the state becomes **trend**: a healthy slow trend making progress. ST-2 keeps it through pauses, as approved.
- If the proof fails, the state stays **emerging**. The extension did not establish the trend: a failed extension. ST-2 no longer suppresses consolidation.
- This holds by construction. Every pullback an emerging trend carries sits behind an extension that failed the proof; otherwise the state would be trend. The tests confirm it.
- Healthy pullbacks inside a proved trend, and temporary pauses followed by continuation, are unchanged. A pause followed by a breakout still restarts the move (tested).

**Alternatives examined first, using existing evidence without new numbers; all rejected (on 8 and 14 Dec, analyser replay).**
- (A) "The counter-move since the latest extreme closed beyond the 21 EMA and the middle band" (the failed-bounce definition reversed). It ends ST-2's own 8 Dec slow trend at 18:15 instead of 21:55 and changes 14 Dec morning states. It is effectively "remove ST-2 whenever consolidation occurs", which the brief forbids.
- (B) "A confirmed opposite rejection since the latest extreme". Same damage as (A).
- (B-strong) The same, at strong levels only. It ends 8 Dec at 20:05 and does not change 14 Dec evening at all.
- Only the trend-proof criterion separated the two cases on the evidence.

**No new numerical parameter was needed for P-2.**
- It narrows ST-2 from "emerging trend or trend" to "trend". That is the approved P-2 ("ST-2 must not override genuine consolidation following a failed extension"), implemented with the proof as the failed-extension evidence.
- I record it as a confirmation point (section 9, decision 3) because it changes ST-2's approved scope wording.

**Exhaustion never becomes a reversal.** P-2 lets only the consolidation or ranging reading apply. No automatic closure: no trade-management code was touched.

### Files

| File | Change |
|---|---|
| `analyser/states.py` | P-1 branch in the consolidation block; P-2 test in `_pullback_holds`; `_start_emerging(level=)` (default unchanged); `_nearest`; docstring |
| `analyser/structural_levels.py` | new: qualifying levels (`in_level_list`, `StructuralLevels`) |
| `analyser/market_state.py` | `StateTracker` gives the machine its structural levels (read only when P-1 is on and a rejection is confirmed in consolidation) |
| `rejection/watch.py` | `RejectionWatcher.pierces` (the existing pierce rule, for outside levels; nothing else calls it) |
| `config/switches.py`, `.env.example`, `docs/SETTINGS.md`, `docs/ANALYSER.md` | two switches, off if left out, documented |
| `tests/technical/test_exhaustion_p1_p2_20261215.py` | 44 tests |
| `tests/functional/test_exhaustion_p1_p2_real_candles_20261215.py` | 12 tests on the stored candles (reference-day outcomes, including the failing ones, recorded as they are) |

Not touched:
- strategies;
- admission (`strategies/common.py`);
- Market Intelligence Phases 4–6;
- trade manager;
- safety rules;
- STP, LSR, Momentum;
- D-MI-1 and MN-1 code;
- settings values (`config/settings.toml` unchanged).

## 4. Test method

**Analyser replay.**
- The analyser's own start-up replay (`StateTracker.replay`) on the stored GBP/USD candles, for the reference days only.
- Production's 15 Dec switches (`.env` switch lines only, no credentials), with:
  - **off**: both new switches off;
  - **P-1**;
  - **P-2**;
  - **both**.
- Each trade's admission by the 5-minute state table (`ALLOWED_IN`) was read at the last finished candle before it opened.
- Information at each decision point only (the replay uses finished candles; weekly and 4-hour levels only once finished and confirmed).
- About 4 minutes per combination, run at lowest priority.

**Not re-run.**
- No profit replay and no totals.
- Market Intelligence admission was not re-run: the continuation strategies are independent of it (D-A), and neither switch touches it.

**Parity.** "Both off" equals production `5b5019e` exactly on all eight days (state changes and trade states identical). It also equals the switches being absent from the file (functional test a).

## 5. Independent and combined switch results (state changes vs production)

| Day | P-1 alone | P-2 alone | Both |
|---|---|---|---|
| 13 Nov | overnight only (01:20–01:35 cancel/breakout timing) | + 00:20 and 19:10 consolidation (emerging settled) | as P-2 + P-1 overnight |
| 18 Nov | none | + 02:25 consolidation (overnight) | as P-2 |
| 23 Nov | **04:50, 05:05 restarts refused** (round 13100 + daily R1) → up move recognised later (06:05 at hourly swing low) → no 09:00 possible reversal down; trend up until 10:00 → **10:57 state emerging up** | **no change** | as P-1 |
| 4 Dec | outside UK trading hours only: restarts at hourly swing levels (01:20, 04:10, 20:55) | none | as P-1, plus 21:40 consolidation |
| 7 Dec | 05:25 timing; 17:20 restart refused | + 19:45 consolidation | both |
| 8 Dec | 11:30 sequence changes (trend down 12:15 lost); **16:45 restart refused** (round 13000) → **trend up 17:20–21:55 lost**; more consolidation (31% of UK hours vs 15%) | **no change** | as P-1 |
| 14 Dec | overnight 03:40–04:25 only; **evening unchanged** (ST-2 holds the emerging trend, so no consolidation to restart from) | **19:15 consolidation**; then round-number restarts 19:25, 20:10, 20:45 (P-1 off) | **19:15 consolidation; 19:25 restart at weekly S1 12852.5; 20:00 consolidation; no restart at 20:10 or 20:45** |
| 15 Dec | 00:05 breakout timing | none | as P-1 |

**Information only, for decision 1 (not built).** With both on and *weekly R1/S1 left out*:
- 14 Dec stays in consolidation from 17:15 to 21:55 and **19:38 is refused**.
- The 17:25 restart (also qualifying only through weekly S1) is refused too, so the genuine fall to the 18:00 low reads as consolidation. No trade is affected (the 17:12 breakout opened before).
- 23 Nov 10:57 and 8 Dec are unchanged from "both" (still FAIL).

## 6. Acceptance results (target configuration: both on, with production's switches)

| Ref | Criterion | Result | Evidence |
|---|---|---|---|
| 13N-A | No continuation trade newly admitted | **PASS** | no trade's state changed |
| 13N-B | Consolidation recognition improves where appropriate | **UNVERIFIED** | one extra consolidation at 19:10; UK-hours share unchanged (19%). No material change, for better or worse |
| 13N-C | 10:28 entries unchanged or refused | **PASS** | unchanged (emerging down) |
| 18N-A | 07:30 ARB and trend-state entries before 16:00 unchanged | **PASS** | unchanged |
| 18N-B | Report 16:20 and 16:37 | **PASS (reported)** | unchanged: trend down at both; neither switch changes them |
| 18N-C | Healthy trend continuation preserved | **PASS** | no state change in UK hours |
| 23N-A | 10:21 level reversal admitted | **PASS** | emerging down (was trend down); level reversal allowed |
| 23N-B | 10:57 slow grind admitted | **FAIL** (P-1, both); PASS with P-2 alone | state emerging up (production trend down). Cause: P-1 refuses the 04:50/05:05 restarts at round 13100 + daily R1, as approved |
| 23N-C | 14:39 EMA pullback admitted | **PASS** | unchanged |
| 23N-D | 14:50 level reversal admitted | **PASS** | unchanged |
| 23N-E | 06:45 EMA buy refusal acceptable | **PASS** | unchanged (admitted, emerging up); acceptable either way |
| 4D-A | 07:40–09:29 states preserved | **PASS** | unchanged |
| 4D-B | No unsupported exhaustion recognition | **PASS** | every change is outside 07:00–20:30 UK (01:20, 04:10, 20:55 restarts at hourly swing levels; 21:40 consolidation) |
| 4D-C | No new trade-management behaviour | **PASS** | no management code touched |
| 78D-A | No new breakout or level reversal entries admitted | **PASS** | none |
| 78D-B | 8 Dec 11:06 LR refusal acceptable | **PASS** | unchanged (admitted) |
| 78D-C | Report 7 Dec 06:20 EMA pullback | **PASS (reported)** | unchanged (trend up, admitted) |
| 14D-A | 08:46, 08:47, 08:51, 11:21, 14:30 admitted | **PASS** | unchanged, all four combinations |
| 14D-B | Genuine afternoon downward continuation preserved | **PASS** | no change before 19:15 |
| 14D-C | 16:05 possible reversal cancelled, no reversal trade | **PASS** | unchanged (cancelled 17:00) |
| 14D-D | Consolidation after the 18:00 low recognised (ST on) | **PASS** | 19:15 (P-2) |
| 14D-E | By about 19:15 | **PASS** | 19:15 |
| 14D-F | Round-number restarts at 19:25, 19:45, 20:10, 20:45 prevented | **FAIL** (19:25); PASS (19:45, 20:10, 20:45) | 19:25 qualifies through weekly S1 12852.5 (12850 is 2.5 pips from it, within the watcher's 3-pip pierce rule) |
| 14D-G | 19:38 EMA pullback sell refused | **FAIL** | state emerging down after the 19:25 restart. Would PASS if weekly R1/S1 did not qualify (information, section 5) |
| 14D-H | No reversal from exhaustion | **PASS** | no possible reversal or opposite emerging trend after 18:00 |
| 15D-A | 00:48 slow grind admitted | **PASS** | trend down in all combinations |
| 15D-B | Momentum news restriction preserved | **PASS** | code untouched; MN-1 tests pass |
| 15D-C | LSR unchanged | **PASS** | tick strategies do not read the analyser; code untouched |
| ALL-A | No automatic closure on state changes | **PASS** | no management code touched |
| ALL-B | No reversal generated solely by exhaustion | **PASS** | P-2 only lets consolidation/ranging apply (tests). The 23 Nov 12:55 possible reversal under P-1 is the existing rule (30-pip move + level rejection) on a changed path, not exhaustion |
| ALL-C | No loss of approved strategy independence | **PASS** | `strategies/common.py` untouched |
| ALL-D | No change to unrelated functionality | **PASS** | both-off parity with production; targeted suite |
| ST-REG | Healthy slow trend preserved (8 Dec, ST-2's own case) | **PASS** P-2 alone; **FAIL** P-1 (and both) | trend up 17:20–21:55 lost when the 16:45 round-number restart is refused |
| LIVE | Live operation | **UNVERIFIED** | not deployed |

**P-2 alone:** every applicable item PASSES. On 14 Dec alone it still lets the round-number restarts happen, so 19:38 is admitted (14D-F/G need P-1 or decision 1).

## 7. Regression tests

| Run | Result |
|---|---|
| New technical tests (`test_exhaustion_p1_p2_20261215.py`) | **44 passed** |
| New functional tests on real candles (`test_exhaustion_p1_p2_real_candles_20261215.py`) | **12 passed** (records the failing acceptance outcomes as they are, so a later change is noticed) |
| Targeted technical set: analyser, market states, regime corrections, rejection, settings, settings documented, slow trend, structure watch, the new tests, Momentum news | **1,143 passed** |
| Full suite (`run_tests.sh`, lowest priority) | integrated full suite on 874f8d4 (15 Dec 20:13–21:57 UTC): **3 failed, 3998 passed, 6 skipped**. One failure is this patch's: `test_planner.py::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet`, because `analyser/structural_levels.py` (P-1 only) imports the planner's 4-hour swing code. The architecture rule says no trading part may use the planner. The other two failures (`test_the_trade_manager_still_never_names_stp`, `test_T49_the_analyser_never_sees_stp_levels`) come from PR-2's `trade_manager/manager.py` docstring. All three tests pass on production `5b5019e` (re-run separately); the first one fails in this worktree alone. **FAIL: not amended; owner decision required** |

**Covered by the new tests.**
- Restarts at qualifying levels (each daily type and hourly swing).
- Isolated round number, pivot, R1 and S1 (no restart, note).
- A round number lined up with S3 (through S3).
- Weekly and 4-hour levels via the pierce rule.
- Breakouts from consolidation.
- Ranging unchanged; opposite replacement unchanged; P2 precedence.
- Healthy slow trend (proved trend keeps ST-2, consolidation and ranging readings).
- Healthy emerging trend that proves.
- Temporary consolidation then continuation (breakout).
- Failed extension then consolidation (with note, no reversal).
- P-1 with P-2 together.
- Switches off if left out; `.env.example`.
- Pierce-rule equivalence.

## 8. Adverse effects on previously profitable continuation opportunities

| Effect | Switch | Detail |
|---|---|---|
| 23 Nov 10:57 slow grind sell (+20) would be refused | P-1 | Early restarts at daily R1 / round 13100 refused → up move and its reversal recognised later |
| 8 Dec slow trend up 17:20–21:55 (ST-2's design case; the 18:00 and 19:15 slow grind ideas it was built for) not recognised | P-1 | The 16:45 restart at round 13000 refused |
| 14 Dec 17:25–18:00 fall read as consolidation | P-1 *only if* weekly R1/S1 are excluded (information) | No trade affected on the day |
| None found | P-2 | No trade's entry state changes on any reference day |

## 9. Outstanding decisions, defects and tests

**Decisions for the owner.**
1. **Weekly R1/S1.** Are they "significant weekly support and resistance" for P-1?
   - Built: yes (the planner's "weekly R/S").
   - If no: 14 Dec 19:25 is not a restart and 19:38 is refused, but the 17:25–18:00 fall also reads as consolidation.
   - This is a definition, not a number.
2. **P-1's trade-off.** As approved, P-1 also refuses restarts at daily R1 and round numbers that began real moves (23 Nov 04:50/05:05; 8 Dec 16:45), and costs the 23 Nov 10:57 trend state and the 8 Dec slow trend. Options:
   - (a) keep P-1 off and activate P-2 alone (**recommended**: P-2 passes and changes no entry);
   - (b) accept P-1's trade-off;
   - (c) commission a narrower P-1 design. Any narrowing (for example, only consolidation that follows a P-2 failed extension) is a new design decision and is not built.
3. **P-2's scope wording.** Confirm that ST-2 now holds only proved trends when P-2 is on. This is the existing trend proof used as the failed-extension evidence; no number.

**Defects.** None found in existing code.

**Tests.**
- Full suite: FAILED on 874f8d4: 3 of 4007 (1 from P-1's `structural_levels.py`, 2 from PR-2); targeted enabled-configuration tests all passed.
- Live operation of either switch: UNVERIFIED (not deployed).

**Not done (out of scope):** P-3, ladder, watching state, break-even, automatic closes, R3/S3, DX-04, S-A..S-E, Phases 4–6, STP/LSR/Momentum, safety rules, new indicators.

## 9a. Owner's follow-up (15 Dec): why P-1 fails

P-1 was **not amended**. This section is analysis only.

**Root cause: sufficiency, not selection.** The underlying problem is the assumption that a confirmed rejection at a qualifying level is enough to end consolidation. The choice of levels is not the problem. The level type of a rejection did not separate genuine new moves from noise inside a consolidation in any of the three failures:

| Failure | Consolidation came from | Rejection | Level type | What followed |
|---|---|---|---|---|
| 23 Nov 04:50 / 05:05 (→ 10:57 state) | a proved trend up "ran out of steam" (04:40): a pause | buy, same direction as the paused trend | round 13100 + daily R1: **not qualifying** | a genuine move up to R3 (13142.1 at 08:40) |
| 8 Dec 16:45 (→ slow trend lost) | an emerging trend down cancelled (15:55) | buy | round 13000: **not qualifying** | genuine slow trend up (ST-2's own case) |
| 14 Dec 19:25 (→ 19:38 admitted) | P-2's failed extension (19:15), after the 18:00 low | sell, the exhausted direction | round 12850 + weekly S1 12852.5: **qualifying** | no new low; consolidation resumed 20:00; no move until the next morning |

- Two genuine moves began at non-qualifying levels, and one non-move came at a qualifying level.
- On 14 Dec morning, genuine restarts came from S3 (10:30, 10:55; the 11:21 +30 followed).
- Changing the list moves the failures rather than removing them. With weekly R1/S1 left out, 19:25 is refused, but so is the genuine 17:25 fall; 23 Nov and 8 Dec are unchanged.
- **A level says where a rejection happened, not whether a directional move has begun.**

**A rejection within consolidation vs a new directional move.**
- A consolidation is price turning at the edges of a narrow, flat box. A confirmed rejection at the box's edge is consistent with both outcomes when it happens.
- On 14 Dec, 19:25 closed at 12847.3, inside the bands (lower band about 12841.8), and above the failed extreme 12839.6.
- Evidence that a new move is developing is follow-through. Existing machinery provides it:

| Existing machinery | What it shows | Limit |
|---|---|---|
| Consolidation breakout (a close beyond a Bollinger band; `states.py`) | price left the box | later than a rejection. Used alone (P2, MI-15), it costs trend winners (14 Dec morning, 23 Nov) |
| Breakout cancel (2 closes back inside the bands) and level-rejection cancel (2 closes back beyond the level) | false restarts are withdrawn | only after trades may have been admitted (14 Dec 19:25 → 20:00) |
| Extreme tracking (`extreme`, kept through P-2's failed extension) | a restart in the exhausted direction has, or has not, gone beyond the failed extreme | not kept today once the state leaves the trend: a design point |
| Consolidation provenance: P-2's failed-extension note | which consolidations are post-exhaustion (14 Dec 19:15) and which are pauses or cancels (23 Nov 04:40, 8 Dec 15:55) | only exists with P-2 on |
| Trend proof (failed bounce, then a new extreme on the band, EMAs stacked) | a proved move | lags; it does not end consolidation by itself |
| Hourly layer: breakout / FALSE BREAKOUT, stall → RANGING, "consolidation began" (Market Context) | hourly confirmation (14 Dec: hourly consolidation 19:15, stall 20:00) | linking it into the 5-minute analyser is a new design decision (continuation strategies are independent, D-A) |
| Rejection-watcher trigger | the rejection followed through by a trigger price | does not separate the cases (19:30 triggered) |

**A possible narrower direction (not built, not proposed for approval yet).** The owner's sequence is exhaustion, then consolidation, then the next opportunity. Existing machinery could express it as follows:
- apply the restriction only to a consolidation that follows a P-2 failed extension;
- within it, a restart in the exhausted direction needs evidence of progress: a band breakout, or a close beyond the failed extreme;
- a restart the other way keeps the existing reversal rules.

On that reading, 23 Nov and 8 Dec fall outside the rule (pauses and cancels, not failed extensions), and 14 Dec 19:25 would wait. **These three cases suggested this direction, so it is exposed to the same over-fitting the owner warned against.** It would need its own design approval and validation on days other than the reference days. Its effects are **UNVERIFIED**.

**P-2 independently** (see the update below and `exhaustion_post_exhaustion_consolidation_design_20261215.md` section 6).
- P-2 does not depend on P-1: with P-1 off, the code path is production's plus P-2 (parity shown).
- It passes every applicable acceptance item and changes no entry state on the reference days.
- It can be deployed on its own, with `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` off, **once the full regression suite has passed** and with the owner's authorisation.
- Without P-1, the 14 Dec round-number restarts (19:25, 20:10, 20:45) still happen, so 19:38 is still admitted. P-2 alone gives the consolidation readings at 19:15, 20:00 and 20:30, not the refusal.
- Live operation: UNVERIFIED until deployed.

**Update (owner, 15 Dec, after this analysis).**
- P-1 is retained **OFF**: it failed functional acceptance and is not approved for activation. The level list is agreed not to be the underlying problem.
- The narrower alternative (post-exhaustion consolidation) was investigated in `exhaustion_post_exhaustion_consolidation_design_20261215.md`.
- That investigation compared P-2 with production across **all 7 recorded weeks**. P-2 re-admits two opposite-direction breakout sells (10 Nov 09:10, −6.0; 10 Dec 11:25, −12.0) that today's ST-2 refuses, and refuses none.
- The statement "P-2 changes no entry state" therefore holds for the eight reference days only.
- Recommendation: decide P-2 together with the PEC design.

## 10. Required deployment configuration (if and when authorised)

- **Superseded (owner, 15 Dec):** P-2 is held for a combined deployment decision with PEC (`exhaustion_pec_implementation_20261215.md`). The original recommendation was P-2 only:
  - Code: commit (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree)) (fast-forward from `5b5019e`).
  - `.env`: add `ANALYSER_SLOW_TREND_FAILED_EXTENSION=on`.
  - Keep `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` absent or `off`. All other lines unchanged (`ANALYSER_SLOW_TREND=on` is required for P-2 to matter).
- **P-1:** not until decisions 1 and 2. Then `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART=on`.
- With both switches off, the new code behaves exactly as `5b5019e` (parity shown), so the code can be deployed with the switches off.

## 11. Deployment and rollback instructions (for the owner's authorisation; not done)

**Deploy.**
1. In `/opt/autobot`: tag `pre-deploy-exhaustion-p2-<date>` at `5b5019e`; check out the commit once one exists (none yet).
2. Back up `.env` (`.env.bak-<date>-pre-exhaustion-p2`). Append `ANALYSER_SLOW_TREND_FAILED_EXTENSION=on` (and the P-1 line only if decided).
3. Owner restarts: `sudo systemctl restart autobot-prices.service`.
4. Verify:
   - the service is active with 0 errors;
   - the start-up log shows the switch read;
   - positions are reconciled;
   - `data/analyser/GBPUSD/state_changes.jsonl` continues;
   - the first "ANALYSER_SLOW_TREND_FAILED_EXTENSION" evidence note appears in `current.json` when an emerging trend with a pullback meets the consolidation reading.
5. Note: the analyser's start-up replay recomputes the week with the new rule. Changes it makes before the restart go to `replay_differences_<date>.jsonl`, not the journal (existing behaviour).

**Rollback.** Remove the switch line (or set it `off`) and restart. Rule fully off: identical to `5b5019e`. Or `git checkout pre-deploy-exhaustion-p2-<date>`, restore the `.env` backup, and restart.

## 12. Links

- Branch: https://github.com/JohnCarrington/AutoBot/tree/analyser-exhaustion-p1-p2-20261215 (commit (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree))).
- This report: https://github.com/JohnCarrington/autobot_reports/blob/main/exhaustion_p1_p2_implementation_20261215.md
- Investigation: https://github.com/JohnCarrington/autobot_reports/blob/main/exhaustion_continuation_reversal_investigation_20261215.md
