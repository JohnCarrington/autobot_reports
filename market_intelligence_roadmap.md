# Market intelligence and trading profitability: roadmap and phase status

**Maintained file.** It is updated at every phase change. Decisions are in `market_intelligence_decision_register.md`.
**Last updated:** Tuesday 8 December 2026.

## Objective

AutoBot should understand the whole price journey, trade in a way that suits the market conditions at the time, and
keep its profits when those conditions change.

## Programme rules (owner, 8 December 2026)

- Develop the existing **Market Analyser**. Do not add another governing component.
- **STP stays an independent trading strategy.** STP directional authority (`STP_AUTHORISES_ENTRIES`) and C2
  structural alignment stay **off**.
- Keep the existing profitable trading behaviour and reuse the analysis already built.
- No wholesale redesign, no speculative trading restrictions, no profitability backtesting, no parameter optimisation.
- Production is not changed without approval. No phase starts without approval.

## Phases

| # | Phase | Status | Document | Next step |
|---|---|---|---|---|
| 1 | Market context and timeframe hierarchy | **Proposal submitted, awaiting approval** (8 Dec 2026) | `phase1_market_context_timeframes_20261208.md` | Owner's decisions P1-D1 to P1-D7 |
| 2 | Price journey and projected destination | Not started (needs approval) | — | — |
| 3 | Market classification and transitions | Not started (needs approval) | — | — |
| 4 | Strategy admission | Not started (needs approval) | — | — |
| 5 | Intelligent trade management | Not started (needs approval) | — | — |
| 6 | Exhaustion and reversal integration | Not started (needs approval) | — | — |

## Phase 1: status

- **Done (8 Dec):** a read-only review of the Market Analyser, STP and the structural classification recorder; a map
  of how weekly, daily, 4-hour, hourly, 5-minute and tick data are used (findings F-1 to F-10); the 4–8 December
  case study; the proposed timeframe hierarchy and persistent Market Context; the proposed changes P1-1 to P1-7;
  functional acceptance criteria FAC-1 to FAC-14.
- **Awaiting:** the owner's decisions P1-D1 to P1-D7.
- **Production:** unchanged (`92dc2be`). Nothing built.

## Items handed to later phases

Recorded so they are not lost. None is being worked on.

| From | Item | For phase |
|---|---|---|
| Phase 1, F-3 | The four hourly trend definitions inside the strategies (EMA pullback step 0, entry-filter rule 1, planner/recorder swings, STP technical) are not reconciled | 4 |
| Phase 1, F-7 | The analyser's strong levels leave out the planner's structural zones | 3 |
| Phase 1, F-9 | Higher-timeframe swings are known late (up to 6 hours on the hourly chart); there is no provisional structure | 2 and 3 |
| Phase 1, §5.1 | Continuation entries late in an extended 4-hour move (Fri 4 Dec) | 4 |
| Phase 1, §5.6 | Entries inside a Major opposing zone (Mon 7 Dec 08:22) | 4 |
| Phase 1, §5.6 | Open profits on 7 Dec 08:40 (up to +28.2) not kept at arrival at resistance | 5 |
| Earlier work | Structure methodology Q1–Q4 (6 Dec); classification proposals S1–S4 (6 Dec) | 3 |
| Earlier work | The trend termination and exhaustion research (4–6 Dec) and the prospective recorder | 6 |
