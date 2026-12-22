# Re-entry restriction after rejection/exhaustion exits, and the simple price/100 EMA crossover (22 Dec 2026)

Research only. No production change and no broker call. The test was approved by the owner on 22 December and declared before any run in `PREREG_reentry.md` (sha256 e5b5eafe…). It follows `m1m5_corrections_20261222.md` (b2e2c9e). The unrestricted variants reproduce that report trade for trade.

## 1. Answer

**The restriction works as intended on 22 December and in 2024, but it does not make the mechanism profitable.**
- **22 December:** B+R1 goes from −7.6 to +38.9 pips (the base was +3.1). B+R2 goes to +38.2 and B+X5 to +16.2. The R1 exit takes the morning BUY at 13:35 (+35.7). The refused 13:47 re-buy at 12808.0 would have lost 28.5.
- **2024** (292 unseen days, archived broker ticks): every restricted variant beats both its unrestricted form and the base.

  | Variant | Without restriction | With restriction | Change | Change vs base (−2,980) |
  |---|---|---|---|---|
  | R1 | −3,379 | −2,335 | +1,044 | +645 |
  | R2 | −3,504 | −1,901 | +1,603 | +1,078 |
  | X5 | −4,080 | −2,027 | +2,053 | +953 |

  All three still lose: 6.5–8.0 pips a day. Under the declared rule (beat the comparator **and** be positive on 2024), **2025 was not run**.

**The three quantities you asked for:**

| 2024 | R1 + restriction | R2 + restriction | X5 + restriction |
|---|---|---|---|
| Same-direction re-entries refused | 476 | 1,087 | 958 |
| Profit retained (losses those trades would have made) | 3,075.1 | 5,847.2 | 6,083.6 |
| Profitable continuation missed (gains those trades would have made) | 2,030.7 | 4,244.4 | 4,030.9 |
| Net of the refused trades | −1,044.4 | −1,602.8 | −2,052.7 |
| Opposite-direction trades refused by the restriction | 0 | 0 | 0 |
| Opposite M1 signals refused by the existing M5 context during a wait (as trades) | 10,217 (−9,509.7) | 14,799 (−13,792.6) | 16,473 (−16,191.3) |

- **The restriction itself never refuses an opposite trade.** The existing context does: an opposite entry needs an M5 close beyond the 200 EMA, and that close is the reset itself.
- **The opposite signals the context refused while waiting would have lost heavily if taken.** No opportunity was lost there.
- **Method:** refused trades are simulated as "shadow" trades with the same exits. They never affect the real trades.

**The simple price/100 EMA crossover** (always in the market, reverse on each close across the 100 EMA, no other condition). Each timeframe loses:

| Timeframe | 2024 net | Pips/day | Trades/day | Entry delay (median pips) | Premature exits | Unnecessary trades |
|---|---|---|---|---|---|---|
| M1 | −25,898.9 | −88.7 | 77.8 | 11.8 | 6,284 | 13,554 |
| M5 | −4,599.1 | −15.8 | 14.2 | 18.5 | 960 | 2,352 |
| H1 | −540.5 | −1.9 | 1.2 | 31.4 | 23 | 120 |

- **22 December:** M1 −88.6, M5 −22.1, H1 −57.8.
- **15–21 December:** M1 −745.3, M5 −443.8, H1 +70.7. The H1 figure is the same 14 December sell carried, as in 1359a21.

The separate request for this test was not in this session or in any session transcript from the last three days. It was run in the plainest form of the words: one candle close against its 100 EMA, on M1, M5 and H1.

## 2. 15–22 December (broker ticks)

| Config | 22 Dec net (marked) | 15–21 Dec net | Entry delay median | Premature exits | Unnecessary trades | Trades | Same-direction entries refused (shadow) | Shadow losses = retained | Shadow wins = continuation missed | Opposite trades taken during a block | Opposite signals refused by context during a block (shadow net) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B+R1 | -7.6 | -301.6 | 24.5 | 17 | 34 | 72 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| B+R1+block | +38.9 | -269.5 | 24.5 | 15 | 21 | 53 | 19 | 151.9 | 73.3 | 0 (+0.0) | 263 (-453.6) |
| B+R2 | -7.7 | -300.0 | 24.3 | 26 | 44 | 94 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| B+R2+block | +38.2 | -229.7 | 24.5 | 17 | 21 | 53 | 41 | 237.8 | 121.6 | 0 (+0.0) | 382 (-708.9) |
| B+X5 | -19.7 | -292.3 | 23.0 | 19 | 33 | 75 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| B+X5+block | +16.2 | -186.9 | 24.5 | 16 | 20 | 52 | 23 | 197.0 | 48.1 | 0 (+0.0) | 358 (-644.5) |
| B | +3.1 | -278.1 | 24.5 | 15 | 21 | 53 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| X100 1m | -88.6 | -745.3 | 13.0 | 121 | 273 | 464 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| X100 5m | -22.1 | -443.8 | 22.0 | 29 | 54 | 106 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |
| X100 1h | -57.8 | +70.7 | 51.0 | 0 | 5 | 6 | 0 | 0.0 | 0.0 | 0 (+0.0) | 0 (+0.0) |

## 3. 2024

| Config | Days traded | Trades/day | Net pips (marked daily) | Net/day | Losing days | Max drawdown (daily) | Best day | Entry delay (median of segment medians) | Legs entered | Premature exits | Unnecessary trades |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B+R1 | 278 | 8.7 | -3378.9 | -11.57 | 170 | 3378.9 | +136.9 | 22.4 | 583/829 | 565 | 1132 |
| B+R1+block | 257 | 7.1 | -2334.5 | -7.99 | 142 | 2470.4 | +134.2 | 22.2 | 539/829 | 484 | 952 |
| B+R2 | 278 | 10.8 | -3504.0 | -12.00 | 167 | 3504.0 | +131.7 | 22.7 | 613/829 | 773 | 1337 |
| B+R2+block | 254 | 7.1 | -1901.2 | -6.51 | 140 | 2119.3 | +119.8 | 22.2 | 539/829 | 524 | 952 |
| B+X5 | 278 | 10.4 | -4079.8 | -13.97 | 173 | 4079.8 | +125.0 | 21.5 | 614/829 | 690 | 1438 |
| B+X5+block | 247 | 7.1 | -2027.1 | -6.94 | 154 | 2045.5 | +105.7 | 22.2 | 539/829 | 505 | 952 |
| B | 278 | 7.1 | -2979.7 | -10.20 | 163 | 2984.6 | +136.9 | 22.2 | 539/829 | 425 | 952 |
| X100 1m | 278 | 77.8 | -25898.9 | -88.69 | 250 | 25899.6 | +120.8 | 11.8 | 759/829 | 6284 | 13554 |
| X100 5m | 278 | 14.2 | -4599.1 | -15.75 | 175 | 4658.2 | +116.8 | 18.5 | 630/829 | 960 | 2352 |
| X100 1h | 278 | 1.2 | -540.5 | -1.85 | 140 | 1144.0 | +136.9 | 31.4 | 187/829 | 23 | 120 |

292 days

| Config | Same-direction entries refused | Shadow losses = profit retained | Shadow wins = continuation missed | Net of refused trades | Opposite trades taken during a block | Opposite signals refused by context during a block (shadow net) |
|---|---|---|---|---|---|---|
| B+R1+block | 476 | 3075.1 | 2030.7 | -1044.4 | 0 (+0.0) | 10217 (-9509.7) |
| B+R2+block | 1087 | 5847.2 | 4244.4 | -1602.8 | 0 (+0.0) | 14799 (-13792.6) |
| B+X5+block | 958 | 6083.6 | 4030.9 | -2052.7 | 0 (+0.0) | 16473 (-16191.3) |

## 4. 22 December trades with the restriction (real trades and refused "shadow" re-entries)

### B+R1+block

| Real or shadow | Side | Entry | Price | Exit | Price | Net | Exit reason |
|---|---|---|---|---|---|---|---|
| shadow (refused, same direction) | SELL | 21 22:56 | 12764.7 | 21 23:25 | 12780.2 | -15.5 | M5 close beyond the M5 200 EMA |
| real | BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 01:10 | 12769.6 | 22 03:00 | 12753.8 | +15.8 | rejection: M5 close back above S1 12750.0 |
| shadow (refused, same direction) | SELL | 22 03:02 | 12752.1 | 22 03:05 | 12754.1 | -2.0 | rejection: M5 close back above S1 12750.0 |
| shadow (refused, same direction) | SELL | 22 04:48 | 12758.5 | 22 07:10 | 12751.7 | +6.8 | rejection: M5 close back above S1 12750.0 |
| shadow (refused, same direction) | SELL | 22 07:48 | 12744.9 | 22 08:15 | 12766.7 | -21.8 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 08:15 | 12766.7 | 22 13:35 | 12802.4 | +35.7 | rejection: M5 close back below R1 12803.9 |
| shadow (refused, same direction) | BUY | 22 13:36 | 12803.8 | 22 13:45 | 12802.8 | -1.0 | rejection: M5 close back below R1 12803.9 |
| shadow (refused, same direction) | BUY | 22 13:47 | 12808.0 | 22 17:20 | 12779.5 | -28.5 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | end of data |

### B+R2+block

| Real or shadow | Side | Entry | Price | Exit | Price | Net | Exit reason |
|---|---|---|---|---|---|---|---|
| shadow (refused, same direction) | SELL | 21 22:56 | 12764.7 | 21 23:25 | 12780.2 | -15.5 | M5 close beyond the M5 200 EMA |
| real | BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 01:10 | 12769.6 | 22 03:00 | 12753.8 | +15.8 | rejection: M5 close back above S1 12750.0 |
| shadow (refused, same direction) | SELL | 22 03:02 | 12752.1 | 22 03:05 | 12754.1 | -2.0 | rejection: M5 close back above S1 12750.0 |
| shadow (refused, same direction) | SELL | 22 04:48 | 12758.5 | 22 07:05 | 12750.3 | +8.2 | rejection: M5 close back above PDL 12748.7 |
| shadow (refused, same direction) | SELL | 22 07:48 | 12744.9 | 22 08:15 | 12766.7 | -21.8 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 08:15 | 12766.7 | 22 13:20 | 12801.7 | +35.0 | rejection: M5 close back below PDH 12802.6 |
| shadow (refused, same direction) | BUY | 22 13:20 | 12803.2 | 22 13:35 | 12802.4 | -0.8 | rejection: M5 close back below R1 12803.9 |
| shadow (refused, same direction) | BUY | 22 13:36 | 12803.8 | 22 13:45 | 12802.8 | -1.0 | rejection: M5 close back below R1 12803.9 |
| shadow (refused, same direction) | BUY | 22 13:47 | 12808.0 | 22 17:20 | 12779.5 | -28.5 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | end of data |

### B+X5+block

| Real or shadow | Side | Entry | Price | Exit | Price | Net | Exit reason |
|---|---|---|---|---|---|---|---|
| real | SELL | 21 20:12 | 12775.5 | 21 23:05 | 12779.7 | -4.2 | M5 exhaustion |
| real | BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 01:10 | 12769.6 | 22 04:00 | 12760.1 | +9.5 | M5 exhaustion |
| shadow (refused, same direction) | SELL | 22 04:48 | 12758.5 | 22 08:05 | 12764.8 | -6.3 | M5 exhaustion |
| real | BUY | 22 08:15 | 12766.7 | 22 12:55 | 12786.0 | +19.3 | M5 exhaustion |
| shadow (refused, same direction) | BUY | 22 13:19 | 12800.5 | 22 14:30 | 12792.2 | -8.3 | M5 exhaustion |
| shadow (refused, same direction) | BUY | 22 15:00 | 12800.8 | 22 17:20 | 12779.5 | -21.3 | M5 close beyond the M5 200 EMA |
| real | SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | M5 close beyond the M5 200 EMA |
| real | BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | end of data |

## 5. Reproduce

- `fix2.py`: the restriction, the shadow accounting and the crossover;
- `run_live2.py`;
- `run_arch2.py <year> <out>`: reuses `mixed_tf_20261222/run_arch.py` and `score.py` unchanged.

Outputs: `live_results2.md`, `results2_2024.md`, `shadows_2024.md`, `trades_22dec_block.md`, `out_live2.json`.
