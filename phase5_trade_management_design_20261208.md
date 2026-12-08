# Phase 5 design: trade management by structure

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 5 of 6. **Status:** design for the owner's approval. **Nothing is built.**
**Date:** Tuesday 8 December 2026.
**Builds on:**
- Phases 1–4, LIVE since 8 December 11:24:45 UTC (`d210374`);
- the journey's destination, arrival and rejection (Phase 2);
- the regime's transitions and range-edge events (Phase 3);
- the admission premise (Phase 4).

**Bounds:** no new governing component, no new number, no profitability backtesting, no parameter optimisation, no
production change. STP stays independent; STP authority and C2 stay off.

---

## 1. Summary

Today a trade, once open, is managed only by its strategy's own exits:
- the stop;
- the take profit;
- the trails;
- the profit lock;
- the half closes;
- the scheduled close.

None of these knows where the trade is going structurally, or when the reason it was opened has gone. On 4–8 December
trades ran to their structural destination, were rejected there, and then rode back to their stop. Others stayed
open after the structure behind them had failed.

**Phase 5 gives the trade manager the trade's premise.** It is recorded at entry from the same context Phase 4
admitted it with. The trade is then managed on the structural events the context already confirms:

| Event (already confirmed by Phases 2–3) | Action (existing paths only) |
|---|---|
| **Arrival** at the trade's structural destination | Half close and stop to break-even (M-2) |
| **Rejection** at that destination | Close the rest (M-3) |
| **The premise invalidated** (false breakout, stall, a confirmed break of the edge it traded from) | Close (M-4) |
| **Continuation** through the destination | Nothing: the trade goes on to the next destination with its stop at break-even (M-5) |

All four actions use paths the trade manager already has: the bot's close, the half close and the break-even stop
move. They only take profit earlier or tighten. They never widen a stop, move a take profit further away or reopen a
trade. Every existing exit keeps running, and whichever comes first wins (M-6).

---

## 2. What exists

| Capability | Where | Use in Phase 5 |
|---|---|---|
| Stop, take profit, trails, lock, emerging ladder (off), scheduled close | `trade_manager/manager.py` `step()` | Unchanged; they run first |
| Half close by the bot (band close; a strategy's own half target) | `step()` 3 / 3b; the order sender's half close | The M-2 half close (never twice: "half close never executes twice", 7 December) |
| Break-even stop move at IG | `break_even_after`, `_move_stop` (confirmed by IG, 3 attempts) | The M-2 break-even |
| Bot close of a trade on a structural event | `TradeManager.close_now`; STP structural's zone-break close after each candle (`_stp_structural_breaks`) | M-3 and M-4 |
| The trade's state at open (`market_state`), saved and restored | `plan(...)`, `open_trades.json`, the order journal | The premise is saved the same way |
| Destination, arrival, rejection, continuation; range edges and their events; regime transitions | Phases 2–3 (`ctx.journey`, `ctx.regime`) | The events M-2 to M-5 act on |
| The context of the candles finished before the idea | Phase 4 (`ContextBefore`) | The premise, recorded at entry |

---

## 3. The method

### M-1. The premise, recorded at entry

When a trade opens, the trade manager records its **premise**, its **destination** and its **invalidation**. All
three come from the context Phase 4 admitted it with:

| Regime at entry, trade's side | Premise | Destination | Invalidated when |
|---|---|---|---|
| RANGING; a sell from the top / a buy from the bottom (the only rejection entries Phase 4 admits there) | **edge trade** | the opposite edge's zone | the hourly layer confirms a breakout **through the edge it traded from** (the regime leaves RANGING that way) |
| EMERGING, TREND or AT BARRIER; the trade **with** the journey | **journey trade** | the journey's destination (or none in the map) | the journey's breakout fails (false breakout, so RANGING); it stalls (RANGING); it reverses; it is invalidated (Phase 2 J-rules) |
| AT BARRIER or REVERSAL RISK; the trade **against** the journey (A-3) | **turn trade** | the first inner Major or Moderate zone (the end of Phase 4's band) | the journey continues through the zone it turned from (the regime returns to EMERGING or TREND that way) |
| CORRECTION, UNKNOWN, no context, or opened before the switch was on | **none** | — | — (existing exits only) |

The premise is saved with the trade (in `open_trades.json` and the order journal) and survives a restart. Its text
goes into the trade's opened record, for example:
> "premise: edge trade from the top Major 12999.1-13010.1; destination: the bottom Major 12972.8-12979.8;
> invalidated by a confirmed breakout above 13007.0"

### M-2. Arrival at the destination: half close and break-even

The first time price **arrives** at the trade's destination after the trade opened, by the existing rules:
- a journey trade: the journey ARRIVED at its destination (the 3-pip touch);
- an edge trade: the range records "testing the bottom" for a sell from the top, or "testing the top" for a buy from
  the bottom;
- a turn trade: price touches the inner zone by the same 3-pip rule.

Then:
- **half the trade is closed by the bot**, unless a half close has already been done, in which case it is skipped;
- **the stop on the rest is moved to break-even** at IG (by the existing confirmed path), if that is tighter than
  the stop IG holds.

### M-3. Rejection at the destination: close the rest

If the destination then **rejects** price, by the existing rules (journey REJECTED at its destination, or "rejected at
the bottom/top" for an edge trade), the bot **closes the rest**. The move has reached its structural end and turned.

### M-4. The premise invalidated: close

When the trade's invalidation in M-1 happens (a confirmed structural event, never a 5-minute reading), the bot
**closes the trade**, in full or what remains.

### M-5. Continuation: nothing more

If price **continues through** the destination (2 closes beyond its far edge, Phase 2), the trade keeps running on its
existing exits with its stop at break-even. A journey trade's destination becomes the journey's next one, so M-2 and
M-3 apply there again. The second arrival moves the stop to break-even again, which changes nothing; there is no
second half close.

### M-6. Rules of engagement

- **Order:** the existing `step()` runs first (scheduled close, stop, lock, trails, band close, the strategy's own
  half close, take profit). Phase 5 acts after it, on the same finished candle, at that candle's close. This is the
  same timing as STP structural's zone-break close.
- **Never loosens:** no stop is widened, no take profit is moved further away, no trade is reopened, no position is
  added to. A break-even move is sent only if it is tighter than the stop IG holds.
- **Live confirmation:** closes, half closes and stop moves go through the existing paths. They count only when IG
  confirms them, with the existing retries.
- **Records:** each action is recorded in the trade manager's decisions as `structure: <event>` with its cause, for
  example "the up journey was rejected at Major 13010.5-13020.5 (test 9)". It appears on the trade's closed record
  and in the daily review.

### M-7. Scope

- **Every strategy except STP structural.** STP structural keeps its own structural exits (zone break, structure
  break, its half close and extended take profit; owner, 7 December, D-5). It already closes on STP's own structure,
  so adding Phase 5 would give it two half closes and two sets of structural closes (P5-D4).
- Trades with no premise (M-1) keep only their existing exits.

---

## 4. Worked examples: 4–8 December

These show which structural event Phase 5 would have acted on in each trade's life, and what actually ended the
trade. **This is classification only: no simulated result (PD-05, CF-05).**

### Trades Phase 4 now admits

| Trade | Premise at entry | Structural events while open | Phase 5 action | How it actually ended |
|---|---|---|---|---|
| **Tue 8 Dec 11:06 level reversal buy** (live at the deploy) | journey trade (AT BARRIER up, already at its destination 13010.5–13020.5) | **11:15** journey rejected at the destination (test 9) → REVERSAL RISK up; 11:25 false breakout → RANGING | **M-3 at 11:15: close** (it was already at its destination, so the rejection ends it) | stopped by IG at 11:44 (12992.7) |
| Fri 07:40 EMA pullback sell, Fri 07:45 slow grind sell | journey trades (EMERGING down) | **08:15** arrived at the destination Major 12938.7–12950 → AT BARRIER down | **M-2 at 08:15: half close and break-even** | stopped by IG at 08:23 and 08:24 |
| Fri 07:10 Asian range breakout sell | journey trade | none before its exit | none | trailed stop at 07:35 |
| Fri 09:29 slow grind sell | journey trade, no Major destination in the map | none before its exit (the stall to RANGING came at 12:15) | none: exhaustion is Phase 6 | stopped by IG at 11:22 |
| Mon 09:40 bounce 5m sell | edge trade from the top 13007.6–13018; destination the bottom 12972.8–12981.9 | none before its exit (the bottom was first tested at 12:50) | none | closed at 11:10 |
| Mon 11:35 range trade sell | edge trade from the top | none before its exit | none | band close at 12:24 |
| Mon 13:15 bounce 5m buy | edge trade from the bottom; destination the top | the bottom tested again at 14:00. That is not an invalidation: only a confirmed breakout below is | none | break-even stop at 14:02 |

### The method on cases Phase 4 refuses or that had no trade (test cases at real times)

| Case | Premise | Events | Phase 5 action |
|---|---|---|---|
| Tue 07:45 sells (level reversal; STP structural) | edge trade from the top (RANGING 12975.3–13007.0); destination the bottom 12972.8–12979.8 | **08:35** testing the bottom; **08:55** rejected at the bottom | the level reversal: **M-2 at 08:35, M-3 at 08:55**. STP structural: its own exits (M-7). In fact both were stopped by IG at 10:19 and 10:27 |
| A buy with the journey at Fri 12:55 (EMERGING up, against the 4-hour journey; destination 12989.9–13000) | journey trade | **13:05** false breakout → RANGING | **M-4 at 13:05: close** |
| A buy with the journey at Mon 08:45 (AT BARRIER up, already arrived at 13007.6–13018) | journey trade (arrival before entry: no M-2) | **09:20** false breakout → RANGING | **M-4 at 09:20: close** |

Monday 06:20, 08:02 and 11:24, and Friday 17:11, were entered in RANGING with no edge event at their boundary.
Phase 4 refuses them, and under M-1 they would have no premise.

**An entry already at its destination** (Tuesday 11:06, Monday 08:45) gets no M-2, because the arrival came before
the trade. Its rejection or invalidation still applies (M-3, M-4).

**What Phase 5 does not reach:** Friday's 08:50 and 09:29 sells gave back their gains with no structural event before
their stops. There was no Major destination in the map and the stall came later. That is the late-move exhaustion of
Phase 6.

---

## 5. Implementation (on approval)

- **`analyser/regime.py`:**
  - `premise(ctx, direction, price)` gives the premise, destination and invalidation (M-1);
  - `management_event(premise, ctx)` reads the context of the candle just finished and gives the event (arrival,
    rejection, invalidation, continuation) and its cause. Both are pure.
- **`trade_manager/manager.py`:**
  - `ManagedTrade.premise`, saved and restored like `market_state`;
  - `TradeManager.on_structure(ctx, now)` acts on each open trade's event through the existing half-close,
    break-even and close paths, and records each decision.
- **`trading/engine.py`:**
  - when a trade opens, record its premise (the same context its admission used);
  - after each finished candle, call `on_structure` with the published context of that candle, beside
    `_stp_structural_breaks`;
  - in a replay, use its own engine.
- **Switch:** `REGIME_MANAGEMENT` (off if left out), which needs `MARKET_CONTEXT`. It is separate from
  `REGIME_ADMISSION`, so each can be undone on its own.
- **No change to:** the existing exits and their numbers, the order sender, STP structural, the planner, the analyser's
  five states, or admission.

---

## 6. Functional acceptance criteria

| ID | Criterion |
|---|---|
| P5-FAC-1 | With `REGIME_MANAGEMENT` off, the trade manager's decisions are identical to today (replay of 4–8 December) |
| P5-FAC-2 | M-1: each example in §4 gets the premise, destination and invalidation shown, from the context at its entry |
| P5-FAC-3 | Tuesday 11:06 level reversal buy: M-3 close at the 11:15 candle, cause "the up journey was rejected at Major 13010.5-13020.5" |
| P5-FAC-4 | Friday 07:40 and 07:45 sells: M-2 at 08:15 (half close, break-even) |
| P5-FAC-5 | The edge trade (Tuesday 07:45 level reversal, as a test case): M-2 at 08:35, M-3 at 08:55 |
| P5-FAC-6 | Journey-trade test cases: a buy at Friday 12:55 is closed by M-4 at 13:05 (false breakout); a buy at Monday 08:45 (already arrived: no M-2) is closed by M-4 at 09:20 |
| P5-FAC-7 | No action where §4 shows none (Friday 07:10, 09:29; Monday 09:40, 11:35, 13:15) |
| P5-FAC-8 | Synthetic: never loosens; half close never twice; a trade with no premise is untouched; continuation (M-5); restart keeps the premise; STP structural untouched |
| P5-FAC-9 | Live actions go through the existing confirmed paths; a close or move IG does not confirm is retried as today |

## 7. Decisions for the owner

| ID | Question | Recommendation |
|---|---|---|
| P5-D1 | M-1: record each trade's premise, destination and invalidation at entry from the admission context | Yes |
| P5-D2 | M-2: at arrival at the destination, half close plus break-even. The alternative is **break-even only** (no half close) | Yes (half close plus break-even) |
| P5-D3 | M-3 and M-4: close on rejection at the destination and on the premise's invalidation | Yes |
| P5-D4 | M-7: STP structural keeps its own exits and is outside Phase 5 | Yes: otherwise it would have two sets of structural exits |
| P5-D5 | `REGIME_MANAGEMENT` switch (off if left out), separate from `REGIME_ADMISSION`, needing `MARKET_CONTEXT`; deployment requested separately after implementation | Yes |
| P5-D6 | P5-FAC-1 to P5-FAC-9 as Phase 5's completion test | Yes |

On approval, Phase 5 is built on the branch `market-context-phase1` (from `d210374`) with its tests and an
implementation note. Its deployment then comes to the owner as its own request. Phase 6 (exhaustion and reversal) is
designed only with approval.

---

## Appendix: notes from the deployment of Phases 1–4

- **`LEVEL_STOPS=on` in `.env` is inert.** Nothing in the current code reads it, like the four lines in P1-D7.
  Removing it is the owner's housekeeping.
- **The context's start-up pass delays the broker login by about 90 s** (deployment request §7). Moving it after the
  login is a separate decision.
