# Range trading corrections: design for approval

**Date:** Tuesday 8 December 2026
**Status:** submitted for approval. Nothing is built; no code, configuration or production service has changed.
**Follows:** the investigation of 8 December into why no trades opened after the Phase 5 restart. That
investigation found 22 ideas, all refused, and no execution fault.
**Production:** `7a19335` with MARKET_CONTEXT, REGIME_ADMISSION and REGIME_MANAGEMENT on.

---

## 1. Purpose and limits

The objective is to make legitimate range trading possible, not only to refuse bad entries. The three problems are:

1. The 5-minute state table still decides which rejection strategies may trade, inside a confirmed range.
2. The existing strategies signal too late after a confirmed structural rejection.
3. Where the edge zone and the next zone inside the range touch, the band leaves no room for a practical entry.

The corrections must keep these protections:
- no mid-range entries;
- no chasing;
- no trend-continuation trades inside a range (RB-5);
- legitimate trend trading unchanged (RB-6);
- no STP directional authority (STP_AUTHORISES_ENTRIES and C2 stay off).

The corrections also follow these rules:
- no new governing component;
- no new number: every distance used is an existing setting;
- no profitability backtest.

The approved acceptance examples (roadmap, 7–8 December) must give the same results as today, unless this
document says otherwise. It never does.

**Principal acceptance example: today, 15:10–15:55.**
- The regime confirmed a rejection at the range bottom (Major 12972.8–12981.6, daily S1) at 15:10, with 2 closes
  back above 12984.6.
- Price then rallied from 12981.5 (15:15) to 13010.5 (15:55), where it reached the range top's zone.
- No trade opened.
  - No strategy signalled until 15:40. That signal, the bounce 5m buy at 12993.2, was past the band, which ends at
    the daily pivot zone 12987.9.
  - The 5-minute state ("emerging trend down", 14:40–15:55) refused it on its own as well.

---

## 2. Facts the design rests on (live records, 8 December)

| Fact | Source |
|---|---|
| The 5-minute state this week: emerging trend 26.7 h, consolidation 9.6 h, trend 4.0 h, ranging **0.8 h** | `data/analyser/GBPUSD/state_changes.jsonl` |
| The regime has been RANGING since 11:25. Edge rejections today: top 11:45, 13:55, 14:20; bottom 11:55, 12:10, 15:10 | `data/market_context/GBPUSD/context_changes.jsonl` |
| The state table admits range trade only in the 5-minute "ranging" state, bounce 5m only in "trend" (against it) or "possible reversal", and level reversal in every state except consolidation | `strategies/common.py` `ALLOWED_IN` |
| From the restart to 16:05, 15 of the 22 refusals carried a 5-minute state reason; all 22 carried a Phase 4 reason | `decisions.jsonl` |
| Bounce 5m buy #895: pierce 15:15 (12981.5), reversal 15:25, confirmation 15:35, trigger 15:40 at 12993.2. That is 25 minutes and 11.7 pips after the low; sells at the top took 10.9 pips | read-only strategy idea viewer (`python -m strategies`), same results as live |
| The bottom band ran from the edge zone (top 12981.6) to the inner zone (low 12987.9): 6.3 pips. The rejection line 12984.6 lies inside it | A-2, `analyser/regime.py` `_band` |
| The top band ended at 12997.9 (top of the inner zone, daily pivot zone 12987.9–12997.9); the top's zone begins at 12999.1, 1.2 pips away. The rejection line (12999.1 − 3 = **12996.1**) lies **inside** the inner zone, so a confirmed rejection at the top is past the band by construction | same |
| Entry filters (rules 1, 2, 2b, 3), STP_KEEPS_CONSOLIDATION, the opposite-position rule and the bounce time window are off in production | `.env` (named switches only) |
| No high-impact news 14:00–18:00 | `data/news/calendar.json` |

---

## 3. Correction 1: in a confirmed range, the regime replaces the 5-minute state table for rejection strategies

### The problem

Phase 3 (R-5, P3-D1) made the 5-minute state the timing layer, never the regime. P4-D5 nevertheless kept the
5-minute state table beside the regime's reasons.

In a confirmed range, this leaves only:
- level reversal, which trades only at round numbers ending in 00, S2 and R2;
- STP structural.

Range trade needs a 5-minute "ranging" state, which occurred 0.8 h this week. Bounce 5m needs a 5-minute trend to
trade against, or a possible reversal. The two strategies built for range edges are refused almost every time the
regime says RANGING.

P4-D5's reason was that replacing the table with the R-7 "ranging" state would shut bounce 5m out of ranges. That
reason concerned mapping the state to R-7. It does not apply to the correction below.

### Recommendation (RT-1)

**While the regime is RANGING, the state table (section 2.2) is not applied to the rejection group (P4-D1).** The
rejection group is range trade, level reversal, both bounces, session sweep, New York open reversal and STP
structural. A-2 is then their permission: the latest edge event must be at the strategy's boundary and the entry
must be in the band.

| Unchanged | Why |
|---|---|
| Every regime other than RANGING (TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, UNKNOWN), and no context, including the first minutes after a restart | Trend trading and the journey's destination rules stay exactly as approved |
| The continuation group in RANGING | A-1 refuses it anyway (RB-5) |
| The switches, the direction rule and the bounce time window | Not state checks |
| The 5-minute state's own role | It is still recorded with every idea, still published as the regime's timing and disagreement, and still governs outside a range. Inside a range, the timing is the strategy's own 5-minute signal and (RT-2) the regime's confirmed rejection |

There is a precedent: the hourly bounce, the session strategies and STP structural are already free of the table
(`WITHOUT_HINDRANCE`, D-10).

**Effect on today's ideas.** On its own, RT-1 admits none of today's 22 ideas, because each one also had a
Phase 4 reason. It is a necessary condition for RT-2: without it, the range trade's edge entry would be refused
by the table almost every time.

---

## 4. Correction 2: an edge entry at the regime's confirmed rejection

### The problem

The strategies' rejection sequences (pierce, reversal, confirmation, trigger) take 3–5 candles. They therefore
trigger about 11 pips from the extreme. In a range with an inner zone 6 pips from the edge, they are almost always
past the band.

The regime already knows the moment that matters: the edge's confirmed rejection (2 closes back beyond the
rejection line). Nothing trades on it.

### Recommendation (RT-2)

**Range trade gets a second trigger: the regime's confirmed rejection at a range edge.**

1. When a finished candle confirms a rejection, range trade has one idea in the rejection's direction:
   - a buy after a rejection at the bottom;
   - a sell after a rejection at the top.
2. That candle must be one on which the regime records "rejected at the bottom" or "rejected at the top".
3. The idea opens at the **next candle's open**, never late. This is the existing OPEN_AT_NEXT_CANDLE behaviour of
   the hourly bounce and the session strategies.
4. There is one idea for each edge test (edge and test number). A later test needs a new rejection.
5. Every existing check applies at that open: switch, A-2 band, hours, news, one at a time, and the order sender's
   safety rules. If the open is already past the band, the idea is refused there. This is the protection against
   chasing.
6. The stop, take profit and exits are range trade's own and unchanged: stop 12, take profit 100, and the close at
   the opposite band.
7. When REGIME_MANAGEMENT is on, the trade carries the Phase 5 **edge trade** premise:
   - destination: the opposite edge's zone;
   - invalidation: a confirmed breakout through the edge it traded from.
8. Range trade's existing 5-minute band trigger stays, subject to A-2 as now.

**Why range trade:** it is the strategy whose purpose is trading the edges of a range. Putting the trigger there
adds no strategy and no governing component. It reads the Market Context the admission already reads.

**What it does not do:**
- It does not enter on a *test*. Only a confirmed rejection counts (P4-R1: sell after rejection at resistance,
  buy after rejection at support).
- It does not apply in TREND, EMERGING, AT BARRIER or REVERSAL RISK. Extending it to the journey's destination
  would be a separate decision.

### Today's six confirmed edge rejections under RT-1 + RT-2 + RT-3

| Rejection confirmed | Edge | Next open (chart price) | Band ends at | Result |
|---|---|---|---|---|
| 11:45 | top | 11:50, 12987.8 | 12996.1 (RT-3) | Refused: past the band |
| 11:55 | bottom | 12:00, 12988.1 | 12987.9 | Refused: past the band (a fast move; the confirming close 12989.3 was already in the inner zone) |
| 12:10 | bottom | 12:15, 12985.0 | 12987.9 | **Admitted** |
| 13:55 | top | 14:00, 12990.1 | 12996.1 | Refused: past the band |
| 14:20 | top | 14:25, 12995.6 | 12996.1 | Refused: 0.5 pips past the band |
| **15:10** | **bottom** | **15:15, 12985.8 (offer 12986.7)** | **12987.9** | **Admitted** |

**The principal example, step by step** (functional, not a profit test):
1. At 15:10 the regime confirms a rejection at the bottom.
2. At 15:15 range trade has a buy at the open, 12985.8 on the chart price. It is inside the band (below 12987.9)
   and the latest edge event is at the bottom, so A-2 admits it. The state table is not applied (RT-1).
3. The order goes at the offer, 12986.7, with a 12-pip stop at 12974.7. The low after entry is 12981.5 (15:15),
   so the stop is not reached.
4. The premise is an edge trade. Its destination is the top zone 13010.5–13020.5 and its invalidation is a
   confirmed breakout below 12978.4.
5. Existing exit: range trade's full close at the 5-minute upper band. That band (13003.6) is reached in the 15:50
   candle (high 13004.6), which is before the Phase 5 arrival at 15:55 (see O-1).

At the top, RT-2 opens nothing today. Every confirmed top rejection is past the band, because the inner zone lies
within the rejection's own reach. RT-3 handles that case through the strategies' own signals.

---

## 5. Correction 3: the band never ends inside the edge's own reach

### The problem

A-2 ends the band at the near side of the first inner Major or Moderate zone.

When that zone lies within the existing 3-pip allowance of the edge zone (`[rejection] near_level_within_pips`):
- the band is narrower than the distance that itself defines a test and a rejection;
- every confirmed rejection lies past the band.

That is today's top: inner zone top 12997.9, rejection line 12996.1. The same 3 pips already define "at the edge":
- a test is a touch within 3 pips of the zone;
- a rejection is 2 closes more than 3 pips back from it.

The band contradicts the edge's own definition.

### The approved examples that bound the answer

| Example | Configuration | Approved result |
|---|---|---|
| Tue 07:45 level reversal and STP structural sells at 12990.8 / 12990.1 | The same top zone and inner zone as today (adjacent). Rejection 07:30, confirming close 12994.4 | **Refuse**: mid-range, inside the pivot zone |
| Tue 09:22 STP structural buy at 12989.2 | Bottom zone 12972.8–12981.1, rejection line 12984.1, inner zone 12987.9 (not adjacent) | **Refuse**: 1.3 pips inside the inner zone, chasing |

Any widening into the inner zone, or treating the two zones as one, would reverse at least one of these. Such
options are rejected below.

### Recommendation (RT-3)

**The band never ends closer to the edge zone than the edge's reach: the edge zone ± the existing 3-pip
distance, which is the rejection line.**
- Sell: the band ends at the **lower** of the inner zone's top and the rejection line.
- Buy: the band ends at the **higher** of the inner zone's bottom and the rejection line.

When the inner zone is outside the reach, as at today's bottom or Tue 09:22, nothing changes. When it is inside
the reach, as at today's top or Tue 07:45, the band ends at the rejection line, at most 3 pips from the edge zone.

The rule is in `_band`, which A-3 (AT BARRIER, REVERSAL RISK) shares. On the approved A-3 example, Fri 14:17, the
rejection line 13000.8 is above the inner zone's top 13000.0, so it is not adjacent and nothing changes. The owner
may limit RT-3 to RANGING.

| Example | Result under RT-3 |
|---|---|
| Today 14:40 range trade sell 12996.8 (top rejected 14:20; price had been in the top zone 14:25–14:35, high 13003.4) | **Admitted** (at or above 12996.1). Today it was refused by A-2, and by the 5-minute state, which RT-1 removes |
| Today 14:45–15:00 sells at 12992.5, 12991.3, 12988.9 | Refused, unchanged |
| Today 14:25 RT-2 sell at 12995.6 | Refused (0.5 pips past) |
| Tue 07:45 sells at 12990.8 / 12990.1 | Refused, unchanged (band ends at 12996.1) |
| Tue 09:22 STP buy at 12989.2 | Refused, unchanged (not adjacent; band ends at 12987.9) |
| Today 15:40–15:55 bounce 5m buys at 12993.2–13004.6 | Refused, unchanged (chasing) |

---

## 6. Alternatives considered and not recommended

| Problem | Alternative | Why not |
|---|---|---|
| 1 | Map the 5-minute state to the R-7 "ranging" state | Shuts bounce 5m out of ranges (P4-D5's own reason) |
| 1 | Remove the state table in every regime | Changes trend trading; outside this scope |
| 2 | Shorten the bounce's sequence (skip the confirmation) | Changes the strategy in every regime; still 2–3 candles |
| 2 | Judge the band at the setup's pierce instead of at the trigger | Admits entries that are past the band when they open, which is chasing (contradicts Tue 09:22) |
| 2 | A new strategy for edge entries | The owner's rule: no new component. Range trade already has this purpose |
| 2 | Enter on a test, before the rejection | Contradicts P4-R1 (after rejection) |
| 3 | Treat adjacent zones as one edge, or end the band at the inner zone's far side | Admits Tue 07:45-type entries inside the pivot zone, which is mid-range |
| 3 | A minimum band width in pips | A new, arbitrary number (P4-R1) |
| 3 | End the band at the rejection's confirming close | Unbounded: a large candle can confirm deep inside the range |

---

## 7. Protections, checked

| Protection | How it holds |
|---|---|
| No mid-range entries | The band ends at the inner zone or, at most, 3 pips from the edge zone. Tue 07:45 and today's 14:45–15:00 sells stay refused |
| No chasing | RT-2 is checked at its open against the band (11:50, 12:00, 14:00 and 14:25 refused). The 15:40–15:55 bounce buys and Tue 09:22 stay refused |
| No trend continuation inside the range (RB-5) | A-1 is unchanged; RT-1 does not touch the continuation group |
| Legitimate trend trading (RB-6) | Outside RANGING nothing changes. A confirmed breakout ends RANGING, and with it RT-1 and RT-2 |
| No STP authority | Not used or changed. STP structural, already free of the state table, is affected only by RT-3's band |

---

## 8. Completion tests (RT-FAC)

| ID | Test |
|---|---|
| RT-FAC-1 | Today 15:10: range trade buy idea at the 15:15 open (12985.8), admitted, with the edge-trade premise (destination 13010.5–13020.5) |
| RT-FAC-2 | Today's six rejections give the table in section 4 (two admitted, four refused with the band reason) |
| RT-FAC-3 | Today 14:40 range trade sell admitted (RT-1 + RT-3); 14:45–15:00 sells and 15:40–15:55 bounce buys refused |
| RT-FAC-4 | Tue 07:45 (both sells) and Tue 09:22 refused, with their existing reasons |
| RT-FAC-5 | The Monday 7 December acceptance examples give their approved results |
| RT-FAC-6 | Fri 4 December breakout trades and Fri 14:17 give their approved results (no change outside RANGING) |
| RT-FAC-7 | With no context, UNKNOWN or any non-RANGING regime, the state table applies as today |
| RT-FAC-8 | Synthetic: one RT-2 idea per edge test; a gap past the band at the open is refused; adjacent and non-adjacent bands both ways |
| RT-FAC-9 | Each switch off gives today's behaviour exactly, on the same candles |

---

## 9. Observations outside the three problems (no recommendation; for the owner)

- **O-1. Range trade's 5-minute opposite-band exit comes before the structural destination.**
  - Range trade closes in full at the opposite 5-minute Bollinger band (Step 3, 100%).
  - In the principal example, that closes the edge trade at about 13003.6 in the 15:50 candle. That is before
    Phase 5's arrival at the top zone (15:55) and before its half close and break-even.
  - This is the same kind of conflict as problem 1 (a 5-minute rule ahead of the structure), but in trade
    management. It is left for a separate decision.
- **O-2. Edge tests that only reach the inner zone.**
  - The regime counted the touches at 13:50 (12996.7) and 14:15 (12997.2) as tests of the top. Both lie inside
    the pivot zone, short of the top zone.
  - This matches how the Tue 07:00 and 07:25 touches were treated in the approved examples, so it is not changed
    here.
- **O-3. Stop inside the edge zone.** RT-2's existing 12-pip stop sits inside the bottom zone (12974.7 vs
  12972.8–12981.6). This is unchanged by design (no parameter change).
- **O-4. Stale log text.** The context log line repeats the regime's 11:25 cause ("12977.1 – 13007.0") after the
  bounds changed. Admission uses the current bounds; the text is cosmetic.

---

## 10. Decisions for approval

| ID | Question | Recommendation |
|---|---|---|
| RT-D1 | RT-1: in RANGING, A-2 replaces the 5-minute state table for the rejection group; unchanged in every other regime (revises P4-D5 for RANGING only) | Yes |
| RT-D2 | RT-2: range trade's second trigger, the regime's confirmed edge rejection, at the next candle's open, once per edge test, checked against the band; RANGING only | Yes |
| RT-D3 | RT-3: the band never ends inside the edge's reach (the rejection line); in A-2 and A-3 (alternative: A-2 only) | Yes, A-2 and A-3 |
| RT-D4 | Switches, off if left out, each needing REGIME_ADMISSION: RANGE_REGIME_TIMING (RT-1), EDGE_ENTRY (RT-2, also needs RT-1 to be useful), EDGE_REACH (RT-3) | Yes, one switch each |
| RT-D5 | RT-FAC-1 to RT-FAC-9 as the completion test | Yes |
| RT-D6 | O-1 (the opposite-band exit against the Phase 5 destination) to be designed separately, or left as is | Owner's choice |

After approval, the next steps are implementation on a branch from `7a19335`, the full suite, the RT-FAC checks,
and a deployment request. The restart is the owner's.
