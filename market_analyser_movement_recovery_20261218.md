# Market Analyser architectural recovery: movement model validation and strategy recovery roadmap

Friday 18 December 2026. Prepared by Claude (research only).

**Scope of this work:**
- No production code, configuration, stake or service was changed.
- No profit figure was calculated.
- No strategy change was made.

**Where the work lives:**
- Research worktree: `research/movement-recovery-20261218`, made from the live commit `efc7754`.
- Foundation package: `AutoBot_Movement_Foundation_v1_20261218.zip`, sha256 `b9639620…`, from the branch
  `transfer-movement-foundation-20261218` at `5568458`.

## 1. Conclusion

1. **The proposed three-timeframe model (C) did not show better directional recognition than either the original
   NMS method (A) or the current Market Analyser (B).** This held at the 5-minute, hourly and 4-hour scales, in the
   7–18 December diagnosis and in the 16–27 November holdout. The pass criteria were frozen before the results
   existed (`PREREGISTRATION.md`, sha256 `5f4e48ab…`). No comparison passed.
2. **The architecture passed.** These properties all hold, and are tested:
   - the three timeframe readings are independent, and they can legitimately disagree;
   - a quote never flips a direction (the readings were identical with and without real ticks);
   - every reference carries the time it became knowable;
   - nothing is seen ahead of time (checked by truncating the window);
   - a re-run gives identical readings;
   - gaps and weekends are handled;
   - nothing is connected to admission or trading.
3. **Why C does not recognise movements better** (section 6):
   - At 4H and 1H, C's direction is, by design, the existing provider's swing sequence. It adds no new directional
     evidence.
   - It also keeps its last established movement while the structure is mixed. So it spends more time against the
     move and recognises fewer movements than B.
   - At 5M, C's direction is the original strict 3-bar swing shape without NMS's 3-close break. It is no faster than
     A, and it is against the move about half the time.
4. **What C does add is a reliable set of observations, but they come late.** The first close beyond a protected
   swing level was observed after the reference movement had already turned in **37 of 37** cases at 5M (14–18
   December). It came a median **25 minutes** and about **10 pips** after the turn. With real broker ticks, the same
   first observation came about 5 minutes earlier (20 minutes after the turn), with the same reliability.

   These are **earlier observations, not earlier reliable direction**. With ticks, a quote crossing a level
   repeatedly produced, on average, 24 breach and reclaim events per level. Without a confirmation rule they are
   noise.
5. Following the brief, **no filter, threshold or gate was added** to rescue C. The model as delivered does what it
   says (it describes) but not what the acceptance asked (better recognition).

   The value worth keeping is its **descriptive record**: per timeframe, the origin, extreme, retracement, protected
   level, breach and reclaim facts, and range position, each with the time it became knowable. That is the shared
   observation layer the strategies can read without it acting as an authority (section 8).

## 2. What was done

| Step | Result |
|---|---|
| Zip verified and read in full (README, `movement.py`, tests, specimen) | Pure standard-library code, with no network, file or service access |
| The foundation's 26 tests | **26 / 26 pass**. The 25 September specimen reproduces exactly: wick 07:55, close beyond 08:00, against the logged NMS flip at 08:10 |
| Audit of the existing machinery (part 1) | Section 3 |
| Adapters from the foundation to AutoBot's real providers (`adapters.py`) | 4H, 1H and 5M feeds, set out in section 3 |
| Adapter tests (`test_adapters.py`, as README section 5A asks) | **10 / 10 pass**, before and after the full run |
| Pre-registration (holdout window and pass criteria) | Frozen before any full result existed. **You have not yet agreed the criteria** |
| Runs (`run_all.sh`), after the 22:00 UTC Friday close | Diagnosis 7–18 Dec (bar-only); 14–18 Dec with broker ticks; holdout 16–27 Nov (bar-only). The whole run took 3 minutes |

The three adapter feeds, unchanged in their source code:
- **4H:** the planner's `dominant_structure`, worked out at every 4-hour close. Its confirmed break is the
  invalidation event.
- **1H:** the Market Context hourly layer (`HourlyView` and `HourlyClassifier`, with H-2 and H-3). The classifier's
  "developing reversal" is the invalidation event. Its range box, and the box a breakout came from, are the
  boundaries.
- **5M:** the foundation's strict 3/3 shape.

The ten adapter tests check:
- 4H parity with the planner, and 1H parity with the hourly layer;
- no look-ahead in any method;
- a restart gives identical readings;
- ticks change C's observations, never its structural readings;
- at a shared close, structure is applied in the order 5M → 1H → 4H;
- gaps are detected;
- the weekend is crossed with no endless loop (HT-02);
- the foundation module is unchanged;
- production `.env` is unchanged.

**Methods compared, on identical price records (broker bid, 5-minute candles from the candle store):**
- **A, the original NMS.** Rebuilt from the recorded specification; the original code is not on this host.
  - 60-bar buffer, swings confirmed by 3 bars each side, higher highs and higher lows → up (the mirror → down).
  - Direction also changes on 3 closes 2 pips beyond the last swing.
  - Assumptions A1–A5 are in `nms_original.py`.
  - The 9 December port (`85ccf8e`) is shown as A'.
- **B, the current analyser:**
  - 5M: the `analyser/states.py` state machine, replayed week by week by its own tracker. A direction counts
    in emerging trend, trend and possible reversal.
  - 1H: the hourly layer's direction.
  - 4H: `assess.direction` (BULLISH / BEARISH; TRANSITIONAL and NEUTRAL count as none).
- **C:** the foundation, unmodified. Its direction is its last established movement, unless that movement has been
  invalidated.
- **C5b:** C at 5M plus the original NMS break (3 closes, 2 pips) as the invalidation event. This is an existing
  rule, labelled separately.

**Reference movements.** These were found afterwards, purely for comparison; no method ever sees them.
- **4H:** the 4-hour swing rule (3 each side, 40 pips).
- **1H:** the agreed hourly benchmark (3 each side, 20 pips).
- **5M:** the projection zigzag (1.5 × ATR14). No 5-minute swing setting exists, so this was the only existing
  5-minute rule. Its legs are small (median about 9 pips), so 5M is also reported for legs of 20 pips or more.
- A movement begins at the end of the 5-minute bar that holds its origin extreme.
- Durations count market time only.

## 3. Existing machinery (part 1)

| Capability | Existing implementation | Used how |
|---|---|---|
| Confirmed swings | `levels/rules.turning_levels` → `planner/structure.swings`: 1h 3/20/6, 4h 3/40/6, 1d 3/110/6. **There is no 5-minute setting** | Reused as is |
| 4H structure, break and sweep | `dominant_structure`. Break = 1 close at least 3 pips beyond. Wick-only sweeps are resolved by later closes | Reused as is, as C's 4H source |
| 4H direction | `assess.direction` | Comparator B4 |
| 4H condition | `assess.condition`, which reads MACD, RSI and Bollinger | Not used: it is indicator-based |
| 1H structure state machine | `structure_watch/classify.Classifier` and `analyser/context_hourly.HourlyClassifier`: established trend, correction, developing reversal, emerging trend, false breakout, ranging, stall | Reused as is, as C's 1H source and as comparator B1 |
| 1H and 4H journeys | `analyser/journey.py` (origin, extreme, retracement, destinations) | Not wired. C keeps its own origin, extreme and retracement from the same swings |
| Zones and destinations | `planner/zones.py`, `planner/projection` | Not needed for recognition. Available to strategies |
| 5M analyser | `analyser/states.py`, indicator-driven, with no swing structure | Comparator B5 |
| Original NMS | Not on this host. Re-implemented from the reports | Comparator A |
| Ticks and candles | 5m, 1h and 4h candles from 25 Oct (1h from 7 Aug). **Ticks only 14–18 Dec**, recorded only while LSR or Momentum is on (1,301 of 2,846 bars in 14–18 Dec had ticks) | Read-only copies |

**Duplicated rules found.** The same chart is "broken" by four different rules:
- 4H: 1 close at least 3 pips beyond;
- the hourly classifier: 2 five-minute closes beyond, with no margin;
- the journey: an hourly close at least 3 pips beyond;
- zone flips: an hourly close at least 3 pips beyond.

No study was needed to see this. It is recorded for the owner.

## 4. Results: directional recognition

Full tables (every method against every reference scale, with change classification) and the per-movement list are in
`movement_recovery_20261218_tables.md`.

**Terms used in the tables:**
- **Recognised:** the reading changed to the movement's direction after the movement's origin and before its end.
- **Carried:** the reading already had that direction at the origin, usually because the method never registered
  the previous, opposite movement.
- **Held:** after recognising the movement, the reading kept that direction until the movement ended.
- **Changes:** each change of reading is classed as with the movement, early (held until the reference turned its
  way), or false.

### 4.1 The hourly movements (the agreed benchmark); the scale that matters most for trading

| Method | diagnosis 7–18 Dec (33 movements): recognised / missed | median delay | false changes | time against | holdout 16–27 Nov (29): recognised / missed | median delay | false changes | time against |
|---|---|---|---|---|---|---|---|---|
| B1 hourly layer | 13 / 17 | 230 min, 34.5 p | 7 | 16% | 17 / 11 | 155 min, 28.3 p | 13 | 19% |
| **C1 movement model** | 3 / 24 | 450 min, 40.6 p | 2 | 21% | 2 / 18 | 620 min, 40.0 p | 2 | 34% |
| A original NMS (5M) | 27 / 3 | 75 min, 16.6 p | 61 | 23% | 26 / 0 | 83 min, 13.8 p | 53 | 18% |
| B5 current analyser (5M) | 28 / 3 | 45 min, 12.8 p | 73 | 26% | 26 / 1 | 45 min, 13.4 p | 52 | 23% |
| **C5 movement model (5M)** | 15 / 6 (12 carried) | 105 min, 15.0 p | 25 | 40% | 23 / 0 | 105 min, 13.8 p | 29 | 36% |

What this shows:
- **C1 rarely establishes an hourly movement at all.** On most days of both windows the hourly swing sequence was
  mixed, and C waits for a real higher-high/higher-low (or lower) sequence.
- **B1 does better than C1** because it also reads range breakouts ("emerging trend") and corrections as
  direction.
- **The 5-minute methods recognise hourly movements far sooner, but they flip:**
  - A and B5 made 52–73 false changes in each window;
  - C5 made fewer (25–29), but spent the most time against the move, because it always holds its last direction.

### 4.2 The 4-hour movements (8 in each window; too few for firm conclusions)

- **B4 and C4 read the same planner structure, so their recognition times are identical.** In the diagnosis both
  recognised one movement, 710 minutes and 59.5 pips after it began. In the holdout neither recognised one.
- **C4 keeps its last movement while the planner says mixed or transitional.** B4 instead turns neutral. This puts C4
  against the move 44% of the time, against 22% for B4 (diagnosis).
- **The 5-minute methods recognised most 4H movements within about 15–85 minutes, but held none of them to the end.**

### 4.3 The 5-minute movements

| | diagnosis 517 legs (81 of 20 pips or more) | holdout 546 legs (56 of 20 pips or more) |
|---|---|---|
| A recognised / median delay | 95 (34), 15 min, 8.5 p | 84 (20), 15 min, 7.3 p |
| B5 recognised / median delay | 167 (41), 10 min, 7.4 p | 138 (28), 15 min, 8.0 p |
| C5 recognised / median delay | 41 (11), 15 min, 5.5 p | 44 (9), 15 min, 4.5 p |
| False changes A / B5 / C5 | 20 / 4 / 0 | 19 / 3 / 1 |
| Time against A / B5 / C5 | 33% / 29% / 51% | 33% / 34% / 49% |

The 20-pip-or-more counts are in brackets.

**C5's lower median delay in pips is not a real gain.** It comes from which movements are counted. C5 "recognises"
only about a quarter as many movements as B5. On the movements that both recognised, the median delay is the same
(15 minutes against 15 in the diagnosis, n = 19; 15 against 20 in the holdout, n = 14).

### 4.4 Pre-registered acceptance (criterion 2)

To pass, C had to be lower on both delay measures and no worse on missed movements, false changes and time against
the move, in both windows. **Nothing passed. These are the failed conditions:**

| C against | Diagnosis | Holdout |
|---|---|---|
| C5 vs B5 (5M) | delay minutes higher (15 vs 10); more time against | delay minutes equal; more time against |
| C5 vs A (5M) | delay minutes equal; more time against | the same |
| C1 vs B1 (1H) | slower in minutes and pips; more misses; more time against | the same |
| C1 vs A (1H) | slower; more misses | slower; more misses; more time against |
| C4 vs B4 (4H) | identical recognition; more time against | no recognitions by either |
| C5b vs B5 / A (5M) | fails as C5, plus more misses | the same |

The 14–18 December tick pass gives the same verdicts. Structural readings cannot change with ticks, by design and
by test.

## 5. Earlier observation is not earlier direction (criterion 3)

These are C's observations against its own established movement, judged against the reference at the same scale. A
breach counts as "already turned" when the reference movement had already reversed by the time it was observed.

| Observation (bars) | Diagnosis: n / already turned / median lag after the turn | Holdout: n / already turned / median lag |
|---|---|---|
| 5M close beyond the protected swing | 114 / 106 / 25 min, 10.4 p | 120 / 107 / 25 min, 9.0 p |
| 5M wick beyond, close back inside | 118 / 83 / 25 min, 9.5 p | 120 / 77 / 20 min, 8.4 p |
| 5M lower high in an up move (or the mirror) | 214 / 106 / – | 238 / 118 / – |
| 1H close beyond the protected swing | 13 / 13 / 180 min, 61.6 p | 21 / 16 / 258 min, 34.5 p |
| 1H confirmed invalidation (the classifier's developing reversal) | 4 / 4 / 205 min, 52.0 p | 4 / 4 / 270 min, 38.8 p |
| 4H close beyond the protected swing | 7 / 5 / 1380 min, 43.3 p | 5 / 5 / 665 min, 57.4 p |

What this shows:
- **A close beyond a protected swing is a reliable statement that the movement has turned, but a late one.** At 5M
  it comes about 25 minutes and 10 pips after the turn. At 1H it comes 3–4 hours and 35–60 pips after.
- **A wick beyond with a close back inside is weaker evidence:** about 2 in 3 come after the movement has already
  turned.
- **A lower high or higher low carries no information.** It was followed equally often by continuation and by a turn
  (50/50 in both windows). This agrees with the 4 December exhaustion research and decision P6-D3.
- **Ticks:**
  - The first breach of each protected 5M level came about 5 minutes earlier with ticks (median 20 against 25
    minutes after the turn), and it was still after the turn in 44 of 44 cases.
  - Afterwards the quote crossed the same 44 levels 1,052 times. The foundation reports every crossing, with no
    confirmation by design.
  - So **a tick-level breach is a fact about the price, not about the movement.**

## 6. Why the methodology does not improve recognition

1. **At 4H and 1H, C uses no new directional evidence.** Its direction is the provider's confirmed swing sequence.
   A confirmed 20-pip or 40-pip hourly or 4-hour swing becomes known only after 3 later candles and the minimum move,
   so the direction is necessarily late. C reports observations against that sequence sooner; it cannot establish
   the sequence sooner.
2. **Keeping the last movement through mixed structure costs time against the move.**
   - The foundation deliberately keeps "last established" while the structure is mixed or a range. It says this is
     not a claim that the trend is still running.
   - But anything that reads it as a direction is wrong for long stretches: 40–51% of the time at 5M, and 21–44% at
     1H and 4H.
   - B turns neutral in the same situations, which is why it spends less time against the move.
3. **At 5M the strict 3/3 shape is the slow part of NMS without its fast part.** The original's 3-close break was
   what made A respond. Adding that break back as an invalidation (C5b) gave a neutral reading sooner, but not an
   earlier correct one.
4. **The hourly structure was mixed for most of both windows.** A model that needs a clean hourly sequence to say
   "up" or "down" will say little in weeks like these. This is a finding about the market, not a defect.
5. **None of this can be fixed without adding a rule or a number.** For example: treating a 5M breach plus a reclaim
   failure as a direction, using a smaller swing setting, or holding a reading only while the structure agrees. The
   brief rules those out without approval, so I have added none of them.

## 7. Annotated charts

Each chart shows:
- the 5-minute bid, with the reference swings (4H black, 1H orange, 5M dashed purple);
- one strip per method and timeframe (green up, red down, grey none);
- C's observations (orange ▲ breach, blue ▼ reclaim, × confirmed invalidation, ● new movement).

All readings are drawn from the moment they were knowable.

| Day | Type | Chart |
|---|---|---|
| Thu 10 Dec | Trend day down (−120 pips; net move = 87% of the day's range) | `movement_recovery_20261218_chart_2026-12-10.svg` |
| Mon 14 Dec | Trend day down (−65) | `…_2026-12-14.svg` |
| Tue 15 Dec | News impulse (07:00 UK labour release) that settled into a range (net +1 in 51); with ticks | `…_2026-12-15_ticks.svg` |
| Fri 11 Dec | Range day (net +7 in 74) | `…_2026-12-11.svg` |
| Wed 9 Dec | Two-way day, failed extension and reversal (range 92, net +22) | `…_2026-12-09.svg` |
| Thu 17 Dec | Reversal from the 4H low (range 89, net +29) | `…_2026-12-17.svg` |
| Mon 7 Dec | Consolidation (range 43) | `…_2026-12-07.svg` |
| Fri 18 Dec | Control day named in the brief | `…_2026-12-18.svg` |
| Tue 24 Nov (holdout) | Trend day up (+76) after Monday's −86 | `…_2026-11-24.svg` |
| Thu 26 Nov (holdout) | Consolidation (range 27) | `…_2026-11-26.svg` |

The 25 September control is the foundation's own specimen, reproduced exactly (section 2).

## 8. Strategy recovery roadmap (part 4)

### 8.1 Principles

**No layer is removed or changed by this roadmap.** Every external layer listed below rests on an owner decision
(the IDs are cited in `movement_recovery_20261218_strategy_specs.md` and in the matrix). Each step needs your approval before anything is
built.

The movement study changes the roadmap in three ways:
1. **No strategy should take its direction from a new market-wide movement reading.** C did not earn that role, and
   B5's direction flips too often to be anyone's authority.
2. **The descriptive record is safe to share** (protected level, breach and reclaim facts, range position, origin,
   extreme and retracement per timeframe). Each strategy decides for itself what it means. That is the "shared
   observation" layer in the table below.
3. **The first step for every strategy is the same diagnostic the foundation's README asks for (§3.6), and it is
   functional, not profit.** On the same price records, list four stages:
   - its raw setups (intrinsic logic only);
   - the setups currently generated;
   - those authorised;
   - those entered and how they were managed.

   This shows, case by case, where each layer removes or changes the strategy's own decision.

### 8.2 Where each strategy is intended to act, and what has drifted

For each strategy the roadmap below separates:
- intrinsic logic;
- shared observations;
- external authorisation;
- added filters and gates;
- trade management;
- genuine protections.

Detailed layer maps with code references are in `movement_recovery_20261218_strategy_specs.md`.

| Strategy (status) | Intended place in the movement | Intrinsic logic today | External layers added since its specification | Main drift | Proposed recovery step (needs approval) |
|---|---|---|---|---|---|
| Slow grind (on) | Established trend that climbs in a staircase, with no pullback to the EMAs | Pause below the 21 EMA, entry at the pause low (pause 2, owner 8 Nov) | State table "trend" only; own hours | Its admission depends wholly on the 5M analyser's trend proof. That proof has changed four times since 14 Dec (ST-1/2, one-way, P-2, PEC) and arrives late by design | Raw-setup diagnostic: how many owner-described grinds were refused by "trend" proof, and when the proof arrived against the grind's start |
| EMA pullback (on) | Pullback within an established or early trend, resuming with it | Hourly EMA trend, 5M touch of the 8 EMA, 5-candle +3 entry, intrabar arming, 21 EMA cancel | State table (emerging or trend) + direction rule (the only strategy with it) | Against the original description: no 5M EMA fanning check; fixed 12/30 instead of a structural stop and 1R partial. 20:30 close and TP100 lock added 6 Dec | Diagnostic of raw against gated setups. Then your choice of whether the original description or the 7 Nov design is the baseline |
| Breakout (on) | Origin of a move out of a range or consolidation, with the day's direction | **None of its own.** It fires on the analyser's ranging/consolidation → emerging transition | State table; emerging ladder; at-barrier refusal (approved, not built) | Its setup changes whenever the analyser's emerging rules change (PEC, P-2 and one-way re-admit or remove breakouts) | Decide its own range-break definition (the hourly classifier's box or the analyser's), so analyser changes stop silently changing the strategy |
| Range trade (on) | Rotation inside an established range, fading the band edge | 5M band pierce, rejection, trigger; RT-2 edge entry | Regime A-2, RT-1/RT-3, Phase 5/6 | 13 Nov "a touch counts, no pierce" is missing, with no recorded withdrawal | Confirm the 13 Nov item. Diagnostic against the hourly range box, which exists and identified the 1H ranges in this study |
| Level reversal (on) | Confirmed rejection at a strong fixed level, in any phase | Unchanged since 8 Nov in its own code | Rule 9, rule 3 (on since 14 Dec), Phase 4/5/6, RT | All drift is outside the strategy. The 13 Nov daily-pivot level, 2 at once and TP at the next pivot are missing, with no withdrawal record | Diagnostic of each external refusal (rule 3, rule 9, A-2/A-3, X-1) on the same price records |
| STP structural (on) | End of a counter-movement into a 4H/1H zone, joining the resumption | Zone arrival on every tick (since 14 Dec) | None external (P-STP-IND). Own Bollinger exception | **No single original specification**: planner V1 (17 Nov), the 7 Dec rejection design, and your 14 Dec statement | Your choice of baseline. The sequential movement build (STP-22/23) is approved and proceeds separately; not touched here |
| LSR (on, tick) | Fresh extreme of a compressed 30-minute range, after a 4-pip retreat | Unchanged since 11 Dec | Rule 12 | The hours clock (UK against the research's UTC) is still open (D-00) | Settle D-00 only |
| Momentum (on, tick) | Joining an intraday impulse after 30 pips in 60 minutes | Unchanged | Rule 12; news no-opens (D-18(b)) | Live window 05:00/05:30/18:00 UK has no decision record | Record the decision for the window |
| Bollinger bounce hourly, session sweep, NY open reversal, Asian range breakout (off) | Overextension, session sweep, NY reversal, London session origin | Self-contained | Rule 3 (not the Asian breakout), rule 12, regime admission | Specified "without hindrance", now hindered | Only if you want them back: decide whether "without hindrance" still stands |
| Bollinger bounce 5M (off) | Exhaustion of a 5M push at the band or a level | Unchanged | State table, rule 3, rule 9, regime | 13 Nov emerging-in-direction allowance missing; direction rule dropped (date unknown) | Record only |

### 8.3 Order proposed

Each item is research and needs your approval.

1. The raw-against-gated diagnostic for the five live candle strategies, on 7–18 December. This is functional
   evidence, with no profit totals.
2. Breakout's own range-break definition and slow grind's trend dependence. These are the two places where an
   analyser change silently changes a strategy.
3. The 13 November items missing without a withdrawal record (range trade, level reversal, bounce 5M). These are
   your confirmation only.
4. The STP baseline choice, and LSR D-00 / the Momentum window record.
5. Whether to keep C's descriptive record (not its direction) as a shared observation layer. If you approve, it
   would be read-only and would publish no permissions.

## 9. Shortcomings of this study

1. **The original NMS code is not available.** A is a re-implementation from the reports (assumptions A1–A5).
2. **No 5-minute swing scale exists in AutoBot.** The 5M reference (the projection zigzag) is finer than any swing
   method can resolve, so 5M statistics are dominated by small legs. The 20-pip subset and the 1H scale are the
   fairer comparisons.
3. **Ticks are only from 14 December**, and are missing for 54% of bars in 14–18 December (the tick log records only
   while LSR or Momentum is on). Before 14 December, timing is to the 5-minute close.
4. **"Recognised" is the first change into the right direction.** It does not reward holding it. Read the held count
   and the false changes beside it.
5. **Small samples:**
   - 8 4H movements in each window;
   - 33 and 29 1H movements.

   Medians are given without confidence intervals.
6. **Most legs start before the methods could know about them.** C's breach precision is partly structural: a
   protected swing is often beyond the point where the reference rule itself confirms a turn. The lag figures are
   the useful part.
7. **The pass criteria were proposed by me and frozen before the results; you have not agreed them.** On these
   results no reasonable criterion makes C better at recognition, because it is equal or slower on delay in every
   pair.
8. **There are no strategy, admission or trade-management effects in this study, by design.**

## 10. Housekeeping found (functional matrix, for your attention; nothing edited)

1. **Section 4 marks rule 3 as "D" for the level reversal and the bounces.** ENT-06 and `.env` show it on since 14
   December.
2. **STP-10..STP-21 still show O = UNVERIFIED.** The 17–18 December reports show live zone-entry trades.
3. **DESIGN.md is out of date:**
   - §3.5 gives the breakout stop as 6; the setting is 12;
   - §4/§6 say the EMA pullback is held overnight; it is closed daily since 6 Dec.
4. **13 November items are absent from the live code with no withdrawal record:**
   - range trade: band touch;
   - level reversal: daily pivot level, 2 at once, TP at the next pivot;
   - BB5m: emerging-in-direction allowance.

## Appendix: files (research worktree `research/movement_recovery/`)

- **The foundation, unmodified:** `movement.py`, `test_movement.py`, `run_specimen.py`.
- **The study:**
  - `nms_original.py`, `price_legs_20261209.py`;
  - `adapters.py`, `test_adapters.py`;
  - `study.py`, `analyse.py`, `appendix.py`, `chart.py`, `run_all.sh`;
  - `PREREGISTRATION.md`.
- **Results:**
  - `out/{diagnosis,diagnosis_ticks,holdout}/summary.json`, `per_leg.csv`, `timeline.json`, `chart_*.svg`;
  - `out/tables.md`, `out/appendix.md` (every 1H and 4H movement with each method's recognition time, delay and
    share left).
