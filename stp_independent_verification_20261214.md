# STP independent verification: the published recommendations, 18 November – 11 December 2026

Monday 14 December 2026. Research only: **no production code, setting or service was changed.**

**In one line:** the poor performance is **not** caused by the replay or the performance calculations, and the executor did not throw away a working signal. The planner's own success record (58 COMPLETED) is much more generous than what price did at executable prices. Its rule counts a destination as reached when price comes **within 3 pips** of it (51 of the 58 completions were recorded on a candle that never reached the target). It never looks at the stop: **22 of the 58 hit the stop first.** Measured independently on raw bid/ask prices, after an executable entry the primary target comes before the stop in **41%** of cases and the stop first in **53%**. Every way of trading the plan loses.

## 1. How this was done, and what it does not use

- **Recommendations.** All 149 recommendations production published between 18 Nov 00:00 and 11 Dec 23:59 UTC. They come straight from the planner's files: `issued.jsonl` for each one exactly as published, and `recommendations.jsonl` for every later event. Reconstructed (rebuilt) recommendations are not used.
  - **147 vs 149.** The 13 December baseline counted 147, and its revised version 146. The 3 missing from the revised replay are listed in section 6, code N1. None of them ever had an executable entry, so they change no result.
- **Prices.** Production's own 5-minute candles from the broker stream, 18 Nov – 14 Dec:
  - `buy_*` is the ask and `sell_*` is the bid;
  - `start_utc` is the candle's opening time;
  - no tick data exists for the period.
- **Code.** A new walker, `~/research/stp_verify_20261214/verify.py`. It imports nothing from AutoBot and nothing from the replay harnesses (`stp_sg_20261210`, `stp_exec_20261213`, `stp_baseline_20261213`). Every rule is written out from the recommendation's own fields:
  - the stop buffer;
  - the planner's 3-pip touch rule;
  - break-even;
  - the half close;
  - the 20:30 UK close;
  - STP's hourly and 4-hour invalidation.
  The existing replay's stored per-trade output is read only to compare against.
- **Executor.** `records/GBPUSD/trades.jsonl`, at the broker's prices.

**Entry rule (independent).** A candle can fill only if all of these hold:
- it **begins** after publication;
- STP had the recommendation live (WAITING or ACTIVE) both just before and at the candle's start. A status change stamped hh:00:00 can't be acted on at that candle's open.
- its **executable** price is inside the **original** zone: the bid for a SELL, the ask for a BUY.

The fill price is the open when the open is inside the zone; otherwise it is the zone edge crossed.

**Ordering inside a 5-minute candle.**
- In the fill candle, a stop or target touch that could have come before the fill is not counted.
- When a later candle reaches both the stop and the target, the result is AMBIGUOUS, and both outcomes are kept.

## 2. Answers per recommendation (questions 1–9): summary

| | Count | Share |
|---|---|---|
| Recommendations published | 149 | |
| **Q1** Executable price entered the zone after publication, while STP had it live | **105** | 70% |
| …of the 44 that did not: price was already in the zone in the publication candle (touches before or during publication, not usable) | 90 of all 149 had such a touch | |
| …the destination was reached (on the bid, exactly) before any executable entry | 27 | |
| **Q2** After entry, the bid reached the original primary within 24 h (at any time, stop ignored) | 79 of 105 | 75% |
| …the executable side reached it (ask for a SELL, bid for a BUY) | 76 of 105 | 72% |
| **Q3** Extended destination reached within 24 h (bid) | 27 of 105 | 26% |
| **Q4** **Primary before the stop** | **43** | **41.0%** |
| **Stop before the primary** | **56** | **53.3%** |
| Ambiguous (one candle, order unknown) | 2 | both possible: 41.0–42.9% primary first |
| Neither within 24 h | 4 | |
| Primary before the stop, executable side | 42 | 40.0% |
| **Q5** Primary before STP's own structural invalidation (hourly close beyond the zone break or 4-hour beyond the structure break) | 58 | 55% |
| Invalidation before the primary | 43 | 41% |
| **Q6** Favourable move before the stop: median / mean | 8.6 / 20.3 pips | |
| Adverse move before the primary: median | 13.4 pips | |
| Risk to the stop at entry: median | 12.7 pips | |
| Distance to the primary at entry: median | 13.6 pips | reward:risk ≈ 1.07 before spread |
| Direction right after 1 h (bid moved the recommended way) | 54 of 105 | 51% |
| Direction right after 4 h | 59 of 105 | 56% |

By direction, SELLs were primary-first in 30 of 65 and BUYs in 13 of 40. By type, primary-first came:
- corrective reversal: 16 of 32;
- countertrend reversal: 6 of 19;
- healthy-trend pullback: 3 of 3;
- unnamed: 18 of 51.

The samples are small: a 95% interval on 41% of 105 is about ±9 points.

**Q7–Q9** are in the next sections, one row per recommendation in section 7 and the attached CSV.

## 3. Why the planner's record looks much better than the trades (Q7)

The planner recorded **58 COMPLETED** (39% of all, 58% of those it ever marked ACTIVE), 84 INVALIDATED and 7 SUPERSEDED. COMPLETED is the planner's word for "price reached the primary destination after the zone". Checked independently against the prices:

| What the planner counted as COMPLETED (58) | Count |
|---|---|
| **C1** Recorded on a candle where the bid did **not** reach the stated primary: within 3 pips, counted by the touch rule (`planner/zones.py` `reached`/`interacts`, `[rejection] near_level_within_pips = 3`). Short by 0.1–3.0 pips, typically 2. | **51** |
| …the executable side reached the target in the completion candle | only 5 of 58 |
| **C2** **The stop had already been hit** before the primary. The planner has no stop: it judges only the zone and the destination. | **22** |
| **C3** Executable price never entered the zone while live. The planner's activation also uses the 3-pip touch, on the bid, so a BUY can be ACTIVE when the ask never reached the zone. | 5 |
| **C4** Completed on an **amended** primary (4 of them 3.6–4.4 pips nearer than the original, 1 1.4 pips further) | 5 |
| **C5** Completed **after** the planner had marked it BROKEN: a confirmed hourly close beyond the zone, its own invalidation condition | 8 |
| **C6** Activated by a candle that **finished before** the recommendation was created (carried over on supersession), then completed in the candle running at publication | 2 |
| **Primary before the stop, verified independently** | **30 of 58** |

Reproducing the planner's rule myself on the original destinations gives 49 of its 58 completions. The other 9 are explained by C4, C5 and C6. All 36 of its "destination reached before entry" invalidations reproduce exactly.

**Why it looks accurate on the chart.**
- The chart is the bid, and the planner's targets are drawn on the bid.
- A target the bid misses by 2 pips looks reached on the chart and is recorded as reached.
- A target reached after the stop also looks right on the chart, but the trade was already closed at a loss.
- STP often has a BUY and a SELL live at once (141 overlapping pairs). **38 of the 58 COMPLETED had an opposite-direction recommendation live at the same time.** Whichever way price goes, one of them looks right.
- One clear example is 9 Dec, SELL `20261209-0000-129` with its primary at 13000.5:
  - the bid reached 12999.8, so the chart shows the target hit and the planner recorded COMPLETED;
  - the ask, which a SELL's take profit fills on, got to 13001.3, 0.8 pip short;
  - price then turned, and the broker stopped the trade at −14.0.

## 4. Profitability: replay, independent calculation and broker

All in pips. Session rules (S): entries 06:00–20:30 UK, every trade closed at 20:30 UK, each recommendation traded on its own, on STP's plan:
- the stop at the zone break plus STP's buffer;
- half at the primary and the rest at the extended destination, or all at the primary;
- break-even from the intermediate destination or the half close;
- STP's invalidation closes the trade.

| | Trades | W / L / flat | Net pips |
|---|---|---|---|
| **Existing replay**, revised standalone (b00c72b, S, depth B), production exit rules of 10 Dec throughout | 86 | | **−83.1** |
| **Independent, same exit rules** (a SELL's targets judged on the bid and closed at the ask; break-even half way to a single primary) | 85 | 25 / 41 / 19 | **−78.6** (other ordering −77.3) |
| **Independent, resting broker orders** (every stop and target on the close side: the ask for a SELL, the bid for a BUY; production's rule before 10 Dec 10:29) | 85 | 24 / 43 / 18 | **−114.1** |
| …with 0.5 pip slippage on stops and market exits | 85 | | −148.7 |
| Independent, all hours, no daily close, resting broker orders | 105 | 31 / 55 / 19 | −184.6 (other ordering −201.3) |
| **Existing execution replay** (STP structural's rejection entry, simulated from 18 Nov) | 27 | | +59.3 |
| …only from STP structural's live start (7 Dec 22:36 UTC) | 9 | | −13.9 |
| **Broker: STP structural, live** (8–11 Dec, all closed by the bot) | **9** | 2 / 7 / 0 | **−45.7 (−£457.00)** |
| For reference: other strategies' trades that STP authorised (Stage B, 25 Nov–4 Dec; their own exits, not STP's plan) | 19 | | −20.7 on 17 bot closes; 2 owner closes left out |

**How the replay and the independent calculation reconcile.** With the same exit rules, fills, stops and buffers match trade for trade. The two sides account for each other like this:

| Item | Pips |
|---|---|
| Replay | −83.1 |
| Less the replay's trade on an invalidated recommendation (R1, below) | +7.9 |
| Different spread taken at the moment a SELL target is reached (R3 and others under 0.7 pip) | −3.4 |
| **Independent** | **−78.6** |

The replay is therefore **not** too pessimistic. If anything it is generous: it applies the 10 December exit corrections to the whole period, which is worth +35.5 pips over the rules production actually had before 10 Dec.

**How the execution replay and the broker reconcile, 8–11 Dec (9 trades each, −13.9 vs −45.7):**

| Item | Execution replay | Broker | Cause |
|---|---|---|---|
| 9 Dec SELL `…-129` | +8.1 | −14.0 | Rule version: the replay judges the SELL's target on the bid (the 10 Dec correction); live on 9 Dec the broker's take profit was on the ask, 0.8 pip out of reach |
| 8 Dec 07:45 SELL `20261204-1400-100` test 3 | not traded | −16.0 | Path dependence: the replay, running from 18 Nov, had already used test key `#t3` before the live start |
| 8 Dec 17:45 SELL `20261208-1600-125` | −10.5 | not traded | The replay's own extra trade, on the same path |
| 10 Dec 08:30 BUY `…-130` | 0.0 | −1.4 | Break-even stop moved only as far as the broker's minimum stop distance allowed |
| 8 Dec 20:18 BUY `…-126` | −0.6 | −1.8 | 20:30 close price |
| the other 4 | within 0.6 | | |

## 5. The explicit audits

| Audit | Check | Result |
|---|---|---|
| Timestamp and timezone | Every broker fill (191 opens, 191 closes) against the 5-minute candle at its timestamp | **All inside**, on the correct side; no clock offset |
| | The planner's own quoted hourly closes (65) and 5-minute extremes (2) against the candles here | **All identical.** The one 4-hour mismatch is the outage case below |
| Candle opening vs closing stamps | Production's hourly store against hourly candles built here from 5-minute candles (433 hours) | **All identical**: `start_utc` is the open; a candle's events are known at its end |
| Bid/ask orientation | Ask ≥ bid in all 5,156 candles. Median spread 1.5 pips (session mean 1.49). SELLs fill on the bid and close on the ask; BUYs the reverse | Correct in the replay, the independent walker and the executor |
| Price scaling and pips | 13205.6 = 1.32056; 1 pip = 1 point. Broker pips = price difference in points | 187 of 187 broker trades |
| Spread and slippage | Spread is in the bid/ask prices; no extra slippage in the replay. Sensitivity: 0.5 pip costs −34.6 on 85 trades | Live fills against the bot's bid trigger: SELLs 0.2 better to 0.9 worse; BUYs 1.4–2.1 above (the spread) |
| Duplicate recommendations | The planner refused 21 duplicates (never published). Identical zone + primary was re-published up to 6 times after an earlier one ended (lineage re-issues). Overlapping same-direction recommendations were often live at once | Counted once each here, as published; in a standalone total the same market move can count more than once |
| Amendments | 39 of 149 recommendations were amended: zone edges 23, intermediate 18, extended 10, primary 9, reachability 29 | The replay and this check both use the **original** zone, stop and destinations; the planner completes on the **amended** primary (C4) |
| Lifecycle | The recommendation `20261129-2200-65`'s INVALIDATED event was written during the 30 Nov price-feed outage and back-dated to 00:00. It quotes a 4-hour close of 13087.8 against 13094.7 in the recovered candles | **R1**: the replay saw it live at 06:00 and booked −7.9 |
| Stop and target sequencing | No candle after entry reached both the stop and the target. In the fill candle, touches that may precede the fill are not counted | 2 ambiguous outcomes (Q4), reported both ways |
| Partial close | Half at the primary when an extended destination exists | Matches the executor (8 and 9 Dec half closes) |
| Break-even | From the intermediate destination (on the close side) or the half close; half way to a single primary only with the 10 Dec rules | Explains every BE difference with the replay |
| End-of-day close | 20:30 UK = 20:30 UTC in this period | Executor's 8 Dec trade forced closed at 20:30 |
| Stops or targets applied before entry | The revised replay: no trade opens before publication; 1 exit in its fill candle (a stop touch that must follow the fill) | The **first** 13 Dec baseline did: 57 of its 91 trades filled in the publication candle (already corrected in b00c72b) |

## 6. Discrepancy register

| Code | What | Recommendations | Effect | Investigated: cause |
|---|---|---|---|---|
| C1–C6 | The planner's COMPLETED is not "target reached before the stop" | 28 of 58 completions are not verified successes | The planner's 39% success rate becomes 20% (30 of 149) | Planner rule (3-pip touch, no stop, amended primary, completion while BROKEN, pre-creation activation). Correct by its own design, **but not a trading outcome** |
| R1 | Replay traded a recommendation invalidated 6 h earlier, during the price-feed outage | `20261129-2200-65` | Replay −7.9 too low | The planner wrote the invalidation late and back-dated it; the replay follows file order. Live, no trade was possible: no prices |
| R2 | Independent result (resting broker orders) differs from the replay by 3+ pips | 6 | Over all 85 trades the replay's rules are +35.5 higher | Rule version: the replay uses the 10 Dec spread-aware exits and single-target break-even everywhere |
| R3 | Same rules, still ≥ 0.7 pip apart | `20261123-0900-11` (+1.3) | small | Spread taken at the moment a SELL target is reached |
| E1, E2 | Execution replay and broker disagree | `…-100`, `…-125`, `…-129`, `…-130`, `…-126` (`…-142` shares the 10 Dec 08:30 trade with `…-130`) | −31.8 for the broker | Path dependence, rule version, broker minimum stop distance, close price |
| N1 | Not in the revised replay's list | `20261127-2200-63`, `20261204-2200-102` (both published at the Friday 22:00 close, invalidated at the pivot rollover before any price), `20261211-2100-152` (destination reached before entry 10 min later) | none: no entry in any calculation | |

## 7. Recommendation by recommendation

**Columns:**
- **Entered (exec):** the first executable entry while live.
- **Stop vs primary:** Q4.
- **MFE before stop:** pips.
- **Independent S:** the session rules with resting broker orders.
- **Replay S:** the revised replay.
- **Executor:** STP structural at the broker.

The full detail for each recommendation is in `stp_independent_verification_20261214.csv`. It holds:
- the stop at publication and at entry;
- the structure break;
- the intermediate, primary and extended destinations;
- every amendment and status;
- the planner's reason;
- the exact and executable reach of the primary and extended destinations, and the invalidation timing;
- the alternative ordering;
- the 24-hour view;
- the other strategies' trades STP authorised.

Codes are as in section 6.

| # | Recommendation | Published | Dir | Zone | Primary | Planner | Entered (exec) | Stop vs primary | MFE before stop | Independent S | Replay S | Executor | Codes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 20261118-0000-4 | 11-18 00:00 | SELL | 13204.4-13209.0 | 13202.5 | COMP | no |  |  |  |  |  | C3 C6 |
| 2 | 20261118-0100-5 | 11-18 01:00 | SELL | 13193.2-13202.5 | 13172.8 | INVA | 11-18 01:05 | primary first | 59.6 |  |  |  |  |
| 3 | 20261118-0200-6 | 11-18 02:00 | SELL | 13204.4-13209.0 | 13202.5 | COMP | no |  |  |  |  |  | C1 C3 C6 |
| 4 | 20261118-0300-7 | 11-18 03:00 | SELL | 13193.2-13202.5 | 13172.8 | COMP | 11-18 03:05 | primary first | 70.6 | 0.0 | 0.0 |  | C1 |
| 5 | 20261120-1300-8 | 11-20 13:00 | SELL | 13111.6-13121.9 | 13084.1 | COMP | 11-20 13:05 | stop first | 0.0 | -6.9 | -6.9 |  | C1 C2 C4 |
| 6 | 20261123-0000-9 | 11-23 00:00 | SELL | 13119.1-13128.6 | 13084.1 | SUPE | no |  |  |  |  |  |  |
| 7 | 20261123-0100-10 | 11-23 01:00 | SELL | 13113.2-13121.9 | 13097.1 | INVA | 11-23 02:25 | stop first | 8.7 | -8.8 | -8.8 |  |  |
| 8 | 20261123-0900-11 | 11-23 09:00 | SELL | 13127.3-13135.6 | 13121.9 | INVA | 11-23 09:05 | primary first | 116.4 | 15.1 | 13.6 |  | R3 |
| 9 | 20261123-1000-12 | 11-23 10:00 | SELL | 13111.8-13121.9 | 13103.7 | COMP | 11-23 10:05 | primary first | 101.0 | 12.1 | 10.6 |  | C1 |
| 10 | 20261123-1200-13 | 11-23 12:00 | SELL | 13087.6-13097.1 | 13084.1 | COMP | 11-23 12:05 | primary first | 84.7 | 18.4 | 16.9 |  | C1 |
| 11 | 20261123-1300-14 | 11-23 13:00 | SELL | 13075-13084.1 | 13071.5 | INVA | 11-23 13:05 | primary first | 68.4 | 8.4 | 7.5 |  |  |
| 12 | 20261123-2100-15 | 11-23 21:00 | SELL | 13062.0-13071.5 | 13014.2 | INVA | no |  |  |  |  |  |  |
| 13 | 20261123-2300-16 | 11-23 23:00 | SELL | 13062.0-13071.5 | 13014.2 | SUPE | no |  |  |  |  |  |  |
| 14 | 20261124-0000-17 | 11-24 00:00 | SELL | 13075-13084.1 | 13014.2 | INVA | no |  |  |  |  |  |  |
| 15 | 20261124-0900-18 | 11-24 09:00 | SELL | 13075-13084.1 | 13037.3 | SUPE | no |  |  |  |  |  |  |
| 16 | 20261124-1000-19 | 11-24 10:00 | SELL | 13062.1-13071.5 | 13037.3 | INVA | 11-24 10:05 | stop first | 2.6 | -13.6 | -13.6 |  |  |
| 17 | 20261124-1300-20 | 11-24 13:00 | SELL | 13135.5-13142.1 | 13085.4 | INVA | no |  |  |  |  |  |  |
| 18 | 20261124-1400-21 | 11-24 14:00 | SELL | 13103-13114.1 | 13085.4 | SUPE | 11-24 14:20 | stop first | 4.4 | 0.0 | 0.0 |  |  |
| 19 | 20261124-1500-22 | 11-24 15:00 | SELL | 13135.5-13142.1 | 13085.4 | SUPE | no |  |  |  |  |  |  |
| 20 | 20261124-1700-23 | 11-24 17:00 | SELL | 13117.6-13128.6 | 13084.1 | SUPE | 11-24 17:25 | primary first | 70.0 | 0.0 | 0.0 |  |  |
| 21 | 20261124-1900-24 | 11-24 19:00 | SELL | 13102.6-13114.1 | 13084.1 | INVA | 11-24 19:05 | stop first | 2.1 | -3.2 | -3.2 |  |  |
| 22 | 20261124-2100-25 | 11-24 21:00 | SELL | 13103-13114.1 | 13084.1 | SUPE | 11-24 21:05 | stop first | 0.0 |  |  |  |  |
| 23 | 20261125-0000-26 | 11-25 00:00 | SELL | 13119.1-13128.6 | 13093 | INVA | no |  |  |  |  |  |  |
| 24 | 20261125-0400-27 | 11-25 04:00 | SELL | 13084.1-13093 | 13050 | COMP | 11-25 04:05 | primary first | 43.5 | 0.0 | 0.0 |  | C1 C4 |
| 25 | 20261125-1000-28 | 11-25 10:00 | BUY | 13047.3-13055.1 | 13082.6 | COMP | no |  |  |  |  |  | C1 C3 |
| 26 | 20261125-1200-29 | 11-25 12:00 | SELL | 13071.5-13080.7 | 13053.7 | COMP | 11-25 12:10 | primary first | 23.9 | 8.9 | 8.2 |  | C1 C4 |
| 27 | 20261125-1200-30 | 11-25 12:00 | BUY | 13047.3-13053.7 | 13071.5 | INVA | no |  |  |  |  |  |  |
| 28 | 20261125-1400-31 | 11-25 14:00 | BUY | 13047.3-13057.9 | 13071.5 | INVA | no |  |  |  |  |  |  |
| 29 | 20261125-1500-32 | 11-25 15:00 | BUY | 13046.1-13053.7 | 13071.5 | INVA | no |  |  |  |  |  |  |
| 30 | 20261125-1600-33 | 11-25 16:00 | BUY | 13046.1-13053.7 | 13071.5 | COMP | no |  |  |  |  |  | C1 C3 |
| 31 | 20261125-1700-34 | 11-25 17:00 | BUY | 13084.1-13096.0 | 13127.3 | INVA | no |  |  |  |  |  |  |
| 32 | 20261125-1800-35 | 11-25 18:00 | SELL | 13115.1-13123.9 | 13093 | INVA | 11-25 18:05 | neither in 24 h | 19.3 | -8.7 | -8.7 |  |  |
| 33 | 20261125-2100-36 | 11-25 21:00 | BUY | 13084.1-13093 | 13127.3 | INVA | no |  |  |  |  |  |  |
| 34 | 20261126-0000-37 | 11-26 00:00 | BUY | 13093-13103 | 13127.3 | INVA | 11-26 03:35 | primary first | 27.6 | 0.0 | 0.0 |  |  |
| 35 | 20261126-0400-38 | 11-26 04:00 | SELL | 13093-13103 | 13084.3 | INVA | 11-26 04:05 | stop first | 1.3 | -7.9 | -7.9 |  |  |
| 36 | 20261126-1000-39 | 11-26 10:00 | BUY | 13093-13103 | 13127.3 | INVA | 11-26 11:20 | primary first | 31.6 | 0.0 | 0.0 |  |  |
| 37 | 20261126-1100-40 | 11-26 11:00 | SELL | 13115.1-13123.9 | 13103 | INVA | no |  |  |  |  |  |  |
| 38 | 20261126-1100-41 | 11-26 11:00 | BUY | 13093-13103 | 13127.3 | INVA | 11-26 11:20 | primary first | 31.6 | 0.0 | 0.0 |  |  |
| 39 | 20261126-1200-42 | 11-26 12:00 | SELL | 13093-13103 | 13084.3 | INVA | 11-26 12:05 | stop first | 1.7 | -7.2 | -7.2 |  |  |
| 40 | 20261126-1200-43 | 11-26 12:00 | BUY | 13093-13103 | 13127.3 | INVA | 11-26 12:05 | primary first | 31.6 | 0.0 | 0.0 |  |  |
| 41 | 20261126-1400-44 | 11-26 14:00 | SELL | 13115.1-13123.9 | 13103 | COMP | 11-26 14:05 | primary first | 25.1 | 13.5 | 12.8 |  | C1 |
| 42 | 20261126-1500-45 | 11-26 15:00 | BUY | 13093-13103 | 13127.3 | INVA | 11-26 15:25 | primary first | 31.7 | 5.3 | 5.3 |  |  |
| 43 | 20261126-2000-46 | 11-26 20:00 | SELL | 13115.1-13123.9 | 13103 | INVA | no |  |  |  |  |  |  |
| 44 | 20261126-2100-47 | 11-26 21:00 | SELL | 13115.1-13123.9 | 13103 | INVA | no |  |  |  |  |  |  |
| 45 | 20261126-2100-48 | 11-26 21:00 | BUY | 13093-13103 | 13127.3 | INVA | no |  |  |  |  |  |  |
| 46 | 20261126-2300-49 | 11-26 23:00 | SELL | 13093-13103 | 13084.3 | INVA | no |  |  |  |  |  |  |
| 47 | 20261127-0000-50 | 11-27 00:00 | SELL | 13108.5-13119.1 | 13103 | INVA | no |  |  |  |  |  |  |
| 48 | 20261127-0100-51 | 11-27 01:00 | SELL | 13093-13103 | 13085.8 | INVA | 11-27 01:05 | stop first | 0.0 |  |  |  |  |
| 49 | 20261127-0100-52 | 11-27 01:00 | BUY | 13093-13103 | 13108.5 | COMP | 11-27 01:05 | primary first | 36.7 |  |  |  | C1 |
| 50 | 20261127-0200-53 | 11-27 02:00 | SELL | 13108.5-13119.1 | 13103 | INVA | 11-27 02:05 | stop first | 0.0 |  |  |  |  |
| 51 | 20261127-0200-54 | 11-27 02:00 | BUY | 13108.5-13119.1 | 13121.3 | INVA | 11-27 02:05 | primary first | 16.2 |  |  |  |  |
| 52 | 20261127-0300-55 | 11-27 03:00 | SELL | 13121.3-13130.9 | 13119.1 | COMP | 11-27 03:05 | primary first | 35.1 |  |  |  | C1 |
| 53 | 20261127-0300-56 | 11-27 03:00 | BUY | 13121.3-13130.9 | 13135.5 | COMP | 11-27 03:05 | stop first | 0.9 | -10.8 | -10.8 |  | C1 C2 C5 |
| 54 | 20261127-1200-57 | 11-27 12:00 | BUY | 13121.3-13130.3 | 13134.6 | INVA | no |  |  |  |  |  |  |
| 55 | 20261127-1305-58 | 11-27 13:05 | BUY | 13121.3-13130.3 | 13134.6 | INVA | 11-27 13:10 | stop first | 0.0 | -8.2 | -8.2 |  |  |
| 56 | 20261127-1500-59 | 11-27 15:00 | SELL | 13108.5-13119.1 | 13103 | COMP | 11-27 15:05 | primary first | 18.1 | 9.6 | 8.8 |  | C1 |
| 57 | 20261127-1500-60 | 11-27 15:00 | BUY | 13108.5-13119.1 | 13121.3 | INVA | 11-27 15:05 | stop first | 0.0 | -11.2 | -11.2 |  |  |
| 58 | 20261127-1700-61 | 11-27 17:00 | SELL | 13093-13103 | 13077.5 | INVA | 11-27 17:05 | stop first | 8.3 | 1.1 | 1.1 |  |  |
| 59 | 20261127-1700-62 | 11-27 17:00 | BUY | 13093-13103 | 13108.5 | COMP | 11-27 17:05 | neither in 24 h | 4.0 | 0.0 | 0.0 |  | C1 |
| 60 | 20261127-2200-63 | 11-27 22:00 | SELL | 13081.3-13091.6 | 13077.5 | INVA | no |  |  |  |  |  | N1 |
| 61 | 20261128-1430-64 | 11-28 14:30 | SELL | 13084.1-13093.3 | 13037.3 | INVA | 11-29 21:55 | ambig. (stop may precede the fill) | 0.0 | 0.0 | 0.0 |  |  |
| 62 | 20261129-2200-65 | 11-29 22:00 | BUY | 13084.1-13093.3 | 13095.7 | INVA | 11-29 23:30 | stop first | 2.3 |  | -7.9 |  | R1 |
| 63 | 20261130-1200-66 | 11-30 12:00 | SELL | 13077-13087.4 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 64 | 20261130-1400-67 | 11-30 14:00 | SELL | 13027.1-13037.3 | 13019.6 | COMP | 11-30 14:05 | primary first | 15.4 | 11.2 | 0.0 |  | C1 R2 |
| 65 | 20261130-1600-68 | 11-30 16:00 | SELL | 13077-13087.4 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 66 | 20261130-1800-69 | 11-30 18:00 | SELL | 13077-13087.4 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 67 | 20261130-1905-70 | 11-30 19:05 | SELL | 13084.1-13094.6 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 68 | 20261130-2000-71 | 11-30 20:00 | SELL | 13084.1-13095.1 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 69 | 20261130-2100-72 | 11-30 21:00 | SELL | 13063-13074.2 | 13019.6 | INVA | no |  |  |  |  |  |  |
| 70 | 20261201-0000-73 | 12-01 00:00 | SELL | 13077-13085.0 | 13019.6 | COMP | 12-01 08:05 | stop first | 10.7 | 0.0 | 0.0 |  | C2 |
| 71 | 20261201-0100-74 | 12-01 01:00 | SELL | 13049.3-13055.7 | 13014.2 | INVA | 12-01 02:15 | stop first | 3.4 | 0.0 | 0.0 |  |  |
| 72 | 20261201-0400-75 | 12-01 04:00 | BUY | 13049.3-13055.7 | 13077 | COMP | 12-01 04:05 | primary first | 38.8 | 34.9 | 34.9 |  | C1 |
| 73 | 20261201-0705-76 | 12-01 07:05 | SELL | 13037.3-13047.3 | 13014.2 | INVA | 12-01 07:10 | stop first | 0.0 | -6.0 | -6.0 |  |  |
| 74 | 20261201-0800-77 | 12-01 08:00 | SELL | 13077-13086.7 | 13055.7 | COMP | 12-01 08:05 | stop first | 10.7 | 0.0 | 0.0 |  | C2 |
| 75 | 20261201-1000-78 | 12-01 10:00 | BUY | 13077-13086.7 | 13091.4 | INVA | no |  |  |  |  |  |  |
| 76 | 20261201-1100-79 | 12-01 11:00 | BUY | 13077-13086.7 | 13091.4 | INVA | 12-01 11:05 | stop first | 0.0 | -9.3 | -9.3 |  |  |
| 77 | 20261201-1200-80 | 12-01 12:00 | BUY | 13049.3-13055.7 | 13077 | INVA | no |  |  |  |  |  |  |
| 78 | 20261201-1300-81 | 12-01 13:00 | BUY | 13049.3-13055.7 | 13075.1 | INVA | 12-01 13:05 | stop first | 4.0 | -10.7 | -10.7 |  |  |
| 79 | 20261201-1400-82 | 12-01 14:00 | SELL | 13037.3-13047.3 | 13014.2 | COMP | 12-01 14:20 | primary first | 26.5 | 23.1 | 22.2 |  |  |
| 80 | 20261201-1600-83 | 12-01 16:00 | BUY | 13003.9-13014.2 | 13037.3 | INVA | 12-01 16:20 | neither in 24 h | 21.4 | 0.0 | 0.0 |  |  |
| 81 | 20261201-2100-84 | 12-01 21:00 | BUY | 13003.9-13014.2 | 13037.3 | INVA | 12-01 21:05 | neither in 24 h | 21.8 |  |  |  |  |
| 82 | 20261202-0000-85 | 12-02 00:00 | BUY | 13009.7-13019.6 | 13071.5 | INVA | 12-02 00:05 | stop first | 18.0 | 0.0 | 0.0 |  |  |
| 83 | 20261202-0300-86 | 12-02 03:00 | BUY | 13013.9-13019.6 | 13027.1 | COMP | 12-02 03:05 | primary first | 20.2 | 5.7 | 5.6 |  | C1 |
| 84 | 20261202-0500-87 | 12-02 05:00 | SELL | 13013.9-13019.6 | 13010.1 | COMP | 12-02 05:05 | stop first | 6.6 | -11.3 | -0.8 |  | C1 C2 R2 |
| 85 | 20261202-0800-88 | 12-02 08:00 | SELL | 13013.9-13024 | 13011.7 | INVA | 12-02 08:05 | stop first | 4.2 | -12.6 | -1.0 |  | R2 |
| 86 | 20261202-0900-89 | 12-02 09:00 | SELL | 13013.9-13024 | 13011.7 | COMP | 12-02 09:05 | stop first | 3.0 | -13.8 | -0.8 |  | C1 C2 R2 |
| 87 | 20261202-1200-90 | 12-02 12:00 | SELL | 13027.1-13037.4 | 13019.6 | COMP | 12-02 12:05 | primary first | 76.2 | 4.8 | 4.4 |  | C1 |
| 88 | 20261202-1200-91 | 12-02 12:00 | BUY | 13027.1-13037.4 | 13067.5 | INVA | 12-02 12:05 | stop first | 1.8 | -9.6 | -9.6 |  |  |
| 89 | 20261203-0000-92 | 12-03 00:00 | SELL | 13011.7-13019.6 | 13010.1 | INVA | 12-03 00:05 | primary first | 61.2 |  |  |  |  |
| 90 | 20261203-0000-93 | 12-03 00:00 | BUY | 13011.7-13019.6 | 13027.1 | INVA | 12-03 00:05 | stop first | 0.2 |  |  |  |  |
| 91 | 20261203-0800-94 | 12-03 08:00 | SELL | 12981.2-12991.8 | 12956.7 | INVA | no |  |  |  |  |  |  |
| 92 | 20261203-1000-95 | 12-03 10:00 | SELL | 12981.2-12991.8 | 12956.7 | COMP | 12-03 10:25 | primary first | 62.4 | 0.0 | 0.0 |  | C1 |
| 93 | 20261203-1205-96 | 12-03 12:05 | SELL | 12982.4-12991.8 | 12956.7 | COMP | 12-03 12:40 | primary first | 63.6 | 0.0 | 0.0 |  | C1 C4 |
| 94 | 20261203-1600-97 | 12-03 16:00 | SELL | 12982.4-12991.8 | 12960.3 | COMP | 12-03 16:05 | primary first | 63.6 | 12.9 | 12.9 |  | C1 |
| 95 | 20261203-2100-98 | 12-03 21:00 | SELL | 12982.4-12991.8 | 12960.3 | INVA | no |  |  |  |  |  |  |
| 96 | 20261204-0000-99 | 12-04 00:00 | SELL | 12989.9-13000 | 12960.3 | INVA | no |  |  |  |  |  |  |
| 97 | 20261204-1400-100 | 12-04 14:00 | SELL | 12989.9-13000 | 12950 | INVA | 12-04 14:05 | stop first | 11.8 | -15.3 | -15.3 | stopped | E1 |
| 98 | 20261204-1700-101 | 12-04 17:00 | BUY | 13003.8-13014.2 | 13016.6 | INVA | 12-04 17:05 | stop first | 3.1 | -12.4 | -12.4 |  |  |
| 99 | 20261204-2200-102 | 12-04 22:00 | BUY | 12938.7-12950 | 12989.9 | INVA | no |  |  |  |  |  | N1 |
| 100 | 20261206-1213-103 | 12-06 12:13 | BUY | 12941.6-12952.9 | 12989.9 | INVA | no |  |  |  |  |  |  |
| 101 | 20261207-0000-104 | 12-07 00:00 | BUY | 12941.6-12952.9 | 12990.5 | INVA | no |  |  |  |  |  |  |
| 102 | 20261207-0200-105 | 12-07 02:00 | BUY | 12972.8-12981.9 | 12989.3 | COMP | 12-07 02:05 | primary first | 38.6 |  |  |  | C1 |
| 103 | 20261207-0700-106 | 12-07 07:00 | SELL | 12989.3-13000.5 | 12981.9 | COMP | 12-07 07:05 | stop first | 3.3 | -13.7 | -13.7 |  | C1 C2 C5 |
| 104 | 20261207-0800-107 | 12-07 08:00 | BUY | 12989.3-13000.5 | 13007.6 | INVA | no |  |  |  |  |  |  |
| 105 | 20261207-0900-108 | 12-07 09:00 | SELL | 13007.6-13018 | 13000.5 | COMP | 12-07 09:05 | primary first | 35.5 | 22.9 | 22.0 |  | C1 |
| 106 | 20261207-0900-109 | 12-07 09:00 | BUY | 13007.6-13018 | 13027.1 | INVA | 12-07 09:05 | stop first | 0.9 | -14.4 | -14.4 |  |  |
| 107 | 20261207-1000-110 | 12-07 10:00 | BUY | 12989.3-13000.5 | 13007.6 | COMP | 12-07 10:05 | primary first | 12.3 | 6.0 | 6.0 |  | C1 |
| 108 | 20261207-1200-111 | 12-07 12:00 | SELL | 12987.9-12998.4 | 12981.9 | COMP | 12-07 12:05 | primary first | 17.9 | 14.6 | 13.7 |  | C1 |
| 109 | 20261207-1400-112 | 12-07 14:00 | BUY | 12987.9-12998.4 | 13000 | COMP | 12-07 14:05 | stop first | 8.1 | -7.1 | -7.1 |  | C1 C2 |
| 110 | 20261207-1600-113 | 12-07 16:00 | SELL | 12987.9-12998.4 | 12983.4 | COMP | 12-07 16:05 | stop first | 2.9 | -11.3 | -11.3 |  | C1 C2 C4 |
| 111 | 20261208-0000-114 | 12-08 00:00 | SELL | 12987.9-12997.9 | 12981.2 | COMP | 12-08 00:05 | primary first | 17.1 |  |  |  | C1 |
| 112 | 20261208-0100-115 | 12-08 01:00 | BUY | 12987.9-12997.9 | 13000 | COMP | 12-08 01:05 | stop first | 2.7 |  |  |  | C1 C2 |
| 113 | 20261208-0400-116 | 12-08 04:00 | SELL | 12987.9-12997.9 | 12979.8 | COMP | 12-08 04:05 | primary first | 8.6 |  |  |  | C1 |
| 114 | 20261208-0500-117 | 12-08 05:00 | BUY | 12972.8-12979.8 | 12987.9 | COMP | no |  |  |  |  |  | C1 C3 |
| 115 | 20261208-0700-118 | 12-08 07:00 | BUY | 12987.9-12997.9 | 12999.1 | INVA | 12-08 07:05 | stop first | 1.0 | -16.0 | -16.0 |  |  |
| 116 | 20261208-0800-119 | 12-08 08:00 | SELL | 12987.9-12998.7 | 12980.9 | COMP | 12-08 08:05 | stop first | 11.4 | -10.7 | -10.7 |  | C1 C2 |
| 117 | 20261208-0900-120 | 12-08 09:00 | SELL | 12987.9-12998.9 | 12981.1 | INVA | 12-08 09:05 | stop first | 4.7 | -17.0 | -17.0 |  |  |
| 118 | 20261208-0900-121 | 12-08 09:00 | BUY | 12987.9-12998.9 | 12999.1 | COMP | 12-08 09:05 | stop first | 0.0 | -6.0 | -6.0 | take | C1 C2 |
| 119 | 20261208-1000-122 | 12-08 10:00 | SELL | 12987.9-12998.9 | 12981.1 | COMP | 12-08 10:05 | stop first | 0.4 | -10.1 | -10.1 |  | C1 C2 C5 |
| 120 | 20261208-1205-123 | 12-08 12:05 | SELL | 12987.9-12997.9 | 12981.6 | INVA | 12-08 12:10 | primary first | 7.8 | 3.1 | 2.4 |  |  |
| 121 | 20261208-1300-124 | 12-08 13:00 | SELL | 12987.9-12997.9 | 12981.6 | COMP | 12-08 13:05 | stop first | 3.1 | -14.9 | -14.9 |  | C1 C2 |
| 122 | 20261208-1600-125 | 12-08 16:00 | SELL | 12999.1-13010.1 | 12997.9 | COMP | 12-08 16:05 | stop first | 4.5 | -9.8 | -9.8 |  | C1 C2 C5 |
| 123 | 20261208-1900-126 | 12-08 19:00 | BUY | 13010.5-13020.5 | 13043.1 | INVA | 12-08 19:05 | stop first | 4.8 | 2.4 | 2.4 | forced | E2 |
| 124 | 20261208-2100-127 | 12-08 21:00 | SELL | 13010.5-13021.5 | 13010.1 | INVA | 12-08 21:05 | primary first | 13.3 |  |  |  |  |
| 125 | 20261208-2100-128 | 12-08 21:00 | BUY | 13010.5-13021.5 | 13043.1 | INVA | 12-08 21:05 | stop first | 0.0 |  |  |  |  |
| 126 | 20261209-0000-129 | 12-09 00:00 | SELL | 13007-13018 | 13000.5 | COMP | 12-09 00:05 | stop first | 5.5 | -13.6 | 8.4 | stopped | C1 C2 C5 R2 E2 |
| 127 | 20261209-0000-130 | 12-09 00:00 | BUY | 13007-13018 | 13083.8 | INVA | 12-09 00:05 | stop first | 7.9 | -10.9 | -10.9 | stopped | E2 |
| 128 | 20261209-0100-131 | 12-09 01:00 | SELL | 13010.9-13021.2 | 13010.5 | COMP | 12-09 01:05 | primary first | 14.8 |  |  |  | C1 |
| 129 | 20261209-0100-132 | 12-09 01:00 | BUY | 13010.9-13021.2 | 13027.6 | COMP | 12-09 01:05 | stop first | 6.6 | -7.0 | -7.0 |  | C1 C2 C5 |
| 130 | 20261209-0600-133 | 12-09 06:00 | SELL | 13000.5-13010.5 | 13000 | COMP | 12-09 06:20 | primary first | 9.2 | -6.0 | 1.5 |  | C1 R2 |
| 131 | 20261209-0700-134 | 12-09 07:00 | BUY | 13000.5-13010.5 | 13010.9 | COMP | 12-09 07:05 | primary first | 55.8 | 16.2 | 16.2 | take | C1 |
| 132 | 20261209-0900-135 | 12-09 09:00 | BUY | 13024.2-13030.0 | 13035.6 | COMP | 12-09 09:05 | stop first | 5.6 | -6.1 | -6.1 |  | C1 C2 |
| 133 | 20261209-1300-136 | 12-09 13:00 | BUY | 13035.6-13044.4 | 13070.0 | INVA | 12-09 13:20 | stop first | 18.4 | 0.0 | 0.0 | closed |  |
| 134 | 20261210-0000-137 | 12-10 00:00 | BUY | 13027.6-13037.3 | 13083.8 | INVA | 12-10 00:35 | stop first | 6.5 | -15.0 | -15.0 | stopped |  |
| 135 | 20261210-0100-138 | 12-10 01:00 | BUY | 13035.6-13044.4 | 13083.1 | INVA | 12-10 01:05 | stop first | 5.1 | -8.6 | -8.6 |  |  |
| 136 | 20261210-0400-139 | 12-10 04:00 | SELL | 13035.6-13044.4 | 13027.6 | COMP | 12-10 04:05 | primary first | 134.6 |  |  |  | C1 |
| 137 | 20261210-0500-140 | 12-10 05:00 | BUY | 13024.2-13027.6 | 13035.6 | INVA | no |  |  |  |  |  |  |
| 138 | 20261210-0800-141 | 12-10 08:00 | SELL | 13023.8-13027.6 | 13020.5 | INVA | 12-10 08:05 | ambig. (primary may precede the fill) | 16.8 | 7.4 | 5.9 |  |  |
| 139 | 20261210-0800-142 | 12-10 08:00 | BUY | 13023.8-13027.6 | 13035.6 | COMP | 12-10 08:05 | stop first | 0.1 | -9.9 | -9.9 | stopped | C1 C2 E1 |
| 140 | 20261210-1200-143 | 12-10 12:00 | SELL | 13013.9-13020.5 | 13012.7 | INVA | 12-10 12:05 | stop first | 0.0 | -11.6 | -11.6 |  |  |
| 141 | 20261210-1200-144 | 12-10 12:00 | BUY | 13013.9-13020.5 | 13024.2 | COMP | 12-10 12:05 | primary first | 9.3 | 3.4 | 3.4 |  |  |
| 142 | 20261210-1300-145 | 12-10 13:00 | SELL | 13002.5-13012.7 | 13000.5 | COMP | 12-10 13:05 | stop first | 0.5 | -7.3 | -7.3 |  | C2 |
| 143 | 20261210-1400-146 | 12-10 14:00 | SELL | 12990.5-13000.5 | 12917.3 | COMP | 12-10 14:20 | primary first | 91.7 | 73.2 | 71.7 |  | C1 |
| 144 | 20261211-0100-147 | 12-11 01:00 | SELL | 12917.3-12917.3 | 12901.8 | COMP | 12-11 01:50 | primary first | 18.5 |  |  |  | C1 |
| 145 | 20261211-0600-148 | 12-11 06:00 | SELL | 12917.3-12918.1 | 12901.8 | INVA | no |  |  |  |  |  |  |
| 146 | 20261211-0700-149 | 12-11 07:00 | SELL | 12917.3-12918.1 | 12901.8 | INVA | 12-11 07:10 | stop first | 0.0 | -7.8 | -7.8 |  |  |
| 147 | 20261211-0800-150 | 12-11 08:00 | SELL | 12950-12960.3 | 12918.1 | COMP | 12-11 08:25 | stop first | 0.0 | -17.6 | -17.6 | stopped | C1 C2 C5 |
| 148 | 20261211-1500-151 | 12-11 15:00 | SELL | 12917.3-12919 | 12907.1 | COMP | 12-11 15:20 | stop first | 0.0 | -8.4 | -8.4 |  | C2 C5 |
| 149 | 20261211-2100-152 | 12-11 21:00 | BUY | 12897.3-12907.1 | 12917.3 | INVA | no |  |  |  |  |  | N1 |

## 8. Conclusions about predictive ability

1. **The calculations are sound.** The independent walker reproduces the replay to within 3.4 pips on 85 trades under the same rules. The replay's one defect (R1) made it 7.9 pips worse, and its rule choice made it 35.5 pips better than the rules production had before 10 Dec. Clock, candle stamps, bid/ask sides, scaling, fills, stops, break-even, partial closes and the daily close all check out against the broker's own fills.
2. **The executor did not cost a profitable signal.** Its 9 live trades lost 45.7 pips. Most of the 31.8-pip gap to its replay is the 9 Dec take profit that missed by 0.8 pip on the ask (a rule fixed on 10 Dec), plus one path difference.
3. **The visual impression comes from how STP scores itself:**
   - targets missed by up to 3 pips count as reached;
   - stops are ignored;
   - completions count on amended targets and after its own break;
   - opposite recommendations are often live together.

   On executable prices, the primary comes before the stop in 41% (42–43% allowing for ambiguity). The stop comes first in 53%. Direction is right after 4 hours in 56%. The median target is about as far as the median stop, so the spread alone makes the plan lose.
4. **Agreement with today's predictive-accuracy report** (autobot_reports c442e39). That study used the corrected harness and found 42% primary-before-stop on the journal sample. This independent check finds 41% without that harness. Its conclusion stands: no measurable edge in direction or placement in this sample.

## Files

- Report: this file. Per-recommendation detail: `stp_independent_verification_20261214.csv` (149 rows, 45 columns).
- Code: `~/research/stp_verify_20261214` (local git 1149e79):
  - `verify.py`: the walker;
  - `run.py`: the per-recommendation run;
  - `audit.py`: the audits;
  - `report.py` and `table_md.py`: the tables.
  - Outputs are in `out/`: `rows.json`, `audit.json`, `summary.json`.

  Run `python3 run.py && python3 audit.py && python3 report.py && python3 table_md.py`.
- Limits:
  - **No ticks exist for the period.** 5-minute candles cannot order events inside a candle, so those cases are reported both ways.
  - The stop is the executor's (STP publishes an invalidation, not a stop).
  - Results are pips on the broker's demo prices.
  - With 105 entered recommendations, the sampling error is about ±9 points.
