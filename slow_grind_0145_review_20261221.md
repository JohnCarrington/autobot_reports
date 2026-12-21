# Slow Grind buy AB261221014554-1fbef2f3, Monday 21 December 01:45 UTC: read-only review

**Scope.** Read only: the order journal, the analyser and Market Context change logs, the stored 5-minute candles and the logged broker ticks. No code, switch or rule was changed. The release candidate's full suite was not interrupted.

## The trade

| | |
|---|---|
| Opened | 01:45:55 UTC (01:45 UK), BUY at 12790.7 (offer). The trigger was bid 12789.2 above the pause high 12789.1 |
| Stop / target | 12775.7 (15 pips) / 12810.7 (20 pips), both sent to the broker |
| Outcome | **Never in profit.** The highest bid after entry was 12790.5 at 01:50, 0.2 below the entry price. Stopped by the broker at 03:07:33, at 12775.7 |
| Build | The previous production build. It opened before today's 12:27 deployment, with `SLOW_GRIND_RANGING_REFUSAL=on` and `TREND_STRATEGIES_INDEPENDENT` |

## Against the 8 November specification (DESIGN 3.1; owner 7 Nov "result 13", confirmed 8 Nov)

| Rule | Specification | At 01:45 | Met? |
|---|---|---|---|
| 5. State | Only in a trend (slow grind or strong push), in its direction; not an emerging trend | Analyser **trend up, slow grind** from the 01:30 candle (recorded 01:35:01) | Yes |
| 2. Pause | At least 2 candles in a row with no new high, closing above the 21 EMA | 8 candles, 01:05–01:40, after the last high 12793.1 (01:00 candle); pause high 12789.1 | Yes (the bot's own record; the EMA was not recomputed here) |
| 3. Entry | As soon as the live price breaks the pause's highest point | Bid 12789.2 > 12789.1 at 01:45:53 | Yes |
| 4. Cancel | A close back through the 21 EMA cancels | None recorded | Yes |
| 6. Stop / target | 15 / 20 pips (100 on a big-news day or in the trend day's direction) | 15 / 20; no big news, no trend day | Yes |
| 7. Hours | Any time the market is open, except 20:30 UK–midnight, the first 15 minutes after the Sunday open, and 21:55–22:15 UK | 01:45 UK Monday | Yes |
| One at a time | One slow grind trade open | One | Yes |

**The entry followed the 8 November specification exactly.** The questions below concern what the specification lets through, not a defect in the code.

## 1. Why trading was permitted at 01:45

- **The hours rule.** Rule 7 permits any hour except the three blocked windows.
  - The research's starting point (A) used 06:00–20:30 UK.
  - Result 13, which the owner switched on, used "hours: any time".
- **No other check applied.**
  - The direction rule does not apply to the slow grind.
  - The market-regime admission did not apply: `TREND_STRATEGIES_INDEPENDENT` exempts it, except the RANGING refusal.
  - The regime was CORRECTION, not RANGING, so that refusal did not apply either.

## 2. What evidence established the "slow grind"

- **The analyser's 01:30 transition**, verbatim: "a bounce failed under the 21 EMA and middle band, then a new high 12788.5 on the upper band 12789.4; EMAs 7/13/21 stacked up for 28 candles, close 12786.6 above them and the 100 EMA 12778.7; **band sloping -0.1 pips/candle**; held above the 100 EMA for 25 candles (ANALYSER_SLOW_TREND)".
- **The route.** It is the slow-trend recognition route (ST-1/ST-2, owner 9 December; live since 14 December). That route did not exist in the 8 November specification.
- **What it rested on.** Stacked EMAs and 25 candles above the 100 EMA, while the Bollinger band was flat to slightly *down*.
- **"New high" meant a new high after the bounce** (12788.5), which is *below* the 01:00 high of 12793.1. After 01:00 the 5-minute price made no higher high.
- **The states just before it:**
  - emerging trend up at 00:40;
  - emerging trend **down** at 01:10;
  - emerging trend up at 01:20;
  - trend up at 01:30;
  - ranging at 02:25.

  The trend was called 15 minutes before entry and lasted 55 minutes.
- **The hourly layer.** At the same 01:30 candle it recorded "consolidation began (the analyser's compression reading passes)". This fits rule 2's own note that "a long pause becomes consolidation in the analyser". Here the 5-minute analyser called trend instead.

## 3. Why breaking the pause high justified entry below the previous high

- **The specification enters on the pause's extreme, not the previous swing extreme.** Owner, 7 November: "entering when price breaks the pause's lowest (or highest) point". Result 13 was tested as "pause 2, the pause's lowest point".
- **The research compared the two.** Entering at the pause's extreme was chosen; entering at the extreme made before the pause was rejected on the same candles.
- **The assumption behind it.** In a staircase, the pause sits at or near the last high, so breaking the pause is breaking the high.
- **Here the pause high (12789.1) was 4.0 pips below the last high (12793.1).** The entry broke out of the pause, not above the high. No rule requires the trigger to be a new high, so the specification allowed it.

## 4. The structural context at 01:45 (Market Intelligence as recorded live)

| Layer | Reading |
|---|---|
| 4-hour | BEARISH, CORRECTION_ACTIVE; invalidation a 4-hour close at or above 12820.7 |
| Hourly | **Temporary correction (up) in an established down trend** (from 00:55), protecting swing high **12809.2**; compression reading from 01:30 |
| Regime | CORRECTION down (from 00:55); journey down, under way |
| Barriers | **Major 12791.6–12803.2 (weekly pivot 12800.0) directly above**: the entry at 12790.7 was 0.9 pip below it. Major 12773.5–12783.5 (daily pivot 12774.7) below |
| 5-minute (analyser) | Trend up, slow grind (from 01:30) |
| Afterwards | 02:25 ranging; 02:35 emerging down; 02:55 the hourly down trend resumed and the regime went back to TREND down |

So the buy was a 5-minute up move:

- inside an hourly correction of an hourly down trend;
- inside a 4-hour correction of a 4-hour down trend;
- entered at the foot of a Major resistance zone.

## 5. The 15-pip stop and 20-pip target

- **Source.** Owner, 7 November: "Stop 15 pips; take profit 20 pips, or 100 on a big-news day". Confirmed 8 November: "switch the slow grind on with result 13's settings". They were chosen from two weeks of stored candles (25 October–6 November).
- **They are fixed distances, not structural levels.** At this entry:
  - **Stop 12775.7:** 6.4 pips below the 5-minute protected swing low (12782.1), inside the Major daily-pivot zone below (12773.5–12783.5).
  - **Target 12810.7:** above the whole Major zone 12791.6–12803.2, and **above the hourly down trend's protecting swing 12809.2**. Reaching it needed the hourly down trend to be broken, not a 5-minute continuation.

## 6. How the revised PMA (release candidate `rc/pma-directional-20261221`) would have assessed it

**Method.** The candidate's code was stepped over 00:30–03:15. It was warmed from the hourly anchor, used today's stored candles and logged ticks, and ran with the deployment switches. No strategy or order was involved.

| Time | Interpreted movement | Buy |
|---|---|---|
| 00:35–02:05 (including **01:45:53**) | 5-minute up leg **confirmed**, protected swing 12777.4, then 12782.1 from 01:35. Labelled a **temporary correction** within the hourly "temporary correction", within a 4-hour temporary correction of the down trend: **against the hourly and against the 4-hour** | **supported** |
| 02:10 | Failed-extension swing; structure mixed | unresolved |
| 02:30–03:07 | Protected swing 12782.1 breached and held | unresolved |
| 03:00 | Hourly back to established down trend | unresolved (no confirmed 5-minute down structure before the stop) |

**What the PMA would have done:**

- **It would not have prevented this trade.** Under P3 the Slow Grind buy would have been **supported**, because the 5-minute up leg was confirmed and intact. This follows the approved design: "Higher-timeframe direction never refuses on its own. A counter-trend idea is supported when its movement, a correction or rotation, is the one confirmed."
- **It would have described the trade differently from the analyser.** The analyser called "trend up, slow grind". The PMA called it a **counter-trend correction** against both the hourly and the 4-hour trend, not a dominant trend continuation. That label would have been on the trade's record and in `pma.json`.
- **The PMA does not read barriers or room.** The Major zone 0.9 pip above the entry is not part of its assessment.
- **On the open position (P5, display only)**, it would have shown supported until 02:05, then unresolved from 02:10 (failed extension), and never contradicted before the stop.

## Points for the owner's decision (no rule proposed or built)

1. **The trend proof.**
   - The slow grind trades the analyser's 5-minute trend.
   - Here that trend came from the slow-trend route on a flat-to-down band, 15 minutes old, after no higher high.
   - The hourly and 4-hour structure both read it as a correction of a down trend.
   - Decision: whether a slow grind entry should be allowed when PMA labels its movement a correction against the hourly trend, rather than continuation.
2. **The trigger below the previous high.** The specification allows the pause-high break when the pause sits below the last high.
3. **The fixed 15/20.** The target lay beyond a Major zone and beyond the hourly protecting swing.

Each of these is a change to the 8 November specification and needs your decision. None is built.
