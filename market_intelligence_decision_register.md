# Market intelligence programme: decision register

**Maintained file.** Each entry records the decision, who made it, when, and its status. Entries are never deleted.
A change is a new entry that refers to the old one. The roadmap is `market_intelligence_roadmap.md`.
**Last updated:** Tuesday 8 December 2026 (P1-D8: no separate Phase 1 deployment; Phase 2 approved).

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

