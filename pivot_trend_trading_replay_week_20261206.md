> **SUPERSEDED (13 Dec 2026).** The figures below are wrong: two replay defects (EMA pullback frozen hourly read; snapshot candles not production's). Corrected results and the broker reconciliation: `pivot_trend_replay_corrected_week_20261206.md`.

# Pivot rule and all-green/red proof: trading replay, week of 6–11 December 2026 (interim)

Owner brief of 12 December: replay the complete trading engine before deployment approval of 5677682. **This interim report covers only the first week replayed, 6–11 December** (Sun 21:00 – Fri 22:00 UTC). The scheduler is paused at 4 of 155 runs, and the results are kept so it can resume without repeating any run. **Nothing was deployed, no configuration was changed, and production was not touched or restarted.**

## Set-up

- **Configurations:**
  1. Production: 5f7365f with the live switch settings (`.env` unchanged since before the 10 Dec start).
  2. 5677682 with `ANALYSER_PIVOT_TREND` on.
  3. 5677682 with `ANALYSER_TREND_PROOF_ONE_WAY` on.
  4. 5677682 with both on, including the fresh 30-pip rule.

  Every other switch is identical to production.
- **Engine:** the complete trading engine with all strategies, trade management and safety rules, run offline in a sealed copy. It has no network access and uses paper orders, and the IG client fails on any call.
- **Market data:** identical for all four. The candle snapshot runs to the full Friday close, and the STP state is production's own journal for this week.
- **Costs:** identical for all four.
  - Every entry fills 0.3 pips worse than the candle price.
  - IG's 4-pip minimum stop distance applies.
  - The STP state is read 15 s after the candle start, as the live engine sees it.
  - Entries are at the start of the candle they were reached in (no ticks).
- **No future candles:** every read of the candle store is cut at the end of the candle being processed. The engine does reach past it: about 1 million 5-minute, 65,000 hourly and 1,000 daily and 4-hour candles were withheld per run. These include today's daily candle and hourly candles that had not yet finished. In production none of these exist yet, so the cut matches production. Earlier replays on this host ran without that cut.
- **Counting:**
  - A trade belongs to the UK date of its opening; a Sunday-evening opening counts for Monday.
  - Win means net pips > 0, loss < 0, break-even = 0.0.
  - Win rate is wins divided by trades.
  - Maximum drawdown is the largest fall of cumulative net pips from a previous peak, with trades in closing order.
  - No trade was left open at the end of the data.

## Checks

- **Production replay against production's live analyser record for this week:** 198 changes in each, and all 198 are identical in time, state, direction, trend type and reason.
- **Switches:**
  - Each run recorded the expected values.
  - Change reasons naming the pivot rule appear only with the pivot switch on: 52 in config 2 and 51 in config 4.
  - Reasons naming the all-green/red proof appear only with that switch on: 9 in config 3 and 3 in config 4.
- **Trade states:** every trade's analyser state at entry (47, 62, 52 and 67 trades) equals that run's own analyser state on the candle the idea came from.
- **Not yet run:** the check of 5677682 with both switches off against production. It is scheduled on 3 sample weeks in the remaining runs. The analyser-only check of the same thing (198 of 198 identical) is in `pivot_trend_build_replay_20261211.md`.

## Caveat

This is one week, 5 trading days. A replay is not the live demo: fills, ticks and IG's handling differ.

## 1. Whole week (6–11 Dec)

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 47 | 18 | 26 | 3 | 38.3% | 252.9 | -283.8 | -30.9 | -6.2 | 145.4 | — |
| 2 Pivot rule only | 62 | 22 | 36 | 4 | 35.5% | 310.9 | -405.2 | -94.3 | -18.9 | 216.0 | -63.4 |
| 3 All-green/red proof only | 52 | 21 | 27 | 4 | 40.4% | 292.9 | -298.8 | -5.9 | -1.2 | 130.4 | +25.0 |
| 4 Both (incl. fresh 30 pips) | 67 | 25 | 37 | 5 | 37.3% | 350.8 | -420.2 | -69.4 | -13.9 | 186.1 | -38.5 |

## 4. 10 and 11 December

### 2026-12-10

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 7 | 1 | 5 | 1 | 14.3% | 65.2 | -72.4 | -7.2 | -7.2 | 66.4 | — |
| 2 Pivot rule only | 10 | 2 | 7 | 1 | 20.0% | 75.2 | -92.8 | -17.6 | -17.6 | 76.8 | -10.4 |
| 3 All-green/red proof only | 8 | 2 | 5 | 1 | 25.0% | 75.2 | -72.4 | +2.8 | +2.8 | 56.4 | +10.0 |
| 4 Both (incl. fresh 30 pips) | 10 | 2 | 7 | 1 | 20.0% | 75.2 | -92.8 | -17.6 | -17.6 | 76.8 | -10.4 |

### 2026-12-11

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 4 | 2 | 2 | 0 | 50.0% | 51.3 | -17.3 | +34.0 | +34.0 | 17.3 | — |
| 2 Pivot rule only | 8 | 2 | 5 | 1 | 25.0% | 60.0 | -51.8 | +8.2 | +8.2 | 26.8 | -25.8 |
| 3 All-green/red proof only | 5 | 3 | 2 | 0 | 60.0% | 61.3 | -17.3 | +44.0 | +44.0 | 17.3 | +10.0 |
| 4 Both (incl. fresh 30 pips) | 10 | 3 | 6 | 1 | 30.0% | 70.0 | -66.8 | +3.2 | +3.2 | 41.8 | -30.8 |

### 10 and 11 December together

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 11 | 3 | 7 | 1 | 27.3% | 116.5 | -89.7 | +26.8 | +13.4 | 66.4 | — |
| 2 Pivot rule only | 18 | 4 | 12 | 2 | 22.2% | 135.2 | -144.6 | -9.4 | -4.7 | 76.8 | -36.2 |
| 3 All-green/red proof only | 13 | 5 | 7 | 1 | 38.5% | 136.5 | -89.7 | +46.8 | +23.4 | 56.4 | +20.0 |
| 4 Both (incl. fresh 30 pips) | 20 | 5 | 13 | 2 | 25.0% | 145.2 | -159.6 | -14.4 | -7.2 | 76.8 | -41.2 |

## 3. By strategy (whole period)

### Bollinger bounce 5m

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 7 | 3 | 3 | 1 | 42.9% | 21.8 | -21.6 | +0.2 | +0.0 | 15.6 | — |
| 2 Pivot rule only | 10 | 3 | 5 | 2 | 30.0% | 25.9 | -34.6 | -8.7 | -1.7 | 24.5 | -8.9 |
| 3 All-green/red proof only | 9 | 3 | 4 | 2 | 33.3% | 21.8 | -33.6 | -11.8 | -2.4 | 26.6 | -12.0 |
| 4 Both (incl. fresh 30 pips) | 12 | 3 | 6 | 3 | 25.0% | 25.9 | -46.6 | -20.7 | -4.1 | 36.5 | -20.9 |

### STP structural

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | — |
| 2 Pivot rule only | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |
| 3 All-green/red proof only | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |

### breakout

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 10 | 2 | 8 | 0 | 20.0% | 51.3 | -96.0 | -44.7 | -8.9 | 96.0 | — |
| 2 Pivot rule only | 8 | 1 | 7 | 0 | 12.5% | 50.0 | -84.0 | -34.0 | -6.8 | 84.0 | +10.7 |
| 3 All-green/red proof only | 9 | 2 | 7 | 0 | 22.2% | 51.3 | -84.0 | -32.7 | -6.5 | 84.0 | +12.0 |
| 4 Both (incl. fresh 30 pips) | 7 | 1 | 6 | 0 | 14.3% | 50.0 | -72.0 | -22.0 | -4.4 | 72.0 | +22.7 |

### level reversal

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -59.3 | -39.3 | -7.9 | 47.8 | — |
| 2 Pivot rule only | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -59.3 | -39.3 | -7.9 | 47.8 | +0.0 |
| 3 All-green/red proof only | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -59.3 | -39.3 | -7.9 | 47.8 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -59.3 | -39.3 | -7.9 | 47.8 | +0.0 |

### range trade

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 10 | 6 | 3 | 1 | 60.0% | 48.6 | -17.4 | +31.2 | +6.2 | 17.4 | — |
| 2 Pivot rule only | 10 | 6 | 3 | 1 | 60.0% | 48.6 | -17.4 | +31.2 | +6.2 | 17.4 | +0.0 |
| 3 All-green/red proof only | 10 | 6 | 3 | 1 | 60.0% | 48.6 | -17.4 | +31.2 | +6.2 | 17.4 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 10 | 6 | 3 | 1 | 60.0% | 48.6 | -17.4 | +31.2 | +6.2 | 17.4 | +0.0 |

### slow grind

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 3 | 1 | 2 | 0 | 33.3% | 65.2 | -19.4 | +45.8 | +9.2 | 15.0 | — |
| 2 Pivot rule only | 17 | 6 | 11 | 0 | 35.3% | 120.4 | -139.8 | -19.4 | -3.9 | 93.3 | -65.2 |
| 3 All-green/red proof only | 7 | 4 | 3 | 0 | 57.1% | 105.2 | -34.4 | +70.8 | +14.2 | 30.0 | +25.0 |
| 4 Both (incl. fresh 30 pips) | 21 | 9 | 12 | 0 | 42.9% | 160.3 | -154.8 | +5.5 | +1.1 | 78.5 | -40.3 |

## 2. By trading day (net pips; in brackets trades: wins W, losses L, break-evens BE)

| Day | 1 Production (5f7365f) | 2 Pivot rule only | 3 All-green/red proof only | 4 Both (incl. fresh 30 pips) | 2 vs 1 | 3 vs 1 | 4 vs 1 |
|---|---|---|---|---|---|---|---|
| 2026-12-07 | -12.7 (14: 7W 5L 2BE) | +28.8 (14: 8W 4L 2BE) | -12.7 (14: 7W 5L 2BE) | +28.8 (14: 8W 4L 2BE) | **+41.5** | 0.0 | **+41.5** |
| 2026-12-08 | -43.0 (16: 5W 11L 0BE) | -116.8 (21: 5W 16L 0BE) | -58.0 (17: 5W 12L 0BE) | -116.8 (21: 5W 16L 0BE) | **-73.8** | **-15.0** | **-73.8** |
| 2026-12-09 | -2.0 (6: 3W 3L 0BE) | +3.1 (9: 5W 4L 0BE) | +18.0 (8: 4W 3L 1BE) | +33.0 (12: 7W 4L 1BE) | **+5.1** | **+20.0** | **+35.0** |
| 2026-12-10 | -7.2 (7: 1W 5L 1BE) | -17.6 (10: 2W 7L 1BE) | +2.8 (8: 2W 5L 1BE) | -17.6 (10: 2W 7L 1BE) | **-10.4** | **+10.0** | **-10.4** |
| 2026-12-11 | +34.0 (4: 2W 2L 0BE) | +8.2 (8: 2W 5L 1BE) | +44.0 (5: 3W 2L 0BE) | +3.2 (10: 3W 6L 1BE) | **-25.8** | **+10.0** | **-30.8** |

## 2b. By day and strategy (net pips; in brackets trades: wins W, losses L, break-evens BE)

| Day | Strategy | 1 Production (5f7365f) | 2 Pivot rule only | 3 All-green/red proof only | 4 Both (incl. fresh 30 pips) |
|---|---|---|---|---|---|
| 2026-12-07 | Bollinger bounce 5m | +14.8 (3: 2W 0L 1BE) | +15.8 (3: 2W 0L 1BE) | +14.8 (3: 2W 0L 1BE) | +15.8 (3: 2W 0L 1BE) |
| 2026-12-07 | STP structural | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) |
| 2026-12-07 | breakout | -36.0 (3: 0W 3L 0BE) | -12.0 (1: 0W 1L 0BE) | -36.0 (3: 0W 3L 0BE) | -12.0 (1: 0W 1L 0BE) |
| 2026-12-07 | range trade | +17.5 (4: 3W 0L 1BE) | +17.5 (4: 3W 0L 1BE) | +17.5 (4: 3W 0L 1BE) | +17.5 (4: 3W 0L 1BE) |
| 2026-12-07 | slow grind | — | +16.5 (2: 1W 1L 0BE) | — | +16.5 (2: 1W 1L 0BE) |
| 2026-12-08 | Bollinger bounce 5m | -8.6 (3: 1W 2L 0BE) | -15.6 (2: 0W 2L 0BE) | -8.6 (3: 1W 2L 0BE) | -15.6 (2: 0W 2L 0BE) |
| 2026-12-08 | STP structural | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) |
| 2026-12-08 | breakout | -24.0 (2: 0W 2L 0BE) | -36.0 (3: 0W 3L 0BE) | -24.0 (2: 0W 2L 0BE) | -36.0 (3: 0W 3L 0BE) |
| 2026-12-08 | level reversal | -11.5 (1: 0W 1L 0BE) | -11.5 (1: 0W 1L 0BE) | -11.5 (1: 0W 1L 0BE) | -11.5 (1: 0W 1L 0BE) |
| 2026-12-08 | range trade | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) |
| 2026-12-08 | slow grind | -15.0 (1: 0W 1L 0BE) | -69.8 (6: 1W 5L 0BE) | -30.0 (2: 0W 2L 0BE) | -69.8 (6: 1W 5L 0BE) |
| 2026-12-09 | Bollinger bounce 5m | — | +10.1 (1: 1W 0L 0BE) | -12.0 (2: 0W 1L 1BE) | -1.9 (3: 1W 1L 1BE) |
| 2026-12-09 | STP structural | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) |
| 2026-12-09 | breakout | -12.0 (1: 0W 1L 0BE) | -12.0 (1: 0W 1L 0BE) | — | — |
| 2026-12-09 | level reversal | -1.1 (2: 1W 1L 0BE) | -1.1 (2: 1W 1L 0BE) | -1.1 (2: 1W 1L 0BE) | -1.1 (2: 1W 1L 0BE) |
| 2026-12-09 | slow grind | — | -5.0 (2: 1W 1L 0BE) | +20.0 (1: 1W 0L 0BE) | +24.9 (4: 3W 1L 0BE) |
| 2026-12-10 | Bollinger bounce 5m | -6.0 (1: 0W 1L 0BE) | -11.4 (2: 0W 2L 0BE) | -6.0 (1: 0W 1L 0BE) | -11.4 (2: 0W 2L 0BE) |
| 2026-12-10 | STP structural | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) |
| 2026-12-10 | breakout | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) |
| 2026-12-10 | level reversal | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) |
| 2026-12-10 | slow grind | +65.2 (1: 1W 0L 0BE) | +60.2 (3: 2W 1L 0BE) | +75.2 (2: 2W 0L 0BE) | +60.2 (3: 2W 1L 0BE) |
| 2026-12-11 | Bollinger bounce 5m | — | -7.6 (2: 0W 1L 1BE) | — | -7.6 (2: 0W 1L 1BE) |
| 2026-12-11 | STP structural | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) |
| 2026-12-11 | breakout | +51.3 (2: 2W 0L 0BE) | +50.0 (1: 1W 0L 0BE) | +51.3 (2: 2W 0L 0BE) | +50.0 (1: 1W 0L 0BE) |
| 2026-12-11 | slow grind | -4.4 (1: 0W 1L 0BE) | -21.3 (4: 1W 3L 0BE) | +5.6 (2: 1W 1L 0BE) | -26.3 (6: 2W 4L 0BE) |

## 5. Trades gained and lost against production

A trade is the same trade when strategy, direction and opening time match. Changed = same trade, different result.

### 2 Pivot rule only

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 3 | +16.7 |
| Production losers avoided | 4 | -43.4 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 7 | +74.7 |
| Additional losers | 14 | -164.8 |
| Additional break-evens | 1 | 0.0 |
| Same trade, different result | 0 | +0.0 |

### 3 All-green/red proof only

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 0 | +0.0 |
| Production losers avoided | 1 | -12.0 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 3 | +40.0 |
| Additional losers | 2 | -27.0 |
| Additional break-evens | 1 | 0.0 |
| Same trade, different result | 0 | +0.0 |

### 4 Both (incl. fresh 30 pips)

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 3 | +16.7 |
| Production losers avoided | 5 | -55.4 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 10 | +114.6 |
| Additional losers | 16 | -191.8 |
| Additional break-evens | 2 | 0.0 |
| Same trade, different result | 0 | +0.0 |

### Every trade that differs

| Configuration | Kind | Opened (UTC) | Strategy | Direction | Analyser state at entry | Pips |
|---|---|---|---|---|---|---|
| 2 Pivot rule only | prevented winner | 2026-12-07T11:55 | Bollinger bounce 5m | sell | emerging trend down | +8.4 |
| 2 Pivot rule only | prevented winner | 2026-12-08T11:30 | Bollinger bounce 5m | sell | emerging trend up | +7.0 |
| 2 Pivot rule only | prevented winner | 2026-12-11T19:00 | breakout | buy | emerging trend up | +1.3 |
| 2 Pivot rule only | avoided loser | 2026-12-07T11:20 | breakout | buy | emerging trend up | -12.0 |
| 2 Pivot rule only | avoided loser | 2026-12-07T17:10 | breakout | buy | emerging trend up | -12.0 |
| 2 Pivot rule only | avoided loser | 2026-12-08T12:30 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | avoided loser | 2026-12-11T17:15 | slow grind | sell | trend down | -4.4 |
| 2 Pivot rule only | additional winner | 2026-12-07T01:00 | slow grind | buy | trend up | +20.0 |
| 2 Pivot rule only | additional winner | 2026-12-07T11:35 | Bollinger bounce 5m | sell | trend up | +9.4 |
| 2 Pivot rule only | additional winner | 2026-12-08T17:15 | slow grind | buy | trend up | +5.2 |
| 2 Pivot rule only | additional winner | 2026-12-09T07:05 | Bollinger bounce 5m | buy | trend down | +10.1 |
| 2 Pivot rule only | additional winner | 2026-12-09T12:20 | slow grind | buy | trend up | +10.0 |
| 2 Pivot rule only | additional winner | 2026-12-10T13:50 | slow grind | sell | trend down | +10.0 |
| 2 Pivot rule only | additional winner | 2026-12-11T14:25 | slow grind | sell | trend down | +10.0 |
| 2 Pivot rule only | additional loser | 2026-12-07T16:05 | slow grind | buy | trend up | -3.5 |
| 2 Pivot rule only | additional loser | 2026-12-08T00:20 | slow grind | buy | trend up | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-08T05:10 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-08T09:10 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-08T10:55 | slow grind | buy | trend up | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-08T11:55 | breakout | sell | emerging trend down | -12.0 |
| 2 Pivot rule only | additional loser | 2026-12-08T12:15 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-09T13:45 | slow grind | buy | trend up | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-10T06:15 | Bollinger bounce 5m | sell | trend up | -5.4 |
| 2 Pivot rule only | additional loser | 2026-12-10T10:00 | slow grind | buy | trend up | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-11T04:25 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-11T10:20 | Bollinger bounce 5m | sell | trend up | -7.6 |
| 2 Pivot rule only | additional loser | 2026-12-11T15:15 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | additional loser | 2026-12-11T16:45 | slow grind | sell | trend down | -1.3 |
| 2 Pivot rule only | additional break-even | 2026-12-11T10:45 | Bollinger bounce 5m | sell | trend up | +0.0 |
| 3 All-green/red proof only | avoided loser | 2026-12-09T19:05 | breakout | sell | emerging trend down | -12.0 |
| 3 All-green/red proof only | additional winner | 2026-12-09T19:00 | slow grind | sell | trend down | +20.0 |
| 3 All-green/red proof only | additional winner | 2026-12-10T13:50 | slow grind | sell | trend down | +10.0 |
| 3 All-green/red proof only | additional winner | 2026-12-11T08:20 | slow grind | buy | trend up | +10.0 |
| 3 All-green/red proof only | additional loser | 2026-12-08T05:10 | slow grind | sell | trend down | -15.0 |
| 3 All-green/red proof only | additional loser | 2026-12-09T18:55 | Bollinger bounce 5m | buy | trend down | -12.0 |
| 3 All-green/red proof only | additional break-even | 2026-12-09T19:30 | Bollinger bounce 5m | buy | possible reversal up | +0.0 |
| 4 Both (incl. fresh 30 pips) | prevented winner | 2026-12-07T11:55 | Bollinger bounce 5m | sell | emerging trend down | +8.4 |
| 4 Both (incl. fresh 30 pips) | prevented winner | 2026-12-08T11:30 | Bollinger bounce 5m | sell | emerging trend up | +7.0 |
| 4 Both (incl. fresh 30 pips) | prevented winner | 2026-12-11T19:00 | breakout | buy | emerging trend up | +1.3 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-07T11:20 | breakout | buy | emerging trend up | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-07T17:10 | breakout | buy | emerging trend up | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-08T12:30 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-09T19:05 | breakout | sell | emerging trend down | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-11T17:15 | slow grind | sell | trend down | -4.4 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-07T01:00 | slow grind | buy | trend up | +20.0 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-07T11:35 | Bollinger bounce 5m | sell | trend up | +9.4 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-08T17:15 | slow grind | buy | trend up | +5.2 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-09T07:05 | Bollinger bounce 5m | buy | trend down | +10.1 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-09T12:20 | slow grind | buy | trend up | +10.0 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-09T19:00 | slow grind | sell | trend down | +20.0 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-09T19:50 | slow grind | buy | trend up | +9.9 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-10T13:50 | slow grind | sell | trend down | +10.0 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-11T08:20 | slow grind | buy | trend up | +10.0 |
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-11T14:25 | slow grind | sell | trend down | +10.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-07T16:05 | slow grind | buy | trend up | -3.5 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T00:20 | slow grind | buy | trend up | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T05:10 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T09:10 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T10:55 | slow grind | buy | trend up | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T11:55 | breakout | sell | emerging trend down | -12.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-08T12:15 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-09T13:45 | slow grind | buy | trend up | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-09T18:55 | Bollinger bounce 5m | buy | trend down | -12.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-10T06:15 | Bollinger bounce 5m | sell | trend up | -5.4 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-10T10:00 | slow grind | buy | trend up | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-11T04:25 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-11T09:20 | slow grind | buy | trend up | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-11T10:20 | Bollinger bounce 5m | sell | trend up | -7.6 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-11T15:15 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-11T16:45 | slow grind | sell | trend down | -1.3 |
| 4 Both (incl. fresh 30 pips) | additional break-even | 2026-12-09T19:30 | Bollinger bounce 5m | buy | possible reversal up | +0.0 |
| 4 Both (incl. fresh 30 pips) | additional break-even | 2026-12-11T10:45 | Bollinger bounce 5m | sell | trend up | +0.0 |

## Why one week takes so long, and how to speed it up (findings only; nothing changed)

**Measurements:**
- One configuration-week took 78–90 minutes of wall-clock time and about 35–40 minutes of processor time. It shared the two cores with another session's three replays.
- A profile of a 12-hour production replay (6 Dec 21:00 – 7 Dec 09:00, 138 candles) took 355 s of processor time, 2.6 s per candle. A week has 1,440 candles, and the per-candle cost rises during the week.

| Where the time goes (12-hour profile) | Processor time | Share | Engine or harness |
|---|---|---|---|
| Market context: hourly re-plans (`analyser/context.py` `higher_layers`: planner zones and test counts, snapshot, day directions) | 198 s | 56% | engine; computed again by each configuration |
| … of which the news calendar (`news/calendar.py` `big_news_windows`, `time_directions`) | 67–70 s | 20% | harness data: the replay calendar holds **99,452 events (Nov 2023 – Dec 2026)**; production's own file holds 4,810. Every call reads and scans the whole file. |
| Analyser features recomputed over the whole week at every candle (`analyser/market_state.py` `advance` → `features.compute(warm + week)`) | 107 s | 30%, rising through the week (0.32 s per call after 100 candles, 0.79 s after 1,400) | engine |
| STP state rebuilt from the journal from scratch at every candle (`stp_journal.state_at`) | 38 s | 11% | harness |
| Writing records (JSON) | 17 s | 5% | engine |

(The shares overlap, because the calendar sits inside the hourly re-plans and trade management.)

**Options that do not change trading behaviour.** Each one would first be proved on this week: the decisions journal and the trades must be identical to the runs already done, or the option is dropped.

1. **Give each week a calendar trimmed to the days around it** (harness data only). The calendar code groups releases by their own day, so the answers for any time in the week are the same. That is about 20% less per run.
2. **Build the STP state step by step instead of from scratch every candle** (harness only). The state must be checked identical at every candle. That is about 10% less per run.
3. **Compute the hourly re-plans once per week and reuse them for all four configurations.** They come from candles, levels, the calendar and STP's calculations, not from the 5-minute analyser. `analyser/context.py` is the same in 5f7365f and 5677682. They would first be checked identical across the four configurations on this week. That is about 35–40% less for each of the three configurations that reuse them. This is a cache in the harness, not a change to the engine's code.
4. **Not recommended:**
   - Computing the analyser features once for the whole week would remove most of the 30%. A test shows the results are identical, because each candle's features depend only on earlier candles. But it calculates with later candles, which conflicts with the "no future candle" requirement.
   - Making the engine's feature calculation incremental would be an engine code change.

**Estimate:**
- Remaining runs: 151, about 95 processor-hours at today's speed, or about 48 hours on both cores once the other session's replays are finished.
- With options 1–3, roughly half of that: about 48 processor-hours, about 24 hours on both cores.
- That would fit one weekend window (Fri 22:00 – Sun 20:30 UTC). Running with one capped slot during market hours would also be possible, as the scheduler allows.

## Appendix: analyser and look-ahead checks (verify.py output)

Runs checked: BASE 1, PIVOT 1, ONEWAY 1, BOTH 1, OFF 0

| Config | Analyser changes | Reasons naming the pivot rule | Reasons naming the one-way proof |
|---|---|---|---|
| BASE | 198 | 0 | 0 |
| PIVOT | 230 | 52 | 0 |
| ONEWAY | 210 | 0 | 9 |
| BOTH | 234 | 51 | 3 |
| OFF | 0 | 0 | 0 |

Trades whose analyser state at entry was checked against the run's own analyser on the idea's candle: BASE 47, PIVOT 62, ONEWAY 52, BOTH 67, OFF 0

Future candles withheld by the store guard (reads that reached past the candle being processed): BASE 1d: 867, BASE 1h: 65201, BASE 4h: 995, BASE 5m: 977507, BOTH 1d: 1046, BOTH 1h: 65539, BOTH 4h: 995, BOTH 5m: 999212, ONEWAY 1d: 887, ONEWAY 1h: 65308, ONEWAY 4h: 995, ONEWAY 5m: 982210, PIVOT 1d: 1035, PIVOT 1h: 65517, PIVOT 4h: 995, PIVOT 5m: 997703

### 5677682 with both switches off against production 5f7365f


### Production BASE week 2026-12-06 against production's live analyser journal

- replay 198 changes, live 198, identical (time, state, direction, trend type, reason) 198

### Problems found

none

Harness: `/home/autobot/research/pivot_trend_replay_20261212` (local git 8d08819 + later commits). Results are in `out/<config>/2026-12-06.json`, with the engine's decisions in `.decisions.jsonl.gz`. The job list is `jobs_all.json`, and the scheduler skips any run whose result exists.
