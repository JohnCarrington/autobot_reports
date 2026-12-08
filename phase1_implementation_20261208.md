# Phase 1 implementation: the Market Context in the Market Analyser

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 1 of 6, market context and timeframe hierarchy. **Status: built and functionally verified, awaiting
integration** (branch `market-context-phase1`). Not deployed separately (owner, 8 December 2026; P1-D8).
**Date:** Tuesday 8 December 2026.
**Approval:** the owner approved the Phase 1 implementation on 8 December 2026 and added the integration requirement
(PD-08). Decisions are in `market_intelligence_decision_register.md` (P1-D1 to P1-D6, P1-D2a, P1-I1 to P1-I5).
**Production:** unchanged (`/opt/autobot` at `92dc2be`). The work was done in a separate worktree.

---

## 1. What was built

The Market Context is now part of the Market Analyser. It is built to be used by trading, not to sit beside it as an
observer.

- **Where it runs.** Inside the price service, on every new 5-minute candle, straight after the five market states
  and **before** the trading engine takes the candle. Any later phase can therefore read it on the same candle that
  its decision uses.
- **How trading reads it:**
  - `analyser.context.current(settings, now)` live. It returns `None` if the context is out of date (the analyser's
    10-minute rule) or failed. `None` means "no context", never "trade".
  - `analyser.context.context_at(settings, store, t)` in replays and tests. It gives the same answer as the live
    engine for the same moment.
- **What later phases can ask it:**
  - `room("buy"/"sell")`: pips to the nearest Major or Moderate zone in the trade's way (0 inside one);
  - `nearest_barrier()`;
  - `h4_relation()`: with, against or none;
  - `hourly_position()`: 0–100 within the hourly range;
  - `today_adr_share()`;
  - every field of every layer.
- **Switch:** `MARKET_CONTEXT`, off if left out. It is only for the development and testing period (PD-08). No
  trading decision reads the context in Phase 1. A test enforces that until Phase 4 or 5 is approved.

| Layer | Question | Built from (existing code) |
|---|---|---|
| Daily | Where are we? | Daily swings (`planner/structure.py`), the previous day's and week's high and low, ADR, today's range, the day's exception directions (`analyser/day_direction.py`) |
| 4-hour | Which way is the journey going, and how far along? | STP's direction and condition (`planner/assess.py`), read as context only; the current move, its size in ADR, the structural invalidation |
| Hourly | Trending or ranging, between which boundaries? | The recorder's classifier on the planner's hourly swings, with H-1 to H-3 (`analyser/context_hourly.py`) |
| 5-minute | What is price doing now? | The analyser's five states, copied unchanged |
| Barriers | What stands in the way? | The planner's zone map (`planner/zones.py`): the Major and Moderate zones above and below |

**Hourly-layer corrections (P1-D4, P1-D5):**
- **H-1:** corrections come from finished hourly closes against the hourly Bollinger middle band (STP's own rule),
  not from the analyser's 5-minute calls.
- **H-2:** swing highs or lows within the existing 3-pip break distance of each other are equal. They make a range,
  not a trend.
- **H-3:** a false breakout's extreme is the range's outer limit. It counts as a real swing only after 2 closes
  beyond it.

**Persistence:** the hourly layer is worked out from the open of the previous trading week, so neither the weekly
open nor a restart wipes it. The daily, 4-hour and barrier layers come from the stored candles at their time.

**Records:** `data/market_context/<PAIR>/current.json`, `context_changes.jsonl` (append-only, with LIVE or
RECONSTRUCTED provenance) and a daily review `daily/<UK date>.md`. Command line: `python -m analyser.context_report
show | timeline | review`.

**Not changed:** the five market states, every strategy, filter, safety rule, stop, target and management rule,
STP and its files, and the recorder's behaviour. STP directional authority and C2 stay off. No new tuned number.

### Files

| File | Change |
|---|---|
| `analyser/context.py` | New: layers, engine, live publication, records |
| `analyser/context_hourly.py` | New: hourly layer with H-1 to H-3 |
| `analyser/context_report.py` | New: command line and daily review |
| `structure_watch/classify.py` | Three overridable hooks. The recorder's text and behaviour are identical (tested) |
| `prices/service.py` | Runs the context after the market states, before the engine, while `MARKET_CONTEXT` is on |
| `config/settings.toml`, `settings_loader.py`, `switches.py` | `[market_context] folder`; switch `MARKET_CONTEXT` (off) |
| `docs/ANALYSER.md`, `docs/SETTINGS.md` | Documented |
| `tests/technical/test_market_context.py` | 20 tests |
| `tests/functional/test_market_context_real_candles.py` | 14 tests: the acceptance criteria on real candles |
| `tests/technical/test_structure_watch.py` | The "nothing reads the recorder" test now allows the hourly layer to reuse the classifier's rules |

---

## 2. Acceptance criteria

All checked on the real stored candles for 4–8 December 2026.

| Criterion | Result | Evidence |
|---|---|---|
| FAC-1 determinism | **Pass** | Live steps, a restart part-way through and a replay give identical contexts (Mon 07:00–10:00). The full 4–8 Dec incremental run equalled a fresh rebuild at every sample point |
| FAC-2 known-at-time | **Pass** | With the store cut off at the moment (Fri 14:00, Mon 09:25), the context is identical |
| FAC-3 persistence | **Pass** | Hourly layer (state, boundaries, since, failed extremes), 4-hour direction, condition, move and invalidation, and daily structure all identical at Fri 21:55 and Sun 21:00. The ADR and the previous day's levels moved on once Friday's daily candle finished, as they should |
| FAC-4 no effect on trading | **Pass** | No module under `trading/`, `strategies/`, `safety/`, `orders/`, `trade_manager/`, `stp/` or `planner/` imports the context (test). With the switch off, nothing runs |
| FAC-5 STP unchanged | **Pass** | The context imports none of STP's lifecycle, opportunity or authority code, and writes only its own folder (test) |
| FAC-6 isolation | **Pass** (changed by PD-08) | Runs in the price service before the engine, not in a separate process (P1-D2a). Any failure is warned about, withdraws the context (`current()` gives `None`) and never stops the price service (test) |
| FAC-7 Fri 10:00 | **Pass** | Daily down; price below the previous day's low 12951.5; 4-hour BEARISH, move from 13035.6, 1.46 × ADR; hourly down (break of 12951.5) |
| FAC-8 Fri 14:00 | **Pass** | 4-hour BEARISH, CORRECTION_ACTIVE; hourly emerging up from 12951.5; nearest barrier above Major 12989.9–13000, 5.7 pips away; Major 13007.6–13018 beyond it, within 30 pips (P1-I4) |
| FAC-9 Fri evening | **Pass** | Hourly ranging, top 13012.7. Not "established down trend": the equal highs 13012.7 and 13010.5 are caught by H-2 |
| FAC-10 Mon Asia | **Pass** | No hourly state change from 00:00 to 08:00: ranging throughout. 4-hour BEARISH, daily down. The analyser changed state 18 times in the same window |
| FAC-11 Mon 08:40 | **Pass** | Hourly breakout confirmed above 13012.7; price 13019.5, 1.5 pips above the Major zone 13007.6–13018 (inside the 3-pip touch rule); 4-hour invalidation 13038.6, 19 pips away |
| FAC-12 Mon 09:25 | **Pass** | Hourly false breakout, back to ranging; 13020.5 kept as a failed breakout's extreme; 4-hour unchanged |
| FAC-13 Mon 12:00 to Tue 06:35 | **Pass** | Hourly ranging, bottom 12972.8–12975.3, top 13007.0–13020.5. Not "established up trend" at 11:55 (H-2 equal lows 12972.8/12975.3; H-3 failed extreme 13020.5) |
| FAC-14 explanation | **Pass** | Every layer explains itself; `current.json` and the journal carry the reasons |

**Test runs:** the new tests (20 technical, 14 functional) all passed; the full suite is in §4.

---

## 3. The 4–8 December journey, as the context records it

Worked out from the stored candles one 5-minute candle at a time, exactly as the live engine does
(`python -m analyser.context_report timeline 2026-12-04T00:00:00Z 2026-12-08T06:35:00Z`).

**State changes, Fri 4 Dec 00:00 to Tue 8 Dec 06:35:**

| Reading | Changes |
|---|---|
| Market Analyser, 5-minute states (live journal) | 87 |
| Structure recorder (live from Sun 21:00; reconstructed on Friday) | 32 |
| **Market Context, hourly layer** | **10** |
| Market Context, 4-hour layer | 3 |
| Market Context, daily layer | 1 (the end of Friday's news-day direction at the weekly open) |

**The hourly layer's 10 changes, with the other layers:**

| Time (UTC) | Hourly layer | Other layers at that moment |
|---|---|---|
| Fri 05:35 | Emerging trend down: 2 closes below the range floor 12951.5 | 4-hour BEARISH; from 05:55 CONTINUATION |
| Fri 06:05 | False breakout, back in range; 12943.1 kept as a failed extreme | — |
| Fri 06:20 | Emerging trend down again, below 12951.5 | — |
| Fri 12:15 | Ranging 12917.3–12951.5: the down move stalled (no new low for 2 hours) | — |
| Fri 12:50 | Emerging up: above 12951.5 | 12:55: 4-hour CORRECTION_ACTIVE |
| Fri 13:05 | False breakout (12955.4 failed extreme) | — |
| Fri 13:35 | **Emerging up: the NFP rally confirmed above 12951.5** | 4-hour BEARISH, correction; Major zone 12989.9–13000 just above |
| Fri 15:35 | **Ranging 12951.5–13012.7**: the rally stalled under resistance (12917.3–13012.7 from 16:55) | 4-hour unchanged; held through the weekend |
| Mon 08:40 | **Emerging up: breakout above 13012.7** (13019.5) | At the Major zone 13007.6–13018; 4-hour invalidation 13038.6 |
| Mon 09:20 | **False breakout, back in range**; 13020.5 kept as the outer limit (H-3) | 4-hour BEARISH, unchanged |

The context then held "ranging" without a change until 06:35 on Tuesday, while the analyser made 40 more changes:
- the boundaries narrowed to 12972.8–13012.7 (09:25), widened to 13020.5 (11:55), moved to 12975.3 (16:55) and to
  13007.0 (05:55 Tue);
- at 23:55 on Monday the 4-hour invalidation came down to 13023.5, when Monday's 13020.5 high became a 4-hour swing
  high.

**Compared with the analyser and the recorder:**
- **Friday afternoon:** the analyser read emerging *down* from 13:45 to 19:25. The context read up leg, then range
  under resistance, inside a bearish 4-hour correction.
- **Friday evening:** the recorder read "established down trend" from equal highs (20:55, reconstructed). The context
  kept ranging (H-2).
- **Monday morning:** the context did not change from Sun 21:00 to 08:40, while the analyser made 24 changes.
- **Monday 11:55:** the recorder read "established up trend" from the failed breakout's high. The context kept
  ranging (H-2 and H-3).

**Compression.** The analyser's compression reading is recorded inside the hourly layer as "consolidation began"
and "consolidation ended" (34 such notes in the window). It never changes the hourly state.

---

## 4. Test suite and cost

**Full test suite** (branch commit `109f28d`, pushed; not merged, not deployed):
- 3,095 passed, 3 skipped, 4 failed;
- the four failures were existing guard tests that the new code had to be added to: the service wiring line, the
  "nothing reads the planner" guard (the context reads STP's calculations as context, P1-D3), the settings list, and
  `.env.example`;
- all four were corrected and their test files rerun: 951 passed.

**Cost inside the price service**, measured while two other jobs were running:
- about 0.15 s per 5-minute candle;
- about 1.8 s once an hour (the daily, 4-hour and zone re-plan);
- about 3 s at start-up.

All of it happens before the engine takes the candle. Live entries are unaffected: their triggers are checked on
each price, not at the candle's end. If Phase 4 needs a faster candle path, the hourly re-plan can move to a
background thread without changing any result (P1-I5).

---

## 5. Next steps

1. **Owner's review** of this implementation and of the implementation decisions P1-I1 to P1-I5.
2. **No separate deployment** (owner, 8 December 2026; P1-D8). Phase 1 goes live, with Phase 2, together with the
   first Phase 4 or 5 consumer: one merge, `MARKET_CONTEXT=on` and one restart at that point, with approval.
3. **The next phase uses it in trading.** Per PD-08, each later phase must name the trading decision that reads the
   context. Phase 2 (journey and destination) and Phase 4 (strategy admission) are the first consumers. The roadmap
   lists what each will change.

Phase 2 will not start without approval.
