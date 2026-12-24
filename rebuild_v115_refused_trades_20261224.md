# Rebuild v1.15: trades refused in the replays of 22 and 23 December 2026

Code: AutoBot branch `rebuild/v1.15-20261224` at `85a21eb`, pushed, not deployed. Baseline: `f9ad055`. All times UTC. Net pips use executable bid and offer prices, with no slippage.

| Replay | Day | Trades | Net pips | Refusals | Rows below |
|---|---|---|---|---|---|
| Rebuild | 22 December | 5 | -29.6 | 925 | 140 |
| Rebuild | 23 December | 14 | -43.5 | 520 | 150 |
| Baseline | 22 December | 33 | +23.4 | 166 | 78 |
| Baseline | 23 December | 33 | -93.0 | 203 | 93 |

## Why the direct strategy opened no trades

**That is true of 22 December only.** On 23 December the rebuild's direct strategy opened 7 trades, net -27.3 pips. The baseline's opened 24 on 22 December (-3.1) and 20 on 23 December (-44.9).

On 22 December it was working: it asked to trade 587 times, in 116 different 5-minute candle and side combinations, and every request was refused. It asks again while its signal lasts, so 587 is not 587 signals.

| Refused because | Requests | Rule |
|---|---|---|
| A crossing alone: nothing yet supports a movement that way (238 of the 240 were sells) | 240 | P2, awaits approval |
| The movement's destination was already reached (183 of the 186 were buys, 12:41 to 14:41, at the range top 12802.6) | 186 | shared assessment |
| Another strategy had a trade open the other way (all buys, against slow grind and level reversal sells) | 54 | rule 12, "all" |
| The movement was stopped (exhausted, or rejected at the range edge), with no fresh evidence | 31 | P3, awaits approval |
| Outside trading hours, or a mandatory safety refusal | 27 | common rules |
| Reward to the nearest obstacle under half the stop | 18 | common rules |
| Flat market | 11 | the strategy's own guard, E2.1 |
| Hourly room under 1.5 times the stop, against Daily and 4-hour | 8 | COUNTER_TREND_ROOM_CHECK |
| Not ready, paused or an old quote | 6 | readiness |
| Against the confirmed movement | 5 | shared assessment |
| At the hourly Bollinger band | 1 | the strategy's own check |

The baseline's 24 direct trades that day, against the rebuild's answer at the same moment:

| Rebuild's answer | Baseline trades |
|---|---|
| Opposite position open | 10 |
| Destination already reached | 4 |
| Flat market | 3 |
| Movement stopped | 2 |
| Crossing alone | 2 |
| Reward too small | 1 |
| Not enough hourly room | 1 |
| Against the confirmed movement | 1 |

Those refusals gave up winners as well as losers. The largest winners refused were 13:14 (+12.4, opposite position), 09:38 (+11.2, reward), 11:10 (+10.4, confirmed movement down) and 07:57 (+9.2, opposite position).

## How to read the lists

- A refusal is one request that did not become an order. Repeats with the same strategy, side, stage and wording, no more than 30 minutes apart, share a row. **Times** counts them. Prices and distances in a shared row can differ; the first is shown.
- STP structural rows include plans it was not allowed to enter, as well as orders refused.
- The rebuild's list was checked: both whole days were replayed again with none of the harness's reuse of answers, and gave the same records (22 December 2,148 decisions, 23 December 1,413).
- **The baseline's list is less certain.** It was made before a harness fault was corrected: hourly candles could be out of date. The baseline has not been run again. For the rebuild, 22 December's net was the same before and after the correction; 23 December's was -41.8 before and -43.5 after, but its trading code had also changed in between, so the cause is not separated.
- **The baseline's direct strategy does not record its refusals**, so none can be listed for it.
- The full acceptance test is not finished: its only timed attempt stopped at the 600-second limit with ten of the eleven days finished, before the correction.

## Rebuild, 22 December: every refusal

925 refusals in 140 rows. Not listed: Bollinger bounce 5m 154, breakout 1, Asian range breakout 5, session sweep 4, New York open reversal 1 (ideas of strategies that are switched off).

| UTC | Times | Strategy | Side | Refused by | Reason (first in the row) |
|---|---|---|---|---|---|
| 00:00:00 | 2 | STP structural | buy | own checks | not the first direction: unowned: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 00:00:00 | 1 | STP structural | sell | own checks | not the first direction: unowned: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 00:01:17 | 1 | direct price movement | sell | own checks | not ready, paused or an old quote |
| 00:01:27 | 1 | direct price movement | buy | own checks | not ready, paused or an old quote |
| 00:05:00 to 00:09:07 | 7 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:05:01 | 1 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 00:05:03 | 1 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 00:34:15 to 00:35:19 | 2 | level reversal | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 00:42:17 to 01:01:17 | 3 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 00:42:37 to 01:01:12 | 3 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 00:45:00 | 2 | range trade | buy | own checks | regime RANGING 12756.5-12802.6: the entry 12773.7 is past the band at the bottom (rejected at the bottom Moderate 12755.5-12765.8 (hourly swing low 12755.5) (Tue 00:40, test 7)): at or above the inner zone Major 12773.5-12782.8 (daily pivot 12776.3): chasing after the rejection |
| 00:50:44 to 01:01:04 | 10 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 01:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 01:08:22 to 01:16:04 | 2 | level reversal | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 01:30:00 | 1 | level reversal | sell | own checks | regime RANGING 12756.5-12802.6: the entry 12763.1 is past the band (own level 12773.5 in Major 12773.5-12782.8 (daily pivot 12776.3), the latest edge event not at the top (the latest is testing at the bottom (Tue 01:15)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): below the bottom edge zone Moderate 12755.5-12765.8 (hourly swing low 12755.5), its near side 12765.8: chasing after the rejection |
| 02:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 02:20:00 to 02:35:00 | 2 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 02:48:12 | 1 | EMA pullback | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 03:12:06 to 03:30:08 | 2 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:25:02 to 03:40:39 | 2 | range trade | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:50:00 to 04:00:00 | 2 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:51:00 | 1 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 03:51:40 | 1 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 04:00:00 to 04:05:00 | 2 | level reversal | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12759.3 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 03:35, test 2)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5): chasing after the rejection |
| 04:05:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 04:20:00 to 04:37:55 | 2 | slow grind | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 04:32:12 to 04:30:00 | 2 | range trade | sell | own checks | regime RANGING 12748.7-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 03:35) |
| 04:47:42 to 05:16:54 | 4 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 04:48:43 to 05:27:10 | 6 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 05:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 05:20:13 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 06:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 06:10:11 to 06:10:51 | 3 | direct price movement | sell | movement | the down movement is stopped since 03:50 UTC (exhaustion: a failed extension after 12749.6 with momentum contracting); no fresh evidence that it has resumed |
| 06:10:43 to 06:10:51 | 2 | direct price movement | buy | movement | counter-trend against Daily and H4: 11.3 pips of hourly room to Major zone 12773.5-12782.8, 18.0 needed (1.5 x its 12.0-pip stop) |
| 06:30:04 | 1 | range trade | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12757.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 03:35, test 2)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5): chasing after the rejection |
| 06:45:03 to 07:56:26 | 51 | STP structural | sell | own checks | not an entry of the movement: first direction (section 7): approach undetermined; none qualifies |
| 06:56:57 | 1 | range trade | buy | movement | counter-trend against Daily and H4: 5.1 pips of hourly room to Moderate zone 12755.5-12765.8, 18.0 needed (1.5 x its 12.0-pip stop) |
| 07:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 07:14:30 | 1 | level reversal | buy | movement | counter-trend against Daily and H4: 0.8 pips of hourly room to Moderate zone 12755.5-12765.8, 28.4 needed (1.5 x its 18.9-pip stop) |
| 07:14:41 to 07:14:44 | 2 | direct price movement | buy | movement | a crossing alone: nothing yet supports a up movement (movement unresolved: the 5-minute structure reads mixed (the down leg not confirmed now) (inside the hourly range)) |
| 07:14:43 | 1 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement unresolved: the 5-minute structure reads mixed (the down leg not confirmed now) (inside the hourly range)) |
| 07:15:22 | 1 | level reversal | buy | movement | counter-trend against Daily and H4: 16.5 pips of hourly room to Major zone 12773.5-12782.8, 31.8 needed (1.5 x its 21.2-pip stop) |
| 07:20:51 | 1 | direct price movement | sell | own checks | not ready, paused or an old quote |
| 07:21:04 | 1 | direct price movement | buy | own checks | not ready, paused or an old quote |
| 07:25:00 | 1 | level reversal | buy | movement | the current chart price no longer reaches the entry trigger |
| 07:40:05 to 07:57:21 | 2 | level reversal | buy | entry filter | counter-trend tiring: a buy against the hourly emerging trend down: hourly MACD 35/45/30 histogram -0.56 at the 06:00 candle, -0.36 at the 05:00 candle before: not shrinking, the trend is not tiring; the 5-minute MACD 35/45/30 histogram -0.30 at the 07:35 candle is not above zero: refused |
| 07:57:21 | 1 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 08:00:06 | 1 | level reversal | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 08:05:00 to 08:30:00 | 2 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 08:05:00 | 2 | range trade | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12765.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 08:00, test 1)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5 (former support, now resistance)): chasing after the rejection |
| 08:10:01 to 08:35:00 | 6 | range trade | sell | own checks | regime RANGING 12748.7-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 08:00) |
| 08:15:00 | 1 | level reversal | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12765.5 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 08:00, test 1)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5 (former support, now resistance)): chasing after the rejection |
| 09:16:25 | 1 | slow grind | buy | movement | counter-trend against Daily and H4: 10.2 pips of hourly room to hourly Bollinger upper 12792.0, 22.5 needed (1.5 x its 15.0-pip stop) |
| 09:25:16 to 09:35:10 | 2 | level reversal | sell | movement | the down movement is stopped since 08:00 UTC (range rejection: rejected at the range bottom, furthest 12748.7); no fresh evidence that it has resumed |
| 09:38:17 to 09:40:00 | 7 | direct price movement | sell | movement | the down movement is stopped since 08:00 UTC (range rejection: rejected at the range bottom, furthest 12748.7); no fresh evidence that it has resumed |
| 09:38:20 to 09:40:06 | 7 | direct price movement | buy | movement | 2.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) is less than half of its 12.0-pip stop |
| 09:49:16 | 1 | slow grind | buy | movement | counter-trend against Daily and H4: 12.8 pips of hourly room to hourly Bollinger upper 12791.7, 22.5 needed (1.5 x its 15.0-pip stop) |
| 10:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 10:00:00 | 1 | level reversal | buy | own checks | regime RANGING 12741.8-12802.6: the entry 12784.2 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 08:00, test 1)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5): chasing after the rejection |
| 10:18:20 to 10:20:00 | 4 | range trade | sell | own checks | regime RANGING 12741.8-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 08:00) |
| 10:50:01 | 1 | level reversal | sell | movement | the down movement is stopped since 08:00 UTC (range rejection: rejected at the range bottom, furthest 12748.7); no fresh evidence that it has resumed |
| 10:50:12 to 11:09:56 | 11 | direct price movement | sell | movement | the down movement is stopped since 08:00 UTC (range rejection: rejected at the range bottom, furthest 12748.7); no fresh evidence that it has resumed |
| 10:52:06 to 10:54:49 | 5 | direct price movement | buy | movement | the up movement is stopped since 10:50 UTC (exhaustion: a failed extension after 12786.6 with momentum contracting); no fresh evidence that it has resumed |
| 10:55:41 to 10:56:30 | 3 | direct price movement | buy | movement | counter-trend against Daily and H4: 8.4 pips of hourly room to hourly Bollinger upper 12788.1, 18.0 needed (1.5 x its 12.0-pip stop) |
| 11:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 11:09:42 to 11:31:19 | 3 | direct price movement | buy | movement | counter-trend against Daily and H4: 8.7 pips of hourly room to Moderate zone 12789.1-12789.2, 18.0 needed (1.5 x its 12.0-pip stop) |
| 11:10:01 to 11:16:54 | 4 | direct price movement | buy | movement | the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12786.6 held; range rotation down toward the range bottom 12741.8; the range bottom is already reached (Market Intelligence's latest edge event: rejected, test 1, 08:00 UTC) |
| 11:10:03 to 11:16:19 | 3 | direct price movement | sell | movement | the movement's destination, the range bottom 12741.8, is already reached |
| 11:20:00 to 11:45:00 | 2 | level reversal | buy | own checks | regime RANGING 12741.8-12802.6: the entry 12783.2 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 08:00, test 1)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5): chasing after the rejection |
| 11:31:19 | 1 | direct price movement | sell | own checks | flat: consolidation; hourly range: no confirmed rejection at its top is its latest edge event |
| 11:50:00 | 1 | level reversal | buy | own checks | regime RANGING 12741.8-12802.6: the entry 12791 is past the band at the bottom (own level 12782.8 in Major 12773.5-12782.8 (daily pivot 12776.3), the latest edge event not at the bottom (the latest is testing at the top (Tue 11:45)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): at or above the inner zone Moderate 12789.1-12789.2 (London session high (so far) 12789.2): chasing after the rejection |
| 12:00:02 | 1 | level reversal | buy | movement | the movement's destination, the range top 12802.6, is already reached |
| 12:00:04 to 12:40:48 | 147 | STP structural | sell | own checks | not an entry of the movement: first direction (section 7): approach undetermined; none qualifies |
| 12:10:00 | 1 | level reversal | buy | movement | the current chart price no longer reaches the entry trigger |
| 12:11:00 | 1 | range trade | sell | movement | 5.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) is less than half of its 12.0-pip stop |
| 12:15:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 12:19:58 | 1 | EMA pullback | buy | movement | the movement's destination, the range top 12802.6, is already reached |
| 12:41:05 to 13:17:02 | 163 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet) |
| 12:41:07 to 12:50:42 | 141 | direct price movement | buy | movement | the movement's destination, the range top 12802.6, is already reached |
| 12:45:00 | 1 | Bollinger bounce | sell | own checks | BOLLINGER_BOUNCE_PLANNER_ZONES: the pierce candle's high 12800.4 is not inside the zone of a SELL plan labelled "countertrend reversal" live at the pierce and now (live now: BUY STP-GBPUSD-20261218-0745-102 12740.7-12750 (countertrend reversal); SELL STP-GBPUSD-20261222-1200-133 12792.9-12803.9 (corrective reversal); BUY STP-GBPUSD-20261222-1215-134 12792.9-12803.9 (countertrend reversal)) |
| 12:53:39 to 13:17:03 | 21 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (level reversal) |
| 12:58:22 | 1 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 13:00:00 to 13:05:00 | 2 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 13:00:00 to 13:15:00 | 2 | range trade | sell | movement | 1.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) is less than half of its 12.0-pip stop |
| 13:04:53 | 1 | direct price movement | buy | own checks | not ready, paused or an old quote |
| 13:04:53 | 1 | direct price movement | sell | own checks | not ready, paused or an old quote |
| 13:00:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12802.6: the entry 12782.5 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 12:55, test 1)): at or below the inner zone Major 12773.5-12782.8 (daily pivot 12776.3): chasing after the rejection |
| 13:20:00 | 1 | level reversal | buy | own checks | regime RANGING 12741.8-12802.6: the entry 12803.9 is past the band (own level 12782.8 in Major 12773.5-12782.8 (daily pivot 12776.3), the latest edge event not at the bottom (the latest is rejected at the top (Tue 13:10)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): above the top edge zone Major 12792.9-12803.9 (weekly pivot 12800.0), its near side 12792.9: chasing after the rejection |
| 13:30:04 | 1 | range trade | sell | movement | 1.2 pips to hourly up trend's protecting level (the hourly classifier) 12802.6 is less than half of its 12.0-pip stop |
| 13:35:00 | 1 | Bollinger bounce | sell | own checks | BOLLINGER_BOUNCE_PLANNER_ZONES: the pierce candle's high 12813.1 is not inside the zone of a SELL plan labelled "countertrend reversal" live at the pierce and now (live now: none) |
| 13:42:14 | 1 | slow grind | buy | movement | counter-trend against Daily and H4: 0.0 pips of hourly room to hourly Bollinger upper 12799.9, 22.5 needed (1.5 x its 15.0-pip stop) |
| 13:55:36 to 14:18:06 | 32 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet) |
| 13:56:01 | 1 | direct price movement | buy | own checks | near or beyond the directional hourly Bollinger band |
| 14:00:00 to 15:00:00 | 3 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 14:00:09 to 14:41:17 | 42 | direct price movement | buy | movement | the movement's destination, the range top 12802.6, is already reached |
| 14:05:00 | 1 | Bollinger bounce | sell | own checks | BOLLINGER_BOUNCE_PLANNER_ZONES: the pierce candle's high 12803.5 is not inside the zone of a SELL plan labelled "countertrend reversal" live at the pierce and now (live now: BUY STP-GBPUSD-20261222-1215-134 12792.9-12803.9 (countertrend reversal)) |
| 14:23:18 to 15:18:49 | 21 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: a failed-extension swing; no confirmed structure yet) |
| 14:25:39 | 1 | slow grind | buy | movement | the movement's destination, the range top 12802.6, is already reached |
| 14:57:02 to 15:19:03 | 3 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 15:10:00 | 1 | level reversal | buy | own checks | regime RANGING 12741.8-12802.6: the buy at its own level 12792.9 is in or beyond the top edge zone Major 12792.9-12803.9 (weekly pivot 12800.0) (own level 12792.9 in Major 12792.9-12803.9 (weekly pivot 12800.0), the latest edge event not at the bottom (the latest is testing at the top (Tue 13:55)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): no room to the opposite edge: chasing after the rejection |
| 15:20:17 to 15:30:01 | 3 | direct price movement | sell | own checks | flat: consolidation; hourly range: no confirmed rejection at its top is its latest edge event |
| 15:20:19 to 15:30:00 | 3 | direct price movement | buy | own checks | flat: consolidation; hourly range: no confirmed rejection at its bottom is its latest edge event |
| 15:35:55 | 1 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 15:44:58 | 1 | direct price movement | sell | movement | the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12793.6 held; range rotation up toward the range top 12802.6; the range top is already reached (Market Intelligence's latest edge event: testing, test 1, 13:55 UTC) |
| 15:48:02 to 16:17:55 | 3 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 16:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 16:10:00 | 1 | range trade | sell | movement | the range trade's own target, the opposite Bollinger band (12789.1), is already reached |
| 16:15:55 to 16:37:27 | 2 | slow grind | sell | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 16:20:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12802.6: the entry 12782.3 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12773.5-12782.8 (daily pivot 12776.3): chasing after the rejection |
| 16:52:28 to 16:55:10 | 2 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 16:54:55 to 16:55:00 | 4 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 16:54:56 to 17:02:23 | 7 | direct price movement | sell | movement | 5.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) is less than half of its 12.0-pip stop |
| 16:59:18 to 17:02:23 | 3 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 17:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 17:15:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12813.1: the entry 12780.5 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12773.5-12782.8 (daily pivot 12776.3): chasing after the rejection |
| 17:40:18 to 17:45:25 | 2 | level reversal | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 17:50:11 to 17:50:13 | 2 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 17:50:11 to 17:51:23 | 4 | direct price movement | sell | movement | 1.5 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) is less than half of its 12.0-pip stop |
| 17:51:09 to 17:51:27 | 3 | direct price movement | buy | movement | the up movement is stopped since 16:05 UTC (range rejection: rejected at the range top, furthest 12803.9); no fresh evidence that it has resumed |
| 17:55:00 to 18:02:53 | 2 | level reversal | buy | movement | the up movement is stopped since 16:05 UTC (range rejection: rejected at the range top, furthest 12803.9); no fresh evidence that it has resumed |
| 18:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 18:43:29 to 19:08:27 | 2 | slow grind | buy | movement | the up movement is stopped since 16:05 UTC (range rejection: rejected at the range top, furthest 12803.9); no fresh evidence that it has resumed |
| 18:40:00 | 1 | level reversal | buy | own checks | regime RANGING 12741.8-12813.1: the entry 12794.9 is past the band at the bottom (own level 12782.8 in Major 12773.5-12782.8 (daily pivot 12776.3), the latest edge event not at the bottom (the latest is rejected at the top (Tue 16:05)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): at or above the inner zone Major 12792.9-12803.9 (weekly pivot 12800.0): chasing after the rejection |
| 19:00:02 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 19:30:33 to 19:46:48 | 21 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet) |
| 19:30:41 to 19:31:04 | 2 | direct price movement | buy | movement | the up movement is stopped since 16:05 UTC (range rejection: rejected at the range top, furthest 12803.9); no fresh evidence that it has resumed |
| 19:33:01 to 19:46:51 | 19 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (level reversal) |
| 19:36:59 to 19:40:18 | 2 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 20:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 20:09:03 to 20:25:36 | 2 | direct price movement | sell | own checks | flat: consolidation; hourly range: the bid 12791.9 is back past the rejection close 12787.9 |
| 20:09:03 to 20:25:37 | 2 | direct price movement | buy | own checks | flat: consolidation; hourly range: no confirmed rejection at its bottom is its latest edge event |
| 20:13:31 | 1 | slow grind | buy | common rules | opposite an open position: 1 sell trade(s) open (level reversal) |
| 20:15:00 | 1 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 1 sell trade(s) open (level reversal) |
| 20:25:28 | 1 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 20:30:05 to 20:57:40 | 4 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 20:30:06 to 20:58:00 | 3 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 20:40:34 to 20:45:59 | 2 | level reversal | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 20:50:00 to 20:55:00 | 4 | range trade | buy | own checks | regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 20:55:01 | 1 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |

## Rebuild, 23 December: every refusal

520 refusals in 150 rows. Not listed: Bollinger bounce 5m 150, session sweep 3 (ideas of strategies that are switched off).

| UTC | Times | Strategy | Side | Refused by | Reason (first in the row) |
|---|---|---|---|---|---|
| 00:00:00 | 1 | STP structural | sell | own checks | not the first direction: unowned: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 00:00:00 | 1 | STP structural | buy | own checks | not the first direction: unowned: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 00:00:38 | 1 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 00:01:42 to 01:00:01 | 4 | level reversal | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 00:05:00 to 00:19:16 | 12 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:15:03 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 00:21:03 to 00:55:39 | 4 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 00:21:03 to 00:48:40 | 4 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 00:50:41 | 1 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 01:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 01:07:53 to 01:30:00 | 6 | range trade | buy | own checks | regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 01:15:12 to 02:01:38 | 3 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 01:20:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12813.1: the entry 12781.4 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12773.5-12783.5 (daily pivot 12783.5): chasing after the rejection |
| 01:31:20 to 01:50:48 | 2 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 01:50:59 to 02:20:22 | 5 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |
| 01:51:55 to 02:28:39 | 6 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 02:00:01 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 02:27:38 | 1 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 02:45:04 to 03:00:00 | 2 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 02:50:00 to 04:35:00 | 6 | level reversal | sell | own checks | regime RANGING 12741.8-12813.1: the entry 12778.2 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection |
| 03:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 03:02:29 to 03:05:00 | 4 | range trade | buy | own checks | regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 03:17:38 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:48:43 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:50:00 to 04:05:00 | 2 | level reversal | sell | own checks | regime RANGING 12741.8-12813.1: the entry 12774 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection; the same rejection of 12779.5 was refused at Wed 23 Dec 03:20 GMT as chasing (entry 12777.5, limit 12783.5): the entry 12774 is at or below that limit; a regime change does not authorise a less favourable entry (LEVEL_REVERSAL_CHASE_LIMIT_KEPT) |
| 04:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 04:25:02 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 05:05:00 to 05:10:00 | 2 | Bollinger bounce | buy | own checks | regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05); BOLLINGER_BOUNCE_PLANNER_ZONES: the pierce candle's low 12760 is not inside the zone of a BUY plan labelled "countertrend reversal" live at the pierce and now (live now: SELL STP-GBPUSD-20261223-0245-142 12772.8-12783.5 (countertrend reversal); BUY STP-GBPUSD-20261223-0400-143 12740.7-12750 (corrective reversal)) |
| 05:49:56 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:53:38 to 05:55:52 | 2 | EMA pullback | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:55:52 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 06:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 06:00:05 to 06:25:00 | 5 | range trade | buy | own checks | regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 06:07:20 | 1 | EMA pullback | sell | movement | 4.8 pips to the Major zone 12740.7-12750 (previous day low 12741.8) is less than half of its 12.0-pip stop |
| 06:25:00 to 06:30:00 | 2 | Bollinger bounce | buy | own checks | regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05); BOLLINGER_BOUNCE_PLANNER_ZONES: the pierce candle's low 12755.4 is not inside the zone of a BUY plan labelled "countertrend reversal" live at the pierce and now (live now: SELL STP-GBPUSD-20261223-0245-142 12772.8-12783.5 (countertrend reversal); BUY STP-GBPUSD-20261223-0400-143 12740.7-12750 (corrective reversal)) |
| 06:38:30 to 06:41:31 | 88 | direct price movement | buy | movement | the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12765.6 held; range rotation down toward the range bottom 12741.8, away from the top after its rejection (test 1) |
| 06:38:30 to 06:56:07 | 3 | direct price movement | sell | own checks | near or beyond the directional hourly Bollinger band |
| 06:55:02 | 1 | direct price movement | buy | own checks | flat: consolidation; hourly range: no confirmed rejection at its bottom is its latest edge event |
| 07:00:00 to 07:15:01 | 2 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 07:18:58 to 07:35:00 | 6 | range trade | sell | own checks | regime RANGING 12741.8-12797: the entry 12765.2 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection |
| 07:22:45 | 1 | slow grind | buy | movement | the movement's destination, the range top 12797, is already reached |
| 07:34:48 | 1 | direct price movement | sell | movement | the down movement is stopped since 07:05 UTC (failed passage: failed passage at turning_low 12763.9); no fresh evidence that it has resumed |
| 07:39:06 to 08:00:05 | 8 | direct price movement | buy | movement | the movement's destination, the range top 12797, is already reached |
| 07:35:00 to 08:05:00 | 2 | level reversal | sell | own checks | regime RANGING 12741.8-12797: the entry 12763.3 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection |
| 07:42:02 to 08:00:06 | 7 | direct price movement | sell | movement | the down movement is stopped since 07:40 UTC (failed premise: the protected M5 swing 12762.4 was closed through); no fresh evidence that it has resumed |
| 07:45:00 to 08:30:00 | 3 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0745-145 (design section 1: superseded plans are never entered) |
| 07:45:03 to 08:19:16 | 14 | STP structural | sell | own checks | not an entry of the movement: first direction (section 7): approach undetermined; none qualifies |
| 08:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 08:00:00 | 2 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is none (design section 1: superseded plans are never entered) |
| 08:10:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12797: the entry 12755.4 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection; the same rejection of 12772.8 was refused at Wed 23 Dec 08:05 GMT as chasing (entry 12759.2, limit 12783.5): the entry 12755.4 is at or below that limit; a regime change does not authorise a less favourable entry (LEVEL_REVERSAL_CHASE_LIMIT_KEPT) |
| 08:15:10 | 1 | range trade | buy | own checks | regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 08:25:00 | 2 | range trade | buy | own checks | regime RANGING 12741.8-12797: the entry 12759.1 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (previous day low 12741.8) (Wed 08:20, test 1)): at or above the inner zone Major 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 08:33:03 to 08:40:49 | 10 | direct price movement | buy | movement | counter-trend against Daily and H4: 9.9 pips of hourly room to Major zone 12772.8-12783.5, 18.0 needed (1.5 x its 12.0-pip stop) |
| 08:33:06 to 08:40:49 | 9 | direct price movement | sell | movement | the down movement is stopped since 08:20 UTC (range rejection: rejected at the range bottom, furthest 12750.4); no fresh evidence that it has resumed |
| 08:35:00 to 08:55:00 | 3 | level reversal | buy | own checks | regime RANGING 12741.8-12797: the entry 12762.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (previous day low 12741.8) (Wed 08:20, test 1)): at or above the inner zone Major 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 08:57:14 to 09:12:29 | 6 | STP structural | sell | own checks | temporarily refused: the down movement is stopped since 08:20 UTC (range rejection: rejected at the range bottom, furthest 12750.4); no fresh evidence that it has resumed |
| 09:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 09:00:00 to 09:05:00 | 2 | level reversal | buy | own checks | regime RANGING 12741.8-12797: the entry 12775.4 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (previous day low 12741.8) (Wed 08:20, test 1)): at or above the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 09:20:37 to 09:25:00 | 4 | range trade | sell | own checks | regime RANGING 12741.8-12797: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Wed 08:20) |
| 09:41:25 | 1 | direct price movement | sell | own checks | the unused up break of 09:05 UTC comes first |
| 09:41:30 | 1 | level reversal | sell | movement | the down movement is stopped since 08:20 UTC (range rejection: rejected at the range bottom, furthest 12750.4); no fresh evidence that it has resumed |
| 09:57:24 | 1 | slow grind | sell | common rules | opposite an open position: 1 buy trade(s) open (direct price movement) |
| 09:57:24 | 1 | level reversal | sell | common rules | opposite an open position: 1 buy trade(s) open (direct price movement) |
| 10:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 10:36:27 | 1 | slow grind | sell | common rules | opposite an open position: 1 buy trade(s) open (direct price movement) |
| 10:45:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12797: the entry 12761.1 is past the band at the top (own level 12772.8 in Major 12772.8-12783.5 (daily pivot 12783.5), the latest edge event not at the top (the latest is rejected at the bottom (Wed 08:20)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): at or below the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 10:55:00 | 1 | level reversal | sell | own checks | regime RANGING 12741.8-12797: the entry 12759.6 is past the band at the top (own level 12772.8 in Major 12772.8-12783.5 (daily pivot 12783.5), the latest edge event not at the top (the latest is rejected at the bottom (Wed 08:20)) (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE)): at or below the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection; the same rejection of 12772.8 was refused at Wed 23 Dec 10:45 GMT as chasing (entry 12761.1, limit 12763.9): the entry 12759.6 is at or below that limit; a regime change does not authorise a less favourable entry (LEVEL_REVERSAL_CHASE_LIMIT_KEPT) |
| 11:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 11:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0245-142 (design section 1: superseded plans are never entered) |
| 11:13:58 | 1 | slow grind | sell | movement | the down movement is stopped since 08:20 UTC (range rejection: rejected at the range bottom, furthest 12750.4); no fresh evidence that it has resumed |
| 11:27:26 to 11:48:49 | 3 | level reversal | sell | movement | the movement's destination, the range bottom 12741.8, is already reached |
| 12:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 12:00:00 | 2 | range trade | buy | own checks | regime RANGING 12750.4-12797: the entry 12757.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750.4 (previous day low 12741.8) (Wed 11:55, test 2)): at or above the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 12:03:58 to 12:43:57 | 36 | direct price movement | buy | movement | the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12764.3 held; range rotation down toward the range bottom 12750.4; the range bottom is already reached (Market Intelligence's latest edge event: rejected, test 2, 11:55 UTC) |
| 12:04:11 to 12:43:56 | 35 | direct price movement | sell | movement | the down movement is stopped since 11:55 UTC (range rejection: rejected at the range bottom, furthest 12751.5); no fresh evidence that it has resumed |
| 12:00:00 to 12:10:00 | 3 | level reversal | buy | own checks | regime RANGING 12750.4-12797: the entry 12756.6 is past the band at the bottom (rejected at the bottom Major 12740.7-12750.4 (previous day low 12741.8) (Wed 11:55, test 2)): at or above the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 12:15:01 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0745-145 (design section 1: superseded plans are never entered) |
| 12:15:01 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 12:31:20 | 1 | slow grind | sell | movement | the down movement is stopped since 11:55 UTC (range rejection: rejected at the range bottom, furthest 12751.5); no fresh evidence that it has resumed |
| 12:45:00 | 1 | level reversal | buy | own checks | regime RANGING 12750.4-12797: the entry 12762.1 is past the band at the bottom (rejected at the bottom Major 12740.7-12750.4 (previous day low 12741.8) (Wed 11:55, test 2)): at or above the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 12:52:05 to 12:52:39 | 3 | direct price movement | sell | movement | the down movement is stopped since 12:50 UTC (exhaustion: a failed extension after 12751.5 with momentum contracting); no fresh evidence that it has resumed |
| 12:52:08 to 12:52:35 | 2 | direct price movement | buy | movement | counter-trend against Daily and H4: 11.7 pips of hourly room to Major zone 12772.8-12783.5, 18.0 needed (1.5 x its 12.0-pip stop) |
| 12:55:02 to 12:55:00 | 2 | range trade | sell | own checks | regime RANGING 12750.4-12797: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Wed 11:55) |
| 13:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 13:00:05 | 1 | direct price movement | buy | own checks | flat: range; 5-minute range: no confirmed rejection at its bottom is its latest edge event |
| 13:00:05 | 1 | direct price movement | sell | own checks | flat: range; 5-minute range: the bid 12759.6 is back past the rejection close 12756.7 |
| 13:10:54 to 13:10:00 | 2 | range trade | sell | own checks | regime AT BARRIER down: the journey has arrived at its destination Major 12754.0-12764.8 (daily S1 12754.0); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 13:15:00 to 13:35:00 | 4 | level reversal | sell | own checks | regime AT BARRIER down: the journey has arrived at its destination Major 12754.0-12764.8 (daily S1 12754.0); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 13:49:15 | 1 | EMA pullback | sell | movement | the down movement is stopped since 13:45 UTC (failed passage: failed passage at turning_low 12755.5); no fresh evidence that it has resumed |
| 13:49:15 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 13:49:15 | 1 | direct price movement | sell | movement | the down movement is stopped since 13:45 UTC (failed passage: failed passage at turning_low 12755.5); no fresh evidence that it has resumed |
| 13:45:00 to 14:00:00 | 2 | level reversal | sell | own checks | regime AT BARRIER down: the journey has arrived at its destination Major 12740.7-12750.4 (previous day low 12741.8); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 14:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 14:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 14:00:23 | 1 | range trade | buy | movement | counter-trend against Daily and H4: 4.5 pips of hourly room to hourly range lower 12750.4, 18.0 needed (1.5 x its 12.0-pip stop) |
| 14:30:05 | 1 | slow grind | sell | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 14:45:00 | 1 | level reversal | sell | own checks | regime AT BARRIER down: the journey has arrived at its destination Major 12740.7-12750.4 (previous day low 12741.8); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 14:51:55 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 15:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 15:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-1500-150 (design section 1: superseded plans are never entered) |
| 15:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 15:15:14 to 15:44:45 | 2 | slow grind | sell | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 16:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 16:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-1400-149 (design section 1: superseded plans are never entered) |
| 16:04:13 | 1 | direct price movement | buy | own checks | the unused down break of 13:55 UTC comes first |
| 16:04:16 to 16:17:19 | 3 | direct price movement | sell | movement | 3.0 pips to the Major zone 12726.7-12734.8 (historical daily swing high 12728.0 (former resistance, now support)) is less than half of its 12.0-pip stop |
| 16:05:27 | 1 | direct price movement | buy | own checks | flat: consolidation; no valid range |
| 16:05:28 | 1 | direct price movement | sell | own checks | flat: consolidation; no valid range |
| 16:05:41 to 16:23:26 | 3 | level reversal | buy | entry filter | counter-trend tiring: a buy against the hourly established down trend down: hourly MACD 35/45/30 histogram -1.45 at the 15:00 candle, -1.21 at the 14:00 candle before: not shrinking, the trend is not tiring; the 5-minute MACD 35/45/30 histogram -0.38 at the 16:00 candle is not above zero: refused |
| 16:15:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 16:17:19 to 16:17:32 | 2 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 16:31:21 to 16:37:03 | 2 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 16:53:13 | 1 | range trade | sell | common rules | range trade already has 1 trade(s) open (at most 1) |
| 16:53:13 to 17:03:35 | 2 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 16:55:41 | 1 | direct price movement | buy | common rules | opposite an open position: 3 sell trade(s) open (level reversal, range trade, slow grind) |
| 17:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 17:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 17:02:18 | 1 | direct price movement | sell | movement | the down movement is stopped since 16:55 UTC (failed premise: the protected M5 swing 12741.3 was closed through); no fresh evidence that it has resumed |
| 17:11:05 to 17:25:31 | 9 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 17:12:56 to 17:14:41 | 6 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet) |
| 17:25:14 to 17:25:20 | 2 | direct price movement | sell | movement | the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12739.5 held; temporary correction within the hourly 'established down trend' |
| 17:35:23 to 18:01:02 | 2 | slow grind | buy | common rules | slow grind already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 17:36:08 to 18:18:32 | 5 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 17:50:06 | 1 | range trade | sell | movement | the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12739.5 held; temporary correction within the hourly 'established down trend' |
| 18:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 18:41:50 to 18:46:01 | 2 | direct price movement | sell | own checks | flat: consolidation; no valid range |
| 18:41:50 to 18:46:01 | 2 | direct price movement | buy | own checks | flat: consolidation; no valid range |
| 18:50:12 to 18:51:49 | 6 | direct price movement | buy | common rules | opposite an open position: 1 sell trade(s) open (slow grind) |
| 18:50:19 to 19:02:38 | 18 | direct price movement | sell | movement | the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12739.5 held; temporary correction within the hourly 'established down trend' |
| 18:54:37 to 19:02:39 | 13 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 19:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 19:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 19:05:03 | 1 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 19:20:00 to 19:37:26 | 2 | slow grind | buy | common rules | slow grind already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 19:27:09 to 19:40:48 | 2 | direct price movement | sell | own checks | flat: consolidation; no valid range |
| 19:27:09 to 19:44:24 | 2 | direct price movement | buy | own checks | flat: consolidation; no valid range |
| 19:55:00 to 20:15:48 | 3 | range trade | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 20:00:00 | 1 | STP structural | buy | own checks | not the first direction: reversal: not opened by STP structural; a reversal is a Bollinger bounce's or a level reversal's (STP_FIRST_DIRECTION_ONLY) |
| 20:02:34 | 1 | slow grind | sell | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 20:02:38 | 1 | level reversal | sell | common rules | level reversal already has 1 trade(s) open (at most 1) |
| 20:14:02 to 20:15:04 | 3 | direct price movement | buy | common rules | opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 20:14:32 to 20:14:37 | 2 | direct price movement | sell | movement | a crossing alone: nothing yet supports a down movement (movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet) |
| 20:15:48 | 1 | level reversal | buy | common rules | level reversal already has 1 trade(s) open (at most 1); opposite an open position: 2 sell trade(s) open (level reversal, slow grind) |
| 20:30:01 to 20:59:07 | 7 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 20:30:27 | 1 | slow grind | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 20:30:28 to 20:36:41 | 2 | level reversal | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 20:40:38 to 20:55:23 | 2 | range trade | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 20:58:55 | 1 | direct price movement | sell | own checks | outside trading hours or mandatory safety refusal |
| 20:58:57 | 1 | direct price movement | buy | own checks | outside trading hours or mandatory safety refusal |

## Baseline, 22 December: every refusal

166 refusals in 78 rows. Not listed: Bollinger bounce 5m 154, breakout 2, Asian range breakout 5, session sweep 4, New York open reversal 1 (ideas of strategies that are switched off).

| UTC | Times | Strategy | Side | Refused by | Reason (first in the row) |
|---|---|---|---|---|---|
| 00:00:00 to 00:15:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-0000-128 (design section 1: superseded plans are never entered) |
| 00:00:03 to 00:09:07 | 13 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:00:03 to 00:14:36 | 8 | STP structural | buy | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:45:00 | 2 | range trade | buy | own checks | regime RANGING 12756.5-12802.6: the entry 12773.7 is past the band at the bottom (rejected at the bottom Moderate 12755.5-12765.8 (hourly swing low 12755.5) (Tue 00:40, test 7)): at or above the inner zone Major 12773.5-12782.8 (daily pivot 12776.3): chasing after the rejection |
| 00:50:44 to 01:01:04 | 10 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 01:00:00 to 01:15:01 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-0000-128 (design section 1: superseded plans are never entered) |
| 01:00:00 to 01:02:37 | 5 | STP structural | buy | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 02:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-0200-129 (design section 1: superseded plans are never entered) |
| 02:15:00 to 02:35:00 | 3 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: testing, test 8, 01:15 UTC); continuing through it is a breakout, a different movement) |
| 02:48:12 | 1 | EMA pullback | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: testing, test 8, 01:15 UTC); continuing through it is a breakout, a different movement) |
| 03:12:06 to 03:30:00 | 3 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: testing, test 1, 02:45 UTC); continuing through it is a breakout, a different movement) |
| 03:25:02 to 03:40:00 | 4 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12760.3 held; range rotation down toward the range bottom 12748.7; the range bottom is already reached (Market Intelligence's latest edge event: rejected, test 1, 03:20 UTC)) |
| 03:30:08 | 1 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: rejected, test 1, 03:20 UTC); continuing through it is a breakout, a different movement) |
| 04:20:00 to 04:37:55 | 2 | slow grind | buy | common rules | outside the trading hours 06:00 to 20:30 UK |
| 04:32:12 to 04:30:00 | 2 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: rejected, test 2, 03:35 UTC); continuing through it is a breakout, a different movement); regime RANGING 12748.7-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 03:35) |
| 05:20:13 to 05:20:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: rejected, test 2, 03:35 UTC); continuing through it is a breakout, a different movement) |
| 06:30:04 | 1 | range trade | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12757.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 03:35, test 2)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5): chasing after the rejection |
| 06:45:00 | 1 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261222-0200-129 (zone 12740.7-12750, primary 12773.5): not an entry (sections 3-5) |
| 07:39:18 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 07:42:52 | 1 | slow grind | sell | common rules | opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement unresolved: the 5-minute structure reads unknown (the down leg not confirmed now) |
| 08:05:00 | 2 | range trade | buy | own checks | regime RANGING 12748.7-12802.6: the entry 12765.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (daily S1 12750.0) (Tue 08:00, test 1)): at or above the inner zone Moderate 12755.5-12765.8 (hourly swing low 12755.5 (former support, now resistance)): chasing after the rejection |
| 08:10:01 to 08:35:00 | 6 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12748.7, is already reached (Market Intelligence: rejected, test 1, 08:00 UTC); continuing through it is a breakout, a different movement); regime RANGING 12748.7-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 08:00) |
| 08:19:55 to 08:29:13 | 10 | Momentum | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 08:30:00 to 09:15:00 | 3 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-0830-132 (design section 1: superseded plans are never entered) |
| 08:30:00 to 09:15:00 | 3 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261222-0200-129: not an independent opportunity (SQ-4) |
| 08:54:17 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 09:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is none (design section 1: superseded plans are never entered) |
| 09:24:28 | 1 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 09:49:16 | 1 | slow grind | buy | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 10:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261222-0200-129: not an independent opportunity (SQ-4) |
| 10:18:20 to 10:20:10 | 3 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12741.8, is already reached (Market Intelligence: rejected, test 1, 08:00 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 08:00) |
| 10:18:47 to 10:48:51 | 2 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 10:20:00 | 1 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12768.3 held; range rotation up toward the range top 12802.6, away from the bottom after its rejection (test 1)); regime RANGING 12741.8-12802.6: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Tue 08:00) |
| 11:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261222-0200-129: not an independent opportunity (SQ-4) |
| 11:25:34 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 12:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is none (design section 1: superseded plans are never entered) |
| 12:11:00 | 1 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 5.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.4)) |
| 12:11:19 to 13:11:20 | 3 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 12:15:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1215-134 (design section 1: superseded plans are never entered) |
| 12:15:00 | 1 | STP structural | buy | own checks | not an entry of the movement: alternative for movement SELL STP-GBPUSD-20261222-1200-133 (zone 12792.9-12803.9, primary 12782.8): not an entry (sections 3-5) |
| 12:19:58 | 1 | EMA pullback | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12802.6, is already reached (Market Intelligence: testing, test 1, 11:45 UTC); continuing through it is a breakout, a different movement) |
| 12:45:00 | 1 | Bollinger bounce | sell | own checks | its switch STRATEGY_BOLLINGER_BOUNCE is off |
| 12:51:03 to 12:50:00 | 2 | level reversal | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 4.2 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 21.3 pips: below the 0.5 reference (rounded R:R 0.2)) |
| 13:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1300-135 (design section 1: superseded plans are never entered) |
| 13:00:00 to 13:15:00 | 2 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.4 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 13:15:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is none (design section 1: superseded plans are never entered) |
| 13:27:04 | 1 | Momentum | buy | own checks | structure: the movement is beyond its range top destination 12802.6, but the hourly breakout is not confirmed |
| 13:30:04 | 1 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.2 pips to hourly up trend's protecting level (the hourly classifier) 12802.6 against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 13:35:00 to 14:05:00 | 2 | Bollinger bounce | sell | own checks | its switch STRATEGY_BOLLINGER_BOUNCE is off |
| 13:40:00 | 1 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.3 pips to 4-hour invalidation (Market Intelligence) 12805.6 against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 13:58:09 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 14:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: alternative for movement SELL STP-GBPUSD-20261222-1200-133 (zone 12792.9-12803.9, primary 12782.8): not an entry (sections 3-5) |
| 14:25:39 to 14:25:00 | 2 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12802.6, is already reached (Market Intelligence: testing, test 1, 13:55 UTC); continuing through it is a breakout, a different movement) |
| 14:28:30 | 1 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 14:30:00 to 14:45:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1430-136 (design section 1: superseded plans are never entered) |
| 14:45:00 to 15:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: alternative for movement SELL STP-GBPUSD-20261222-1200-133 (zone 12792.9-12803.9, primary 12782.8): not an entry (sections 3-5) |
| 14:51:08 | 1 | slow grind | sell | common rules | opposite an open position: 2 buy trade(s) open (LSR, direct price movement); PMA unresolved: movement developing: a failed-extension swing; no confirmed structure yet |
| 15:12:37 | 1 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 15:25:14 | 1 | level reversal | sell | common rules | opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: a failed-extension swing; no confirmed structure yet |
| 15:25:00 | 1 | level reversal | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12793.6 held; range rotation up toward the range top 12802.6; the range top is already reached (Market Intelligence's latest edge event: testing, test 1, 13:55 UTC)) |
| 15:42:38 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 15:48:02 | 1 | level reversal | sell | common rules | opposite an open position: 2 buy trade(s) open (LSR, direct price movement); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 15:51:25 | 1 | level reversal | sell | common rules | opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 16:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1430-136 (design section 1: superseded plans are never entered) |
| 16:10:00 | 2 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 4.3 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.4)) |
| 16:15:55 to 16:35:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 2.8 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.2)) |
| 16:17:55 | 1 | level reversal | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 0.7 pips to the Major zone 12773.5-12782.8 (daily pivot 12776.3) against its stop 22.1 pips: below the 0.5 reference (rounded R:R 0.0)) |
| 16:37:27 | 1 | slow grind | sell | common rules | opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 16:41:45 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 17:25:41 | 1 | LSR | buy | own checks | structure: the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement |
| 18:15:03 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1215-134 (design section 1: superseded plans are never entered) |
| 18:43:29 to 19:05:00 | 4 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement) |
| 19:00:02 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261222-1430-136: not an independent opportunity (SQ-4) |
| 19:30:02 to 20:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1430-136 (design section 1: superseded plans are never entered) |
| 20:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261222-1430-136: not an independent opportunity (SQ-4) |
| 20:13:31 to 20:10:00 | 2 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement) |
| 20:45:02 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261222-1430-136 (design section 1: superseded plans are never entered) |
| 20:50:00 to 20:55:00 | 4 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |

## Baseline, 23 December: every refusal

203 refusals in 93 rows. Not listed: Bollinger bounce 5m 150, session sweep 3 (ideas of strategies that are switched off).

| UTC | Times | Strategy | Side | Refused by | Reason (first in the row) |
|---|---|---|---|---|---|
| 00:00:05 to 00:19:16 | 12 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:00:05 to 00:12:30 | 10 | STP structural | buy | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 00:15:03 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-0015-140 (design section 1: superseded plans are never entered) |
| 00:50:41 | 1 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 01:07:53 to 01:30:00 | 6 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 01:15:12 | 1 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 2.2 pips to the Major zone 12773.5-12783.5 (daily pivot 12783.5) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 01:16:37 to 01:21:54 | 14 | STP structural | buy | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 01:39:08 to 02:01:38 | 2 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 02:00:01 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-0200-141 (design section 1: superseded plans are never entered) |
| 02:00:00 | 1 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.1 pips to the Major zone 12772.8-12783.5 (daily pivot 12783.5) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 02:36:24 to 03:00:00 | 9 | STP structural | buy | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 02:45:04 to 03:00:00 | 2 | STP structural | sell | own checks | temporarily refused: outside the trading hours 06:00 to 20:30 UK |
| 03:02:29 to 03:05:00 | 4 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12813.1, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12813.1: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 03:17:38 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 03:48:43 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 04:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-0400-143 (design section 1: superseded plans are never entered) |
| 04:25:02 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:05:00 to 05:10:00 | 2 | Bollinger bounce | buy | own checks | its switch STRATEGY_BOLLINGER_BOUNCE is off; regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 05:49:56 | 1 | slow grind | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:53:38 to 05:55:52 | 2 | EMA pullback | sell | common rules | outside the trading hours 06:00 to 20:30 UK |
| 05:55:52 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 06:00:05 to 06:15:00 | 3 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12797, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 06:07:20 | 1 | EMA pullback | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 4.8 pips to the Major zone 12740.7-12750 (previous day low 12741.8) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.4)) |
| 06:25:17 to 06:25:00 | 2 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12765.6 held; range rotation down toward the range bottom 12741.8, away from the top after its rejection (test 1)); regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 06:25:00 to 06:30:00 | 2 | Bollinger bounce | buy | own checks | its switch STRATEGY_BOLLINGER_BOUNCE is off; regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 07:12:45 | 1 | LSR | sell | common rules | opposite an open position: 1 buy trade(s) open (direct price movement); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 07:15:01 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-0715-144 (design section 1: superseded plans are never entered) |
| 07:18:58 to 07:35:00 | 6 | range trade | sell | own checks | regime RANGING 12741.8-12797: the entry 12765.2 is past the band at the top (rejected at the top Major 12792.9-12803.9 (weekly pivot 12800.0) (Tue 16:05, test 1)): at or below the inner zone Major 12772.8-12783.5 (daily pivot 12783.5): chasing after the rejection |
| 07:22:45 to 07:20:00 | 2 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12797, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement) |
| 07:45:00 to 08:30:00 | 3 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0745-145 (design section 1: superseded plans are never entered) |
| 07:45:00 to 08:15:00 | 2 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261223-0715-144 (zone 12754.0-12763.9, primary 12772.8): not an entry (sections 3-5) |
| 07:50:33 | 1 | LSR | buy | own checks | structure: the movement's destination, the range top 12797, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement |
| 08:00:00 | 2 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is none (design section 1: superseded plans are never entered) |
| 08:15:10 | 1 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range top 12797, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12797: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is rejected at the top (Tue 16:05) |
| 08:25:00 | 2 | range trade | buy | own checks | regime RANGING 12741.8-12797: the entry 12759.1 is past the band at the bottom (rejected at the bottom Major 12740.7-12750 (previous day low 12741.8) (Wed 08:20, test 1)): at or above the inner zone Major 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 08:30:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0715-144: not an independent opportunity (SQ-4) |
| 08:30:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-0400-143 (design section 1: superseded plans are never entered) |
| 09:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: alternative for movement SELL STP-GBPUSD-20261223-0245-142 (zone 12772.8-12783.5, primary 12750): not an entry (sections 3-5) |
| 09:04:12 to 09:18:42 | 15 | Momentum | buy | own checks | structure: available reward 11.6 pips to the Major zone 12792.9-12803.2 (weekly pivot 12800.0) against its stop 30.9 pips: below the 0.5 reference (rounded R:R 0.4) |
| 09:20:37 to 09:25:00 | 4 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12741.8, is already reached (Market Intelligence: rejected, test 1, 08:20 UTC); continuing through it is a breakout, a different movement); regime RANGING 12741.8-12797: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Wed 08:20) |
| 09:27:15 | 1 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 09:57:24 to 09:55:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12741.8, is already reached (Market Intelligence: rejected, test 1, 08:20 UTC); continuing through it is a breakout, a different movement) |
| 10:01:14 | 1 | LSR | buy | own checks | structure: available reward 2.2 pips to the Major zone 12772.8-12783.5 (daily pivot 12783.5) against its stop 18.0 pips: below the 0.5 reference (rounded R:R 0.1) |
| 10:36:27 to 10:35:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12741.8, is already reached (Market Intelligence: rejected, test 1, 08:20 UTC); continuing through it is a breakout, a different movement) |
| 11:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0245-142 (design section 1: superseded plans are never entered) |
| 11:13:58 to 11:10:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12741.8, is already reached (Market Intelligence: rejected, test 1, 08:20 UTC); continuing through it is a breakout, a different movement) |
| 11:32:57 to 12:02:58 | 2 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 12:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-1200-148 (design section 1: superseded plans are never entered) |
| 12:00:00 | 2 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: strict 3/3 LH/LL leg intact, protected swing 12764.3 held; range rotation down toward the range bottom 12750.4; the range bottom is already reached (Market Intelligence's latest edge event: rejected, test 2, 11:55 UTC)); regime RANGING 12750.4-12797: the entry 12757.7 is past the band at the bottom (rejected at the bottom Major 12740.7-12750.4 (previous day low 12741.8) (Wed 11:55, test 2)): at or above the inner zone Moderate 12754.0-12763.9 (daily S1 12754.0): chasing after the rejection |
| 12:15:01 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-0745-145 (design section 1: superseded plans are never entered) |
| 12:15:01 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 12:31:20 to 12:30:00 | 2 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12750.4, is already reached (Market Intelligence: rejected, test 2, 11:55 UTC); continuing through it is a breakout, a different movement) |
| 12:43:13 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 12:55:02 | 1 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12750.4, is already reached (Market Intelligence: rejected, test 2, 11:55 UTC); continuing through it is a breakout, a different movement); regime RANGING 12750.4-12797: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Wed 11:55) |
| 12:55:00 | 1 | range trade | sell | own checks | regime RANGING 12750.4-12797: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Wed 11:55) |
| 13:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 13:00:00 | 2 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is none (design section 1: superseded plans are never entered) |
| 13:10:54 | 1 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12757.9 held; temporary correction within the hourly 'established down trend'; within a 4-hour temporary correction of the up trend); regime AT BARRIER down: the journey has arrived at its destination Major 12754.0-12764.8 (daily S1 12754.0); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 13:10:00 | 1 | range trade | sell | own checks | regime AT BARRIER down: the journey has arrived at its destination Major 12754.0-12764.8 (daily S1 12754.0); a trade with the journey into it waits until the journey continues through it (REJECTION_ARRIVED_REFUSAL) |
| 13:15:58 | 1 | LSR | sell | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 13:37:25 to 13:49:15 | 2 | EMA pullback | sell | common rules | opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 13:45:59 | 1 | LSR | buy | own checks | busy: its trade is still open (a signal while busy is dropped, as researched) |
| 13:49:15 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 14:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: superseded: the current BUY plan is STP-GBPUSD-20261223-1200-148 (design section 1: superseded plans are never entered) |
| 14:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-0245-142: not an independent opportunity (SQ-4) |
| 14:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261223-1200-148 (zone 12740.7-12750.4, primary 12754.0): not an entry (sections 3-5) |
| 14:18:05 to 14:30:05 | 3 | slow grind | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 2.2 pips to 4-hour invalidation (Market Intelligence) 12738.8 against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 14:22:06 | 1 | LSR | sell | own checks | structure: available reward 2.8 pips to 4-hour invalidation (Market Intelligence) 12738.8 against its stop 18.0 pips: below the 0.5 reference (rounded R:R 0.2) |
| 14:51:55 | 1 | EMA pullback | sell | own checks | this strategy already had a try in this direction on this candle |
| 14:57:32 to 15:27:33 | 2 | LSR | buy | own checks | structure: available reward 2.8 pips to the Major zone 12740.7-12750.4 (previous day low 12741.8) against its stop 18.0 pips: below the 0.5 reference (rounded R:R 0.2) |
| 15:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-1500-150 (design section 1: superseded plans are never entered) |
| 15:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: behind for movement BUY STP-GBPUSD-20261223-1200-148 (zone 12740.7-12750.4, primary 12754.0): not an entry (sections 3-5) |
| 15:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 15:44:45 | 1 | slow grind | sell | common rules | slow grind already has 1 trade(s) open (at most 1) |
| 16:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261223-1200-148 (zone 12740.7-12750.4, primary 12754.0): not an entry (sections 3-5) |
| 16:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: superseded: the current SELL plan is STP-GBPUSD-20261223-1400-149 (design section 1: superseded plans are never entered) |
| 16:00:40 | 1 | LSR | buy | own checks | structure: available reward 2.5 pips to the Major zone 12740.7-12750.4 (previous day low 12741.8) against its stop 18.0 pips: below the 0.5 reference (rounded R:R 0.1) |
| 16:15:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 16:53:13 | 1 | range trade | sell | common rules | range trade already has 1 trade(s) open (at most 1) |
| 17:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261223-1200-148 (zone 12740.7-12750.4, primary 12754.0): not an entry (sections 3-5) |
| 17:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 17:15:03 | 1 | LSR | buy | own checks | structure: available reward 8.8 pips to the Major zone 12754.0-12764.8 (daily S1 12754.0) against its stop 18.0 pips: below the 0.5 reference (rounded R:R 0.5) |
| 17:35:23 to 18:00:00 | 4 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 6.6 pips to the Major zone 12754.0-12764.8 (daily S1 12754.0) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.4)) |
| 17:50:06 to 17:50:00 | 2 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is up: strict 3/3 HH/HL leg intact, protected swing 12739.5 held; temporary correction within the hourly 'established down trend') |
| 18:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 19:00:00 | 1 | STP structural | sell | own checks | not an entry of the movement: alternative for movement BUY STP-GBPUSD-20261223-1200-148 (zone 12740.7-12750.4, primary 12754.0): not an entry (sections 3-5) |
| 19:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 19:20:00 to 19:35:00 | 4 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 2.0 pips to the Major zone 12754.0-12764.8 (daily S1 12754.0) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 19:55:00 to 20:15:00 | 5 | range trade | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 4.4 pips to the Major zone 12754.0-12764.8 (daily S1 12754.0) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.4)) |
| 20:00:00 | 1 | STP structural | buy | own checks | not an entry of the movement: aligned with movement STP-GBPUSD-20261223-1200-148: not an independent opportunity (SQ-4) |
| 20:10:00 | 1 | range trade | buy | common rules | opposite an open position: 2 sell trade(s) open (direct price movement, slow grind); PMA unresolved: movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet |
| 20:30:27 | 1 | slow grind | buy | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.7 pips to the Major zone 12754.0-12764.8 (daily S1 12754.0) against its stop 15.0 pips: below the 0.5 reference (rounded R:R 0.1)) |
| 20:40:38 to 20:55:23 | 3 | range trade | sell | own checks | PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 1.8 pips to the Major zone 12740.7-12750.4 (previous day low 12741.8) against its stop 12.0 pips: below the 0.5 reference (rounded R:R 0.2)) |
