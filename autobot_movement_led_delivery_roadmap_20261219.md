# AutoBot — movement-led recovery: delivery roadmap
19 December 2026 | Build instruction for the existing development workstream | No live deployment authorisation

## 1. The objective and target architecture

Recover AutoBot's original purpose: take worthwhile GBP/USD price movements with appropriate entries, not trade competing, changing labels. On a non-trending day, STP should capture a directional movement and then the reversal; on a trending day, continuation techniques should capture the trend and legitimate resumed moves. An identified opportunity is not automatically a trade. Price must behave as the particular opportunity expects.

The owner has agreed the direction. This is a delivery roadmap, not a further exploratory programme. It consolidates the 18 December strategy-recovery roadmaps and the 19 December implementation brief. It does not revoke prior trade-rule decisions, the approved queue or the separate deployment approval.

| Component | Owns | Does not own |
|---|---|---|
| Higher-timeframe structural machine | Weekly/daily dominant trend and protected structure; 4H/H1 direction, position and phase within the parent move; known swing hierarchy, ranges, origins, extremes, relevant barriers/destinations, invalidations | Intrabar direction flips or permission for every strategy |
| Price Movement Analyser (NMS replacement) | M5 structural context and actual tick-level behaviour at relevant levels: progress, deterioration, failed extension, reclaim, resumption, consolidation, emerging opposite move; event timing and evidence of the expected scenario | Displacing higher-timeframe structure, a universal TREND/RANGE permission table, votes, invented cutoffs, or a direction from a tick breach alone |
| Strategy | A specific opportunity, its own original entry premise tested against the structural context and actual price behaviour; the entry/exit trade cycle as specified | Reclassifying the market independently or overriding established safety controls |
| STP | Sequential structural movements, existing plan levels and destinations, one active movement and agreed handover | Both sides of the same movement competing for entry; a replacement global directional authority |
| Existing execution and risk | Broker-side quotes and fills, position/order reconciliation, safety, approved stop/target/management, news, stake, trading hours | Choosing direction |

The higher-timeframe records answer *what market structure is doing*; the watcher answers *what price is actually doing now relative to it*; a strategy answers *is this my opportunity and has my premise occurred?* This jointly authorises the particular setup, not all strategies in a blanket market state.

Represent confirmed parent structure separately from local movement and its current evidence. A daily uptrend, a 4H correction, and a 5M sell leg are allowed to coexist. A breach is preliminary evidence; a confirmed reversal belongs to its own scale. Unknown or unresolved is reported honestly, not a new sticky global permission. The names trending, consolidating, exhausting, reversing, correction and resuming describe price relative to the relevant structure, not mutually exclusive global permissions.

## 2. Starting point and controls

- Source of truth: the running server's AutoBot checkout, the decision register and functional configuration matrix (especially section 5). Verify actual process commit plus switches; do not infer running code from a prepared checkout. Last published record: efc7754 live before the prepared A–C restart. A–C commit e6e8fad was prepared; verify restart rather than assume it. Preserve the approved queue and deployment order.
- Use the existing isolated worktree ~/worktrees/movement-recovery-20261218 (research/movement-recovery-20261218), not a competing new analyser or copy of the bot. Start from its actual HEAD, capture dirty status, and check the ongoing runs. Existing foundation and adapters, 26+10 passing tests, are the base. The worktree is not accessible through GitHub as of this document; the server implementer must perform the real integration.
- Market Analyser is a replacement target. Market Intelligence/Market Context is an existing source of structure and location facts, not automatically correct. Assess its capabilities while building the higher-timeframe machine; reuse only what is useful. Do not construct a separate MI improvement workstream. No new MA, NMS and MI authorities running in competition.
- Keep exact approved rules in production until individually replaced by tested implementation and separately authorised for deployment. Keep EMA Pullback's approved build intact. No stake, safety, management, news, trading hours, arbitrary thresholds, new general filters, or unrelated changes. Five dormant strategies remain dormant. No always-running shadow service.
- Use existing completed candles, actual stored ticks, settings, calendar, broker bid/ask and original test harness. Never read a swing/reference before it is available. Distinguish actual 14–18 Dec ticks from 7–11 Dec completed M5 history; do not imply that OHLC contains tick order or the time of an intrabar turn. Avoid long jobs during live market hours or competing with approved suites; follow governance.
- Prior accepted measurement: C did not meet the owner's delay, miss, false-change and time-against requirements on both diagnosis and holdout. No iteration of the old C label with adjusted cutoffs on that holdout. Williams W1 earlier reference supply and faithful C1 implementation are useful building blocks, not demonstrated trade edge. No trading-performance claims from a unit suite. No profitability aggregation or P&L replay without separately agreed authority; demo eventually assesses actual results.

## 3. Implementation sequence

### Build 1 — Higher-timeframe context and immediate observation (start now)

1. Reuse the movement foundation. First increment supplies W1/D1 as first-class independent records alongside H4/H1/M5, with one clock and quote stream and backwards-compatible defaults. The local patch and nine new contract tests accompany this roadmap. Apply the patch to the server's actual foundation module if compatible, otherwise integrate these exact behaviours into the existing adapter. Do not copy another module into production. The patch has passed the original 26 tests and nine new tests; it does not yet identify dominant direction from candles.
2. Wire actual point-in-time weekly/daily and H4/H1 structural input. Existing code: planner/structure.py, levels/rules.py, analyser/context.py, analyser/context_hourly.py, structure_watch/classify.py, analyser/journey.py, planner/zones.py and existing projection. Expose reference prices, formation/availability, swing identity, boundaries, origin, protection, extreme, destination and status. Use Williams W1/W2/W3 reference ledger as a causal source where it proves useful; W1 earlier reference is not automatic reversal. Preserve rank promotions and do not require W3 before reacting. Use the independent H4 C1 protection, failed reversal/restoration and F1/F2 rules as evidence to evaluate against existing structure, only at their intended scale. Do not port assumptions about H4 candle timing to W/D or M5. Compare existing structure definitions instead of silently blending them.
3. Separate established trend from evidence of pending change: healthy correction relative to protected origin, structural continuation, failed extension/reclaim, reversal in development, confirmed structural invalidation, prior trend restored if failure resolves. Use existing approved evidence definitions and timestamps. Where no existing rule supports a new assertion, expose the observed facts and flag the missing rule; do not add thresholds. Derive consolidation from actual established range, not the lack of an indicator trend. A 4H trend does not require H1/M5 to agree.
4. Feed real quote updates through the existing price pipeline into the same movement records and expose the observation to the research strategy runner. Make the read contract independent of unrelated tick strategies. Do not change service routing in production; keep the existing approved tick-routing fix. A tick can show arrival, renewed progress, breach, reclaim or a failed visit; cannot replace a completed timeframe's structural rule. No majority votes or blanket permission. For each candidate show which references and observable price events support, contradict or leave its *own* premise unresolved.

#### Build 1 — recover the earlier projection and termination research (owner reminder, 19 Dec)

The independent longer-timeframe research includes more than Williams swings. Incorporate the earlier 5–16 December work into this same build, not a separate improvement programme. Its hierarchy is:

| Priority | Technique | Responsibility in the movement-led architecture | Evidence and limitations |
|---|---|---|---|
| 1 | Completed higher-timeframe price action and Williams swing hierarchy | Establish the weekly/daily dominant structure, H4/H1 movements, protection and confirmed reversals. Actual price behaviour remains the ultimate decision-maker. | See the Williams comparison and independent C1 research; earlier confirmed references do not by themselves establish earlier reliable direction. |
| 2 | DeMark setup 9, countdown 13, perfection and risk levels | Supporting evidence of possible exhaustion or termination; distinguish completed events from anticipated ones and retain the risk level and cancellation. | Stage 1 validated calculation and causality, not profitability. The 16 Dec evidence review found no unconditional directional edge; conditional results were preliminary. Do not infer a turn merely from a count, or inherit the old analyser's emerging-trend condition. |
| 3 | TDST | Identify significant structural boundaries and locations where price behaviour deserves particular attention, not direction. | Earlier development evidence found larger excursions in both directions around M5/M15 TDST tests, not a directional advantage. H1/H4 sample was insufficient. Preserve active/inactive status and timeframe. |
| 4 | Fibonacci extension and AB=CD / equal leg | Candidate turning locations and destinations, where the earlier evidence supports their scale. | The H1 extension had prospective median error 5.8 pips on 13 recorded swing ends; equal leg 4.7 pips on only five. No demonstrated H4/day-scale edge. These are candidate prices, not guaranteed turns. Fibonacci extension and AB=CD share a family/anchor; do not double-count. |
| 5 | Reversal-extent projection | Assess the likely significance and extent of a countertrend movement once its qualifying structural turn is established. | The frozen earlier H1/H4 comparison reported 0.614 ATR error vs 0.700–0.768 for fixed retracements. This measures projection error, not reversal recognition or trading profitability. Retain existing q50 and recorded uncertainty range; do not treat it as a hard cap or timed exit. |

**Implementation task:** recover the existing validated calculators and causal projection recorder, and reconcile their actual availability with the new higher-timeframe swing references. The existing STP projection implementation already has `planner/projection/td.py`, `levels.py`, `extent.py`, and `credibility.py` (subject to exact server source verification); do not implement them again. Respect the separately approved projection-recorder swing basis S1, recording STP's swing basis alongside it. Do not silently replace the anchors with Williams swings or change existing projections; any changed basis requires a causal comparison and specific approval. Inspect latest validation and live projection records before assigning any claim of performance. Demonstrate candidate-level availability, count/cancellation parity, model numerical equivalence, actual price reaction, false indications, and whether the information materially improves an identifiable movement decision relative to price action alone. Preserve uncertainty and log the provenance of each reference. No new score, indicator vote, trigger, count threshold, general veto or prediction of the exact turn.

**Existing authorisation boundary:** the approved P6-D3 amendment (16 Dec) explicitly permits predictive use of the five named projection techniques in C3/STP only. The matrix STP-16..21 records the six deployed projection switches; they stay intact under this roadmap. The research integration may evaluate their usefulness alongside the common structural facts and actual price stream, but the live higher-timeframe machine, NMS replacement and non-STP strategies cannot consume these projections or apply them to admission/management under the existing approval. Keep the architecture isolation tests. If the evidence warrants exposing or consuming the existing calculators outside STP, bring back the precise P6-D3 amendment and proposed individual use (not a general approval to add filters). No other build work needs to wait on that. In Build 2, use the existing approved C3 uses and preserve their exact semantics. No new projection-driven order, stop, target or exit behaviour is authorised by this reminder.

**Build outputs:** running higher-timeframe context + watcher in one existing research worktree, source diff, deterministic trace with known times and reason/event provenance, test commands/results. Demonstrate completed structure plus tick evidence together on stored market sequences, not just synthetic fixtures. Use 18 Dec control cases and earlier independent examples; reproduce the same prefix using only available data and accurate completed bar timing; no invented instantaneous break on missing quotes. Verify resume/rebuild after restart, gaps, duplicate and equal-time events, stable reference identity, weekly/day rollover and trading-time boundaries. Show all five scales side by side.

**Acceptance:** Demonstrate that the context identifies structurally relevant market movement, with correct higher vs lower-timeframe distinction; and that the tick watcher adds usable timely evidence, not just more crossings. In the old diagnosis/holdout report unchanged numbers; for new evidence use predeclared relevant movement events and a new independent period not tuned to 18 Dec. Report delay in minutes/pips, misses, false turns and time against move; no declaring a pass from a faster first breach. If weekly/daily source cannot establish a protected trend, show unresolved and identify precise cause. Do not start migration on unproven reading. Start coding first, not another desk study.

#### Build 1 — independent higher-timeframe recognition: implemented increment (19 Dec)

The owner explicitly directed incorporation of the independent GBP/USD recognition research. All five sources were retrieved and reviewed: GBPUSD_H4_Dominant_Trend_Turn_Recognition_Specification.md, GBPUSD_H4_Williams_Swing_Hierarchy_20261218.zip, GBPUSD_H4_Williams_Protected_Trend_Refinement_20261218.zip, GBPUSD_H4_C1_Recognition_Engine_v1_20261218.zip and GBPUSD_H4_C3_Combined_Trend_20261219.zip. The combined archive was located by filename after the supplied Library ID did not resolve. These are structural recognition sources; their rejected standalone trading/management/profitability results are excluded.

The isolated executable increment is in [movement_delivery_htf_build/README.md](movement_delivery_htf_build/README.md). It reuses the existing movement foundation and original research engine (unchanged C1/C2/C3 source). Each timeframe has its own causal W1/W2/W3 ladder, protected campaign origin, running extreme and confirmation. Native C1 confirmation/restoration is retained; C3's independent C2 warning stream reports early failure without consuming the stronger confirmation. Compare C3-S/E/M as research candidates, not alternative live classifiers. One quote stream tracks actual progression, retracement, breach and reclaim relative to all timeframes; a tick or H1 correction cannot reverse daily structure. Established-range facts reuse the existing provider; unknown does not imply consolidation. DeMark, TDST, Fibonacci/AB=CD and reversal extent remain supporting intelligence under the preceding section, not entries or vetoes.

**Verified now:** 46 tests (35 foundation + 11 integration), exact native H4 state/pivot/F1/F2 parity and C2 warning parity over 4,399 archived H4 bars, 90 early warnings, two restoration events and six causal history prefix checks. Also 332,584 actual bid/ask quotes on 5–9 January 2026 after warm-up, no quote changed any confirmed direction. Real H1 DOWN and H4 UP at 7 Jan 11:00 UTC; the explicit daily UP/H1 DOWN contract also passed. No trades, profit tests or production changes. H4 fixtures derive from the specified historical price archive (bfe8713c131d68acd5e7e89870cd5e324bcb4a6c) and supplied November fixture; this run did not refetch the entire raw archive. Daily/weekly UTC aggregates are diagnostic rather than exact IG calendar.

**Do not treat this as a proved replacement:** native C1 confirmed no weekly direction across 111 + 26 + 2 observed weekly candles; daily coverage was 511/675 and 97/159 in the long blocks. Weekly W1 directional sequences were available on 72/111 development candles, but this is not a validated dominant direction. Existing daily swing rule and Williams swing orders were compared without new thresholds; coverage is not correctness. C3-M reduced historical matched H4 recognition delay from 18.33d to 11.33d on development, and 14.67d to 13.67d on the later block, with exact reference matches unchanged; these retrospective, already-used labels do not satisfy the approved independent acceptance criteria. C2 was faster but produced substantially more unmatched transitions. No choice of a new early-confirmation policy has been authorised or established.

**Next Build 1 implementation tasks on the actual server research worktree (not parallel services):**
- Integrate the tested adapter into the current movement foundation instead of a duplicate module; confirm exact server baseline and current queue. Reuse available daily context and H1 structure/range facts and broker candle calendar. Complete and validate weekly dominant-direction recognition using existing swing evidence, not a blind port of H4 campaign confirmation.
- Run the owner's original recognition acceptance criteria (delay in minutes/pips, misses, false changes, time against direction) on genuinely unseen, complete price histories at each scale; validate how monthly/weekly warmup and missing prices affect availability. Evaluate C3 protectors on recognition only and make no selection merely from historical agreement.
- Then complete the tick watcher scenario evidence contract (expected behaviour, observations supporting/contradicting it, unresolved), with earlier projection/termination facts at the appropriate structural scale. Prove the one shared assessment through STP and the original strategy opportunities. This is a replacement of Market Analyser, not an additional authority. The current broker/calendar/news/execution/management/strategy gates remain untouched until explicit replacement approval. No production deployment proposed on present evidence.

The reproducible package is also saved in the owner's Library as AutoBot_HTF_Recognition_Integration_20261219.zip.

#### Build 1 — weekly/daily provider and broker-calendar increment (19 Dec)

[Executable increment, tested patches, source and results](weekly_daily_increment/README.md). Apply the patches to the existing foundation in the server's isolated research worktree, not a duplicate service.

- Native planner daily swing and structure functions are directly reused; Williams W1 swings supplied to the existing planner sequence and confirmed-close rule for a **weekly research candidate**, with unchanged existing numeric settings. Track established protection separately from mixed local swing sequences, confirmed same-scale breaks, unresolved intervals and fresh sequence re-establishment. Native C1/C2/C3 event records retained as research evidence, not another directional authority. H4/H1/M5 retain native C1 confirmation.
- Native AutoBot Candle, Tick, Boundaries and MarketHours input contract now tested on real archived bid/ask. Honest parts/expected parts and receipt time; no tick inference from OHLC. Reuse Market Context's existing hourly range provider only for actual range boundaries; do not use its MA compression flag, or elevate its direction into another authority. 1,946 range facts produced. New strategy-facing expectation interface exposes alignment, progress, destination distance and observed invalidation breach, but grants no permission and adds no restrictions.
- **63 tests passed**, three complete history prefix checks, patches applied byte-identically to the first increment. Direct original source D1 hash matched pinned manifest and 50 raw M5 files (Jan–Feb 2026) were retrieved from the pinned repo and Git blob verified. Research mid-price stream and real bid/ask stream kept separate.
- Weekly now has directional context on 81/113 observations (native C1 0/113); daily on 415/677 (native C1 512/677), with 75 known daily readings opposing weekly without changing weekly. These are availability measures, not accuracy. Against the already-used multi-day H4 reference labels, weekly candidate recognises 8/13 with median 30.17 days, daily candidate 9/13 with 24.33 days and more opposing transitions than native daily C1 (6/13, median 15.67 days). These scale-mismatched retrospective labels do **not** demonstrate acceptance or validate weekly dominance. Do not deploy or adjust parameters to fit these results.
- Real broker-calendar test: 332,584 watcher quotes, no quote changed a confirmed direction. 5,221 M5 / 437 H1 / 114 H4 / 23 D1 / 3 weekly completed observations reconstructed from actual quotes; partials recorded. Bid/ask warmup too short for W/D dominance; do not silently seed it with mid prices. All actual live-service integration remains on the server's verified worktree.

**Execution next:** attach the tested BrokerFeed and existing hourly range source to the verified server research candle/tick callbacks. Validate selected weekly/daily providers with sufficient calendar-correct data and truly independent timeframe-appropriate reference periods before selection. Then test STP's already-approved sequential design against the new expectation interface, with actual expected paths and observed events; no global direction permission. Preserve queue and original strategy restoration order. No new production gates or management; Market Analyser is still to be replaced after the functional and independent acceptance tests.

### Build 2 — STP as the first functional proof

Complete the already approved sequential STP build after the queue and A–C deployment (IDs 1–5; implementation design fa2786e), with existing scheduled 7–18 Dec verification as the baseline. Do not duplicate that work or reinterpret the agreed first-direction, terminal-zone, failed-passage, current-plan or completion-close rules. Keep its approved existing stops, BE, half-close, target, and visit semantics; do not introduce bounce confirmation.

Use same input and same execution rules for A=current STP, B=approved sequential STP, C=sequential STP with the new movement context. A/B first; C shows exactly how the new price evidence supports or challenges an existing plan in its own projected path. Initially use the approved B rules as the executable baseline; C must demonstrate a material improvement in an identifiable decision before an activation rule is specified. If C requires changing an approved STP entry or exit, obtain that specific approval rather than change it in research implementation. Do not count simulated C authorisations from an unapproved rule as achieved trades.

**Acceptance:** 18 Dec sequence in correct order without overlapping opposite exposure; distinguish arrival at intermediate obstacle vs end of movement; capture important movements on other days, compare exact entries/exits, time and pips of recognition, missed legs, incorrect switches, position coverage of each leg. Record early wrong entries, flat periods after BE, and why terminal/failed-passage evidence was or was not available. One-day four-turn success is not sufficient. No aggregate hypothetical profit. A working functional proof—not another design report—before broad migration.

### Build 3 — Recover active strategies one at a time

Use the existing original-spec audits and January signal diagnostics, not another general audit. For each strategy: original intended price location and movement, concrete causal setup evidence, actual code and current filters, repair only demonstrated divergence, trace original event -> setup -> proposed entry -> admission reason -> execution -> management. Distinguish detector, timing, location, and management faults. Remove MA dependency from that strategy only after its replacement premise is demonstrated and exact changes are authorised. Never just remove all gates and fire raw signals. Do not treat the new context as a second blanket gate.

| Order | Strategy | Price movement it exists to exploit | First evidence/implementation task |
|---|---|---|---|
| 1 | STP structural | Sequential legs from structural turning areas to destinations, including viable corrections | Build 2; ensure one coherent directional movement and explain handovers |
| 2 | Breakout | Expansion out of established compression/range into available space | Replace dependency on MA state transition with the original breakout's own causal compression/expansion setup at a real boundary; distinguish breakout into a barrier from fresh expansion |
| 3 | Slow Grind | Sustained orderly directional progress without a deep pullback | Demonstrate repeated progress rather than a news impulse labelled trend; do not wait for late global trend proof |
| 4 | Level Reversal | A defined level first tested and rejected, then the move away | Recover level, pierce/confirmation and entry at a viable location; trace late trigger and preserved chase limit; keep approved A–C corrections |
| 5 | Range Trade | Rotation from actual range edge towards other edge, not arbitrary mid-range continuation | Demonstrate structural range and edge rejection with room to travel; recover original setup and document wrapper layers |
| 6 | Momentum | Fresh directional expansion from its own tick reference | Already independent of MA; diagnose whether the 30-pip/60-minute trigger is fresh opportunity or late entry; use structural context relevant to that premise only |
| 7 | LSR | Local short-range reversal, not belated sell at the end of a long leg | Already independent of MA; inspect its compressed range and retreat logic within real structural location; no blanket MA replacement gate |
| 8 | EMA Pullback | Healthy H1 trend with M5 pullback and resumed progress | Protect the deployed rebuilt entry and EMA21 cancellation. Verify real setup/entry lifecycle first; don't redesign because it has not fired |

The order after STP is a delivery choice, not a new trading rule. Continue only after completing and documenting the previous functional slice. Do not create new strategies until an original opportunity has been shown to need a distinct entry method; merging/retiring existing strategies needs approval. Leave dormant strategies alone. Different techniques remain useful where they exploit genuinely different parts of a move; no duplicate exposure rule or new daily loss limit added by this roadmap.

**Acceptance per strategy:** unchanged unrelated strategies/orders/settings with research variant off; a point-in-time trace on correct and adverse examples shows the intended setup, correct place and movement, why it enters or passes, and that it is not simply selecting perfect entries from observed extrema. Unit tests and targeted real-record fixtures; same input baseline comparison and genuinely unseen examples. Record timing, coverage, errors, missed legitimate opportunities and exits. If a restored strategy still does not fulfil its purpose, fix the demonstrated setup or exit problem with specific approval; don't apply another generic filter.

### Build 4 — Prove the combined bot and replace MA

Map every MA consumer (strategy generation, admission, regime exceptions, management, dashboards, tests); for each: equivalent needed capability, specific replacement or removal, and functional test. MI facts used by the new context remain available. No wholesale disabling before all consumers are accounted for. Engine combined test with multiple competing opportunities, news and session boundaries, restarted position adoption, broker reconciliation and unchanged stakes/safety. Keep approved account/exposure rules; flag any remaining duplication for a separate decision. Full suite on actual integrated version; report failures rather than updating unrelated tests.

Functional correctness first, economic performance second. Agree objective (cost-aware, reconciled demo trading results and movement captured, benchmark, observation period and stopping/rollback conditions) before asserting trading improvement. Any historical trade P&L replay needs explicit permission and verified actual fills, costs and trade rules; no fabricated prices/charges or post-hoc ideal trades. No open-ended optimisation. Present comparative results and ask separately for release switches/deployment and required restart. Remove MA as a strategy authority only after validated migration; don't maintain parallel competing admission systems afterward.

## 4. Evidence already available

- market_analyser_movement_recovery_20261218.md (18443a2c): failed preregistered movement-recognition comparison and working structural observers; no rerun of failed variants just to seek a pass.
- movement_led_architecture_implementation_brief_20261219.md (945260f): owner-agreed architectural direction.
- movement_williams_reference_comparison_20261219.md (4940cae): causal swing hierarchy reference comparison; reusable ledger in h4_research_review/comparison/.
- stp_projection_techniques_incorporation_plan_20261216.md (44cd2d4/ccff487), stp_projection_techniques_earliest_route_20261216.md (60788ec, §9 P6-D3 amendment), stp_projection_functional_design_step1_20261216.md (082760d), projection_techniques_stage1_validation_20261215.md (668a4c8): validated calculators, evidence limitations, approved swing basis and C3-specific use. Check later research results and exact deployed code on server; do not imply the earlier development evidence establishes wider use.
- stp_sequential_movement_implementation_design_20261218.md (fa2786e): approved sequential design, not permission to modify already approved management.
- day_investigation_20261218.md (fb38113) and day_investigation_followups_r2_r5_20261218.md (dd40d91): reconciled bad-day examples, late entries, duplicated exposure, disagreements. Not sufficient alone for a new trade rule.
- AutoBot_Active_Strategy_Recovery_Roadmap_20261218.md and existing per-strategy specification/diagnostic copies: foundation, original purpose, known drift. Use only their applicable approved rules.
- Current local first increment: movement_delivery_first_build/five_timeframe_foundation.patch and test_five_timeframes.py, against the exact supplied v1 foundation; 35 tests pass (26 existing+9 new). No actual trend provider changed, no broker/order interface or trade permission added. This is a start of Build 1, not a completed recogniser.

## 5. Start instruction and reporting

Pull this roadmap and first increment. Continue in the existing isolated movement worktree as soon as safe relative to the approved queue; make the first source changes and run targeted tests now. Do not wait for another conceptual audit, or seek permission again for the agreed development work. Resolve exact rule ambiguities only when a material new decision is actually needed. Do not run heavy jobs in the live market or interrupt existing verification. Keep existing STP sequencing and A–C deployment commitments.

Report the actual commit/worktree, source changes, tests (passing and failing), real-record examples and elapsed results. Identify what is working and what is not; disclose missing source or data. No claims of improved performance from mechanical tests. Report the first integrated result before expanding the roadmap. No production edits or restart, no P&L replay and no new rule activation under this instruction.

## 6. Owner correction of direction, 20 December 2026, and programme status

### 6.1 The instruction

> "We are not replacing Market Analyser's restrictions with Market Intelligence's restrictions."

The agreed architecture (owner, 20 Dec):
1. **Higher-timeframe Market Intelligence** establishes the weekly and daily dominant trends, H4 and H1 structure, significant swings, protected trends, corrections, exhaustion, reversals and potential destinations.
2. **The Price Movement Analyser (PMA)** replaces NMS. It continuously watches actual price behaviour using ticks and M5 structure, and determines whether price is behaving as expected for the proposed trade.
3. **Each strategy** retains its original purpose, setup, entry and management methodology. The structural context and the PMA support the strategy's particular opportunity.
4. **Market Analyser** is ultimately removed as a trading authority.

Price movement at different timeframes must be distinguished:
- An H1 correction within a daily uptrend is a potentially tradeable movement.
- An orderly directional movement within an hourly range can also be tradeable.

There is no universal higher-timeframe directional restriction. There are no additional gates, filters, thresholds, restrictions or management changes without approval. Existing approved safety controls and admission corrections A–C stay until their specific replacement is demonstrated and authorised.

Each strategy is demonstrated end to end: original opportunity → structural context → actual price behaviour → strategy trigger → execution → management. Functionality that has passed independent validation is reported separately from functionality that has not.

### 6.2 Priority order (this session owns the integrated recovery programme)

1. **Complete the higher-timeframe assessment.**
   - Integrate the 19 Dec higher-timeframe packages into the research worktree as one module set, not a competing copy:
     - `movement_delivery_htf_build`: C1/C2/C3 and recognition_context;
     - `weekly_daily_increment`: protected_context, broker_feed, hourly_range and expectation.
   - Reconcile them with Build 1's five-scale observer (`htf_context.py`).
   - Wire them to the server's real candle and tick stores.
   - Validate weekly against weekly and daily against daily, on the agreed measures, using independent periods.
2. **Build the PMA.**
   - The scenario evidence contract: for a proposed trade, the expected path and the observed events (progress, deterioration, failed extension, reclaim, resumption, consolidation, emerging opposite move), from ticks and M5 structure, as supporting, contradicting or unresolved.
   - It builds on `expectation.py` and the frozen price watcher (`earlier_watch.py`).
   - It continues while tick validation B is pending (about 26 Dec). Until then the tick part is labelled "not independently validated".
3. **Integrate with the strategies.**
   - One strategy at a time, as a research trace first.
   - Any use of the context or PMA to authorise a trade is a specific rule, brought to the owner for that strategy.

### 6.3 The existing builds are intermediate increments, reviewed against this architecture

| Strategy | Build (branch, commit) | Status against the architecture | Next step |
|---|---|---|---|
| STP | sequential Build 2, `stp-sequential-movement-20261219` 73d126d (verified f0e6f15) | Keep. It is the approved sequential movement design | Demonstrate how the PMA supports its decisions (roadmap Build 2 variant C) on its own projected path |
| Breakout | `breakout-hourly-range-20261220` dade8a8, persistence 2 (owner approved) | Keep. It recognises expansion beyond the structural hourly boundary | Add PMA evidence of actual expansion versus a failed breakout |
| Slow Grind | `slow-grind-hourly-structure-20261220` c74204f | **Superseded as a design.** It substitutes an hourly trend gate for the Market Analyser, which the owner has ruled out. It stays on its branch, off, and will not be proposed for activation | Recover the approved 8 Nov implementation (dc84a68). Its detector and settings are unchanged at e6e8fad. Express its "trend" premise (sustained orderly progress at its own scale) as PMA M5 evidence, with higher-timeframe context only |
| Level Reversal | `level-reversal-recovery-20261220` 218322c, four switches, off | Keep. L1 removes the Market Analyser table, and the side check and own levels in a range are owner-approved. L2 (rule 3 reads the hourly direction) is owner-approved for this strategy only. RT-3 parity awaits the owner | Add PMA evidence of genuine rejection and movement away from the level |
| Range Trade | design 8fcac09 | **Revised.** Option R1(a), "only in hourly RANGING", would be a higher-timeframe gate and is withdrawn | Recognise actual range rotation and rejection at the relevant boundary, at the range's own scale, with PMA evidence. R2/R3 and the other questions still stand |
| Momentum, LSR | live tick methods | Keep their original tick methods | Add the relevant structural context only |
| EMA Pullback | rebuilt methodology | Preserve | – |

**Release candidate `rc/movement-led-20261220`.** It integrates STP, Breakout, Slow Grind c74204f and Level Reversal, every switch off. Its full regression suite started at 12:51 UTC on 20 Dec. Slow Grind c74204f stays in it, off, as a superseded increment, and will be reverted at the next material change. No deployment is proposed.

Already validated:
- the price watcher on 21 vendor weeks (validation C, cf5b345), at M5 and 1h, without being earlier at the close;
- STP Build 2 on 7–18 Dec (f0e6f15).

Not yet independently validated:
- weekly and daily dominant direction (unresolved weekly since Nov);
- the tick part of the watcher (validation B, about 26 Dec);
- the PMA contract (not built yet).

### 6.4 Owner, 20 Dec (later): the assurance findings are accepted

> "Accept the architectural assurance findings. The priority is now to complete the shared higher-timeframe structural assessment and PMA, then integrate the recovered strategies with that machinery. Do not simply remove admission gates and allow every raw strategy signal. PMA must validate that actual price behaviour supports the particular trading opportunity. The requirement applies across all active strategies, including EMA Pullback, whilst preserving each strategy's original methodology. Do not create additional independent copies of market structure or directional assessment. Identify all remaining Market Analyser dependencies, including trade management, and provide their appropriate replacement or removal within the integrated architecture. Retain the approved Breakout persistence of two closes. Preserve existing approved trading and safety rules until their replacement is demonstrated and authorised. Do not let further investigations into individual legacy controls delay completion of the core architecture. Continue the authorised development programme through to an integrated release candidate. Report demonstrable functionality rather than further speculative improvements."

What follows from it:
- **One shared assessment.** The integrated higher-timeframe module becomes the single structural and directional assessment. The current duplicates move onto it:
  - Breakout's own hourly engine (`strategies/breakout/hourly_range.py`), keeping persistence 2;
  - the two hourly-direction mappings in the release candidate's `strategies/common.py`;
  - Build 1's `htf_context.py`.
- **The PMA verdict validates every strategy's opportunity**, EMA Pullback included. The verdict is supported, contradicted or unresolved, judged against that strategy's own premise. Each strategy's use of the verdict is proposed to the owner as that strategy's validation step. It replaces the Market Analyser state table only once demonstrated and authorised. Gates are never simply removed.
- **The Market Analyser consumer register** covers admission, order-stage rules and trade management. For each dependency it records the replacement or removal (shared HTF context, PMA verdict, the strategy's own method, removal, or deliberately kept). The register is published as `market_analyser_consumer_register_20261220.md` (755657c, amended cd75ffc).

## 7. Trading methodology: anticipate the movement first (owner, 20 Dec 2026)

### 7.1 The owner's instruction

> "AutoBot must identify prospective price movements rather than simply react to strategy patterns."

The decision sequence, in the owner's words:
1. "Establish weekly, daily, H4 and H1 market structure."
2. "Anticipate the likely price movement, direction, destination and potential turning locations."
3. "Incorporate relevant economic announcements and anticipated news direction into the assessment."
4. "Identify a sensible prospective entry, structural invalidation, destination and available risk/reward."
5. "Continuously assess actual price behaviour through PMA to establish whether the anticipated movement is materialising, continuing, failing or reversing."
6. "Execute through the appropriate strategy using its original entry methodology."

The roles:
- Market Intelligence provides structural context.
- The predictive machinery anticipates potential movements.
- News intelligence contributes relevant fundamental context.
- The PMA validates the expected price behaviour.
- The strategies provide execution techniques.

Further instructions from the owner:
- "The objective is not to generate strategy signals and subsequently subject them to numerous admission checks. An isolated Bollinger bounce, EMA pattern or candle formation is not sufficient to establish a worthwhile trading opportunity."
- Reuse existing AutoBot machinery. Create no additional planning or directional authority.
- Keep the anticipated news direction separate from the actual price reaction. A forecast is not a guaranteed outcome.
- Invent no risk/reward thresholds, filters or management changes without authorisation. Preserve original strategy methods and approved protections.
- Demonstrate the whole sequence through STP first, then integrate the other active strategies.

This section governs sections 1–6 wherever they conflict.

### 7.2 Existing machinery for each step: implemented, disconnected, required

| Step | Existing machinery to reuse (no new authority) | Implemented | Disconnected or missing | Required to complete |
|---|---|---|---|---|
| 1. Structure (W, D, H4, H1) | Higher-timeframe packages of 19 Dec (C1/C2/C3, Williams W1–W3 hierarchy, protected trends, weekly/daily providers, hourly range); `planner/structure.py` daily swings; Market Context hourly layer, journey, 4-hour journey; Build 1 five-scale observer | Live: STP planner structure; Market Context. Research: packages and Build 1 | Not one shared module. Weekly unresolved; weekly and daily not independently validated. Duplicates: Breakout's own hourly engine and two hourly mappings | One shared module (being integrated, `research/htf-integration-20261220`). Validation pre-registered. Duplicates retired onto it |
| 2. Anticipated movement (direction, destination, turning locations) | The Structural Trade Planner: recommendations, zones, destinations, sequential movement (Build 2). STP projection R1–R6 (`planner/projection`: DeMark td, TDST, Fibonacci/AB=CD, reversal extent, credibility), live 17 Dec | Live: STP only | Available only to STP, because P6-D3 confines predictive use to C3. The other strategies do not see the anticipated movement | The planner's anticipated movement becomes the one shared prospective-movement record that every strategy reads (7.3). P6-D3 amended (7.4) |
| 3. News | `news/calendar.py`: big/medium/small releases, no-trade windows, each big release's expected direction (forecast vs previous) and per-time direction. `day_news_direction` (used by rule 9 and the trend-day take profit) | Live: windows and expected direction | The planner records only the names of the day's big releases (`planner/assess.py`). The expected direction is not part of the anticipated movement. Nothing compares the forecast direction with the actual reaction | Attach the existing expected direction to the prospective-movement record, labelled as a forecast. The PMA observes the actual reaction separately (supporting or contradicting). No new news rule |
| 4. Entry, invalidation, destination, risk/reward | STP plans: entry zone, structural invalidation (R2-b TDST stop with C1–C3), destination (R6), constant monetary risk (C4-b). Each strategy's own stop and target | Live: STP | Other strategies use their own fixed stop and target, with no link to an anticipated destination. Risk/reward is not recorded across strategies | Record entry, invalidation, destination and risk/reward on every opportunity from the existing calculations. No threshold unless the owner sets one |
| 5. PMA | Frozen price watcher (validation C passed, M5); expectation contract; M5 foundation | Research | Being built (`research/pma-20261220`). The tick part is not independently validated until validation B (about 26 Dec) | The scenario verdict (materialising, continuing, failing, reversing) for each prospective movement, then per strategy |
| 6. Execution through a strategy | The strategies' original entry methods. Precedent: `STP_AUTHORISES_ENTRIES` (Stage B, off since 8 Dec PD-03; it refused all level reversals in the R2 replay) | Live: the strategies act on their own patterns | A strategy's signal is not tied to an anticipated movement | Each strategy executes only as the technique for a prospective movement it belongs to, with the PMA verdict. A specific per-strategy rule for the owner, demonstrated end to end |

### 7.3 One prospective-movement record, from the existing planner

There is no new planner. The Structural Trade Planner already anticipates movements. Its output is extended into a shared read-only record. The record is published by one named module (for example `planner/prospective.py`) and is immutable. It carries:
- direction;
- origin;
- entry zone;
- structural invalidation;
- destination and turning locations, with their provenance (structure, or which projection technique);
- credibility;
- the forecast news direction for the relevant releases;
- risk/reward from the existing calculations.

**Producer and consumers.**
- The planner is the only producer.
- Read-only consumers: the PMA, which attaches its verdict to the record; the strategies, through their original triggers; the dashboard, for display.
- The PMA's verdict never feeds back into the planner's own recommendations.
- The existing Stage B path in `trading/engine.py` (register B-14), which already reads STP opportunities, is reused or retired; a second path is not added.
- STP is the first consumer, and the full sequence is demonstrated on 14–18 Dec. The other strategies follow one at a time.

**STP stays the same.**
- The planner keeps its own structure: `planner/structure.py` is the core that the shared module reuses (register C-11), so STP's inputs do not change under P-STP-IND.
- The news forecast is recorded on the record but never read by STP's existing decisions, unless the owner separately approves that. A test proves that STP's recommendations, plans and orders are identical with the news field present or absent.

**Two destinations, recorded, not resolved.** The record's destination does not feed A-3, B or C. Those stay on the Market Intelligence journey destination (C2), and the journey destination never becomes predictive. An idea can therefore carry two destinations. Any disagreement between them is recorded, not resolved, until a replacement for A and B is demonstrated and authorised.

The record anticipates; it does not authorise. The lesson from Stage B is recorded: a blanket "only inside an STP opportunity" rule refused nearly everything.

### 7.4 P6-D3: the specific amendment proposed (for owner approval; live authorisation unchanged)

Today the wording of 16 Dec stands: "no component other than C3 consumes these projections, and the architecture tests enforce this."

Proposed amendment, to be added after the C3 exception:

> **P6-D3 (amended, owner, [date]): prospective-movement record, level 1 (record only).** The Structural Trade Planner (C3) may publish its anticipated movements as one immutable read-only prospective-movement record. This includes the turning locations, destinations, invalidations and credibility derived from the five named techniques (DeMark setup/countdown and risk levels, TDST, Fibonacci extension, AB=CD/equal leg, reversal extent). The planner is its only producer.
>
> Read-only consumers:
> - the PMA, which judges whether the anticipated movement is materialising, continuing, failing or reversing, and whose verdict never feeds back into the planner;
> - the dashboard, as a display;
> - the active strategies other than STP, which attach their own opportunity to an anticipated movement and record its entry, invalidation, destination and risk/reward.
>
> The shared structure module is a producer only (structure in, nothing projected back). It does not read the record. No admission, regime or management rule (C1/C2, A–C, X-1, premise) reads projection-derived fields.
>
> At this level nothing a strategy does changes: whether it is allowed or blocked, its stop, its target, its size and its exits are identical, and only the recorded fields differ.
>
> **Level 2, decision use, is not covered by this amendment.** Any effect of the record on a strategy's admission, stop, target, size or exit is a separate, specific rule for that strategy. Each has its own switch, off if left out, is brought to the owner as its own P6-D3 use, and is judged on live DEMO.
>
> The analyser's market states, the Market Context (including the journey destination), regime admission and regime management (C1/C2) remain excluded from predictive use. No new threshold, filter, stop, target or exit behaviour comes from this amendment.
>
> **Architecture tests enforcing level 1:**
> - (a) the named record module is the only planner import allowed outside C3, besides the imports that already exist;
> - (b) the record object is immutable;
> - (c) for each strategy with its switch off, ideas and trades are byte-identical with and without a record present;
> - (d) with the switch on at level 1, the allowed/blocked outcome, stop and TP are identical, and only the recorded fields differ.
>
> The existing test (`test_only_the_planner_and_stp_structural_import_the_projection_package`) only forbids importing `planner.projection` outside `planner/` and `strategies/stp_structural/`. That does not enforce this boundary by itself.

Until the owner approves this wording, non-STP strategies may read the record in research traces only.

### 7.5 Order of delivery under 7.1

1. Shared structure module (6.2 item 1).
2. The prospective-movement record from the planner, with the news forecast attached.
3. The PMA verdict on it.
4. The STP end-to-end demonstration on 14–18 Dec.
5. The other strategies, one at a time, each end to end, with its own rule for the owner. Breakout keeps persistence 2.
6. The integrated release candidate and its full regression suite.

No separate research programme. No deployment without separate approval.

### 7.6 Consolidation and boundaries (assurance check by the unified-architecture session, 20 Dec)

**Five sources of anticipation must become one.** This is the same rule as "no independent copies".

| Source | Where | Role in the one record |
|---|---|---|
| STP planner: zones, destinations, recommendations | `planner/assess.py`, `planner/structure.py`, `planner/technical.py` | The core: the anticipated movement and its destinations |
| STP projection R1–R6 | `planner/projection/` | Turning locations, destinations and credibility in the same record (through P6-D3, 7.4) |
| STP sequential movement | `stp/movement.py` (73d126d) | Sequencing of the record's movements (Build 2) |
| Market Intelligence journey destination | `analyser/journey.py` (used by A-3, B, X-1 and the premise) | Shown on the record beside the planner's destination, for comparison only. A-3, B and X-1 keep reading `analyser/journey.py`'s own unchanged computation, not the record. Disagreements are recorded, not resolved, until A, B and X-1 are replaced |
| Expectation contract | 19 Dec package, `expectation.py` | The PMA's interface to the record, not a second source |

**Risk/reward machinery that already exists** (STP only):
- `planner/technical.py` reward_to_risk;
- `planner/assess.py` reward_to_invalidation;
- tdst_min_reward_to_risk;
- C4-b constant monetary risk.

ROOM_TO_LEVEL (1f4038d) was never merged. The prospective risk/reward is computed and recorded for every opportunity against the record's destination and invalidation. Using it to refuse a trade, to size it, or to set its stop or target is a decision for each strategy separately. The stake is unchanged.

**News as context.**
- The existing no-trade windows and the big-news-day take profit stay as safety and execution rules.
- What is added is context: the timing of the scheduled release and its existing expected direction, set against the anticipated movement, recorded as a forecast.
- The PMA observes the actual reaction. Its research classification (`news_classification_uk_retail_sales_20261218.md`) is not a rule.

**No new blanket gate.** A strategy signal outside any anticipated movement is recorded as "no anticipated movement". Whether it trades is decided one strategy at a time.

**Boundaries that blocked integration: F-14 to F-17, APPROVED by the owner on 20 Dec 2026 as amended** ("Approve F-14 to F-17 as amended following architectural assurance … The initial shared-record approval is for context and recording. Changes to individual trading decisions and production deployment remain separately authorised."). Recorded in the decision register:

| ID | Boundary | Proposed amendment |
|---|---|---|
| F-14 | P6-D3 (16 Dec): predictive projection in C3 only | The wording in 7.4 |
| F-15 | P-STP-IND (8 Dec), INDEPENDENT_OF_MARKET_INTELLIGENCE: STP keeps its own structure and direction model | "STP's planner is the shared anticipation source. STP's execution rules (ID-1..5, exits) are unchanged. The planner's own structure inputs (`planner/structure.py`) are unchanged by this amendment. Any move of the planner onto the shared structure module is a separate STP change with its own demonstration" |
| F-16 | Roadmap section 1 table and section 2 controls: news and approved stop/target belong to execution and risk only ("no … news … changes") | News and risk/reward enter the decision sequence as context. The existing news windows and approved stops and targets stay as safety and execution rules until replaced |
| F-17 | P-TREND-IND / TREND_STRATEGIES_INDEPENDENT: Slow Grind, EMA Pullback and Breakout exempt from Market Intelligence, so their trade_premise is None | Keep the exemption from refusals, and give them the anticipated movement as context |


### 7.7 News intelligence: complete in the current integrated programme (20 Dec)

The owner's clarification is that economic announcements inform the **anticipation of a movement**, not merely a blackout or trade-management event. Include news intelligence in the current integrated development programme alongside the higher-timeframe assessment and PMA, rather than deferring it. This extends 7.2–7.6; it does not amend live permissions.

Recover, complete and connect the existing calendar, release significance, forecast, previous-result and expected-direction machinery. Inspect the existing source and records for actual published results and their receipt times; complete missing input using existing suitable sources where available. For relevant GBP/USD announcements, the shared prospective-movement record and its associated, separate point-in-time evidence trace must distinguish:

- Scheduled release time, importance under the existing approved classification, affected currency and release identity.
- Previous reading, forecast available at the decision time, expected implications for GBP/USD, and existing approved headline-release precedence.
- Price location and anticipated structural path before the release, with entry, invalidation, destination and prospective risk/reward.
- Actual published result and availability time where available, and the surprise relative to the known forecast. Distinguish forecasts, actuals, revisions and absent data; never infer a missing actual from price or use results before they were available.
- PMA's observed price response, separately from the economic expectation: progression, failed extension, reclaim, reversal, consolidation or resumption, relative to the relevant structural references. Neither the forecast nor surprise proves the anticipated direction.

Use the one shared immutable prospective-movement record and separate PMA evidence trace defined in 7.3–7.4. Do not create an independent news planner, order path or feedback into STP's approved recommendation logic. Unknown information is recorded as unresolved; it is not an invented bias, a mandatory news signal for every opportunity or an automatic refusal.

**Delivery and acceptance:** work in parallel with the existing HTF/PMA development, without delaying their implementation. Demonstrate the complete point-in-time sequence first through STP, including a news-aligned move and a response that contradicts or fails to sustain the expectation, then show relevant news context for the other active strategies. Use historical releases only where point-in-time availability is supported; otherwise disclose the data limitation. Include the news-context integration in the first integrated release candidate subject to validation, with missing capabilities clearly identified. No profitability claims from functional checks.

Existing news classifications, windows, big-news take-profit policy, approved stops/targets, stake, management and safety rules remain unchanged. No new thresholds, news trading windows, paid data subscriptions, automatic overrides or unauthorised live predictive use. The P6-D3 level 1/level 2 boundary and other explicit approval requirements in 7.4 and 7.6 remain unchanged. Scoped development tests and the full integrated release regression apply; deployment remains a separate owner decision.

### 7.8 Review corrections and next integration (owner, 20 Dec)

An independent review found three implementation issues. The owner: "These are corrections to the approved methodology, not new functionality. Do not introduce additional thresholds, indicators, filters or admission gates."

1. **Membership, not direction.** In `planner/prospective.py`, an opportunity belongs to an anticipated movement only by the ordering of the movement's own point-in-time levels:
   - the movement is known and active (not invalidated, destination not yet reached);
   - the opportunity is in the same direction;
   - its entry lies on the path from origin or entry zone to destination;
   - its entry is not beyond the invalidation.

   Otherwise the record names the reason: direction only, entry beyond destination, beyond invalidation, movement invalidated, destination already reached, not yet active, or no anticipated movement.
2. **The PMA judges price, not the hourly label.** In `pma/evidence.py`, the hourly ranging classification is context only. It never sets or overrides the movement status. The status comes only from tick and M5 price behaviour against that movement's own origin, invalidation and destination.
3. **Risk/reward.** The planned R:R (from the existing formula) is kept separate from the forward R:R still available at decision time. When the destination has already been reached or passed, the record says "destination reached" and gives no forward reward. When the movement is invalidated, it says "invalidated" and gives no R:R.

**Verification.** On the integrated engine path, decisions with recording on are identical to recording off, compared field by field on a replay week.

**Demonstration.** The full anticipate-first sequence runs through the integrated engine: STP first, then each active strategy.

**Slow Grind.** The superseded Slow Grind hourly admission gate (SLOW_GRIND_HOURLY_STRUCTURE, c74204f, merged in the release candidate at e3c62aa) is removed at the next material integration into the release candidate. Slow Grind recovery continues from the approved 8 November implementation (dc84a68).
