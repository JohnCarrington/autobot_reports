# Slow grind early signal as a one-way trend-day predictor (15 December 2026)

**Research only.** No code, configuration or service was changed. Production is unchanged (`5b5019e`; DEMO entries
paused since 17:14:06 UTC on the owner's research-priority instruction).

## Hypothesis (owner)

If the slow grind fires between 06:00 and 09:00 UK, the market is having a one-way trend day in that signal's
direction.

## Method

- **Signal:** the first slow grind trade opened 06:00–08:59 UK on a weekday. The trades come from the 21 Nov 2026 study
  (branch `research/slow-grind-trend-day-20261121`, `slow_grind_trades.csv`, January 2024 – 19 November 2026). That
  study's runner reproduces the full replay's slow grind ideas on code `4635175` with the live switches of the time.
- **Trend-day classification:** the existing one from the 21 Nov re-test (`retest/days_trend_measure.csv`). A trend
  day has 8 or more session hours (06:00–20:00 UK) in a row, each touching or closing in the outer quarter of one
  hourly Bollinger band, with no touch of the other band in the run and 40+ pips in the run. It gives the day's
  direction and the run's start.
  - "Trend its way": a trend day in the signal's direction.
  - "Trend against": a trend day the other way.
  - "Not a trend day": range or mixed (the classification has no separate range category).
- **Measures, from the fill to the 20:25 UK candle**, at the price the broker would close at (a buy on the sell price,
  a sell on the buy price):
  - best excursion its way ("available pips");
  - maximum adverse excursion, over the whole period and before the best;
  - the time of the best ("exhaustion");
  - the price at 20:30.
- **Comparison days (no early signal):** the same measures from 07:45 UK, the median signal time, entered at that
  candle's close. The direction is the move from the 06:00 open to 07:45, a naive momentum reference.
- **Data:** the validated candle store. Prices before 23 March 2026 come from a data vendor (close to the broker's,
  not identical). 703 usable weekdays.
- **Scripts and per-day rows:** `/home/autobot/research/sg_early_signal_20261215/` (`analyse.py`, `days.csv`,
  `results.txt`).

## Results

| | Early slow grind signal | No early signal (07:45 momentum reference) |
|---|---|---|
| Days | **256** (133 buys, 123 sells; signal time median 07:45, quartiles 06:55–08:25) | 447 |
| Trend day its way | **69 (27%)** | 84 (19%) |
| Trend day against | 17 (7%) | 53 (12%) |
| Not a trend day (range or mixed) | 170 (66%) | 310 (69%) |
| Closed at 20:30 against the direction | 121 (47%) | 238 (53%) |
| Available pips its way: median (quartiles) | 30.2 (13.8–53.7) | 25.8 (11.5–46.4) |
| Maximum adverse to 20:30: median (quartiles) | 30.2 (13.1–53.9) | 30.7 (16.9–54.9) |
| Maximum adverse before the best: median (quartiles) | 12.2 (5.9–24.1) | 12.3 (5.8–22.9) |
| Pips at 20:30: median (quartiles) | +2.3 (−26.7 to +32.2) | −3.4 (−29.5 to +24.8) |
| Time of the best (UK): median (quartiles) | 14:05 (10:05–16:40), 382 min after the signal | 13:55 (09:30–16:30) |

**By year.** Trend its way on signal days, and on no-signal days:

| Year | Signal days | No-signal days |
|---|---|---|
| 2024 | 23% | 22% |
| 2025 | 30% | 17% |
| 2026 | 27% | 16% |

**By signal time.** Trend its way, and trend against:

| Signal time (UK) | Days | Trend its way | Trend against |
|---|---|---|---|
| 06:00–06:59 | 67 | 25% | 12% |
| 07:00–07:59 | 84 | 29% | 7% |
| 08:00–08:59 | 105 | 27% | 3% |

By direction: buys 30%, sells 24%.

**Trend already under way.** On 45 of the 69 signal days that became trend days its way, the trend run had begun
at or before the signal.

## Conclusions

1. **The hypothesis is not supported.** Only 27% of early-signal days became one-way trend days in the signal's
   direction. 66% were not trend days, 7% trended the other way, and 47% closed at 20:30 against the signal.
2. **There is a modest tilt, not a regime signal.** 27% against 19% for the momentum reference (about 8 points; a
   two-proportion test gives z ≈ 2.5, treating days as independent). The tilt is absent in 2024 (23% against 22%) and
   present in 2025–2026. Trends against the signal are less common after a signal (7% against 12%), mostly when the
   signal comes after 08:00.
3. **The available move is symmetric.** The median best excursion its way (30.2) equals the median adverse excursion
   to 20:30 (30.2). Before the best, the typical adverse move is about 12 pips.
4. **There is no consistent exhaustion time.** The best price comes anywhere from 10:05 to 16:40 (interquartile
   range), with a median of 14:05, close to the no-signal days' 13:55. The hourly spread is wide.
5. **Most "successes" were already trending.** On 45 of the 69 trend-its-way days the run had begun before the
   signal. So the signal mostly recognises a trend under way rather than anticipating one.
6. **This is consistent with the 21 Nov study** (the profit-based signal: rest of day its way 55%, "edge of chance"),
   and with its re-test (30% trend its way).

## Limits

- **Signals come from code `4635175` (21 Nov).** Production now differs in the analyser and the slow grind's
  admission: the 6 December Step 3 restoration, and ST-1/ST-2 slow trend on since 14 December. Today's code would fire
  on a different set of days. Regenerating the signals with the production code is possible (the slow-grind-only
  runner takes about 2 hours uncontended) but was not done here.
- **The trend-day classification is hindsight and strict** (8 hours in the outer band quarter). It has no separate
  range category.
- **The comparison reference is one choice** (momentum at the median signal time).
- **These are measurements of price behaviour, not of trading results.** Nothing here is a profit estimate.
