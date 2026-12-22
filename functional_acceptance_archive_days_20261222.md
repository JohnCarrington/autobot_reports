# Functional acceptance test: archive day candidates

22 December 2026. For the owner to choose. Nothing has been replayed, and AutoBot's own readings of these days were not consulted.

Times are UTC; in the summer dates UK time is one hour later. Prices are the middle of bid and offer. 1 point = 1 pip.

## Recommended

| Condition | Day | Why |
|---|---|---|
| Strong upward trend | **Wed 3 Dec 2025** | 118 pips over nearly 13 hours, and it held its gains |
| Consolidation | **Wed 17 Dec 2025** | Four hours inside 17 pips straight after a sharp fall, then a clear break |
| Slow grind | **Wed 24 Sep 2025** | 85 pips down in 7.5 hours with no bounce over 16 pips; full overnight prices, not a holiday |
| Failed breakout | **Wed 8 Oct 2025** | Clear range, 44 minutes above it, then back through the whole range and out of the bottom |

## Read this first

1. **Candles need building before any of these days can be replayed.** The stored 5-minute candles match the corrected ticks exactly on bid, but their offer is just the bid plus a fixed 1.5 pips. The real offer is in the ticks. There are no ready 4-hour candles in that store.
2. **News timing cannot be reproduced exactly.** The calendar holds every release, forecast and result, but there is no record of when a bot would have received them. The live days have logged fetch times; the archive days do not. A rule for this has to be agreed. Forecast and previous figures may also have been revised since.
3. **Daily history is shorter than live.** AutoBot's store has 660 daily files today. These days have 230 to 616 before them, so some long-range levels may differ from what a live bot would have had.
4. **Some Sunday evenings in the run-up are not CLEAN.** All weekdays in the five weeks before each day are CLEAN, except Christmas Day 2024. For 18 August, 25 August and 22 December 2025 this also means no usable ticks before 04:00 or 05:00 on the day itself.
5. **2026 days were left out on purpose.** The manifest gives zero correction for 1 January to 22 March 2026, but an earlier review here (11 December) found that period five hours behind, and the candles here agree with that review: on 14 January and 10 February 2026 the five-minute highs differ by 10.4 and 15.6 pips on average with zero correction, and by 0.7 and 0.5 with five hours. That is a check on two days, not a new offset; the manifest needs a decision before any 2026 day is used. It does not affect 2024 and 2025.
6. The searches used simple price measures to rank days, and I then read each path hour by hour. They are search aids, not new classifications.

## Strong upward trend

**A. Wed 3 Dec 2025, 06:04 to 18:47 (recommended).** Rose from 13235.4 to 13353.4, 118 pips. It climbed in most hours. The largest pullback was 23 pips, from 13:15 to 14:17, and it then made new highs. It stayed near the top all evening and finished the day at 13348. High-impact news: US services survey at 15:00, well after the trend was established.

**B. Mon 3 Mar 2025, 08:42 to 18:48.** Dipped to 12582.4, then rose 142 pips to 12724.2. The strongest move of the three, with no pullback over 21 pips on the way. It gave back about 44 pips after 18:48. High-impact news: US manufacturing survey at 15:00.

**C. Tue 11 Feb 2025, 08:05 to 19:42.** Rose 122 pips, 12332.6 to 12454.8, largest pullback 22. Slower and less even: little progress until midday, then steady gains, with a late 34-pip hour from 19:00. High-impact news: US central bank testimony at 15:00.

## Consolidation

**A. Wed 17 Dec 2025, 08:30 to 12:30 (recommended).** UK inflation at 07:00 knocked price down to 13311.8. It then sat between 13320.2 and 13337.4, 17 pips, for four hours. It broke upwards at 12:30 and reached 13406.6 by 16:02. A true pause between two moves, in active hours.

**B. Mon 18 Aug 2025, 09:30 to 14:30.** The tightest: five hours inside 13.6 pips (13534.0 to 13547.6). It broke down at 14:31 and reached 13507.1 by 16:56. The move before it was modest, 34 pips. No high-impact UK or US news.

**C. Mon 16 Jun 2025, 08:00 to 13:00.** After a 58-pip overnight rise, five hours inside 17 pips (13573.8 to 13591.0). It broke up at 13:06, reached 13622.2 at 14:07, and had returned to the range by evening. No high-impact UK or US news.

## Slow grind

**A. Wed 24 Sep 2025, 06:00 to 13:34, down (recommended).** Slid from 13511.4 to 13426.6, 85 pips, closing lower in every hour. No bounce over 16 pips. The fastest half hour was 27 pips, from 12:24 to 12:54. Afterwards it moved sideways. No high-impact UK or US news.

**B. Mon 22 Dec 2025, 06:37 to 17:40, up.** Climbed 86 pips over 11 hours, 13391.9 to 13477.5, largest pullback 16. Very even, but it is Christmas week, with quieter trading. No high-impact UK or US news.

**C. Mon 25 Aug 2025, 12:00 to 19:35, down.** Drifted down 75 pips, 13520.8 to 13446.2, no bounce over 14. It is a UK bank holiday, and it followed a quick rise from 11:00. No high-impact UK or US news.

## Failed breakout

**A. Wed 8 Oct 2025 (recommended).** From 08:00 to 13:00 price ranged between 13400.5 and 13427.3. After several brief pokes above from 13:16, it stayed above from 14:07 to 14:51 and reached 13438.5, 11 pips beyond. It fell back in, left through the bottom at 15:47 and reached 13371.1 at 18:13. The high-impact US minutes at 18:00 came after the failure.

**B. Wed 25 Sep 2024.** Range 13364.0 to 13396.3 from 08:00 to 13:00. Broke above at 13:00, stayed out for an hour and reached 13412.8, 16.5 pips beyond, the most convincing break of the three. Back inside for good from 14:38, out of the bottom at 15:15, and 13312.6 by 20:07. No high-impact UK or US news. Its weakness is the shortest daily history, 230 days.

**C. Mon 30 Dec 2024.** Range 12561.6 to 12597.7 from 06:00 to 11:00. Broke above from 11:18, reached 12607.5, 10 pips beyond, and was mostly above for an hour. Back inside from 12:21, out of the bottom at 13:57, and 12506.4 by 15:54. Thin holiday trading.

## Checks

- **Manifest:** SHA-256 `16701ce7a150a51e743b88b2ee4737dd1ff930cbfb374bcbbfe0127c0626acdc` verified. The CLEAN rule gives 636 days. True time = stored time minus `expected_regime_lag_s`; the manifest's own labels (`fixed_minus5h` for −18000) give the sign. No offset was recalculated.
- **Ticks, all 636 CLEAN days (50,070,321 ticks):** bid and offer on every row, never crossed, in time order, row counts equal to the manifest's.
- **Bid candles:** 226 to 238 five-minute candles compared on each candidate day. None differs from the corrected ticks.
- **Candle history:** 5-minute candles exist for every weekday in the 37 days before, and hourly candles for every weekday in the 94 days before.
- **News history:** the calendar covers each day and every weekday in the 37 days before.
- **Clock:** price moved sharply in the exact minute of the 17 December 2025 07:00 inflation release (last block).

| Day | Ticks in file | Typical spread | Longest gap, 06:00 to 20:30 | Daily candles before | News releases (UK and US) |
|---|---|---|---|---|---|
| 2025-12-03 | 72,430 | 0.60 | 71 s | 600 | 144 (42) |
| 2025-03-03 | 128,292 | 0.80 | 91 s | 365 | 163 (15) |
| 2025-02-11 | 83,194 | 0.90 | 63 s | 348 | 77 (14) |
| 2025-12-17 | 80,440 | 0.60 | 59 s | 612 | 116 (38) |
| 2025-08-18 | 53,249 | 0.70 | 92 s | 509 | 70 (3) |
| 2025-06-16 | 82,720 | 0.70 | 78 s | 455 | 117 (5) |
| 2025-12-22 | 61,292 | 0.60 | 78 s | 616 | 83 (10) |
| 2025-09-24 | 75,203 | 0.60 | 61 s | 541 | 103 (29) |
| 2025-08-25 | 67,657 | 0.70 | 51 s | 515 | 90 (9) |
| 2025-10-08 | 64,507 | 0.60 | 59 s | 553 | 118 (25) |
| 2024-09-25 | 99,607 | 0.80 | 66 s | 230 | 116 (27) |
| 2024-12-30 | 82,311 | 0.80 | 46 s | 311 | 121 (8) |

## Raw output

Scripts: `~/research/archive_days_20261222` (build, screen, cons, path, box, verify).

```
2025-12-17 one-minute high-low, 06:57 to 07:03 UTC: [('06:57', 2.2), ('06:58', 4.4), ('06:59', 4.4), ('07:00', 35.6), ('07:01', 6.5), ('07:02', 7.6), ('07:03', 7.5)]

### up 2025-12-03 Wed lag -18000 06:04-18:47: first 13235.8 high 13353.4@18:47:26 low 13235.4@06:04:33 last 13353.0; largest fall 23.1 largest rise 118.0
ticks file 72430 (06:00-20:30 59842), missing side 0, crossed 0, out of order 0, spread median 0.60 max 3.2, longest gap 06:00-20:30 71s, covers 05:00:00 to 04:59:55+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 27/27, 1h in 94 days 67/67; daily files before 600, weekly 160; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 3
news: 144 releases, GB/US 42, high 1; days with news in the 37 before 27/27
    15:00 US ISM Services PMI estimate 52.1 prev 52.4 actual 52.6

### up 2025-03-03 Mon lag -18000 08:42-18:48: first 12584.5 high 12724.2@18:48:03 low 12582.4@08:42:23 last 12706.6; largest fall 20.5 largest rise 141.8
ticks file 128292 (06:00-20:30 90056), missing side 0, crossed 0, out of order 0, spread median 0.80 max 3.8, longest gap 06:00-20:30 91s, covers 05:00:00 to 04:59:59+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 365, weekly 121; weekdays not CLEAN in the 37 days before [], in 94 days 2, Sundays not CLEAN in 37 days 2
news: 163 releases, GB/US 15, high 1; days with news in the 37 before 25/25
    15:00 US ISM Manufacturing PMI estimate 50.5 prev 50.9 actual 50.3

### up 2025-02-11 Tue lag -18000 08:05-19:42: first 12334.0 high 12454.8@19:42:25 low 12332.6@08:05:53 last 12446.6; largest fall 21.8 largest rise 122.2
ticks file 83194 (06:00-20:30 59763), missing side 0, crossed 0, out of order 0, spread median 0.90 max 1.9, longest gap 06:00-20:30 63s, covers 05:00:02 to 04:59:58+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 26/26, 1h in 94 days 66/66; daily files before 348, weekly 118; weekdays not CLEAN in the 37 days before [], in 94 days 2, Sundays not CLEAN in 37 days 1
news: 77 releases, GB/US 14, high 1; days with news in the 37 before 26/26
    15:00 US Fed Chair Powell Testimony estimate None prev None actual None

### consolidation 2025-12-17 Wed lag -18000 08:30-12:30: first 13324.8 high 13337.7@12:30:41 low 13320.2@10:23:06 last 13337.6; largest fall 15.7 largest rise 17.5
ticks file 80440 (06:00-20:30 65402), missing side 0, crossed 0, out of order 0, spread median 0.60 max 4.3, longest gap 06:00-20:30 59s, covers 05:00:00 to 04:59:59+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 27/27, 1h in 94 days 67/67; daily files before 612, weekly 162; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 4
news: 116 releases, GB/US 38, high 1; days with news in the 37 before 27/27
    07:00 GB Inflation Rate YoY estimate 3.5 prev 3.6 actual 3.2

### consolidation 2025-08-18 Mon lag -14400 09:30-14:30: first 13545.1 high 13547.6@11:12:05 low 13534.0@14:13:20 last 13536.5; largest fall 13.6 largest rise 11.2
ticks file 53249 (06:00-20:30 37761), missing side 0, crossed 0, out of order 0, spread median 0.70 max 1.4, longest gap 06:00-20:30 92s, covers 04:00:00 to 03:59:58+1d; day before file CLEAN: False
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 509, weekly 145; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 4
news: 70 releases, GB/US 3, high 0; days with news in the 37 before 25/25

### consolidation 2025-06-16 Mon lag -14400 08:00-13:00: first 13584.3 high 13591.0@09:41:11 low 13573.8@12:26:14 last 13586.3; largest fall 17.2 largest rise 15.0
ticks file 82720 (06:00-20:30 56938), missing side 0, crossed 0, out of order 0, spread median 0.70 max 2.0, longest gap 06:00-20:30 78s, covers 04:00:01 to 03:59:54+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 455, weekly 136; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 0
news: 117 releases, GB/US 5, high 0; days with news in the 37 before 25/25

### slow 2025-12-22 Mon lag -18000 06:37-17:40: first 13394.7 high 13477.5@17:40:25 low 13391.9@06:37:41 last 13474.8; largest fall 15.9 largest rise 85.6
ticks file 61292 (06:00-20:30 45880), missing side 0, crossed 0, out of order 0, spread median 0.60 max 1.9, longest gap 06:00-20:30 78s, covers 05:00:03 to 04:59:59+1d; day before file CLEAN: False
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 616, weekly 163; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 5
news: 83 releases, GB/US 10, high 0; days with news in the 37 before 25/25

### slow 2025-09-24 Wed lag -14400 06:00-13:34: first 13506.5 high 13511.4@06:01:35 low 13426.6@13:34:56 last 13426.7; largest fall 84.8 largest rise 15.5
ticks file 75203 (06:00-20:30 58933), missing side 0, crossed 0, out of order 0, spread median 0.60 max 1.3, longest gap 06:00-20:30 61s, covers 04:00:00 to 03:59:55+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 27/27, 1h in 94 days 67/67; daily files before 541, weekly 150; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 4
news: 103 releases, GB/US 29, high 0; days with news in the 37 before 27/27

### slow 2025-08-25 Mon lag -14400 12:00-19:35: first 13519.5 high 13520.8@12:00:22 low 13446.2@19:35:00 last 13448.2; largest fall 74.5 largest rise 13.7
ticks file 67657 (06:00-20:30 42440), missing side 0, crossed 0, out of order 0, spread median 0.70 max 1.5, longest gap 06:00-20:30 51s, covers 04:00:00 to 03:59:58+1d; day before file CLEAN: False
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 515, weekly 146; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 4
news: 90 releases, GB/US 9, high 0; days with news in the 37 before 25/25

### failed 2025-10-08 Wed lag -14400 08:00-16:38: first 13417.0 high 13438.6@14:32:38 low 13372.1@16:38:12 last 13373.5; largest fall 66.4 largest rise 38.1
ticks file 64507 (06:00-20:30 49249), missing side 0, crossed 0, out of order 0, spread median 0.60 max 1.5, longest gap 06:00-20:30 59s, covers 04:00:01 to 03:59:57+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 27/27, 1h in 94 days 67/67; daily files before 553, weekly 152; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 3
news: 118 releases, GB/US 25, high 2; days with news in the 37 before 27/27
    18:00 US FOMC Minutes estimate None prev None actual None
    19:00 US FOMC Minutes estimate None prev None actual None

### failed 2024-09-25 Wed lag -14400 08:00-17:09: first 13389.2 high 13412.8@13:06:38 low 13314.9@17:09:45 last 13315.2; largest fall 97.9 largest rise 48.7
ticks file 99607 (06:00-20:30 80035), missing side 0, crossed 0, out of order 0, spread median 0.80 max 1.4, longest gap 06:00-20:30 66s, covers 04:00:00 to 03:59:50+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 238, different 0; weekdays with 5m in the 37 days before 27/27, 1h in 94 days 67/67; daily files before 230, weekly 98; weekdays not CLEAN in the 37 days before [], in 94 days 0, Sundays not CLEAN in 37 days 1
news: 116 releases, GB/US 27, high 0; days with news in the 37 before 27/27

### failed 2024-12-30 Mon lag -18000 06:00-15:54: first 12581.8 high 12607.5@11:39:23 low 12506.4@15:54:51 last 12507.6; largest fall 101.1 largest rise 45.8
ticks file 82311 (06:00-20:30 66890), missing side 0, crossed 0, out of order 0, spread median 0.80 max 1.5, longest gap 06:00-20:30 46s, covers 05:00:00 to 04:59:54+1d; day before file CLEAN: True
5m candles that day 288, compared with corrected ticks 226, different 0; weekdays with 5m in the 37 days before 25/25, 1h in 94 days 66/66; daily files before 311, weekly 112; weekdays not CLEAN in the 37 days before ['2024-12-25'], in 94 days 1, Sundays not CLEAN in 37 days 0
news: 121 releases, GB/US 8, high 0; days with news in the 37 before 25/25

2025-10-08 box 08:00-13:00 top 13427.3 bottom 13400.5 width 26.9
  1-minute closes: [['inside', '13:00', '13:16', 13427.7, 13417.2], ['above', '13:16', '13:20', 13430.6, 13427.0], ['inside', '13:20', '13:44', 13429.5, 13419.7], ['above', '13:44', '13:45', 13429.8, 13427.1], ['inside', '13:45', '13:58', 13428.0, 13420.7], ['above', '13:58', '13:59', 13428.0, 13425.5], ['inside', '13:59', '14:02', 13428.4, 13421.7], ['above', '14:02', '14:06', 13431.6, 13423.3], ['inside', '14:06', '14:07', 13428.2, 13425.7], ['above', '14:07', '14:51', 13438.5, 13426.4], ['inside', '14:51', '15:47', 13429.2, 13401.7], ['below', '15:47', '19:58', 13403.6, 13371.1], ['inside', '19:58', '19:59', 13400.7, 13400.2], ['below', '19:59', '20:00', 13400.6, 13399.5]]
  peak 14:32 13438.5 beyond top 11.2 then low 18:13 13371.1 day low so far before box 13384.3 day high before 13421.6
2024-09-25 box 08:00-13:00 top 13396.3 bottom 13364.0 width 32.2
  1-minute closes: [['above', '13:00', '14:00', 13412.8, 13394.8], ['inside', '14:00', '14:04', 13398.8, 13391.4], ['above', '14:04', '14:05', 13398.6, 13395.1], ['inside', '14:05', '14:08', 13398.2, 13393.4], ['above', '14:08', '14:11', 13402.3, 13395.4], ['inside', '14:11', '14:37', 13397.6, 13384.3], ['above', '14:37', '14:38', 13397.1, 13395.0], ['inside', '14:38', '15:15', 13397.3, 13364.4], ['below', '15:15', '21:30', 13367.8, 13312.6]]
  peak 13:06 13412.8 beyond top 16.5 then low 20:07 13312.6 day low so far before box 13383.1 day high before 13430.0
2024-12-30 box 06:00-11:00 top 12597.7 bottom 12561.6 width 36.1
  1-minute closes: [['inside', '11:00', '11:11', 12596.8, 12588.9], ['above', '11:11', '11:12', 12597.9, 12596.3], ['inside', '11:12', '11:13', 12598.2, 12596.9], ['above', '11:13', '11:16', 12599.2, 12596.6], ['inside', '11:16', '11:18', 12598.7, 12593.9], ['above', '11:18', '12:00', 12607.5, 12594.8], ['inside', '12:00', '12:05', 12598.5, 12595.0], ['above', '12:05', '12:21', 12606.2, 12595.0], ['inside', '12:21', '13:01', 12600.1, 12589.2], ['above', '13:01', '13:02', 12598.1, 12595.8], ['inside', '13:02', '13:57', 12598.2, 12567.3], ['below', '13:57', '14:11', 12569.1, 12544.4], ['inside', '14:11', '14:13', 12564.8, 12559.0], ['below', '14:13', '14:15', 12565.5, 12560.1]]
  peak 11:39 12607.5 beyond top 9.8 then low 15:54 12506.4 day low so far before box 12572.8 day high before 12585.2
2025-12-17 box 08:30-12:30 top 13337.4 bottom 13320.2 width 17.1
  1-minute closes: [['above', '12:30', '12:33', 13339.7, 13335.2], ['inside', '12:33', '12:35', 13338.3, 13335.7], ['above', '12:35', '21:30', 13406.6, 13336.1]]
  6 h before the box: high 13412.4 low 13311.8 ; 3 h after: high 13378.2 15:23 low 13335.2 12:30
2025-08-18 box 09:30-14:30 top 13547.6 bottom 13534.0 width 13.6
  1-minute closes: [['inside', '14:30', '14:31', 13538.0, 13536.0], ['below', '14:31', '21:30', 13536.9, 13502.0]]
  6 h before the box: high 13565.1 low 13531.0 ; 3 h after: high 13538.0 14:30 low 13507.1 16:56
2025-06-16 box 08:00-13:00 top 13591.0 bottom 13573.8 width 17.2
  1-minute closes: [['inside', '13:00', '13:06', 13589.9, 13582.5], ['above', '13:06', '15:34', 13622.2, 13589.5], ['inside', '15:34', '15:37', 13592.8, 13589.0], ['above', '15:37', '19:09', 13611.0, 13590.5], ['inside', '19:09', '19:14', 13592.2, 13589.5], ['above', '19:14', '19:16', 13592.2, 13590.8], ['inside', '19:16', '20:00', 13591.6, 13573.7], ['below', '20:00', '20:01', 13574.4, 13572.9], ['inside', '20:01', '21:04', 13583.5, 13572.6], ['below', '21:04', '21:05', 13577.5, 13570.2], ['inside', '21:05', '21:15', 13576.5, 13571.5], ['below', '21:15', '21:18', 13574.1, 13573.1], ['inside', '21:18', '21:30', 13581.9, 13573.2]]
  6 h before the box: high 13592.8 low 13534.8 ; 3 h after: high 13622.2 14:07 low 13582.5 13:00
```
