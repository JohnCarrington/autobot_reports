# AutoBot movement-led architecture — implementation brief

19 December 2026 | Owner-agreed architecture | Research implementation direction, not a release authorisation

> **Amended 20 Dec 2026 (owner): anticipate the movement first.** The functional sequence is:
> 1. Weekly, daily, H4 and H1 structure.
> 2. The anticipated movement: direction, destination and turning locations, from the existing planner and its projection techniques.
> 3. Relevant upcoming economic announcements, previous and forecast readings, anticipated implications for GBP/USD, and actual published results versus the forecast when available. Economic expectations and surprises are kept separate from the PMA's observed price reaction.
> 4. Entry, structural invalidation, destination and risk/reward, from the existing calculations.
> 5. The PMA's continuous verdict on whether the anticipated movement is materialising, continuing, failing or reversing.
> 6. Execution by the appropriate strategy's original entry method.
>
> Market Intelligence gives the structure, the predictive machinery anticipates, news gives the fundamental context, the PMA validates and the strategies execute.
>
> Strategy signals are not generated first and then filtered: "An isolated Bollinger bounce, EMA pattern or candle formation is not sufficient to establish a worthwhile trading opportunity."
>
> The full specification is in the delivery roadmap, section 7: `autobot_movement_led_delivery_roadmap_20261219.md`. That section covers the implemented/disconnected inventory, the shared prospective-movement record and the proposed P6-D3 amendment. Where this brief is inconsistent with it, section 7 governs.

## 1. Objective

AutoBot trades actual price movements, not independent strategies competing to interpret a global Market Analyser label. The owner agreed the following architecture: establish weekly/daily dominant direction and 4H/1H structural context; continuously observe price behaviour with an NMS replacement; validate the relevant trading opportunity against that context; select the appropriate entry technique; manage a position against the validity of its movement. A local leg may oppose a higher-timeframe trend without being a higher-timeframe reversal.

This brief supersedes the movement architecture in the recovery roadmap where inconsistent. It does not undo any individual approved rule, STP sequential design, EMA Pullback work or queued release. It authorises development of the research design, not new live permissions or deployment. Leave the five dormant strategies off and outside the recovery scope.

## 2. Already established: do not repeat the failed experiment

Read `market_analyser_movement_recovery_20261218.md` (18443a2c), its tables and strategy records. The preregistered comparison is complete: no C variant met the owner's criterion in both 7–18 Dec and 16–27 Nov. On hourly reference movements, C1's median recognition delay was 450/620 minutes versus B1's 230/155, with fewer recognised movements and more time against them. C5 also held stale direction. In the real-tick comparison the first protected-level breach was about five minutes earlier but still about 20 minutes after the reference turn; the same levels were repeatedly crossed. Neither a quote crossing nor earlier breach is proof of reversal. Do not reclassify these results as a pass, tune that comparison, or promote C's last established direction to a permission state.

What passed was software behaviour: independent timeframe observations, point-in-time references, deterministic replay, gaps/weekends and no lookahead. Keep those valuable observations. The newly agreed architecture includes weekly and daily context and **hypothesis-specific price validation**; these were not demonstrated by the failed three-timeframe directional comparison.

## 3. Build the research vertical slice in the existing isolated worktree

Use the existing `research/movement-recovery-20261218` worktree and foundation/adapters, subject to actual checkout and clean integration. Reuse structural providers and journey/zone machinery, not their incompatible global permissions. Follow the existing single full-suite queue policy. No live engine connection, orders, service restart, stake/config/news/risk changes or interference with the already approved queue. No permanent shadow service.

### A. Higher-timeframe context contract

| Horizon | Responsibility |
|---|---|
| Weekly | Dominant longer-term movement and protected structural reference |
| Daily | Current daily movement within the weekly structure |
| 4H | Principal leg, structure, boundaries and relevant destinations |
| 1H | Locally actionable leg, correction, consolidation/range, developing reversal and failure |
| 5M | Local structural references and evolving evidence (completed-candle frame) |
| Ticks | Executable bid/ask observations and exact event sequence within that frame |

Audit existing weekly and daily providers and stored history first; aggregate only completed bars if existing data permit exact aggregation, never use partial weekly/daily bars as confirmed structure. If a provider or warmup is missing, report unresolved and identify the minimal missing capability; do not invent an unsupported threshold or a direction.

Each context must distinguish last established structure from *current movement*, including mixed/unresolved, consolidation/range, healthy progression, correction, deteriorating/possible exhaustion and developing/confirmed reversal. Record direction separately from phase and scale. Carry reference identity, origin, extreme, relevant protected level(s), range edges, known destinations, timestamp when each became knowable, and reason/evidence. Mark missing and stale observations. State is not an order. A trend on one horizon and an opposing correction or range rotation on another is legitimate, not a voting disagreement.

### B. NMS replacement: a real-time price watcher, not a second global classifier

Consume real ticks and finished 5M candles; use existing quote quality/ordering controls. Track actual progression from the relevant movement origin, extension attempts, stall, retreat, reclaim, failure of extension, resumed progress and movement against the expected path. Keep price evidence tied to a specific structural reference, zone/visit or leg and its timeframe. Distinguish observed event, provisional interpretation and confirmed structural change. Preserve the causal event sequence rather than count every oscillating tick as a new movement. A tick cannot rewrite a completed HTF reading.

Do not use an arbitrary additional EMA, pip threshold, dwell time, fixed expiry or score to create permission. Recover original NMS rules and existing structural/event logic; label assumptions and closely examine why evidence only appeared after a turn in the earlier study. Where a usable causal event definition is missing, specify precisely the missing rule and demonstrate its positive/negative cases for owner approval before introducing a new numerical rule. Do not merely wait for the next confirmed H1/H4 swing before addressing a local trade opportunity.

### C. Validate one particular expected movement

Context supplies candidate movement premises, not compulsory BUY/SELL. A premise identifies its scale, direction, structural origin/reference, expected path, relevant destination or boundary if known, and its invalidating evidence. Use stable identity through an ordinary correction or repeated tick crossing. Allow distinct competing hypotheses where warranted; distinguish them from simultaneous orders.

The watcher returns evidence for or against that premise: unresolved, supported, contradicted or ended, plus reference/time/reason. This is a conceptual interface, not a mandatory new set of live switches/thresholds. Evidence sufficient for a local reversal need not confirm a daily trend reversal. Evidence sufficient for a trend resumption is different from evidence of a fresh breakout. A trade decision is made once for the specific opportunity by the selected technique using appropriate validation; not a stack of blanket state checks plus strategy-specific gates.

Keep eventual strategy management separate from recognition: if a movement resumes after a normal pullback, the premise remains valid; when it fails, that is a reason to reassess. Existing stops and management remain unchanged in the research slice. No new close or trade-selection commands are enacted here.

## 4. Four trading methodologies and existing techniques

| Methodology | Opportunity and premise | Techniques to assess |
|---|---|---|
| Emerging directional movement | Fresh expansion away from established base/boundary; distinguish exhausted extension and failed breakout | Breakout, Momentum |
| Trend continuation | Genuine sustained progression or retracement in an established movement followed by resumption | Slow Grind, EMA Pullback |
| Reversal | Prior movement genuinely weakens/fails at a relevant location; new opposing movement develops | Level Reversal, LSR |
| Structural range rotation | Rejection at established outer boundary; movement toward opposite boundary; distinguish range expansion | Range Trade |

STP is the structural journey planner/sequential execution methodology across legs. Keep its approved ID-1–ID-5 model and separate verification/build order; do not replace it with a new gate, force it into range-only trading, or reopen its exit rules.

The four categories are opportunity classes, not a mandate to write four new strategies or delete any current one. For each, establish whether current techniques are actually fit for purpose, provide distinct opportunities or duplicate the same economic leg, and how precise evidence can feed their original entry requirements. Breakout needs its own defensible fresh-expansion premise; Slow Grind needs true sustained progression rather than an analyser label or a single news impulse. Momentum/LSR already run on tick detectors: do not merely bind them to another state gate. Recover original rules against the exact deployed code and later approved decisions. Any replacement of a particular gate, change to management, removal/merger or portfolio coordination is a separate explicit decision after functional evidence.

## 5. Functional acceptance of the new slice

First show a deterministic point-in-time event trace with weekly/daily/H4/H1/M5 context, tick events, movement hypothesis, validation rationale, first point it could legitimately be actionable and why it ends. Do not simulate an order simply because a tag changed. Use actual bid/ask where available; candle-only traces cannot determine exact intrabar ordering.

Required scenario controls:
- Dominant higher trend with a healthy lower-timeframe correction and resumption; no higher-timeframe false reversal.
- A trend that staircases vs a single news displacement followed by range.
- A fresh range/consolidation breakout vs a brief excursion that reclaims the boundary.
- Deteriorating progress that resumes vs genuine failed extension and an opposing leg.
- Outer range edge turning inward vs mid-range noise; distinguish wide range rotation from a sustained trend.
- 18 Dec morning rally/reversal, subsequent range, and afternoon opposing legs as diagnostic controls, not fitted rules.
- Multiple ticks crossing/re-crossing the same known reference, incomplete bars, boundary ordering, missing ticks, restart and session/week rollover.

Compare against existing logged observations and original/current strategy entry mechanisms on identical chronological records. For each opportunity class show known-at-the-time reference and first meaningful validation, false validation, missed opportunity, minutes/pips already travelled and remaining extent, and invalidation/contradiction timing. Include cases the old system got right. No hindsight input or profit totals. The old C directional acceptance verdict remains failed; a different hypothesis-specific test must have its definitions/acceptance frozen independently before unseen data evaluation, with the owner approving numerical or behaviour changes. Use a new genuinely unseen holdout with appropriate history/coverage, not the already inspected Nov/Dec windows as fresh holdout. Distinguish exact real-tick observations from candle bounds.

## 6. Working deliverables and order

1. Implement/test the research context and observation contract, including weekly/daily provider and warmup checks; reuse the already tested foundation facts. Publish exact code/test references and demonstrate the timeline.
2. Build and exercise the hypothesis-specific validation path (start with one genuine continuation and one genuine reversal/range scenario, then cover all four classes). No permanent global permission machinery. Show whether genuinely earlier useful evidence exists or report the precise missing mechanism. Do not claim successful predictive validation merely because the interface works.
3. Produce the movement-to-technique evaluation for the eight active strategies using already recovered strategy histories and existing native diagnostics. For each trace opportunity, setup, candidate, admission, execution and management separately. Identify which mechanisms should be retained, corrected or consolidated; no dormant research.
4. Submit the concrete implementation changes and acceptance results for approval, with exact existing decisions affected and a migration/regression/rollback plan. Then build approved integration, test and seek separate DEMO deployment/restart approval. Do not bypass the queue.

Start work now on the isolated research slice and report results, not another general roadmap. The existing failed holdout is no longer an outstanding dependency. Core development must not wait on an attempt to make one new market-wide classifier beat every other classifier. No production trading rule is changed by this brief.

Sources: owner-agreed architecture (19 Dec conversation); original active strategy recovery roadmap (18 Dec); published movement recovery study and tables (18443a2c); approved STP sequential movement implementation design (fa2786e).

## 7. News intelligence within the current programme (20 Dec amendment)

The owner's news clarification is part of the current integrated build, not a later enhancement. Recover and connect existing economic calendar, forecast, previous reading, significance and anticipated-direction machinery. Include actual release results and surprises relative to forecasts when available, without lookahead, and distinguish the economic expectation from the observed price response.

For the specific functional requirements, data availability, delivery and acceptance, see [delivery roadmap section 7.7](autobot_movement_led_delivery_roadmap_20261219.md#77-news-intelligence-complete-in-the-current-integrated-programme-20-dec). Develop this in parallel with the shared HTF and PMA work, demonstrate the integrated evidence first through STP, then through the active strategies, and include it in the integrated release candidate subject to validation. Do not create another directional authority or news order path. Unavailable information is unresolved, not a fabricated bias or a mandatory trade gate.

Existing approved news classifications and windows, risk controls, stops/targets, management and stake stay unchanged. No new thresholds or live decision permissions are granted; the roadmap's P6-D3 level 1/level 2 approval boundary remains intact.
