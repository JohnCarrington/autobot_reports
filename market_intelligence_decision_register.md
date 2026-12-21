# Market intelligence programme: decision register

**Maintained file.** Each entry records the decision, who made it, when, and its status. Entries are never deleted.
A change is a new entry that refers to the old one. The roadmap is `market_intelligence_roadmap.md`.
**Last updated:** Monday 14 December 2026 (RST-02 and E-1..E-6: entry controls decided; ACT-ST, DEP-STPZ and RST-01 preserved).

**Read first:** `autobot_functional_configuration_matrix.md` is the reconciled view of every feature, switch and control: approved, implemented, deployed, enabled and operational. Every AutoBot session reads it before any substantive analysis, recommendation or change (GOV-01).

Status values:
- **Decided:** the owner's decision or instruction.
- **Proposed:** awaiting the owner.
- **Carried forward:** an earlier decision that this programme keeps.

## Programme decisions

| ID | Date | Decision | By | Status |
|---|---|---|---|---|
| PD-01 | 8 Dec 2026 | A six-phase programme: (1) market context and timeframe hierarchy, (2) price journey and projected destination, (3) market classification and transitions, (4) strategy admission, (5) intelligent trade management, (6) exhaustion and reversal integration | Owner | Decided |
| PD-02 | 8 Dec 2026 | Develop the existing Market Analyser; no new governing component | Owner | Decided |
| PD-03 | 8 Dec 2026 | STP stays an independent trading strategy. STP directional authority and C2 structural alignment stay disabled | Owner | Decided |
| PD-04 | 8 Dec 2026 | Keep the existing profitable trading behaviour; reuse the analysis already built | Owner | Decided |
| PD-05 | 8 Dec 2026 | No wholesale redesign, no speculative trading restrictions, no profitability backtesting, no parameter optimisation | Owner | Decided |
| PD-06 | 8 Dec 2026 | Begin Phase 1 only. Later phases need approval. Do not change production | Owner | Decided |
| PD-07 | 8 Dec 2026 | Keep the roadmap, phase status and this register in the reports repository, on main | Owner | Decided |
| PD-09 | 8 Dec 2026 | **Ranging-market requirements RB-1 to RB-6** (roadmap): recognise and keep the range boundaries; sell at resistance after rejection; buy at support after rejection; moves within the range are not new trends; no trend-continuation trades merely because price moves toward the opposite boundary; recognise genuine breakouts. This morning's two sells (Tue 8 Dec 07:45) and Monday 7 December's trades are functional acceptance examples for Phases 3 and 4. The completed implementation must prevent this type of entry while preserving legitimate trend trading. No separate admission mechanism; no production change now | Owner | Decided |
| PD-08 | 8 Dec 2026 | **Integration requirement.** No observation-only or shadow-mode capability that is never integrated into trading. Phase 1 is the foundation of the improved Market Analyser, built so later phases consume its context in trading decisions. Temporary isolation during development and testing is acceptable; permanent observation-only operation is not. Every phase must improve how AutoBot trades in operation. No open-ended observation periods and no extra research or validation phases | Owner | Decided |

## Carried forward

These earlier decisions bound the programme. They are recorded here so that they are not reopened by accident.

| ID | Date | Decision | Status |
|---|---|---|---|
| CF-01 | 27 Nov, 1 Dec 2026 | STP Stage B authorisation (`STP_AUTHORISES_ENTRIES`) off in production | Carried forward (PD-03) |
| CF-02 | 2–5 Dec 2026 | C2 STP structural alignment not active; architecture-coherence switches preserved but off (PD-1 to PD-5 of 5 Dec) | Carried forward (PD-03) |
| CF-03 | 7 Dec 2026 | STP structural trades its own zones (`STRATEGY_STP_STRUCTURAL` on); it has no authority over other strategies | Carried forward |
| CF-04 | 6 Dec 2026 | The structural classification recorder is observe-only (`STRUCTURE_OBSERVE` on); nothing in trading reads it | Carried forward |
| CF-05 | 16 Nov 2026 | The live demo is the judge of the owner's ideas. Replays only check that code does what was said, on named trades | Carried forward (PD-05) |

## Phase 1 proposals (submitted 8 Dec 2026)

Document: `phase1_market_context_timeframes_20261208.md`.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P1-D1 | Adopt the timeframe hierarchy and layer rules: daily for location, 4-hour for the journey's direction, hourly for swing structure and regime, 5-minute for the state within it, tick for execution | Yes | Approved (owner, 8 Dec) |
| P1-D2 | Build the persistent Market Context in the Market Analyser (`analyser/context.py`), observe-only, behind `MARKET_CONTEXT_OBSERVE` (off if left out), carrying the higher layers across restarts and the weekly open | Yes | Approved, amended by PD-08 (see P1-D2a) |
| P1-D3 | Read STP's existing 4-hour calculations as context only, without STP's opportunities, lifecycle or authority | Yes | Approved (owner, 8 Dec) |
| P1-D4 | Hourly corrections decided by hourly structure, independent of the analyser's 5-minute calls (H-1) | Yes | Approved (owner, 8 Dec) |
| P1-D5 | Equal swings within the existing 3-pip rule (H-2) and failed-breakout extremes (H-3): in Phase 1 or deferred to Phase 3 | In Phase 1 | Approved as recommended: in Phase 1 (owner, 8 Dec) |
| P1-D6 | Functional acceptance criteria FAC-1 to FAC-14 as Phase 1's completion test | Yes | Approved (owner, 8 Dec) |
| P1-D7 | The four inert `.env` lines (`ANALYSER_USES_HOURLY`, `HOURLY_READ`, `ANALYSER_GOVERNS_ALL`, `TREND_STILL_GOING`): annotate or remove (owner's housekeeping) | Annotate or remove at the next planned restart | Open: the owner's housekeeping; nothing done |

## Phase 1: amendments and implementation decisions (8 Dec 2026)

| ID | Decision | By | Status |
|---|---|---|---|
| P1-D2a | P1-D2 amended by PD-08. The Market Context is part of the Market Analyser's live path, not a separate observer: the price service works it out after the market states and **before** the trading engine on every new 5-minute candle, publishes it for trading (`analyser.context.current()`; `context_at()` in replays) and records it. The switch is `MARKET_CONTEXT` (not `..._OBSERVE`), off if left out, for development and testing only. The proposal's "own low-priority process" is withdrawn: the engine must be able to read the context on the same candle | Owner (PD-08); implemented | Decided |
| P1-I1 | H-1 rule: inside an established hourly trend, a correction starts on a finished hourly close beyond the hourly Bollinger middle band against the trend, and ends on a close back on the trend's side or price beyond the trend's last swing. This is STP's own correction rule; there is no new number | Claude, under P1-D4 | Implemented; for the owner's review |
| P1-I2 | Persistence anchor: the hourly layer is always worked out from the open of the **previous** trading week, so a restart, a replay and an unbroken run agree across the weekly open | Claude, under P1-D2 | Implemented; for the owner's review |
| P1-I3 | Barriers are the planner's **Major and Moderate** zones; Minor zones are left out. Changes to the barrier layer are journalled at the hourly re-plan only. Price moving in and out of a zone shows in `current.json`, not as a change | Claude, under P1-D1 | Implemented; for the owner's review |
| P1-I4 | Acceptance criteria made precise against the real zone map, with no change of intent. FAC-8: the Major zone above at Friday 14:00 is 12989.9–13000 (5.7 pips away); the 13007.6–13018 zone lies beyond it, within 30 pips. FAC-11: at the 08:40 close, price 13019.5 was 1.5 pips above the 13007.6–13018 zone, inside the existing 3-pip touch distance | Claude | Implemented |
| P1-I5 | Cost in the price service: about 0.15 s per 5-minute candle and about 1.8 s once an hour for the re-plan (measured under load), before the engine takes the candle. If Phase 4 needs a faster candle path, the hourly re-plan can move to a background thread without changing results | Claude | Recorded |
| P1-D8 | Phase 1 is **not deployed separately**: there is no benefit in restarting production for a capability that has no influence over trading. Phase 1 is marked built and functionally verified, awaiting integration; it goes live with the first trading consumer (Phase 4 or 5). Supersedes the deployment step in `phase1_implementation_20261208.md` section 5 | Owner | Decided |

## Phase 2 decisions (submitted and approved 8 Dec 2026)

Document: `phase2_price_journey_design_20261208.md`. The owner directed the Phase 2 design on 8 December 2026: it
builds on the Phase 1 context, reuses existing analysis, and has no recorder, shadow mode or observation period.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P2-D1 | Adopt the journey definitions J-1 to J-10, with two journeys (the active hourly journey inside the 4-hour journey) | Yes | Approved (owner, 8 Dec) |
| P2-D2 | Destinations by the planner's existing rule (intermediate, primary = first Major, extended = second Major), plus the 4-hour invalidation as the structural limit for a journey against the 4-hour direction; no distance or ADR limit | Yes | Approved (owner, 8 Dec) |
| P2-D3 | Arrival by the existing 3-pip touch rule; continuation and rejection by 2 finished 5-minute closes beyond the far or near edge; invalidation by an hourly close 3 pips beyond the origin | Yes | Approved (owner, 8 Dec) |
| P2-D4 | A same-direction confirmation after a pause or rejection resumes the same journey (keeps its origin and the zone's test count) | Yes | Approved (owner, 8 Dec) |
| P2-D5 | The journey is part of the Market Context, with no switch, file or process of its own; it goes live with Phase 1 and the first Phase 4 or 5 consumer | Yes | Approved (owner, 8 Dec) |
| P2-D6 | P2-FAC-1 to P2-FAC-10 as Phase 2's completion test | Yes | Approved (owner, 8 Dec) |

## Phase 2: implementation decisions (8 Dec 2026)

Document: `phase2_implementation_20261208.md` §3 and §4.

| ID | Decision | By | Status |
|---|---|---|---|
| P2-I1 | The primary destination is the first Major zone not yet behind price: ahead of it **or containing it** (Friday 13:35: the continuation ended inside the next zone). The 4-hour journey keeps the planner's "wholly ahead" | Claude, under P2-D2 | Implemented; for the owner's review |
| P2-I2 | Rejection: after arrival, 2 closes back beyond the near edge **outside the 3-pip arrival distance**. Without it, a touch from just below followed by closes just below would read as a rejection (Mon 08:10). Monday's rejection is therefore 09:40, not 09:25 | Claude, under P2-D3 | Implemented; for the owner's review |
| P2-I3 | Continuation counts closes beyond the far edge whether or not the journey was marked as arrived (price can cross a zone in one candle or after a rejection) | Claude, under P2-D3 | Implemented; for the owner's review |
| P2-I4 | An hourly false breakout sets REJECTED at the range boundary but does not cancel the destination's own arrival, continuation or rejection | Claude, under P2-D1 | Implemented; for the owner's review |
| P2-I5 | Start-up time: the journey's arrivals and rejections are worked out again from its creation (38 s on Monday 10:00, during Friday's journey). Options: (a) accept, (b) resume from `current.json` | Owner: (a) | Decided (owner, 8 Dec): accept the start-up time |

## Phase 3 decisions (submitted and approved 8 Dec 2026)

Document: `phase3_classification_transitions_design_20261208.md`.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P3-D1 | Adopt the regimes and rules R-1 to R-6 (hourly layer decides the family, the journey refines it, the 4-hour journey qualifies it, the 5-minute state is timing only; every transition carries its cause) | Yes | Approved (owner, 8 Dec) |
| P3-D2 | Inside RANGING, arrivals and rejections at an edge do not change the regime | Yes | Approved (owner, 8 Dec) |
| P3-D3 | Publish the R-7 map to the five state names as a proposal for Phase 4 | Yes | Approved (owner, 8 Dec) |
| P3-D4 | Q1, Q2 covered; Q3, Q4 withdrawn (PD-08); S1–S4 superseded; F-7 resolved for classification | Yes | Approved (owner, 8 Dec) |
| P3-D5 | P3-FAC-1 to P3-FAC-8 as Phase 3's completion test | Yes | Approved (owner, 8 Dec), including P3-FAC-9 to P3-FAC-12 (confirmed by the owner) |

## Phase 4 questions recorded early (8 Dec 2026)

| ID | Question | Context | Status |
|---|---|---|---|
| P4-Q1 | Do the ranging-market requirements apply to **STP structural**'s own entries? | One of this morning's two sells was STP structural, selling its own SELL zone 12989.9–13000.9 after a confirmed rejection, at mid-range by the regime. On 7 December the owner decided STP structural is not governed by the analyser's state (D-10; it has its own direction model; CF-03). Applying RB-2 to it would give the analyser's regime a say over STP's own entries. That reverses D-10 for STP structural; it does not give STP authority over others (PD-03) | ~~Decided (owner, 8 Dec): the ranging-market requirements apply to all strategies, including STP structural.~~ **Superseded by P-STP-IND (owner, 8 Dec): the owner reversed this decision as an error. STP structural is independent of the Market Intelligence programme.** (Live on `d210374`/`7a19335` until the consolidated release is deployed.) |
| P4-Q2 | Consequence of RB-5: refusing trend continuation inside a confirmed range also refuses winners like Mon 06:20 and 08:02 (EMA pullback) and Fri 4 Dec 01:08 (slow grind) | Stated by the owner's requirement; recorded so it is visible | Noted |
| P4-R1 | Requirements for the Phase 4 admission methodology (owner, 8 Dec): in a confirmed ranging market, a SELL must be associated with rejection at the range's **resistance boundary** and a BUY with rejection at its **support boundary**; the entry must still be appropriately positioned relative to that boundary (**do not chase price after rejection**); moves within the range are not new trends; genuine breakouts stay tradable. The precise method uses the existing structural analysis, **not arbitrary distance thresholds**. It must not reinstate STP directional authority, C2 structural alignment, or universal restrictions on legitimate trend trading | Owner | Decided: to be designed in Phase 4 |

## Phase 4 decisions (submitted and approved 8 Dec 2026)

Document: `phase4_strategy_admission_design_20261208.md`.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P4-D1 | Strategy groups: continuation (slow grind, EMA pullback, breakout, Asian range breakout); rejection (range trade, level reversal, both bounces, session sweep, New York open reversal, STP structural) | Yes | Approved (owner, 8 Dec) |
| P4-D2 | RANGING: continuation refused; a rejection strategy needs the latest edge event at its boundary (testing or rejected) and an entry in the band before the first inner Major/Moderate zone (else the rejection's own close) | Yes | Approved (owner, 8 Dec) |
| P4-D3 | The same rule at a journey's destination (AT BARRIER, REVERSAL RISK); beyond the ranging requirement | Yes (the owner may limit Phase 4 to RANGING) | Approved (owner, 8 Dec) |
| P4-D4 | No regime reason in TREND, EMERGING, CORRECTION, UNKNOWN or without context | Yes | Approved (owner, 8 Dec) |
| P4-D5 | Keep the existing 5-minute state check beside the regime's reasons | Yes | Approved (owner, 8 Dec) |
| P4-D6 | REGIME_ADMISSION switch (off if left out), needs MARKET_CONTEXT; Phases 1–4 deployed together on a separate request | Yes | Approved (owner, 8 Dec) |
| P4-D7 | P4-FAC-1 to P4-FAC-9 as Phase 4's completion test | Yes | Approved (owner, 8 Dec) |

## Phase 5 decisions (submitted and approved 8 Dec 2026)

Document: `phase5_trade_management_design_20261208.md`.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P5-D1 | M-1: record each trade's premise, destination and invalidation at entry from the admission context | Yes | Approved (owner, 8 Dec) |
| P5-D2 | M-2: at arrival at the destination, half close plus break-even (alternative: break-even only) | Yes (half close plus break-even) | Approved (owner, 8 Dec) |
| P5-D3 | M-3 and M-4: close on rejection at the destination and on the premise's invalidation | Yes | Approved (owner, 8 Dec) |
| P5-D4 | M-7: STP structural keeps its own exits, outside Phase 5 | Yes | Approved (owner, 8 Dec) |
| P5-D5 | REGIME_MANAGEMENT switch (off if left out), separate from REGIME_ADMISSION, needs MARKET_CONTEXT; deployment requested separately | Yes | Approved (owner, 8 Dec) |
| P5-D6 | P5-FAC-1 to P5-FAC-9 as Phase 5's completion test | Yes | Approved (owner, 8 Dec) |

## Phase 6 decisions (submitted and approved 8 Dec 2026)

Document: `phase6_exhaustion_reversal_design_20261208.md`.

| ID | Question | Recommendation | Status |
|---|---|---|---|
| P6-D1 | X-1: the 4-hour journey gets the Phase 2 confirmations (J-6 to J-8), used in admission (continuation into its destination waits) and management (its destination for a journey trade with no hourly one) | Yes | Approved (owner, 8 Dec) |
| P6-D2 | X-2: break-even on a developing reversal against a journey trade in profit (alternative: close) | Yes (break-even) | Approved (owner, 8 Dec): break-even |
| P6-D3 | No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold), on the 4–6 Dec evidence | Yes | Approved (owner, 8 Dec) — **amended 16 Dec (owner):** STP (C3) exception, wording in `stp_projection_techniques_earliest_route_20261216.md` §9; unchanged for C1/C2 |
| P6-D4 | The termination recorder: (a) keep it as research outside the programme until the owner reviews it, or (b) stop it | (a) | Approved (owner, 8 Dec): (a) keep it as research outside the programme |
| P6-D5 | Switch: inside REGIME_ADMISSION / REGIME_MANAGEMENT, or its own REGIME_EXHAUSTION (off if left out) | Its own switch | Approved (owner, 8 Dec): own switch REGIME_EXHAUSTION |
| P6-D6 | P6-FAC-1 to P6-FAC-7 as Phase 6's completion test | Yes | Approved (owner, 8 Dec) |

## Phase 6 deployment (8 Dec 2026)

| ID | Decision | By | Status |
|---|---|---|---|
| P6-DEP | Phase 6 is complete, awaiting deployment (`9fa2f58`), and is not deployed separately. RT-1 to RT-3 (approved in another session) take priority. Integrate both branches with every approved function and independent switch kept, conflicts resolved without unrelated changes. Run the combined technical and functional acceptance tests and the full suite, then present one consolidated deployment request. No additional research, backtesting or unrelated development | Owner | Decided |

## STP structural independence (8 Dec 2026)

| ID | Decision | By | Status |
|---|---|---|---|
| P-STP-IND | **Supersedes P4-Q1.** The owner reversed P4-Q1 as an error. STP structural stays independent of the Market Intelligence programme, the range trading corrections included: no regime-based admission (Phase 4), no range-boundary or entry-band restriction by the Market Analyser, no Phase 5 trade management, no Phase 6 exhaustion or reversal restriction, no RT-1, RT-2 or RT-3 intervention. It keeps its own recommendation, rejection confirmation, entry-zone, invalidation, stop, target and trade-management rules, and the account-wide risk, news and trading-hours controls. STP has no directional authority over other strategies (STP_AUTHORISES_ENTRIES and C2 stay off). Every other strategy stays subject to the approved rules. In the consolidated release, with technical and functional tests showing STP structural trades whatever the analyser's classification. No change to STP's own methodology, no unrelated change, no backtest, no separate deployment | Owner | Decided; implemented on `market-context-phase1` for the consolidated release |


## Range trading corrections (8 Dec 2026)

Document: `range_trading_corrections_design_20261208.md`. They follow the 8 Dec investigation into no trades after the
Phase 5 restart. Built on branch `range-trading-corrections`, from `7a19335`. They are kept separate from Phase 6, then
integrated into the consolidated release (P6-DEP).

| ID | Question | Recommendation | Status |
|---|---|---|---|
| RT-D1 | RT-1: in a confirmed range (regime RANGING), A-2 replaces the 5-minute state table for the rejection strategies; unchanged in every other regime and with no context (revises P4-D5 for RANGING only) | Yes | Approved (owner, 8 Dec) |
| RT-D2 | RT-2: the range trade also enters at the next candle's open after the regime's confirmed edge rejection, once per edge test, never sent late, subject to every existing admission and execution check | Yes | Approved (owner, 8 Dec) |
| RT-D3 | RT-3: the band never ends inside the edge's own reach (the rejection line) | Yes, in A-2 and A-3 | Approved (owner, 8 Dec) **for ranging markets only**: not at journey destinations |
| RT-D4 | One switch each, off if left out, each needing REGIME_ADMISSION: RANGE_REGIME_TIMING, EDGE_ENTRY, EDGE_REACH | Yes | Approved (owner, 8 Dec) |
| RT-D5 | RT-FAC-1 to RT-FAC-9 as the completion test | Yes | Approved (owner, 8 Dec), with **executable prices**: the offer for a buy, the bid for a sell, spread included. Today's 15:15 buy is 12986.7, not 12985.8. The edge entry's band is checked at its executable price |
| RT-D6 | The range trade's Bollinger-band exit against its structural destination (O-1) | Design separately | Approved (owner, 8 Dec): a separate design, **not to be implemented until separately approved** |
| RT-REQ | Preserve the approved refusals of Tue 07:45 and Tue 09:22; keep the protections against chasing, mid-range entries and trend continuation inside a range; keep trend trading outside confirmed ranges; no unrelated refactoring, features, backtests, optimisation or production changes | Owner | Decided (8 Dec). **Interaction with P-STP-IND:** on `range-trading-corrections` the Tue 07:45 and 09:22 refusals hold, the STP structural ones by Phase 4 itself. RT never intervenes on STP structural (guard added for P-STP-IND). Under P-STP-IND, the consolidated release admits the two STP structural entries (07:45 sell, 09:22 buy); the 07:45 level reversal sell stays refused. Raised with the owner |
| P-STP-IND-C | **Confirmed (owner, 8 Dec).** P-STP-IND supersedes P4-Q1 and every earlier acceptance criterion concerning STP structural admission, in both development sessions and the consolidated release. The Tuesday 07:45 and 09:22 STP structural entries are permitted under STP's own rules; the 07:45 level reversal SELL stays refused. STP structural is independent of Phases 1–6 and RT-1 to RT-3 and keeps its account-wide safety controls. Merge approach approved: RT must not bypass Phase 6's applicable 4-hour destination checks for other strategies; STP structural is unaffected by every Market Intelligence and range-correction switch; both sessions review the resolved conflicts; all acceptance criteria and the full suite must pass; then one consolidated deployment request. No other development or deployment without approval | Owner | Decided |

### Range trading corrections: owner's follow-up (8 Dec 2026)

| ID | Decision or issue | By | Status |
|---|---|---|---|
| RT-STP | P-STP-IND applies to the range trading corrections and supersedes the P4-Q1 acceptance criteria. Consolidated release outcomes: **Tue 07:45 level reversal SELL refused; Tue 07:45 STP structural SELL and Tue 09:22 STP structural BUY permitted under STP's own rules.** RT-1 to RT-3 never act on STP structural (guard `strategy == STP_STRUCTURAL`, to become INDEPENDENT_OF_MARKET_INTELLIGENCE in the integration). RT-FAC-4 on the RT branch: the level reversal refused at chart and executable prices, and RT leaves the STP verdict unchanged. The merged tree asserts both STP admissions | Owner | Decided (8 Dec) |
| RT-OI-1 | **Outstanding issue:** only the range trade's edge entry (RT-2) checks the band at its executable price (offer for a buy, bid for a sell). Every other strategy's band is checked at its chart (sell) entry price, as Phase 4 approved. Applying executable prices to them would turn the approved Mon 13:15 bounce 5m buy admission (12987.1, about 12988.6 at the offer) into a refusal | Owner | Not to be extended at this stage; recorded as outstanding |
| RT-O1 | The range trade's 5-minute opposite-band exit before its structural destination (O-1; today's 15:15 buy closed at 13001.9 in the 15:55 candle, before the 13010.5 arrival) | Owner | Separate design (RT-D6); **not part of this release** |
| RT-INT | RT-1 to RT-3 are integrated with Phase 6 by the Phase 6 session. RT must not bypass Phase 6's applicable 4-hour destination checks (X-1) for other strategies. STP structural must be unaffected by every Market Intelligence and RT switch. Both sessions review the resolved conflicts. All acceptance criteria and the full suite must pass. Then one consolidated deployment request | Owner | Decided (8 Dec) |

## Consolidated deployment and freeze (8 Dec 2026)

| ID | Decision | By | Status |
|---|---|---|---|
| CONS-DEP | Deploy the consolidated release `f01367a` (Phase 6, P-STP-IND, RT-1 to RT-3) with `REGIME_EXHAUSTION`, `RANGE_REGIME_TIMING`, `EDGE_ENTRY` and `EDGE_REACH` on. Every existing setting kept; rollback tag and `.env` backup | Owner | **Done: LIVE since 22:02:49 UTC**, post-deploy checks passed (`deployment_request_consolidated_20261208.md` §7) |
| FREEZE | Once verified, development is frozen. The 9 December priority is actual IG DEMO trading performance: profitability in pips and pounds, entry and exit quality, opportunities taken and missed, profit retention, range and trend behaviour, and STP structural's independent performance. Outstanding issues are recorded, not implemented. No additional architectural development, observation-only stages, profitability backtesting, parameter optimisation, new restrictions or unrelated refactoring without explicit approval | Owner | **In force from 8 Dec 22:20 UTC** |
| P-TREND-IND | **Approved (owner, 9 Dec): C-1 with its own switch, S-0.** Behind `TREND_STRATEGIES_INDEPENDENT` (off if left out): slow grind, EMA pullback, breakout and Asian range breakout are exempt from the regime's admission (Phase 4 A-1/A-3, Phase 6 X-1) and get no premise, so no Phase 5/6 management. Supersedes P4-D1 and the Phase 5/6 premise rules **for the continuation group only, while the switch is on**. They keep their own entry rules, the 5-minute state table (S-0: unchanged), the direction rule, their own exits and the account-wide controls. Range and rejection strategies, RT-1 to RT-3 and STP structural (P-STP-IND) unchanged. A change approved under the freeze; proposal trend_strategies_exemption_proposal_20261209.md | Owner | Approved; built on branch trend-strategies-independent (from f01367a); deployment needs approval |

### Outstanding at the freeze (recorded, not to be implemented)

| ID | Issue |
|---|---|
| RT-OI-1 | Only RT-2's edge entry checks the band at its executable price; every other strategy is checked at its chart entry price, as Phase 4 approved. The owner decided not to extend this at this stage |
| RT-O1 | RT-D6, design only: the range trade's 5-minute opposite-band exit can close an edge trade before its structural destination |
| OI-START | Restart cost: the context's start-up pass took 112 s, so the candle being formed at the restart is lost (a recorded gap and an alert at every restart) |
| OI-LIVE-1 | No Phase 5 or Phase 6 structural trade-management action has happened live yet. Each new path's first live case is still to be confirmed: Phase 5/6 actions, Phase 6 refusal, RT-1 idea, edge entry, RT-3 band, STP structural "not applied" |
| OI-NGINX | Pre-existing: the dashboard lacks CSP/X-Frame headers; the tested installer awaits the owner's sudo |
| OI-STREAM | Pre-existing: price-stream resilience design rev 2 awaits the owner's decisions |
| OI-RECORDER | The termination recorder continues as research outside the programme (P6-D4) |

## Governance (14 Dec 2026)

| ID | Date | Decision | By | Status |
|---|---|---|---|---|
| GOV-01 | 14 Dec 2026 | **Functional and configuration matrix.** `autobot_functional_configuration_matrix.md` is maintained as the definitive cross-reference between approved functionality, implementation, deployment, configuration and operational behaviour. Every AutoBot session reads it and follows its references before substantive analysis, recommendations or functional change. Every approved functional change, configuration change, deployment or rollback updates it. Before a deployment, the proposed configuration is reconciled against it, with every approved control that would be off listed in the request; after a deployment, the running configuration is verified and the matrix updated. A rollback does not withdraw an approved decision. Approved decisions are not reopened without new evidence and explicit owner approval. The pre-deployment reconciliation overlaps forensic-audit item O-4 (switch-vs-decision checklist); O-1 to O-3 stay open for the owner | Owner | Decided; matrix created 14 Dec 2026 (reconciled against `f8760c0`) |

## Restoration of approved controls (14 Dec 2026)

| ID | Date | Decision | By | Status |
|---|---|---|---|---|
| RST-01 | 14 Dec 2026 | Restore two approved controls switched off by the 6 Dec restoration R (forensic audit O-1, O-2; matrix DX-01, DX-02): `OPPOSITE_POSITION_RULE=all` (rule 12, Option A of 3 Dec), **LSR and Momentum included**, STP structural's exemption kept in both directions (D-10); `EMERGING_LADDER=on` with all existing applicability and exemptions. No code change, no other configuration change, no STP zone-entry deployment | Owner | **Done: LIVE since the owner's restart at 20:09:26 UTC** on `f8760c0` (PID 2214063); record `deployment_record_rule12_ladder_20261214.md`. Operational status UNVERIFIED until live action is recorded |
| D-22 | 14 Dec 2026 | LSR/Momentum integration question D-22 (`lsr_momentum_integration_review_20261211.md`): does rule 12 apply to LSR and Momentum? **Yes**: both are refused an entry opposite any open bot position (except STP structural's), and their positions refuse other strategies' opposite entries | Owner | **Resolved** (RST-01) |

## STP zone-entry deployment (14 Dec 2026)

| ID | Date | Decision | By | Status |
|---|---|---|---|---|
| OD-Z1..Z9 | 14 Dec 2026 | The STP structural executor redesign decisions (`stp_zone_entry_implementation_20261214.md` rev 3, `d146510`): Z1 5-minute departure = independent visit; Z2 30-second broker retry, eligibility every tick; Z3 3-pip minimum zone width at the planner, own switch, off; Z4 Bollinger exception with new extreme; Z5 suspension only when both sides eligible, validity first; Z6 oldest lineage first; Z7 first fresh eligible tick; Z8 exact destination with the zone entry; Z9 legacy executor kept until the replacement is verified on DEMO | Owner | Decided (14 Dec); implemented in `6fb56da` |
| DEP-STPZ | 14 Dec 2026 | Deploy `6fb56da` with `STP_STRUCTURAL_ZONE_ENTRY=on`, `STP_EXACT_DESTINATION=on`, `STP_ZONE_ENTRY_VISIT_DEPARTURE=on`, `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION=on`, `STP_MINIMUM_ZONE_WIDTH=off`; preserve `OPPOSITE_POSITION_RULE=all`, `EMERGING_LADDER=on`, every approved exemption and every other setting; any rollback preserves RST-01 | Owner | **Done: LIVE since the owner's restart at 20:36:49 UTC** (PID 2214924); record `deployment_record_stp_zone_entry_20261214.md`. Enabled; live operation UNVERIFIED until the first zone entries on DEMO (OD-Z9) |

## Analyser completion (14 Dec 2026)

| ID | Date | Decision | By | Status |
|---|---|---|---|---|
| ACT-ST | 14 Dec 2026 | Activate ST-1/ST-2 (`ANALYSER_SLOW_TREND=on`), on hold since 9 Dec, as recommended by `analyser_completion_dx04_dx12_20261214.md` (smallest coherent configuration). No other switch changed | Owner | **Done: LIVE since the owner's restart at 20:54:58 UTC** (PID 2215892); record `deployment_record_slow_trend_activation_20261214.md`. Live operation UNVERIFIED |
| (open) | 14 Dec 2026 | Same report, items 2–4: record `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_TREND_HOLDS_TO_100EMA` as approved, retained off by decision; P2 stays off; S-A not acted on | – | **Not decided** (the owner approved item 1 only). The three remain approved, not enabled (DX-04) |

## Entry controls DX-03 / DX-05 (14 Dec 2026)

Review: `dx03_dx05_entry_controls_review_20261214.md`. All decided by the owner, 14 Dec 2026, as recommended.

| ID | Control | Decision | Status |
|---|---|---|---|
| E-1 / RST-02 | Rule 3, counter-trend tiring (`COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING`, `COUNTER_TREND_HOURLY_CONFIRMED`) | **Restore** (approved 23–24 Nov; off since the 6 Dec R package) | `.env` set on 21:09:31 UTC; live from the owner's restart (`deployment_record_rule3_entry_controls_20261214.md`) |
| E-2 | `EMA_PULLBACK_TREND_ONLY` | **Retained off by decision** (remains approved, not withdrawn) | Off |
| E-3 | `EMA_PULLBACK_NO_R3_S3` | **Retained off by decision** | Off |
| E-4 | `EMA_PULLBACK_SLOPE_DIRECTION` | **Withdrawn: superseded** by the unconditional signed hourly slope restored 6 Dec. Code not removed | Off |
| E-5 | `RSI_STRETCH`, `TREND_DAY_RSI_OFF` | **Retained off by decision** | Off |
| E-6 | `HOURLY_CONTEXT` (rule 1) | **Withdrawn: superseded** by Phase 4 regime admission (rejection strategies) and contrary to P-TREND-IND (continuation strategies). Code not removed | Off |

## STP observed-extreme reference, Bi (15 Dec 2026)

Investigation: `stp_recommendation_generation_investigation_20261215.md` (`76f370f`). Implementation:
`stp_observed_extreme_implementation_20261215.md`. Owner's decisions of 15 Dec 2026.

| ID | Decision | Implementation status | Deployment status |
|---|---|---|---|
| STP-Bi | **Approved.** While price is beyond the last confirmed 4-hour swing on a plan's side, the observed extreme since that swing is the reference for reachability (UNLIKELY, amends D-14 / design §9.2 item 7 in that case only) and for the 4-hour structure-break invalidation (amends ARCH §10.2's reference in that case only). Symmetric for BUY and SELL. Swing confirmation, direction, structure and condition unchanged; the observed extreme is never a confirmed swing. Supersedes, while the switch is on, the expected "no BUY proposal" result of the integration design §14.2 (24 Nov 00:00–09:00) | Built: `STP_OBSERVED_EXTREME_REFERENCE` (off if left out), branch `stp-observed-extreme-20261215` `3480bdb`. Verified 16 Dec (`stp_observed_extreme_verification_20261215.md`): no failure in the integrated suite; three-week replay STP baseline +42.6 / Bi −57.5 pips. **Retained by the owner, 16 Dec 2026:** "Retain Bi. Historical replay performance is not grounds for abandoning an approved feature that addresses a genuine functional deficiency." Targeted STP investigation of three findings commissioned the same day (design behaviour vs implementation defect) | Not merged, not deployed, not activated |
| STP-Bi-fixed | **Approved.** Once a recommendation is published, its structure-break level stays fixed: it is not moved further away as price makes new extremes | Built (same switch): a same-identity re-plan keeps the published level whenever either level is an observed extreme; the re-plan's level is recorded outside the invalidation | As above |
| STP-A | Moderate primary destination: **not approved** (D-18 / OD-16 unchanged) | Not built | – |
| STP-C | Ranked alternative entry zones: **not approved** (D-16 unchanged) | Not built | – |
| STP-D1 | The destination-already-reached rule (D-1 correction, 18 Nov) stays as it is | Unchanged | – |

## Momentum big-news window (15 Dec 2026)

Incident: `momentum_news_spike_incident_20261215.md`. Investigation: `momentum_entry_methodology_exhaustion_20261215.md`.

| ID | Control | Decision | Status |
|---|---|---|---|
| D-18 (b) Momentum / MN-1 | The existing big-news no-opens window for **Momentum only** (`MOMENTUM_NEWS_NO_OPENS`) | **Approved by the owner, 15 Dec 2026.** No compulsory pre-news closure (Momentum stays in `NEWS_ALLOWED`). LSR keeps D-18 (a) unchanged | Built (`ecfaeca`), integrated with D-MI-1 as `5b5019e`; **deployment authorised 15 Dec** with the switch on; **live since the owner's restart at 08:54:37 UTC (PID 2229529, `5b5019e`)**; O UNVERIFIED until a live refusal (`deployment_record_momentum_news_20261215.md`) |

## Roadmap: profit retention and Market Analyser (15 Dec 2026)

Reports: `profit_retention_investigation_20261215.md`, `market_analyser_simplification_investigation_20261215.md`.

| ID | Control | Decision | Status |
|---|---|---|---|
| PR-2 | EMA pullback out of the emerging-trend ladder (`EMERGING_LADDER_EXCLUDES_EMA_PULLBACK`); ladder kept for every other eligible strategy; all other EMA pullback management kept | **Approved by the owner, 15 Dec 2026** | Built on `ema-pullback-ladder-opt-out-20261215` (on `5b5019e`), targeted tests pass; in tonight's integrated suite; not merged, not deployed, not activated (matrix ND-13) |
| PR-2b | Break-even at +15 alternative | **Deferred**, 15 Dec 2026 | Not built |
| P-3 (b), (c), (d) | Protection triggered by a change of market state (and variant d) | **Rejected**, 15 Dec 2026 | Not built |
| AN-1 | Combined P-2/PEC decision | **Retained as pending** | With the exhaustion session's P-2/PEC work |
| AN-2 | Emerging fade counted from the last new extreme (variant B) | **Deferred**, 15 Dec 2026 | Not built |
| AN-3 | Variants D (no flip) and A (ranging ends emerging) | **Rejected**, 15 Dec 2026 | Not built |
| AN-4 | Dead configuration lines out of the development templates only | **Approved**, 15 Dec 2026 | Checked: none in any tracked template; nothing to remove; production `.env` untouched (matrix DX-06) |
| AN-5 | Short overnight ND-01 one-way proof assessment (analyser-only) | **Approved**, 15 Dec 2026, not to interfere with scheduled testing | Done 15 Dec 17:15–17:18 UTC (brought forward by another session's accelerated lane A): `an5_nd01_one_way_proof_assessment_20261215.md`. Parity exact with the switch off. On, it lifts trend readings on trend days but also on range days (16→27%), newly refuses 1 trade and newly admits 6 (2 profit, 4 loss). Recommendation: keep ND-01 not deployed; owner decision AN-5-D1 |
| S-B, S-C, S-D (9 Dec) | Remaining M5 simplification proposals | **Closed as not pursued**, 15 Dec 2026 | S-E recorded as answered by C-1 + RT-1 |

## Master architecture roadmap (15 Dec 2026)

Document: `autobot_master_architecture_roadmap.md`.

| ID | Decision | By | Status |
|---|---|---|---|
| O-2 | Adopt the roadmap's component ownership (section 3) and one definition per timescale with no new classifier (section 7.2) as the rule every future research result follows: a successful result goes to its one owning existing component | Owner, 15 Dec 2026 | **Approved; in force** |
| O-1 | Record the five answers (regime, 5-minute state, live STP recommendations and invalidation, journey destination and remaining travel) in the existing idea and trade-open records, so the live demo can judge next-opportunity quality | Owner, 15 Dec 2026 | **Approved as recording only** (specification §10.1: read by no decision, no new calculation, own switch off if left out, byte-identical when off). Not built; matrix ND-14 |

## Exhaustion P-1/P-2 (15 Dec 2026)

Investigation: `exhaustion_continuation_reversal_investigation_20261215.md` (`f7889b8`). Implementation: `exhaustion_p1_p2_implementation_20261215.md`. Owner's decisions of 15 Dec 2026 (brief "AUTOBOT — EXHAUSTION IMPLEMENTATION"), not to be reopened in this work:

| ID | Decision | Implementation status | Deployment status |
|---|---|---|---|
| D-A | Option (i): continuation strategies stay independent of Market Intelligence (C-1 kept); develop the M5 analyser | nothing to build | – |
| P-1 | Approved: from consolidation, an emerging trend restarts only by a breakout or a qualifying rejection at a significant structural level (daily R2/R3/S2/S3, significant weekly S/R, previous day high/low, established hourly and 4-hour structural highs/lows); round numbers, daily pivot, R1, S1 not on their own | Built, switch `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` (off if left out), branch `analyser-exhaustion-p1-p2-20261215` (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree)). **Acceptance FAILs** (23 Nov 10:57; 14 Dec 19:25/19:38; 8 Dec slow trend): open decisions (weekly R1/S1; P-1 trade-off) | Not deployed; not active |
| P-2 | Approved in principle: ST-2 must not override genuine consolidation after a failed extension; existing machinery first; no new parameter without approval | Built, switch `ANALYSER_SLOW_TREND_FAILED_EXTENSION` (off if left out), same commit: ST-2 holds only a proved trend (the trend proof's failure = failed extension; no new number). Acceptance PASS. Scope wording to be confirmed by the owner | Not deployed; not active |
| P-1 (follow-up) | **Retained OFF; failed functional acceptance; not approved for activation** (owner, 15 Dec). The qualifying level list is agreed not to be the underlying problem | Code kept, off | Not active |
| P-1 (architecture, 16 Dec) | **Option (a) approved (owner, 16 Dec):** "Separate P-1 from the deployable P-2/PEC code, retaining its implementation, tests, documentation and decision history on a separate branch. This is not a withdrawal of P-1." Option (a): "Take P-1 (`analyser/structural_levels.py` and its hooks) out of the deployable P-2 + PEC commit and keep it OFF on a separate branch. P-2 and PEC do not use it." The architecture test is not amended | Separated. P-1 retained OFF on branch `analyser-p1-structural-restart-retained-20261216`, commit `c2e051d` (local, not pushed). **Commit-hook exception approved (owner, 16 Dec):** "The P-1 retention branch commit-hook exception was explicitly approved earlier today, for that one commit only. Record the approval and complete the commit." Only `c2e051d` skipped the hook; later commits on that branch run it. Deployable tree `stage1-deploy-20261216` (full suite running) | P-1 not active; P-1's decisions stand |
| W-4 one-way (16 Dec) | **Owner, 16 Dec:** "Progress the combined one-way proof (three-candle minimum plus option B) and P-2/PEC towards deployment readiness. Both address genuine functional deficiencies. The replay results are encouraging but are not the basis of the decision." Productionised as `ANALYSER_TREND_PROOF_ONE_WAY` (ND-01) with setting `one_way_min_candles` = 3 and switch `ANALYSER_TREND_PROOF_ONE_WAY_PROVISIONAL` (option B), all off if left out; `ANALYSER_PIVOT_TREND` stays off | Build in progress on the deployable tree | Not deployed, not activated |
| P6-D3 amendment (16 Dec) | **Approved in principle (owner, 16 Dec):** "Approve in principle the P6-D3 amendment permitting predictive use within STP. Provide the exact replacement wording for final approval." Proposed final wording in `stp_projection_techniques_earliest_route_20261216.md` §9. P6-D3 stays in force as written until the wording is approved | **Wording approved (owner, 16 Dec): "P6-D3 replacement wording is already approved."** In force from 16 Dec | – |
| STP projection step 0 (16 Dec) | **Owner, 16 Dec:** R1–R6 all in the first build, each with its own switch; swing basis = the projection recorder's method, with STP's own swings recorded beside it; reversal-extent model converted to plain production code, subject to numerical equivalence tests; middle estimate (q50). R1: "partial profit retention and protection of the remaining position are preferred" (mechanics to be presented). R2: "invalidation must remain structurally meaningful" (risk implications and controls to be proposed; no arbitrary distance). R3: DeMark "must be capable of contributing to actionable recommendations". R5: separate projection zones may generate recommendations, "not automatically subordinate[d]" (credibility method to be explained). R6: projections may influence actual destinations, "do not automatically choose the nearest" (credibility method to be explained). "Continue functional design independently of the validation research." | Design revision with the 4636e0f session; build after the owner approves the revised note and the P6-D3 wording | – |
| Projection B6 (16 Dec) | **Owner, 16 Dec:** "Approve validation of the frozen 70-hypothesis list following independent verification of the outstanding stage 4–6 calculations. Keep the final holdout period untouched." List frozen as `stage2/frozen_20261216/` (HYPOTHESES_DRAFT.md sha256 4c370550…, with code and SHA256SUMS); reports 588dca2 | Independent stage 4–6 verification **VERIFIED** 16 Dec (27 lines exact, stage 6 claim confirmed, no defect; `verify_s456_20261216/VERIFY.md`); V run started after the Stage 1 parity runs; H untouched | – |
| STP projection design 082760d (16 Dec) | **Approved (owner, 16 Dec):** "Approve the revised STP projection functional design 082760d, with the following decisions: A — Approve the proposed thirds and structural profit-protection mechanics. B — Approve R2-b with controls C1–C3. C — Select C4-b, constant monetary risk, rather than C4-a. Wider structural stops must not automatically increase financial exposure. D — Approve R3-1 and R3-4. R3-2 and R3-3 remain disabled unless separately authorised through Q2. E — Approve F7-c0. F — Approve the single shared ranking for structural and projection zones. G — Approve folding R4 into R6. H — Approve the three proposed numerical parameters for initial DEMO evaluation. I — P6-D3 replacement wording is already approved." Implementation instructed: "instruct the STP projection development session to commence implementation immediately." "No further design review is required unless implementation reveals a genuine unresolved functional or architectural issue." Amends, with each switch on: STRAT D-4 B, D-5, D-6, D-16, D-18/D-19, D-20 (traded-plan exit under R2-b), EC D-3 C (projected intermediate only), the ARCH zone-source rule, the "no Major: no recommendation" rule, fixed size_gbp_per_pip for STP Structural (C4-b). Q2 undecided: R3-2/R3-3 built off | Implementation started 16 Dec (15-Dec-sells session), branch from a81e9ce | Not deployed; deployment and DEMO activation need separate approval |
| STP projection R6 clarification (16 Dec) | **Approved (owner, 16 Dec):** "For corrective recommendations, destinations within the reversal-extent model's q90 range take precedence over destinations outside that range. Within the reachable group, retain the approved credibility ranking and existing distance tie-break. More distant destinations remain published as potential extended destinations, rather than being discarded. The q90 estimate is contextual to the anticipated corrective movement and must not be applied to established trend continuation recommendations." Also: "Confirm the broker's minimum stake and stake increment against the actual IG DEMO dealing rules before activation." (C4-b settings 0.5 / 0.01 £/pt are provisional; the only stored dealing-rules capture, 27 Sep 2026, gives GBPUSD minDealSize 0.03 with unit PERCENTAGE, which needs a fresh read) | Passed to the build session (082760d §2 R6 step 2 sort key: reach first for corrective plans) | Pre-activation check: broker minimum stake and step |
| STP projection S1 flip correction (16 Dec) | **Approved (owner, 16 Dec):** correct the S1 swing basis so a single wide hourly outside bar no longer makes the zigzag reverse on every following inside bar (seen 6 Dec 22:00–7 Dec 08:00 and 9 Dec 20:00–10 Dec 16:00). Owner's conditions: "Documents the precise cause and correction. Verifies that genuine swing reversals remain correctly identified. Compares the corrected and original projection outputs against the existing recorder evidence, identifying material differences. This is targeted functional verification, not a new research programme or profitability approval gate." Amends decision S1 (recorder swing basis) in its outside-bar handling only | Passed to the build session 16 Dec | – |
| Stage 1 deployment (16 Dec) | **Approved (owner, 16 Dec):** "All three Stage 1 deployment decisions are approved. 1. Deploy commit a81e9ce to production. 2. Enable all five features together using the seven approved configuration switches. P-1 remains off. 3. Resume new DEMO entries immediately following successful deployment and operational health checks." | `a81e9ce` (full suite 4,015 passed; trade parity identical, reports c5784ad) | **Deployed 16 Dec 20:33:25 UTC** (PID 17812), switches on: P-2, PEC, one-way, one-way provisional (min 3), PR-2, Bi, O-1; P-1 not in the code, pivot rule off. Health checks passed (commit, switches, broker login 20:36:58, stream, status fresh, 0 open trades, no reconcile alert, dashboard, O-1 field). **New DEMO entries resumed 20:42:18 UTC.** Undo tag `pre-deploy-stage1-20261216`; `.env` backup `/home/autobot/backups-env-pre-stage1-20261216.env` |
| STP projection S1 model inputs (17 Dec) | **Confirmed (owner, 17 Dec):** "Swing correction option A: apply everywhere." The corrected swing rule feeds the Fibonacci levels and the reversal-extent model inputs. Not to be reopened | Option A in the build `stp-projection-20261216`; commit in progress (its full-suite hook started 17 Dec 08:42 UTC) | Built, not deployed |
| STP projection candle history (17 Dec) | **Confirmed (owner, 17 Dec):** "Production projections use only production's own stored candle history, option A." Not to be reopened | As built (production store only; identical results on all 191 tested times) | Built, not deployed |
| Projection programme holdout (17 Dec) | **Approved (owner, 17 Dec):** "TDST holdout approved once independent scoring verification passes." H runs only for the 7 V-passing TDST lines (S2-23, 25, 28, 29, 31, 32, 33), and only after the independent verification of `tools/v_eval.py` returns VERIFIED | Verification started 17 Dec 08:41 UTC | Pending verification |
| STP Q1 (17 Dec) | **Option D preferred in principle (owner, 17 Dec):** "Present the detailed functional design without artificially relocating structural invalidation levels." | Design to be presented (`stp_four_design_questions_options_20261216.md` §Q1) | Design pending |
| STP Q2 (17 Dec) | **Options requested (owner, 17 Dec):** "Present the complete options and recommendations in the context of the new DeMark, TDST, Fibonacci and AB=CD capabilities. No activation of the dormant entry options yet." R3-2/R3-3 stay off | – | Options pending |
| STP Q3 (17 Dec) | **Closed (owner, 17 Dec):** "Close as addressed by R1 when enabled. Preserve existing behaviour when disabled." | No build needed: with R1 off, the existing exits are unchanged | Closed |
| STP Q4 (17 Dec) | **Option B approved (owner, 17 Dec):** "Freeze the relevant zone edge at the breakout." The OD-31 reclaim is tested against the edge that was broken, not an edge moved by a later re-plan | To be built on a branch, own switch, off if left out | Approved, build pending |
| STP projection stake settings (17 Dec) | **Decided (owner, 17 Dec):** "Do not change the stake configuration. Retain the existing £10 per point, £0.50 minimum and £0.01 increment. Preserve the previously approved C4-b design without modification." The broker DEMO read on 17 Dec (minDealSize 0.03 £/pt) is recorded as information only | `[stp_projection] min_stake_gbp_per_pip = 0.5`, `stake_step_gbp_per_pip = 0.01` unchanged | Settled |
| EMA Pullback immediate EMA21 cancel (17 Dec) | **Approved (owner, 17 Dec):** "The latest instruction to cancel immediately upon an adverse EMA21 crossing remains in force"; "Proceed with the authorised immediate EMA21 cancellation build" | Branch `ema-pullback-ema21-immediate-cancel-20261217` (from a81e9ce), switch `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS` off if left out; full-suite commit running 17 Dec | Not deployed |
| EMA Pullback restoration route (17 Dec) | **Decided (owner, 17 Dec):** "Proceed on the basis of R-B: targeted restoration of the correct strategy behaviour within AutoBot." "Intrabar arming and entry were fundamental requirements of the agreed specification. Changing this behaviour to accommodate the replay machinery was not authorised." "Retain all other explicitly approved functional decisions, including multiple trades, current trade management and end-of-day closure. Do not introduce alternative exit methods, a second trading engine or unnecessary additional configuration options." R-A and R-C not taken | Reports 9d4827f (broker reconciliation, provenance, options) | Settled |
| EMA Pullback intrabar design (17 Dec) | **Approved (owner, 17 Dec):** "Approve the EMA Pullback intrabar design with both safeguards" (design `ema_pullback_intrabar_restoration_design_20261217.md`, 02f8fc9): first tick at or beyond the 8 EMA line arms (once per candle per direction); entry on the first tick reaching it, touch candle included; per-tick order expire → cancel → enter → touch; 20 min from the touch tick; no late sending; tick-log rebuild at start-up; tick replay, adverse-first candle path where no ticks; one switch `EMA_PULLBACK_INTRABAR`; safeguards: triggering tick > 3 s old or > 2 pips beyond the entry refused (no switch). Price basis: bid kept (161 code unreadable) | Build started 17 Dec on top of the EMA21 cancel branch | Not deployed; deployment needs approval |
| STP projection deployment (17 Dec) | **Approved (owner, 17 Dec):** "Approve STP projection deployment with six switches; R6 option a" (activation request 6534fd4): `411f1b7` with STP_PROJECTED_INTERMEDIATE, STP_TDST_STOP, STP_DEMARK_EVIDENCE, STP_DEMARK_RISK_EXIT, STP_PROJECTION_ZONES, STP_PROJECTED_DESTINATIONS on; R3-2/R3-3 off; stake £10 / 0.5 / 0.01 unchanged. R6 reading (a): the q90 applies only when the reversal-extent model describes the corrective move the plan anticipates; record-only follow-up (decisions unchanged) | LIVE since 17 Dec 14:20:15 UTC on 411f1b7 (PID 60745, owner restart); undo tag pre-deploy-stp-projection-20261217 (a81e9ce); first live projection record 15:00 analysis (STP-GBPUSD-20261217-1500-185); R6 (a) fix on branch stp-r6-q90-leg-20261217, not deployed | Live |
| STP both hourly plans on the dashboard (17 Dec) | **Approved (owner, 17 Dec):** "Display both hourly STP plans on the dashboard, clearly identifying which was published and why the other was withheld." (proposal d9012af) | Build on a branch; deployment needs approval | Approved, building |
| Broker stop/TP closes and STP take-profit level (17 Dec) | **Approved (owner, 17 Dec):** "Implement option B for the false broker closure alert. Correctly recognise normal broker stop-loss and take-profit closures. Submit STP take-profit orders at the exact planned structural destination." (findings ecb6a6a) | Build on a branch; deployment needs approval | Approved, building |
| Opposing STP entries (17 Dec) | **Owner, 17 Dec:** "Leave opposing STP entry rules unchanged pending the directional investigation. Do not introduce a first-trade-wins restriction." (defect register Q3 stays open) | No change | Held |
| Tick-level directional assessment (17 Dec) | **Owner, 17 Dec:** "Do not build the recording-only mechanism yet. The four-week observation period is not approved." Research and design only: Momentum/LSR internal machinery, today's trades vs STP zone visits, combination with NMS principles (sustained pressure, deteriorating progress, failed extension, exhaustion, resumption, opposing emergence, consolidation vs resolution), assessable inside the STP zone, avoiding NMS weaknesses; "Do not simply reinstate NMS or translate its M5 indicators into tick-level equivalents." | Research | Open |
| EMA Pullback deployment (17 Dec) | **Approved (owner, 17 Dec):** "Approve EMA Pullback deployment with both switches on"; "EMA Pullback deployment with both switches enabled is approved, subject to successful completion of the integrated regression suite." Build: merge of d4cdc8f + 09686bf onto 411f1b7 (branch ema-pullback-intrabar-on-projection-20261217); EMA_PULLBACK_CANCEL_ON_EMA21_CROSS=on, EMA_PULLBACK_INTRABAR=on; stake unchanged | Deploy after the full suite passes; owner restart | Suite passed (4174 passed, 6 skipped) → efc7754; /opt/autobot detached efc7754 + both switches on, 17 Dec 21:5x UTC; undo tag pre-deploy-ema-pullback-intrabar-20261217 (411f1b7); LIVE: owner restart 18 Dec 06:15:51 UTC (PID 88452), trading on 06:20:12, health checks clean |
| M5 directional assessment research (17 Dec) | **Owner, 17 Dec:** "before pursuing a tick-level directional state machine, investigate whether completed M5 candles provide a more meaningful directional assessment" (H4 context, H1 STP planning, M5 immediate direction, ticks execution); research and design only; do not reinstate NMS session classification, indicator voting, strategy-specific confirmation or execution gates; opposing-entry rules unchanged | Research | Done: reports 82163d3 (M5 local direction), 49f3eea (STP M5 credibility reassessment) |
| STP M5 credibility attribute (17 Dec) | **Owner, 17 Dec:** "Do not implement the proposed credibility attribute or introduce additional recording, management or admission machinery." | None | Not to be built |
| STP planning frequency (17 Dec) | **Owner, 17 Dec:** "Is the hourly planning frequency appropriate for STP's intraday trading objectives?" Distinguish the timeframe structural information is derived from, the frequency it is evaluated, and the frequency recommendations are issued, retained, revised or invalidated; which calculations genuinely need completed hourly candles; whether the hourly cycle causes publication after a zone visit is underway. No new directional authority, strategy confirmation, execution gates or separate state machine. "Architectural investigation only." "Complete the EMA Pullback integration and deployment before undertaking further STP research." | Research (started 18 Dec after the EMA Pullback deployment; owner brief reinforced 18 Dec: earlier opportunities, invalidation, response to price action, mid-visit publication, churn/conflicts; "The fundamental question is whether STP is planning too infrequently, rather than planning incorrectly.") | Done: report stp_planning_frequency_20261218.md; decisions 1–6 await owner |
| STP planning cadence decisions (18 Dec) | **Owner, 18 Dec:** "1. Approve 15-minute planning evaluations using completed higher-timeframe structural data. 2. Allow intra-hour evaluations to identify additional opportunities while retaining existing valid recommendations. 3. Prevent re-issuing the same recommendation where its destination has already been reached before entry. 4. Prevent duplicate same-direction entries during the same physical zone visit across re-issued recommendations. Retain existing opposing-entry rules. 5. Keep hourly and 4-hour invalidation rules unchanged. 6. Correct the midnight planning sequence so the new day's levels are available before planning." "Produce the detailed implementation specification for approval before building." | Specification stp_planning_cadence_spec_20261218.md (4 switches, off if left out; C-1..C-5) | **Specification approved (owner, 18 Dec)** with C-1 No; C-2 "Until midnight, unless a materially new structural opportunity is identified. A new recommendation ID or additional session level does not constitute a new opportunity."; C-3 "Overlapping zones only. Preserve the existing zone departure and revisit rules."; C-4 yes; C-5 yes; midnight fallback removed ("I do not want the original defect reproduced through the fallback"). Built on branch stp-planning-cadence-20261218 (35 new tests; 1723 related pass; records-only check 15–17 Dec done); full-suite commit queued. "obtain separate approval before deployment" | Built, awaiting commit and separate deployment approval |
| EMA intrabar tick routing (18 Dec) | **Approved (owner, 18 Dec):** "I would approve the tick-routing correction as well. EMA Pullback should not depend on unrelated strategies being enabled to receive ticks." Branch ema-intrabar-tick-routing-20261218 on efc7754 (prices/service.py _tick_users); 105 related tests pass | Commit queued after the broker-close commit; deploy needs owner restart | In progress |
| PEC | Narrower alternative to P-1 (post-exhaustion consolidation): investigated (`exhaustion_post_exhaustion_consolidation_design_20261215.md`), then **design approved for implementation behind its own switch, off if left out** (owner, 15 Dec); confirmation C2 (rejection close beyond the failed extreme; breakout and opposite direction unchanged) | Built, switch `ANALYSER_POST_EXHAUSTION_CONSOLIDATION` (off if left out), branch `analyser-exhaustion-p1-p2-20261215` (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree)); report `exhaustion_pec_implementation_20261215.md` | Not deployed; not active |
| P-2 (hold) | **Held for a combined deployment decision with PEC** (owner, 15 Dec) | Unchanged | Not deployed |
| IDEA-1 | Idea-level comparison (production, P-2, P-2 + PEC) approved, outside trading hours only (owner, 15 Dec) | Run after 20:35 UTC 15 Dec | – |
| P-3 | Deferred to a separate profit-retention investigation | Not built | – |
| P-4 | `EMA_PULLBACK_NO_R3_S3` stays OFF | Unchanged | Off |
| DX-04 | TEIC, CF, H100 unchanged | Unchanged | Off |
| S-A..S-E | M5 simplification deferred for separate review | Unchanged | – |
| P2 (MI-15) | `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` confirmed OFF | Unchanged | Off |
| Trade authorisation investigation 18 Dec (trade_authorisation_investigation_20261218.md) | (A) narrow TREND_STRATEGIES_INDEPENDENT so A-1/A-3 refuse continuation again; (B) A-3: rejection with an ARRIVED journey treated as continuation; (C) regime band kept across REVERSAL RISK to RANGING, or ENTRY_NEAR_EMA8 for level reversal only, or neither; (D) spread rule in hourly swings (pre-existing defect); (E) no change for news table, STP both-ways, ST-2, H-3 | Owner decided A-E (18 Dec); specification admission_corrections_spec_20261218.md **approved (owner, 18 Dec): "Approve with both regimes for breakout; defer the spread rule"**. BUILT on branch admission-corrections-20261218 (from efc7754): A BREAKOUT_AT_BARRIER_REFUSAL (AT BARRIER + REVERSAL RISK) and SLOW_GRIND_RANGING_REFUSAL; B REJECTION_ARRIVED_REFUSAL; C LEVEL_REVERSAL_CHASE_LIMIT_KEPT; each off if left out. Tests: 28 technical + 5 on the 18 Dec candles; related suites 1622 passed, runner/engine 416 passed (3 skipped). Strategies replay of 18 Dec (ideas only): C refuses only the 08:00 LR sell (limit 12800.6). Commit queued after the cadence commit. D deferred. **Not deployed: deployment needs separate approval.** |

## Anticipation-first architecture boundaries F-14 to F-17 (20 Dec 2026)

Owner, 20 Dec 2026: "Approve F-14 to F-17 as amended following architectural assurance. … The initial shared-record approval is for context and recording. Changes to individual trading decisions and production deployment remain separately authorised." The wording is in `autobot_movement_led_delivery_roadmap_20261219.md` §7.4 and §7.6 (b8a2c08), checked by the unified-architecture session.

| ID | Decision | Implementation status | Deployment status |
|---|---|---|---|
| F-14 | **P6-D3 amended, level 1 (record only), approved.** The planner (C3) publishes one immutable prospective-movement record. Read-only consumers: the PMA, the dashboard and the other active strategies, which attach and record only. Level 2 (any decision use) is a separate per-strategy P6-D3 approval. C1/C2, A–C, X-1 and premise read no projection-derived fields. Architecture tests (a)–(d) | In development (record, PMA, structure module, news context); research traces | Not deployed; needs separate approval |
| F-15 | **P-STP-IND amended, approved:** STP's planner is the shared anticipation source. STP's execution rules (ID-1..5, exits) and the planner's own structure inputs (`planner/structure.py`) are unchanged. Any move onto the shared structure module is a separate STP change | Same | Same |
| F-16 | **Roadmap §1/§2 amended, approved:** news and risk/reward enter the decision sequence as context. The existing news windows and approved stops and targets stay as safety and execution rules until replaced | Same (news: roadmap §7.7) | Same |
| F-17 | **P-TREND-IND amended, approved:** Slow Grind, EMA Pullback and Breakout keep their exemption from refusals and receive the anticipated movement as context | Same | Same |

## Integrated release candidate: owner decisions, 21 December 2026

Source: owner, 21 Dec 2026, answering `owner_decisions_integrated_rc_20261221.md` (items 1–18): "Proceed towards IG DEMO deployment today, subject to final validation and assurance."

| # | Decision | Switch or setting |
|---|---|---|
| RC-1 | Deploy to IG DEMO as soon as ready, after final validation and assurance; the owner restarts | – |
| RC-2 | Include the Fed interest-rate news protection | news table row `usd_interest_rate` |
| RC-3 | Recording on for all eight active strategies | `PROSPECTIVE_RECORD_*` (8) on |
| RC-4 | PMA validation prepared for Slow Grind, Range Trade, Breakout and Level Reversal; the pending validation table is shown before activation | `PMA_VALIDATION_*` (4) off at deployment |
| RC-5 | Unresolved admits; contradicted refuses | `pma_validation.unresolved = "admit"` |
| RC-6 | Breakout hourly-range setup on, persistence 2 | `BREAKOUT_HOURLY_RANGE_SETUP` on |
| RC-7 | Level Reversal recovery on, without RT-3 parity | `LEVEL_REVERSAL_HOURLY_STRUCTURE`, `LEVEL_REVERSAL_SIDE_CHECK`, `LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE` on |
| RC-8 | RT-3 parity stays off | `LEVEL_REVERSAL_OWN_LEVEL_REACH` off |
| RC-9 | Range Trade R2 on | `RANGE_TRADE_NO_ANALYSER_LEVEL_CLOSE` on |
| RC-10 | Range Trade R3 on | `RANGE_TRADE_NO_EMERGING_LADDER` on |
| RC-11 | Dashboard publishing on when ready, without delaying deployment | `MARKET_ASSESSMENT_PUBLISH` |
| RC-12 | Range Trade keeps the 100% close at the opposite band | unchanged |
| RC-13 | Range Trade keeps the 12-pip stop | unchanged |
| RC-14 | Range Trade keeps pierce, rejection and trigger | unchanged |
| RC-15 | Momentum: recording only | unchanged |
| RC-16 | LSR: recording only | unchanged |
| RC-17 | Remaining hourly readers unchanged for this release | unchanged |
| RC-18 | Weekly and daily stay context only (already approved) | unchanged |
| RC-19 | All six STP switches on at deployment (owner, 21 Dec: "Preserve all existing approved STP settings and safety controls") | `STP_SEQUENTIAL_MOVEMENT`, `STP_SEQUENTIAL_FAILED_PASSAGE`, `STP_INTRA_HOUR_PLANNING`, `STP_NO_REISSUE_AFTER_DESTINATION`, `STP_ONE_ENTRY_PER_PHYSICAL_VISIT`, `STP_ROLLOVER_AFTER_DAILY_CANDLE` on |
| RC-20 | Operational PMA validation for Slow Grind and Range Trade in the deployment, subject to successful validation; unresolved admits, contradicted refuses, no STP recommendation never refuses (owner, 21 Dec) | `PMA_VALIDATION_SLOW_GRIND`, `PMA_VALIDATION_RANGE_TRADE` on; Breakout and Level Reversal off |
| RC-21 | Correction A's ranging refusal for Slow Grind turned off: "With PMA validation enabled, retaining the blanket ranging refusal would undermine the restoration of Slow Grind." The other admission corrections are unchanged | `SLOW_GRIND_RANGING_REFUSAL` off; `BREAKOUT_AT_BARRIER_REFUSAL`, `REJECTION_ARRIVED_REFUSAL`, `LEVEL_REVERSAL_CHASE_LIMIT_KEPT` stay on |
