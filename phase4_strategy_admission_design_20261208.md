# Phase 4 design: strategy admission by the market regime

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 4 of 6. **Status:** design for the owner's approval. **Nothing is built.**
**Date:** Tuesday 8 December 2026.
**Builds on:** Phases 1–3 (the Market Context, the price journey, the market regime). All three are built and
functionally verified on branch `market-context-phase1`, awaiting integration. **This phase is their first trading
consumer** (PD-08, P1-D8).
**Requirements carried:**
- PD-09 (RB-1 to RB-6, ranging markets);
- P4-Q1 (all strategies, including STP structural);
- P4-R1 (rejection at the boundary, positioned relative to it, no chasing, existing structure rather than arbitrary
  distances; no STP authority, no C2, no universal restriction on trend trading).

**Bounds:** no separate admission mechanism, no profitability backtesting, no parameter optimisation, no production
change.

---

## 1. Summary

Admission stays where it is: `strategies/common.py` `check()` → `allowed()`. Every strategy's idea already passes
through it, including STP structural and the strategies exempt from the state check. Phase 4 adds **one more source of
refusal reasons** there, read from the regime. No new component, process or gate is added after it.

**The method, in one paragraph.** In a confirmed range:
- trend-continuation strategies do not trade;
- a sell is admitted only when the range's top has just been tested or rejected, and the entry is still in the band
  between that edge's zone and the first structural zone inside the range;
- a buy is the mirror image at the bottom.

Once price has reached the inner zone, the rejection has been used: entering there is chasing, and in practice it
means selling into the next support. When the hourly layer confirms a breakout, the regime leaves RANGING and
trend-continuation is admitted again by the existing checks. That happens 2 five-minute closes beyond the boundary,
about 10 minutes after the break. The same principle applies at a journey's destination (AT BARRIER, REVERSAL RISK).
In every other regime the existing checks are unchanged.

Every boundary in the method is a zone the context already works out (the planner's zones, the hourly range,
the journey's destination). **No new distance or number.**

On 4–8 December's 23 entries, the method gives the result the roadmap expects for every acceptance example (§5),
and leaves Friday's breakout sells to the existing checks.

---

## 2. Today's admission, and where the regime enters

`allowed()` collects every refusal reason from these checks:
- the strategy's switch;
- the 5-minute state table `ALLOWED_IN` (except for the bounce and the session strategies, which it never checks);
- the direction rule.

The engine's later filters (against-trend, entry filters, the consolidation rules P1/P3, Option A) follow unchanged.

**Phase 4 adds `regime_reasons(...)` to that list.** It applies to every strategy, including the bounce, the session
strategies and STP structural (P4-Q1). It refuses; it never admits a trade the existing checks refuse. The existing
5-minute check stays alongside it (P4-D5).

---

## 3. The method

### Strategy groups (from what each strategy trades)

| Group | Strategies | What it trades |
|---|---|---|
| **Continuation** | slow grind, EMA pullback, breakout, Asian range breakout | a move continuing in its direction |
| **Rejection** | range trade, level reversal, Bollinger bounce (hourly), Bollinger bounce 5m, session sweep, New York open reversal, **STP structural** | a turn at a level or zone |

### A-1. RANGING: continuation (RB-4, RB-5, RB-6)

A continuation strategy is refused while the regime is RANGING:
> "regime RANGING 12972.8–13012.7: moves within the range are not a trend (continuation waits for a confirmed breakout)"

**A genuine breakout** (H-3: 2 five-minute closes beyond the hourly boundary) changes the regime to EMERGING. From
then on, continuation is admitted by the existing checks. A false breakout returns the regime to RANGING.

### A-2. RANGING: rejection strategies (RB-2, RB-3, P4-R1)

**A sell** is admitted only when both of these hold:
1. **Association with the resistance boundary.** The range's latest edge event is at the **top**: either *testing
   the top* (price within 3 pips of the top's zone, so the strategy's own rejection signal is the rejection there),
   or *rejected at the top* (the edge's 2-close rejection).
   - If the latest edge event is at the bottom, or there is none, the sell is refused.
2. **Positioned relative to that boundary (no chasing).** The entry is **above the top of the first Major or
   Moderate zone inside the range below the top's zone** (the inner zone).
   - Between the inner zone and the edge zone, price is still at the boundary.
   - Inside or below the inner zone, the rejection has been used, and the sell would be into the next support.
   - **When there is no inner zone on that side:** the limit is the close that confirmed the rejection (the sell is
     at or above it). During a test, the limit is the rejection line (the zone's near edge less the existing 3-pip
     distance).

**A buy** is the mirror image at the bottom.

The rejection becomes stale by itself. A new test at either edge replaces it as the latest edge event, and price
reaching the inner zone ends the band.

Reason when refused, for example:
> "regime RANGING 12975.3–13007.0: the entry 12990.8 is inside the inner zone Major 12987.9–12997.9, past the band
> at the top (rejected at Major 12999.1–13010.1 at 07:30, test 2): chasing after the rejection"

### A-3. AT BARRIER and REVERSAL RISK: the journey's destination is the edge (P4-D3)

- **Continuation in the journey's direction is refused.** It is trading into a destination that is being tested
  (AT BARRIER) or has just rejected the move (REVERSAL RISK). It is admitted again when the journey continues through
  the zone, because the regime then returns to EMERGING or TREND.
- **Rejection strategies against the journey** follow A-2, with the destination zone (AT BARRIER) or the rejected zone
  (REVERSAL RISK) as the edge.
- **Rejection strategies with the journey** follow the existing checks.

This goes beyond the ranging-market requirement, so it is a separate decision (P4-D3). It is the same structural
situation as a range edge: a move at its structural barrier.

### A-4. Every other regime: existing checks only

- TREND, EMERGING and CORRECTION: no regime reason. Trend trading stays exactly as it is today (P4-R1: no universal
  restriction).
- UNKNOWN, no context, or the context out of date: no regime reason. The existing checks decide, as today. The idea
  records "no regime".

### A-5. Records

Every idea records the regime, the latest edge event and the band at its moment. When the regime refuses an idea,
its reason goes into the idea's `blocked_by` with the others. Records and the daily review show which ideas the
regime refused.

---

## 4. Implementation (on approval)

- **`analyser/regime.py`:** a function `admission(ctx, strategy_group, direction, price)` that returns the reason
  (or none) and the band. It is pure: it reads only the context passed in.
- **`strategies/common.py`:**
  - the strategy groups (§3);
  - `allowed()` adds `regime_reasons(...)` when `REGIME_ADMISSION` is on and a context is given;
  - `check()` takes the context.
- **Context passed in, never looked up inside:**
  - live: `analyser.context.current(settings, now)`, the context of the last finished candle, published by the price
    service before the engine runs;
  - replays and tests: the engine stepped on the stored candles.
- **Switch:** `REGIME_ADMISSION` (off if left out), in the existing switch list and `.env.example`. With it off,
  ideas are identical to today, which is tested.
  - It needs `MARKET_CONTEXT` on. If `REGIME_ADMISSION` is on without it, start-up warns and the regime gives no reasons.
- **Guard tests:**
  - "nothing in trading reads the regime" becomes "only `strategies/common.py` reads it, behind `REGIME_ADMISSION`";
  - the planner guard is unchanged (no planner import in strategies);
  - STP authority and C2 stay off and unread.
- **No change to:** STP structural's watcher, stops and targets; the trade manager; the planner; the recorder; the
  analyser's five states.

**Deployment** (Phases 1–4 together, with `MARKET_CONTEXT=on` and `REGIME_ADMISSION=on`) is a separate request for
the owner's approval, after implementation.

---

## 5. Worked examples: every entry of 4–8 December 2026

The method applied to the context at each entry, as the live engine would have had it. **This is classification only,
with no results (PD-05, CF-05).**

| Entry (UTC) | Strategy | Side | Regime at entry | Edge event / zone | Inner limit | Phase 4 | Roadmap expects |
|---|---|---|---|---|---|---|---|
| Fri 01:08 | slow grind | sell | RANGING (pos 9) | — | — | **Refuse** (A-1) | (refuse: continuation) |
| Fri 07:10 | Asian range breakout | sell | EMERGING down | — | — | existing checks | keep (RB-6) |
| Fri 07:40 | EMA pullback | sell | EMERGING down | — | — | existing checks | keep |
| Fri 07:45 | slow grind | sell | EMERGING down | — | — | existing checks | keep |
| Fri 08:50 | EMA pullback | sell | AT BARRIER down (12938.7–12950) | — | — | **Refuse** (A-3, P4-D3) | (not listed) |
| Fri 09:29 | slow grind | sell | EMERGING down | — | — | existing checks | keep |
| Fri 14:17 | bounce 5m | sell | REVERSAL RISK up (rejected 13003.8–13014.2) | — | 13000.0 | **Refuse** (A-3: 12983.7 past the inner zone) | (not listed) |
| Fri 17:11 | bounce 5m | buy | RANGING (pos 94) | testing the **top** | — | **Refuse** (a buy at the top) | (not listed) |
| Mon 06:20 | EMA pullback | buy | RANGING (74) | — | — | **Refuse** (A-1) | Refuse |
| Mon 08:02 | EMA pullback | buy | RANGING (79) | — | — | **Refuse** | Refuse |
| Mon 08:22 | level reversal | buy | RANGING (94) | testing the top | — | **Refuse** | Refuse |
| Mon 09:40 | bounce 5m | sell | RANGING (78) | testing the top 13007.6–13018 (09:20) | 13000.5 | **Admit** (13003.3 in the band) | Admit |
| Mon 10:46 | level reversal | sell | RANGING (57) | rejected at the top (09:40) | 13000.5 | **Refuse** (12992.8: chasing) | Refuse |
| Mon 11:24 | breakout | buy | RANGING (83) | — | — | **Refuse** (A-1) | Refuse |
| Mon 11:24 | level reversal | buy | RANGING (83) | testing the top | — | **Refuse** | Refuse |
| Mon 11:35 | range trade | sell | RANGING (71) | rejected at the top (11:30, test 2) | 13000.5 | **Admit** (13001.1 in the band) | Admit |
| Mon 12:50 | level reversal | sell | RANGING (30) | rejected at the top (11:30) | 12998.4 | **Refuse** (chasing) | Refuse |
| Mon 13:15 | bounce 5m | buy | RANGING (29) | rejected at the bottom 12972.8–12981.9 (13:10) | 12987.9 | **Admit** (12987.1 in the band) | location rule decides |
| Mon 15:58 | level reversal | sell | RANGING (41) | rejected at the **bottom** | — | **Refuse** | Refuse |
| Mon 17:10 | breakout | buy | RANGING (58) | — | — | **Refuse** (A-1) | Refuse |
| **Tue 07:45** | level reversal | sell | RANGING (51) | rejected at the top 12999.1–13010.1 (07:30, test 2) | 12997.9 | **Refuse** (12990.8 inside the inner zone 12987.9–12997.9) | **Refuse** |
| **Tue 07:45** | STP structural | sell | RANGING (51) | the same | 12997.9 | **Refuse** | **Refuse** (P4-Q1) |
| **Tue 09:22** | STP structural | buy | RANGING (38) | rejected at the bottom 12972.8–12981.1 (09:15, test 13) | 12987.9 | **Refuse** (12989.2 inside the inner zone above support) | (new: this morning) |

**Tuesday 07:45 in words.**
- The top of the range is the Major zone 12999.1–13010.1. Directly below it, 1.2 pips away, is another Major zone,
  12987.9–12997.9 (daily pivot, London low, hourly swing high).
- After the 07:30 rejection, any sell in or below 12997.9 is a sell into that zone. Both sells were inside it.
- A sell at this top is admitted only while price is still at the top, on a strategy's own rejection signal during
  the test.

**Tuesday 09:22** is a third STP structural entry this morning, after the owner's message: a buy after the 13th
rejection at support, entered 1.3 pips inside the Major zone above it. By the same rule it is chasing.

**Consequences, stated without totals (P4-Q2):**
- Monday 06:20 and 08:02 (EMA pullback buys) and Friday 01:08 (slow grind) are refused by A-1. They were winners.
  This is the cost the owner accepted in RB-5.
- A-3 refuses Friday 08:50 and 14:17, beyond the ranging requirement. That is why it is a separate decision.

---

## 6. Requirements and how the method meets them

| Requirement | How |
|---|---|
| RB-1 recognise and keep the boundaries | Phase 3 regime: the hourly range and its edge zones, held through 5-minute noise and the weekend |
| RB-2 sell at resistance after rejection | A-2: a sell needs the latest edge event at the top (testing or rejected) |
| RB-3 buy at support after rejection | A-2, mirror image |
| RB-4 moves within the range are not trends | Regime (Phase 3); A-1 |
| RB-5 no continuation toward the opposite boundary | A-1 |
| RB-6 genuine breakouts stay tradable | The hourly 2-close confirmation changes the regime; continuation admitted 10 minutes after the break |
| P4-Q1 all strategies, including STP structural | `regime_reasons` applies before every exemption in `allowed()` |
| P4-R1 positioned, no chasing, no arbitrary distances | The band ends at the first inner Major or Moderate zone, or at the rejection's own close; no new number |
| No STP authority, no C2 | Neither is read; both switches stay off; STP zones decide nothing for other strategies |
| No universal trend restriction | TREND, EMERGING and CORRECTION untouched (A-4) |
| No separate mechanism | Reasons added in the existing `allowed()` |
| Fail safe | No context means no regime reasons; the existing checks decide, as today |

---

## 7. Functional acceptance criteria

| ID | Criterion |
|---|---|
| P4-FAC-1 | With `REGIME_ADMISSION` off, ideas are identical to today on 4–8 December (test) |
| P4-FAC-2 | The 23 entries of §5 give the stated Phase 4 result, each with its reason, from the context stepped on the stored candles |
| P4-FAC-3 | Tuesday 07:45: both sells refused, with the inner-zone reason; STP structural included |
| P4-FAC-4 | Monday: continuation refused all day in the range; the 09:40 and 11:35 sells and the 13:15 buy admitted; the mid-range sells refused |
| P4-FAC-5 | Breakouts: at Friday 05:35, 06:20 and 12:50 (confirmed) continuation is admitted by the existing checks; at Friday 06:05 and 13:05 and Monday 09:20 (false) the regime refuses it again |
| P4-FAC-6 | TREND, EMERGING and CORRECTION never produce a regime reason (synthetic and 4–8 December) |
| P4-FAC-7 | No context, an out-of-date context or UNKNOWN produce no regime reason, and the idea records "no regime" |
| P4-FAC-8 | Synthetic: the band with and without an inner zone; testing versus rejected; staleness when the other edge is tested; A-3 both ways |
| P4-FAC-9 | STP authority and C2 are not read; STP structural's stops, targets and watcher are unchanged; the planner guard passes |

## 8. Decisions for the owner

| ID | Question | Recommendation |
|---|---|---|
| P4-D1 | Strategy groups as in §3 (continuation: slow grind, EMA pullback, breakout, Asian range breakout; rejection: the rest, including STP structural) | Yes |
| P4-D2 | A-1 and A-2 in RANGING: continuation refused; a rejection strategy needs the latest edge event at its boundary (testing or rejected) and an entry inside the band before the first inner Major or Moderate zone (otherwise the rejection's own close) | Yes |
| P4-D3 | A-3: the same rule at a journey's destination (AT BARRIER, REVERSAL RISK). It goes beyond the ranging requirement | Yes: it is the same structure; the owner may limit Phase 4 to RANGING |
| P4-D4 | A-4: no regime reason in TREND, EMERGING, CORRECTION, UNKNOWN, or without context | Yes |
| P4-D5 | Keep the existing 5-minute state check beside the regime's reasons. Replacing it in RANGING with the R-7 "ranging" would shut the bounce 5m out of ranges entirely, because its table admits it only in trend and possible reversal | Yes: keep it |
| P4-D6 | `REGIME_ADMISSION` switch (off if left out), needing `MARKET_CONTEXT`; deployment of Phases 1–4 together requested separately after implementation | Yes |
| P4-D7 | P4-FAC-1 to P4-FAC-9 as Phase 4's completion test | Yes |

On approval, Phase 4 is built on the branch `market-context-phase1` with its tests and an implementation note. The
deployment of Phases 1–4 then comes to the owner as its own request.
