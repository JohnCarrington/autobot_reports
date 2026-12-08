# Phase 4 implementation: strategy admission by the market regime

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 4 of 6, strategy admission.
**Status: built and functionally verified; not deployed.** Branch `market-context-phase1`, behind the switch
`REGIME_ADMISSION` (off if left out). Deploying Phases 1–4 together is a separate request for the owner's approval
(P4-D6).
**Date:** Tuesday 8 December 2026.
**Approval:** P4-D1 to P4-D7 (owner, 8 December 2026). Design: `phase4_strategy_admission_design_20261208.md`.
Requirements: PD-09, P4-Q1, P4-R1.
**Production:** unchanged (`92dc2be`).

---

## 1. What was built

| File | Change |
|---|---|
| `analyser/regime.py` | `admission(ctx, group, direction, price, near)`: rules A-1 to A-4, returning the refusal reason (or none) and what it read. A rejection edge event now also carries the close that confirmed it |
| `strategies/common.py` | The strategy groups (P4-D1). `regime_admission()`. `allowed()` adds the regime's reason for **every** strategy, including the bounce, the session strategies and STP structural. `check()` takes the context and records "market regime at entry: ..." in the idea's steps |
| `strategies/replay.py` | The runner (the same code live and in replays) passes the context of the candles finished before each idea, for finished candles and for the forming candle alike. A replay with the switch on steps its own context engine |
| `trading/engine.py` | With `REGIME_ADMISSION` on, the runner gets the live context. Start-up warns if `MARKET_CONTEXT` is off |
| `analyser/context.py` | `published_before(t)`: the last 12 published contexts are kept, so an idea is checked against the context of exactly the candles finished before it. `ContextBefore`: the live source (published) or the replay source (its own engine). Any failure gives "no regime" |
| `config/switches.py`, `.env.example`, `docs/SETTINGS.md`, `docs/ANALYSER.md` | The switch, documented |
| Tests | `tests/technical/test_regime_admission.py` (32 tests), `tests/functional/test_regime_admission_real_candles.py` (27 tests); the guard tests now allow exactly these readers |

**What did not change:**
- the analyser's five states and the existing `ALLOWED_IN` table (P4-D5);
- the direction rule and the engine's later filters;
- STP structural's watcher, stops and targets;
- the trade manager, the planner and the recorder.

STP authority and C2 are not read, and both stay off.

**Not a separate mechanism.** The regime's reason is one more entry in the reasons `allowed()` already collects. It
only refuses.

---

## 2. Live timing

- An idea at a forming candle is checked with the context of the candles finished before it. That is the latest
  context the price service published, just as the analyser's state is the state after the last finished candle.
- At the candle's close, the engine checks the same ideas again for that candle. They use the same context, from the
  published ones kept, so the forming-candle check and the close check agree.
- At start-up the engine runs the week's strategies again. Nothing is sent for the past, and those ideas get
  "no regime".
- **Difference from the design (§4):** the live engine takes the context through `published_before`, the context
  of exactly the candles before the idea, rather than `current()`, the latest one. `current()` would give the close
  check the context of the candle just finished, one candle later than the forming-candle check.

---

## 3. Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| P4-FAC-1 the switch off changes nothing | **Pass** | Monday 06:00–18:00 replayed with the switch off and on: the same ideas, in the same order, at the same prices. Off: no regime step, the same reasons as before. On: only reasons starting "regime ..." are added |
| P4-FAC-2 the 23 entries of 4–8 December | **Pass** | Each gives the result in design §5, with its reason, from the context stepped on the stored candles |
| P4-FAC-3 Tuesday 07:45 | **Pass** | Level reversal and **STP structural** sells refused: "regime RANGING 12975.3-13007: the entry 12991 is past the band at the top (rejected at the top Major 12999.1-13010.1 (weekly pivot 13000.5) (Tue 07:30, test 2)): at or below the inner zone Major 12987.9-12997.9 (daily pivot 12997.9): chasing after the rejection" |
| P4-FAC-4 Monday | **Pass** | All continuation entries are refused. The three admitted are the 09:40 bounce sell (testing the top), the 11:35 range trade sell (rejected at the top) and the 13:15 bounce buy (rejected at the bottom) |
| P4-FAC-5 breakouts | **Pass** | Continuation is admitted after the confirmed breakouts (Friday 05:40, 06:25, 12:55). It is refused again after the false breakouts (Friday 06:10, 13:10; Monday 09:25), and at the destination (Monday 08:45, AT BARRIER up) |
| P4-FAC-6 no reason in a trend | **Pass** | TREND, EMERGING, CORRECTION and UNKNOWN give no reason, for either group or side |
| P4-FAC-7 no context | **Pass** | No context, a context no longer kept, or a failure: no reason, and "no regime (the existing checks decide)" is recorded |
| P4-FAC-8 synthetic cases | **Pass** | The band with and without an inner zone; testing versus rejected; the edge event at the wrong boundary; only Major or Moderate zones inside the range count; A-3 both ways |
| P4-FAC-9 no STP authority, C2 or broker | **Pass** | Import guards: only `strategies/common.py` reads the regime (its admission), and only the runner and the engine read the context source. The planner guard passes |

---

## 4. Tests

- **Phase 4:** 32 technical and 27 functional tests passed.
- **Phases 1 to 3:** unchanged and passing.
- **Full suite (pre-commit, Phase 4 commit `d210374`):** 3,214 passed, 3 skipped (49 min). Branch pushed.

## 5. Next step

Phases 1 to 4 are built and functionally verified, and Phase 4 is their first trading consumer (PD-08). **Deploying
them is the owner's decision.** The request will cover:
- the branch commit to check out in `/opt/autobot`;
- the `.env` lines `MARKET_CONTEXT=on` and `REGIME_ADMISSION=on`;
- a price-service restart by the owner (about 70 s of extra start-up while the context replays the week; P2-I5 (a));
- an undo tag and a `.env` backup;
- post-deploy checks.

Phase 5 (trade management) is designed next, and only with approval.
