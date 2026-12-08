# Market intelligence and trading profitability: roadmap and phase status

**Maintained file.** It is updated at every phase change. Decisions are in `market_intelligence_decision_register.md`.
**Last updated:** Tuesday 8 December 2026 (Phase 1 built and functionally verified, awaiting integration; Phase 2 approved, in implementation).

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

## Integration requirement (owner, 8 December 2026)

- **Every phase must improve how AutoBot trades in operation.** No observation-only or shadow-mode capability that is
  never integrated into trading.
- **Phase 1 is the foundation of the improved Market Analyser, not a standalone recorder.** Later phases use its
  market context directly in trading decisions.
- **Temporary isolation during development and testing is acceptable. Permanent observation-only operation is not.**
  A switch may keep a capability out of trading while it is built and tested. Each phase's plan must say which
  trading decision will use it, and when.
- **No open-ended observation periods. No extra research or validation phases.**

## Phases

| # | Phase | Status | What it changes in trading | Document | Next step |
|---|---|---|---|---|---|
| 1 | Market context and timeframe hierarchy | **Built and functionally verified, awaiting integration** (8 Dec 2026; branch `market-context-phase1`; no separate deployment, P1-D8) | The Market Analyser publishes a layered, persistent market context in the price service, before the trading engine, on every 5-minute candle (`analyser.context.current`). Phases 2–6 read it in trading decisions | `phase1_market_context_timeframes_20261208.md`; implementation: `phase1_implementation_20261208.md` | Goes live with the first Phase 4 or 5 consumer |
| 2 | Price journey and projected destination | **Approved 8 Dec 2026; in implementation** on branch `market-context-phase1` | The journey's origin, distance, destination, remaining travel, arrival, continuation, rejection and invalidation, in the context, read by admission (Phase 4) and trade management (Phase 5) | `phase2_price_journey_design_20261208.md` | Implementation and P2-FAC-1 to P2-FAC-10 |
| 3 | Market classification and transitions | Not started (needs approval) | Market regime and transitions read from the context, replacing 5-minute-only regime calls in the analyser's gating of strategies | — | — |
| 4 | Strategy admission | Not started (needs approval) | Strategies admitted or refused by the context (location, the 4-hour journey, the hourly regime, room to the barrier) | — | — |
| 5 | Intelligent trade management | Not started (needs approval) | Open trades managed by the context (arrival at a barrier, change of regime) to keep profits | — | — |
| 6 | Exhaustion and reversal integration | Not started (needs approval) | Exhaustion and reversal evidence used in admission and management | — | — |

## Phase 1: status

- **8 Dec, proposal:** review, findings F-1 to F-10, the 4–8 December case study, the hierarchy, P1-1 to P1-7,
  FAC-1 to FAC-14.
- **8 Dec, approval:** the owner approved the Phase 1 implementation and added the integration requirement (PD-08).
  P1-D1 to P1-D6 are approved; P1-D5 as recommended, so H-2 and H-3 are in Phase 1. P1-D7 stays the owner's
  housekeeping.
- **8 Dec, implementation:** the Market Context is built in the Market Analyser on branch `market-context-phase1`:
  - integrated, not observe-only: it runs in the price service, after the analyser and before the trading engine,
    and publishes `analyser.context.current()` for trading;
  - its switch `MARKET_CONTEXT` is off if left out, for the development and testing period only.
  See `phase1_implementation_20261208.md` for what was built and how it scored against FAC-1 to FAC-14.
- **8 Dec, status (owner):** built and functionally verified (FAC-1 to FAC-14 pass on the stored candles; the full
  test suite passes), **awaiting integration**. It is **not deployed on its own**: restarting production for a
  capability that does not yet influence trading has no benefit (P1-D8). It goes live, with Phase 2, together with
  the first Phase 4 or Phase 5 consumer.
- **Production:** unchanged (`92dc2be`).

## Phase 2: status

- **8 Dec, design submitted:** `phase2_price_journey_design_20261208.md`. It covers:
  - the active journey (hourly scale) inside the 4-hour journey;
  - origin, direction and distance; destinations by the planner's rule plus the 4-hour structural limit;
  - remaining travel; arrival, continuation, rejection, pause, reversal and invalidation (J-1 to J-10), all on
    existing numbers;
  - the worked example of 4–8 December;
  - the trading decisions that will use it (section 7);
  - acceptance criteria P2-FAC-1 to P2-FAC-10.
- **8 Dec, approval:** the owner approved P2-D1 to P2-D6. Implementation under way on branch `market-context-phase1`.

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
