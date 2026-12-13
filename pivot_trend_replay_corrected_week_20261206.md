# Replay discrepancy investigation and corrected trading replay, week 6–11 December 2026 (13 December 2026)

This report replaces the interim week report (e09bd83, `pivot_trend_trading_replay_week_20261206.md`). Its figures were wrong because of two replay defects, both found, corrected and proven below. Nothing in production was changed, deployed or restarted. All times are UTC (UK time in December).

## Summary

- **Two replay defects, both corrected in the harness only (no engine or production code changed):**
  1. **EMA pullback made no trades (my defect, introduced 12 Dec).** The harness starts the engine in its replay mode (`replay_end=`). In that mode the strategy runner reads the EMA pullback's hourly candles **once**, at the week's open, up to the week's close (`strategies/replay.py:141`); production reads them again at every candle (`strategies/replay.py:254`). My new future-candle guard cut that single read at Sunday 21:00, so all week the EMA pullback saw no hourly candle after the open and never had a qualified hourly trend. Fix: the harness uses production's per-candle read (`eng.runner.hourly_end = None`).
  2. **The replay's candles were not production's candles.** The snapshot builder took 5-minute, hourly and daily candles dated before 25 Oct 2026 from the research archive (vendor prices) even where production has its own IG candles, and daily candles back to 1 Jan 2024, while production's daily store starts on 7 Nov 2024. The planner's 156-week "historical daily swings" then included swings production never had (e.g. a daily swing high 12893.4 from 8 Mar 2024), so its barrier zones differed. On 11 Dec evening the replay's range bottom was 12893.4–12901.8 against production's 12897.3–12907.1, and four live trades were refused in the replay. Fix: a new snapshot, `snap_prod`: production's own file for every timeframe and day where production has one (copied verbatim), the archive only where production has none, and no daily candle before production's first. With it the replay's zones at 11 Dec 19:00 are exactly production's (Major 12897.3–12907.1 and Major 12917.3–12918.1), and all 8 live trades of 11 Dec match.
- **Corrected production replay, 6–11 Dec: 65 trades, +114.6 pips** (the interim report had 47 trades, −30.9).
- **Broker against replay:**
  - From 10 Dec 10:29, when production started running the replay's build (5f7365f), the replay matches 13 of the 20 live trades within 1 pip and has no additional trade.
  - The other 7 are all on the 10 Dec afternoon. Each has an established cause: 3 come from a **live engine behaviour** (below), 2 from the order of prices inside a candle that candles cannot show, and 2 are knock-on effects of those.
  - Before 10 Dec 10:29 production ran 8 different builds and was stopped for 2½ hours on 9 Dec. Every divergence there is traced to those build differences, the stop, or a 0.3-pip fill difference.
  - **No unexplained divergence remains.**
- **Live engine finding (not a replay defect; not changed; for the owner).**
  - Production runs the trade manager on every tick, and then again on each finished 5-minute candle with that candle's full high and low (`trading/engine.py:328`).
  - When ticks arm the profit lock (15 up) during a candle, the finished-candle check then reads that candle's earlier extreme as a "return to 10 up". The trade is closed at the market 2–5 seconds after the candle ends, well above the lock level.
  - The written rule is "15 up in an earlier bar" (`trade_manager/manager.py:14`).
  - This week it closed: 10 Dec 13:36 EMA pullback at +23.4 (its best, 14:05:03); 14:30 slow grind at +22.1 (14:40:03); 14:32 EMA pullback at +19.0 (14:40:03). It also happened on 3 Dec (slow grind +14.6 at 09:05:02).
  - The replay follows the written rule and held these trades (13:36 to the 20:30 close: +94.1).
- **Future candles:**
  - Every earlier full-engine harness on this host could read candles after the one being processed: the rest of the day's 5-minute and hourly files, and the unfinished daily candle.
  - None was used. The earlier harnesses' mode, run on this week, is identical to the guarded run in all 60 trades and all 2,232 decision lines.
  - Every call site that reached past the current candle either filters to finished candles or reads only the current day's opening price.
- **5677682 with both switches off is identical to production 5f7365f:** 65 trades, all 2,254 decision lines, and every analyser state.
- **Speed-ups 1–3 are built and proven identical.**
  - Each fast run equals its slow reference exactly: BASE 65/65 trades and 2,254/2,254 decision lines; BOTH 87/87 and 2,445/2,445.
  - Run time falls by 45% for the run that fills the shared cache and by 64% for runs that use it.
- **The historical comparison has resumed** (15:08 UTC, 150 runs left), on the corrected snapshot with the proven speed-ups. It reuses only the corrected 6 Dec week.

## 1. Corrected trading results, 6–11 December (corrected snapshot, all four configurations)

STP state from production's own planner journal. Entry slippage 0.3 pips, IG minimum stop distance 4.0. The relative effect of the two analyser switches is almost unchanged from the interim report (pivot −58.6 vs production, proof only +25.0, both −33.7); the EMA pullback is hardly affected by either switch (−3.6 with the pivot rule).

Weeks: 1 (2026-12-06 to 2026-12-06), trading days: 5 (2026-12-07 to 2026-12-11)

### 1. Whole period

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 65 | 25 | 37 | 3 | 38.5% | 466.7 | -352.1 | +114.6 | +22.9 | 203.1 | — |
| 2 Pivot rule only | 82 | 31 | 47 | 4 | 37.8% | 534.6 | -478.6 | +56.0 | +11.2 | 271.1 | -58.6 |
| 3 All-green/red proof only | 70 | 28 | 38 | 4 | 40.0% | 506.7 | -367.1 | +139.6 | +27.9 | 188.1 | +25.0 |
| 4 Both (incl. fresh 30 pips) | 87 | 34 | 48 | 5 | 39.1% | 574.5 | -493.6 | +80.9 | +16.2 | 241.2 | -33.7 |

### 4. 10 and 11 December

#### 2026-12-10

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 13 | 5 | 7 | 1 | 38.5% | 276.9 | -86.4 | +190.5 | +190.5 | 70.4 | — |
| 2 Pivot rule only | 16 | 6 | 9 | 1 | 37.5% | 286.9 | -106.8 | +180.1 | +180.1 | 80.8 | -10.4 |
| 3 All-green/red proof only | 14 | 6 | 7 | 1 | 42.9% | 286.9 | -86.4 | +200.5 | +200.5 | 60.4 | +10.0 |
| 4 Both (incl. fresh 30 pips) | 16 | 6 | 9 | 1 | 37.5% | 286.9 | -106.8 | +180.1 | +180.1 | 80.8 | -10.4 |

#### 2026-12-11

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 8 | 4 | 4 | 0 | 50.0% | 53.4 | -19.2 | +34.2 | +34.2 | 19.2 | — |
| 2 Pivot rule only | 12 | 5 | 6 | 1 | 41.7% | 63.6 | -55.2 | +8.4 | +8.4 | 28.7 | -25.8 |
| 3 All-green/red proof only | 9 | 5 | 4 | 0 | 55.6% | 63.4 | -19.2 | +44.2 | +44.2 | 19.2 | +10.0 |
| 4 Both (incl. fresh 30 pips) | 14 | 6 | 7 | 1 | 42.9% | 73.6 | -70.2 | +3.4 | +3.4 | 43.7 | -30.8 |

#### 10 and 11 December together

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 21 | 9 | 11 | 1 | 42.9% | 330.3 | -105.6 | +224.7 | +112.4 | 70.4 | — |
| 2 Pivot rule only | 28 | 11 | 15 | 2 | 39.3% | 350.5 | -162.0 | +188.5 | +94.2 | 80.8 | -36.2 |
| 3 All-green/red proof only | 23 | 11 | 11 | 1 | 47.8% | 350.3 | -105.6 | +244.7 | +122.4 | 60.4 | +20.0 |
| 4 Both (incl. fresh 30 pips) | 30 | 12 | 16 | 2 | 40.0% | 360.5 | -177.0 | +183.5 | +91.8 | 80.8 | -41.2 |

### 3. By strategy (whole period)

#### Bollinger bounce 5m

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 9 | 3 | 5 | 1 | 33.3% | 8.1 | -36.5 | -28.4 | -5.7 | 29.5 | — |
| 2 Pivot rule only | 13 | 4 | 7 | 2 | 30.8% | 20.6 | -49.5 | -28.9 | -5.8 | 39.4 | -0.5 |
| 3 All-green/red proof only | 11 | 3 | 6 | 2 | 27.3% | 8.1 | -48.5 | -40.4 | -8.1 | 41.5 | -12.0 |
| 4 Both (incl. fresh 30 pips) | 15 | 4 | 8 | 3 | 26.7% | 20.6 | -61.5 | -40.9 | -8.2 | 51.4 | -12.5 |

#### EMA pullback

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 13 | 6 | 7 | 0 | 46.2% | 225.8 | -63.3 | +162.5 | +32.5 | 61.3 | — |
| 2 Pivot rule only | 14 | 6 | 8 | 0 | 42.9% | 225.8 | -66.9 | +158.9 | +31.8 | 64.9 | -3.6 |
| 3 All-green/red proof only | 13 | 6 | 7 | 0 | 46.2% | 225.8 | -63.3 | +162.5 | +32.5 | 61.3 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 14 | 6 | 8 | 0 | 42.9% | 225.8 | -66.9 | +158.9 | +31.8 | 64.9 | -3.6 |

#### STP structural

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | — |
| 2 Pivot rule only | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |
| 3 All-green/red proof only | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 13 | 5 | 7 | 1 | 38.5% | 46.0 | -70.1 | -24.1 | -4.8 | 40.6 | +0.0 |

#### breakout

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 10 | 2 | 8 | 0 | 20.0% | 51.3 | -96.0 | -44.7 | -8.9 | 96.0 | — |
| 2 Pivot rule only | 8 | 1 | 7 | 0 | 12.5% | 50.0 | -84.0 | -34.0 | -6.8 | 84.0 | +10.7 |
| 3 All-green/red proof only | 9 | 2 | 7 | 0 | 22.2% | 51.3 | -84.0 | -32.7 | -6.5 | 84.0 | +12.0 |
| 4 Both (incl. fresh 30 pips) | 7 | 1 | 6 | 0 | 14.3% | 50.0 | -72.0 | -22.0 | -4.4 | 72.0 | +22.7 |

#### level reversal

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -49.1 | -29.1 | -5.8 | 49.1 | — |
| 2 Pivot rule only | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -49.1 | -29.1 | -5.8 | 49.1 | +0.0 |
| 3 All-green/red proof only | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -49.1 | -29.1 | -5.8 | 49.1 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 4 | 1 | 3 | 0 | 25.0% | 20.0 | -49.1 | -29.1 | -5.8 | 49.1 | +0.0 |

#### range trade

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 13 | 7 | 5 | 1 | 53.8% | 50.3 | -20.5 | +29.8 | +6.0 | 17.4 | — |
| 2 Pivot rule only | 13 | 7 | 5 | 1 | 53.8% | 50.3 | -20.5 | +29.8 | +6.0 | 17.4 | +0.0 |
| 3 All-green/red proof only | 13 | 7 | 5 | 1 | 53.8% | 50.3 | -20.5 | +29.8 | +6.0 | 17.4 | +0.0 |
| 4 Both (incl. fresh 30 pips) | 13 | 7 | 5 | 1 | 53.8% | 50.3 | -20.5 | +29.8 | +6.0 | 17.4 | +0.0 |

#### slow grind

| Configuration | Trades | Wins | Losses | Break-evens | Win rate | Gross win pips | Gross loss pips | Net pips | Avg daily net | Max drawdown | Net vs production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Production (5f7365f) | 3 | 1 | 2 | 0 | 33.3% | 65.2 | -16.6 | +48.6 | +9.7 | 15.0 | — |
| 2 Pivot rule only | 17 | 7 | 10 | 0 | 41.2% | 121.9 | -138.5 | -16.6 | -3.3 | 93.3 | -65.2 |
| 3 All-green/red proof only | 7 | 4 | 3 | 0 | 57.1% | 105.2 | -31.6 | +73.6 | +14.7 | 30.0 | +25.0 |
| 4 Both (incl. fresh 30 pips) | 21 | 10 | 11 | 0 | 47.6% | 161.8 | -153.5 | +8.3 | +1.7 | 78.5 | -40.3 |

### 2. By trading day (net pips; in brackets trades: wins W, losses L, break-evens BE)

| Day | 1 Production (5f7365f) | 2 Pivot rule only | 3 All-green/red proof only | 4 Both (incl. fresh 30 pips) | 2 vs 1 | 3 vs 1 | 4 vs 1 |
|---|---|---|---|---|---|---|---|
| 2026-12-07 | -14.0 (16: 8W 6L 2BE) | +32.3 (18: 10W 6L 2BE) | -14.0 (16: 8W 6L 2BE) | +32.3 (18: 10W 6L 2BE) | **+46.3** | 0.0 | **+46.3** |
| 2026-12-08 | -32.8 (16: 5W 11L 0BE) | -106.6 (21: 5W 16L 0BE) | -47.8 (17: 5W 12L 0BE) | -106.6 (21: 5W 16L 0BE) | **-73.8** | **-15.0** | **-73.8** |
| 2026-12-09 | -63.3 (12: 3W 9L 0BE) | -58.2 (15: 5W 10L 0BE) | -43.3 (14: 4W 9L 1BE) | -28.3 (18: 7W 10L 1BE) | **+5.1** | **+20.0** | **+35.0** |
| 2026-12-10 | +190.5 (13: 5W 7L 1BE) | +180.1 (16: 6W 9L 1BE) | +200.5 (14: 6W 7L 1BE) | +180.1 (16: 6W 9L 1BE) | **-10.4** | **+10.0** | **-10.4** |
| 2026-12-11 | +34.2 (8: 4W 4L 0BE) | +8.4 (12: 5W 6L 1BE) | +44.2 (9: 5W 4L 0BE) | +3.4 (14: 6W 7L 1BE) | **-25.8** | **+10.0** | **-30.8** |

### 2b. By day and strategy (net pips; in brackets trades: wins W, losses L, break-evens BE)

| Day | Strategy | 1 Production (5f7365f) | 2 Pivot rule only | 3 All-green/red proof only | 4 Both (incl. fresh 30 pips) |
|---|---|---|---|---|---|
| 2026-12-07 | Bollinger bounce 5m | +0.7 (2: 1W 0L 1BE) | +10.1 (3: 2W 0L 1BE) | +0.7 (2: 1W 0L 1BE) | +10.1 (3: 2W 0L 1BE) |
| 2026-12-07 | EMA pullback | +14.1 (2: 2W 0L 0BE) | +10.5 (3: 2W 1L 0BE) | +14.1 (2: 2W 0L 0BE) | +10.5 (3: 2W 1L 0BE) |
| 2026-12-07 | STP structural | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) | -9.0 (4: 2W 2L 0BE) |
| 2026-12-07 | breakout | -36.0 (3: 0W 3L 0BE) | -12.0 (1: 0W 1L 0BE) | -36.0 (3: 0W 3L 0BE) | -12.0 (1: 0W 1L 0BE) |
| 2026-12-07 | range trade | +16.2 (5: 3W 1L 1BE) | +16.2 (5: 3W 1L 1BE) | +16.2 (5: 3W 1L 1BE) | +16.2 (5: 3W 1L 1BE) |
| 2026-12-07 | slow grind | — | +16.5 (2: 1W 1L 0BE) | — | +16.5 (2: 1W 1L 0BE) |
| 2026-12-08 | Bollinger bounce 5m | -8.6 (3: 1W 2L 0BE) | -15.6 (2: 0W 2L 0BE) | -8.6 (3: 1W 2L 0BE) | -15.6 (2: 0W 2L 0BE) |
| 2026-12-08 | EMA pullback | -1.3 (1: 0W 1L 0BE) | -1.3 (1: 0W 1L 0BE) | -1.3 (1: 0W 1L 0BE) | -1.3 (1: 0W 1L 0BE) |
| 2026-12-08 | STP structural | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) | +2.4 (3: 1W 2L 0BE) |
| 2026-12-08 | breakout | -24.0 (2: 0W 2L 0BE) | -36.0 (3: 0W 3L 0BE) | -24.0 (2: 0W 2L 0BE) | -36.0 (3: 0W 3L 0BE) |
| 2026-12-08 | range trade | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) | +13.7 (6: 3W 3L 0BE) |
| 2026-12-08 | slow grind | -15.0 (1: 0W 1L 0BE) | -69.8 (6: 1W 5L 0BE) | -30.0 (2: 0W 2L 0BE) | -69.8 (6: 1W 5L 0BE) |
| 2026-12-09 | Bollinger bounce 5m | -12.0 (1: 0W 1L 0BE) | -1.9 (2: 1W 1L 0BE) | -24.0 (3: 0W 2L 1BE) | -13.9 (4: 1W 2L 1BE) |
| 2026-12-09 | EMA pullback | -48.0 (4: 0W 4L 0BE) | -48.0 (4: 0W 4L 0BE) | -48.0 (4: 0W 4L 0BE) | -48.0 (4: 0W 4L 0BE) |
| 2026-12-09 | STP structural | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) | +11.1 (3: 2W 1L 0BE) |
| 2026-12-09 | breakout | -12.0 (1: 0W 1L 0BE) | -12.0 (1: 0W 1L 0BE) | — | — |
| 2026-12-09 | level reversal | -2.4 (3: 1W 2L 0BE) | -2.4 (3: 1W 2L 0BE) | -2.4 (3: 1W 2L 0BE) | -2.4 (3: 1W 2L 0BE) |
| 2026-12-09 | slow grind | — | -5.0 (2: 1W 1L 0BE) | +20.0 (1: 1W 0L 0BE) | +24.9 (4: 3W 1L 0BE) |
| 2026-12-10 | Bollinger bounce 5m | -6.0 (1: 0W 1L 0BE) | -11.4 (2: 0W 2L 0BE) | -6.0 (1: 0W 1L 0BE) | -11.4 (2: 0W 2L 0BE) |
| 2026-12-10 | EMA pullback | +197.7 (6: 4W 2L 0BE) | +197.7 (6: 4W 2L 0BE) | +197.7 (6: 4W 2L 0BE) | +197.7 (6: 4W 2L 0BE) |
| 2026-12-10 | STP structural | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) | -15.7 (2: 0W 1L 1BE) |
| 2026-12-10 | breakout | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) | -24.0 (2: 0W 2L 0BE) |
| 2026-12-10 | level reversal | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) | -26.7 (1: 0W 1L 0BE) |
| 2026-12-10 | slow grind | +65.2 (1: 1W 0L 0BE) | +60.2 (3: 2W 1L 0BE) | +75.2 (2: 2W 0L 0BE) | +60.2 (3: 2W 1L 0BE) |
| 2026-12-11 | Bollinger bounce 5m | -2.5 (2: 1W 1L 0BE) | -10.1 (4: 1W 2L 1BE) | -2.5 (2: 1W 1L 0BE) | -10.1 (4: 1W 2L 1BE) |
| 2026-12-11 | STP structural | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) | -12.9 (1: 0W 1L 0BE) |
| 2026-12-11 | breakout | +51.3 (2: 2W 0L 0BE) | +50.0 (1: 1W 0L 0BE) | +51.3 (2: 2W 0L 0BE) | +50.0 (1: 1W 0L 0BE) |
| 2026-12-11 | range trade | -0.1 (2: 1W 1L 0BE) | -0.1 (2: 1W 1L 0BE) | -0.1 (2: 1W 1L 0BE) | -0.1 (2: 1W 1L 0BE) |
| 2026-12-11 | slow grind | -1.6 (1: 0W 1L 0BE) | -18.5 (4: 2W 2L 0BE) | +8.4 (2: 1W 1L 0BE) | -23.5 (6: 3W 3L 0BE) |

### 5. Trades gained and lost against production

A trade is the same trade when strategy, direction and opening time match. Changed = same trade, different result.

#### 2 Pivot rule only

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 2 | +8.3 |
| Production losers avoided | 4 | -40.6 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 8 | +76.2 |
| Additional losers | 14 | -167.1 |
| Additional break-evens | 1 | 0.0 |
| Same trade, different result | 0 | +0.0 |

#### 3 All-green/red proof only

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 0 | +0.0 |
| Production losers avoided | 1 | -12.0 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 3 | +40.0 |
| Additional losers | 2 | -27.0 |
| Additional break-evens | 1 | 0.0 |
| Same trade, different result | 0 | +0.0 |

#### 4 Both (incl. fresh 30 pips)

| | Trades | Pips |
|---|---|---|
| Production winners prevented | 2 | +8.3 |
| Production losers avoided | 5 | -52.6 |
| Production break-evens not taken | 0 | 0.0 |
| Additional winners | 11 | +116.1 |
| Additional losers | 16 | -194.1 |
| Additional break-evens | 2 | 0.0 |
| Same trade, different result | 0 | +0.0 |

#### Every trade that differs

| Configuration | Kind | Opened (UTC) | Strategy | Direction | Analyser state at entry | Pips |
|---|---|---|---|---|---|---|
| 2 Pivot rule only | prevented winner | 2026-12-08T11:30 | Bollinger bounce 5m | sell | emerging trend up | +7.0 |
| 2 Pivot rule only | prevented winner | 2026-12-11T19:00 | breakout | buy | emerging trend up | +1.3 |
| 2 Pivot rule only | avoided loser | 2026-12-07T11:20 | breakout | buy | emerging trend up | -12.0 |
| 2 Pivot rule only | avoided loser | 2026-12-07T17:10 | breakout | buy | emerging trend up | -12.0 |
| 2 Pivot rule only | avoided loser | 2026-12-08T12:30 | slow grind | sell | trend down | -15.0 |
| 2 Pivot rule only | avoided loser | 2026-12-11T17:15 | slow grind | sell | trend down | -1.6 |
| 2 Pivot rule only | additional winner | 2026-12-07T01:00 | slow grind | buy | trend up | +20.0 |
| 2 Pivot rule only | additional winner | 2026-12-07T11:35 | Bollinger bounce 5m | sell | trend up | +9.4 |
| 2 Pivot rule only | additional winner | 2026-12-08T17:15 | slow grind | buy | trend up | +5.2 |
| 2 Pivot rule only | additional winner | 2026-12-09T07:05 | Bollinger bounce 5m | buy | trend down | +10.1 |
| 2 Pivot rule only | additional winner | 2026-12-09T12:20 | slow grind | buy | trend up | +10.0 |
| 2 Pivot rule only | additional winner | 2026-12-10T13:50 | slow grind | sell | trend down | +10.0 |
| 2 Pivot rule only | additional winner | 2026-12-11T14:25 | slow grind | sell | trend down | +10.0 |
| 2 Pivot rule only | additional winner | 2026-12-11T16:45 | slow grind | sell | trend down | +1.5 |
| 2 Pivot rule only | additional loser | 2026-12-07T11:10 | EMA pullback | buy | trend up | -3.6 |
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
| 2 Pivot rule only | additional break-even | 2026-12-11T10:45 | Bollinger bounce 5m | sell | trend up | +0.0 |
| 3 All-green/red proof only | avoided loser | 2026-12-09T19:05 | breakout | sell | emerging trend down | -12.0 |
| 3 All-green/red proof only | additional winner | 2026-12-09T19:00 | slow grind | sell | trend down | +20.0 |
| 3 All-green/red proof only | additional winner | 2026-12-10T13:50 | slow grind | sell | trend down | +10.0 |
| 3 All-green/red proof only | additional winner | 2026-12-11T08:20 | slow grind | buy | trend up | +10.0 |
| 3 All-green/red proof only | additional loser | 2026-12-08T05:10 | slow grind | sell | trend down | -15.0 |
| 3 All-green/red proof only | additional loser | 2026-12-09T18:55 | Bollinger bounce 5m | buy | trend down | -12.0 |
| 3 All-green/red proof only | additional break-even | 2026-12-09T19:30 | Bollinger bounce 5m | buy | possible reversal up | +0.0 |
| 4 Both (incl. fresh 30 pips) | prevented winner | 2026-12-08T11:30 | Bollinger bounce 5m | sell | emerging trend up | +7.0 |
| 4 Both (incl. fresh 30 pips) | prevented winner | 2026-12-11T19:00 | breakout | buy | emerging trend up | +1.3 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-07T11:20 | breakout | buy | emerging trend up | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-07T17:10 | breakout | buy | emerging trend up | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-08T12:30 | slow grind | sell | trend down | -15.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-09T19:05 | breakout | sell | emerging trend down | -12.0 |
| 4 Both (incl. fresh 30 pips) | avoided loser | 2026-12-11T17:15 | slow grind | sell | trend down | -1.6 |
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
| 4 Both (incl. fresh 30 pips) | additional winner | 2026-12-11T16:45 | slow grind | sell | trend down | +1.5 |
| 4 Both (incl. fresh 30 pips) | additional loser | 2026-12-07T11:10 | EMA pullback | buy | trend up | -3.6 |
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
| 4 Both (incl. fresh 30 pips) | additional break-even | 2026-12-09T19:30 | Bollinger bounce 5m | buy | possible reversal up | +0.0 |
| 4 Both (incl. fresh 30 pips) | additional break-even | 2026-12-11T10:45 | Bollinger bounce 5m | sell | trend up | +0.0 |


## 2. Broker against production replay

**Broker source.**
- The live ledger (`trades.jsonl`) is priced from IG's deal confirmations.
- For 10 Dec, IG's own transaction history is already on disk from the 380da54 check. All 15 IG deals match the ledger exactly (open level, close level and P/L): 15 trades, 7 W, 8 L, +30.0.
- For 7–9 and 11 Dec no IG transaction pull exists. I did not request one, because the request mechanism writes into production's data folder. The ledger's IG-confirmation prices are used for those days.

**Production builds that week** (from the service starts in `journalctl -u autobot-prices`):

| From | Build |
|---|---|
| 6 Dec 17:09 | 1f9ca5c |
| 7 Dec 12:48 | a2e8d1a |
| 7 Dec 22:36 | 92dc2be (STP structural on) |
| 8 Dec 11:24 | d210374 (Market Intelligence, regime admission) |
| 8 Dec 14:36 | 7a19335 (regime management) |
| 8 Dec 22:02 | f01367a |
| 9 Dec 09:35 | 5f329da (C-1) |
| 9 Dec 11:56–14:30 | trading stopped (engine crash) |
| 9 Dec 14:30 | 5f329da |
| 9 Dec 21:18 | dabf194 |
| **10 Dec 10:29** | **5f7365f (the replay's build)** |

So only 10 Dec 10:29 onward can match trade for trade by design.

| Day | Broker (IG DEMO) | Corrected production replay | Replay − broker |
|---|---|---|---|
| Mon 7 Dec | −66.2 (12: 4W 7L 1BE) | −14.0 (16: 8W 6L 2BE) | +52.2 |
| Tue 8 Dec | −36.0 (6: 1W 5L) | −32.8 (16: 5W 11L) | +3.2 |
| Wed 9 Dec | −52.6 (9: 2W 7L) | −63.3 (12: 3W 9L) | −10.7 |
| Thu 10 Dec | +30.0 (15: 7W 8L) | +190.5 (13: 5W 7L 1BE) | +160.5 |
| Fri 11 Dec | +35.0 (8: 4W 4L) | +34.2 (8: 4W 4L) | −0.8 |
| Week | −89.8 (50: 18W 31L 1BE) | +114.6 (65: 25W 37L 3BE) | +204.4 |
| Same build only (10 Dec 10:29 – 11 Dec 22:00) | +94.6 (20 trades) | +252.4 (18 trades) | +157.8 |

**Where the +160.5 on 10 Dec comes from:**
- **Live profit-lock re-check, +104.8:**
  - 13:36 EMA pullback: +70.7;
  - 14:30 slow grind: +43.1;
  - 14:32 EMA pullback: −9.0, because the replay's own lock closed it at 14:45.
- **Price order inside a candle, +58.7:** the 14:00 EMA pullback (+70.5) and the 15:46 EMA pullback (−11.8).
- **Knock-on trades the replay did not open, −4.9:** the 14:56 slow grind and the 16:19 bounce.
- **Fills before 10:29, +1.9.**

**Every live and replay trade.**
- **How trades are paired:** same strategy and direction, with openings within 10 minutes. Live opens are tick-timed; replay opens are at candle starts.
- **Other side's decision:** the nearest idea of that strategy and direction in the other side's decision journal, with its verdict.
- **Cause:** traced in both journals, the candles and the code.

| Live open (UTC) | Build live | Strategy | Dir | Live pips | Replay open | Replay pips | Status | Other side's decision | Cause |
|---|---|---|---|---|---|---|---|---|---|
| 12-07 06:20 | 1f9ca5c | EMA pullback | buy | +10.6 | 06:20 | +10.2 | matched | live exit: close 09:40; replay exit: close 09:40 |  |
| (12-07 08:00) | 1f9ca5c | STP structural | buy | - | 08:00 | +6.2 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | STP structural not deployed in production until 7 Dec 22:36 (92dc2be) |
| 12-07 08:02 | 1f9ca5c | EMA pullback | buy | +3.8 | 08:00 | +3.9 | matched | live exit: close 09:40; replay exit: close 09:40 |  |
| 12-07 08:22 | 1f9ca5c | level reversal | buy | -7.8 | - | - | MISSING in replay | replay: 08:20 idea refused: regime RANGING 12917.3-13012.7: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is testing at the top (Mon 08:05) [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| (12-07 09:20) | 1f9ca5c | STP structural | sell | - | 09:20 | +2.9 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | STP structural not deployed in production until 7 Dec 22:36 (92dc2be) |
| 12-07 09:40 | 1f9ca5c | Bollinger bounce 5m | sell | +0.8 | 09:40 | +0.7 | matched | live exit: close 11:10; replay exit: close 11:05 |  |
| (12-07 09:45) | 1f9ca5c | range trade | sell | - | 09:45 | -1.3 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| 12-07 10:46 | 1f9ca5c | level reversal | sell | -12.9 | - | - | MISSING in replay | replay: 10:45 idea refused: regime RANGING 12972.8-13012.7: the entry 12992.8 is past the band at the top (rejected at the top Major 13007.6-13018 (daily R3 13007.6) (Mon 09:40, test 1)): at or below the inner zone Major 12989.3-13000.5 (weekly pivot 13000.5): chasing after the rejection [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| 12-07 11:24 | 1f9ca5c | breakout | buy | -12.0 | 11:20 | -12.0 | matched | live exit: stopped by IG 11:58; replay exit: stopped by IG 11:55 |  |
| 12-07 11:24 | 1f9ca5c | level reversal | buy | -18.4 | - | - | MISSING in replay | replay: 11:20 idea refused: regime RANGING 12972.8-13012.7: a buy needs the range's latest edge event at the bottom (testing or rejected), and the latest is testing at the top (Mon 11:15) [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| 12-07 11:35 | 1f9ca5c | range trade | sell | +6.1 | 11:30 | +7.9 | DIFFERENT (+1.8) | live exit: close 12:24; replay exit: close 12:20 | exit candle end 12:20 vs live tick exit 12:24 (same rule) |
| (12-07 11:55) | 1f9ca5c | STP structural | sell | - | 11:55 | -7.5 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | STP structural not deployed in production until 7 Dec 22:36 (92dc2be) |
| 12-07 12:50 | a2e8d1a | level reversal | sell | -16.4 | - | - | MISSING in replay | replay: 12:50 idea refused: regime RANGING 12972.8-13020.5: the entry 12986.6 is past the band at the top (rejected at the top Major 13007.6-13018 (daily R3 13007.6) (Mon 11:30, test 2)): at or below the inner zone Major 12987.9-12998.4 (daily R1 12991.1): chasing after the rejection [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| (12-07 13:10) | a2e8d1a | range trade | buy | - | 13:10 | +1.5 | ADDITIONAL in replay | live: 13:10 idea refused: the analyser's state is trend, which does not allow range trade [state trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| 12-07 13:15 | a2e8d1a | Bollinger bounce 5m | buy | +0.0 | 13:15 | +0.0 | matched | live exit: stopped by IG 14:02; replay exit: stopped by IG 14:00 |  |
| (12-07 14:15) | a2e8d1a | range trade | buy | - | 14:15 | +0.0 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-07 14:45) | a2e8d1a | STP structural | buy | - | 14:45 | -10.6 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | STP structural not deployed in production until 7 Dec 22:36 (92dc2be) |
| (12-07 15:15) | a2e8d1a | range trade | buy | - | 15:15 | +8.1 | ADDITIONAL in replay | live: 15:15 idea refused: the analyser's state is emerging trend, which does not allow range trade [state emerging trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| 12-07 15:58 | a2e8d1a | level reversal | sell | -8.0 | - | - | MISSING in replay | replay: 15:55 idea refused: regime RANGING 12972.8-13020.5: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is rejected at the bottom (Mon 15:20) [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| 12-07 17:10 | a2e8d1a | breakout | buy | -12.0 | 17:10 | -12.0 | matched | live exit: stopped by IG 21:59; replay exit: stopped by IG 17:30 |  |
| (12-07 18:40) | a2e8d1a | breakout | buy | - | 18:40 | -12.0 | ADDITIONAL in replay | live: 18:40 idea ALLOWED [state emerging trend] | knock-on: live's 17:10 breakout stop (fill 13003.2, stop 12991.2) was not reached until 21:59; the replay's modelled fill 0.3 higher put its stop at the 17:30 low 12991.5, so its breakout slot was free at 18:40 (live: 'breakout already has 1 trade open') |
| 12-08 07:45 | 92dc2be | level reversal | sell | -13.2 | - | - | MISSING in replay | replay: 07:45 idea refused: regime RANGING 12975.3-13007: the entry 12991 is past the band at the top (rejected at the top Major 12999.1-13010.1 (weekly pivot 13000.5) (Tue 07:30, test 2)): below the rejection line 12996.1 (the inner zone Major 12987.9-12997.9 (daily pivot 12997.9) lies within the edge's reach): chasing after the rejection [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the regime rule shown |
| 12-08 07:45 | 92dc2be | STP structural | sell | -16.0 | - | - | MISSING in replay | replay: 07:45 idea ALLOWED [state emerging trend] | knock-on: the replay had already traded test STP-...1400-100#t3 on 7 Dec, before STP structural was live (one trade per test, D-8) |
| (12-08 08:20) | 92dc2be | range trade | sell | - | 08:20 | +6.2 | ADDITIONAL in replay | live: 08:05 idea refused: the analyser's state is consolidation, which does not allow range trade [state consolidation] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 08:45) | 92dc2be | range trade | buy | - | 08:45 | -3.5 | ADDITIONAL in replay | live: 08:45 idea refused: the analyser's state is emerging trend, which does not allow range trade [state emerging trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 08:55) | 92dc2be | Bollinger bounce 5m | buy | - | 08:55 | -5.6 | ADDITIONAL in replay | live: 08:55 idea refused: the analyser's state is emerging trend, which does not allow Bollinger bounce 5m [state emerging trend] | live build refused it by the analyser state; 5f7365f's admission (Market Intelligence + RT fixes, f01367a 8 Dec 22:02) lets it through |
| 12-08 09:22 | 92dc2be | STP structural | buy | +14.2 | 09:20 | +13.8 | matched | live exit: take profit hit at IG 11:07; replay exit: take profit hit at IG 11:05 |  |
| (12-08 10:35) | 92dc2be | range trade | sell | - | 10:35 | -6.2 | ADDITIONAL in replay | live: 10:35 idea refused: the analyser's state is emerging trend, which does not allow range trade [state emerging trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 10:40) | 92dc2be | Bollinger bounce 5m | sell | - | 10:40 | -10.0 | ADDITIONAL in replay | live: 10:40 idea refused: the analyser's state is consolidation, which does not allow Bollinger bounce 5m [state consolidation] | live build refused it by the analyser state; 5f7365f's admission (Market Intelligence + RT fixes, f01367a 8 Dec 22:02) lets it through |
| 12-08 11:06 | 92dc2be | level reversal | buy | -17.8 | - | - | MISSING in replay | replay: 11:05 idea refused: 4-hour journey: the entry 13009.2 is past the band at the bottom (the 4-hour down journey was rejected at 12972.8-12980.9 (09:15, test 16)): at or above the inner zone Major 12987.9-12997.9 (daily pivot 12997.9): chasing after the rejection [state emerging trend] | live build had no regime admission (Market Intelligence from 8 Dec 11:24); 5f7365f refuses it by the 4-hour journey rule shown |
| (12-08 11:30) | d210374 | Bollinger bounce 5m | sell | - | 11:30 | +7.0 | ADDITIONAL in replay | live: 11:30 idea refused: the analyser's state is emerging trend, which does not allow Bollinger bounce 5m [state emerging trend] | live build refused it by the analyser state; 5f7365f's admission (Market Intelligence + RT fixes, f01367a 8 Dec 22:02) lets it through |
| (12-08 12:15) | d210374 | range trade | buy | - | 12:15 | -7.7 | ADDITIONAL in replay | live: 12:00 idea refused: the analyser's state is emerging trend, which does not allow range trade; regime RANGING 12977.1-13007: the entry 12989.7 is past the band at the bottom (rejected at the bottom Major 12972.8-12981.1 (daily S1 12975.3) (Tue 11:55, test 1)): at or above the inner zone Major 12987.9-12997.9 (daily pivot 12997.9): chasing after the rejection [state emerging trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 12:30) | d210374 | slow grind | sell | - | 12:30 | -15.0 | ADDITIONAL in replay | live: 12:30 idea refused: regime RANGING 12977.1-13007: moves within the range are not a trend (continuation waits for a confirmed breakout) [state trend] | C-1 (trend strategies independent of the regime) live only from 9 Dec 09:38; live build refused it by the regime |
| 12-08 12:40 | d210374 | Bollinger bounce 5m | buy | -1.4 | - | - | MISSING in replay | replay: 12:40 idea ALLOWED [state trend] | knock-on: the replay's 12:30 slow grind (C-1) was open: 'against 1 trend trade' |
| (12-08 14:30) | d210374 | breakout | buy | - | 14:30 | -12.0 | ADDITIONAL in replay | live: 14:30 idea refused: regime RANGING 12977.1-13007: moves within the range are not a trend (continuation waits for a confirmed breakout) [state emerging trend] | C-1 (trend strategies independent of the regime) live only from 9 Dec 09:38; live build refused it by the regime |
| (12-08 14:40) | 7a19335 | range trade | sell | - | 14:40 | +10.0 | ADDITIONAL in replay | live: 14:40 idea refused: the analyser's state is emerging trend, which does not allow range trade; regime RANGING 12977.1-13007: the entry 12996.8 is past the band at the top (rejected at the top Major 12999.1-13010.1 (weekly pivot 13000.5) (Tue 14:20, test 3)): at or below the inner zone Major 12987.9-12997.9 (daily pivot 12997.9): chasing after the rejection [state emerging trend] | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 15:15) | 7a19335 | range trade | buy | - | 15:15 | +14.9 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | range trade code differs (Market Intelligence range rules, live from 8 Dec 11:24/14:36): live build gave no idea or refused by analyser state; 5f7365f admits it |
| (12-08 17:45) | 7a19335 | STP structural | sell | - | 17:45 | -10.5 | ADDITIONAL in replay | live: 17:45 idea refused: regime RANGING 12978.4-13010.9: the entry 13007 is past the band at the top (testing at the top Major 13010.5-13020.5 (daily R1 13020.5) (Tue 17:40, test 1)): at or below the inner zone Major 12999.1-13010.1 (weekly pivot 13000.5): chasing after the rejection [state emerging trend] | live 7a19335 applied the regime refusal to STP structural; 5f7365f does not |
| (12-08 19:20) | 7a19335 | breakout | buy | - | 19:20 | -12.0 | ADDITIONAL in replay | live: 19:20 idea refused: regime AT BARRIER up: continuation into the journey's destination waits until the journey continues through it [state emerging trend] | C-1 (trend strategies independent of the regime) live only from 9 Dec 09:38; live build refused it by the regime |
| (12-08 19:20) | 7a19335 | EMA pullback | buy | - | 19:20 | -1.3 | ADDITIONAL in replay | live: 19:20 idea refused: regime AT BARRIER up: continuation into the journey's destination waits until the journey continues through it [state emerging trend] | C-1 (trend strategies independent of the regime) live only from 9 Dec 09:38; live build refused it by the regime |
| 12-08 20:18 | 7a19335 | STP structural | buy | -1.8 | 20:15 | -0.9 | matched | live exit: forced close 20:30; replay exit: forced close 20:30 |  |
| 12-09 03:05 | f01367a | EMA pullback | buy | -12.0 | 03:05 | -12.0 | matched | live exit: stopped by IG 05:40; replay exit: stopped by IG 05:40 |  |
| 12-09 06:22 | f01367a | STP structural | sell | -14.0 | 06:20 | +7.8 | DIFFERENT (+21.8) | live exit: stopped by IG 07:47; replay exit: close 06:50 | STP exit corrections C1-C3 live only from 10 Dec 10:29 (5f7365f): this was the loss they were designed for |
| 12-09 07:07 | f01367a | level reversal | buy | +20.0 | 07:05 | +20.0 | matched | live exit: take profit hit at IG 08:16; replay exit: take profit hit at IG 08:15 |  |
| 12-09 07:07 | f01367a | STP structural | buy | +15.0 | 07:05 | +15.3 | matched | live exit: take profit hit at IG 11:56; replay exit: take profit hit at IG 11:55 |  |
| (12-09 13:00) | none (trading stopped) | level reversal | buy | - | 13:00 | -21.1 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | live trading stopped 9 Dec 11:56-14:30 (engine crash on a restored half-closed trade) |
| (12-09 13:25) | none (trading stopped) | Bollinger bounce 5m | sell | - | 13:25 | -12.0 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | live trading stopped 9 Dec 11:56-14:30 (engine crash on a restored half-closed trade) |
| (12-09 13:45) | none (trading stopped) | EMA pullback | buy | - | 13:45 | -12.0 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | live trading stopped 9 Dec 11:56-14:30 (engine crash on a restored half-closed trade) |
| (12-09 14:25) | none (trading stopped) | EMA pullback | buy | - | 14:25 | -12.0 | ADDITIONAL in replay | live: no idea of this strategy and direction within 15 min | live trading stopped 9 Dec 11:56-14:30 (engine crash on a restored half-closed trade) |
| 12-09 15:11 | 5f329da | level reversal | buy | -22.2 | - | - | MISSING in replay | replay: 15:10 idea ALLOWED [state emerging trend] | knock-on: the replay's 13:00 level reversal (taken while live was stopped) still open: 'at most 1' |
| 12-09 15:12 | 5f329da | EMA pullback | buy | -12.0 | 15:10 | -12.0 | matched | live exit: stopped by IG 15:34; replay exit: stopped by IG 15:30 |  |
| 12-09 18:25 | 5f329da | STP structural | buy | -12.5 | 18:25 | -12.0 | matched | live exit: closed at IG 19:00; replay exit: stopped by IG 19:00 |  |
| 12-09 19:05 | 5f329da | breakout | sell | -12.0 | 19:05 | -12.0 | matched | live exit: stopped by IG 19:37; replay exit: stopped by IG 19:35 |  |
| 12-09 20:15 | 5f329da | level reversal | sell | -2.9 | 20:15 | -1.3 | DIFFERENT (+1.6) | live exit: forced close 20:30; replay exit: forced close 20:30 | entry fill (tick vs candle model), same rule; forced close both |
| 12-10 07:20 | dabf194 | breakout | sell | -12.0 | 07:20 | -12.0 | matched | live exit: stopped by IG 10:15; replay exit: stopped by IG 10:15 |  |
| 12-10 07:46 | dabf194 | STP structural | buy | -16.2 | 07:45 | -15.7 | matched | live exit: stopped by IG 08:07; replay exit: stopped by IG 08:05 |  |
| 12-10 08:30 | dabf194 | STP structural | buy | -1.4 | 08:30 | +0.0 | DIFFERENT (+1.4) | live exit: stopped by IG 08:52; replay exit: stopped by IG 11:50 | live build dabf194 had no STP exit corrections C1-C3 (and IG's minimum stop distance at the break-even step, 380da54) |
| 12-10 11:25 | 5f7365f | breakout | sell | -12.0 | 11:25 | -12.0 | matched | live exit: closed at IG 13:30; replay exit: stopped by IG 13:30 |  |
| 12-10 12:48 | 5f7365f | EMA pullback | sell | -12.0 | 12:45 | -12.0 | matched | live exit: stopped by IG 13:29; replay exit: stopped by IG 13:25 |  |
| 12-10 13:36 | 5f7365f | EMA pullback | sell | +23.4 | 13:35 | +94.1 | DIFFERENT (+70.7) | live exit: close 14:05; replay exit: forced close 20:30 | LIVE profit-lock re-check: the finished candle is re-checked after ticks armed the lock inside it, closing at the candle end (+2-5 s) far above the lock level |
| 12-10 14:00 | 5f7365f | EMA pullback | sell | +9.5 | 14:00 | +80.0 | DIFFERENT (+70.5) | live exit: close 14:31; replay exit: forced close 20:30 | order of prices inside a candle: live (ticks) saw 15 up then back to 10 within one candle; candles cannot show that order, so the lock armed a candle later |
| 12-10 14:30 | 5f7365f | slow grind | sell | +22.1 | 14:30 | +65.2 | DIFFERENT (+43.1) | live exit: close 14:40; replay exit: forced close 20:30 | LIVE profit-lock re-check: the finished candle is re-checked after ticks armed the lock inside it, closing at the candle end (+2-5 s) far above the lock level |
| 12-10 14:32 | 5f7365f | EMA pullback | sell | +19.0 | 14:30 | +10.0 | DIFFERENT (-9.0) | live exit: close 14:40; replay exit: close 14:45 | LIVE profit-lock re-check: the finished candle is re-checked after ticks armed the lock inside it, closing at the candle end (+2-5 s) far above the lock level (the replay's own lock closed it at 14:45, +10.0) |
| 12-10 14:56 | 5f7365f | slow grind | sell | +9.7 | - | - | MISSING in replay | replay: 14:55 idea ALLOWED [state trend] | knock-on: the replay's 14:30 slow grind was still open (live had closed it by the lock re-check): 'at most 1' |
| 12-10 15:46 | 5f7365f | EMA pullback | sell | +9.8 | 15:45 | -2.0 | DIFFERENT (-11.8) | live exit: close 16:01; replay exit: close 16:05 | order of prices inside a candle: live (ticks) saw 15 up then back to 10 within one candle; candles cannot show that order, so the lock armed a candle later |
| 12-10 16:19 | 5f7365f | Bollinger bounce 5m | buy | -4.8 | - | - | MISSING in replay | replay: 16:15 idea ALLOWED [state possible reversal] | knock-on: the replay still held the 13:35, 14:00 and 14:30 SELLs: 'against 3 trend trade(s)' |
| 12-10 16:19 | 5f7365f | level reversal | buy | -26.9 | 16:15 | -26.7 | matched | live exit: stopped by IG 18:52; replay exit: stopped by IG 19:00 |  |
| 12-10 17:26 | 5f7365f | EMA pullback | sell | +27.9 | 17:25 | +27.6 | matched | live exit: forced close 20:30; replay exit: forced close 20:30 |  |
| 12-10 20:08 | 5f7365f | Bollinger bounce 5m | sell | -6.1 | 20:05 | -6.0 | matched | live exit: forced close 20:30; replay exit: forced close 20:30 |  |
| 12-11 07:10 | 5f7365f | breakout | buy | +50.0 | 07:10 | +50.0 | matched | live exit: take profit hit at IG 08:57; replay exit: take profit hit at IG 08:55 |  |
| 12-11 08:45 | 5f7365f | STP structural | sell | -13.0 | 08:45 | -12.9 | matched | live exit: stopped by IG 08:56; replay exit: stopped by IG 08:55 |  |
| 12-11 17:15 | 5f7365f | slow grind | sell | -1.8 | 17:15 | -1.6 | matched | live exit: close 19:01; replay exit: close 19:00 |  |
| 12-11 19:01 | 5f7365f | Bollinger bounce 5m | buy | -2.4 | 19:00 | -2.9 | matched | live exit: close 19:20; replay exit: close 19:15 |  |
| 12-11 19:01 | 5f7365f | breakout | buy | +1.2 | 19:00 | +1.3 | matched | live exit: forced close 20:30; replay exit: forced close 20:30 |  |
| 12-11 19:05 | 5f7365f | range trade | buy | -1.5 | 19:05 | -1.8 | matched | live exit: close 19:05; replay exit: close 19:05 |  |
| 12-11 19:25 | 5f7365f | range trade | buy | +2.4 | 19:25 | +1.7 | matched | live exit: close 19:32; replay exit: close 19:30 |  |
| 12-11 19:32 | 5f7365f | Bollinger bounce 5m | buy | +0.1 | 19:30 | +0.4 | matched | live exit: forced close 20:30; replay exit: forced close 20:30 |  |

Live 50 trades -89.8; replay 65 trades +114.6; matched 38; missing 12; additional 27


Notes on the matched rows:
- "Matched" means the same pips within 1.0. On 7 Dec the 17:10 breakout matched at −12.0, but its exit times differ, as the 18:40 row explains.
- The paper order sender cannot fail, so the replay never shows IG-side failures. Live had 47 "stop not moved", 31 "half close not done" and 2 "not among IG's open positions" that week.

## 3. Why EMA pullback made no trades, and whether every strategy and the lifecycle are exercised

**EMA pullback.**
- **Registration and configuration:** both correct. `STRATEGY_EMA_PULLBACK=on`, and the runner builds it in every week.
- **Ticks:** not involved.
- **Candle processing and triggers:** correct. The 8 EMA touch and the entry beyond the last 5 candles fired as soon as the hourly trend was right.
- **The cause:** the hourly trend reader was frozen at the week's open, as described in the summary. I confirmed it with a diagnostic run that started at 10 Dec 11:00: at 15:00 the reader still ended at the 10:00 hourly candle.
- **After the fix:** the EMA pullback made 13 replay trades over the week, +162.5. All 6 live EMA pullbacks of 10 Dec pair with replay trades (2 matched within 1 pip, 4 with different exits, explained in section 2).

**Coverage over the week, corrected production replay against live:**

| Strategy | Switch | Live ideas allowed/refused | Replay ideas allowed/refused | Replay trades |
|---|---|---|---|---|
| Bollinger bounce 5m | on | 71/761 | 58/791 | 9 |
| EMA pullback | on | 30/11 | 24/9 | 13 |
| STP structural | on | 207/6 | 157/0 | 13 |
| breakout | on | 33/2 | 19/0 | 10 |
| level reversal | on | 118/20 | 26/56 | 4 |
| range trade | on | 21/106 | 29/116 | 13 |
| slow grind | on | 8/92 | 5/95 | 3 |
| Asian range breakout, Bollinger bounce (15m), NY open reversal, session sweep | off | refused only | refused only | 0 |

Live counts include the tick-time records of the same ideas, so they are higher for the strategies that trigger on ticks.

**Lifecycle.** Every trade-manager action live used that week also occurs in the replay:
- stops at IG, including trailed stops;
- break-even stop moves;
- half closes, at the target and at the opposite band;
- take profits;
- profit-lock closes;
- opposite-band closes, confirmed-rejection closes and slow-price closes;
- the 20:30 close;
- structure holds and closes;
- the rejection-setup watch.

**Not exercised:**
- IG-side failures (refused stop moves, refused half closes, positions closed at IG unseen);
- restart takeovers;
- the order of prices inside a candle. No tick data was stored for that week, so entries fill at the candle level with the 0.3-pip slippage model.

## 4. Future-candle disclosure

- **Available.** Every full-engine harness on this host before 12 Dec ran with a candle snapshot that extended past the time being replayed, and without a guard. These include `step3_vs_prod_20261204`, `stp_sg_20261210` and the harnesses copied from them. In those harnesses a read could return the rest of the current day's 5-minute and hourly files, and the unfinished daily candle.
- **Asked for.** The guard records each read it cut, by calling code. On the corrected BASE run it cut about 990,600 5-minute, 65,400 hourly, 995 4-hour and 931 daily candles. Every call site filters to `c.end <= as_of`, or picks out one candle by its start time:
  - `analyser/market_state.py:108`, `levels/current.py:104` and `:129`, `analyser/context.py:477` and `:512`, `planner/measure.py:204`, `trading/engine.py:550`, `stp/authorise.py:107`: finished candles only;
  - `analyser/trend_day.py:82`: only the **open** of today's daily candle, known from the day's first moment;
  - `stp/authorise.py:62`: the rejection candle, which has always finished.
- **Used.** None. I ran the earlier harnesses' mode (no guard, one hourly read up to the week's close) on this week. It gives exactly the same 60 trades and 2,232 decision lines as the guarded run.
- **Published research affected by future information:** none found.
  - The one-time hourly read in those harnesses computed the hourly EMAs over a window ending at the week's close rather than at each candle. That changes only where the EMA warm-up starts, about 600 hours back, and had no effect this week.
  - The results that *are* affected are mine: the interim report e09bd83 and the 12 Dec smoke figures, through the frozen hourly read.
- **A separate data issue, not future information.** The archive-versus-IG snapshot problem (defect 2) is shared by every harness built with the same `build_snap.py`: `step3_vs_prod_20261204` and `stp_sg_20261210`, and the reports built on them. In those replays, any decision that depends on planner zones, daily swings or the hourly look-back may differ from production. I have not re-run them; that is for a separate decision.

## 5. Speed-ups 1–3: built, proven identical, in use

All three are switched on in the harness with `REPLAY_FAST`.

| Speed-up | What it does | Proof |
|---|---|---|
| 1. Calendar trimmed to the week | Each run's calendar holds the UTC days from 7 days before the week's open to 7 days after its close: 1,687 of 99,452 events. | Every calendar question the engine asks (big-news windows, no-new-trades, close-before-news, time directions, the day's news direction) gave the same answer from both calendars at every 5-minute step: 7,260 answers, 0 different (`check_fast_cal.py`). |
| 2. STP state built step by step | The journal is applied once and continued, instead of being re-read from its first record at every candle. | Equal to the original state at all 1,452 replay times of the week, 0 different (`check_fast_stp.py`). |
| 3. Hourly re-plan shared across configurations | `higher_layers` is a pure function of the settings, the candles and the hour. It reads neither analyser switch, and none of the three files the configurations differ in. It is kept on disk under a hash of every input. | The run that reads it recomputes every 5th hit (32 this week), all equal. The BOTH run with the shared cache equals the BOTH reference without it. |

**Whole-run proof.** All three speed-ups together give exactly the same trades (entry and exit prices, times, results) and decision lines as the unchanged harness:
- BASE: 65/65 trades, 2,254/2,254 decision lines;
- BOTH: 87/87 trades, 2,445/2,445 decision lines.

**Run times on the shared host:**

| Run | Reference | Fast |
|---|---|---|
| BASE (fills the cache) | 5,680 s | 3,140 s |
| BOTH | 4,630 s | 1,650 s |
| PIVOT | — | 1,590 s |
| ONEWAY | — | 960 s |

## 6. Other harness fault found and fixed

`sched.py`'s stop called `systemctl --user stop pv-...` without the `.scope` suffix, so systemd looked for a `.service` and nothing was stopped. Its memory and production-candle safety stops therefore never stopped a job; I proved this on a test scope. Now fixed (`+ ".scope"`).

The other session's harness has the same line (`~/research/stp_sg_20261210/sched.py:61`). I did not touch it.

## 7. Analyser and look-ahead checks (corrected runs)

### Analyser and look-ahead checks

Runs checked: BASE 1, PIVOT 1, ONEWAY 1, BOTH 1, OFF 1

| Config | Analyser changes | Reasons naming the pivot rule | Reasons naming the one-way proof |
|---|---|---|---|
| BASE | 198 | 0 | 0 |
| PIVOT | 230 | 52 | 0 |
| ONEWAY | 210 | 0 | 9 |
| BOTH | 234 | 51 | 3 |
| OFF | 198 | 0 | 0 |

Trades whose analyser state at entry was checked against the run's own analyser on the idea's candle: BASE 65, PIVOT 82, ONEWAY 70, BOTH 87, OFF 65

Future candles withheld by the store guard (reads that reached past the candle being processed): BASE 1d: 931, BASE 1h: 65408, BASE 4h: 995, BASE 5m: 990639, BOTH 1d: 826, BOTH 1h: 63489, BOTH 4h: 995, BOTH 5m: 975015, OFF 1d: 931, OFF 1h: 65408, OFF 4h: 995, OFF 5m: 990639, ONEWAY 1d: 593, ONEWAY 1h: 62591, ONEWAY 4h: 995, ONEWAY 5m: 943438, PIVOT 1d: 742, PIVOT 1h: 62881, PIVOT 4h: 995, PIVOT 5m: 963196

#### 5677682 with both switches off against production 5f7365f

- week 2026-12-06: trades 65 vs 65, identical True; analyser state on all 1440 candles identical True

#### Production BASE week 2026-12-06 against production's live analyser journal

- replay 198 changes, live 198, identical (time, state, direction, trend type, reason) 198

#### Problems found

none


## 8. Status and what was not done

- **Historical comparison:**
  - resumed automatically at 15:08 UTC as `pivot-replay-resume` (systemd user unit), 150 runs left;
  - newest week first, each week's BASE first, then PIVOT, ONEWAY and BOTH;
  - OFF on two more sample weeks;
  - two slots while the market is closed, one while it is open, with the watchdog.
- **Reused results:** only the corrected 6 Dec week. The earlier `out/` and `out2/` results are kept but not used.
- **Caveat for weeks before 25 Oct 2026:**
  - production has no 5-minute, hourly or 4-hour candles for those weeks, so they come from the research archive;
  - the STP state for weeks before 6 Dec is the research rebuild, as before.
- **Production:**
  - no changes, deployments or restarts;
  - the live profit-lock behaviour in section 2 is reported, not changed;
  - deployment of 5677682 still awaits your decision.
- **Harness:** `~/research/pivot_trend_replay_20261212`, local commit ad0f4e0.
