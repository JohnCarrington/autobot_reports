# Market intelligence and trading profitability: roadmap and phase status

**Maintained file.** It is updated at every phase change. Decisions are in `market_intelligence_decision_register.md`.
**Above this file (15 Dec 2026):** `autobot_master_architecture_roadmap.md`, the master architecture and implementation roadmap that maps this programme, the later workstreams and the remaining gaps.
**Last updated:** Tuesday 8 December 2026 (Phases 1, 2 and 3 built and functionally verified, integrated by Phase 4; ranging-market requirements PD-09 with the 7–8 December examples; Phases 1–4 LIVE since 11:24:45 UTC; Phase 5 design submitted).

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

## Ranging-market requirements (owner, 8 December 2026; PD-09)

**Required behaviour in a confirmed ranging market:**

| ID | Requirement | Delivered by |
|---|---|---|
| RB-1 | Recognise and maintain the range boundaries | Phase 3 (the hourly layer's range, held through 5-minute noise and the weekend) |
| RB-2 | Seek SELL opportunities at resistance following rejection | Phase 4 |
| RB-3 | Seek BUY opportunities at support following rejection | Phase 4 |
| RB-4 | Do not interpret movements within the range as new directional trends | Phase 3 (a 5-minute call never changes the regime) |
| RB-5 | Do not let trend-continuation strategies trade merely because price is moving towards the opposite range boundary | Phase 4 |
| RB-6 | Recognise genuine breakouts when they occur | Phase 3 (the hourly 2-close breakout; false breakouts revert) |

- **The completed implementation must prevent this type of inappropriate entry while preserving legitimate trend
  trading** (confirmed breakouts and trends).
- **No separate admission mechanism.** Phase 4 works through the existing strategy admission path
  (`strategies/common.py` `allowed()` and its state table), reading the Phase 3 regime.
- **The functional acceptance examples are Monday 7 and Tuesday 8 December**, listed below.

### Acceptance examples: Monday 7 and Tuesday 8 December 2026 (for Phases 3 and 4)

Range: the hourly range at each entry (Phase 1); position 0 = bottom, 100 = top. Expected admission: what the
completed Phase 4 must do. "Location rule" means Phase 4's definition of "at support / at resistance", to be
designed and approved there.

| Entry (UTC) | Strategy | Side | Analyser state | Regime (Phase 3) | Position in range | Expected (Phase 4) | Why |
|---|---|---|---|---|---|---|---|
| **Tue 07:45** | level reversal | sell 12990.8 | emerging trend down | RANGING 12975.3–13007.0 | **51** | **Refuse** | Mid-range, inside the Major zone 12987.9–12997.9, about 8 pips below the rejection (12998.7 at 07:00; 12998.1 at 07:25). Not at resistance (RB-2) |
| **Tue 07:45** | STP structural | sell 12990.1 | emerging trend down | RANGING 12975.3–13007.0 | **51** | **Refuse** under P4-Q1, since superseded (P-STP-IND, 8 Dec: STP structural independent; admitted in the consolidated release) | Same location. STP sold its own SELL zone 12989.9–13000.9 (Friday 14:00, test 3) after a confirmed rejection there |
| Mon 06:20 | EMA pullback | buy | emerging trend up | RANGING 12917.3–13012.7 | 74 | Refuse | Trend continuation toward the range top (RB-5) |
| Mon 08:02 | EMA pullback | buy | emerging trend up | RANGING | 79 | Refuse | RB-5 |
| Mon 08:22 | level reversal | buy | emerging trend up | RANGING | 94 | Refuse | A buy at resistance (RB-3) |
| Mon 09:40 | bounce 5m | sell | trend up | RANGING 12972.8–13012.7 | 78 | Admit (location rule) | A sell at resistance just after the rejection at 13007.6–13018 (RB-2) |
| Mon 10:46 | level reversal | sell | emerging trend down | RANGING | 57 | Refuse | Mid-range |
| Mon 11:24 | breakout | buy | emerging trend up | RANGING | 83 | Refuse | No confirmed breakout (RB-5, RB-6) |
| Mon 11:24 | level reversal | buy | emerging trend up | RANGING | 83 | Refuse | A buy at resistance |
| Mon 11:35 | range trade | sell | ranging | RANGING | 71 | Admit (location rule) | A sell below resistance after the 11:30 rejection there (RB-2) |
| Mon 12:50 | level reversal | sell | emerging trend down | RANGING 12972.8–13020.5 | 30 | Refuse | A sell toward support |
| Mon 13:15 | bounce 5m | buy | trend down | RANGING | 29 | Location rule decides | The lower third, 5 pips above the support zone 12972.8–12981.9 |
| Mon 15:58 | level reversal | sell | emerging trend down | RANGING | 41 | Refuse | Mid-range |
| Mon 17:10 | breakout | buy | emerging trend up | RANGING 12975.3–13020.5 | 58 | Refuse | No confirmed breakout |
| **Tue 09:22** | STP structural | buy 12989.2 | emerging trend down | RANGING 12975.3–13007.0 | 38 | **Refuse** | After the 13th rejection at support (09:15), but entered 1.3 pips inside the Major zone 12987.9–12997.9 above it: chasing (added 8 Dec, Phase 4 design §5) |

**Legitimate trend trading that must be preserved (RB-6):**
- **Fri 4 Dec 05:35:** a confirmed hourly breakout down (EMERGING down, with the 4-hour journey). The trend sells
  that followed (07:10 Asian range breakout, 07:40 and 08:50 EMA pullback, 07:45 and 09:29 slow grind) stay
  admitted by the regime. Their losses come from exhaustion late in a 1.5 ADR move, which is Phase 6.
- **Fri 12:50 and 13:35:** the confirmed breakout up (EMERGING up, against the 4-hour journey).

**Consequence to note:**
- Three of the trades the requirements would refuse were winners: Mon 06:20 EMA pullback +10.6, Mon 08:02 EMA pullback
  +3.8, and Fri 4 Dec 01:08 slow grind +8.7 (a sell near the bottom of the 12951.5–13018 range).
- The requirements (RB-5) state this choice explicitly; it is recorded here so it is not discovered later.

## Phases

| # | Phase | Status | What it changes in trading | Document | Next step |
|---|---|---|---|---|---|
| 1 | Market context and timeframe hierarchy | **LIVE since 8 Dec 2026 11:24:45 UTC** (`d210374`, `MARKET_CONTEXT=on`), as the foundation of Phase 4 | The Market Analyser publishes a layered, persistent market context in the price service, before the trading engine, on every 5-minute candle (`analyser.context.current`). Phases 2–6 read it in trading decisions | `phase1_market_context_timeframes_20261208.md`; implementation: `phase1_implementation_20261208.md` | Live; used by Phases 4 and 5 |
| 2 | Price journey and projected destination | **LIVE since 8 Dec 2026 11:24:45 UTC** (`d210374`, `MARKET_CONTEXT=on`), as the foundation of Phase 4 | The journey's origin, distance, destination, remaining travel, arrival, continuation, rejection and invalidation, in the context, read by admission (Phase 4) and trade management (Phase 5) | `phase2_price_journey_design_20261208.md`; implementation: `phase2_implementation_20261208.md` | Live; used by Phases 4 and 5 |
| 3 | Market classification and transitions | **LIVE since 8 Dec 2026 11:24:45 UTC** (`d210374`, `MARKET_CONTEXT=on`), as the foundation of Phase 4 | A structural market regime (hourly layer + journey + 4-hour relation) with caused transitions, for strategy admission (Phase 4) in place of the 5-minute state | `phase3_classification_transitions_design_20261208.md` | Live; used by Phases 4 and 5 |
| 4 | Strategy admission | **LIVE since 8 Dec 2026 11:24:45 UTC** (`d210374`, `REGIME_ADMISSION=on`, with Phases 1–3 via `MARKET_CONTEXT=on`) | Strategies admitted or refused by the Phase 3 regime through the existing admission path (`allowed()`), meeting RB-2, RB-3 and RB-5 and the Monday 7 / Tuesday 8 December acceptance examples, while keeping confirmed-breakout and trend trading (RB-6); applies to every strategy except STP structural (P4-Q1 superseded by P-STP-IND, 8 Dec; STP structural is still subject to it in production until the consolidated release); methodology requirements P4-R1 (rejection at the range boundary, entry positioned relative to it, no chasing, no arbitrary distance thresholds; no STP authority, C2 or universal trend restrictions) | `phase4_strategy_admission_design_20261208.md` | Live |
| 5 | Intelligent trade management | **LIVE since 8 Dec 2026 14:36:41 UTC** (`7a19335`, `REGIME_MANAGEMENT=on`) | Each trade's structural premise, destination and invalidation recorded at entry; managed on the context's confirmed events: half close and break-even at arrival, close on rejection at the destination or on the premise's invalidation (existing paths, tighten only) | `phase5_trade_management_design_20261208.md`; implementation: `phase5_implementation_20261208.md`; deployment: `deployment_request_phase5_20261208.md` | Live; first structural action to be reported |
| 6 | Exhaustion and reversal integration | **LIVE since 8 Dec 2026 22:02:49 UTC** (`f01367a`, `REGIME_EXHAUSTION=on`), in the consolidated release with P-STP-IND and RT-1 to RT-3 | Done |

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
- **8 Dec, approval:** the owner approved P2-D1 to P2-D6.
- **8 Dec, implementation:** built on branch `market-context-phase1` (`analyser/journey.py`). P2-FAC-1 to P2-FAC-10
  pass. Implementation decisions P2-I1 to P2-I4 are for the owner's review; P2-I5 was decided (a). See
  `phase2_implementation_20261208.md`. Status: **built and functionally verified, awaiting integration**.

## Phase 3: status

- **8 Dec, design submitted:** `phase3_classification_transitions_design_20261208.md`. It covers:
  - the regimes TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, RANGING and UNKNOWN;
  - rules R-1 to R-7: the hourly layer decides the family, the journey refines it, the 4-hour journey qualifies it,
    and the 5-minute state is timing only;
  - transitions that carry their cause, and a map to the five state names for Phase 4;
  - on 4–8 December, 16 regime changes against the analyser's 87.
- **8 Dec, amended for PD-09:** the Tuesday 8 December 07:45 example and P3-FAC-9 to P3-FAC-12 (range boundaries,
  no trend from moves within the range, genuine breakouts, what Phase 4 needs at each acceptance example).
- **8 Dec, approval:** P3-D1 to P3-D5 approved, including P3-FAC-9 to P3-FAC-12 (owner's confirmation).
- **8 Dec, implementation:** built on branch `market-context-phase1` (`analyser/regime.py`). P3-FAC-1 to P3-FAC-12
  pass. See `phase3_implementation_20261208.md`. Status: **built and functionally verified, awaiting integration**.
  Phase 4 is designed next, for approval, carrying PD-09, P4-Q1 and P4-R1.

## Phase 4: status

- **8 Dec, design submitted:** `phase4_strategy_admission_design_20261208.md`.
  - Reasons are added in the existing `allowed()`; no new mechanism.
  - In RANGING, continuation strategies are refused.
  - A rejection strategy (STP structural included) needs the range's latest edge event at its boundary, testing or
    rejected.
  - Its entry must be in the band before the first inner Major or Moderate zone: no chasing, no new number.
  - The same rule applies at a journey's destination (P4-D3).
  - TREND, EMERGING and CORRECTION are unchanged.
  - Switch `REGIME_ADMISSION`.
  - All 23 entries of 4–8 December give the expected result.
- **8 Dec, approval:** P4-D1 to P4-D7 approved (including P4-D3, the destination rule).
- **8 Dec, implementation:** built on branch `market-context-phase1`, behind `REGIME_ADMISSION`. P4-FAC-1 to
  P4-FAC-9 pass. See `phase4_implementation_20261208.md`.
  - All 23 entries of 4–8 December give the design's result. Both Tuesday 07:45 sells (STP structural included) and
    the Tuesday 09:22 STP structural buy are refused.
  - With the switch off nothing changes.
- **8 Dec, suite:** full suite 3,214 passed, 3 skipped (`d210374`, pushed).
- **8 Dec, deployment request submitted:** `deployment_request_phases1-4_20261208.md`. It deploys `d210374` with
  `MARKET_CONTEXT=on` and `REGIME_ADMISSION=on`, and the owner restarts the price service.
- **8 Dec, DEPLOYED:** LIVE since **11:24:45 UTC** (PID 1887455) on `d210374`.
  - Undo tag `pre-deploy-market-context-20261208`; `.env` backup `.env.bak-20261208-market-context`.
  - Post-deploy checks passed. The live context equals the replay in every layer, and it updates each candle
    (RANGING 12977.1–13007.0 at 11:30).
  - Finding: the start-up pass delays the IG login by about 90 s (request §7).
  - Phase 5 is designed only with approval.

## Phase 5: status

- **8 Dec, design submitted:** `phase5_trade_management_design_20261208.md`.
  - Rules M-1 to M-7: the premise is recorded at entry.
  - Arrival at the destination gives a half close plus break-even. Rejection there, or the premise invalidated,
    closes the trade. Continuation does nothing.
  - Existing paths only; tighten only. STP structural keeps its own exits. Switch `REGIME_MANAGEMENT`.
  - Live example: Tuesday 11:06 level reversal buy (rejected at the destination at 11:15; stopped at 11:44).
- **8 Dec, approval:** P5-D1 to P5-D6 approved (half close plus break-even at arrival).
- **8 Dec, implementation:** `phase5_implementation_20261208.md`. Commit `7a19335`; suite 3,258 passed; P5-FAC-1 to
  P5-FAC-9 pass. STP Structural is unchanged (P5-D4).
- **8 Dec, deployment requested:** `deployment_request_phase5_20261208.md`.
- **8 Dec, deployed:** LIVE from 14:36:41 UTC (PID 1893656) on `7a19335` with `REGIME_MANAGEMENT=on`; post-deploy
  checks passed (§7 of the request).

## Phase 6: status

- **8 Dec, design submitted:** `phase6_exhaustion_reversal_design_20261208.md`.
  - The 4–6 December research found no predictive exhaustion method, so Phase 6 uses only confirmed structure.
  - Phases 3–5 already act on journey rejection, false breakouts, stalls, reversals and range-edge rejections.
  - The remaining gaps: X-1, the 4-hour journey's confirmations (its arrival flag flickers today), in admission and
    management; X-2, break-even on a developing reversal.
  - The termination recorder and PD-08: P6-D4.
- **8 Dec, approval:** P6-D1 to P6-D6 approved: break-even at a developing reversal; the recorder kept as research
  outside the programme; its own switch `REGIME_EXHAUSTION`.
- **8 Dec, implementation:** `phase6_implementation_20261208.md`. Commit `9fa2f58`; suite 3,281 passed; P6-FAC-1 to
  P6-FAC-7 pass. The 4-hour map is re-planned at 4-hour closes (+45 s start-up), and a stale 4-hour rejection was fixed
  so Friday's trend sells stay admitted.
- **8 Dec, deployment requested:** `deployment_request_phase6_20261208.md`.
- **8 Dec, owner:** Phase 6 is **complete, awaiting deployment**, and is not deployed separately. The range trading
  corrections RT-1 to RT-3 (approved in another session) take priority. Once they are complete, both branches are
  integrated with every approved function and switch kept, the combined acceptance tests and full suite are run, and
  one consolidated deployment request is presented. The separate Phase 6 request is superseded.
- **8 Dec, owner (P-STP-IND):** P4-Q1 reversed. STP structural is independent of the whole programme (Phases 4–6 and
  RT-1 to RT-3); every other strategy stays subject to it. Implemented for the consolidated release.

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

## Status at 8 December 2026, 22:20 UTC: deployed, development frozen

- **Consolidated release LIVE since 22:02:49 UTC** on `f01367a` (`deployment_request_consolidated_20261208.md` §7). It
  contains Phases 1 to 6, P-STP-IND (STP structural independent of the programme and of RT-1 to RT-3), and the range
  trading corrections RT-1 to RT-3. The switches on are `MARKET_CONTEXT`, `REGIME_ADMISSION`, `REGIME_MANAGEMENT`,
  `REGIME_EXHAUSTION`, `RANGE_REGIME_TIMING`, `EDGE_ENTRY` and `EDGE_REACH`; `STP_AUTHORISES_ENTRIES` and C2 are off.
  All six phases of the programme are deployed.
- **Development frozen** (owner, 8 December 2026). There is no further architectural development, observation-only
  stage, profitability backtesting, parameter optimisation, new restriction or unrelated refactoring without the
  owner's explicit approval.
- **Next (9 December): actual trading performance on IG DEMO:**
  - profitability in pips and pounds;
  - quality of entries and exits;
  - legitimate opportunities taken and missed;
  - profit retention;
  - correct range and trend trading behaviour;
  - STP structural's independent performance.
- **Outstanding issues: recorded, not to be implemented** (register, "Outstanding at the freeze").

