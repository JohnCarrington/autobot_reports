# Market intelligence programme: decision register

**Maintained file.** Each entry records the decision, who made it, when, and its status. Entries are never deleted.
A change is a new entry that refers to the old one. The roadmap is `market_intelligence_roadmap.md`.
**Last updated:** Tuesday 8 December 2026.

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
| P1-D1 | Adopt the timeframe hierarchy and layer rules: daily for location, 4-hour for the journey's direction, hourly for swing structure and regime, 5-minute for the state within it, tick for execution | Yes | Proposed |
| P1-D2 | Build the persistent Market Context in the Market Analyser (`analyser/context.py`), observe-only, behind `MARKET_CONTEXT_OBSERVE` (off if left out), carrying the higher layers across restarts and the weekly open | Yes | Proposed |
| P1-D3 | Read STP's existing 4-hour calculations as context only, without STP's opportunities, lifecycle or authority | Yes | Proposed |
| P1-D4 | Hourly corrections decided by hourly structure, independent of the analyser's 5-minute calls (H-1) | Yes | Proposed |
| P1-D5 | Equal swings within the existing 3-pip rule (H-2) and failed-breakout extremes (H-3): in Phase 1 or deferred to Phase 3 | In Phase 1 | Proposed |
| P1-D6 | Functional acceptance criteria FAC-1 to FAC-14 as Phase 1's completion test | Yes | Proposed |
| P1-D7 | The four inert `.env` lines (`ANALYSER_USES_HOURLY`, `HOURLY_READ`, `ANALYSER_GOVERNS_ALL`, `TREND_STILL_GOING`): annotate or remove (owner's housekeeping) | Annotate or remove at the next planned restart | Proposed |
