# STP sequential movement methodology: test against 18 December 2026

**Status:** read-only investigation, for the owner's decision. Nothing was built, configured, replayed through the engine or changed.

**Sources:** contemporaneous records only.
- Broker ticks (`data/ticks/GBPUSD/2026-12-18.csv`, bid and offer).
- 5-minute and hourly candles.
- STP's issued plans (`issued.jsonl`), lifecycle events (`recommendations.jsonl`) and technical forecaster records (`technical.jsonl`).
- The executor's zone-entry decisions and the trade records.

Every price below is a recorded tick or a recorded STP level. Each sequence leg below shows entry and exit prices with the pips each would have made. There is no total and no profitability verdict (the owner's rule of 16 November).

**The brief tested:** use one active directional movement at a time. Reaching a profit target is not automatically a reversal. When STP establishes the next genuine structural reversal opportunity, complete the previous movement and transition to the opposing plan. Use only the existing STP analysis.

---

## 1. Answer in brief

1. **STP's structural planner found the right levels at every turn of the day.** At each of the four turning points it had already published a plan in the correct direction, at a zone that contained or bordered the extreme. Its actual entries were 7.0, 5.3, 6.0 and 2.6 pips from the four extremes.

   | Turn | Extreme | STP plan | Published | Zone | Actual STP entry |
   |---|---|---|---|---|---|
   | Top | 12817.7 at 06:48 | SELL 197 | 06:00 | 12810.5–12817.2 | 06:12 at 12810.7 |
   | Low | 12773.5 at 09:02 | BUY 201 | 09:00 | 12767.6–12778.7 | 09:01 at 12778.8 |
   | Top | 12809.2 at 13:46 | SELL 202 | 10:00 | 12792.0–12803.2 | 13:48 at 12803.2 |
   | Low | 12763.9 at 15:39 | BUY 205 | 15:00 | 12765.1–12776.2 | 15:36 at 12766.5 |

2. **STP's technical reversal machinery recognised none of the BUY turns, and recognised the 13:46 top only as "waiting for confirmation" at 14:00.** This machinery comprises the technical forecaster's conditional scenarios, the DeMark marker and the TD setups.
   - The DeMark marker was null in every plan all day.
   - No 5-minute TD buy setup completed during the 06:48–09:02 decline. The last one before it was on 17 December at 14:15.
   - The forecaster held BUY at INSUFFICIENT_EVIDENCE all day. Its closest approach was a score of 3 against a minimum of 4 at 16:00.
   - Its SELL scenario never moved beyond WAITING_FOR_CONFIRMATION.

3. **The existing machinery cannot deliver the methodology as written.** The levels are there. Four parts the methodology needs are not:
   - **No choice of side.** At 07:05, 10:00 and 15:00, STP published a BUY and a SELL on the same or overlapping zone. Nothing in STP says which one is the genuine reversal.
   - **No transition.** No rule closes the active movement when the opposing plan is established.
   - **Exits end movements early.** Each trade's exits are frozen at entry: break-even at the intermediate destination, half close at the primary. These end a movement on a profit target, which the methodology says is not a reversal. 201#t1 was stopped at break-even at 10:14, 3½ hours before the BUY movement ended.
   - **Exits end movements late.** 197's remaining half stayed open for 4¾ hours into the opposite BUY movement. It also blocked SELL 199 at 08:29 and SELL 202 from 10:45 to 13:46.
   - **Rejection evidence trades nothing.** Wick sweeps and closes beyond a zone edge are "recorded only". Failed breakouts only send a plan back to watching its zone. The forecaster and the DeMark marker are observe-only.

4. **Every reading of "genuine reversal" built only from existing STP outputs mistimes at least one turn.**
   - The good outcomes depend on margins of 0.3 and 3.8 pips against STP's own stops.
   - The four well-placed actual entries were chosen by the executor's spread-edge mechanics, not by evidence. When two identical zones are both eligible, the executor suspends both. That suspension clears only on a tick where the spread straddles a zone edge, so only one side's price is inside its zone. At the top edge this admits the SELL, at the bottom edge the BUY.
   - The same mechanism produced the losing entries 198 (−16.8) and 203 (−7.9).

---

## 2. The machinery that was available

**Structural planner (`planner/assess.py`)**
- Runs on the hour, plus one re-run at 07:05.
- The 4-hour reading was BEARISH / CORRECTION_ACTIVE all day.
- Every run produced a "corrective reversal" SELL and a "countertrend reversal" BUY (OD-33 alternatives).
- Plan levels are frozen at publication. Statuses change on 5-minute candles.

**Lifecycle events and what they do to trading**

| Event | Effect |
|---|---|
| COMPLETED (primary destination reached) | Ends the plan |
| BROKEN (hourly close beyond the zone) | Authorises nothing |
| INVALIDATED | Ends the plan |
| Failed breakout | Plan goes back to watching its zone |
| Wick sweep, reclaim, closed beyond by less than 3 pips | Recorded only |

Today's counts: wick sweep 26, closed beyond 6, reclaim 5, failed breakout 4, broken 5, completed 8, invalidated 2.

**Zone-entry executor (`trading/stp_zone_entry.py`)**
- Enters on the first tick at which its own executable price is inside an authorised zone: the bid for a SELL, the offer for a BUY.
- If the opposite direction is eligible on the same tick, both are suspended.
- D-8: one trade per visit to a zone.
- D-10: at most one STP trade each way.

**Exits (`strategies/stp_structural/strategy.py`, D-5/D-6)**
- Frozen at entry: stop at the zone break plus a buffer of 0.3 × the hourly average range.
- Half close at the primary destination. Take profit at the extended destination.
- Break-even at the intermediate destination when it lies ahead of the fill; otherwise at the half close.

**Technical forecaster (`technical.jsonl`, observe-only):** conditional BUY/SELL scenarios with an evidence score (minimum 4). The highest state is WAITING_FOR_CONFIRMATION.

**Projection block in each plan (observe and level-source only)**
- TD setups, countdowns and TDST on 5m, 15m, 30m and 1h.
- The DeMark marker. It needs a perfected setup 9 while the analyser shows an emerging trend against the prior move.
- Reversal-extent quantiles: STP's projection of how far a move typically runs before reversing.

---

## 3. Evidence at each turning point and the earliest decision without hindsight

### Turn 0: the 06:48 top and the SELL start (given by the brief)

**Evidence available**
- **06:00:07:** SELL 197 published. Major zone 12810.5–12817.2 made of a daily swing high, 4-hour and hourly swing lows (former support, now resistance) and the hourly EMA100. Reachability PLAUSIBLE, 8.7 pips away.
- **06:10:** 5-minute TD sell setup 9, perfected, risk 12814.6. A sell countdown 13 completed at 05:45. This is exhaustion evidence on the SELL side.
- **07:00:** wick sweep on 197. The 06:00 hourly candle reached 12817.7 and closed back at 12805.1.

**Earliest decision:** 06:12:07, the zone entry at 12810.7 (actual #3). The rejection evidence arrived at 07:00.

**Machinery outcome:** the planner and the DeMark setup agree. The forecaster at 07:05 shows SELL WAITING_FOR_CONFIRMATION (score 4) alongside "H1 structure up; trending up".

### Turn 1: the end of the down move (low 12773.5 bid at 09:02:50)

**Evidence available**
- **07:25:** 197 COMPLETED at its primary 12800.6. A profit target, not a reversal: price fell another 27 pips.
- **08:00:**
  - 198 BUY BROKEN (hourly close 12789).
  - SELL 199 published at 12792.0–12803.2, so the downward movement was continuing.
  - BUY 200 published at 12740.7–12750, 39 pips away.
- **09:00:07:**
  - 199's primary was reset to 12778.7. It was reached on the 09:00 candle and the plan COMPLETED at 09:05.
  - BUY 201 was published at Major 12767.6–12778.7: daily pivot 12767.6, hourly swing high 12776.2 (former resistance, now support), London session low 12778.7.
  - The SELL plan's destination is the BUY plan's zone.
- **Technical:**
  - Forecaster BUY at 09:00: INSUFFICIENT_EVIDENCE, "no structurally valid candidate with a reachable target".
  - No 5-minute TD buy setup 9 completed during the decline.
  - DeMark marker null.
  - Reversal extent from 12817.7, published at 08:00: q50 12776.0, q75 12761.7. The actual low lay between them, which is consistent with STP's projection but does not trigger anything.
- **First recorded rejection of the low:** 11:00, a wick sweep on the BUY zone 12792.0–12803.2 (the 10:00 candle reached 12777.3 and closed 12796.5). The 201 zone itself was not wick-swept until 15:00.

**Earliest decision:** 09:00:07 (publication) to 09:01:04 (zone entry, offer 12778.7). This was 1 minute 46 seconds before the low, and the decision rests on level evidence alone.

**Machinery outcome:** the planner recognised the BUY level. The technical reversal machinery did not recognise the end of the down move.

### Turn 2: the 13:46 top (12809.2 bid at 13:46:09)

**Evidence available**
- **10:00:10:** SELL 202 and BUY 203 published on the same Major zone 12792.0–12803.2: H4 Bollinger middle, weekly S2, round number 12800, previous day high 12800.6, hourly swing high 12803.2.
  - This zone holds the active BUY 201's intermediate destination, 12792.0.
  - 201's primary was 12810.5. It was never reached: the high fell 1.3 pips short.
- **11:00, 12:00, 13:00:** wick sweeps on the BUY side of the zone. These are higher lows at 12777.3, 12789.3 and 12790.6, and they support the BUY movement.
- **12:00:** wick sweep on the old SELL plans 193/195 (zone 12792.2–12800.6). The 11:00 candle went to 12801.9 and closed 12793.4. This is SELL-side rejection evidence 1¾ hours before the real top.
- **14:00:00:** wick sweep on 202. The 13:00 candle went to 12809.2, beyond the zone top 12803.2, and closed back at 12800.2. The same candle also wick-swept the BUY side (its low was 12790.6), so both sides were swept by one candle.
- **14:00:**
  - Forecaster SELL scenario FAILED_BREAKOUT: entry 12797.4–12803.2, stop 12814.3, score 5, WAITING_FOR_CONFIRMATION. It was never confirmed.
  - No new 5-minute TD sell setup 9 since 06:10.
  - DeMark marker null.

**Earliest decision**
- With rejection evidence: 14:00:08, bid 12801.8, 7.4 pips below the high.
- Without rejection evidence: the SELL could first have been entered alone at 11:49:25, bid 12801.9.
- **What actually happened:**
  - 202 was refused from 10:45 because 197's break-even remainder held the one-sell slot.
  - It entered at 13:48:55 at 12803.2. That was 2¾ minutes after 197's remainder was stopped at 12810.7, on a tick where the bid sat at the zone top and the offer was outside the BUY zone.

**Machinery outcome:** the top was recognised at 14:00, 14 minutes late, and only as an unconfirmed scenario. The actual entry at the top was the result of the sell-slot release and the spread edge, not of a reversal reading.

### Turn 3: the 15:39 low (12763.9 bid at 15:39:45)

**Evidence available**
- **14:35/14:40:** 202 COMPLETED at its primary 12776.2. A profit target, not a reversal: price fell another 12 pips.
- **14:38:23:** the offer re-entered the still-live BUY 201 zone at 12778.7. The executor took 201#t2 at 12778.9 (#17, closed on the broker's MOBILE channel at 14:39:34).
- **14:40 (bar end 14:45):** 5-minute TD buy setup 9, perfected, risk 12755.7. This was the first buy-side exhaustion signal of the day. It is recorded in the 15:00 plans.
- **15:00:**
  - Wick sweep on 201: the 14:00 candle went to 12765.1 and closed 12770.5.
  - Reversal extent from 12809.2: q10 12765.0, q25 12763.6. The actual low was 12763.9.
- **15:00:08:**
  - BUY 205 and SELL 204 published on the same zone 12765.1–12776.2: New York session low 12765.1, daily pivot 12767.6, hourly swing low 12773.5 (labelled "former support, now resistance" even in the BUY plan), hourly swing high 12776.2.
  - Forecaster BUY: INSUFFICIENT_EVIDENCE.
- **16:00:00:** wick sweep on 201 and 205. The 15:00 candle went to 12763.9 and closed 12776.5. This is the first rejection recorded after the actual low.
- **16:00:** forecaster BUY REVERSAL candidate 12767.6–12776.2, score 3 against a minimum of 4.

**Earliest decision**
- On the same pattern as 09:01 (the active SELL's destination reached, then the opposing BUY zone entered): 14:38:23 at 12778.9. That is 15 pips above the low. The BUY stop 12760.1 would have survived by 3.8 pips.
- With exhaustion and rejection evidence: 15:00:08, offer about 12777.2. The executor could not buy at 15:00 because SELL 204 on the identical zone suspended both.
- **Actual:** 205 entered at 15:36:48 at 12766.5. The suspension cleared only because the bid, 12764.9, dipped below the shared zone's bottom while the offer stayed inside.

**Machinery outcome:** STP's DeMark setup and its reversal-extent quantiles were the closest it came to recognising the low. Neither is a trigger. The forecaster never reached a BUY.

### After the 15:39 low

SELL 206 was published at 16:00 at 12792.2–12803.2, 15.7 pips away. By 17:45 the highest offer was 12789.4, so it has not been reached. No later SELL turn has yet been established by STP.

---

## 4. The same evidence at points that were not turns

This is the hindsight check. Each kind of evidence that marked a real turn also appeared where there was no turn.

| Evidence | At real turns | At non-turns today |
|---|---|---|
| Opposing plan published | 09:00 (201), 15:00 (205) | 07:05 BUY 198, on the SELL's own zone, 2 minutes into the move down. 10:00 SELL 202, 3¾ hours before the top, with price then falling 17 pips before rising 32. 15:00 SELL 204, on the low's zone. 16:00 SELL 206, not reached |
| Opposing zone entry (the executor's trigger) | 09:01 (201), 13:48 (202), 15:36 (205) | 07:05 BUY 198 (−16.8 pips, stop 07:23). 10:43 BUY 203 on 202's zone (−7.9). 11:49 SELL 202 first eligible alone, 2 hours early. 12:01 BUY 203 then SELL 193/195 in the same second (Reading A) |
| Active plan COMPLETED | 09:05 (199) | 07:25 (197): price fell 27 more pips. 14:40 (202): price fell 12 more pips |
| Wick sweep on the opposing zone at an hourly close | 14:00 (202), 15:00/16:00 (201/205) | 12:00 SELL zone 193/195 while the BUY was active, 1¾ hours before the top. 14:00 swept both sides in the same candle |
| Forecaster scenario | 14:00 FAILED_BREAKOUT SELL | SELL WAITING_FOR_CONFIRMATION at 02:00, 03:00, 05:00, 07:05, 08:00, 09:00, 12:00 and 13:00, all in a 4-hour BEARISH reading |
| 5-minute TD setup 9 | 06:10 sell (top), 14:40 buy (low) | None at the 09:02 low or the 13:46 top |

---

## 5. The chronological sequence: actual trades and proposed movements

Readings A, B and C below are three hindsight-free ways to apply the methodology with the existing machinery. Each uses:
- STP's published plans and the executor's recorded eligibility, including the same-tick suspension and D-8;
- STP's own frozen stops;
- no break-even and no half close, because those are profit-target exits, and a target is not a reversal.

A movement ends only at its STP stop or at a transition. Prices are recorded ticks: SELL entries on the bid, exits on the offer, and the reverse for BUYs.

- **A. Any opposing STP zone entry is the reversal.**
- **B. Only an opposing plan whose zone does not overlap the active plan's zone counts.** Same-zone OD-33 alternatives are not reversals. This is the one interpretive step, and it needs the owner's agreement.
- **C. The active plan must first have COMPLETED, then the opposing zone entry.**

### 5.1 Actual trades (all strategies; STP in bold)

| # | Time | Strategy | Side | Entry | Exit | £ |
|---|---|---|---|---|---|---|
| 1 | 06:10 | breakout | BUY | 12809.6 | stop | −120 |
| 2 | 06:10 | level reversal | BUY | 12809.5 | stop | −99 |
| **3** | **06:12** | **STP 197** | **SELL** | **12810.7** | **half 12800.6 at 07:20; rest at break-even 12810.7 at 13:46** | **+43.50** |
| **4** | **07:05** | **STP 198** | **BUY** | **12814.5** | **stop 12797.7 at 07:23** | **−168** |
| 5 | 07:40 | Momentum | SELL | | | −163 |
| 6 | 08:03 | level reversal | SELL | | | −158 |
| 7 | 08:10 | range trade | SELL | | | +64 |
| 8 | 08:21 | slow grind | SELL | | | −150 |
| 9 | 08:35 | LSR | SELL | | | −180 |
| **10** | **09:01** | **STP 201#t1** | **BUY** | **12778.8** | **break-even 12778.8 at 10:14** | **0** |
| 11 | 09:40 | range trade | SELL | | | −89 |
| **12** | **10:43** | **STP 203** | **BUY** | **12792.3** | **stop 12784.4 at 14:31** | **−79** |
| 13 | 12:01 | level reversal | SELL | | | −154 |
| 14 | 13:29 | LSR | SELL | | open | +155 at 16:52 |
| **15** | **13:48** | **STP 202** | **SELL** | **12803.2** | **half at 12776.2 at 14:35; rest open** | **+129 realised** |
| 16 | 14:35 | Momentum | SELL | | open | −58 at 16:52 |
| **17** | **14:38** | **STP 201#t2** | **BUY** | **12778.9** | **12770.4 at 14:39 (MOBILE channel)** | **−85** |
| 18 | 15:36 | slow grind | SELL | | | −150 |
| **19** | **15:36** | **STP 205** | **BUY** | **12766.5** | **open** | **+169 at 16:52** |

### 5.2 Reading A: any opposing zone entry

| Time | Action | Price | Leg (pips) | STP evidence at that moment |
|---|---|---|---|---|
| 06:12:07 | SELL 197 | 12810.7 | | 197 zone entry |
| 07:05:12 | close SELL; BUY 198 | 12814.5 | SELL −3.8 | BUY 198 published on 197's own zone |
| 07:23:24 | BUY 198 stopped | 12797.7 | BUY −16.8 | |
| 08:29 | SELL 199 | ≈12792.0 | | 199 zone entry (actually refused because 197 was open) |
| 09:01:04 | close SELL; BUY 201 | 12778.9 / 12778.8 | SELL +13.1 | 201 zone entry |
| 11:49:25 | close BUY; SELL 202 | 12801.9 | BUY +23.1 | first tick SELL 202 eligible alone |
| 12:01:16 | close SELL; BUY 203 | 12793.6 | SELL +8.3 | BUY 203 (same zone) eligible alone: bid 12792.1 below the zone, offer inside |
| 12:01:16 | close BUY; SELL 193/195 | 12792.2 | BUY −1.4 | the older SELL plans 193/195 (ACTIVE after their failed breakout) eligible in the same second, once 203's visit was used |
| 13:43:27 | SELL 193 stopped | 12808.5 | SELL −16.3 | stop 12803.6 + 4.8 |
| 14:38:23 | BUY 201 (new visit) | 12778.9 | | 201 zone re-entered. 202 could not be re-entered: D-8 needs a finished 5-minute candle wholly clear of the zone |
| 15:00:15 | close BUY; SELL 204 | ≈12772.1 | BUY −6.8 | SELL 204 eligible alone (offer above the shared zone) |
| 15:36:48 | close SELL; BUY 205 | 12766.4 / 12766.5 | SELL +5.7 | 205 eligible alone (bid below the shared zone) |
| 17:45 | BUY 205 open | bid 12778.1 | BUY +11.6 open | |

**Result:**
- Ten entries.
- It flips at the 07:05 top.
- At 12:01 it flips twice in one second between the two sides of the same resistance.
- It flips again at 15:00 inside the low's zone.

Reading A does not deliver the methodology.

### 5.3 Reading B: opposing plans on a separate zone only (closest to the brief)

| Time | Action | Price | Leg (pips) | STP evidence at that moment |
|---|---|---|---|---|
| 06:12:07 | SELL 197 | 12810.7 | | 197 zone entry. Ignored afterwards: 07:05 BUY 198 (same zone); 07:25 197 COMPLETED (a target) |
| 09:01:04 | close SELL; BUY 201 | 12778.9 / 12778.8 | SELL +31.8 | 201 zone entry. 199 reached its primary at 12778.7 on the same candle. No rejection evidence yet |
| 11:49:25 | close BUY; SELL 202 | 12801.9 | BUY +23.1 | SELL 202's zone (12792.0–12803.2) does not overlap 201's zone. First tick it was eligible alone. Ignored afterwards: BUY 203 (same zone as 202) |
| 13:46:09 | highest offer 12810.7 | | | SELL stop ≈12811.0. Survived by about 0.3 pip |
| 14:38:23 | close SELL; BUY 201 (new visit) | 12778.7 / 12778.9 | SELL +23.2 | 201's zone does not overlap 202's zone. Ignored afterwards: 14:40 202 COMPLETED; 15:00 SELL 204 (overlaps 201); BUY 205 (same direction) |
| 15:39:45 | lowest bid 12763.9 | | | BUY stop 12760.1. Survived by 3.8 pips |
| 16:00 | SELL 206 published, not reached | | | |
| 17:45 | BUY 201 open | bid 12778.1 | BUY −0.8 open | |

**Result:** the right side at all four turns, with one position at a time. The timing differs from the turns:
- Turn 1: on time, 1¾ minutes before the low.
- Turn 2: 2 hours early, 7.3 pips below the high, saved by 0.3 pip.
- Turn 3: 1 hour early, 14.8 pips above the low, saved by 3.8 pips.

### 5.4 Reading C: the active plan must have COMPLETED first

| Time | Action | Price | Leg (pips) |
|---|---|---|---|
| 06:12:07 | SELL 197 | 12810.7 | |
| 09:01:04 | close SELL (197 completed 07:25); BUY 201 | 12778.9 / 12778.8 | SELL +31.8 |
| 13:46 | BUY 201's primary 12810.5 missed by 1.3 pips; never COMPLETED | | |
| 15:39:45 | lowest bid 12763.9; BUY stop 12760.1 survives by 3.8 | | |
| 17:45 | BUY 201 open | bid 12778.1 | BUY −0.7 open |

**Result:** misses the whole 13:46–15:39 SELL movement because a frozen destination was 1.3 pips out.

### 5.5 Reference: the four entries that fit the turns (selected with hindsight)

| Time | Action | Price | Leg (pips) |
|---|---|---|---|
| 06:12:07 | SELL 197 (#3) | 12810.7 | |
| 09:01:04 | close; BUY 201 (#10) | 12778.9 / 12778.8 | SELL +31.8 |
| 13:48:55 | close; SELL 202 (#15) | 12803.2 | BUY +24.4 |
| 15:36:48 | close; BUY 205 (#19) | 12766.4 / 12766.5 | SELL +36.8 |
| 17:45 | open | bid 12778.1 | BUY +11.6 open |

All four are actual STP trades. What picked them was not evidence:
- the 09:01 publication timing;
- 197's remainder blocking the sell slot until 13:46, then the spread at the zone top;
- the spread at the zone bottom at 15:36.

The same mechanics also produced #4 (198), #12 (203) and #17 (201#t2).

---

## 6. Can the original STP methodology be delivered with the existing machinery?

**Partly, at the level of structure. Not as a working sequence.**

**What exists and works**
- Zone identification and destinations. All four turns sat on published Major zones.
- Hourly publication arrived in time at 06:00, 09:00, 10:00 and 15:00.
- The frozen stops (zone break plus buffer) held through the correct movements. They did so by margins of 0.3 and 3.8 pips, which shows how tight they were rather than that they are robust.

**What is missing**

| # | Missing piece | Today's evidence |
|---|---|---|
| G1 | **A side selector for same-zone pairs.** OD-33's selector was strategy confirmation, which has been gone since zone entry on 14 December (R4). | Pairs at 07:05, 10:00 and 15:00. The executor resolves them by which zone edge the spread straddles. 198 and 204 carry levels the planner itself labels against them, e.g. "former support, now resistance" in a BUY zone. |
| G2 | **A transition.** No rule completes the active movement when the opposing plan is established. | D-10 allows a SELL and a BUY together. Now: 202's remaining half (SELL) and 205 (BUY) are open together. |
| G3 | **Movement-based exits.** Break-even at the intermediate and the half close at the primary end or reduce a movement on a target. The break-even remainder can outlive the movement and block the next plan. | 201#t1 stopped at 0 at 10:14 during its own movement. 197's remainder held from 07:20 to 13:46 and blocked SELL 199 (08:29) and SELL 202 (10:45–13:46). |
| G4 | **Reversal evidence that can act.** Wick sweeps and closes beyond are recorded only. Failed breakouts only send a plan back to watching. The forecaster and the DeMark marker are observe-only. | The 14:00 top sweep and the 15:00/16:00 low sweeps were recorded and acted on nothing. |
| G5 | **A technical reversal reading for counter-4-hour turns.** With a 4-hour BEARISH reading, the forecaster's BUY needs a score of 4 and never got there. The DeMark marker needs an emerging-trend analyser state against the prior move, and that never occurred. | No BUY recognition at 09:02 or 15:39. |
| G6 | **Frozen destinations.** One run's levels decide whether a movement is "complete". | 201's primary 12810.5 against a high of 12809.2: Reading C misses the SELL movement entirely. |

**What it would take**
- G1 and G2 are design decisions about what "genuine reversal" means. Reading B is one candidate: same-zone alternatives are not reversals, and the first opposing zone entry on a separate zone completes the active movement.
- G3 is a change to STP's approved exits (D-5/D-6).
- G4 and G5 would make existing observe-only outputs act. That needs the owner's decision, and under R3 it must not create another directional authority.

This report proposes no new indicator, threshold or rule. Reading B's same-zone exclusion is offered as a definition for the owner to accept or reject, not as a recommendation to build.

---

## 7. Decisions for the owner

- **SM-1:** is Reading B's definition of a "genuine structural reversal" acceptable as the basis for a design? The definition is: an opposing STP plan on a zone that does not overlap the active plan's zone, entered by the existing executor. If not, what should distinguish a genuine reversal from the OD-33 alternative on the same zone?
- **SM-2:** under the methodology, should STP's break-even and half-close exits (D-5/D-6) give way to "hold until stop or transition"? This would reopen approved decisions D-5/D-6 and needs the owner's explicit agreement.
- **SM-3:** should any recorded-only rejection evidence be allowed to time a transition? This means wick sweeps, failed breakouts, the forecaster's scenarios and the DeMark setups. Today these would have confirmed the 13:46 top at 14:00 and the low at 16:00, but would also have fired at 12:00, 1¾ hours before the top.
- **SM-4:** any design that follows should be tested on the live demo only, after the queued builds. A design-only study of SM-1 to SM-3 can be prepared on request.

Raw evidence: STP plan and lifecycle extracts are in `issued.jsonl`, `recommendations.jsonl`, `technical.jsonl` and the executor records for 18 December, as cited above.
