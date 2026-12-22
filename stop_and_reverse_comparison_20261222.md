# Stop-and-reverse trading: results of six mechanisms and the corrections (22 December 2026)

Research only. Production was not touched. Prices are GBP/USD pips; times UTC (= UK).
Code, rules fixed in advance, all settings and every trade: AutoBot branch `research/stop-and-reverse-20261222`,
folder `research/stop_and_reverse` (`results/` for the tables and trade lists).

## Result

| | 22 Dec | 2024 | 2025 (holdout) | Broker ticks 15-21 Dec |
|---|---|---|---|---|
| Best mechanism on 22 Dec: Williams 15m rank-2 swing break | **+34.0** (2 trades) | -3.84 a day | -5.33 a day | -32.90 a day |
| Best corrected version (chosen on 2024) | -12.3 (1 trade) | **+3.76 a day** | **-3.31 a day** | +1.06 a day |
| Best result from any of 1,450 corrected versions on 22 Dec | +43.7 (3 trades) | | | |
| Objective | 100 | 100 | 100 | 100 |

**No mechanism or correction reached the objective, and none is ready for DEMO.** No corrected version was profitable in both 2024 and 2025.

## How it was run
- Buy at the ask, sell at the bid, on the tick after the decision. Always in the market, reversing on the opposite signal. No target,
  break-even, strategy permission or other filter. Day 00:00-20:30 UK unless stated.
- 22 December and 15-21 December: the broker's own ticks. 2024 and 2025: archived ticks (636 CLEAN days, frozen clock manifest
  `3e51faf`) with the broker's typical half-hour spread, because the archive holds vendor quotes. Wider spreads around news are not included
  for 2024-25, so real costs would be somewhat higher.
- Settings were chosen on 2024 only and frozen (hashes recorded) before 2025 was opened.
- Tests: no look-ahead (cutting the data changes no earlier decision, for every setting), fills, and agreement with separate plain-Python
  versions of Directional Change and Supertrend.

## 22 December: the six mechanisms

Movements available: **-35.7** (00:00 to 06:50), **+71.3** (06:50 to 13:27), **-35.4** (13:27 to 17:19) = 142.4 pips.
"Captured" = pips held with a movement less pips held against it. "False" = reversals against the movement in progress.

| Mechanism | Setting | Net pips | Trades | Max drawdown | False reversals | Captured: 1st / 2nd / 3rd movement | All |
|---|---|---|---|---|---|---|---|
| 1 Directional Change | standard: 15 pips | -46.1 | 11 | 63.3 | 4 | -25 / -13 / 14% | -9% |
| | best of day: 40 pips | +3.2 | 2 | 55.8 | 0 | 96 / -11 / -100% | -6% |
| 2 Williams hierarchy | standard: 5m rank-2 confirmed | -8.4 | 18 | 47.1 | 9 | -74 / 64 / -42% | 3% |
| | **best of day: 15m rank-2 break** | **+34.0** | 2 | 35.4 | 0 | 96 / 32 / -100% | 15% |
| 3 DC + Williams | standard: 15 pips + 5m rank 2 | -43.2 | 6 | 54.6 | 1 | -38 / 32 / -80% | -13% |
| | best of day: 8 to 20 pips + 15m rank 2 | +34.0 | 2 | 35.4 | 0 | 96 / 32 / -100% | 15% |
| 4 ATR trailing stop | standard: 15m x3 | -12.6 | 6 | 40.2 | 1 | -21 / 54 / -55% | 8% |
| | best of day: 5m x4 | +32.9 | 7 | 28.9 | 2 | 62 / 62 / -27% | **40%** |
| 5 Supertrend | standard and best: 15m 10/3 | +9.5 | 3 | 35.4 | 0 | 27 / 35 / -100% | -1% |
| 6 Parabolic SAR | standard: 15m 0.02 | -11.1 | 9 | 52.3 | 3 | 43 / 17 / -25% | 13% |
| | best of day: 1h 0.02 | +11.7 | 3 | 50.2 | 0 | 96 / 37 / -83% | 22% |

"Best of day" is picked in hindsight. The volatility-scaled DC could not be computed for December (only 8 days of ticks; it needs 14).

### Trades of the best settings

| Mechanism | Direction | Entry | Exit | Net |
|---|---|---|---|---|
| Williams 15m rank-2 break (and DC + Williams) | SELL | 00:00:00 12776.1 | 08:05:13 12767.5 | +8.6 |
| | BUY | 08:05:13 12767.5 | 20:29:49 12792.9 | +25.4 |
| ATR trail 5m x4 | BUY | 00:00:00 12777.6 | 00:01:17 12773.3 | -4.3 |
| | SELL | 00:01:17 12773.3 | 04:01:46 12761.6 | +11.7 |
| | BUY | 04:01:46 12761.6 | 06:16:24 12756.8 | -4.8 |
| | SELL | 06:16:24 12756.8 | 07:15:15 12756.7 | +0.1 |
| | BUY | 07:15:15 12756.7 | 15:51:25 12790.6 | +33.9 |
| | SELL | 15:51:25 12790.6 | 18:09:08 12793.6 | -3.0 |
| | BUY | 18:09:08 12793.6 | 20:29:49 12792.9 | -0.7 |
| Parabolic SAR 1h 0.02 | SELL | 00:00:00 12776.1 | 08:05:00 12765.7 | +10.4 |
| | BUY | 08:05:00 12765.7 | 17:09:45 12780.7 | +15.0 |
| | SELL | 17:09:45 12780.7 | 20:29:49 12794.4 | -13.7 |
| Supertrend 15m 10/3 | BUY | 00:00:00 12777.6 | 01:30:01 12763.7 | -13.9 |
| | SELL | 01:30:01 12763.7 | 08:15:01 12766.6 | -2.9 |
| | BUY | 08:15:01 12766.6 | 20:29:49 12792.9 | +26.3 |
| Directional Change 40 | SELL | 00:00:00 12776.1 | 08:24:13 12782.9 | -6.8 |
| | BUY | 08:24:13 12782.9 | 20:29:49 12792.9 | +10.0 |

All other trades, including the standard settings: `results/trades_2026-12-22.csv`.

## Best mechanism: the decisions between 142.4 and 34.0 pips

| Decision | Pips |
|---|---|
| Available | 142.4 |
| Entry: SELL at 00:00:00, just after the start | -1.4 |
| **Exit: SELL held from the 06:50 low (12742.5) to 08:05, when the 12766.85 swing high broke** | **-24.2** |
| **Entry: the BUY opened at that same moment, 24.2 above the low** | **-24.2** |
| **Holding: BUY kept through the whole fall from 13:27. Its swing low was 12775.75; price stopped at 12778.45, 2.7 pips short of it** | **-35.4** |
| **Entry: no SELL was opened at 13:27** | **-35.4** |
| Rise after 17:19, still long | +15.2 |
| Spread, two trades | -3.0 |
| **Net** | **34.0** |

With one sell added at 13:27 and held to the close, 100 pips needed both turns recognised within about 5 pips. At 5 pips the DC mechanism gives 85 signals that day.

## Corrections built and tested

On 22 December, each added alone to the best mechanism; then on history (pips a day, day 00:00-20:30):

| Correction | Decision it addresses | 22 Dec net (trades) | 2024 | 2025 |
|---|---|---|---|---|
| None | | +34.0 (2) | -3.84 | -5.33 |
| Give-back cap 20 | 13:27 turn missed | +1.7 (7) | -10.74 | -17.65 |
| Give-back cap 25 | same | -8.7 (5) | -6.62 | -14.58 |
| Give-back cap 30 | same | +16.8 (4) | -2.71 | -13.50 |
| Finer 5m swing once 30 pips long | 06:50 turn late | -29.3 (7) | -7.11 | -11.68 |
| Finer 5m swing once 60 pips long | same | +14.4 (4) | -6.68 | -7.22 |
| Return after a false reversal | false reversal held | +34.0 (2) | -4.19 | -5.95 |
| Enter on a 5-pip retest | late entry price | **+38.7** (2) | -4.48 | -6.88 |
| Enter on a 10-pip retest | same | +8.6 (1) | -2.81 | -5.89 |

All combinations with two bases, three sets of hours and two ways to start the day, plus the 07:00 opening-move rule: 1,450 versions in all.

| | 2024 | 2025 | 15-21 Dec |
|---|---|---|---|
| **Frozen best: DC 15 + Williams 15m rank 1, finer swing from 45 pips, 10-pip retest, 07:00-17:00** | **+963.0** (+3.76 a day, 2.6 trades, PF 1.27, drawdown 211) | **-844.7** (-3.31 a day, 2.9 trades, PF 0.83, drawdown 1,044) | +5.3 (8 trades) |
| Versions with a profit | 195 of 1,450 | 11 of 1,450 | |
| Versions with a profit in both years | **0** | **0** | |

**Judging each pullback on everything known** (movement size and age, time, volatility, speed, broken swings; trained on
January-June 2024, chosen on July-December 2024): **-1.11 a day on July-December 2024, -14.65 a day on 2025** (9.9 trades). The pullbacks it
rated most likely to be genuine reversals were genuine 33.2% of the time, against 34.5% for all pullbacks.

## Pullback or genuine reversal

How often price went on to a 30-pip reversal, after first coming back:

| Back from the extreme | 2024 | 2025 | Pure chance |
|---|---|---|---|
| 5 pips | 17.8% | 18.1% | 16.7% |
| 10 pips | 34.0% | 34.4% | 33.3% |
| 15 pips | 50.6% | 50.3% | 50.0% |
| 20 pips | 65.3% | 66.3% | 66.7% |

Sensitivity against cost, Directional Change on 2024:

| Threshold | Trades a day | False reversals | Net a day |
|---|---|---|---|
| 5 | 88.5 | 60% | -101.63 |
| 10 | 24.6 | 56% | -27.94 |
| 15 | 11.8 | 49% | -13.10 |
| 20 | 7.4 | 39% | -12.52 |
| 30 | 3.8 | 7% | -3.97 |
| 40 | 2.6 | 11% | -2.60 |

## Historical days: best setting of each mechanism (chosen on 2024)

| Mechanism | Setting, hours, start | 2024 | 2025 | 2025 trades a day | 2025 PF | 2025 max drawdown | 2025 captured |
|---|---|---|---|---|---|---|---|
| 1 Directional Change | 0.50 x daily ATR, 07:00-20:30, first signal | +1.21 | **-3.33** | 1.5 | 0.83 | 1,168 | 0.2% |
| 2 Williams | 1h rank-3 break, 07:00-17:00 | +1.68 | **-1.13** | 1.1 | 0.94 | 841 | 1.1% |
| 3 DC + Williams | 30 pips + 15m rank 1, first signal | +1.43 | **-1.91** | 2.9 | 0.94 | 1,217 | 2.6% |
| 4 ATR trail | 1h x8, first signal | +1.20 | **+1.39** | 0.2 | 1.37 | 283 | 0.4% |
| 5 Supertrend | 1h 10/6, 07:00-17:00 | +0.39 | **+0.66** | 1.1 | 1.03 | 800 | 0.1% |
| 6 Parabolic SAR | 1h 0.01, 07:00-17:00, first signal | -1.28 | **-0.88** | 0.9 | 0.93 | 635 | -0.6% |

- Pips a day, after spread. The ATR trail and Supertrend stayed positive in 2025, but neither is distinguishable from zero (95% ranges:
  -1.7 to +4.6 and -5.3 to +6.5), and the ATR trail trades about once a week.
- With the primary rules (00:00-20:30, direction already held at the start) **0 of 100 settings** made a profit in 2024 and 7 of 100 in 2025.
- Pips available averaged 159 a day in 2024 and 224 in 2025.

## Not repeated
K-bar swing breaks as stop-and-reverse (tested separately the same day by another session), pivots and zones as turning
points, exhaustion and DeMark counts, Fibonacci projections and break-even ladders: already tested in earlier reports.
