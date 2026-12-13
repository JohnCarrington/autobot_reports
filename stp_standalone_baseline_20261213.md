# STP standalone baseline: the profitability of STP's own recommendations (13 December 2026)

**In one line:** executed at once on the first executable price inside the original entry zone, with STP's own stop, destinations, invalidation and trade management, **STP's recommendations lose money in every sample**. Over the 31 untouched weeks (22 Mar–24 Oct) the session-rule baseline makes 1,074 trades for −1,753.4 pips (−1.63 a trade, −11.3 a day). On the six weeks with genuine IG bid/ask (25 Oct–4 Dec) it makes 186 trades for −216.3. On STP's real published recommendations (18 Nov–11 Dec) it makes 91 trades for −99.4. Over the same periods the existing STP structural execution does better: −1,078.5, +24.4 and +59.3. The rejection requirement mostly keeps out losing recommendations: on balance it avoided −638 pips (untouched), −134 (genuine) and −8 (journal). No improvement was tested. This is the baseline only.

All figures are replay pips (GBPUSD, 1 pip = 10 points), not broker results. No production code, setting or service was touched.

## 1. Method

**Recommendations.** These come from two sources:
- **Live journal:** the 147 recommendations production really published, 18 Nov–11 Dec. These are the state as the engine read it, 15 s after each 5-minute candle opened.
- **Rebuilt history:** 1,969 recommendations from the current planner code, run hourly over the stored candles, 22 Mar–4 Dec. This is the same rebuild the 13 December execution study used. Every recommendation is counted once, under its own id. A recommendation re-issued in the same lineage counts again, as production publishes it again.

**Entry.** The trade fills at the first executable price inside the **original** entry zone (the zone as first published), while STP has the recommendation live (WAITING or ACTIVE), after publication. A SELL fills on the bid and a BUY on the ask:
- in the publication candle, at its open, when the executable open is already inside the zone;
- otherwise in the first candle whose executable range reaches the zone, at the near edge it crossed (or at the open, if the candle opened inside).

There is no rejection, bounce, confirmation, momentum or RSI condition, and no added slippage. (A 0.5-pip slippage sensitivity is in section 5.)

**Plan.** The original recommendation's plan, frozen with production's own functions (`frozen_plan`, `stop_buffer`, `trade_exits`, at 810ce30):
- the stop at the zone-break close plus STP's buffer;
- half the position closed at the primary destination, the rest taken at the extended destination, or the whole trade at the primary when there is no extended;
- break-even from the intermediate destination, from the half close, or half way to a single primary;
- destinations judged on the bid;
- the trade closed on an hourly close beyond the zone break or a 4-hour close beyond the structure break.

**Three views of the same recommendations:**

| View | Rules |
|---|---|
| **X**: standalone, 24 h | Every recommendation entered at any hour; held to stop, target or STP invalidation, with no daily close |
| **S**: standalone, session (**the headline**) | Entries 06:00–20:30 UK; every trade closed at 20:30 UK (STP structural's mandatory daily close); every recommendation independent, with no limit on open trades |
| **P**: executable portfolio | S plus production's concurrency rules: at most one open trade each way, and one trade per STP test key (D-8). A refused recommendation may enter at a later touch while it is still live |

**Existing STP structural execution.** The production rejection entry (`sim.Baseline`), run over the identical periods with the same simulator, prices and plan code. It reproduces the 13 December report exactly: 387 trades −1,078.5 untouched, 68 trades +24.4 for 25 Oct–4 Dec.

**Prices (how genuine):**
- **25 Oct–11 Dec: genuine IG DEMO bid/ask** 5-minute candles from production's store.
- **22 Mar–24 Oct: not genuine bid/ask.** IG's exact mid (161's 2026 archive), with bid and ask set half a typical spread either side, from IG's half-hour spread table. That spread is wrong by about 0.3 pip on roughly 4 in 10 candles. Read the untouched totals as one plausible path, not exact to the pip.

## 2. Standalone results

| | Untouched 22 Mar–24 Oct (modelled spread) | 25 Oct–4 Dec (genuine bid/ask) | Live journal 18 Nov–11 Dec (genuine) |
|---|---|---|---|
| Recommendations issued | 1,969 total; **1,671** in this period | **298** | **147** |
| Entry zone reached while live (any hour) | 1,437 | 254 | 113 |
| …reached within 06:00–20:30 UK | 1,074 | 186 | 91 |
| Never reached the entry zone | 234 (14%) | 44 (15%) | 34 (23%) |
| Weekdays | 155 | 30 | 18 |

### S: standalone, session rules (headline)

| | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| Trades | 1,074 | 186 | 91 |
| Wins / losses / break-even | 424 / 544 / 106 | 68 / 90 / 28 | 28 / 41 / 22 |
| Win rate | 39.5% | 36.6% | 30.8% |
| Gross winning pips | +3,698.3 | +637.5 | +350.9 |
| Gross losing pips | −5,451.7 | −853.8 | −450.3 |
| **Net pips** | **−1,753.4** | **−216.3** | **−99.4** |
| Average per trade | −1.63 | −1.16 | −1.09 |
| **Average per day** | **−11.3** | **−7.2** | **−5.5** |
| Maximum drawdown (closed trades) | 1,753.4 | 317.9 | 175.2 |
| Primary destination reached | 393 (37%) | 63 (34%) | 24 (26%) |
| Extended destination reached | 114 | 21 | 7 |
| Favourable excursion, mean / median / max | 9.9 / 6.7 / 116.8 | 10.5 / 6.7 / 60.3 | 10.8 / 7.4 / 86.0 |
| Adverse excursion, mean / median / max | 8.3 / 8.2 / 45.9 | 7.5 / 7.6 / 23.2 | 7.6 / 7.3 / 20.2 |
| Median risk to the stop | 11.8 | 11.3 | 12.2 |
| Exits | stop 760, TP 121, 20:30 143, zone break 40 | stop 131, TP 24, 20:30 21, zone break 9 | stop 70, TP 12, 20:30 8, zone break 1 |

### X: standalone, 24 hours, no daily close

| | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| Trades | 1,437 | 254 | 113 |
| W / L / BE | 517 / 779 / 141 | 93 / 128 / 33 | 37 / 50 / 26 |
| Win rate | 36.0% | 36.6% | 32.7% |
| Gross win / loss | +4,532.1 / −8,421.0 | +929.5 / −1,347.9 | +443.8 / −556.7 |
| **Net** | **−3,888.9** | **−418.4** | **−112.9** |
| Per day | −25.1 | −13.9 | −6.3 |
| Drawdown | 3,891.0 | 558.7 | 190.2 |
| Primary / extended reached | 541 / 170 | 92 / 37 | 38 / 12 |
| MFE / MAE mean | 10.0 / 8.6 | 10.7 / 7.6 | 11.6 / 8.0 |

Trading outside 06:00–20:30 adds only losses, and holding without the 20:30 close adds more.

By STP type (S, net pips and per trade): every type is negative on the untouched weeks.

| Type | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| corrective reversal | 226: −517.5 (−2.29) | 45: −23.0 (−0.51) | 27: −82.3 (−3.05) |
| countertrend reversal | 303: −686.5 (−2.27) | 55: −133.6 (−2.43) | 16: −29.0 (−1.81) |
| healthy-trend pullback | 59: −173.5 (−2.94) | 22: −15.2 (−0.69) | 3: +12.9 |
| no type | 486: −375.9 (−0.77) | 64: −44.5 (−0.70) | 45: −1.0 (−0.02) |

## 3. Standalone vs executable portfolio (concurrency)

The standalone (S) view counts every recommendation as if it could be traded. That cannot all be executed: STP often publishes overlapping recommendations at once, sometimes a BUY and a SELL on the same zone in the same hour. Under production's concurrency rules (P: one each way, one per test key):

| | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| Trades | 924 | 157 | 73 |
| W / L / BE | 350 / 485 / 89 | 56 / 76 / 25 | 20 / 34 / 19 |
| Win rate | 37.9% | 35.7% | 27.4% |
| Gross win / loss | +3,110.9 / −4,885.9 | +563.0 / −686.8 | +287.5 / −349.5 |
| **Net** | **−1,775.0** | **−123.8** | **−62.0** |
| Per day | −11.5 | −4.1 | −3.4 |
| Drawdown | 1,775.0 | 202.8 | 127.2 |
| Primary / extended reached | 325 / 102 | 52 / 19 | 17 / 6 |

The concurrency limits make it smaller, not profitable.

## 4. Against the existing STP structural execution (identical periods)

| | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| Existing execution: trades | 387 | 68 | 27 |
| W / L / BE | 150 / 206 / 31 | 31 / 30 / 7 | 9 / 14 / 4 |
| Win rate | 38.8% | 45.6% | 33.3% |
| Gross win / loss | +965.3 / −2,043.8 | +305.9 / −281.5 | +185.1 / −125.8 |
| **Net (existing)** | **−1,078.5** | **+24.4** | **+59.3** |
| Per day | −7.0 | +0.8 | +3.3 |
| Drawdown | 1,078.5 | 75.8 | 41.2 |
| MFE / MAE mean | 8.5 / 8.8 | 11.9 / 7.8 | 14.4 / 8.4 |
| Standalone S net | −1,753.4 | −216.3 | −99.4 |
| Portfolio P net | −1,775.0 | −123.8 | −62.0 |

Every trade the existing execution made was on a recommendation the standalone also entered. It adds no recommendation of its own; it is a subset, entered later.

**Live IG, 8–11 December** (STP structural live since 7 Dec 22:36 UTC):

| | Trades | Net |
|---|---|---|
| IG / bot records | 9 | −45.7 |
| Existing execution, replay | 9 | −13.9 |
| Standalone S | 27 | −77.3 |
| Portfolio P | 22 | −26.8 |

The gap between IG and the replay has two parts:
- the 9 Dec 06:22 SELL: −14.0 on IG against +8.1 in replay, the ask 0.5 short of IG's limit, since corrected by C1–C3;
- one different 8 Dec SELL.

## 5. What the rejection requirement prevented and avoided

Each standalone (S) trade is classed by what the existing execution did with the same recommendation:

| Existing execution's outcome for the recommendation | Untouched | 25 Oct–4 Dec | Live journal |
|---|---|---|---|
| No rejection trigger while live | 424: 204 W +1,522.2 / 207 L −2,068.6, net −546.4 | 67: 28 W +174.9 / 34 L −359.1, net −184.2 | 32: 11 W +78.1 / 17 L −174.8, net −96.7 |
| Trigger only late, outside the zone, out of hours, or refused by STP's check | 220: 73 W +920.8 / 98 L −1,012.6, net −91.8 | 45: 16 W +199.9 / 18 L −149.8, net +50.1 | 25: 8 W +148.0 / 6 L −58.8, net +89.2 |
| **Rejection requirement, total kept out** | **277 profitable prevented (+2,443.0); 305 losing avoided (−3,081.2); net −638.2 avoided** | **44 prevented (+374.8); 52 avoided (−508.9); net −134.1 avoided** | **19 prevented (+226.1); 23 avoided (−233.6); net −7.5 avoided** |
| Refused only by concurrency (one each way / test key) | 46: net +24.0 | 7: net −11.5 | 7: net −45.4 |
| Traded by both: standalone result vs existing result | 383: −1,132.4 vs −1,078.5 (387 trades) | 67: −70.7 vs +24.4 | 26: −31.2 vs +59.3 |

What this shows:
- **As a filter, the rejection requirement removes slightly more losing pips than winning pips in every sample.** On the live journal the effect is close to zero. There, the late or outside-zone class holds the biggest missed winner: 10 Dec 14:00 SELL, +79.9.
- **On the recommendations it does trade, the rejection entry does better than the immediate entry:** +54, +95 and +91 pips. Waiting for the reaction gives a better entry, or skips the first touch that fails.

## 6. Uncertainty

**Intrabar order.** Only 5-minute candles exist; there are no 1-minute candles or ticks. The headline is conservative:
- a candle that reaches both the stop and a target counts as the stop;
- no target is taken in the fill candle;
- the stop is taken in the fill candle when it is in reach.

The trades whose result depended on the order inside a candle (S):
- untouched: 38 of 1,074;
- 25 Oct–4 Dec: 5 of 186;
- live journal: 1 of 91.

The alternative order (targets first; the fill-candle stop only when certain) was rerun on the genuine weeks:

| Sample | Conservative | Alternative |
|---|---|---|
| 25 Oct–4 Dec, S | −216.3 | −166.8 |
| 25 Oct–4 Dec, P | −123.8 | −123.2 |
| Live journal, S | −99.4 | −99.4 |

On the live journal the alternative is not better for every view: X goes from −112.9 to −122.9, because a fill-candle half close followed by break-even pays less than the full target. Either way the sign does not change.

**Slippage.** With 0.5 pip against every entry (live journal):

| View | No slippage | 0.5 pip |
|---|---|---|
| S | −99.4 | −132.1 |
| P | −62.0 | −88.0 |

**Other limits:**
- The untouched weeks use a modelled spread (see section 1).
- The rebuilt history is today's planner code over old candles, not what was published then. Real publications exist only from 18 November.
- The touch fill at the zone edge is the best case for a market order: a limit order at the edge, with no queue.
- The fill candle's excursions are not counted in MFE/MAE.

## 7. Conclusion for the baseline

- STP's recommendations, traded immediately and exactly as published, have negative expectancy:
  - about −1.1 to −1.6 pips a trade, with the session rules;
  - about 31–40% winners;
  - median risk about 12 pips, and a primary destination reached about a third of the time.
- The adverse excursion is close to the stop distance on the typical trade, while the median favourable excursion is about 7 pips.
- The existing rejection execution is less bad because it trades fewer of the same recommendations, enters better, and avoids slightly more losers than winners.
- Since the standalone baseline is negative, any improvement now has to create edge, not just recover what execution loses. Test improvements against these figures.

## Files

- Research code and outputs: `~/research/stp_baseline_20261213` (local git).
  - `standalone.py`: the simulator (X/S/P, `ORDER=cons|opt`, `SLIP`).
  - `base_batch.py` and `base_journal.py`: the existing execution with full logs.
  - `summ.py`, `full.py`, `attrib.py`: the tables.
  - `out/`: per-week trade and recommendation records, with the ambiguous candles named.
- It reuses the simulator core of `~/research/stp_exec_20261213` (a364229) and the rebuilt planner states of `~/research/stp_sg_20261210`.
