# Phase 5 implementation: trade management by structure

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 5 of 6, trade management.
**Status: built and functionally verified (`7a19335`); not deployed.** It is on branch `market-context-phase1`, behind the switch
`REGIME_MANAGEMENT` (off if left out; needs `MARKET_CONTEXT`). Deployment is a separate request for the owner's
approval (P5-D5).
**Date:** Tuesday 8 December 2026.
**Approval:** P5-D1 to P5-D6 (owner, 8 December 2026). Design: `phase5_trade_management_design_20261208.md`.
**Production:** unchanged (`d210374`, Phases 1–4 live).

---

## 1. What was built

| File | Change |
|---|---|
| `analyser/regime.py` | `premise(ctx, group, direction)` (M-1): edge, journey or turn trade, with destination and invalidation, or none. `management_event(premise, ctx, high, low, near)` (M-2 to M-5): arrival, rejection, invalidation or continuation, with its cause and the premise brought up to date. Both pure. `premise_text` for the records |
| `strategies/common.py` | `trade_premise` (the switch; STP structural excluded, M-7), `premise_text`, `structure_event`: the only path from trading to the regime, as for admission |
| `trade_manager/manager.py` | `ManagedTrade.premise`, saved and restored with the trade. `TradeManager.on_structure`: arrival gives a half close (never twice) and break-even (only if tighter); rejection or invalidation closes the trade; continuation is recorded only. Uses `close_now`, the order sender's half close and `_move_stop` |
| `trading/engine.py` | When a trade opens: its premise from the context its admission read, and the premise in the opened record. After each finished candle, beside STP structural's own break check: `_structure` hands that candle's context to the trade manager. One context source serves admission and management |
| `config/switches.py`, `.env.example`, `docs/SETTINGS.md`, `docs/ANALYSER.md` | The switch, documented |
| Tests | `tests/technical/test_regime_management.py` (30), `tests/functional/test_regime_management_real_candles.py` (14); the import guard now allows the premise and event functions in `strategies/common.py` |

**No change to:**
- the existing exits and their numbers;
- the order sender, STP structural, the planner;
- the analyser's five states;
- admission.

STP authority and C2 are not read.

---

## 2. Differences from the design

1. **Where the premise is saved.** It is saved in the trade manager's saved state (`open_trades.json`), which a
   restart restores with the trade's best pips and half close. It is not in the order journal. A trade that comes
   back after a restart without saved state has no premise and keeps only its existing exits.
2. **A journey trade with no destination at entry** takes the journey's destination once the journey has one.
   Friday 07:40 and 07:45 had "no Major destination in the map" at entry. The journey's destination Major
   12938.7–12950 then came into the map, and the arrival at 08:15 is acted on, as §4 of the design shows.
3. **A turn trade has no M-3.** Nothing tracks rejection at its inner zone. As the design's M-3 says, rejection is
   read only from the journey and the range's edges. A turn trade is managed on its arrival (M-2) and its
   invalidation (M-4).
4. **An edge trade whose range breaks out its way** records the continuation, and its structural management then ends.
   Its own exits continue, and its stop stays at break-even if it had arrived.
5. **Timing.** The premise reads the candles finished before the candle the trade opened in, the same as admission.
   Events on that candle count for the trade.

---

## 3. Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| P5-FAC-1 the switch off changes nothing | **Pass** | Tuesday 8 December to 12:00 through the real engine (paper mode), switch off and on. Off: no premise and no structural decision. On: each trade's decisions before its first structural action are the same as off |
| P5-FAC-2 premises | **Pass** | All 11 examples of design §4 get the premise kind and destination shown (Tuesday 11:06: journey trade, Major 13010.5–13020.5, already arrived; Tuesday 07:45: edge trade from the top Major 12999.1–13010.1, destination Major 12972.8–12979.8) |
| P5-FAC-3 Tuesday 11:06 | **Pass** | Through the trade manager: closed at the close of the 11:15 candle, "structure: rejection: the up journey was rejected at Major 13010.5-13020.5 (11:15, test 9)" |
| P5-FAC-4 Friday 07:40, 07:45 | **Pass** | Arrival at the 08:15 candle (Major 12938.7–12950, test 1) |
| P5-FAC-5 Tuesday 07:45 edge trade | **Pass** | Arrival at 08:35 (testing the bottom), rejection at 08:55 |
| P5-FAC-6 journey-trade test cases | **Pass** | Friday 12:55 buy: invalidated at 13:05 (false breakout). Monday 08:45 buy: no arrival (already arrived), invalidated at 09:20 (false breakout) |
| P5-FAC-7 no action | **Pass** | Friday 07:10 and 09:29, Monday 09:40, 11:35 and 13:15: no structural event before their own exits |
| P5-FAC-8 synthetic | **Pass** | Never loosens (a tighter stop is kept); the half close is never repeated (break-even still applies); no premise means untouched; continuation; a restart keeps the premise; STP structural and the switch off give no premise |
| P5-FAC-9 live paths | **Pass** | A half close IG does not confirm is recorded as not done and retried after its retry time; a close IG does not confirm leaves the trade open, and the scheduled close retries it |

**The engine at work (a replay with the 24 November switch set, so its trades are not production's; classification
only):**
- Tuesday 08:25 level reversal sell: half closed at 08:40 on arrival at the bottom; the rest closed at 09:00 on the
  rejection there.
- Tuesday 10:40 Bollinger bounce sell: closed at 11:05 when the range top gave way (the breakout confirmed).
- Monday 14:00 session sweep sell: half closed at 14:05 on arrival; the rest then stopped at its break-even.

---

## 4. Tests

- **Phase 5:** 30 technical and 14 functional tests passed. The functional run includes the engine replay with the
  switch off and on.
- **Phases 1 to 4:** unchanged and passing.
- **Full suite (pre-commit, commit `7a19335`):** 3,258 passed, 3 skipped (60 min). Branch pushed.
- **Two runs blocked before that, with nothing committed:**
  - I had moved the close-price lines of STP Structural's break check into a shared helper. That was a change outside
    Phase 5's scope, and two STP tests caught it. The original code is restored verbatim, and Phase 5 has its own
    helper.
  - Docstring wording conflicted with a guard test that keeps STP and planner names out of the trade manager; it was
    reworded.
- **On the owner's instruction**, the saved state now writes a premise only for a trade that has one. With the switch
  off, `open_trades.json` is exactly as before.

## 5. Next step

Phase 5 is built and functionally verified. **Deploying it is the owner's decision.** The request will cover:
- fast-forwarding `/opt/autobot` to the Phase 5 commit;
- one `.env` line, `REGIME_MANAGEMENT=on`;
- a price-service restart by the owner;
- an undo tag and a `.env` backup;
- post-deploy checks.

Phase 6 (exhaustion and reversal) is designed only with approval.
