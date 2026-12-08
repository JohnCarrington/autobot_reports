# Phase 6 design: exhaustion and reversal integration

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 6 of 6. **Status:** design for the owner's approval. **Nothing is built.**
**Date:** Tuesday 8 December 2026.
**Builds on:** Phases 1–5, live since today (`7a19335`: the context, journey, regime, admission and trade management).
**Bounds:**
- no new governing component, no new number;
- no profitability backtesting, no parameter optimisation, no speculative restriction (PD-05);
- STP stays independent; STP authority and C2 stay off (PD-03);
- every part must change how the bot trades (PD-08).

---

## 1. Summary

**What the evidence allows.** The 4–6 December research looked for a way to call the end of a move *before* the
structure turns. It found none:
- trend end calls, exhaustion features, remaining travel, projection families, TD counts, wave counts;
- the termination model.

Each did no better than its controls (§2). A Phase 6 that refused trades or closed them on a *predicted* exhaustion
would be a speculative restriction (PD-05). Friday 4 December shows why: the low at 12917.3 had no structural marker
beforehand. There was no zone, pivot, swing or limit near it. **Phase 6 therefore uses only confirmed structural
evidence that a move has ended or is turning.**

**Most of that is already integrated** by Phases 3–5 (§3):
- a journey rejected at its destination;
- a false breakout;
- a stall;
- a reversal;
- rejections at a range edge.

**Phase 6 closes the two gaps that remain:**

| Rule | Gap | Change in trading (existing paths only) |
|---|---|---|
| **X-1** | The **4-hour journey** has a destination, but its arrival is a per-candle reading that flickers (§4.1). No rejection or continuation is confirmed, so the larger move's end is never a structural event | The Phase 2 confirmation rules (J-6 arrival, J-7 continuation, J-8 rejection) are applied to the 4-hour journey. Admission: continuation into the 4-hour journey's destination waits until it continues through (as A-3). Management: a journey trade with no hourly destination takes the 4-hour one (M-2/M-3) |
| **X-2** | The hourly layer's own **developing reversal** against an open journey trade is not acted on. Phase 5 acts only on the reversal once it is confirmed | At a developing reversal against a journey trade in profit: stop to break-even (tighten only). The confirmed reversal still closes it (M-4, unchanged) |

**Not in Phase 6:**
- predictive exhaustion (no validated method; P6-D3);
- the 4-hour layer's STP-derived condition (CORRECTION_ACTIVE and so on), which stays context only (PD-03).

---

## 2. The evidence on exhaustion (already done; nothing repeated)

| Study (all in the reports or branches named) | Finding |
|---|---|
| Research 6, trend exhaustion (4 Dec) | 2,894 established-trend end calls: 47% reversed, 50% continued, the same as a random hourly moment at the same pullback depth. Holding the pullback fixed, nothing separates a pullback from a reversal (EMA, RSI, MACD tiring, time, size). The structure break comes after the trend has ended |
| TD Sequential (4 Dec) | Setup 9 and countdown 13 on 15m/1h/4h: no better than ordinary bars, no advance warning |
| Research 3, remaining travel (4 Dec, closed by the owner) | No cut-off on travel or room improves the trades; the D-7 measure refuses 5 winners and 0 losers |
| Trend termination methodology (5 Dec, frozen da64867) | Median error 27.6 pips against 12.3 for the baseline; exhaustion readings do not change the move left |
| DeMark methodology (5 Dec, frozen 1dc1fb0) | No combination met the criterion; maturity stages equal matched controls |
| Termination model (6 Dec, frozen cf4cbe3) | Clock and geometry carry everything; Fibonacci, levels, DeMark, momentum and the higher timeframe add nothing out of sample. The reversal-extent model passes as a *projection*, but no trading use is defined or validated |
| Friday 4 December (this design, from the context) | From 09:00 the down journey had passed its last Major zone (Major 12938.7–12950) at 1.43 ADR. Neither the hourly nor the 4-hour journey had a destination ahead. The low 12917.3 (about 10:30) sat on nothing in the map: the daily S3 was 12873.6, the previous day's low 12951.5, the 4-hour swing lows far above. Nothing structural could have called it in advance |

**Consequence:** Friday's 08:50 and 09:29 sells cannot be fixed by an exhaustion rule without a speculative number.
The 08:50 sell is already refused by Phase 4 (AT BARRIER: continuation into the destination). The 09:29 sell
followed a confirmed continuation through that zone, and it stays a legitimate trend trade (RB-6). Its own stop
decides.

---

## 3. What Phases 3–5 already integrate

| Confirmed evidence that a move has ended or is turning | Admission (Phase 4) | Management (Phase 5) |
|---|---|---|
| Journey rejected at its destination → REVERSAL RISK | A-3: continuation with the journey refused; a turn trade admitted only inside the band | M-3: a journey trade closed |
| False breakout or stall → RANGING | A-1: continuation refused until a confirmed breakout | M-4: a journey trade closed |
| Confirmed opposite move (reversal) | The regime turns; trades follow the new direction | M-4: a journey trade closed |
| Rejection at a range edge | A-2: rejection entries only at that edge, inside the band | M-3: an edge trade closed when its destination edge rejects |
| Breakout through the edge an edge trade traded from | A-1 then follows the breakout | M-4: closed |
| Arrival at the destination | A-3: continuation into it waits | M-2: half close and break-even |

What is left is the **4-hour journey** (§4.1) and the hourly **developing reversal** in management (§4.2).

---

## 4. The method

### X-1. Confirmed events for the 4-hour journey

**4.1 Today.** The 4-hour journey (Phase 2, J-10) gives:
- its direction (from the 4-hour layer);
- its origin and extreme;
- a destination (the first Major zone ahead of price);
- an `arrived` flag.

The flag is worked out afresh on every candle from price alone, so it flickers. On Friday 4 December it read arrived
at 08:25, not at 08:30, arrived again at 08:35, then not. It counts no tests and confirms no rejection or
continuation.

**4.2 The rule.** Apply to the 4-hour journey the same rules the hourly journey uses, with no number new:
- **arrival** (J-6): the planner's 3-pip touch from the journey's side, each a test, re-armed by a candle wholly
  clear of the zone;
- **continuation** (J-7): after arrival, 2 finished 5-minute closes beyond the far edge, and the next Major zone
  becomes the destination;
- **rejection** (J-8): after arrival, 2 closes back beyond the near edge, outside the 3-pip distance.

The 4-hour journey's direction and origin still come from the 4-hour layer (STP's swing calculations, as context
only). Its condition class is not read.

**4.3 Used in admission (as A-3, one level up).** While the 4-hour journey has ARRIVED at its destination, or was
REJECTED there and has not continued, two rules apply:
- a continuation strategy in the 4-hour journey's direction is refused: "continuation into the 4-hour journey's
  destination waits until it continues through it";
- a rejection strategy against it is positioned by Phase 4's band, against that zone.

Nothing changes otherwise, and nothing at all in RANGING: the range rules already decide there (A-1, A-2).

**4.4 Used in management.** A journey trade whose hourly journey has no destination ("no Major destination in the
map") takes the 4-hour journey's destination when the 4-hour journey goes the same way. Arrival there gives M-2 (half
close and break-even). The 4-hour journey's confirmed rejection there gives M-3 (close).

### X-2. Developing reversal against an open journey trade

When the hourly layer confirms a **developing reversal** against an open journey trade (its own rule; the regime
becomes REVERSAL RISK in the trade's direction without a journey rejection), and the trade is in profit at that
candle's close, its stop is moved to **break-even**:
- only if tighter than the stop IG holds;
- by the existing confirmed path;
- once per trade.

A trade not in profit is left to its stop. The reversal once confirmed (an opposite move) still closes it by M-4,
unchanged.

### X-3. Rules of engagement

These are the same as Phase 5 M-6:
- the trade's own exits run first;
- tighten only;
- each action is confirmed by IG, with the existing retries;
- each is recorded as `structure: <event>: <cause>`.

STP structural stays outside, with no premise and no structural management (P5-D4). As a strategy it remains subject
to admission, including X-1's (P4-Q1).

---

## 5. Worked examples (4–8 December)

| Case | X-1 | X-2 |
|---|---|---|
| Fri 07:40 and 07:45 sells | The 4-hour journey's destination is the same zone as the hourly one (Major 12938.7–12950). The hourly arrival at 08:15 already gives M-2; X-1 adds nothing | No developing reversal |
| Fri 08:50 sell | Already refused by Phase 4 at AT BARRIER. X-1 would also refuse it once the 4-hour arrival is confirmed (08:20 or 08:25) | — |
| Fri 09:29 sell | Neither journey has a destination ahead. No X-1 action; its own exits decide (§2) | No developing reversal before its stop (the stall to RANGING came at 12:20) |
| Mon 7 and Tue 8 Dec | The 4-hour journey is down (BEARISH, CORRECTION_ACTIVE) with price rising inside it, and the regime is mostly RANGING. X-1 changes nothing; the range rules decide | The hourly layer was ranging or emerging throughout (30 hourly state changes from 30 Nov to 8 Dec, none a developing reversal) |

**Honest reading:** in the 4–8 December examples X-1 and X-2 change little. The weekly trades were decided by the
range rules and by hourly arrivals and rejections, which Phases 4 and 5 already cover. X-1 matters when the larger move
reaches its own destination after the hourly map has run out, or the hourly destination differs from it. X-2 matters
in an established hourly trend, which this week did not have. Both rest on existing confirmation rules, so their
acceptance tests are the real-candle Friday cases above plus synthetic cases. There is no claim of profit (PD-05,
CF-05).

---

## 6. The termination recorder and PD-08

The prospective termination recorder runs outside the trading path:
- an hourly job from the research worktree, writing to `~/research/termination_observation`;
- every methodology, kept on the owner's instruction (6 December).

It feeds nothing in trading. That conflicts with PD-08, which allows no permanent observation-only capability. Phase 6
does not integrate it, because no method in it has a validated trading use (§2). For the owner (P6-D4):
- **(a)** keep it as research outside the programme, separate from the Market Analyser, until the owner reviews its
  record;
- **(b)** stop it now.

Recommendation: (a), with a review date set by the owner, because the owner activated it on purpose.

---

## 7. Implementation (on approval)

- **`analyser/journey.py`:** a confirmations tracker for the 4-hour journey (arrival with tests, continuation,
  rejection), reusing the hourly journey's code paths. Its destination is tracked from the 4-hour journey's start, as
  the hourly one is (live, a restart and a replay agree).
- **`analyser/regime.py`:**
  - in `admission`, the 4-hour rule (X-1 4.3) after A-1 to A-3;
  - in `premise` and `management_event`, the 4-hour destination for a journey trade with none (X-1 4.4) and the
    developing-reversal break-even (X-2).
- **No new switch for X-1 admission or for management.** These are extensions of the approved Phase 4 and Phase 5 rules,
  behind `REGIME_ADMISSION` and `REGIME_MANAGEMENT`. Alternatively, a switch of their own, `REGIME_EXHAUSTION` (off if
  left out), so they can be undone separately (P6-D5).
- **No change to:** the existing exits, STP structural, the planner, the five states, or the strategies' own rules.

---

## 8. Functional acceptance criteria

| ID | Criterion |
|---|---|
| P6-FAC-1 | With Phase 6 off (P6-D5), admission and management are identical to `7a19335` |
| P6-FAC-2 | The 4-hour journey on Friday 4 December gives one arrival at Major 12938.7–12950, with test counting, instead of the flickering flag. Its continuation through the zone at about 09:00 is confirmed, then "no Major destination in the map" |
| P6-FAC-3 | X-1 admission: a continuation sell after the 4-hour arrival and before its continuation is refused with the 4-hour reason; after the continuation it is admitted (Friday 09:29 stays admitted) |
| P6-FAC-4 | X-1 management: synthetic. A journey trade with no hourly destination takes the 4-hour one; arrival gives M-2 and rejection M-3 |
| P6-FAC-5 | X-2: synthetic. A developing reversal against a journey trade in profit moves the stop to break-even once; not in profit, nothing; never loosens; the confirmed reversal still closes it |
| P6-FAC-6 | Nothing reads the 4-hour condition class, STP authority, C2 or the broker; STP structural gets no premise |
| P6-FAC-7 | Live actions go through the existing confirmed paths with their retries |

## 9. Decisions for the owner

| ID | Question | Recommendation |
|---|---|---|
| P6-D1 | X-1: give the 4-hour journey the Phase 2 confirmations (J-6 to J-8) and use them in admission (continuation into its destination waits) and management (its destination for a journey trade with no hourly one) | Yes |
| P6-D2 | X-2: break-even on a developing reversal against a journey trade in profit. The alternative is close | Yes (break-even) |
| P6-D3 | No predictive exhaustion rule (no travel, ADR, count, divergence or projection threshold), on the evidence in §2 | Yes |
| P6-D4 | The termination recorder: (a) keep it as research outside the programme until the owner reviews it, or (b) stop it | (a) |
| P6-D5 | Switch: inside `REGIME_ADMISSION` / `REGIME_MANAGEMENT`, or its own `REGIME_EXHAUSTION` (off if left out) | Its own switch, so it can be undone separately |
| P6-D6 | P6-FAC-1 to P6-FAC-7 as Phase 6's completion test | Yes |

On approval, Phase 6 is built on `market-context-phase1` (from `7a19335`) with its tests and an implementation
note. Its deployment comes to the owner as its own request. With Phase 6 the six-phase programme is complete.
