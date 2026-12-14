# DX-10: Phase 5/6 management, exhaustion, reversal and profit retention (14 December 2026)

AutoBot, server 167, London (`/opt/autobot`). Not AutoBot 161. Production `6fb56da`.

**Method:**
- Read-only, from the existing trade, trade-manager, analyser and market-context records, the production code and the
  approved designs.
- No replay was run.
- Nothing in production was changed.

Times are UTC.

## 1. Summary

1. **Implementation defect (root cause of DX-10): Phase 5 and Phase 6 trade management has never run live.**
   - **What happens.** After each finished candle, `trading/engine.py` `_structure(now)` asks for the market context of that candle with `now`.
   - **Why that fails.** Live, `now` is the wall-clock time at which the candle arrived: `prices/feed.py` `add_five_minute` sets `now = self.now()`. That time is always milliseconds or seconds past the 5-minute mark.
   - **The lookup.** The live source `ContextBefore` → `published_before` looks the context up by exact key: `_RECENT[t − 5 min]`, where the keys are candle starts. The lookup therefore always misses, `_structure` gets `None` and returns silently.
   - **Demonstrated** on the production code with one published context: 14:20:00.000 → found; 14:20:00.400 → **not found**.
   - **What still works.** Premises are recorded correctly, because the engine floors the open time to the candle first (`engine.py:705`). Admission also works, because it uses candle starts.
   - **What is dead.** Management (M-2 arrival half close and break-even, M-3 rejection close, M-4 invalidation close, Phase 6 X-1 4-hour destination, X-2 break-even on a developing reversal) receives no context.
   - **Why the tests passed.** They call `on_structure` directly, or run the engine in replay with exact candle ends and its own context engine. The live lookup was never exercised.
2. **The eligible population is 12 trades, not about 20.**
   - From 8 Dec 22:02 to 14 Dec, 12 opened trades got a premise. They were range trades, level reversals, Bollinger bounce 5m trades and one pre-C-1 EMA pullback.
   - The other trades have none by approved design:
     - the continuation strategies (C-1);
     - STP structural (P5-D4);
     - LSR and Momentum;
     - rejection trades opened in a regime with no premise.
   - **0 structure decisions** were recorded, against an expected **1**.
3. **The one missed action.**
   - The 14 Dec 08:51 level reversal sell had a journey-trade premise. At the 14:15 candle the regime changed from EMERGING down to RANGING (stall).
   - M-4 should have closed it at the 14:15 candle's close, around −3 pips at the then ask.
   - Instead it ran to its +20 take profit at 14:41. **On this one case the defect helped.** That is not evidence about the rule; the live demo is the judge.
   - The other premise trades' structural events came after the trade had already closed.
4. **Today's sells gave back profit for reasons the defect does not explain.** The causes are configuration and design gaps:
   - the trend strategies are exempt from Phase 5/6 (approved C-1);
   - their exits are fixed stop and take profit only;
   - the regime did not change until 14:15, after the 12:18 peak and the 13:51–13:52 stop-outs;
   - the ladder was off until 20:09 (now restored);
   - the 5-minute exhaustion calls are wired to no exit, by decision (MG-17 not approved).
5. **Minimum correction:** one line in `_structure`. Read the context, and the candle's high and low, at the **finished candle's end** (now floored to the 5-minute mark), as the premise already does. Add a test that drives the live path with a wall-clock time. Behaviour changes only where it was meant to.

## 2. Q1: why no Phase 5/6 action across the eligible trades

| Step | Evidence | Result |
|---|---|---|
| Premise at entry (M-1) | 12 opened records since 8 Dec 22:02 carry a premise text (table below) | Works |
| Context for management | `engine.on_candle(now)` with `now = self.now()` (`prices/feed.py` `add_five_minute`) → `_structure(now)` → `ContextBefore(now)` → `published_before(now)` = `_RECENT[now − 5 min]`; `publish()` keys `_RECENT` by `ctx.candle_utc` (the candle start) | **Never matches** (test: boundary found, +0.4 s not found) |
| Reaction to no context | `if ctx is None: return` (`engine.py:596`), no log, no record | Silent |
| The turn trade's touch | `_last_candle(now)` and `last.end == now` also fail with the wall clock, so `high` and `low` are `None` | Would also be dead |
| Trade-manager records | `grep '"structure: '` in `data/trade_manager/GBPUSD/decisions.jsonl` → **0** | No action ever |
| Tests | `tests/functional/test_regime_management_real_candles.py` calls `m.on_structure(...)` directly. The Phase 5 FAC replay runs `engine.on_candle(c.end)` (exact boundary) with `ContextBefore(store)` (own engine, not `published_before`). The full suite therefore passes | Live path untested |

**Premise trades, 8 Dec 22:02 – 14 Dec, and the structural events while each was open** (`context_changes.jsonl`, live):

| Opened | Trade | Premise | Event while open | Expected action | Actual |
|---|---|---|---|---|---|
| 9 Dec 03:05 | EMA pullback buy (before C-1) | journey up, destination 13027.6–13037.3 | none (no arrival recorded) | none | stop −12.0 |
| 9 Dec 15:11 | level reversal buy | journey up, destination 13070–13077 | none | none | stop −22.2 |
| 10 Dec 20:08 | Bollinger bounce 5m sell | turn trade | no regime change; destination far | none | 20:30 close −6.1 |
| 11 Dec 19:01, 19:05, 19:25, 19:32 | 2 bounce buys, 2 range buys | edge trades from the bottom | only bottom (own-edge) events; nothing at the far edge | none | −2.4, −1.5, +2.4, +0.1 |
| 14 Dec 06:15, 06:35, 07:45 | range buy, bounce buy, range buy | edge trades from the bottom | 07:50 range broke down (M-4) | M-4 at the 07:50 candle (07:55) | all stopped earlier (07:27, 07:33, 07:53) |
| **14 Dec 08:51** | **level reversal sell** | **journey down, no destination in the map** | **14:15 EMERGING down → RANGING (stall)** | **M-4 close at the 14:15 candle's close (published 14:20)** | **not done**; take profit +20 at 14:41 |
| 14 Dec 14:30 | range trade sell | edge trade from the top | 14:35 testing the bottom (M-2) | M-2 at the 14:35 candle (14:40) | closed 14:38 at the opposite band, +7.3 |

The owner's "about 20" probably counts every rejection-strategy trade. Those with no premise (3 level reversals, 1 bounce) were opened in a regime the design gives no premise (CORRECTION, UNKNOWN, or no fit). That is approved behaviour.

## 3. Q2: operating as designed?

| Part | Status | Class |
|---|---|---|
| M-1 premise at entry | As designed | – |
| M-2..M-5 and X-1/X-2 in management | **Never receives a context live** | **Implementation defect (D-MI-1)** |
| No-context path is silent | No warning when an open premise trade gets no context | **Implementation defect (observability), D-MI-2** |
| `on_structure` swallows any exception per trade (`except Exception: continue`) without a record | Intended isolation, but silent | Minor (D-MI-3) |
| Phase 4/6 admission (X-1 in admission) | Works (live refusals recorded; MI-04 Y) | – |
| `management_event` / `exhaustion_event` logic | Matches the design. P5-FAC-3..6 pass through the trade manager | – |

## 4. Q3: why today's profitable sells gave back their profit

Final outcomes for today's sells:

| Opened | Trade | Opened in | Best | End |
|---|---|---|---|---|
| 08:46 | slow grind | trend down | +20.0 | TP +20.0 at 11:55 |
| 08:47 | EMA pullback | trend down | +30.0 | TP +30.0 at 15:26. Gave back 14.6 at 14:00, then recovered |
| 08:51 | level reversal | trend down | +20.0 | TP +20.0 at 14:41 (see §2) |
| 11:21 | EMA pullback | emerging trend down | +30.0 | TP +30.0 at 17:02 |
| 11:45 | EMA pullback | trend down | +4.9 | stop −12.0 at 13:52 |
| 12:18 | slow grind | trend down | −0.1 | stop −15.0 at 13:51 |
| 15:26 | EMA pullback | emerging trend down | +2.5 | stop −12.0 |
| 19:38 | EMA pullback | emerging trend down | +1.4 | 20:30 close −4.7 |

The trades that actually surrendered profit (11:45 EMA pullback, 15:26 EMA pullback) peaked only a few pips up.

| Cause | Class |
|---|---|
| The EMA pullback and slow grind get no premise, so no Phase 5/6 management (`trade_premise` → None, C-1/P-TREND-IND) | Approved exemption, not a defect |
| EMA pullback (stop 12, TP 30) and level reversal (TP 20) have no lock, trail or break-even. The slow grind lock (15/10) and TP100 lock did not arm | Design gap (existing exits by design) |
| The emerging ladder was off until 20:09:26 (restored by RST-01). Only the 11:21 trade qualified, and it went to TP +30 anyway | Configuration discrepancy, now resolved |
| The hourly regime stayed EMERGING down until 14:15, so there was no structural event before the 12:18 peak or the 13:51 stops. Even with D-MI-1 fixed, Phase 5/6 had nothing to act on before 14:15 | Design (structure-only, P6-D3) |
| The 5-minute analyser called "ran out of steam" at 10:15 and 13:25 and "emerging trend up" at 13:45. No exit reads it | Design gap, by decision (MG-17: Research 6 found end calls no better than chance) |

**D-MI-1 did not cause today's give-back.** Its only effect today was the 14:15 level reversal (§2).

## 5. Q4: what detects exhaustion and reversal, and what consumes it

| Detector | Signal | Consumers | Live? |
|---|---|---|---|
| 5-minute analyser | consolidation ("ran out of steam"), possible reversal, an opposite emerging trend | admission state table; rule 9 (reversal against a strong push); the ladder (state **at open** only); range trade and bounce 5m close on a confirmed level rejection (MG-13) | Admission yes; **no exit reads a state change** |
| Hourly regime and journey (Phases 2–3) | RANGING (stall, false breakout), REVERSAL RISK, AT BARRIER, journey arrived / rejected / reversed; range edge tested / rejected | Phase 4 admission; **Phase 5 M-2..M-5** | Admission yes; **management no (D-MI-1)** |
| 4-hour journey (Phase 6 X-1) | arrival or rejection at the 4-hour destination | X-1 admission; X-1 management for journey trades with no hourly destination | Admission yes (inert for continuation under C-1); **management no (D-MI-1)** |
| Hourly "developing reversal" (Phase 6 X-2) | REVERSAL RISK against the journey | break-even if in profit | **No (D-MI-1)** |
| STP planner's own structure | zone and structure break | STP structural's own exits | Yes (MG-09) |
| Price only (no exhaustion reading) | profit thresholds | slow grind lock 15/10; TP100 lock; emerging ladder (+5 at +10, +10 at +15); LSR and Momentum trails; bounce break-even and half close; range trade opposite band | Yes (ladder UNVERIFIED since its restoration) |

## 6. Q5: approved functionality disabled or disconnected

| Item | State | Class |
|---|---|---|
| Phase 5 M-2..M-5, Phase 6 X-1 (management) and X-2 | Enabled, **disconnected by D-MI-1** since 8 Dec 22:02 | Implementation defect |
| Emerging ladder (MG-07), rule 12 | Off 6–14 Dec, **restored 20:09:26 today** | Configuration discrepancy, resolved (RST-01) |
| EMA pullback trend-only and R3/S3 (DX-03); rule 3 counter-trend (DX-05); DX-04 analyser controls | Approved, not enabled | Configuration (owner's R choice), open |
| EMA one at a time (ENT-15) | Reversed in the restoration plan (row 8) | Decided, not a discrepancy |
| SCALE_OUT_REVERSAL, TRAIL_NO_LOSS, LEVEL_STOPS, LR_ENTRY_NEAR_LEVEL | Dropped with first-build-plus (19 Nov); dead `.env` lines (DX-06) | Superseded; misleading configuration |
| Trend-strategy exemption from Phase 5/6 (C-1) | On, by approval | Preserved |

## 7. Q6: minimum corrective action (recommendation; nothing built)

**C-1 (defect fix, delivers the approved P5-D1..D6 / P6-D1..D2 behaviour, nothing new):**
- In `trading/engine.py` `_structure`, use the finished candle's end: `t = now` floored to the 5-minute mark. This is the same flooring the premise already uses at `engine.py:705`.
- Use `t` for `self.context_source(t)` and `self._last_candle(t)`, and keep `now` for the close price.
- No change to `published_before`, admission, the premise, the rules, the numbers, STP structural, the tick strategies or the C-1 exemptions.
- **Test:** a live-mode engine test (not replay). Publish a context for the 14:15 candle and call `on_candle` with 14:20:00.4. Expect the M-4 close of a journey trade when the regime has become RANGING. A second case: no context gives no action and the warning below.
- Then run the full suite.

**C-2 (observability, recommended with C-1):**
- When an open premise trade gets no context after a finished candle, log one warning per run. The silence is what hid D-MI-1 for six days.
- Optionally record the per-trade exception in `on_structure` instead of skipping it silently.

**Expected live effect after C-1:**
- Premise trades (range trade, level reversal, Bollinger bounce 5m when on) get the approved M-2 half close and break-even at arrival.
- M-3 and M-4 closes on rejection and on invalidation.
- X-2 break-even.
- Trend strategies, STP structural, LSR and Momentum are unchanged.
- On the one case to date (14 Dec level reversal), the rule would have closed at about −3 instead of +20. The live demo, not this single case, is the judge.

**Not recommended here (design gaps, the owner's decisions):**
- exits for the EMA pullback and level reversal;
- wiring 5-minute exhaustion calls to exits (MG-17, no evidence of edge);
- lifting the C-1 exemption.

**Deployment** needs the owner's approval of C-1/C-2, a build on `6fb56da`, the full suite and the owner's restart. Rollback is the previous commit; there are no switches to change. `REGIME_MANAGEMENT` and `REGIME_EXHAUSTION` stay on.

## 8. Matrix and register

- DX-10 is reclassified from "keep watching" to **implementation defect D-MI-1**.
- MI-05, MI-06 and MG-08 O stays UNVERIFIED, with the cause: disconnected live.
- OI-LIVE-1's Phase 5/6 items cannot occur until C-1 is deployed.
