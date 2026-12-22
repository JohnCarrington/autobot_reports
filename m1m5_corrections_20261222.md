# Three corrections to M1 entry + M5 context + M5 200 EMA exit (22 Dec 2026)

Research only. No production change and no broker call. The corrections were declared before any run in `PREREG.md` (sha256 e1fb54d7…). The base is M1+M5 C1/X200 from 1359a21; it reproduces that report trade for trade.

## 1. Answer

**None of the corrections improves the base on unseen days.** All 15 variants lose more than the base over 292 days of 2024 broker ticks (base −2,979.7). Under the declared rule, 2025 was not run.

**1. Entry: what delayed the morning BUY by 24 pips.**
- The M1 signal itself was early. The 7/13/21 alignment plus MACD was up at **07:07, at 12750.8, 8 pips off the low**, and again at 07:57 (`diag_morning.md`).
- Two conditions held it back, and both come from the M5 200 EMA:
  - the overnight SELL stays open until an M5 close above the M5 200 EMA;
  - the context needs the M5 close above both the 100 EMA (crossed at 08:05) and the 200 EMA (crossed at 08:15).
- Removing either one alone changes nothing on 22 December. With the 100 EMA context only (E1), the SELL is still open. With reversal on a qualifying entry (E2), the context still blocks.
- Removing both (E1+E2) buys at 08:05. That buy is then closed at 08:10, because an entry below the 200 EMA is immediately inside the 200 EMA exit.
- **The 200 EMA is the holding rule and the entry gate at once**, so earlier entry and the holding behaviour cannot be separated inside this design.
- In 2024, earlier entry cut the median entry delay from 22.2 to 19.0 pips (E1+E2) or 10.5 (no context). It tripled or more the premature exits and unnecessary trades, and lost 3,600–26,500 pips more than the base.

**2. Holding.** Kept unchanged in every variant (M5 200 EMA exit).

**3. Exit: could the existing rejection and exhaustion research have taken the 13:27 reversal at R1?**
- **On 22 December, yes, approximately.**
  - The R1 rejection exit (an M5 close back below the daily R1 at 12803.9, after trading above it) closed the morning BUY at **13:35, at 12802.4: +35.7 pips** against +12.8 for the base.
  - The wider level set (R2 in the table, which adds the previous day's high) closed it at 13:20, at 12801.7.
  - The M5 exhaustion rule closed it earlier, at 12:55 (12786.0, +19.3).
- **But each gain was given back by re-entry.** After the exit, the M1 entry and M5 context still pointed up, so the system bought again at 13:47, at 12808.0, and lost 28.5 into the afternoon decline. The 22 December total was therefore −7.6, against the base's +3.1.
- **In 2024 the exits themselves help.** On the trades the base also took (same entry), the added exit beat the base's exit:
  - R1 rejection: 187 times against 75, +645 pips;
  - wider levels: 311 against 112, +1,079;
  - M5 exhaustion: 454 against 125, +953.

  The configurations still lose overall, because the re-entries after those exits lose more (`exit_check_2024.md`).

**Equivalent logic on the two declines.**
- **Overnight decline:** the S1 rejection exit closed the SELL at 03:00 (+15.8). The re-entries at 03:02, 04:48 and 07:48 then gave most of it back; the 07:48 sell at the low lost 21.8.
- **Afternoon decline:** the base never sold it; its BUY was held until 17:20. None of the corrections produced a profitable sell, because the M5 context stays up until the decline is over.

## 2. Incremental change, 15–22 December (broker ticks)

| Config | 22 Dec net (marked) | Δ vs B | 22 Dec trades | 15–21 Dec net | Δ vs B | Entry delay median | Δ | Premature exits | Δ | Unnecessary trades | Δ | Trades |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | +3.1 | +0.0 | 6 | -278.1 | +0.0 | 24.5 | +0.0 | 15 | +0 | 21 | +0 | 53 |
| E1 | +3.1 | +0.0 | 6 | -267.0 | +11.1 | 24.5 | +0.0 | 15 | +0 | 21 | +0 | 53 |
| E2 | +3.1 | +0.0 | 6 | -278.1 | +0.0 | 24.5 | +0.0 | 15 | +0 | 21 | +0 | 53 |
| E3 | +6.4 | +3.3 | 6 | -326.2 | -48.1 | 24.5 | +0.0 | 16 | +1 | 32 | +11 | 65 |
| E1+E2 | -12.4 | -15.5 | 15 | -508.7 | -230.6 | 22.0 | -2.5 | 58 | +43 | 63 | +42 | 148 |
| E3+E2 | -149.8 | -152.9 | 101 | -1195.7 | -917.6 | 11.8 | -12.8 | 216 | +201 | 394 | +373 | 695 |
| B+R1 | -7.6 | -10.7 | 11 | -301.6 | -23.5 | 24.5 | +0.0 | 17 | +2 | 34 | +13 | 72 |
| B+R2 | -7.7 | -10.8 | 12 | -300.0 | -21.9 | 24.3 | -0.2 | 26 | +11 | 44 | +23 | 94 |
| B+X5 | -19.7 | -22.8 | 9 | -292.3 | -14.2 | 23.0 | -1.5 | 19 | +4 | 33 | +12 | 75 |
| E1+E2+R1 | -23.1 | -26.2 | 20 | -515.9 | -237.8 | 22.0 | -2.5 | 60 | +45 | 73 | +52 | 165 |
| E1+E2+R2 | -23.2 | -26.3 | 21 | -524.1 | -246.0 | 21.9 | -2.6 | 71 | +56 | 83 | +62 | 190 |
| E1+E2+X5 | -37.1 | -40.2 | 18 | -494.5 | -216.4 | 21.8 | -2.7 | 60 | +45 | 72 | +51 | 163 |
| E3+E2+R1 | -155.9 | -159.0 | 104 | -1202.7 | -924.6 | 11.8 | -12.8 | 216 | +201 | 401 | +380 | 706 |
| E3+E2+R2 | -162.6 | -165.7 | 107 | -1261.4 | -983.3 | 11.0 | -13.6 | 226 | +211 | 416 | +395 | 734 |
| E3+E2+X5 | -149.8 | -152.9 | 101 | -1195.7 | -917.6 | 11.8 | -12.8 | 216 | +201 | 394 | +373 | 695 |

## 3. Incremental change, 2024 (292 unseen days, archived broker ticks, frozen manifest 3e51faf)

| Config | Days traded | Trades/day | Net pips (marked daily) | Net/day | Losing days | Max drawdown (daily) | Best day | Entry delay (median of segment medians) | Legs entered | Premature exits | Unnecessary trades |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | 278 | 7.1 | -2979.7 | -10.20 | 163 | 2984.6 | +136.9 | 22.2 | 539/829 | 425 | 952 |
| E1 | 278 | 7.7 | -3097.5 | -10.61 | 166 | 3110.6 | +136.9 | 22.2 | 540/829 | 495 | 1040 |
| E2 | 278 | 7.1 | -2979.7 | -10.20 | 163 | 2984.6 | +136.9 | 22.2 | 539/829 | 425 | 952 |
| E3 | 278 | 9.5 | -3810.0 | -13.05 | 170 | 3851.1 | +136.9 | 21.8 | 542/829 | 583 | 1458 |
| E1+E2 | 278 | 20.9 | -6596.2 | -22.59 | 189 | 6596.2 | +115.5 | 19.0 | 636/829 | 1788 | 2754 |
| E3+E2 | 278 | 99.9 | -29490.2 | -100.99 | 271 | 29490.2 | +52.9 | 10.5 | 767/829 | 8290 | 17188 |
| B+R1 | 278 | 8.7 | -3378.9 | -11.57 | 170 | 3378.9 | +136.9 | 22.4 | 583/829 | 565 | 1132 |
| B+R2 | 278 | 10.8 | -3504.0 | -12.00 | 167 | 3504.0 | +131.7 | 22.7 | 613/829 | 773 | 1337 |
| B+X5 | 278 | 10.4 | -4079.8 | -13.97 | 173 | 4079.8 | +125.0 | 21.5 | 614/829 | 690 | 1438 |
| E1+E2+R1 | 278 | 22.5 | -6948.2 | -23.80 | 192 | 6948.2 | +115.5 | 19.2 | 666/829 | 1952 | 2928 |
| E1+E2+R2 | 278 | 24.7 | -7207.9 | -24.68 | 190 | 7207.9 | +97.1 | 19.3 | 690/829 | 2180 | 3138 |
| E1+E2+X5 | 278 | 23.4 | -7471.9 | -25.59 | 195 | 7471.9 | +117.0 | 18.8 | 684/829 | 2000 | 3115 |
| E3+E2+R1 | 278 | 101.3 | -29853.6 | -102.24 | 271 | 29853.6 | +50.6 | 10.5 | 772/829 | 8446 | 17347 |
| E3+E2+R2 | 278 | 103.2 | -30439.5 | -104.24 | 272 | 30439.5 | +47.6 | 10.6 | 777/829 | 8628 | 17571 |
| E3+E2+X5 | 278 | 99.9 | -29489.0 | -100.99 | 271 | 29489.0 | +52.9 | 10.5 | 767/829 | 8290 | 17188 |

292 days

### What the added exits did on trades the base also took

| Added exit | Times it fired | Same entry in B | Better than B's exit | Worse | Pips vs B on those trades (exit only, before any re-entry) |
|---|---|---|---|---|---|
| B+R1 | 523 | 262 | 187 | 75 | +645.2 |
| B+R2 | 1201 | 423 | 311 | 112 | +1078.5 |
| B+X5 | 1229 | 583 | 454 | 125 | +952.7 |

## 4. 22 December trades


### B

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 20:12 | 12775.5 | 21 23:25 | 12780.2 | -4.7 | -16.9 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | -7.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 08:15 | 12766.7 | +2.9 | -3.0 | M5 close beyond the M5 200 EMA |
| BUY | 22 08:15 | 12766.7 | 22 17:20 | 12779.5 | +12.8 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | -4.7 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

### E1+E2

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 20:12 | 12775.5 | 21 23:05 | 12779.7 | -4.2 | -16.9 | reversed by a qualifying opposite entry |
| BUY | 21 23:05 | 12779.7 | 21 23:10 | 12773.5 | -6.2 | -6.1 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:10 | 12780.6 | 21 23:15 | 12774.9 | -5.7 | -7.4 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:15 | 12779.6 | 21 23:20 | 12775.2 | -4.4 | -4.8 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:20 | 12779.2 | 22 00:05 | 12773.8 | -5.4 | -6.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 05:45 | 12765.2 | +4.4 | -3.0 | reversed by a qualifying opposite entry |
| BUY | 22 05:45 | 12765.2 | 22 05:50 | 12763.0 | -2.2 | -3.3 | M5 close beyond the M5 200 EMA |
| SELL | 22 06:07 | 12761.9 | 22 08:05 | 12764.8 | -2.9 | -3.4 | reversed by a qualifying opposite entry |
| BUY | 22 08:05 | 12764.8 | 22 08:10 | 12761.9 | -2.9 | -3.4 | M5 close beyond the M5 200 EMA |
| BUY | 22 08:11 | 12764.8 | 22 16:05 | 12786.3 | +21.5 | -4.1 | reversed by a qualifying opposite entry |
| SELL | 22 16:05 | 12786.3 | 22 16:10 | 12789.8 | -3.5 | -5.9 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:20 | 12782.7 | 22 16:25 | 12784.1 | -1.4 | -2.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:25 | 12782.6 | 22 16:30 | 12783.6 | -1.0 | -2.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:30 | 12782.1 | 22 16:35 | 12783.2 | -1.1 | -3.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:35 | 12781.7 | 22 16:40 | 12785.0 | -3.3 | -3.6 | M5 close beyond the M5 200 EMA |
| BUY | 22 16:55 | 12789.7 | 22 17:16 | 12780.9 | -8.8 | -9.2 | reversed by a qualifying opposite entry |
| SELL | 22 17:16 | 12780.9 | 22 17:40 | 12784.1 | -3.2 | -3.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

### B+R1

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 22:56 | 12764.7 | 21 23:25 | 12780.2 | -15.5 | -18.1 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | -7.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 03:00 | 12753.8 | +15.8 | -3.0 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 03:02 | 12752.1 | 22 03:05 | 12754.1 | -2.0 | -2.6 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 04:48 | 12758.5 | 22 07:10 | 12751.7 | +6.8 | -9.1 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 07:48 | 12744.9 | 22 08:15 | 12766.7 | -21.8 | -23.1 | M5 close beyond the M5 200 EMA |
| BUY | 22 08:15 | 12766.7 | 22 13:35 | 12802.4 | +35.7 | -2.8 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:36 | 12803.8 | 22 13:45 | 12802.8 | -1.0 | -3.2 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:47 | 12808.0 | 22 17:20 | 12779.5 | -28.5 | -30.3 | M5 close beyond the M5 200 EMA |
| SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | -4.7 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

### B+R2

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 22:56 | 12764.7 | 21 23:25 | 12780.2 | -15.5 | -18.1 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | -7.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 03:00 | 12753.8 | +15.8 | -3.0 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 03:02 | 12752.1 | 22 03:05 | 12754.1 | -2.0 | -2.6 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 04:48 | 12758.5 | 22 07:05 | 12750.3 | +8.2 | -9.1 | rejection: M5 close back above PDL 12748.7 |
| SELL | 22 07:48 | 12744.9 | 22 08:15 | 12766.7 | -21.8 | -23.1 | M5 close beyond the M5 200 EMA |
| BUY | 22 08:15 | 12766.7 | 22 13:20 | 12801.7 | +35.0 | -2.8 | rejection: M5 close back below PDH 12802.6 |
| BUY | 22 13:20 | 12803.2 | 22 13:35 | 12802.4 | -0.8 | -3.6 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:36 | 12803.8 | 22 13:45 | 12802.8 | -1.0 | -3.2 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:47 | 12808.0 | 22 17:20 | 12779.5 | -28.5 | -30.3 | M5 close beyond the M5 200 EMA |
| SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | -4.7 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

### B+X5

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 20:12 | 12775.5 | 21 23:05 | 12779.7 | -4.2 | -16.9 | M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning |
| BUY | 21 23:25 | 12780.2 | 22 00:05 | 12773.8 | -6.4 | -7.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 04:00 | 12760.1 | +9.5 | -3.0 | M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning |
| SELL | 22 04:48 | 12758.5 | 22 08:05 | 12764.8 | -6.3 | -9.1 | M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning |
| BUY | 22 08:15 | 12766.7 | 22 12:55 | 12786.0 | +19.3 | -2.8 | M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning |
| BUY | 22 13:19 | 12800.5 | 22 14:30 | 12792.2 | -8.3 | -8.8 | M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning |
| BUY | 22 15:00 | 12800.8 | 22 17:20 | 12779.5 | -21.3 | -23.1 | M5 close beyond the M5 200 EMA |
| SELL | 22 17:20 | 12779.5 | 22 17:40 | 12784.1 | -4.6 | -4.7 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

### E1+E2+R1

| Side | Entry | Price | Exit | Price | Net | MAE | Exit reason |
|---|---|---|---|---|---|---|---|
| SELL | 21 22:56 | 12764.7 | 21 23:05 | 12779.7 | -15.0 | -18.1 | reversed by a qualifying opposite entry |
| BUY | 21 23:05 | 12779.7 | 21 23:10 | 12773.5 | -6.2 | -6.1 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:10 | 12780.6 | 21 23:15 | 12774.9 | -5.7 | -7.4 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:15 | 12779.6 | 21 23:20 | 12775.2 | -4.4 | -4.8 | M5 close beyond the M5 200 EMA |
| BUY | 21 23:20 | 12779.2 | 22 00:05 | 12773.8 | -5.4 | -6.5 | M5 close beyond the M5 200 EMA |
| SELL | 22 00:05 | 12773.8 | 22 00:55 | 12777.6 | -3.8 | -4.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 00:55 | 12777.6 | 22 01:00 | 12775.0 | -2.6 | -2.8 | M5 close beyond the M5 200 EMA |
| SELL | 22 01:10 | 12769.6 | 22 03:00 | 12753.8 | +15.8 | -3.0 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 03:02 | 12752.1 | 22 03:05 | 12754.1 | -2.0 | -2.6 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 04:48 | 12758.5 | 22 05:45 | 12765.2 | -6.7 | -9.1 | reversed by a qualifying opposite entry |
| BUY | 22 05:45 | 12765.2 | 22 05:50 | 12763.0 | -2.2 | -3.3 | M5 close beyond the M5 200 EMA |
| SELL | 22 06:07 | 12761.9 | 22 07:10 | 12751.7 | +10.2 | -2.6 | rejection: M5 close back above S1 12750.0 |
| SELL | 22 07:48 | 12744.9 | 22 08:05 | 12764.8 | -19.9 | -20.4 | reversed by a qualifying opposite entry |
| BUY | 22 08:05 | 12764.8 | 22 08:10 | 12761.9 | -2.9 | -3.4 | M5 close beyond the M5 200 EMA |
| BUY | 22 08:11 | 12764.8 | 22 13:35 | 12802.4 | +37.6 | -4.1 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:36 | 12803.8 | 22 13:45 | 12802.8 | -1.0 | -3.2 | rejection: M5 close back below R1 12803.9 |
| BUY | 22 13:47 | 12808.0 | 22 16:05 | 12786.3 | -21.7 | -22.4 | reversed by a qualifying opposite entry |
| SELL | 22 16:05 | 12786.3 | 22 16:10 | 12789.8 | -3.5 | -5.9 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:20 | 12782.7 | 22 16:25 | 12784.1 | -1.4 | -2.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:25 | 12782.6 | 22 16:30 | 12783.6 | -1.0 | -2.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:30 | 12782.1 | 22 16:35 | 12783.2 | -1.1 | -3.6 | M5 close beyond the M5 200 EMA |
| SELL | 22 16:35 | 12781.7 | 22 16:40 | 12785.0 | -3.3 | -3.6 | M5 close beyond the M5 200 EMA |
| BUY | 22 16:55 | 12789.7 | 22 17:16 | 12780.9 | -8.8 | -9.2 | reversed by a qualifying opposite entry |
| SELL | 22 17:16 | 12780.9 | 22 17:40 | 12784.1 | -3.2 | -3.3 | M5 close beyond the M5 200 EMA |
| BUY | 22 17:55 | 12788.1 | 22 19:41 | 12790.3 | +2.2 | -1.5 | end of data |

## 5. What this leaves

- **Entry:** the 24-pip delay belongs to the 200 EMA, not to the M1 trigger. An earlier entry needs a different holding rule, and an earlier entry with the current holding rule trades noise. No change is supported.
- **Exit:**
  - **What works:** the rejection and exhaustion exits close trades better than the 200 EMA, both on 22 December and on 2024.
  - **What fails:** re-entering immediately afterwards in the same direction.
  - **Not tested:** a rule restricting that re-entry. It was not declared, and writing one now would be a new rule fitted after seeing 22 December. Testing one needs your approval of its definition.

## 6. Reproduce

Folder `m1m5_fix_20261222/`:
- `diag.py`: the morning diagnosis;
- `fix.py`: the base and the corrections;
- `run_live.py`;
- `run_arch.py <year> <out>`: reuses `mixed_tf_20261222/run_arch.py` and `score.py` unchanged.

`out_live.json` holds every 15–22 December trade.
