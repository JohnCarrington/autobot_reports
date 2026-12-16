# Research programme: when do DeMark, AB=CD, TDST and Fibonacci projections carry exploitable information?

**Status:** methodology and execution plan for the owner's review. **Nothing has been run yet.** The rules are frozen in this document and in the protocol commits listed in section 10.

**Date:** 15 December 2026. **Scope:** standalone research. No AutoBot change, no production functionality, no deployment.

**Instrument:** GBP/USD. **Prices:** in bot units (12925 = 1.2925); 1 pip = 1.0.

## 0. Starting point: what is already known, and what is new here

Earlier studies tested these techniques **unconditionally**, pooled over all market states.
- **4 Dec, TD Sequential exhaustion (`td_sequential_exhaustion_20261204`).** Setup 9 and countdown 13 on 15m/1h/4h behaved like ordinary bars at a matched pullback. Price ran on about 26–30 pips, as it did after random bars. The only notable row, a 4h 13 fade, was one of 84 tested and therefore not significant.
- **5 Dec, DeMark methodology (`demark_methodology_20261205`, frozen 1dc1fb0).**
  - Remaining travel is the same at stages 9, 11 and 13, and the same as matched controls.
  - Multi-timeframe maturity, REI and DeMarker divergence, and TD Risk Levels show no difference from controls.
  - The Range Projection is no better than the classic pivot.
- **5 Dec, structural projection.** The turn rate at projected levels (pivots, Camarilla, equal-leg day, equal-leg zigzag) was about 25%, against about 27% at offset levels.
- **5 Dec, trend-termination methodology (Elliott/Fib/ABCD zone).**
  - 16.4% of moves ended in the zone, against 17.8% for a shuffled zone.
  - Blind validation: median error 25–28 pips, against a 12-pip baseline.
- **6 Dec, termination model.** Fib, levels and DeMark counts added nothing out of sample. A **reversal-extent model** beat fixed Fibonacci retracements at the 1h and 4h swing scales.
- **15 Dec, reference forecast.** The 15 Dec fit (H4 setup 9, AB=CD, H1 TDST) reproduced 0 of 9 earlier levels (`reference_forecast_validation_20261215.md`).

**What is new in this programme:**
1. Every technique is measured **inside market conditions**: the analyser regime, volatility, session, structural location and higher-timeframe context. A technique that is null overall may still carry information in one condition, and the brief asks for those conditions to be identified.
2. **Combinations with AutoBot's own readings:** MACD divergence, Bollinger rejection, planner zones, failed breakouts and multi-timeframe counts.
3. Projections are tested as **destinations** (does the corrective move reach the level?) as well as turning points.
4. **TDST is tested as a level in its own right.** Earlier work did not test it on its own.
5. Trading quantification after costs, **only** for findings that survive validation.

**Prior evidence sets the bar.** Unconditional tests are repeated only as the reference row for each condition. A conditional finding must beat both its matched control and that unconditional row.

## 1. Data

### Candles
- 5-minute GBPUSD candles, January 2024 to 11 Dec 2026:
  - the STP validation store to 17 Nov 2026;
  - the production store after that.
- Higher timeframes are built causally from the 5-minute candles. A bar is known only at its close.
- Timeframes: **M5, M15, M30, H1 and H4**. H4 is UTC-aligned (00/04/…), as on the bot's own 4-hour chart. The 22:00-UTC alignment is a robustness check only, never a selection.

### Price basis
- **Bid (sell)**, the bot's chart price (`[chart] price`). The analyser, planner, MACD and Bollinger readings all use it, so every reading shares one basis.
- Mid is a robustness check only.

### Data caveat
- The 2024 to Feb 2026 candles are vendor prices, close to the broker's but not identical (memory note `ig161-history-is-vendor-not-ig`).
- From 23 Mar 2026 the prices are the broker's own.
- Results are reported by period, so any difference between the sources is visible.

### Costs
- The broker's **half-hour spread table** (`data/research/ig_spread/GBPUSD_spread_by_half_hour.csv`).
- Plus the **measured news-window spread and slippage** (`research/ticks.NewsCost`), the same conventions as the tick replay harness.
- No other slippage is invented.

### Excluded
- 14–15 Dec 2026, used for the reference-forecast identification. Also any day whose data has a recorded gap (`gaps.csv`).

## 2. Periods (stage 8)

| Period | Dates | Use |
|---|---|---|
| **Development (D)** | 1 Jan 2024 – 30 Jun 2025 | Explore, define conditions, write the frozen hypothesis list |
| **Validation (V)** | 1 Jul 2025 – 31 Dec 2025 | One run of the frozen hypotheses only |
| **Holdout (H)** | 1 Jan 2026 – 11 Dec 2026 | One run, only for hypotheses that pass V |
| **Prospective (P)** | from approval onward | Optional forward observation of survivors (owner's decision; see section 9) |

- **Contamination disclosure.** All three historical periods were used, unconditionally, by the 4–6 Dec studies. Their **conditional** structure has not been examined, so V and H are fresh for the hypotheses tested here, but not fully blind. P is the only truly unseen data.
- **Gate rule.** A hypothesis reaches V only if it is on the frozen list (section 7) at the D→V commit, and reaches H only if it passes V. Nothing is re-specified after V or H. Failures are reported in full.

## 3. Stage 1: validating the calculation methodology

### Reference implementation
- `td.py` from the 5 Dec study, with the conventions fixed in its METHOD.md, Perl 2008 primary:
  - Setup 9: four-bar close comparison after a price flip.
  - Perfection: the low of bar 8 or 9 at or below the lows of bars 6 and 7, with deferred perfection.
  - Countdown 13: close at or below the low two bars earlier; bar 13 must also trade at or below bar 8's close; the 13 is deferred otherwise.
  - Cancellation: a true low above TDST, or an opposite setup 9.
  - Recycle: the Perl 2008 rule.
  - Risk level: the extreme true low minus its true range.
  - TDST: the setup's true high for a buy setup, its true low for a sell setup.
- The DA recycle rule and Combo stay as secondary variants, as approved on 5 Dec.

### Checks (all light, run during the day)
1. **Independent second implementation.** It will be written from the rule text in METHOD.md, without reading `td.py`. A separate agent will be briefed with the rules only.
   - Run event for event on all five timeframes for 2026.
   - **Pass criterion:** identical events, or every disagreement explained by a named convention.
2. **Hand-worked reference cases**, each with a full bar table:
   - the 15 Dec H4 buy setup 9 (reconstructed and checked bar by bar on 15 Dec);
   - one sell setup, one deferred 13, one cancellation, one recycle and one deferred perfection, chosen from 2025 by an automatic search for each event type, not by result.
3. **Causality test.** The state at bar *i* must be identical whether the series ends at *i* or continues. Checked on 1,000 random cut points per timeframe.
4. **Alignment and price-basis sensitivity.** Event counts and timing under UTC vs 22:00-UTC H4, and bid vs mid. Reported, not chosen.

### Swing identification for AB=CD and Fibonacci (stage 5 input)
- **No new zigzag thresholds.** Swings come from definitions AutoBot already uses:
  - **S1, planner swings:** the H4 and H1 swings found by `planner/structure.py`, the swings STP builds its zones from.
  - **S2, ATR-scaled fractal swings:** a reversal of k × ATR14 on the same timeframe, with k ∈ {1.5}, the termination scale frozen in the 5 Dec PROTOCOL. It is used for M5–H1, where the planner has no swings.
- A swing is usable only after the bar where it is **confirmed**, never at the extreme itself.
- The 15 Dec ad hoc rule (40-pip zigzag, 5-day A window) is **not** used. It was fitted to one case.

## 4. Stages 2 and 3: price behaviour after DeMark signals, against matched controls

### Events
On each timeframe, both directions:
- **E1:** setup 9, split into perfected and unperfected.
- **E2:** Sequential 13.
- **E3:** TDST test. Price returns to the TDST of the active setup: hold vs close through.
- **E4:** a risk-level break after a 9 or 13.
- **E5:** a multi-timeframe stack: the same-direction 9 or 13 on two or more timeframes within one bar of the higher timeframe.

### Outcomes
- All measured from the signal bar's close and scaled by **ATR14 of that timeframe**, so no pip thresholds are needed.
- The horizons are fixed **before looking: 3, 6 and 12 bars** of the signal's timeframe.
- Measures:
  1. Maximum favourable and adverse excursion (MFE/MAE) in the "turn" direction.
  2. **First touch:** whether +1 ATR (the turn) or −1 ATR (continuation) is hit first.
  3. Close-to-close return at each horizon.
  4. Remaining travel to termination: the 1.5 × ATR reversal, as in the 5 Dec PROTOCOL, so the results can be compared.

### Controls (stage 3)
- Every event is matched to non-signal bars on the same timeframe, with:
  - the same prior-move direction;
  - the same extension tercile (the prior move in ATR, cut-points from D);
  - the same condition cell (section 5);
  - the same session block.
- **Up to 5 controls per event**, drawn without replacement. The draw has a fixed seed, recorded.
- **Result:** the difference between event and controls, with a **day-block bootstrap 95% interval**.
- **Multiple testing:** a Benjamini–Hochberg false-discovery rate of 10% across every cell examined in D.
  - The number of cells is reported.
  - A cell is only *interesting* if it passes FDR **and** n ≥ 30 events in D. The n of 30 is a normal-approximation floor, not a tuned value.

## 5. Market conditions (the axis the brief asks for)

All conditions are computed causally at the signal time, from existing AutoBot definitions where they exist.

| Code | Condition | Source / definition |
|---|---|---|
| C1 | **Analyser regime and state**: trend, emerging, ranging, consolidation, with direction | `analyser` StateTracker replayed over history under the production switches. About 10 s per week, so roughly 25 min for the full history; weekend run |
| C2 | Hourly direction against the higher timeframe: signal with or against the H4 100 EMA slope | analyser indicators (EMA 100) |
| C3 | Volatility: ATR14 relative to its 100-bar median, in terciles | cut-points from D |
| C4 | Session: Asia, London, overlap, New York, late | the bot's session definitions (`strategies/sessions.py`) |
| C5 | Stretch: distance from the FX-day open in daily ATR, in terciles | cut-points from D |
| C6 | Structural location: inside, near or away from a **planner zone**; zone class Major/minor | `planner/zones.py` level map and zones, rebuilt at each H1 close from candles only (STP history replay; weekend run) |
| C7 | News: within the window of a high-impact release | `data/research/news` calendar, existing window definition |

- Conditions are crossed **at most two at a time**, to keep cells adequately populated. The full list of cells is fixed before D is analysed.

## 6. Stages 4–6: combinations, projections and confluence

### Stage 4: combinations with AutoBot readings
Each is defined exactly as the production code defines it:
- **MACD divergence:** analyser MACD (fast/slow/signal from settings), with the planner's momentum divergence: the MACD line at the new extreme against the previous swing extreme (`planner/assess.py`, the EXHAUSTION reading).
- **Bollinger rejection:** the band-rejection condition of `strategies/bollinger_bounce` (and `bollinger_bounce_5m` on M5), with production settings.
- **Structural support or resistance:** the signal occurs inside or at a planner zone (C6).
- **Failed extension:** the planner's FAILED_BREAKOUT, a close or wick through a zone or boundary, then a close back inside within `planner.failed_breakout_within_candles`.
- **Multi-timeframe exhaustion:** E5.

**Comparison per combination:**
- (a) the AutoBot reading **alone**;
- (b) the DeMark event alone;
- (c) both together.

The question is whether (c) adds information to (a). AutoBot already has (a), so (c) must beat (a), not merely the unconditional baseline.

### Stage 5: AB=CD and Fibonacci as turning points and destinations

**Projections** are formed only from confirmed swings (section 3). The ratios are the standard set, fixed in advance and never tuned:
- AB=CD with CD = 1.0 × AB, and 1.272 / 1.618 × AB;
- Fibonacci retracements 0.382 / 0.5 / 0.618 / 0.786 of the last completed swing;
- extensions 1.272 / 1.618.

**Turning-point test:**
- When price first reaches the level, measure the reaction (first touch of +1 ATR back vs −1 ATR through).
- Compare with **placebo levels**: the same swing with the ratio drawn uniformly between 0.3 and 1.8, the same distance distribution.

**Destination test:**
- After a corrective leg starts (point C confirmed), measure the probability that price reaches each projected level before the swing is invalidated (beyond A, or beyond C for a retracement).
- Compare with the same placebo ratios.
- Compare with the **reversal-extent model** from 6 Dec, the best existing destination estimate. This is the benchmark to beat.

All of this is split by the condition cells.

### Stage 6: confluence
- A projected level counts as **confluent** if it falls within the planner's own zone width (`zone_width(settings, adr)`) of a planner zone at the time.
- Turn and destination outcomes are compared for:
  - confluent vs non-confluent projections;
  - against a placebo-ratio level confluent with the same zone.

  The second comparison separates "the zone works" from "the projection adds to the zone".

## 7. What goes forward from development

- **Written down at the D→V commit:** one line per hypothesis, giving the technique, the condition cell, the direction of the effect and the measure.
- **Pass at V:**
  - the same sign as in D;
  - the bootstrap 95% interval of the event-minus-control difference excludes 0;
  - and, for stages 4 and 6, (c) beats (a), or confluent beats placebo-confluent.
- **Pass at H:** the same, unchanged.
- **Every listed hypothesis is reported**, pass or fail, in a table.

## 8. Stage 7: trading quantification (survivors only)

This stage runs only for hypotheses that pass V. Its results are reported for V and H separately. Rule templates are fixed now, before any results; none is searched or optimised.

| Item | Template |
|---|---|
| Entry | (i) the next bar's open after the signal; or (ii) a limit at the projected level, for stages 5 and 6. Fill on the ask for buys and the bid for sells |
| Stop | A structural stop: the DeMark risk level, or the far edge of the planner zone, or swing A for AB=CD. Never a fixed pip amount |
| Target | TDST, the next planner zone, or the projected destination, whichever the hypothesis names. Plus a 1R and 2R reading for comparison |
| Time stop | The hypothesis horizon (12 bars of the signal's timeframe) |
| Costs | The half-hour spread table, plus news-window spread and slippage (section 1) |

**Reported per template:**
- frequency per month and per condition;
- fill rate and entry accuracy: the distance from the fill to the eventual extreme;
- MFE and MAE distributions;
- achievable pips (the median MFE before the stop);
- expectancy after costs, with a bootstrap interval;
- maximum drawdown;
- results by year and by price source.

**Interpretation.**
- These are **research estimates, not a strategy**.
- The owner's standing rule stands: the live demo is the judge of trading ideas. Any survivor would go to observation or a separate build proposal, never straight to trading.

## 9. Stage 9: how survivors could supplement the analyser and STP

Survivors would be recommended against the existing split of responsibilities, with no duplication.
- **Market Analyser** owns *state* (regime, direction, maturity). A surviving DeMark or exhaustion signal would be proposed, if anywhere, as a **maturity or exhaustion attribute** of the analyser state, only in the conditions where it was shown to work.
- **Structural Trade Planner** owns *levels, zones and destinations*. A surviving projection would be proposed as a **level family in the planner's level map**, so it contributes through the existing zone machinery, or as a destination estimate alongside the reversal-extent result. It would never be a separate signal path.
- **Prospective observation.** For each survivor, add a read-only output to the existing termination recorder (cron, hourly) before any build. **This is the owner's decision.**

## 10. Execution plan and computing

### Host limits
- 2 CPUs, 3.9 GB RAM, shared with the live price service.
- On 1 Dec, replays starved production (`replays-starve-production`). The rules below follow from that.

### Tonight (15/16 Dec)
- **Nothing from this programme runs.**
- Booked: AN-5 at 20:31 UTC, IDEA-1 at 20:35, then the STP coordinator chain (integrated suite to 04:15, STP replays to 05:55). Those sessions asked for no other research load.

### During trading hours
Only light work:
- code;
- stage 1 checks on single periods (< 2 min, < 300 MB);
- reading.

### Heavy runs
- **What counts as heavy:** precomputing DeMark states across timeframes and years; the analyser state replay (C1); the planner zone history (C6); the stage 2–6 tables.
- **When:** in the **weekend window, Fri 18 Dec 22:15 – Sun 20 Dec 20:00 UTC**, or in a weeknight slot only after checking that no other session has booked it (session memory and `ListAgents`).
- **Guards for every heavy run:**
  - `systemd-run --user --scope -p MemoryMax=1200M`, nice 19, ionice idle;
  - a pre-check of `free -m` (≥ 1.5 GB available) and that no pytest or replay is running;
  - one job at a time;
  - abort if the price service's last candle falls behind by more than one candle.
- **Where:** the research venv `~/venvs/research-numpy`. Outputs go to `~/research/projection_techniques_20261215/`, never under `/opt/autobot`.

### Schedule

| When (UTC) | Work | Load | Output |
|---|---|---|---|
| 15 Dec | This methodology | none | published to autobot_reports |
| 16–18 Dec, daytime | Stage 1: second implementation, reference cases, causality and sensitivity checks; build the precompute scripts and test them on one week | light | `STAGE1_VALIDATION.md` |
| 18 Dec 22:15 – 20 Dec | Precompute: DeMark events on 5 timeframes, analyser states, planner zones, swings, MACD/BB/failed-breakout flags (D, V, H data stored, **only D read**) | heavy, weekend | event tables |
| 19–20 Dec | Development analysis, stages 2–6 on D; frozen hypothesis list committed | moderate, weekend | `DEVELOPMENT.md` + `HYPOTHESES.md` (commit) |
| 21 Dec | Owner review of the D findings and the frozen list | none | |
| Next free weekend or approved night | V run (one), then H run (one) for V passes; stage 7 for survivors | moderate | `VALIDATION.md`, `TRADING.md` |
| After that | Stage 9 recommendations and the observation proposal | none | `RECOMMENDATIONS.md` |

All documents are pushed to autobot_reports (flat files), with protocol commits recorded so that the order (frozen before run) can be verified.

## 11. Decisions requested from the owner before stage 2

1. **Periods.** Approve D 2024 – Jun 2025, V Jul–Dec 2025 and H 2026, with the contamination note.
2. **Condition C1 needs a historical replay of the analyser** under the production switches: analyser only, about 25 min, weekend. **C6 needs the planner zone history,** rebuilt from candles at each H1 close: longer, weekend. Approve both, or drop C6 and use only the planner's swing levels.
3. **Price basis:** bid primary, mid as robustness.
4. **Scope of stage 7:** survivors only, templates as in section 8.
5. **Prospective observation:** whether survivors may later be added to the existing recorder (a decision for later, not now).

Stage 1 needs no decision and can start on 16 Dec during the day.

**Decision record.** Decisions 1–5 above: **approved by the owner on 15 Dec 2026** (confirmed by the owner about 21:20 UTC 15 Dec). Stage 1 amendments **A1–A3** (`projection_techniques_stage1_validation_20261215.md` §6): **approved explicitly by the owner on the evening of 15 Dec 2026** (recorded 16 Dec on the owner's instruction: "A1–A3 were explicitly approved yesterday evening… Do not reopen these decisions"). Stage 2 proceeds under §11 plus A1–A3; none of these decisions is to be reopened.
