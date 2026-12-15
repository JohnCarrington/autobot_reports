# LSR and range trade historical investigation (15 Dec 2026): all tables

Companion to lsr_range_trade_historical_investigation_20261215.md. Restriction tables list every profitable trade lost and every losing trade avoided.

## Main tables (all sources, research/replay only, live only)

### LSR: all sources (155 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 155 | 82 | 73 | 0 | 52.9 | 671.0 | 23.0 | -16.6 | 98.0 | 146.4 | 24.7 | 22.9 | 12.0 |

#### Hourly regime (REVERSAL RISK and AT BARRIER apart)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey | 10 | 5 | 5 | 0 | 50.0 | -6.3 | 17.1 | -18.4 | 55.8 | 61.6 | 19.6 | 18.7 | 12.0 |
| AT BARRIER with the journey | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| RANGING / other | 84 | 46 | 38 | 0 | 54.8 | 535.9 | 25.3 | -16.5 | 77.7 | 146.4 | 26.2 | 19.4 | 11.2 |
| REVERSAL RISK: against the exhausted move | 9 | 4 | 5 | 0 | 44.4 | -28.9 | 15.7 | -18.3 | 73.1 | 58.2 | 15.5 | 19.2 | 14.1 |
| REVERSAL RISK: with the exhausted move | 11 | 7 | 4 | 0 | 63.6 | 83.9 | 20.0 | -14.0 | 36.6 | 82.9 | 28.0 | 21.6 | 11.0 |
| against the hourly regime (TREND/EMERGING) | 14 | 6 | 8 | 0 | 42.9 | 113.9 | 41.1 | -16.6 | 49.0 | 129.7 | 32.2 | 22.9 | 14.6 |
| with the hourly regime (TREND/EMERGING) | 23 | 12 | 11 | 0 | 52.2 | -28.4 | 13.4 | -17.2 | 106.9 | 67.5 | 18.9 | 19.7 | 12.4 |

#### Hourly regime, detailed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey | 10 | 5 | 5 | 0 | 50.0 | -6.3 | 17.1 | -18.4 | 55.8 | 61.6 | 19.6 | 18.7 | 12.0 |
| AT BARRIER with the journey | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| CORRECTION | 5 | 2 | 3 | 0 | 40.0 | 79.2 | 60.4 | -13.8 | 36.2 | 146.4 | 34.3 | 19.4 | 14.7 |
| EMERGING against | 9 | 1 | 8 | 0 | 11.1 | -123.5 | 8.9 | -16.6 | 123.5 | 23.2 | 9.1 | 22.9 | 16.3 |
| EMERGING with | 7 | 3 | 4 | 0 | 42.9 | -32.4 | 9.5 | -15.2 | 41.7 | 33.5 | 16.7 | 19.7 | 12.7 |
| RANGING | 77 | 42 | 35 | 0 | 54.5 | 360.3 | 22.5 | -16.7 | 77.7 | 136.9 | 24.7 | 19.2 | 11.2 |
| REVERSAL RISK: against the exhausted move | 9 | 4 | 5 | 0 | 44.4 | -28.9 | 15.7 | -18.3 | 73.1 | 58.2 | 15.5 | 19.2 | 14.1 |
| REVERSAL RISK: with the exhausted move | 11 | 7 | 4 | 0 | 63.6 | 83.9 | 20.0 | -14.0 | 36.6 | 82.9 | 28.0 | 21.6 | 11.0 |
| TREND against | 5 | 5 | 0 | 0 | 100.0 | 237.4 | 47.5 | – | 0.0 | 129.7 | 73.8 | 15.4 | 11.6 |
| TREND with | 16 | 9 | 7 | 0 | 56.2 | 4.0 | 14.7 | -18.3 | 89.5 | 67.5 | 19.8 | 18.7 | 12.2 |
| UNKNOWN | 2 | 2 | 0 | 0 | 100.0 | 96.4 | 48.2 | – | 0.0 | 99.2 | 62.5 | 7.3 | 5.2 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 27 | 15 | 12 | 0 | 55.6 | 40.8 | 17.0 | -17.8 | 84.5 | 76.2 | 23.8 | 19.4 | 11.9 |
| emerging trend against | 49 | 25 | 24 | 0 | 51.0 | 189.0 | 23.6 | -16.7 | 182.6 | 136.9 | 23.9 | 22.9 | 11.7 |
| emerging trend with | 29 | 19 | 10 | 0 | 65.5 | 322.6 | 24.9 | -15.1 | 36.7 | 129.7 | 30.0 | 18.7 | 10.3 |
| possible reversal | 2 | 0 | 2 | 0 | 0.0 | -36.9 | – | -18.4 | 36.9 | 3.0 | 1.4 | 18.4 | 18.2 |
| trend against | 29 | 14 | 15 | 0 | 48.3 | 74.9 | 22.4 | -15.9 | 82.7 | 72.5 | 21.4 | 19.5 | 12.7 |
| trend with | 19 | 9 | 10 | 0 | 47.4 | 80.6 | 28.1 | -17.2 | 73.7 | 146.4 | 27.5 | 19.7 | 13.7 |

#### Structural levels (Market Context barriers, Major/Moderate)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| away from a level (zone behind within 7) | 1 | 0 | 1 | 0 | 0.0 | -11.8 | – | -11.8 | 11.8 | 1.1 | 1.1 | 15.0 | 15.0 |
| away from a level, another within 20 ahead | 34 | 23 | 11 | 0 | 67.6 | 306.6 | 20.8 | -15.7 | 65.6 | 129.7 | 28.3 | 19.4 | 11.0 |
| inside a zone | 88 | 42 | 46 | 0 | 47.7 | 207.3 | 23.2 | -16.7 | 152.8 | 146.4 | 22.8 | 22.9 | 12.8 |
| open space (no zone behind within 7 or ahead within 20) | 17 | 10 | 7 | 0 | 58.8 | 73.8 | 20.7 | -19.0 | 58.9 | 99.2 | 26.3 | 19.2 | 10.3 |
| towards a level (zone ahead within 20) | 15 | 7 | 8 | 0 | 46.7 | 95.1 | 31.8 | -16.0 | 55.2 | 84.8 | 27.6 | 21.6 | 11.1 |

#### Independence: what Market Intelligence (as a rejection strategy) would have done, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey / MI (rejection group) admitted | 7 | 3 | 4 | 0 | 42.9 | -48.9 | 8.2 | -18.4 | 59.4 | 48.6 | 14.9 | 18.7 | 11.9 |
| AT BARRIER against the journey / MI (rejection group) refused | 3 | 2 | 1 | 0 | 66.7 | 42.6 | 30.6 | -18.5 | 18.5 | 61.6 | 30.8 | 18.2 | 12.3 |
| AT BARRIER with the journey / MI (rejection group) admitted | 3 | 2 | 1 | 0 | 66.7 | 17.9 | 12.8 | -7.7 | 7.7 | 51.1 | 27.2 | 15.5 | 13.0 |
| AT BARRIER with the journey / MI (rejection group) refused | 1 | 0 | 1 | 0 | 0.0 | -17.0 | – | -17.0 | 17.0 | 18.2 | 18.2 | 16.9 | 16.9 |
| RANGING / other / MI (rejection group) admitted | 21 | 12 | 9 | 0 | 57.1 | 204.7 | 28.5 | -15.2 | 37.5 | 146.4 | 26.1 | 19.4 | 11.2 |
| RANGING / other / MI (rejection group) refused | 63 | 34 | 29 | 0 | 54.0 | 331.2 | 24.2 | -16.9 | 83.5 | 136.9 | 26.2 | 19.2 | 11.2 |
| REVERSAL RISK: against the exhausted move / MI (rejection group) admitted | 7 | 3 | 4 | 0 | 42.9 | -17.7 | 18.1 | -18.0 | 61.9 | 58.2 | 18.4 | 18.3 | 14.1 |
| REVERSAL RISK: against the exhausted move / MI (rejection group) refused | 2 | 1 | 1 | 0 | 50.0 | -11.2 | 8.4 | -19.6 | 19.6 | 10.8 | 5.4 | 19.2 | 14.3 |
| REVERSAL RISK: with the exhausted move / MI (rejection group) admitted | 9 | 6 | 3 | 0 | 66.7 | 78.4 | 21.7 | -17.3 | 42.1 | 82.9 | 30.3 | 21.6 | 10.1 |
| REVERSAL RISK: with the exhausted move / MI (rejection group) refused | 2 | 1 | 1 | 0 | 50.0 | 5.5 | 9.8 | -4.3 | 4.3 | 20.2 | 17.6 | 16.7 | 15.3 |
| against the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 14 | 6 | 8 | 0 | 42.9 | 113.9 | 41.1 | -16.6 | 49.0 | 129.7 | 32.2 | 22.9 | 14.6 |
| with the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 23 | 12 | 11 | 0 | 52.2 | -28.4 | 13.4 | -17.2 | 106.9 | 67.5 | 18.9 | 19.7 | 12.4 |

#### Independence: as a continuation strategy, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey / MI (continuation group) admitted | 2 | 1 | 1 | 0 | 50.0 | -5.0 | 14.1 | -19.1 | 19.1 | 48.6 | 26.2 | 18.7 | 11.1 |
| AT BARRIER against the journey / MI (continuation group) refused | 8 | 4 | 4 | 0 | 50.0 | -1.3 | 17.9 | -18.2 | 36.7 | 61.6 | 18.0 | 18.2 | 12.2 |
| AT BARRIER with the journey / MI (continuation group) refused | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| RANGING / other / MI (continuation group) admitted | 6 | 4 | 2 | 0 | 66.7 | 180.9 | 54.3 | -18.1 | 36.2 | 146.4 | 49.1 | 19.4 | 12.2 |
| RANGING / other / MI (continuation group) refused | 78 | 42 | 36 | 0 | 53.8 | 355.0 | 22.5 | -16.4 | 77.7 | 136.9 | 24.4 | 19.2 | 11.1 |
| REVERSAL RISK: against the exhausted move / MI (continuation group) admitted | 7 | 3 | 4 | 0 | 42.9 | -17.7 | 18.1 | -18.0 | 61.9 | 58.2 | 18.4 | 18.3 | 14.1 |
| REVERSAL RISK: against the exhausted move / MI (continuation group) refused | 2 | 1 | 1 | 0 | 50.0 | -11.2 | 8.4 | -19.6 | 19.6 | 10.8 | 5.4 | 19.2 | 14.3 |
| REVERSAL RISK: with the exhausted move / MI (continuation group) refused | 11 | 7 | 4 | 0 | 63.6 | 83.9 | 20.0 | -14.0 | 36.6 | 82.9 | 28.0 | 21.6 | 11.0 |
| against the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 12 | 6 | 6 | 0 | 50.0 | 151.5 | 41.1 | -15.8 | 49.0 | 129.7 | 37.4 | 22.9 | 14.0 |
| against the hourly regime (TREND/EMERGING) / MI (continuation group) refused | 2 | 0 | 2 | 0 | 0.0 | -37.6 | – | -18.8 | 37.6 | 2.4 | 1.1 | 18.8 | 18.6 |
| with the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 23 | 12 | 11 | 0 | 52.2 | -28.4 | 13.4 | -17.2 | 106.9 | 67.5 | 18.9 | 19.7 | 12.4 |

#### Restriction: no LSR with the exhausted move during REVERSAL RISK

- Removed 11 of 155 trades; removed net 83.9 pips.
- Profitable trades lost: 7 (140.0 pips). Losing trades avoided: 4 (-56.1 pips).
- Without vs with: net 671.0 → 587.1; max DD 98.0 → 109.2; win rate 52.9 → 52.1.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR041 | 2024-04-22T06:12 | sell | +48.0 | LSR research (vendor ticks,  |
| LSRR070 | 2025-04-24T15:47 | buy | +26.5 | LSR research (vendor ticks,  |
| LSRR037 | 2024-01-12T15:38 | sell | +22.7 | LSR research (vendor ticks,  |
| LSRR129 | 2025-02-14T12:18 | buy | +12.1 | LSR research (vendor ticks,  |
| LSRR047 | 2024-10-07T13:50 | buy | +11.2 | LSR research (vendor ticks,  |
| LSRR084 | 2025-10-21T07:37 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR085 | 2025-10-21T14:35 | sell | +9.7 | LSR research (vendor ticks,  |
| LSRR135 | 2025-07-21T06:55 | sell | -18.2 | LSR research (vendor ticks,  |
| LIVE-AB261215125732-0f3a0aef | 2026-12-15T12:57 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR080 | 2025-10-06T08:58 | sell | -15.6 | LSR research (vendor ticks,  |
| LSRR147 | 2026-02-20T16:46 | buy | -4.3 | LSR research (vendor ticks,  |

#### Restriction: no LSR against an established 5-minute trend

- Removed 29 of 155 trades; removed net 74.9 pips.
- Profitable trades lost: 14 (313.1 pips). Losing trades avoided: 15 (-238.2 pips).
- Without vs with: net 671.0 → 596.1; max DD 98.0 → 120.1; win rate 52.9 → 54.0.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR024 | 2025-08-14T07:23 | sell | +51.6 | LSR research (vendor ticks,  |
| LSRR122 | 2024-12-09T16:03 | sell | +43.1 | LSR research (vendor ticks,  |
| LSRR002 | 2025-07-01T09:48 | sell | +38.4 | LSR research (vendor ticks,  |
| LSRR069 | 2025-04-24T06:01 | buy | +27.8 | LSR research (vendor ticks,  |
| LSRR044 | 2024-07-11T14:58 | sell | +20.6 | LSR research (vendor ticks,  |
| LSRR064 | 2025-03-18T07:43 | sell | +14.1 | LSR research (vendor ticks,  |
| LSRR088 | 2025-11-18T12:04 | buy | +10.4 | LSR research (vendor ticks,  |
| LSRR006 | 2025-07-07T14:14 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR046 | 2024-10-07T09:37 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR075 | 2025-06-02T13:47 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR137 | 2025-09-09T06:04 | sell | +9.2 | LSR research (vendor ticks,  |
| LSRR143 | 2025-12-08T09:35 | buy | +6.0 | LSR research (vendor ticks,  |
| LSRR082 | 2025-10-06T15:07 | sell | +1.1 | LSR research (vendor ticks,  |
| LSRR095 | 2024-01-05T11:27 | buy | -22.1 | LSR research (vendor ticks,  |
| LSRR007 | 2025-08-15T06:00 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR059 | 2025-03-03T11:53 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR142 | 2025-12-08T07:00 | buy | -19.0 | LSR research (vendor ticks,  |
| LSRR098 | 2024-01-25T16:01 | buy | -18.4 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR135 | 2025-07-21T06:55 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR029 | 2025-09-29T06:02 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR081 | 2025-10-06T14:16 | sell | -18.1 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LSRR134 | 2025-07-21T06:01 | sell | -17.8 | LSR research (vendor ticks,  |
| LSRR076 | 2025-06-02T16:33 | buy | -12.6 | LSR research (vendor ticks,  |
| LIVE-AB261215161016-bc98018f | 2026-12-15T16:10 | sell | -11.8 | live broker (DEMO) trade record |
| LSRR031 | 2025-09-29T15:49 | buy | -5.3 | LSR research (vendor ticks,  |
| LSRR133 | 2025-04-18T15:00 | sell | -2.4 | LSR research (vendor ticks,  |

#### Restriction: no LSR against an EMERGING/TREND hourly regime

- Removed 14 of 155 trades; removed net 113.9 pips.
- Profitable trades lost: 6 (246.3 pips). Losing trades avoided: 8 (-132.4 pips).
- Without vs with: net 671.0 → 557.1; max DD 98.0 → 96.2; win rate 52.9 → 53.9.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR078 | 2025-08-22T08:53 | buy | +125.3 | LSR research (vendor ticks,  |
| LSRR002 | 2025-07-01T09:48 | sell | +38.4 | LSR research (vendor ticks,  |
| LSRR110 | 2024-11-01T07:55 | buy | +34.1 | LSR research (vendor ticks,  |
| LSRR053 | 2025-01-06T12:51 | sell | +30.0 | LSR research (vendor ticks,  |
| LSRR016 | 2025-10-09T08:20 | buy | +9.6 | LSR research (vendor ticks,  |
| LSRR096 | 2024-01-05T16:48 | sell | +8.9 | LSR research (vendor ticks,  |
| LSRR095 | 2024-01-05T11:27 | buy | -22.1 | LSR research (vendor ticks,  |
| LSRR059 | 2025-03-03T11:53 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR050 | 2024-11-18T17:17 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR098 | 2024-01-25T16:01 | buy | -18.4 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261214150612-78198997 | 2026-12-14T15:06 | buy | -17.8 | live broker (DEMO) trade record |
| LSRR106 | 2024-09-24T09:01 | sell | -17.4 | LSR research (vendor ticks,  |
| LIVE-AB261214173302-824ac7df | 2026-12-14T17:33 | buy | -1.1 | live broker (DEMO) trade record |

#### Restriction: no LSR towards a level within 20 pips (no zone behind)

- Removed 15 of 155 trades; removed net 95.1 pips.
- Profitable trades lost: 7 (222.8 pips). Losing trades avoided: 8 (-127.7 pips).
- Without vs with: net 671.0 → 575.9; max DD 98.0 → 126.4; win rate 52.9 → 53.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR043 | 2024-07-11T06:00 | buy | +49.0 | LSR research (vendor ticks,  |
| LSRR041 | 2024-04-22T06:12 | sell | +48.0 | LSR research (vendor ticks,  |
| LSRR070 | 2025-04-24T15:47 | buy | +26.5 | LSR research (vendor ticks,  |
| LSRR108 | 2024-09-24T16:00 | buy | +18.6 | LSR research (vendor ticks,  |
| LSRR013 | 2026-01-23T07:00 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR054 | 2025-01-06T15:40 | buy | +9.2 | LSR research (vendor ticks,  |
| LSRR050 | 2024-11-18T17:17 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR052 | 2025-01-06T08:57 | buy | -18.5 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261215073803-f016d3a2 | 2026-12-15T07:38 | sell | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261215125732-0f3a0aef | 2026-12-15T12:57 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR106 | 2024-09-24T09:01 | sell | -17.4 | LSR research (vendor ticks,  |
| LIVE-AB261214173302-824ac7df | 2026-12-14T17:33 | buy | -1.1 | live broker (DEMO) trade record |

#### Restriction: Market Intelligence applied (rejection group)

- Removed 71 of 155 trades; removed net 351.1 pips.
- Profitable trades lost: 38 (901.2 pips). Losing trades avoided: 33 (-550.1 pips).
- Without vs with: net 671.0 → 319.9; max DD 98.0 → 84.7; win rate 52.9 → 52.4.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR014 | 2026-01-23T08:29 | buy | +132.6 | LSR research (vendor ticks,  |
| LSRR115 | 2024-11-27T07:00 | buy | +97.3 | LSR research (vendor ticks,  |
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR131 | 2025-02-20T09:43 | buy | +60.2 | LSR research (vendor ticks,  |
| LSRR024 | 2025-08-14T07:23 | sell | +51.6 | LSR research (vendor ticks,  |
| LSRR043 | 2024-07-11T06:00 | buy | +49.0 | LSR research (vendor ticks,  |
| LSRR039 | 2024-02-20T11:43 | buy | +40.9 | LSR research (vendor ticks,  |
| LSRR103 | 2024-08-16T14:43 | buy | +40.8 | LSR research (vendor ticks,  |
| LSRR100 | 2024-05-31T07:21 | buy | +22.4 | LSR research (vendor ticks,  |
| LSRR044 | 2024-07-11T14:58 | sell | +20.6 | LSR research (vendor ticks,  |
| LSRR141 | 2025-10-15T12:13 | buy | +20.6 | LSR research (vendor ticks,  |
| LSRR146 | 2026-02-20T08:24 | buy | +20.3 | LSR research (vendor ticks,  |
| LSRR035 | 2024-01-12T08:36 | sell | +19.1 | LSR research (vendor ticks,  |
| LSRR108 | 2024-09-24T16:00 | buy | +18.6 | LSR research (vendor ticks,  |
| LSRR074 | 2025-06-02T06:05 | buy | +17.2 | LSR research (vendor ticks,  |
| LSRR092 | 2025-12-11T11:54 | buy | +16.8 | LSR research (vendor ticks,  |
| LIVE-AB261215085900-0874fd92 | 2026-12-15T08:59 | sell | +12.9 | live broker (DEMO) trade record |
| LSRR003 | 2025-07-07T06:00 | sell | +10.6 | LSR research (vendor ticks,  |
| LSRR130 | 2025-02-20T07:06 | buy | +10.2 | LSR research (vendor ticks,  |
| LSRR013 | 2026-01-23T07:00 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR019 | 2026-03-04T07:05 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR020 | 2026-03-04T09:46 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR006 | 2025-07-07T14:14 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR026 | 2026-01-12T08:32 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR034 | 2024-01-12T07:00 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR084 | 2025-10-21T07:37 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR140 | 2025-10-15T09:22 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR075 | 2025-06-02T13:47 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR086 | 2025-11-18T07:00 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR021 | 2026-03-04T10:55 | buy | +9.6 | LSR research (vendor ticks,  |
| LSRR010 | 2025-09-02T10:47 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR030 | 2025-09-29T13:05 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR112 | 2024-11-13T12:34 | buy | +9.5 | LSR research (vendor ticks,  |
| LSRR119 | 2024-12-09T08:25 | buy | +9.5 | LSR research (vendor ticks,  |
| LSRR038 | 2024-02-20T07:00 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR067 | 2025-04-08T11:44 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR127 | 2025-02-05T15:54 | sell | +8.4 | LSR research (vendor ticks,  |
| LSRR138 | 2025-09-09T15:00 | sell | +4.8 | LSR research (vendor ticks,  |
| LSRR061 | 2025-03-03T16:07 | sell | -19.6 | LSR research (vendor ticks,  |
| LSRR116 | 2024-11-28T07:00 | sell | -19.5 | LSR research (vendor ticks,  |
| LSRR048 | 2024-11-18T08:01 | sell | -19.4 | LSR research (vendor ticks,  |
| LSRR007 | 2025-08-15T06:00 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR079 | 2025-10-06T06:02 | sell | -18.9 | LSR research (vendor ticks,  |
| LSRR113 | 2024-11-13T14:23 | buy | -18.9 | LSR research (vendor ticks,  |
| LSRR145 | 2026-02-20T07:00 | buy | -18.9 | LSR research (vendor ticks,  |
| LSRR005 | 2025-07-07T11:57 | sell | -18.8 | LSR research (vendor ticks,  |
| LSRR022 | 2026-03-04T13:53 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR045 | 2024-10-07T06:00 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR097 | 2024-01-25T07:04 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR025 | 2026-01-12T07:00 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR089 | 2025-11-18T14:56 | buy | -18.7 | LSR research (vendor ticks,  |
| LSRR093 | 2024-01-05T07:05 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR120 | 2024-12-09T14:36 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR087 | 2025-11-18T09:04 | buy | -18.6 | LSR research (vendor ticks,  |
| LSRR099 | 2024-05-31T06:00 | buy | -18.6 | LSR research (vendor ticks,  |
| LSRR111 | 2024-11-13T07:04 | sell | -18.6 | LSR research (vendor ticks,  |
| LSRR058 | 2025-03-03T10:44 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR066 | 2025-04-08T06:30 | buy | -18.5 | LSR research (vendor ticks,  |
| LSRR004 | 2025-07-07T10:30 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR056 | 2025-03-03T07:06 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR121 | 2024-12-09T15:14 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR118 | 2024-12-09T07:05 | sell | -18.3 | LSR research (vendor ticks,  |
| LSRR094 | 2024-01-05T09:21 | buy | -18.1 | LSR research (vendor ticks,  |
| LSRR123 | 2025-02-05T07:07 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR091 | 2025-12-11T07:03 | sell | -17.9 | LSR research (vendor ticks,  |
| LSRR139 | 2025-10-15T06:02 | buy | -17.0 | LSR research (vendor ticks,  |
| LSRR076 | 2025-06-02T16:33 | buy | -12.6 | LSR research (vendor ticks,  |
| LSRR031 | 2025-09-29T15:49 | buy | -5.3 | LSR research (vendor ticks,  |
| LSRR101 | 2024-05-31T15:34 | buy | -4.5 | LSR research (vendor ticks,  |
| LSRR147 | 2026-02-20T16:46 | buy | -4.3 | LSR research (vendor ticks,  |
| LSRR012 | 2025-09-02T16:15 | sell | -1.7 | LSR research (vendor ticks,  |

#### Restriction: Market Intelligence applied (continuation group)

- Removed 105 of 155 trades; removed net 389.7 pips.
- Profitable trades lost: 56 (1191.9 pips). Losing trades avoided: 49 (-802.2 pips).
- Without vs with: net 671.0 → 281.3; max DD 98.0 → 134.0; win rate 52.9 → 52.0.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR014 | 2026-01-23T08:29 | buy | +132.6 | LSR research (vendor ticks,  |
| LSRR115 | 2024-11-27T07:00 | buy | +97.3 | LSR research (vendor ticks,  |
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR131 | 2025-02-20T09:43 | buy | +60.2 | LSR research (vendor ticks,  |
| LSRR024 | 2025-08-14T07:23 | sell | +51.6 | LSR research (vendor ticks,  |
| LSRR043 | 2024-07-11T06:00 | buy | +49.0 | LSR research (vendor ticks,  |
| LSRR041 | 2024-04-22T06:12 | sell | +48.0 | LSR research (vendor ticks,  |
| LSRR122 | 2024-12-09T16:03 | sell | +43.1 | LSR research (vendor ticks,  |
| LSRR039 | 2024-02-20T11:43 | buy | +40.9 | LSR research (vendor ticks,  |
| LSRR103 | 2024-08-16T14:43 | buy | +40.8 | LSR research (vendor ticks,  |
| LSRR069 | 2025-04-24T06:01 | buy | +27.8 | LSR research (vendor ticks,  |
| LSRR070 | 2025-04-24T15:47 | buy | +26.5 | LSR research (vendor ticks,  |
| LSRR037 | 2024-01-12T15:38 | sell | +22.7 | LSR research (vendor ticks,  |
| LSRR100 | 2024-05-31T07:21 | buy | +22.4 | LSR research (vendor ticks,  |
| LSRR044 | 2024-07-11T14:58 | sell | +20.6 | LSR research (vendor ticks,  |
| LSRR141 | 2025-10-15T12:13 | buy | +20.6 | LSR research (vendor ticks,  |
| LSRR146 | 2026-02-20T08:24 | buy | +20.3 | LSR research (vendor ticks,  |
| LSRR035 | 2024-01-12T08:36 | sell | +19.1 | LSR research (vendor ticks,  |
| LSRR108 | 2024-09-24T16:00 | buy | +18.6 | LSR research (vendor ticks,  |
| LSRR074 | 2025-06-02T06:05 | buy | +17.2 | LSR research (vendor ticks,  |
| LSRR092 | 2025-12-11T11:54 | buy | +16.8 | LSR research (vendor ticks,  |
| LSRR124 | 2025-02-05T07:55 | buy | +15.7 | LSR research (vendor ticks,  |
| LSRR090 | 2025-11-18T16:25 | buy | +14.1 | LSR research (vendor ticks,  |
| LIVE-AB261215085900-0874fd92 | 2026-12-15T08:59 | sell | +12.9 | live broker (DEMO) trade record |
| LSRR129 | 2025-02-14T12:18 | buy | +12.1 | LSR research (vendor ticks,  |
| LSRR047 | 2024-10-07T13:50 | buy | +11.2 | LSR research (vendor ticks,  |
| LSRR003 | 2025-07-07T06:00 | sell | +10.6 | LSR research (vendor ticks,  |
| LSRR088 | 2025-11-18T12:04 | buy | +10.4 | LSR research (vendor ticks,  |
| LSRR130 | 2025-02-20T07:06 | buy | +10.2 | LSR research (vendor ticks,  |
| LSRR013 | 2026-01-23T07:00 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR019 | 2026-03-04T07:05 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR020 | 2026-03-04T09:46 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR000 | 2025-07-01T06:00 | buy | +9.9 | LSR research (vendor ticks,  |
| LSRR006 | 2025-07-07T14:14 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR026 | 2026-01-12T08:32 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR034 | 2024-01-12T07:00 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR046 | 2024-10-07T09:37 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR084 | 2025-10-21T07:37 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR140 | 2025-10-15T09:22 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR075 | 2025-06-02T13:47 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR085 | 2025-10-21T14:35 | sell | +9.7 | LSR research (vendor ticks,  |
| LSRR086 | 2025-11-18T07:00 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR021 | 2026-03-04T10:55 | buy | +9.6 | LSR research (vendor ticks,  |
| LSRR010 | 2025-09-02T10:47 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR030 | 2025-09-29T13:05 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR112 | 2024-11-13T12:34 | buy | +9.5 | LSR research (vendor ticks,  |
| LSRR119 | 2024-12-09T08:25 | buy | +9.5 | LSR research (vendor ticks,  |
| LSRR038 | 2024-02-20T07:00 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR067 | 2025-04-08T11:44 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR083 | 2025-10-21T06:06 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR104 | 2024-09-24T06:06 | sell | +9.4 | LSR research (vendor ticks,  |
| LSRR127 | 2025-02-05T15:54 | sell | +8.4 | LSR research (vendor ticks,  |
| LSRR143 | 2025-12-08T09:35 | buy | +6.0 | LSR research (vendor ticks,  |
| LSRR138 | 2025-09-09T15:00 | sell | +4.8 | LSR research (vendor ticks,  |
| LSRR114 | 2024-11-13T17:51 | sell | +3.8 | LSR research (vendor ticks,  |
| LSRR082 | 2025-10-06T15:07 | sell | +1.1 | LSR research (vendor ticks,  |
| LSRR061 | 2025-03-03T16:07 | sell | -19.6 | LSR research (vendor ticks,  |
| LSRR116 | 2024-11-28T07:00 | sell | -19.5 | LSR research (vendor ticks,  |
| LSRR048 | 2024-11-18T08:01 | sell | -19.4 | LSR research (vendor ticks,  |
| LSRR007 | 2025-08-15T06:00 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR059 | 2025-03-03T11:53 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR142 | 2025-12-08T07:00 | buy | -19.0 | LSR research (vendor ticks,  |
| LSRR079 | 2025-10-06T06:02 | sell | -18.9 | LSR research (vendor ticks,  |
| LSRR113 | 2024-11-13T14:23 | buy | -18.9 | LSR research (vendor ticks,  |
| LSRR145 | 2026-02-20T07:00 | buy | -18.9 | LSR research (vendor ticks,  |
| LSRR005 | 2025-07-07T11:57 | sell | -18.8 | LSR research (vendor ticks,  |
| LSRR022 | 2026-03-04T13:53 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR045 | 2024-10-07T06:00 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR097 | 2024-01-25T07:04 | buy | -18.8 | LSR research (vendor ticks,  |
| LSRR025 | 2026-01-12T07:00 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR089 | 2025-11-18T14:56 | buy | -18.7 | LSR research (vendor ticks,  |
| LSRR093 | 2024-01-05T07:05 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR120 | 2024-12-09T14:36 | sell | -18.7 | LSR research (vendor ticks,  |
| LSRR087 | 2025-11-18T09:04 | buy | -18.6 | LSR research (vendor ticks,  |
| LSRR099 | 2024-05-31T06:00 | buy | -18.6 | LSR research (vendor ticks,  |
| LSRR111 | 2024-11-13T07:04 | sell | -18.6 | LSR research (vendor ticks,  |
| LSRR050 | 2024-11-18T17:17 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR058 | 2025-03-03T10:44 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR066 | 2025-04-08T06:30 | buy | -18.5 | LSR research (vendor ticks,  |
| LSRR105 | 2024-09-24T07:25 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR004 | 2025-07-07T10:30 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR056 | 2025-03-03T07:06 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR057 | 2025-03-03T09:40 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR121 | 2024-12-09T15:14 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR118 | 2024-12-09T07:05 | sell | -18.3 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR132 | 2025-04-18T06:02 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR135 | 2025-07-21T06:55 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR029 | 2025-09-29T06:02 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR081 | 2025-10-06T14:16 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR094 | 2024-01-05T09:21 | buy | -18.1 | LSR research (vendor ticks,  |
| LSRR123 | 2025-02-05T07:07 | sell | -18.1 | LSR research (vendor ticks,  |
| LIVE-AB261215125732-0f3a0aef | 2026-12-15T12:57 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR091 | 2025-12-11T07:03 | sell | -17.9 | LSR research (vendor ticks,  |
| LSRR139 | 2025-10-15T06:02 | buy | -17.0 | LSR research (vendor ticks,  |
| LSRR080 | 2025-10-06T08:58 | sell | -15.6 | LSR research (vendor ticks,  |
| LSRR076 | 2025-06-02T16:33 | buy | -12.6 | LSR research (vendor ticks,  |
| LSRR117 | 2024-11-28T15:10 | sell | -12.3 | LSR research (vendor ticks,  |
| LIVE-AB261215161016-bc98018f | 2026-12-15T16:10 | sell | -11.8 | live broker (DEMO) trade record |
| LSRR008 | 2025-08-15T13:06 | buy | -7.7 | LSR research (vendor ticks,  |
| LSRR031 | 2025-09-29T15:49 | buy | -5.3 | LSR research (vendor ticks,  |
| LSRR101 | 2024-05-31T15:34 | buy | -4.5 | LSR research (vendor ticks,  |
| LSRR147 | 2026-02-20T16:46 | buy | -4.3 | LSR research (vendor ticks,  |
| LSRR133 | 2025-04-18T15:00 | sell | -2.4 | LSR research (vendor ticks,  |
| LSRR012 | 2025-09-02T16:15 | sell | -1.7 | LSR research (vendor ticks,  |

### LSR: research / replay only (148 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 148 | 81 | 67 | 0 | 54.7 | 742.8 | 23.1 | -16.8 | 98.0 | 146.4 | 25.5 | 19.4 | 11.8 |

#### Hourly regime (REVERSAL RISK and AT BARRIER apart)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey | 10 | 5 | 5 | 0 | 50.0 | -6.3 | 17.1 | -18.4 | 55.8 | 61.6 | 19.6 | 18.7 | 12.0 |
| AT BARRIER with the journey | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| RANGING / other | 82 | 45 | 37 | 0 | 54.9 | 534.8 | 25.6 | -16.6 | 77.7 | 146.4 | 26.6 | 19.4 | 11.2 |
| REVERSAL RISK: against the exhausted move | 9 | 4 | 5 | 0 | 44.4 | -28.9 | 15.7 | -18.3 | 73.1 | 58.2 | 15.5 | 19.2 | 14.1 |
| REVERSAL RISK: with the exhausted move | 10 | 7 | 3 | 0 | 70.0 | 101.9 | 20.0 | -12.7 | 33.8 | 82.9 | 30.1 | 18.0 | 10.0 |
| against the hourly regime (TREND/EMERGING) | 11 | 6 | 5 | 0 | 54.5 | 150.8 | 41.1 | -19.1 | 49.0 | 129.7 | 39.4 | 19.2 | 14.1 |
| with the hourly regime (TREND/EMERGING) | 22 | 12 | 10 | 0 | 54.5 | -10.4 | 13.4 | -17.1 | 106.9 | 67.5 | 19.6 | 18.7 | 12.0 |

#### Hourly regime, detailed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey | 10 | 5 | 5 | 0 | 50.0 | -6.3 | 17.1 | -18.4 | 55.8 | 61.6 | 19.6 | 18.7 | 12.0 |
| AT BARRIER with the journey | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| CORRECTION | 5 | 2 | 3 | 0 | 40.0 | 79.2 | 60.4 | -13.8 | 36.2 | 146.4 | 34.3 | 19.4 | 14.7 |
| EMERGING against | 6 | 1 | 5 | 0 | 16.7 | -86.6 | 8.9 | -19.1 | 86.6 | 23.2 | 10.8 | 19.2 | 16.2 |
| EMERGING with | 6 | 3 | 3 | 0 | 50.0 | -14.4 | 9.5 | -14.3 | 26.7 | 33.5 | 18.9 | 18.1 | 11.6 |
| RANGING | 75 | 41 | 34 | 0 | 54.7 | 359.2 | 22.8 | -16.9 | 77.7 | 136.9 | 25.1 | 19.2 | 11.1 |
| REVERSAL RISK: against the exhausted move | 9 | 4 | 5 | 0 | 44.4 | -28.9 | 15.7 | -18.3 | 73.1 | 58.2 | 15.5 | 19.2 | 14.1 |
| REVERSAL RISK: with the exhausted move | 10 | 7 | 3 | 0 | 70.0 | 101.9 | 20.0 | -12.7 | 33.8 | 82.9 | 30.1 | 18.0 | 10.0 |
| TREND against | 5 | 5 | 0 | 0 | 100.0 | 237.4 | 47.5 | – | 0.0 | 129.7 | 73.8 | 15.4 | 11.6 |
| TREND with | 16 | 9 | 7 | 0 | 56.2 | 4.0 | 14.7 | -18.3 | 89.5 | 67.5 | 19.8 | 18.7 | 12.2 |
| UNKNOWN | 2 | 2 | 0 | 0 | 100.0 | 96.4 | 48.2 | – | 0.0 | 99.2 | 62.5 | 7.3 | 5.2 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 26 | 14 | 12 | 0 | 53.8 | 27.9 | 17.3 | -17.8 | 84.5 | 76.2 | 23.9 | 19.4 | 11.9 |
| emerging trend against | 46 | 25 | 21 | 0 | 54.3 | 225.9 | 23.6 | -17.4 | 182.6 | 136.9 | 25.1 | 18.6 | 11.3 |
| emerging trend with | 29 | 19 | 10 | 0 | 65.5 | 322.6 | 24.9 | -15.1 | 36.7 | 129.7 | 30.0 | 18.7 | 10.3 |
| possible reversal | 2 | 0 | 2 | 0 | 0.0 | -36.9 | – | -18.4 | 36.9 | 3.0 | 1.4 | 18.4 | 18.2 |
| trend against | 27 | 14 | 13 | 0 | 51.9 | 104.7 | 22.4 | -16.0 | 58.9 | 72.5 | 22.6 | 19.2 | 12.4 |
| trend with | 18 | 9 | 9 | 0 | 50.0 | 98.6 | 28.1 | -17.2 | 73.7 | 146.4 | 28.8 | 18.7 | 13.3 |

#### Structural levels (Market Context barriers, Major/Moderate)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| away from a level, another within 20 ahead | 34 | 23 | 11 | 0 | 67.6 | 306.6 | 20.8 | -15.7 | 65.6 | 129.7 | 28.3 | 19.4 | 11.0 |
| inside a zone | 86 | 41 | 45 | 0 | 47.7 | 212.2 | 23.5 | -16.7 | 152.8 | 146.4 | 23.1 | 19.2 | 12.7 |
| open space (no zone behind within 7 or ahead within 20) | 17 | 10 | 7 | 0 | 58.8 | 73.8 | 20.7 | -19.0 | 58.9 | 99.2 | 26.3 | 19.2 | 10.3 |
| towards a level (zone ahead within 20) | 11 | 7 | 4 | 0 | 63.6 | 150.2 | 31.8 | -18.1 | 55.2 | 84.8 | 35.2 | 18.4 | 8.9 |

#### Independence: what Market Intelligence (as a rejection strategy) would have done, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey / MI (rejection group) admitted | 7 | 3 | 4 | 0 | 42.9 | -48.9 | 8.2 | -18.4 | 59.4 | 48.6 | 14.9 | 18.7 | 11.9 |
| AT BARRIER against the journey / MI (rejection group) refused | 3 | 2 | 1 | 0 | 66.7 | 42.6 | 30.6 | -18.5 | 18.5 | 61.6 | 30.8 | 18.2 | 12.3 |
| AT BARRIER with the journey / MI (rejection group) admitted | 3 | 2 | 1 | 0 | 66.7 | 17.9 | 12.8 | -7.7 | 7.7 | 51.1 | 27.2 | 15.5 | 13.0 |
| AT BARRIER with the journey / MI (rejection group) refused | 1 | 0 | 1 | 0 | 0.0 | -17.0 | – | -17.0 | 17.0 | 18.2 | 18.2 | 16.9 | 16.9 |
| RANGING / other / MI (rejection group) admitted | 20 | 12 | 8 | 0 | 60.0 | 216.5 | 28.5 | -15.6 | 37.5 | 146.4 | 27.4 | 19.4 | 11.0 |
| RANGING / other / MI (rejection group) refused | 62 | 33 | 29 | 0 | 53.2 | 318.3 | 24.5 | -16.9 | 83.5 | 136.9 | 26.3 | 19.2 | 11.3 |
| REVERSAL RISK: against the exhausted move / MI (rejection group) admitted | 7 | 3 | 4 | 0 | 42.9 | -17.7 | 18.1 | -18.0 | 61.9 | 58.2 | 18.4 | 18.3 | 14.1 |
| REVERSAL RISK: against the exhausted move / MI (rejection group) refused | 2 | 1 | 1 | 0 | 50.0 | -11.2 | 8.4 | -19.6 | 19.6 | 10.8 | 5.4 | 19.2 | 14.3 |
| REVERSAL RISK: with the exhausted move / MI (rejection group) admitted | 8 | 6 | 2 | 0 | 75.0 | 96.4 | 21.7 | -16.9 | 33.8 | 82.9 | 33.2 | 18.0 | 8.7 |
| REVERSAL RISK: with the exhausted move / MI (rejection group) refused | 2 | 1 | 1 | 0 | 50.0 | 5.5 | 9.8 | -4.3 | 4.3 | 20.2 | 17.6 | 16.7 | 15.3 |
| against the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 11 | 6 | 5 | 0 | 54.5 | 150.8 | 41.1 | -19.1 | 49.0 | 129.7 | 39.4 | 19.2 | 14.1 |
| with the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 22 | 12 | 10 | 0 | 54.5 | -10.4 | 13.4 | -17.1 | 106.9 | 67.5 | 19.6 | 18.7 | 12.0 |

#### Independence: as a continuation strategy, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AT BARRIER against the journey / MI (continuation group) admitted | 2 | 1 | 1 | 0 | 50.0 | -5.0 | 14.1 | -19.1 | 19.1 | 48.6 | 26.2 | 18.7 | 11.1 |
| AT BARRIER against the journey / MI (continuation group) refused | 8 | 4 | 4 | 0 | 50.0 | -1.3 | 17.9 | -18.2 | 36.7 | 61.6 | 18.0 | 18.2 | 12.2 |
| AT BARRIER with the journey / MI (continuation group) refused | 4 | 2 | 2 | 0 | 50.0 | 0.9 | 12.8 | -12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| RANGING / other / MI (continuation group) admitted | 6 | 4 | 2 | 0 | 66.7 | 180.9 | 54.3 | -18.1 | 36.2 | 146.4 | 49.1 | 19.4 | 12.2 |
| RANGING / other / MI (continuation group) refused | 76 | 41 | 35 | 0 | 53.9 | 353.9 | 22.8 | -16.6 | 77.7 | 136.9 | 24.8 | 19.2 | 11.1 |
| REVERSAL RISK: against the exhausted move / MI (continuation group) admitted | 7 | 3 | 4 | 0 | 42.9 | -17.7 | 18.1 | -18.0 | 61.9 | 58.2 | 18.4 | 18.3 | 14.1 |
| REVERSAL RISK: against the exhausted move / MI (continuation group) refused | 2 | 1 | 1 | 0 | 50.0 | -11.2 | 8.4 | -19.6 | 19.6 | 10.8 | 5.4 | 19.2 | 14.3 |
| REVERSAL RISK: with the exhausted move / MI (continuation group) refused | 10 | 7 | 3 | 0 | 70.0 | 101.9 | 20.0 | -12.7 | 33.8 | 82.9 | 30.1 | 18.0 | 10.0 |
| against the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 9 | 6 | 3 | 0 | 66.7 | 188.4 | 41.1 | -19.3 | 49.0 | 129.7 | 47.9 | 19.2 | 13.1 |
| against the hourly regime (TREND/EMERGING) / MI (continuation group) refused | 2 | 0 | 2 | 0 | 0.0 | -37.6 | – | -18.8 | 37.6 | 2.4 | 1.1 | 18.8 | 18.6 |
| with the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 22 | 12 | 10 | 0 | 54.5 | -10.4 | 13.4 | -17.1 | 106.9 | 67.5 | 19.6 | 18.7 | 12.0 |

### LSR: live only (7 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 7 | 1 | 6 | 0 | 14.3 | -71.8 | 12.9 | -14.1 | 71.8 | 21.4 | 7.2 | 22.9 | 16.6 |

#### Hourly regime (REVERSAL RISK and AT BARRIER apart)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING / other | 2 | 1 | 1 | 0 | 50.0 | 1.1 | 12.9 | -11.8 | 11.8 | 21.4 | 11.2 | 15.0 | 12.7 |
| REVERSAL RISK: with the exhausted move | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 7.1 | 7.1 | 21.6 | 21.6 |
| against the hourly regime (TREND/EMERGING) | 3 | 0 | 3 | 0 | 0.0 | -36.9 | – | -12.3 | 36.9 | 10.6 | 5.7 | 22.9 | 16.5 |
| with the hourly regime (TREND/EMERGING) | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 3.6 | 3.6 | 19.7 | 19.7 |

#### Hourly regime, detailed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EMERGING against | 3 | 0 | 3 | 0 | 0.0 | -36.9 | – | -12.3 | 36.9 | 10.6 | 5.7 | 22.9 | 16.5 |
| EMERGING with | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 3.6 | 3.6 | 19.7 | 19.7 |
| RANGING | 2 | 1 | 1 | 0 | 50.0 | 1.1 | 12.9 | -11.8 | 11.8 | 21.4 | 11.2 | 15.0 | 12.7 |
| REVERSAL RISK: with the exhausted move | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 7.1 | 7.1 | 21.6 | 21.6 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 1 | 1 | 0 | 0 | 100.0 | 12.9 | 12.9 | – | 0.0 | 21.4 | 21.4 | 10.3 | 10.3 |
| emerging trend against | 3 | 0 | 3 | 0 | 0.0 | -36.9 | – | -12.3 | 36.9 | 7.1 | 4.6 | 22.9 | 17.2 |
| trend against | 2 | 0 | 2 | 0 | 0.0 | -29.8 | – | -14.9 | 29.8 | 10.6 | 5.8 | 19.5 | 17.2 |
| trend with | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 3.6 | 3.6 | 19.7 | 19.7 |

#### Structural levels (Market Context barriers, Major/Moderate)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| away from a level (zone behind within 7) | 1 | 0 | 1 | 0 | 0.0 | -11.8 | – | -11.8 | 11.8 | 1.1 | 1.1 | 15.0 | 15.0 |
| inside a zone | 2 | 1 | 1 | 0 | 50.0 | -4.9 | 12.9 | -17.8 | 17.8 | 21.4 | 11.4 | 22.9 | 16.6 |
| towards a level (zone ahead within 20) | 4 | 0 | 4 | 0 | 0.0 | -55.1 | – | -13.8 | 55.1 | 10.6 | 6.6 | 21.6 | 17.0 |

#### Independence: what Market Intelligence (as a rejection strategy) would have done, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING / other / MI (rejection group) admitted | 1 | 0 | 1 | 0 | 0.0 | -11.8 | – | -11.8 | 11.8 | 1.1 | 1.1 | 15.0 | 15.0 |
| RANGING / other / MI (rejection group) refused | 1 | 1 | 0 | 0 | 100.0 | 12.9 | 12.9 | – | 0.0 | 21.4 | 21.4 | 10.3 | 10.3 |
| REVERSAL RISK: with the exhausted move / MI (rejection group) admitted | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 7.1 | 7.1 | 21.6 | 21.6 |
| against the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 3 | 0 | 3 | 0 | 0.0 | -36.9 | – | -12.3 | 36.9 | 10.6 | 5.7 | 22.9 | 16.5 |
| with the hourly regime (TREND/EMERGING) / MI (rejection group) admitted | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 3.6 | 3.6 | 19.7 | 19.7 |

#### Independence: as a continuation strategy, by regime

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING / other / MI (continuation group) refused | 2 | 1 | 1 | 0 | 50.0 | 1.1 | 12.9 | -11.8 | 11.8 | 21.4 | 11.2 | 15.0 | 12.7 |
| REVERSAL RISK: with the exhausted move / MI (continuation group) refused | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 7.1 | 7.1 | 21.6 | 21.6 |
| against the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 3 | 0 | 3 | 0 | 0.0 | -36.9 | – | -12.3 | 36.9 | 10.6 | 5.7 | 22.9 | 16.5 |
| with the hourly regime (TREND/EMERGING) / MI (continuation group) admitted | 1 | 0 | 1 | 0 | 0.0 | -18.0 | – | -18.0 | 18.0 | 3.6 | 3.6 | 19.7 | 19.7 |

### range trade: all sources (76 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 76 | 30 | 43 | 3 | 39.5 | -88.5 | 7.0 | -6.9 | 131.9 | 18.0 | 4.8 | 17.8 | 7.1 |

#### Entry's distance beyond the rejection zone's edge (pips; < 0 = inside the zone)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 to < 3 | 10 | 5 | 4 | 1 | 50.0 | 8.3 | 7.5 | -7.2 | 16.7 | 18.0 | 5.8 | 13.2 | 6.2 |
| 3 to < 6 | 23 | 9 | 13 | 1 | 39.1 | -15.1 | 7.0 | -6.0 | 26.7 | 17.6 | 5.4 | 14.1 | 6.3 |
| 6 to < 10 | 18 | 7 | 10 | 1 | 38.9 | -16.7 | 6.2 | -6.0 | 25.4 | 11.3 | 4.5 | 17.8 | 6.7 |
| < 0 | 13 | 4 | 9 | 0 | 30.8 | -46.9 | 6.6 | -8.1 | 53.7 | 13.3 | 3.4 | 16.8 | 9.0 |
| >= 10 | 5 | 3 | 2 | 0 | 60.0 | 8.9 | 5.7 | -4.1 | 8.2 | 13.3 | 6.8 | 9.0 | 5.8 |
| unknown | 7 | 2 | 5 | 0 | 28.6 | -27.0 | 11.4 | -10.0 | 36.0 | 11.9 | 3.6 | 15.5 | 9.3 |

#### Pips given up from the rejection's extreme to the entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 to < 6 | 13 | 7 | 5 | 1 | 53.8 | 8.0 | 6.1 | -6.9 | 23.1 | 17.6 | 7.0 | 14.1 | 6.0 |
| 6 to < 9 | 17 | 7 | 9 | 1 | 41.2 | -5.0 | 7.2 | -6.2 | 29.5 | 15.4 | 5.2 | 16.1 | 6.4 |
| 9 to < 12 | 6 | 2 | 3 | 1 | 33.3 | -5.9 | 6.6 | -6.3 | 14.6 | 10.6 | 4.1 | 17.8 | 6.8 |
| < 3 | 25 | 9 | 16 | 0 | 36.0 | -65.6 | 7.1 | -8.1 | 78.1 | 18.0 | 4.3 | 16.8 | 8.4 |
| >= 12 | 8 | 3 | 5 | 0 | 37.5 | 7.0 | 5.7 | -2.0 | 6.8 | 13.3 | 4.1 | 9.0 | 4.7 |
| unknown | 7 | 2 | 5 | 0 | 28.6 | -27.0 | 11.4 | -10.0 | 36.0 | 11.9 | 3.6 | 15.5 | 9.3 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 6 | 5 | 1 | 0 | 83.3 | 8.9 | 2.8 | -5.2 | 5.2 | 6.5 | 2.8 | 7.4 | 3.4 |
| emerging trend against | 30 | 14 | 14 | 2 | 46.7 | 12.4 | 8.4 | -7.6 | 36.4 | 18.0 | 6.9 | 16.8 | 7.3 |
| emerging trend with | 10 | 3 | 7 | 0 | 30.0 | 5.4 | 8.7 | -3.0 | 12.0 | 15.4 | 3.8 | 13.2 | 4.4 |
| ranging | 13 | 3 | 10 | 0 | 23.1 | -44.1 | 9.6 | -7.3 | 56.1 | 11.9 | 3.1 | 15.5 | 8.3 |
| trend against | 14 | 4 | 9 | 1 | 28.6 | -58.6 | 4.6 | -8.5 | 63.1 | 11.4 | 3.8 | 17.8 | 9.2 |
| trend with | 3 | 1 | 2 | 0 | 33.3 | -12.5 | 4.6 | -8.6 | 12.5 | 10.0 | 4.0 | 11.9 | 7.0 |

#### Remaining distance to the opposite range edge (pips)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 to < 20 | 11 | 3 | 7 | 1 | 27.3 | -30.1 | 7.1 | -7.3 | 33.2 | 13.3 | 5.6 | 16.1 | 7.1 |
| 20 to < 30 | 11 | 6 | 5 | 0 | 54.5 | 26.9 | 8.5 | -4.8 | 17.4 | 17.6 | 5.7 | 9.2 | 5.9 |
| < 12 | 10 | 3 | 6 | 1 | 30.0 | -22.8 | 3.7 | -5.7 | 30.8 | 7.3 | 2.2 | 11.9 | 5.6 |
| >= 30 | 37 | 16 | 20 | 1 | 43.2 | -35.5 | 6.5 | -7.0 | 50.3 | 18.0 | 5.3 | 17.8 | 7.5 |
| unknown | 7 | 2 | 5 | 0 | 28.6 | -27.0 | 11.4 | -10.0 | 36.0 | 11.9 | 3.6 | 15.5 | 9.3 |

#### How the range formed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| after a directional move stalled (EMERGING/TREND stall) | 9 | 3 | 6 | 0 | 33.3 | -36.5 | 6.1 | -9.1 | 43.8 | 8.8 | 3.4 | 14.1 | 7.8 |
| after a failed breakout (back inside) | 11 | 5 | 5 | 1 | 45.5 | 12.6 | 8.2 | -5.6 | 22.4 | 15.4 | 5.5 | 11.2 | 6.3 |
| after a move exhausted at its destination (AT BARRIER / REVERSAL RISK) | 32 | 13 | 19 | 0 | 40.6 | -61.0 | 5.2 | -6.7 | 65.1 | 13.3 | 4.2 | 17.8 | 7.2 |
| not seen this week (range from earlier) | 19 | 6 | 11 | 2 | 31.6 | -26.0 | 8.1 | -6.8 | 45.5 | 17.6 | 5.2 | 15.5 | 7.0 |
| other (CORRECTION down, hourly structure) | 3 | 2 | 1 | 0 | 66.7 | 21.7 | 12.2 | -2.8 | 2.8 | 18.0 | 10.8 | 5.8 | 5.3 |
| other (TREND down, hourly structure) | 2 | 1 | 1 | 0 | 50.0 | 0.7 | 10.9 | -10.2 | 10.2 | 11.3 | 4.8 | 16.8 | 10.1 |

#### Regime at entry (check: range trade should be RANGING)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING | 69 | 28 | 38 | 3 | 40.6 | -61.5 | 6.7 | -6.5 | 104.9 | 18.0 | 5.0 | 17.8 | 6.9 |
| REVERSAL RISK | 3 | 2 | 1 | 0 | 66.7 | 10.8 | 11.4 | -12.0 | 12.0 | 11.9 | 7.9 | 12.8 | 6.5 |
| TREND | 4 | 0 | 4 | 0 | 0.0 | -37.8 | – | -9.4 | 37.8 | 1.2 | 0.3 | 15.5 | 11.4 |

#### Restriction: no range trade against an established 5-minute trend

- Removed 14 of 76 trades; removed net -58.6 pips.
- Profitable trades lost: 4 (18.3 pips). Losing trades avoided: 9 (-76.5 pips).
- Without vs with: net -88.5 → -29.9; max DD 131.9 → 96.7; win rate 39.5 → 41.9.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| RTR020 | 2026-11-11T08:30 | buy | +2.4 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR021 | 2026-11-11T11:10 | buy | -9.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261111111306-0b7cfb1d | 2026-11-11T11:13 | buy | -9.1 | live broker (DEMO) trade record |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR047 | 2026-12-04T12:25 | sell | -4.9 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |

#### Restriction: no range trade against a 5-minute trend or emerging trend

- Removed 44 of 76 trades; removed net -46.2 pips.
- Profitable trades lost: 18 (136.4 pips). Losing trades avoided: 23 (-182.3 pips).
- Without vs with: net -88.5 → -42.3; max DD 131.9 → 69.3; win rate 39.5 → 37.5.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR032 | 2026-11-19T14:20 | sell | +15.9 | BASE replay (5f7365f + 12 De |
| RTR058 | 2026-12-08T15:15 | buy | +14.9 | BASE replay (5f7365f + 12 De |
| RTR024 | 2026-11-13T10:55 | buy | +10.9 | BASE replay (5f7365f + 12 De |
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR002 | 2026-10-19T11:30 | sell | +8.7 | BASE replay (5f7365f + 12 De |
| RTR034 | 2026-11-26T11:30 | buy | +8.6 | BASE replay (5f7365f + 12 De |
| RTR052 | 2026-12-07T15:15 | buy | +8.1 | BASE replay (5f7365f + 12 De |
| RTR049 | 2026-12-07T11:30 | sell | +7.9 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| RTR022 | 2026-11-12T17:50 | buy | +7.1 | BASE replay (5f7365f + 12 De |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR000 | 2026-10-19T05:50 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| RTR033 | 2026-11-23T06:55 | sell | +3.7 | BASE replay (5f7365f + 12 De |
| RTR020 | 2026-11-11T08:30 | buy | +2.4 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR003 | 2026-10-20T11:20 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR018 | 2026-11-05T18:55 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR025 | 2026-11-13T13:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214061503-064e877d | 2026-12-14T06:15 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261214074503-57a9aec8 | 2026-12-14T07:45 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR029 | 2026-11-17T15:50 | sell | -10.2 | BASE replay (5f7365f + 12 De |
| RTR021 | 2026-11-11T11:10 | buy | -9.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261111111306-0b7cfb1d | 2026-11-11T11:13 | buy | -9.1 | live broker (DEMO) trade record |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR056 | 2026-12-08T12:15 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR055 | 2026-12-08T10:35 | sell | -6.2 | BASE replay (5f7365f + 12 De |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR019 | 2026-11-11T06:15 | buy | -5.5 | BASE replay (5f7365f + 12 De |
| RTR044 | 2026-12-02T14:45 | sell | -5.0 | BASE replay (5f7365f + 12 De |
| RTR047 | 2026-12-04T12:25 | sell | -4.9 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| RTR054 | 2026-12-08T08:45 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR030 | 2026-11-18T06:00 | buy | -2.7 | BASE replay (5f7365f + 12 De |
| RTR001 | 2026-10-19T09:00 | sell | -2.2 | BASE replay (5f7365f + 12 De |

#### Restriction: no range trade with less than the stop (12) to the opposite edge

- Removed 10 of 76 trades; removed net -22.8 pips.
- Profitable trades lost: 3 (11.1 pips). Losing trades avoided: 6 (-34.0 pips).
- Without vs with: net -88.5 → -65.7; max DD 131.9 → 102.8; win rate 39.5 → 40.9.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261202102513-ecf27a0d | 2026-12-02T10:25 | buy | -3.1 | live broker (DEMO) trade record |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |

#### Restriction: no range trade with less than 20 pips to the opposite edge

- Removed 21 of 76 trades; removed net -52.9 pips.
- Profitable trades lost: 6 (32.4 pips). Losing trades avoided: 13 (-85.0 pips).
- Without vs with: net -88.5 → -35.6; max DD 131.9 → 78.9; win rate 39.5 → 43.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR013 | 2026-10-28T09:40 | sell | +3.8 | BASE replay (5f7365f + 12 De |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR025 | 2026-11-13T13:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109151606-9ab0a4df | 2026-11-09T15:16 | buy | -6.0 | live broker (DEMO) trade record |
| RTR044 | 2026-12-02T14:45 | sell | -5.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261202102513-ecf27a0d | 2026-12-02T10:25 | buy | -3.1 | live broker (DEMO) trade record |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR008 | 2026-10-22T10:00 | sell | -1.2 | BASE replay (5f7365f + 12 De |

#### Restriction: no range trade more than 6 pips beyond the zone

- Removed 23 of 76 trades; removed net -7.8 pips.
- Profitable trades lost: 10 (60.3 pips). Losing trades avoided: 12 (-68.2 pips).
- Without vs with: net -88.5 → -80.7; max DD 131.9 → 119.5; win rate 39.5 → 37.7.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR002 | 2026-10-19T11:30 | sell | +8.7 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR022 | 2026-11-12T17:50 | buy | +7.1 | BASE replay (5f7365f + 12 De |
| LIVE-AB261207113507-d9e2323e | 2026-12-07T11:35 | sell | +6.1 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR000 | 2026-10-19T05:50 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR010 | 2026-10-23T06:30 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR060 | 2026-12-11T19:25 | buy | +1.7 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR019 | 2026-11-11T06:15 | buy | -5.5 | BASE replay (5f7365f + 12 De |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR001 | 2026-10-19T09:00 | sell | -2.2 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |

#### Restriction: no range trade more than 9 pips from the extreme

- Removed 14 of 76 trades; removed net 1.1 pips.
- Profitable trades lost: 5 (30.4 pips). Losing trades avoided: 8 (-28.9 pips).
- Without vs with: net -88.5 → -89.6; max DD 131.9 → 131.0; win rate 39.5 → 40.3.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR002 | 2026-10-19T11:30 | sell | +8.7 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR000 | 2026-10-19T05:50 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR010 | 2026-10-23T06:30 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR001 | 2026-10-19T09:00 | sell | -2.2 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |
| RTR048 | 2026-12-07T09:45 | sell | -1.3 | BASE replay (5f7365f + 12 De |

#### Restriction: no range trade in a range formed by exhaustion at a destination

- Removed 32 of 76 trades; removed net -61.0 pips.
- Profitable trades lost: 13 (67.1 pips). Losing trades avoided: 19 (-128.1 pips).
- Without vs with: net -88.5 → -27.5; max DD 131.9 → 82.8; win rate 39.5 → 38.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LIVE-AB261116172743-ffb9ef3e | 2026-11-16T17:27 | sell | +11.6 | live broker (DEMO) trade record |
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR049 | 2026-12-07T11:30 | sell | +7.9 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261207113507-d9e2323e | 2026-12-07T11:35 | sell | +6.1 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211192504-76f80cef | 2026-12-11T19:25 | buy | +2.4 | live broker (DEMO) trade record |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR060 | 2026-12-11T19:25 | buy | +1.7 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR014 | 2026-10-29T19:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214061503-064e877d | 2026-12-14T06:15 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261214074503-57a9aec8 | 2026-12-14T07:45 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR056 | 2026-12-08T12:15 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR007 | 2026-10-22T06:05 | sell | -5.2 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| RTR030 | 2026-11-18T06:00 | buy | -2.7 | BASE replay (5f7365f + 12 De |
| RTR006 | 2026-10-21T16:45 | sell | -2.1 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |
| RTR048 | 2026-12-07T09:45 | sell | -1.3 | BASE replay (5f7365f + 12 De |

### range trade: research / replay only (61 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 61 | 26 | 32 | 3 | 42.6 | -24.2 | 7.0 | -6.5 | 92.4 | 18.0 | 5.3 | 17.8 | 6.8 |

#### Entry's distance beyond the rejection zone's edge (pips; < 0 = inside the zone)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 to < 3 | 9 | 5 | 3 | 1 | 55.6 | 20.3 | 7.5 | -5.6 | 16.7 | 18.0 | 6.5 | 13.2 | 5.6 |
| 3 to < 6 | 20 | 8 | 11 | 1 | 40.0 | -2.4 | 7.6 | -5.8 | 23.6 | 17.6 | 5.7 | 14.1 | 6.3 |
| 6 to < 10 | 14 | 6 | 7 | 1 | 42.9 | -3.3 | 6.2 | -5.8 | 16.9 | 11.3 | 4.9 | 17.8 | 6.3 |
| < 0 | 11 | 4 | 7 | 0 | 36.4 | -31.8 | 6.6 | -8.3 | 38.6 | 13.3 | 4.1 | 16.8 | 8.9 |
| >= 10 | 3 | 2 | 1 | 0 | 66.7 | 7.6 | 4.9 | -2.2 | 2.2 | 13.3 | 8.2 | 9.0 | 5.6 |
| unknown | 4 | 1 | 3 | 0 | 25.0 | -14.6 | 11.2 | -8.6 | 24.0 | 11.9 | 3.1 | 12.8 | 8.4 |

#### Pips given up from the rejection's extreme to the entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 to < 6 | 11 | 6 | 4 | 1 | 54.5 | 8.7 | 6.7 | -7.9 | 23.1 | 17.6 | 7.8 | 14.1 | 6.4 |
| 6 to < 9 | 13 | 6 | 6 | 1 | 46.2 | 12.9 | 7.4 | -5.3 | 17.5 | 15.4 | 5.5 | 13.5 | 5.5 |
| 9 to < 12 | 6 | 2 | 3 | 1 | 33.3 | -5.9 | 6.6 | -6.3 | 14.6 | 10.6 | 4.1 | 17.8 | 6.8 |
| < 3 | 21 | 9 | 12 | 0 | 42.9 | -26.5 | 7.1 | -7.5 | 63.0 | 18.0 | 4.9 | 16.8 | 7.9 |
| >= 12 | 6 | 2 | 4 | 0 | 33.3 | 1.2 | 4.9 | -2.1 | 6.8 | 13.3 | 4.5 | 9.0 | 5.0 |
| unknown | 4 | 1 | 3 | 0 | 25.0 | -14.6 | 11.2 | -8.6 | 24.0 | 11.9 | 3.1 | 12.8 | 8.4 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 5 | 4 | 1 | 0 | 80.0 | 6.5 | 2.9 | -5.2 | 5.2 | 6.5 | 2.8 | 7.4 | 3.7 |
| emerging trend against | 28 | 14 | 12 | 2 | 50.0 | 36.4 | 8.4 | -6.8 | 36.4 | 18.0 | 7.2 | 16.8 | 6.9 |
| emerging trend with | 8 | 2 | 6 | 0 | 25.0 | -0.4 | 9.4 | -3.2 | 12.0 | 15.4 | 4.0 | 13.2 | 4.6 |
| ranging | 5 | 1 | 4 | 0 | 20.0 | -16.7 | 11.2 | -7.0 | 26.1 | 11.9 | 3.3 | 12.8 | 8.3 |
| trend against | 12 | 4 | 7 | 1 | 33.3 | -37.5 | 4.6 | -7.9 | 43.5 | 11.4 | 3.9 | 17.8 | 8.5 |
| trend with | 3 | 1 | 2 | 0 | 33.3 | -12.5 | 4.6 | -8.6 | 12.5 | 10.0 | 4.0 | 11.9 | 7.0 |

#### Remaining distance to the opposite range edge (pips)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 to < 20 | 9 | 3 | 5 | 1 | 33.3 | -12.1 | 7.1 | -6.6 | 27.2 | 13.3 | 6.1 | 13.8 | 5.9 |
| 20 to < 30 | 10 | 5 | 5 | 0 | 50.0 | 20.8 | 8.9 | -4.8 | 17.4 | 17.6 | 5.6 | 9.2 | 5.7 |
| < 12 | 6 | 2 | 3 | 1 | 33.3 | -15.0 | 1.9 | -6.3 | 18.8 | 3.6 | 1.8 | 11.9 | 5.4 |
| >= 30 | 32 | 15 | 16 | 1 | 46.9 | -3.3 | 6.8 | -6.6 | 41.2 | 18.0 | 5.9 | 17.8 | 7.4 |
| unknown | 4 | 1 | 3 | 0 | 25.0 | -14.6 | 11.2 | -8.6 | 24.0 | 11.9 | 3.1 | 12.8 | 8.4 |

#### How the range formed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| after a directional move stalled (EMERGING/TREND stall) | 7 | 2 | 5 | 0 | 28.6 | -31.8 | 5.4 | -8.5 | 31.8 | 8.8 | 3.4 | 14.1 | 7.6 |
| after a failed breakout (back inside) | 10 | 5 | 4 | 1 | 50.0 | 21.7 | 8.2 | -4.7 | 13.3 | 15.4 | 6.1 | 11.2 | 5.8 |
| after a move exhausted at its destination (AT BARRIER / REVERSAL RISK) | 23 | 10 | 13 | 0 | 43.5 | -31.6 | 4.7 | -6.0 | 63.4 | 13.3 | 4.4 | 17.8 | 7.0 |
| not seen this week (range from earlier) | 16 | 6 | 8 | 2 | 37.5 | -4.9 | 8.1 | -6.7 | 32.6 | 17.6 | 6.0 | 13.8 | 6.5 |
| other (CORRECTION down, hourly structure) | 3 | 2 | 1 | 0 | 66.7 | 21.7 | 12.2 | -2.8 | 2.8 | 18.0 | 10.8 | 5.8 | 5.3 |
| other (TREND down, hourly structure) | 2 | 1 | 1 | 0 | 50.0 | 0.7 | 10.9 | -10.2 | 10.2 | 11.3 | 4.8 | 16.8 | 10.1 |

#### Regime at entry (check: range trade should be RANGING)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING | 57 | 25 | 29 | 3 | 43.9 | -9.6 | 6.9 | -6.2 | 77.8 | 18.0 | 5.5 | 17.8 | 6.6 |
| REVERSAL RISK | 2 | 1 | 1 | 0 | 50.0 | -0.8 | 11.2 | -12.0 | 12.0 | 11.9 | 6.0 | 12.8 | 8.2 |
| TREND | 2 | 0 | 2 | 0 | 0.0 | -13.8 | – | -6.9 | 13.8 | 0.3 | 0.2 | 12.0 | 8.8 |

### range trade: live only (15 closed trades with context)


#### Overall

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 15 | 4 | 11 | 0 | 26.7 | -64.3 | 6.8 | -8.3 | 64.3 | 11.6 | 2.9 | 16.1 | 8.5 |

#### Entry's distance beyond the rejection zone's edge (pips; < 0 = inside the zone)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 to < 3 | 1 | 0 | 1 | 0 | 0.0 | -12.0 | – | -12.0 | 12.0 | -0.2 | -0.2 | 12.3 | 12.3 |
| 3 to < 6 | 3 | 1 | 2 | 0 | 33.3 | -12.7 | 2.4 | -7.5 | 12.7 | 5.9 | 3.4 | 12.7 | 6.5 |
| 6 to < 10 | 4 | 1 | 3 | 0 | 25.0 | -13.4 | 6.1 | -6.5 | 13.5 | 7.2 | 3.2 | 16.1 | 8.3 |
| < 0 | 2 | 0 | 2 | 0 | 0.0 | -15.1 | – | -7.5 | 15.1 | -0.2 | -0.3 | 11.0 | 9.9 |
| >= 10 | 2 | 1 | 1 | 0 | 50.0 | 1.3 | 7.3 | -6.0 | 6.0 | 7.3 | 4.8 | 7.8 | 6.0 |
| unknown | 3 | 1 | 2 | 0 | 33.3 | -12.4 | 11.6 | -12.0 | 12.4 | 11.6 | 4.2 | 15.5 | 10.4 |

#### Pips given up from the rejection's extreme to the entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 to < 6 | 2 | 1 | 1 | 0 | 50.0 | -0.7 | 2.4 | -3.1 | 3.1 | 2.4 | 2.1 | 5.0 | 3.4 |
| 6 to < 9 | 4 | 1 | 3 | 0 | 25.0 | -17.9 | 6.1 | -8.0 | 17.9 | 7.2 | 4.1 | 16.1 | 9.5 |
| < 3 | 4 | 0 | 4 | 0 | 0.0 | -39.1 | – | -9.8 | 39.1 | 5.9 | 1.2 | 12.7 | 11.2 |
| >= 12 | 2 | 1 | 1 | 0 | 50.0 | 5.8 | 7.3 | -1.5 | 1.5 | 7.3 | 2.9 | 4.2 | 3.6 |
| unknown | 3 | 1 | 2 | 0 | 33.3 | -12.4 | 11.6 | -12.0 | 12.4 | 11.6 | 4.2 | 15.5 | 10.4 |

#### 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 1 | 1 | 0 | 0 | 100.0 | 2.4 | 2.4 | – | 0.0 | 2.4 | 2.4 | 1.8 | 1.8 |
| emerging trend against | 2 | 0 | 2 | 0 | 0.0 | -24.0 | – | -12.0 | 24.0 | 5.9 | 2.9 | 12.7 | 12.5 |
| emerging trend with | 2 | 1 | 1 | 0 | 50.0 | 5.8 | 7.3 | -1.5 | 1.5 | 7.3 | 2.9 | 4.2 | 3.6 |
| ranging | 8 | 2 | 6 | 0 | 25.0 | -27.4 | 8.8 | -7.5 | 33.5 | 11.6 | 2.9 | 15.5 | 8.4 |
| trend against | 2 | 0 | 2 | 0 | 0.0 | -21.1 | – | -10.6 | 21.1 | 7.2 | 3.4 | 16.1 | 13.6 |

#### Remaining distance to the opposite range edge (pips)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 to < 20 | 2 | 0 | 2 | 0 | 0.0 | -18.0 | – | -9.0 | 18.0 | 7.2 | 3.5 | 16.1 | 12.5 |
| 20 to < 30 | 1 | 1 | 0 | 0 | 100.0 | 6.1 | 6.1 | – | 0.0 | 6.7 | 6.7 | 7.6 | 7.6 |
| < 12 | 4 | 1 | 3 | 0 | 25.0 | -7.8 | 7.3 | -5.0 | 15.1 | 7.3 | 2.9 | 7.8 | 5.8 |
| >= 30 | 5 | 1 | 4 | 0 | 20.0 | -32.2 | 2.4 | -8.7 | 32.2 | 5.9 | 1.2 | 12.7 | 8.2 |
| unknown | 3 | 1 | 2 | 0 | 33.3 | -12.4 | 11.6 | -12.0 | 12.4 | 11.6 | 4.2 | 15.5 | 10.4 |

#### How the range formed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| after a directional move stalled (EMERGING/TREND stall) | 2 | 1 | 1 | 0 | 50.0 | -4.7 | 7.3 | -12.0 | 12.0 | 7.3 | 3.5 | 12.5 | 8.3 |
| after a failed breakout (back inside) | 1 | 0 | 1 | 0 | 0.0 | -9.1 | – | -9.1 | 9.1 | -0.5 | -0.5 | 11.0 | 11.0 |
| after a move exhausted at its destination (AT BARRIER / REVERSAL RISK) | 9 | 3 | 6 | 0 | 33.3 | -29.4 | 6.7 | -8.2 | 36.0 | 11.6 | 3.8 | 16.1 | 7.9 |
| not seen this week (range from earlier) | 3 | 0 | 3 | 0 | 0.0 | -21.1 | – | -7.0 | 21.1 | 1.9 | 1.0 | 15.5 | 9.8 |

#### Regime at entry (check: range trade should be RANGING)

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANGING | 12 | 3 | 9 | 0 | 25.0 | -51.9 | 5.3 | -7.5 | 51.9 | 7.3 | 2.6 | 16.1 | 8.1 |
| REVERSAL RISK | 1 | 1 | 0 | 0 | 100.0 | 11.6 | 11.6 | – | 0.0 | 11.6 | 11.6 | 3.3 | 3.3 |
| TREND | 2 | 0 | 2 | 0 | 0.0 | -24.0 | – | -12.0 | 24.0 | 1.2 | 0.4 | 15.5 | 14.0 |

## Supplement A: range trade, rejection edge <= 30 min before entry
### Range trade, rejection edge <= 30 min before entry (51 trades)


#### Entry's distance from the rejection zone's edge

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 to < 3 | 8 | 4 | 3 | 1 | 50.0 | 7.9 | 8.9 | -9.2 | 15.5 | 18.0 | 6.5 | 13.2 | 6.7 |
| 3 to < 6 | 21 | 9 | 11 | 1 | 42.9 | 8.9 | 7.0 | -5.0 | 21.3 | 17.6 | 5.5 | 14.1 | 5.7 |
| 6 to < 10 | 14 | 4 | 9 | 1 | 28.6 | -34.5 | 5.0 | -6.1 | 34.5 | 10.1 | 3.3 | 17.8 | 7.2 |
| < 0 | 6 | 2 | 4 | 0 | 33.3 | -23.4 | 5.5 | -8.6 | 25.8 | 13.3 | 4.7 | 16.8 | 10.3 |
| >= 10 | 2 | 1 | 1 | 0 | 50.0 | 1.3 | 7.3 | -6.0 | 6.0 | 7.3 | 4.8 | 7.8 | 6.0 |

#### Pips given up from the rejection's extreme

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 to < 6 | 13 | 7 | 5 | 1 | 53.8 | 8.0 | 6.1 | -6.9 | 23.1 | 17.6 | 7.0 | 14.1 | 6.0 |
| 6 to < 9 | 14 | 6 | 7 | 1 | 42.9 | 2.5 | 6.8 | -5.5 | 12.0 | 15.4 | 5.1 | 16.1 | 5.7 |
| 9 to < 12 | 4 | 0 | 3 | 1 | 0.0 | -19.2 | – | -6.3 | 19.2 | 4.1 | 1.0 | 17.8 | 9.2 |
| < 3 | 15 | 6 | 9 | 0 | 40.0 | -30.5 | 7.8 | -8.6 | 49.0 | 18.0 | 5.2 | 16.8 | 8.8 |
| >= 12 | 5 | 1 | 4 | 0 | 20.0 | -0.6 | 7.3 | -2.0 | 7.9 | 7.3 | 1.6 | 5.8 | 4.1 |

#### Time from the rejection candle to the entry

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 min | 11 | 4 | 7 | 0 | 36.4 | -19.4 | 5.9 | -6.2 | 21.7 | 8.7 | 3.8 | 16.1 | 6.9 |
| 15-30 min | 16 | 8 | 8 | 0 | 50.0 | -3.2 | 7.2 | -7.6 | 49.0 | 18.0 | 6.7 | 16.8 | 8.1 |
| 5 min (next candle) | 24 | 8 | 13 | 3 | 33.3 | -17.2 | 7.0 | -5.6 | 35.8 | 17.6 | 4.3 | 17.8 | 5.9 |

#### 5-minute state

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 4 | 4 | 0 | 0 | 100.0 | 12.5 | 3.1 | – | 0.0 | 6.5 | 3.5 | 2.5 | 2.1 |
| emerging trend against | 21 | 10 | 9 | 2 | 47.6 | 17.4 | 8.9 | -7.9 | 27.1 | 18.0 | 7.2 | 16.8 | 7.2 |
| emerging trend with | 9 | 3 | 6 | 0 | 33.3 | 6.6 | 8.7 | -3.3 | 12.0 | 15.4 | 3.8 | 13.2 | 4.3 |
| ranging | 6 | 1 | 5 | 0 | 16.7 | -17.1 | 6.1 | -4.6 | 23.2 | 6.7 | 2.5 | 8.8 | 7.2 |
| trend against | 9 | 2 | 6 | 1 | 22.2 | -42.1 | 1.9 | -7.6 | 42.1 | 11.4 | 4.1 | 17.8 | 9.6 |
| trend with | 2 | 0 | 2 | 0 | 0.0 | -17.1 | – | -8.6 | 17.1 | 2.8 | 0.9 | 11.9 | 9.7 |

#### Remaining to the opposite edge

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 to < 20 | 10 | 3 | 6 | 1 | 30.0 | -18.1 | 7.1 | -6.5 | 21.2 | 13.3 | 6.1 | 16.1 | 6.6 |
| 20 to < 30 | 10 | 6 | 4 | 0 | 60.0 | 32.1 | 8.5 | -4.7 | 17.4 | 17.6 | 6.3 | 9.2 | 5.7 |
| < 12 | 9 | 2 | 6 | 1 | 22.2 | -24.4 | 4.8 | -5.7 | 31.7 | 7.3 | 2.2 | 11.9 | 5.7 |
| >= 30 | 22 | 9 | 12 | 1 | 40.9 | -29.4 | 6.2 | -7.1 | 35.5 | 18.0 | 5.0 | 17.8 | 7.9 |

#### How the range formed

| Condition | Trades | W | L | BE | Win % | Net pips | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| after a directional move stalled (EMERGING/TREND stall) | 6 | 3 | 3 | 0 | 50.0 | -0.5 | 6.1 | -6.2 | 12.0 | 8.8 | 5.0 | 14.1 | 5.5 |
| after a failed breakout (back inside) | 4 | 2 | 1 | 1 | 50.0 | 15.9 | 8.8 | -1.2 | 1.2 | 15.4 | 6.4 | 7.6 | 4.2 |
| after a move exhausted at its destination (AT BARRIER / REVERSAL RISK) | 25 | 9 | 16 | 0 | 36.0 | -63.9 | 4.9 | -6.8 | 71.9 | 12.9 | 3.8 | 17.8 | 7.6 |
| not seen this week (range from earlier) | 12 | 4 | 6 | 2 | 33.3 | -2.8 | 8.2 | -6.0 | 22.3 | 17.6 | 5.9 | 13.8 | 6.3 |
| other (CORRECTION down, hourly structure) | 3 | 2 | 1 | 0 | 66.7 | 21.7 | 12.2 | -2.8 | 2.8 | 18.0 | 10.8 | 5.8 | 5.3 |
| other (TREND down, hourly structure) | 1 | 0 | 1 | 0 | 0.0 | -10.2 | – | -10.2 | 10.2 | -1.7 | -1.7 | 16.8 | 16.8 |

## Supplement B: narrower restrictions, robustness by source, combinations
### LSR: narrower restrictions and robustness by source

#### Restriction: no LSR against an EMERGING hourly regime

- Removed 9 of 155 trades; removed net -123.5 pips.
- Profitable trades lost: 1 (8.9 pips). Losing trades avoided: 8 (-132.4 pips).
- Without vs with: net 671.0 → 794.5; max DD 98.0 → 77.7; win rate 52.9 → 55.5.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR096 | 2024-01-05T16:48 | sell | +8.9 | LSR research (vendor ticks,  |
| LSRR095 | 2024-01-05T11:27 | buy | -22.1 | LSR research (vendor ticks,  |
| LSRR059 | 2025-03-03T11:53 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR050 | 2024-11-18T17:17 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR098 | 2024-01-25T16:01 | buy | -18.4 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261214150612-78198997 | 2026-12-14T15:06 | buy | -17.8 | live broker (DEMO) trade record |
| LSRR106 | 2024-09-24T09:01 | sell | -17.4 | LSR research (vendor ticks,  |
| LIVE-AB261214173302-824ac7df | 2026-12-14T17:33 | buy | -1.1 | live broker (DEMO) trade record |

##### no LSR against an EMERGING hourly regime: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 6 of 148 | 1 (+8.9) | 5 (-95.5) | +86.6 | 98.0 → 77.7 |
| live | 3 of 7 | 0 (+0.0) | 3 (-36.9) | +36.9 | 71.8 → 34.9 |

#### Restriction: no LSR against a TREND hourly regime

- Removed 5 of 155 trades; removed net 237.4 pips.
- Profitable trades lost: 5 (237.4 pips). Losing trades avoided: 0 (0 pips).
- Without vs with: net 671.0 → 433.6; max DD 98.0 → 132.1; win rate 52.9 → 51.3.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR078 | 2025-08-22T08:53 | buy | +125.3 | LSR research (vendor ticks,  |
| LSRR002 | 2025-07-01T09:48 | sell | +38.4 | LSR research (vendor ticks,  |
| LSRR110 | 2024-11-01T07:55 | buy | +34.1 | LSR research (vendor ticks,  |
| LSRR053 | 2025-01-06T12:51 | sell | +30.0 | LSR research (vendor ticks,  |
| LSRR016 | 2025-10-09T08:20 | buy | +9.6 | LSR research (vendor ticks,  |

##### no LSR against a TREND hourly regime: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 5 of 148 | 5 (+237.4) | 0 (+0.0) | -237.4 | 98.0 → 132.1 |
| live | 0 of 7 | 0 (+0.0) | 0 (+0.0) | +0.0 | 71.8 → 71.8 |

#### Restriction: no LSR against the exhausted move in REVERSAL RISK

- Removed 9 of 155 trades; removed net -28.9 pips.
- Profitable trades lost: 4 (62.6 pips). Losing trades avoided: 5 (-91.5 pips).
- Without vs with: net 671.0 → 699.9; max DD 98.0 → 98.0; win rate 52.9 → 53.4.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR136 | 2025-07-21T09:12 | buy | +35.0 | LSR research (vendor ticks,  |
| LSRR071 | 2025-05-30T06:00 | sell | +10.0 | LSR research (vendor ticks,  |
| LSRR137 | 2025-09-09T06:04 | sell | +9.2 | LSR research (vendor ticks,  |
| LSRR127 | 2025-02-05T15:54 | sell | +8.4 | LSR research (vendor ticks,  |
| LSRR061 | 2025-03-03T16:07 | sell | -19.6 | LSR research (vendor ticks,  |
| LSRR065 | 2025-03-18T15:33 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR072 | 2025-05-30T08:07 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR063 | 2025-03-18T06:04 | sell | -17.9 | LSR research (vendor ticks,  |
| LSRR040 | 2024-02-20T17:25 | buy | -17.2 | LSR research (vendor ticks,  |

##### no LSR against the exhausted move in REVERSAL RISK: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 9 of 148 | 4 (+62.6) | 5 (-91.5) | +28.9 | 98.0 → 98.0 |
| live | 0 of 7 | 0 (+0.0) | 0 (+0.0) | +0.0 | 71.8 → 71.8 |

#### Restriction: no LSR with the exhausted move in REVERSAL RISK

- Removed 11 of 155 trades; removed net 83.9 pips.
- Profitable trades lost: 7 (140.0 pips). Losing trades avoided: 4 (-56.1 pips).
- Without vs with: net 671.0 → 587.1; max DD 98.0 → 109.2; win rate 52.9 → 52.1.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR041 | 2024-04-22T06:12 | sell | +48.0 | LSR research (vendor ticks,  |
| LSRR070 | 2025-04-24T15:47 | buy | +26.5 | LSR research (vendor ticks,  |
| LSRR037 | 2024-01-12T15:38 | sell | +22.7 | LSR research (vendor ticks,  |
| LSRR129 | 2025-02-14T12:18 | buy | +12.1 | LSR research (vendor ticks,  |
| LSRR047 | 2024-10-07T13:50 | buy | +11.2 | LSR research (vendor ticks,  |
| LSRR084 | 2025-10-21T07:37 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR085 | 2025-10-21T14:35 | sell | +9.7 | LSR research (vendor ticks,  |
| LSRR135 | 2025-07-21T06:55 | sell | -18.2 | LSR research (vendor ticks,  |
| LIVE-AB261215125732-0f3a0aef | 2026-12-15T12:57 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR080 | 2025-10-06T08:58 | sell | -15.6 | LSR research (vendor ticks,  |
| LSRR147 | 2026-02-20T16:46 | buy | -4.3 | LSR research (vendor ticks,  |

##### no LSR with the exhausted move in REVERSAL RISK: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 10 of 148 | 7 (+140.0) | 3 (-38.1) | -101.9 | 98.0 → 109.2 |
| live | 1 of 7 | 0 (+0.0) | 1 (-18.0) | +18.0 | 71.8 → 54.9 |

#### Restriction: no LSR with an EMERGING/TREND hourly regime

- Removed 23 of 155 trades; removed net -28.4 pips.
- Profitable trades lost: 12 (160.7 pips). Losing trades avoided: 11 (-189.1 pips).
- Without vs with: net 671.0 → 699.4; max DD 98.0 → 94.0; win rate 52.9 → 53.0.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR018 | 2025-10-09T14:02 | sell | +57.5 | LSR research (vendor ticks,  |
| LSRR144 | 2026-01-26T07:02 | buy | +17.3 | LSR research (vendor ticks,  |
| LSRR060 | 2025-03-03T12:40 | buy | +9.6 | LSR research (vendor ticks,  |
| LSRR027 | 2026-01-12T11:59 | buy | +9.6 | LSR research (vendor ticks,  |
| LSRR017 | 2025-10-09T11:52 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR126 | 2025-02-05T14:52 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR128 | 2025-02-14T07:01 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR102 | 2024-08-16T06:00 | buy | +9.3 | LSR research (vendor ticks,  |
| LSRR001 | 2025-07-01T08:22 | buy | +9.3 | LSR research (vendor ticks,  |
| LSRR054 | 2025-01-06T15:40 | buy | +9.2 | LSR research (vendor ticks,  |
| LSRR015 | 2025-10-09T07:14 | sell | +9.2 | LSR research (vendor ticks,  |
| LSRR055 | 2025-01-06T17:39 | buy | +1.4 | LSR research (vendor ticks,  |
| LSRR042 | 2024-04-22T15:00 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR109 | 2024-11-01T06:05 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR052 | 2025-01-06T08:57 | buy | -18.5 | LSR research (vendor ticks,  |
| LSRR036 | 2024-01-12T14:59 | sell | -18.4 | LSR research (vendor ticks,  |
| LSRR077 | 2025-08-22T06:00 | sell | -18.3 | LSR research (vendor ticks,  |
| LSRR107 | 2024-09-24T13:32 | buy | -18.2 | LSR research (vendor ticks,  |
| LSRR125 | 2025-02-05T14:09 | buy | -18.2 | LSR research (vendor ticks,  |
| LSRR011 | 2025-09-02T11:24 | sell | -18.1 | LSR research (vendor ticks,  |
| LIVE-AB261215073803-f016d3a2 | 2026-12-15T07:38 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR134 | 2025-07-21T06:01 | sell | -17.8 | LSR research (vendor ticks,  |
| LSRR028 | 2026-01-12T14:39 | buy | -6.6 | LSR research (vendor ticks,  |

##### no LSR with an EMERGING/TREND hourly regime: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 22 of 148 | 12 (+160.7) | 10 (-171.1) | +10.4 | 98.0 → 94.0 |
| live | 1 of 7 | 0 (+0.0) | 1 (-18.0) | +18.0 | 71.8 → 53.8 |

#### Restriction: no LSR in AT BARRIER

- Removed 14 of 155 trades; removed net -5.4 pips.
- Profitable trades lost: 7 (111.3 pips). Losing trades avoided: 7 (-116.7 pips).
- Without vs with: net 671.0 → 676.4; max DD 98.0 → 90.6; win rate 52.9 → 53.2.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR024 | 2025-08-14T07:23 | sell | +51.6 | LSR research (vendor ticks,  |
| LSRR124 | 2025-02-05T07:55 | buy | +15.7 | LSR research (vendor ticks,  |
| LSRR064 | 2025-03-18T07:43 | sell | +14.1 | LSR research (vendor ticks,  |
| LSRR000 | 2025-07-01T06:00 | buy | +9.9 | LSR research (vendor ticks,  |
| LSRR030 | 2025-09-29T13:05 | sell | +9.5 | LSR research (vendor ticks,  |
| LSRR083 | 2025-10-21T06:06 | buy | +9.4 | LSR research (vendor ticks,  |
| LSRR082 | 2025-10-06T15:07 | sell | +1.1 | LSR research (vendor ticks,  |
| LSRR051 | 2025-01-06T07:00 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR058 | 2025-03-03T10:44 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR029 | 2025-09-29T06:02 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR081 | 2025-10-06T14:16 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR139 | 2025-10-15T06:02 | buy | -17.0 | LSR research (vendor ticks,  |
| LSRR008 | 2025-08-15T13:06 | buy | -7.7 | LSR research (vendor ticks,  |

##### no LSR in AT BARRIER: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 14 of 148 | 7 (+111.3) | 7 (-116.7) | +5.4 | 98.0 → 83.8 |
| live | 0 of 7 | 0 (+0.0) | 0 (+0.0) | +0.0 | 71.8 → 71.8 |

#### Restriction: no LSR against an established 5-minute trend

- Removed 29 of 155 trades; removed net 74.9 pips.
- Profitable trades lost: 14 (313.1 pips). Losing trades avoided: 15 (-238.2 pips).
- Without vs with: net 671.0 → 596.1; max DD 98.0 → 120.1; win rate 52.9 → 54.0.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR024 | 2025-08-14T07:23 | sell | +51.6 | LSR research (vendor ticks,  |
| LSRR122 | 2024-12-09T16:03 | sell | +43.1 | LSR research (vendor ticks,  |
| LSRR002 | 2025-07-01T09:48 | sell | +38.4 | LSR research (vendor ticks,  |
| LSRR069 | 2025-04-24T06:01 | buy | +27.8 | LSR research (vendor ticks,  |
| LSRR044 | 2024-07-11T14:58 | sell | +20.6 | LSR research (vendor ticks,  |
| LSRR064 | 2025-03-18T07:43 | sell | +14.1 | LSR research (vendor ticks,  |
| LSRR088 | 2025-11-18T12:04 | buy | +10.4 | LSR research (vendor ticks,  |
| LSRR046 | 2024-10-07T09:37 | buy | +9.8 | LSR research (vendor ticks,  |
| LSRR006 | 2025-07-07T14:14 | sell | +9.8 | LSR research (vendor ticks,  |
| LSRR075 | 2025-06-02T13:47 | buy | +9.7 | LSR research (vendor ticks,  |
| LSRR137 | 2025-09-09T06:04 | sell | +9.2 | LSR research (vendor ticks,  |
| LSRR143 | 2025-12-08T09:35 | buy | +6.0 | LSR research (vendor ticks,  |
| LSRR082 | 2025-10-06T15:07 | sell | +1.1 | LSR research (vendor ticks,  |
| LSRR095 | 2024-01-05T11:27 | buy | -22.1 | LSR research (vendor ticks,  |
| LSRR059 | 2025-03-03T11:53 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR007 | 2025-08-15T06:00 | sell | -19.1 | LSR research (vendor ticks,  |
| LSRR142 | 2025-12-08T07:00 | buy | -19.0 | LSR research (vendor ticks,  |
| LSRR098 | 2024-01-25T16:01 | buy | -18.4 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR135 | 2025-07-21T06:55 | sell | -18.2 | LSR research (vendor ticks,  |
| LSRR029 | 2025-09-29T06:02 | sell | -18.1 | LSR research (vendor ticks,  |
| LSRR081 | 2025-10-06T14:16 | sell | -18.1 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LSRR134 | 2025-07-21T06:01 | sell | -17.8 | LSR research (vendor ticks,  |
| LSRR076 | 2025-06-02T16:33 | buy | -12.6 | LSR research (vendor ticks,  |
| LIVE-AB261215161016-bc98018f | 2026-12-15T16:10 | sell | -11.8 | live broker (DEMO) trade record |
| LSRR031 | 2025-09-29T15:49 | buy | -5.3 | LSR research (vendor ticks,  |
| LSRR133 | 2025-04-18T15:00 | sell | -2.4 | LSR research (vendor ticks,  |

##### no LSR against an established 5-minute trend: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 27 of 148 | 14 (+313.1) | 13 (-208.4) | -104.7 | 98.0 → 120.1 |
| live | 2 of 7 | 0 (+0.0) | 2 (-29.8) | +29.8 | 71.8 → 42.0 |

#### Restriction: no LSR towards a level within 20 pips

- Removed 15 of 155 trades; removed net 95.1 pips.
- Profitable trades lost: 7 (222.8 pips). Losing trades avoided: 8 (-127.7 pips).
- Without vs with: net 671.0 → 575.9; max DD 98.0 → 126.4; win rate 52.9 → 53.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LSRR062 | 2025-03-11T06:03 | buy | +61.5 | LSR research (vendor ticks,  |
| LSRR043 | 2024-07-11T06:00 | buy | +49.0 | LSR research (vendor ticks,  |
| LSRR041 | 2024-04-22T06:12 | sell | +48.0 | LSR research (vendor ticks,  |
| LSRR070 | 2025-04-24T15:47 | buy | +26.5 | LSR research (vendor ticks,  |
| LSRR108 | 2024-09-24T16:00 | buy | +18.6 | LSR research (vendor ticks,  |
| LSRR013 | 2026-01-23T07:00 | buy | +10.0 | LSR research (vendor ticks,  |
| LSRR054 | 2025-01-06T15:40 | buy | +9.2 | LSR research (vendor ticks,  |
| LSRR050 | 2024-11-18T17:17 | sell | -18.5 | LSR research (vendor ticks,  |
| LSRR052 | 2025-01-06T08:57 | buy | -18.5 | LSR research (vendor ticks,  |
| LSRR049 | 2024-11-18T16:22 | sell | -18.2 | LSR research (vendor ticks,  |
| LIVE-AB261214093501-1dd369e9 | 2026-12-14T09:35 | buy | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261215073803-f016d3a2 | 2026-12-15T07:38 | sell | -18.0 | live broker (DEMO) trade record |
| LIVE-AB261215125732-0f3a0aef | 2026-12-15T12:57 | sell | -18.0 | live broker (DEMO) trade record |
| LSRR106 | 2024-09-24T09:01 | sell | -17.4 | LSR research (vendor ticks,  |
| LIVE-AB261214173302-824ac7df | 2026-12-14T17:33 | buy | -1.1 | live broker (DEMO) trade record |

##### no LSR towards a level within 20 pips: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 11 of 148 | 7 (+222.8) | 4 (-72.6) | -150.2 | 98.0 → 126.4 |
| live | 4 of 7 | 0 (+0.0) | 4 (-55.1) | +55.1 | 71.8 → 17.8 |

### Range trade: robustness by source and combinations

#### Restriction: no range trade against an established 5-minute trend

- Removed 14 of 76 trades; removed net -58.6 pips.
- Profitable trades lost: 4 (18.3 pips). Losing trades avoided: 9 (-76.5 pips).
- Without vs with: net -88.5 → -29.9; max DD 131.9 → 96.7; win rate 39.5 → 41.9.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| RTR020 | 2026-11-11T08:30 | buy | +2.4 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR021 | 2026-11-11T11:10 | buy | -9.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261111111306-0b7cfb1d | 2026-11-11T11:13 | buy | -9.1 | live broker (DEMO) trade record |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR047 | 2026-12-04T12:25 | sell | -4.9 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |

##### no range trade against an established 5-minute trend: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 12 of 61 | 4 (+18.3) | 7 (-55.4) | +37.5 | 92.4 → 66.3 |
| live | 2 of 15 | 0 (+0.0) | 2 (-21.1) | +21.1 | 64.3 → 50.5 |

#### Restriction: no range trade with less than 20 pips to the opposite edge

- Removed 21 of 76 trades; removed net -52.9 pips.
- Profitable trades lost: 6 (32.4 pips). Losing trades avoided: 13 (-85.0 pips).
- Without vs with: net -88.5 → -35.6; max DD 131.9 → 78.9; win rate 39.5 → 43.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR013 | 2026-10-28T09:40 | sell | +3.8 | BASE replay (5f7365f + 12 De |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR025 | 2026-11-13T13:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109151606-9ab0a4df | 2026-11-09T15:16 | buy | -6.0 | live broker (DEMO) trade record |
| RTR044 | 2026-12-02T14:45 | sell | -5.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261202102513-ecf27a0d | 2026-12-02T10:25 | buy | -3.1 | live broker (DEMO) trade record |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR008 | 2026-10-22T10:00 | sell | -1.2 | BASE replay (5f7365f + 12 De |

##### no range trade with less than 20 pips to the opposite edge: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 15 of 61 | 5 (+25.1) | 8 (-51.9) | +27.1 | 92.4 → 57.8 |
| live | 6 of 15 | 1 (+7.3) | 5 (-33.1) | +25.8 | 64.3 → 38.5 |

#### Restriction: no range trade in a range formed by exhaustion at a destination

- Removed 32 of 76 trades; removed net -61.0 pips.
- Profitable trades lost: 13 (67.1 pips). Losing trades avoided: 19 (-128.1 pips).
- Without vs with: net -88.5 → -27.5; max DD 131.9 → 82.8; win rate 39.5 → 38.6.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LIVE-AB261116172743-ffb9ef3e | 2026-11-16T17:27 | sell | +11.6 | live broker (DEMO) trade record |
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR049 | 2026-12-07T11:30 | sell | +7.9 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261207113507-d9e2323e | 2026-12-07T11:35 | sell | +6.1 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211192504-76f80cef | 2026-12-11T19:25 | buy | +2.4 | live broker (DEMO) trade record |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR060 | 2026-12-11T19:25 | buy | +1.7 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR014 | 2026-10-29T19:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214061503-064e877d | 2026-12-14T06:15 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261214074503-57a9aec8 | 2026-12-14T07:45 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR056 | 2026-12-08T12:15 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR007 | 2026-10-22T06:05 | sell | -5.2 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| RTR030 | 2026-11-18T06:00 | buy | -2.7 | BASE replay (5f7365f + 12 De |
| RTR006 | 2026-10-21T16:45 | sell | -2.1 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |
| RTR048 | 2026-12-07T09:45 | sell | -1.3 | BASE replay (5f7365f + 12 De |

##### no range trade in a range formed by exhaustion at a destination: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 23 of 61 | 10 (+47.0) | 13 (-78.6) | +31.6 | 92.4 → 43.7 |
| live | 9 of 15 | 3 (+20.1) | 6 (-49.5) | +29.4 | 64.3 → 42.2 |

#### Restriction: no range trade more than 6 pips from the zone

- Removed 23 of 76 trades; removed net -7.8 pips.
- Profitable trades lost: 10 (60.3 pips). Losing trades avoided: 12 (-68.2 pips).
- Without vs with: net -88.5 → -80.7; max DD 131.9 → 119.5; win rate 39.5 → 37.7.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR002 | 2026-10-19T11:30 | sell | +8.7 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR022 | 2026-11-12T17:50 | buy | +7.1 | BASE replay (5f7365f + 12 De |
| LIVE-AB261207113507-d9e2323e | 2026-12-07T11:35 | sell | +6.1 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR000 | 2026-10-19T05:50 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR010 | 2026-10-23T06:30 | sell | +4.6 | BASE replay (5f7365f + 12 De |
| RTR060 | 2026-12-11T19:25 | buy | +1.7 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR019 | 2026-11-11T06:15 | buy | -5.5 | BASE replay (5f7365f + 12 De |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR001 | 2026-10-19T09:00 | sell | -2.2 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |

##### no range trade more than 6 pips from the zone: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 17 of 61 | 8 (+46.9) | 8 (-42.7) | -4.3 | 92.4 → 92.0 |
| live | 6 of 15 | 2 (+13.4) | 4 (-25.5) | +12.1 | 64.3 → 52.2 |

#### Restriction: combination: 5-minute trend against OR < 20 to the opposite edge

- Removed 32 of 76 trades; removed net -87.1 pips.
- Profitable trades lost: 10 (50.7 pips). Losing trades avoided: 20 (-137.5 pips).
- Without vs with: net -88.5 → -1.4; max DD 131.9 → 59.2; win rate 39.5 → 45.5.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| RTR013 | 2026-10-28T09:40 | sell | +3.8 | BASE replay (5f7365f + 12 De |
| RTR020 | 2026-11-11T08:30 | buy | +2.4 | BASE replay (5f7365f + 12 De |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR025 | 2026-11-13T13:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR021 | 2026-11-11T11:10 | buy | -9.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261111111306-0b7cfb1d | 2026-11-11T11:13 | buy | -9.1 | live broker (DEMO) trade record |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109151606-9ab0a4df | 2026-11-09T15:16 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR044 | 2026-12-02T14:45 | sell | -5.0 | BASE replay (5f7365f + 12 De |
| RTR047 | 2026-12-04T12:25 | sell | -4.9 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261202102513-ecf27a0d | 2026-12-02T10:25 | buy | -3.1 | live broker (DEMO) trade record |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR008 | 2026-10-22T10:00 | sell | -1.2 | BASE replay (5f7365f + 12 De |

##### combination: 5-minute trend against OR < 20 to the opposite edge: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 25 of 61 | 9 (+43.4) | 14 (-95.3) | +52.2 | 92.4 → 47.2 |
| live | 7 of 15 | 1 (+7.3) | 6 (-42.2) | +34.9 | 64.3 → 29.4 |

#### Restriction: combination: 5-minute trend against OR < 20 OR exhaustion-formed

- Removed 49 of 76 trades; removed net -105.5 pips.
- Profitable trades lost: 17 (90.6 pips). Losing trades avoided: 30 (-195.8 pips).
- Without vs with: net -88.5 → 17.0; max DD 131.9 → 41.8; win rate 39.5 → 48.1.

| Trade | Time (UTC) | Dir | Pips | Source |
|---|---|---|---|---|
| LIVE-AB261116172743-ffb9ef3e | 2026-11-16T17:27 | sell | +11.6 | live broker (DEMO) trade record |
| RTR016 | 2026-11-03T08:15 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR057 | 2026-12-08T14:40 | sell | +10.0 | BASE replay (5f7365f + 12 De |
| RTR049 | 2026-12-07T11:30 | sell | +7.9 | BASE replay (5f7365f + 12 De |
| RTR043 | 2026-12-02T14:10 | buy | +7.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214143006-c493b5ed | 2026-12-14T14:30 | sell | +7.3 | live broker (DEMO) trade record |
| LIVE-AB261207113507-d9e2323e | 2026-12-07T11:35 | sell | +6.1 | live broker (DEMO) trade record |
| RTR045 | 2026-12-03T12:25 | buy | +5.2 | BASE replay (5f7365f + 12 De |
| RTR046 | 2026-12-03T16:40 | buy | +5.0 | BASE replay (5f7365f + 12 De |
| RTR037 | 2026-11-27T16:25 | buy | +4.4 | BASE replay (5f7365f + 12 De |
| RTR013 | 2026-10-28T09:40 | sell | +3.8 | BASE replay (5f7365f + 12 De |
| RTR020 | 2026-11-11T08:30 | buy | +2.4 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211192504-76f80cef | 2026-12-11T19:25 | buy | +2.4 | live broker (DEMO) trade record |
| RTR041 | 2026-12-01T18:40 | buy | +2.2 | BASE replay (5f7365f + 12 De |
| RTR060 | 2026-12-11T19:25 | buy | +1.7 | BASE replay (5f7365f + 12 De |
| RTR042 | 2026-12-01T19:35 | buy | +1.6 | BASE replay (5f7365f + 12 De |
| RTR050 | 2026-12-07T13:10 | buy | +1.5 | BASE replay (5f7365f + 12 De |
| RTR014 | 2026-10-29T19:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR025 | 2026-11-13T13:45 | sell | -12.0 | BASE replay (5f7365f + 12 De |
| RTR031 | 2026-11-18T15:50 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| RTR040 | 2026-12-01T14:20 | buy | -12.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261214061503-064e877d | 2026-12-14T06:15 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261214074503-57a9aec8 | 2026-12-14T07:45 | buy | -12.0 | live broker (DEMO) trade record |
| LIVE-AB261215150006-16439967 | 2026-12-15T15:00 | sell | -12.0 | live broker (DEMO) trade record |
| RTR012 | 2026-10-27T10:20 | sell | -11.1 | BASE replay (5f7365f + 12 De |
| RTR021 | 2026-11-11T11:10 | buy | -9.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261111111306-0b7cfb1d | 2026-11-11T11:13 | buy | -9.1 | live broker (DEMO) trade record |
| RTR017 | 2026-11-05T11:20 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR056 | 2026-12-08T12:15 | buy | -7.7 | BASE replay (5f7365f + 12 De |
| RTR009 | 2026-10-22T15:35 | sell | -6.0 | BASE replay (5f7365f + 12 De |
| LIVE-AB261109135504-b4f4dcfb | 2026-11-09T13:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109145506-676341b4 | 2026-11-09T14:55 | buy | -6.0 | live broker (DEMO) trade record |
| LIVE-AB261109151606-9ab0a4df | 2026-11-09T15:16 | buy | -6.0 | live broker (DEMO) trade record |
| RTR004 | 2026-10-21T09:10 | sell | -5.5 | BASE replay (5f7365f + 12 De |
| RTR007 | 2026-10-22T06:05 | sell | -5.2 | BASE replay (5f7365f + 12 De |
| RTR044 | 2026-12-02T14:45 | sell | -5.0 | BASE replay (5f7365f + 12 De |
| RTR047 | 2026-12-04T12:25 | sell | -4.9 | BASE replay (5f7365f + 12 De |
| RTR026 | 2026-11-16T15:05 | buy | -3.5 | BASE replay (5f7365f + 12 De |
| LIVE-AB261202102513-ecf27a0d | 2026-12-02T10:25 | buy | -3.1 | live broker (DEMO) trade record |
| RTR035 | 2026-11-26T14:40 | sell | -2.8 | BASE replay (5f7365f + 12 De |
| RTR030 | 2026-11-18T06:00 | buy | -2.7 | BASE replay (5f7365f + 12 De |
| RTR006 | 2026-10-21T16:45 | sell | -2.1 | BASE replay (5f7365f + 12 De |
| RTR038 | 2026-11-30T06:30 | sell | -1.8 | BASE replay (5f7365f + 12 De |
| RTR059 | 2026-12-11T19:05 | buy | -1.8 | BASE replay (5f7365f + 12 De |
| LIVE-AB261211190505-682fa38f | 2026-12-11T19:05 | buy | -1.5 | live broker (DEMO) trade record |
| RTR048 | 2026-12-07T09:45 | sell | -1.3 | BASE replay (5f7365f + 12 De |
| RTR008 | 2026-10-22T10:00 | sell | -1.2 | BASE replay (5f7365f + 12 De |

##### combination: 5-minute trend against OR < 20 OR exhaustion-formed: by source

| Source | Removed | Lost winners (pips) | Avoided losers (pips) | Net change | DD before → after |
|---|---|---|---|---|---|
| research/replay | 36 of 61 | 13 (+63.2) | 21 (-128.1) | +65.2 | 92.4 → 27.9 |
| live | 13 of 15 | 4 (+27.4) | 9 (-67.7) | +40.3 | 64.3 → 24.0 |

## Supplement C: LSR stability by sample
### LSR conditions by sample (trades / wins / net pips)

| Condition | dev-10 | OOS-20 | FRESH-20 | live |
|---|---|---|---|---|
| all | 32 / 20W / +367.5 | 61 / 34W / +288.8 | 55 / 27W / +86.5 | 7 / 1W / -71.8 |
| 5-minute: consolidation | 9 / 6W / +62.8 | 9 / 5W / +12.8 | 8 / 3W / -47.7 | 1 / 1W / +12.9 |
| 5-minute: emerging trend against | 8 / 5W / +116.4 | 18 / 8W / +33.6 | 20 / 12W / +75.9 | 3 / 0W / -36.9 |
| 5-minute: emerging trend with | 5 / 4W / +36.2 | 15 / 11W / +220.2 | 9 / 4W / +66.2 | – |
| 5-minute: possible reversal | – | 2 / 0W / -36.9 | – | – |
| 5-minute: trend against | 6 / 3W / +57.3 | 12 / 8W / +87.0 | 9 / 3W / -39.6 | 2 / 0W / -29.8 |
| 5-minute: trend with | 4 / 2W / +94.8 | 5 / 2W / -27.9 | 9 / 5W / +31.7 | 1 / 0W / -18.0 |
| level: away from a level (zone behind within 7) | – | – | – | 1 / 0W / -11.8 |
| level: away from a level, another within 20 ahead | 8 / 6W / +62.8 | 13 / 8W / +152.2 | 13 / 9W / +91.6 | – |
| level: inside a zone | 19 / 10W / +283.9 | 33 / 15W / -152.6 | 34 / 16W / +80.9 | 2 / 1W / -4.9 |
| level: open space (no zone behind within 7 or ahead within 20) | 4 / 3W / +10.8 | 7 / 6W / +150.2 | 6 / 1W / -87.2 | – |
| level: towards a level (zone ahead within 20) | 1 / 1W / +10.0 | 8 / 5W / +139.0 | 2 / 1W / +1.2 | 4 / 0W / -55.1 |
| regime: AT BARRIER against the journey | 3 / 2W / +43.0 | 7 / 3W / -49.3 | – | – |
| regime: AT BARRIER with the journey | 2 / 1W / +2.2 | – | 2 / 1W / -1.3 | – |
| regime: CORRECTION | 3 / 1W / +87.5 | 2 / 1W / -8.3 | – | – |
| regime: EMERGING against | – | 2 / 0W / -37.6 | 4 / 1W / -49.0 | 3 / 0W / -36.9 |
| regime: EMERGING with | 3 / 1W / -15.1 | 1 / 1W / +9.6 | 2 / 1W / -8.9 | 1 / 0W / -18.0 |
| regime: RANGING | 15 / 9W / +116.4 | 26 / 16W / +155.0 | 34 / 16W / +87.8 | 2 / 1W / +1.1 |
| regime: REVERSAL RISK: against the exhausted move | – | 6 / 1W / -81.5 | 3 / 3W / +52.6 | – |
| regime: REVERSAL RISK: with the exhausted move | – | 7 / 6W / +112.3 | 3 / 1W / -10.4 | 1 / 0W / -18.0 |
| regime: TREND against | 2 / 2W / +48.0 | 2 / 2W / +155.3 | 1 / 1W / +34.1 | – |
| regime: TREND with | 4 / 4W / +85.5 | 6 / 2W / -63.1 | 6 / 3W / -18.4 | – |
| regime: UNKNOWN | – | 2 / 2W / +96.4 | – | – |

### LSR: Market Intelligence verdict by sample (trades / wins / net pips of the trades MI would refuse or admit)

| Verdict | dev-10 | OOS-20 | FRESH-20 | live |
|---|---|---|---|---|
| as rejection group, refused | 18 / 11W / +172.2 | 24 / 13W / +83.0 | 28 / 13W / +83.0 | 1 / 1W / +12.9 |
| as rejection group, admitted | 14 / 9W / +195.3 | 37 / 21W / +205.8 | 27 / 14W / +3.5 | 6 / 0W / -84.7 |
| as continuation group, refused | 21 / 12W / +156.3 | 41 / 24W / +165.8 | 40 / 19W / +84.5 | 3 / 1W / -16.9 |
| as continuation group, admitted | 11 / 8W / +211.2 | 20 / 10W / +123.0 | 15 / 8W / +2.0 | 4 / 0W / -54.9 |
