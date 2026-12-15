# Slow grind early signal: the directional move that follows (15 December 2026)

**Research only.** No code, configuration or service was changed. This report replaces the trend-day framing of
`slow_grind_early_signal_trend_day_20261215.md`, at the owner's request: no trend-day classification is used, and the
distribution of the following moves is reported instead.

## Hypothesis (owner)

A slow grind signal between 06:00 and 09:00 UK precedes a substantial price move in the signal's direction.

## Method

- **Signals from current production code** (`5b5019e`, the production switch list). Every week from 8 January 2024
  to 19 November 2026 (150 weeks) was replayed on the validated candle store through production's own path:
  - the analyser's StateTracker;
  - StrategyRunner's state, pivot and 100 EMA;
  - SlowGrind on the 21 EMA;
  - `strategies.common.check`;
  - `may_open` (hours, and news on the past calendar).
- **Market Context step left out of the full run.** The slow grind is exempt from regime admission. Re-running four
  sample weeks spread over the period with the Market Context step on gave identical ideas and trades.
- **Signal:** the day's first slow grind idea at 06:00–08:59 UK that the checks and the hours allow (258 days).
  Entry is at the broker-executable price (a buy pays the spread).
- **Measurement window:** the 5-minute candles after the signal candle, up to 20:25 UK (the bot's 20:30 close).
  Prices are taken at the side the broker would close at. Within a candle, the adverse extreme is counted before the
  favourable one, which is conservative.
- **Pullback:** the largest retracement from the running best before a distance is first reached.
- **Capture:** production's trade manager (plan and step, with the band and the analyser's level rejections),
  managing one slow grind trade at a time. In-trade regime-management adjustments are not modelled.
- **Controls:**
  - (A) the same days and moment, the opposite direction;
  - (B) the 462 weekdays without an early signal, entered at 07:10 UK (the median signal time) in the direction of
    the move since 06:00.
- **Files:** `/home/autobot/research/sg_early_signal_20261215/` (runner `prod/code/research_sg15/`, `analyse_prod.py`,
  `results_prod.txt`, `signals_prod.csv` per signal).

## How far price travels in the signal's direction (to 20:30)

| | Signal its way | A: same moment, opposite way | B: no-signal days |
|---|---|---|---|
| Days | 258 | 258 | 462 |
| Best excursion its way: median | **32.1** | 22.9 | 26.6 |
| Best excursion its way: p10 / p25 / p75 / p90 | 6.1 / 15.0 / 53.7 / 79.0 | 2.5 / 9.1 / 50.0 / 70.1 | 3.9 / 11.3 / 48.2 / 78.6 |
| Worst adverse to 20:30: median | 24.9 | 33.9 | 30.9 |
| Ended at 20:30 its way | 55% | 41% | 46% |
| 15+ pips against before +20 (the stop distance) | 55% | 67% | 65% |

## Reached at least… (share of days)

| Pips | Signal | A | B |
|---|---|---|---|
| 20 | **66%** | 54% | 59% |
| 30 | **54%** | 42% | 45% |
| 40 | **39%** | 33% | 33% |
| 50 | **29%** | 26% | 23% |
| 60 | **19%** | 18% | 17% |
| 80 | **9%** | 6% | 10% |
| 100 | **4%** | 3% | 5% |

## How long it takes, and what comes first (signal days that reached the distance)

| Pips | Minutes from signal: median (p25–p75) | UK time, median | Adverse before it: median / p75 | Pullback from the best before it: median / p75 |
|---|---|---|---|---|
| 20 | 230 (95–380) | 10:55 | 10.0 / 17.2 | 16.9 / 27.5 |
| 30 | 325 (180–450) | 13:25 | 9.9 / 19.0 | 21.2 / 31.5 |
| 40 | 388 (200–480) | 13:30 | 9.2 / 18.0 | 22.4 / 35.3 |
| 50 | 378 (245–495) | 13:35 | 7.5 / 16.5 | 23.4 / 35.3 |
| 60 | 465 (270–520) | 14:40 | 9.5 / 18.4 | 24.5 / 36.3 |
| 80 | 550 (430–635) | 16:10 | 10.3 / 20.0 | 28.0 / 39.8 |
| 100 | 590 (485–660) | 16:10 | 11.6 / 38.0 | 31.5 / 39.8 |

**Time of the day's best price after the signal:** median 14:15 UK, interquartile range 09:55–16:20. Every hour from
07:00 to 20:00 holds a share; there is no single exhaustion time.

## Stability

Reached 30 and reached 50, by year:

| Year | Signal | A (opposite way) | B (no signal) |
|---|---|---|---|
| 2024 | 63% / 29% | 34% / 16% | 48% / 25% |
| 2025 | 52% / 32% | 53% / 37% | 50% / 27% |
| 2026 | 45% / 23% | 39% / 23% | 34% / 17% |

Reached 30 and reached 50, by signal hour (the signal, then control A):

| Signal hour (UK) | Days | Signal | A |
|---|---|---|---|
| 06:00 | 111 | 56% / 32% | 50% / 32% |
| 07:00 | 74 | 47% / 26% | 41% / 23% |
| 08:00 | 73 | 59% / 26% | 33% / 18% |

## How much the slow grind strategy captures

- **Trades opened:** a slow grind trade opened at 180 of the 258 signals. At the other 78, a slow grind trade opened
  earlier was still open.
- **How they closed:**

  | Close | Trades |
  |---|---|
  | Stopped by the broker | 95 |
  | Bot close (lock, level, trend-day exit) | 47 |
  | Take profit at the broker | 37 |
  | Forced 20:30 close | 1 |

- **Results:** the median trade is −15 (its stop); 47% ended positive. On days when the move went on to reach 30+ pips
  (96), the median trade captured 10 pips, about 17% of the move available, and 35 of those trades were stopped out
  before the move developed. On 80+ pip days (14), the median trade captured nothing.
- **Why:** the take profit is 20 pips on most days (100 only on big-news or trend days). The stop is 15, inside the
  typical 10–17-pip adverse move and the 17–28-pip pullback that comes before the larger distances.

## Conclusions

1. **The hypothesis is weakly supported at most.** A signal is followed by a somewhat bigger move its way than
   against. The median best excursion is 32 pips against 23 the other way and 27 on no-signal days, and more signals
   reach 20–30 pips (66% and 54%, against 54% and 42% the other way).
2. **The edge fades with distance.** From 40 pips up, the signal days are within a few points of both controls: 50+ in
   29% against 26% and 23%; 80+ in 9% against 6% and 10%. The signal does not pick out the large moves.
3. **It is not stable over time.** It is clear in 2024, absent in 2025 (the opposite direction did as well or
   better), and small in 2026. The 08:00 signals carry most of the difference.
4. **Large moves develop slowly and with deep pullbacks.** 50 pips takes about 6 hours (median 13:35 UK) after a
   typical 23-pip pullback from the best. 80–100 pips arrive mid-afternoon.
5. **The existing strategy does not hold such a move.** The 15-pip stop is inside the typical pre-move adverse
   excursion and pullback, and the take profit is mostly 20 pips. Where the move was large, the strategy took about
   one sixth of it, or was stopped out first.
6. **So the early signal is not a reliable marker of the beginning of a substantial directional opportunity.** Its
   modest tilt is in the first 20–30 pips. Holding it for a large move would need a much wider stop and would carry
   the reverse risk seen in 2025.

## Limits

- The validated store is vendor-priced before 23 March 2026 (close to the broker's prices, not identical).
- Signals before December 2026 are what today's code would have done, not what the bot did.
- The measurement window ends at 20:30 UK. Moves continuing overnight are not counted.
- In-trade regime-management adjustments are not modelled.
- These are measurements of price movement. The capture figures describe the strategy's exits; they are not a profit
  estimate.
