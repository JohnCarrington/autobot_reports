# GBP/USD profitability research: progress

25 December 2026. Research only. Production, the demo account and every live setting are untouched.

## Status
**The planned research is complete. None of the four mechanisms shows a reliable edge, with or without multi-currency intelligence.** No task is running.

- **EMA Pullback B** loses under the approved rules in 2024, 2025 and 2026: -1094.4 pips from 870 trades.
- **Original Slow Grind** loses in the 11 representative weeks and in the 3 representative months. Taking the opposite side of its entries loses as well, so its entries show no sense of direction. It did not qualify for the long test.
- **ATR momentum** (hourly, 8 x ATR, closed at 20:30 UK) is +304.0 pips over 33 months, all of it from 2025. The neighbouring settings 6 and 4 lose.
- **Original swing** is +918.4 pips closed over 33 months, but -948.6 in the 2023 holdout.
- **Multi-currency intelligence** improved EMA Pullback B by removing losing trades; it did not make it profitable. It did not help Slow Grind, ATR or swing.

72 named configurations were run. With that many, some favourable short results are expected by chance, and none of them lasted.

## How it was tested
- GBP/USD is the only pair traded, at £1 a pip, so pips and pounds are the same number.
- Real recorded ticks with their own bid and offer. A decision fills on the first quote at least one second later; a stop fills at the first quote at or past it.
- The recorded spread is in every result. "After 1 more pip a trade" is an extra allowance for slippage. **Overnight financing is not included** because the broker's rates are not in the data; nights are counted instead.
- The plan, the periods and the pass marks were written down before the results (`PLAN.md`). Periods were chosen by a rule that looks at the market only: the week in each quarter, and the month in each year, closest to the typical range and net move.
- **Where I departed from the plan:** it kept the 2023 holdout for a rule that had already passed the long test. None had. I used it for swing and ATR anyway, in their original form, because it was the only unseen data that could say whether their 2024 to 2026 profit was real. The EMA Pullback B tests built on the six-pair reading were added after seeing stage 2, which is why the long test reports unused periods separately.
- The one-week baseline and earlier multi-year results for related versions were known before the plan was written.
- 2024 to 2026 had been used by earlier studies, so it is not blind. January to November 2023 was kept sealed and used once, for swing and ATR.

## Exact baseline rules
| | EMA Pullback B | Slow Grind |
|---|---|---|
| Entry | Price touches the 5-minute 8 EMA, then goes 3 pips beyond the previous 5 candles; hourly 8/13/20 EMAs in order, sloped and spaced | At least 2 candles without a new extreme on the trend side of the 5-minute 21 EMA, then a break of that pause |
| Stop, target | 12 and 30 pips (target 100 on a big-news day or a trend day in its direction) | 15 and 20 pips (same 100-pip exception) |
| Profit lock | Only with the 100-pip target: armed at +15, closes at +10 | Armed at +15, closes at +10 |
| Hours | New trades 06:00-20:30 UK, none after 20:00 on Friday; closed at 20:30 | Same |
| News | No entry from 15 minutes before to 30 minutes after a big release; closed 15 minutes before | Same |
| Refusals | More than 2 pips past the trigger; spread above 3 pips; a trade already open | Same |

These are not unrestricted: hours, news, the 2-pip limit, the spread limit and one trade at a time all remove trades. The Friday cut-off, the spread limit and (for Slow Grind) the 2-pip limit came with the earlier replay and are not recorded as your own rules. No loss limit, movement filter or market-state filter was applied.

- **ATR momentum:** follows a trailing stop 8 x the 14-hour ATR behind the best price, checked on every tick. Day version: only a new signal between 00:00 and 20:30 UK opens; closed at 20:30. Held version: closed only by a reversal. No news, spread or room rule.
- **Swing:** always long or short from finished hourly candles. Reverses after two closes at least twice the 24-hour range back from the best close, or early at half that distance with two closes beyond the 24-hour channel; an early reversal is undone by two closes back inside. No stop, target or hours.

## Stage 1: the week of 13 July 2026
| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| EMA Pullback B, approved rules | 6 | +30.1 | -44.4 | **-14.3** | -£14.30 | -20.3 | 0.68 | 44 | 0/1 |
| Slow Grind, approved rules | 26 | +135.1 | -203.5 | **-68.4** | -£68.40 | -94.4 | 0.66 | 102 | 0/1 |

Nothing was left open. These match the corrected baseline run by the separate replay engine exactly: 6 of 6 and 26 of 26 trades.

## Stage 2: 11 representative weeks, one change at a time
### EMA Pullback B
| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Approved rules (baseline) | 62 | +287.6 | -504.9 | **-217.3** | -£217.30 | -279.3 | 0.57 | 287 | 3/11 |
| No target or lock, held to 20:30 | 57 | +349.4 | -472.4 | **-123.0** | -£123.00 | -180.0 | 0.74 | 247 | 3/11 |
| No profit lock | 62 | +277.0 | -504.9 | **-227.9** | -£227.90 | -289.9 | 0.55 | 292 | 3/11 |
| Stop x 1.5 | 55 | +325.2 | -582.4 | **-257.2** | -£257.20 | -312.2 | 0.56 | 334 | 4/11 |
| Stop x 2 | 52 | +350.7 | -614.4 | **-263.7** | -£263.70 | -315.7 | 0.57 | 333 | 5/11 |
| Stop x 3 | 52 | +364.6 | -780.3 | **-415.7** | -£415.70 | -467.7 | 0.47 | 473 | 4/11 |
| Half the target | 70 | +335.6 | -529.0 | **-193.4** | -£193.40 | -263.4 | 0.63 | 239 | 4/11 |
| Twice the target | 58 | +338.6 | -480.7 | **-142.1** | -£142.10 | -200.1 | 0.7 | 227 | 3/11 |
| News rule off | 62 | +297.0 | -508.6 | **-211.6** | -£211.60 | -273.6 | 0.58 | 281 | 3/11 |
| Held overnight | 61 | +364.0 | -559.0 | **-195.0** | -£195.00 | -256.0 | 0.65 | 296 | 4/11 |
| All hours, held overnight | 77 | +433.7 | -683.1 | **-249.4** | -£249.40 | -326.4 | 0.63 | 332 | 3/11 |
| Entries 07:00-12:00 only | 22 | +70.1 | -217.5 | **-147.4** | -£147.40 | -169.4 | 0.32 | 147 | 2/11 |
| Entries 12:00-17:00 only | 28 | +192.0 | -205.6 | **-13.6** | -£13.60 | -41.6 | 0.93 | 106 | 6/11 |
| Control: the opposite side | 67 | +567.6 | -440.7 | **+126.9** | +£126.90 | +59.9 | 1.29 | 154 | 5/11 |
| Six pairs must agree (daily and 4-hour) | 28 | +201.6 | -212.8 | **-11.2** | -£11.20 | -39.2 | 0.95 | 87 | 4/11 |
| EUR/USD and USD/JPY must agree | 23 | +187.6 | -176.8 | **+10.8** | +£10.80 | -12.2 | 1.06 | 84 | 4/11 |
| Six pairs may only veto | 54 | +257.6 | -424.1 | **-166.5** | -£166.50 | -220.5 | 0.61 | 206 | 2/11 |
| EUR/USD and USD/JPY may only veto | 45 | +219.7 | -343.9 | **-124.2** | -£124.20 | -169.2 | 0.64 | 166 | 3/11 |
| Six pairs, daily only | 32 | +204.5 | -248.9 | **-44.4** | -£44.40 | -76.4 | 0.82 | 123 | 3/11 |
| Six pairs, 4-hour only | 50 | +254.7 | -388.0 | **-133.3** | -£133.30 | -183.3 | 0.66 | 170 | 3/11 |
| Six pairs, hourly only | 47 | +278.3 | -336.6 | **-58.3** | -£58.30 | -105.3 | 0.83 | 164 | 6/11 |
| Swing direction must agree | 32 | +166.7 | -257.6 | **-90.9** | -£90.90 | -122.9 | 0.65 | 141 | 3/11 |
| ATR x8 direction must agree | 46 | +260.6 | -370.1 | **-109.5** | -£109.50 | -155.5 | 0.7 | 176 | 4/11 |

### Slow Grind
| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Approved rules (baseline) | 280 | +1699.6 | -1974.5 | **-274.9** | -£274.90 | -554.9 | 0.86 | 360 | 3/11 |
| No target or lock, held to 20:30 | 158 | +1396.4 | -1563.4 | **-167.0** | -£167.00 | -325.0 | 0.89 | 369 | 5/11 |
| No profit lock | 248 | +1819.8 | -1963.4 | **-143.6** | -£143.60 | -391.6 | 0.93 | 292 | 4/11 |
| Stop x 1.5 | 231 | +1784.2 | -1703.3 | **+80.9** | +£80.90 | -150.1 | 1.05 | 182 | 7/11 |
| Stop x 2 | 212 | +1610.6 | -1967.9 | **-357.3** | -£357.30 | -569.3 | 0.82 | 549 | 4/11 |
| Stop x 3 | 181 | +1451.2 | -1915.4 | **-464.2** | -£464.20 | -645.2 | 0.76 | 623 | 5/11 |
| Half the target | 343 | +1809.3 | -2035.5 | **-226.2** | -£226.20 | -569.2 | 0.89 | 350 | 5/11 |
| Twice the target | 263 | +1607.3 | -1850.4 | **-243.1** | -£243.10 | -506.1 | 0.87 | 326 | 5/11 |
| News rule off | 283 | +1741.0 | -2027.2 | **-286.2** | -£286.20 | -569.2 | 0.86 | 346 | 3/11 |
| Held overnight | 273 | +1843.1 | -2039.6 | **-196.5** | -£196.50 | -469.5 | 0.9 | 352 | 4/11 |
| All hours, held overnight | 335 | +2399.4 | -2421.5 | **-22.1** | -£22.10 | -357.1 | 0.99 | 167 | 5/11 |
| Entries 07:00-12:00 only | 105 | +620.2 | -859.8 | **-239.6** | -£239.60 | -344.6 | 0.72 | 260 | 4/11 |
| Entries 12:00-17:00 only | 133 | +987.4 | -958.2 | **+29.2** | +£29.20 | -103.8 | 1.03 | 195 | 6/11 |
| Control: the opposite side | 279 | +1734.3 | -2116.9 | **-382.6** | -£382.60 | -661.6 | 0.82 | 523 | 4/11 |
| Six pairs must agree (daily and 4-hour) | 87 | +429.7 | -747.6 | **-317.9** | -£317.90 | -404.9 | 0.57 | 358 | 2/11 |
| EUR/USD and USD/JPY must agree | 96 | +618.5 | -735.9 | **-117.4** | -£117.40 | -213.4 | 0.84 | 223 | 5/11 |
| Six pairs may only veto | 216 | +1284.9 | -1545.6 | **-260.7** | -£260.70 | -476.7 | 0.83 | 266 | 3/11 |
| EUR/USD and USD/JPY may only veto | 191 | +1076.6 | -1452.8 | **-376.2** | -£376.20 | -567.2 | 0.74 | 406 | 2/11 |
| Six pairs, daily only | 145 | +827.7 | -1108.7 | **-281.0** | -£281.00 | -426.0 | 0.75 | 342 | 3/11 |
| Six pairs, 4-hour only | 166 | +864.0 | -1269.2 | **-405.2** | -£405.20 | -571.2 | 0.68 | 429 | 2/11 |
| Six pairs, hourly only | 182 | +1206.1 | -1189.4 | **+16.7** | +£16.70 | -165.3 | 1.01 | 189 | 6/11 |
| Swing direction must agree | 168 | +903.8 | -1259.0 | **-355.2** | -£355.20 | -523.2 | 0.72 | 370 | 1/11 |
| ATR x8 direction must agree | 164 | +935.5 | -1296.7 | **-361.2** | -£361.20 | -525.2 | 0.72 | 459 | 2/11 |

## Stage 3: the representative months (July 2024, August 2025, June 2026)
| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Approved rules (baseline) | 73 | +387.2 | -523.6 | **-136.4** | -£136.40 | -209.4 | 0.74 | 187 | 1/3 |
| Entries 12:00-17:00 only | 35 | +182.7 | -272.2 | **-89.5** | -£89.50 | -124.5 | 0.67 | 134 | 0/3 |
| Control: the opposite side | 81 | +533.1 | -477.7 | **+55.4** | +£55.40 | -25.6 | 1.12 | 71 | 2/3 |
| Six pairs must agree (daily and 4-hour) | 34 | +220.8 | -199.3 | **+21.5** | +£21.50 | -12.5 | 1.11 | 64 | 2/3 |
| EUR/USD and USD/JPY must agree | 31 | +176.4 | -200.3 | **-23.9** | -£23.90 | -54.9 | 0.88 | 64 | 1/3 |
| Six pairs may only veto | 65 | +347.1 | -451.6 | **-104.5** | -£104.50 | -169.5 | 0.77 | 155 | 1/3 |
| EUR/USD and USD/JPY may only veto | 53 | +248.3 | -388.2 | **-139.9** | -£139.90 | -192.9 | 0.64 | 180 | 1/3 |

| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Approved rules (baseline) | 285 | +1797.9 | -1954.9 | **-157.0** | -£157.00 | -442.0 | 0.92 | 434 | 1/3 |
| Stop x 1.5 | 226 | +1730.7 | -1816.3 | **-85.6** | -£85.60 | -311.6 | 0.95 | 583 | 1/3 |
| Entries 12:00-17:00 only | 130 | +742.3 | -1056.6 | **-314.3** | -£314.30 | -444.3 | 0.7 | 400 | 0/3 |
| Control: the opposite side | 276 | +1683.4 | -1889.1 | **-205.7** | -£205.70 | -481.7 | 0.89 | 478 | 1/3 |
| Six pairs must agree (daily and 4-hour) | 113 | +654.7 | -788.2 | **-133.5** | -£133.50 | -246.5 | 0.83 | 221 | 1/3 |
| EUR/USD and USD/JPY must agree | 103 | +705.5 | -682.5 | **+23.0** | +£23.00 | -80.0 | 1.03 | 124 | 1/3 |
| Six pairs may only veto | 219 | +1351.8 | -1458.9 | **-107.1** | -£107.10 | -326.1 | 0.93 | 225 | 0/3 |
| EUR/USD and USD/JPY may only veto | 204 | +1206.7 | -1388.9 | **-182.2** | -£182.20 | -386.2 | 0.87 | 223 | 0/3 |
| Six pairs, hourly only | 201 | +1253.8 | -1384.3 | **-130.5** | -£130.50 | -331.5 | 0.91 | 362 | 1/3 |

### EMA Pullback B with the six pairs as the starting point, one further change each
Eleven weeks:

| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Six pairs must agree | 28 | +201.6 | -212.8 | **-11.2** | -£11.20 | -39.2 | 0.95 | 87 | 4/11 |
| No target or lock | 23 | +289.3 | -180.3 | **+109.0** | +£109.00 | +86.0 | 1.6 | 86 | 4/11 |
| Target 60 | 24 | +267.4 | -188.6 | **+78.8** | +£78.80 | +54.8 | 1.42 | 87 | 4/11 |
| Target 15 | 35 | +209.0 | -236.9 | **-27.9** | -£27.90 | -62.9 | 0.88 | 93 | 5/11 |
| Stop 18 | 26 | +231.6 | -261.6 | **-30.0** | -£30.00 | -56.0 | 0.89 | 117 | 4/11 |
| Stop 24 | 24 | +257.1 | -242.8 | **+14.3** | +£14.30 | -9.7 | 1.06 | 89 | 5/11 |
| Entries 12:00-17:00 only | 9 | +122.7 | -48.3 | **+74.4** | +£74.40 | +65.4 | 2.54 | 24 | 5/11 |
| Entries 07:00-12:00 only | 10 | +60.0 | -96.1 | **-36.1** | -£36.10 | -46.1 | 0.62 | 48 | 2/11 |
| Plus the swing direction | 17 | +110.2 | -128.6 | **-18.4** | -£18.40 | -35.4 | 0.86 | 36 | 3/11 |
| Plus the ATR x8 direction | 26 | +201.5 | -200.7 | **+0.8** | +£0.80 | -25.2 | 1.0 | 87 | 4/11 |
| Plus the six pairs' hourly reading | 20 | +192.3 | -128.7 | **+63.6** | +£63.60 | +43.6 | 1.49 | 48 | 5/11 |

Three months:

| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| Six pairs must agree | 34 | +220.8 | -199.3 | **+21.5** | +£21.50 | -12.5 | 1.11 | 64 | 2/3 |
| No target or lock | 31 | +177.7 | -202.0 | **-24.3** | -£24.30 | -55.3 | 0.88 | 85 | 1/3 |
| Target 60 | 32 | +210.9 | -197.5 | **+13.4** | +£13.40 | -18.6 | 1.07 | 75 | 2/3 |
| Target 15 | 39 | +204.1 | -223.8 | **-19.7** | -£19.70 | -58.7 | 0.91 | 86 | 1/3 |
| Stop 18 | 31 | +233.9 | -209.5 | **+24.4** | +£24.40 | -6.6 | 1.12 | 53 | 2/3 |
| Stop 24 | 30 | +255.8 | -191.1 | **+64.7** | +£64.70 | +34.7 | 1.34 | 59 | 2/3 |
| Entries 12:00-17:00 only | 18 | +136.5 | -121.4 | **+15.1** | +£15.10 | -2.9 | 1.12 | 46 | 2/3 |
| Entries 07:00-12:00 only | 15 | +101.5 | -89.7 | **+11.8** | +£11.80 | -3.2 | 1.13 | 36 | 2/3 |
| Plus the swing direction | 26 | +127.7 | -165.0 | **-37.3** | -£37.30 | -63.3 | 0.77 | 80 | 2/3 |
| Plus the ATR x8 direction | 32 | +190.8 | -186.5 | **+4.3** | +£4.30 | -27.7 | 1.02 | 63 | 2/3 |
| Plus the six pairs' hourly reading | 30 | +215.0 | -167.7 | **+47.3** | +£47.30 | +17.3 | 1.28 | 64 | 2/3 |

Only "plus the six pairs' hourly reading" was positive after the extra pip in both stages, so only it went to the long test.

## Stage 4: January 2024 to September 2026
| Rule | Closed trades | Winning pips | Losing pips | Net pips | Profit | Net after 1 more pip a trade | Profit factor | Largest fall | Periods in profit |
|---|---|---|---|---|---|---|---|---|---|
| EMA Pullback B, approved rules | 870 | +5425.5 | -6519.9 | **-1094.4** | -£1094.40 | -1964.4 | 0.83 | 1187 | 10/33 |
| Six pairs must agree (daily and 4-hour) | 391 | +2660.0 | -2825.9 | **-165.9** | -£165.90 | -556.9 | 0.94 | 335 | 16/33 |
| Plus the six pairs' hourly reading (promoted) | 358 | +2470.4 | -2624.3 | **-153.9** | -£153.90 | -511.9 | 0.94 | 371 | 14/33 |
| Control: the opposite side | 965 | +6541.5 | -6579.4 | **-37.9** | -£37.90 | -1002.9 | 0.99 | 643 | 15/33 |

**The promoted rule failed.** On the periods not used to pick it, it made 309 trades and lost 224.1 pips (-533.1 after the extra pip). It lost in 2024 and 2026.

## ATR momentum and swing, January 2024 to September 2026
| Rule | Closed trades | Closed net pips | Profit | Net after 1 more pip a trade | By year of closing | Largest fall of closed total | Nights held | Unrealised at the end |
|---|---|---|---|---|---|---|---|---|
| ATR x8, day version | 184 | **+304.0** | +£304.00 | +120.0 | 2024 -14, 2025 +533, 2026 -215 | 390 | 0 | none |
| ... six pairs must agree | 38 | **-13.6** | -£13.60 | -51.6 | 2024 -65, 2025 +28, 2026 +23 | 258 | 0 | none |
| ... EUR/USD and USD/JPY must agree | 34 | **-82.5** | -£82.50 | -116.5 | 2024 -247, 2025 +110, 2026 +54 | 323 | 0 | none |
| ATR x6, day version | 294 | **-673.8** | -£673.80 | -967.8 | 2024 -532, 2025 +237, 2026 -378 | 689 | 0 | none |
| ATR x4, day version | 609 | **-290.1** | -£290.10 | -899.1 | 2024 -131, 2025 -168, 2026 +9 | 829 | 0 | none |
| ATR x8, held | 192 | **+30.7** | +£30.70 | -161.3 | 2024 -356, 2025 +798, 2026 -412 | 1288 | 998 | buy -22.4 |
| ... six pairs must agree | 40 | **-479.0** | -£479.00 | -519.0 | 2024 +45, 2025 -386, 2026 -137 | 582 | 179 | none |
| ... EUR/USD and USD/JPY must agree | 34 | **-84.8** | -£84.80 | -118.8 | 2024 +14, 2025 +25, 2026 -124 | 534 | 149 | none |
| ATR x6, held | 306 | **-153.1** | -£153.10 | -459.1 | 2024 -920, 2025 +1423, 2026 -656 | 1048 | 998 | buy -2.2 |
| ATR x4, held | 642 | **-2474.2** | -£2474.20 | -3116.2 | 2024 -1090, 2025 -654, 2026 -730 | 2634 | 1001 | buy +18.9 |
| Swing, GBP/USD alone | 78 | **+918.4** | +£918.40 | +840.4 | 2024 +833, 2025 +524, 2026 -439 | 735 | 899 | sell -0.4 |
| ... EUR/USD and USD/JPY confirm early reversals | 62 | **+595.1** | +£595.10 | +533.1 | 2024 +704, 2025 +656, 2026 -765 | 1271 | 960 | sell +64.7 |
| ... six pairs confirm early reversals | 66 | **+409.9** | +£409.90 | +343.9 | 2024 +687, 2025 +432, 2026 -710 | 1150 | 960 | sell +64.7 |
| Swing without early reversals | 26 | **+927.9** | +£927.90 | +901.9 | 2024 +808, 2025 +581, 2026 -461 | 748 | 891 | sell +64.7 |

Swing depends on very few trades: without its three best, +918.4 becomes -317.6. Resampling its trades gives a 95% range of -966 to +2,991 pips, so the total cannot be told apart from zero.

### 2023 holdout
| Rule | Closed trades | Closed net pips | Profit | Net after 1 more pip a trade | By year of closing | Largest fall of closed total | Nights held | Unrealised at the end |
|---|---|---|---|---|---|---|---|---|
| Swing, January to November | 43 | **-1449.2** | -£1449.20 | -1492.2 | 2023 -1449 | 1471 | 314 | buy +394.2 |
| Swing without early reversals, January to November | 13 | **-1372.9** | -£1372.90 | -1385.9 | 2023 -1373 | 1373 | 306 | buy +245.9 |
| ATR x8 day, January to November | 65 | **-42.5** | -£42.50 | -107.5 | 2023 -42 | 565 | 7 | none |
| ATR x8 held, January to November | 66 | **-1230.7** | -£1230.70 | -1296.7 | 2023 -1231 | 1762 | 333 | sell -17.8 |

February to July 2023 is missing up to 32% of its hours, so the complete part, August to November, is shown separately. Swing fails there too:

| Rule | Closed trades | Closed net pips | Profit | Net after 1 more pip a trade | By year of closing | Largest fall of closed total | Nights held | Unrealised at the end |
|---|---|---|---|---|---|---|---|---|
| Swing | 27 | **-948.6** | -£948.60 | -975.6 | 2023 -949 | 949 | 103 | buy +394.2 |
| Swing without early reversals | 7 | **-975.9** | -£975.90 | -982.9 | 2023 -976 | 976 | 95 | buy +245.9 |
| ATR x8 day | 24 | **+74.1** | +£74.10 | +50.1 | 2023 +74 | 244 | 0 | none |
| ATR x8 held | 23 | **+3.7** | +£3.70 | -19.3 | 2023 +4 | 386 | 118 | sell -17.8 |

ATR's small gain in those four months is well inside chance (24 trades), and over the whole 11 months it lost.

## What multi-currency intelligence contributed
Every allowed signal in the 11 weeks and 3 months, traded on its own:

| Mechanism | Six pairs agree | All other signals | Difference a trade (95% range) |
|---|---|---|---|
| EMA Pullback B | +0.47 pips (104) | -5.41 pips (112) | **+5.87** (+1.09 to +11.00) |
| Slow Grind | -1.59 pips (367) | -0.75 pips (925) | -0.84 (-3.50 to +1.73) |

For EMA Pullback B the reading separates bad trades from average ones, but the trades it keeps only break even before slippage. Over 33 months it cut the loss from -1094.4 to -165.9 pips. This was the only clear difference among 14 readings tested, so part of it may be luck. For ATR and swing, every currency version did worse than GBP/USD alone.

## Defects and corrections
1. **ATR control started on 8 January each year.** The earlier yearly control left out the first trading days. Including them changes 2024 from +246.7 to -13.8 for the day version. The earlier figures are reproduced exactly from their own dates, so this is coverage, not an arithmetic error.
2. **Slippage in the earlier replay moved the stops**, which changed which trades happened. Here it is a plain cost, so the trades stay the same.
3. **My first chance test for the currency filters was wrong** (it used one reading a day). It was replaced before use; the table above is from the corrected test.
4. **2023 tick gaps**, February to July, as described above. They were found after the holdout had been opened.
5. **Known limit:** the entry signals of EMA Pullback B and Slow Grind come from the bot's own strategy classes run on the recorded ticks. I checked my trades against the other replay engine for one week only, and both read the same signal file.

## Most promising
Nothing here is ready to trade. The one lead is the six-pair reading as a filter for losing EMA Pullback B trades. It has no profitable version yet.

## Running now, and next
- **Running:** nothing.
- **Next:** no further test is planned. More variations on the same 2024 to 2026 data would mostly find luck. January to November 2023 is still unused for EMA Pullback B and Slow Grind, and is best kept for a genuinely new idea.

## Where everything is
- **Code, configurations and every trade:** AutoBot, branch `dev/movement-multicurrency-20261224`, commit `820a85f`, folder `research/profitability/`. `results/<experiment>.<periods>.csv` is the trade ledger; the `.json` beside it holds the exact configuration, totals and refusals. `README.md` lists the commands.
- **Raw ticks (server only):** `~/research/multipair_history_20261225/ticks/<PAIR>/<YYYYMM>.npy`. Each row is UTC milliseconds, bid, offer, in tenths of a pip. Integrity manifest: `research/profitability/results/tick_manifest.csv`; all 47 GBP/USD files matched it.
- **Prepared inputs (server only):** `~/research/profitability_20261225/data`, hashes in `results/inputs_sha256.txt`.
