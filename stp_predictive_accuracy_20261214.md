# STP predictive accuracy: does the planner predict price, and why doesn't it make money?

Monday 14 December 2026. Research only: **production was not changed**. No parameters were fitted, no trading rule was built and no IG call was made. The code is in `~/research/stp_predict_20261214` (local git). It uses the corrected harness of report b00c72b, and production's own `frozen_plan` / `stop_buffer` / `which_test` (STP code byte-identical in 810ce30 and f8760c0).

## Answers

| # | Question | Answer | Evidence (four chronological samples) |
|---|---|---|---|
| 1 | Does STP predict direction better than the matched market? | **No.** | Race +20 before −20 pips: STP 43% / 44% / 50% / 51% vs matched baseline 45% / 44% / 46% / 46%. The edge is −1.2 / −0.2 / +4.9 / +4.8 points, and every 95% interval includes zero. Move after 240 minutes vs baseline: +0.2 / +0.1 / +0.4 / +2.7 pips, all intervals include zero. n = 630 / 700 / 234 / 105. |
| 2 | Are its entry zones correctly positioned? | **They are where the market goes, but the market does not react to them more than to any other price.** | 80% of recommendations reach their zone (1,669 of 2,093). From the first executable interaction, MFE and MAE over 240 minutes equal the matched baseline's (e.g. dev 15.6 / 18.6 vs 15.9 / 19.5 pips). No race distance from 5 to 50 pips shows an edge holding in every sample. |
| 3 | Are its stops too tight or otherwise wrongly placed? | **Not worse than random, and not better.** | The stop is hit before the primary in 56% / 58% / 56% / 58%. Random entries with the same stop and primary distances: primary first 45% / 44% / 47% / 41% vs STP 45% / 42% / 44% / 42%. Differences −0.8 / −1.5 / −2.5 / +0.6 points, all intervals include zero. 14–24% of stops come with no hourly close beyond the zone break ("broker stop only"). 87–96% of those reach the primary within 24 hours, against 54–62% of confirmed stops. That is 251 of 1,545 stops. |
| 4 | Are its targets realistic? | **Reachable, but too close for the stop.** | Median primary distance is 11.4 / 9.8 / 9.7 / 13.6 pips against a median risk of 13.3 / 11.3 / 11.9 / 12.7. Planned reward:risk is 0.98 / 0.92 / 0.89 / 1.37. The primary comes before the stop in 44% / 42% / 44% / 42%. Breaking even would need 51–53% before costs (42% in the journal sample, reward:risk 1.37). The extended destination is reached before the stop in only 26% / 23% / 28% / 18%. |
| 5 | Is trade management surrendering profitable movements? | **No, on balance it saves pips.** | On the same fills, managed beats holding to the stop or primary by +428 / +371 / +245 pips and equals it in the journal (−0.4). The 20:30 close saves +388 / +379 / +67 / +23. Break-even gives back 237 / 183 / −27 / 64. Losing trades rarely went far right first: median MFE before the loss is 1.9–2.6 pips, and only 18 / 3 / 5 / 2 losers had reached ≥ 10 pips. |
| 6 | Are particular recommendation types responsible for most losses? | **No type is profitable. Countertrend reversals are consistently the worst.** | Hold expectancy for countertrend reversals is −0.25 / −0.34 / −0.38 / −0.39 R, below every sample's average. They carry 31% / 39% / 55% / 54% of managed net loss. But corrective reversals (−0.15 / −0.33 / +0.07 / +0.07 R), healthy-trend pullbacks and unnamed recommendations also lose in dev and val1. |
| 7 | Is there enough evidence of an underlying predictive edge to justify further development? | **No.** | No directional edge over the matched baseline in any sample (1,669 recommendations). Stop and target placement are no better than random distances. No characteristic gives a positive expectancy in all four samples. |

**Why STP isn't profitable:** its direction calls are no better than chance, and its stops and targets are no better placed than random distances. The plans give up about a pip per trade from the start: a primary nearer than the stop (median reward:risk 0.9–1.4), plus the spread. A coin-flip direction with reward:risk below 1 gives −0.13 to −0.26 R per recommendation, which is what was measured (hold expectancy −0.24 / −0.26 / −0.26 / −0.13 R). Execution and management do not cause the loss; they slightly reduce it (report b00c72b and Q5).

## Method

- **Samples, kept separate.** Ranges are by fill date.

  | Sample | Recommendations | Prices |
  |---|---|---|
  | dev, 22 Mar–30 Jun | rebuilt | estimated spread (IG mid ± the typical half-spread) |
  | val1, 1 Jul–24 Oct | rebuilt | estimated spread |
  | genuine, 25 Oct–4 Dec | rebuilt | genuine IG DEMO bid/ask |
  | journal, 18 Nov–11 Dec | published (production's own) | genuine IG DEMO bid/ask |

  The genuine and journal samples overlap from 18 Nov to 4 Dec, so they are not independent.
- **Entry.** The first executable interaction with the original authorised zone, in a 5-minute candle that began after STP already had the recommendation live (no publication look-ahead; b00c72b's corrected harness). Any hour. A SELL fills on the bid and a BUY on the ask, at the open when the open is inside the zone, else at the zone edge crossed. The path is measured from the fill candle when the fill was at its open, otherwise from the next candle. The fills and stops reproduce b00c72b's trades exactly wherever the entry candle is the same: 86 journal and 1,172 rebuilt trades, 0 mismatches.
- **Plan.**
  - The stop is production's frozen_plan: the zone-break close plus STP's stop buffer at the fill.
  - Destinations are the original recommendation's, judged on the chart (bid) price as production does.
  - The stop is on IG's side: a SELL's on the ask, a BUY's on the bid.
  - Horizon: 5 trading days (1,440 five-minute candles). The last journal recommendations have a shorter horizon, because data ends 11 Dec 21:00 UTC.
- **Excursions and races** are on the exit side: a BUY on the bid, a SELL on the ask, i.e. what closing would get.
  - "+X before −X": the first side reached.
  - When one candle reaches both sides the race is ambiguous. It is counted as lost (conservative) and also as won.
- **Matched baseline.** Every 5-minute candle of the same sample, entered at its executable open in the same direction, with the same measures.
  - Each recommendation is matched by UK hour and by volatility quintile (mean high-low of the 12 previous five-minute candles). A stratum with fewer than 30 candles falls back to the hour only.
  - 95% intervals come from a day-clustered bootstrap (1,000 resamples), because recommendations on the same day are not independent.
- **Level test.** Each recommendation's own risk and primary distance are applied to up to 300 matched random entries.
- **"Hold".** The fill held to the original stop or the primary only: no session close, no break-even, no STP exits. A candle reaching both counts as the stop. Pips include the spread at the exit.
- **Intrabar uncertainty.** No genuine IG ticks exist for these dates. The tick log is new with f8760c0, and the vendor tick archive ends 31 March and is not IG. Ordering is therefore bounded from 5-minute candles.
  - Races: ambiguous cases are 0–3 per distance per sample. Counting them as won moves an edge by at most 2.3 points (journal BUYs, ±10). Most move by 0.0–0.5. No conclusion changes.
  - Destination against stop: 0–10 ambiguous per sample (Phase 3 table).
- **Phase 4 consistency.** A group is "consistent" when its hold expectancy in R is above (▲) or below (▼) its own sample's average in all four samples, with at least 10 recommendations in each. Zone-width and primary-distance bands are dev tertiles. Nothing was chosen from later samples.

## Phase 1: directional accuracy (summary)

| Sample | Reached | Race ±10: STP / baseline / edge (95% CI) | Race ±20 | Race ±50 | Move 60 min: diff (CI) | Move 240 min: diff (CI) |
|---|---:|---|---|---|---|---|
| dev | 630 | 39% / 40% / −1.3 (−4.2 to +1.5) | 43% / 45% / −1.2 (−4.0 to +1.3) | 49% / 48% / +0.9 (−2.5 to +4.1) | −0.5 (−1.1 to +0.1) | +0.2 (−1.1 to +1.7) |
| val1 | 700 | 39% / 39% / −0.2 (−3.1 to +2.8) | 44% / 44% / −0.2 (−3.7 to +2.9) | 51% / 49% / +2.5 (−0.5 to +5.5) | −0.4 (−1.0 to +0.2) | +0.1 (−1.0 to +1.2) |
| genuine | 234 | 42% / 38% / +3.4 (−1.2 to +8.3) | 50% / 46% / +4.9 (−0.1 to +10.7) | 53% / 53% / +0.5 (−6.4 to +6.8) | +0.1 (−0.9 to +1.0) | +0.4 (−1.6 to +2.3) |
| journal | 105 | 45% / 39% / +5.6 (−4.6 to +15.8) | 51% / 46% / +4.8 (−5.2 to +16.5) | 51% / 52% / −0.7 (−9.0 to +8.6) | +0.3 (−1.6 to +2.2) | +2.7 (−1.1 to +7.4) |

- **BUY and SELL** are in the full tables. The genuine-price SELLs look better (race ±20 +8.2, CI −4.6 to +19.6), but dev SELLs are worse than the baseline (−3.5 at ±20; −4.7 at ±5, CI −9.5 to −0.2). The direction effect is not stable.
- **Baselines below 50%** come from the spread: the exit side has to travel the spread further to win.
- **Recommendations never reaching their zone:** 156 / 167 / 60 / 41.

## Phase 2: stop accuracy (summary)

| Sample | Reached | Stop before the primary | Stops (5 days) | Hourly close beyond the zone break before the stop | Confirmed in the stop's hour or the next 4 h | Broker stop only | Primary within 24 h after the stop: broker-only / confirmed | Beyond the stop before back at the fill: median / p90 |
|---|---:|---:|---:|---:|---:|---:|---|---|
| dev | 630 | 350 (56%) | 592 | 63 | 449 | 80 (14%) | 89% / 62% | 10.1 / 67.6 |
| val1 | 700 | 408 (58%) | 643 | 105 | 422 | 116 (18%) | 93% / 57% | 7.5 / 54.0 |
| genuine | 234 | 132 (56%) | 213 | 24 | 157 | 32 (15%) | 91% / 54% | 12.2 / 135.3 |
| journal | 105 | 61 (58%) | 97 | 13 | 61 | 23 (24%) | 96% / 57% | 8.3 / 134.8 |

- **"Stops (5 days)"** counts every stop within the horizon, including after the primary.
- **What the broker-only figure means.** About one stop in six is a broker-stop failure: a wick through the stop without an hourly close beyond STP's invalidation. Price then usually reaches the primary within a day.
- **Why that isn't a stop-placement edge.** The stop is the zone-break level (3 pips beyond the zone) plus STP's buffer, a median of 11–13 pips from the fill. The primary is about 10 pips away, so nearby levels are often revisited after any stop. More decisively, random entries with the same stop and primary distances do as well as STP (table below).
- **No sign the stops are too tight in a way STP's structure could fix:** a stop at STP's structural level is not hit less often than one at the same distance from a random entry.

| Sample | Primary before the stop: STP / random same distances / diff (CI) | Hold pips: STP / random / diff (CI) |
|---|---|---|
| dev | 45% / 45% / −0.8 (−3.8 to +2.1) | −2.6 / −2.4 / −0.2 (−1.3 to +0.8) |
| val1 | 42% / 44% / −1.5 (−4.7 to +1.6) | −2.9 / −2.4 / −0.5 (−1.3 to +0.4) |
| genuine | 44% / 47% / −2.5 (−7.6 to +3.0) | −2.7 / −2.2 / −0.5 (−1.8 to +0.9) |
| journal | 42% / 41% / +0.6 (−8.4 to +10.7) | −1.0 / −2.1 / +1.1 (−1.7 to +5.2) |

## Phase 3: target accuracy (summary)

| Sample | Intermediate before the stop | Primary before the stop | Extended before the stop | Primary within 5 days (any) | Median share of the primary distance reached before the stop | Stopped after reaching ≥ 50% of the primary distance | Stopped after ≥ 1R |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev | 51% | 44% | 26% | 91% | 79% | 97 of 350 | 43 of 350 |
| val1 | 49% | 42% | 23% | 89% | 63% | 93 of 408 | 43 of 408 |
| genuine | 53% | 44% | 28% | 89% | 83% | 44 of 132 | 17 of 132 |
| journal | 54% | 42% | 18% | 86% | 83% | 19 of 61 | 9 of 61 |

The intermediate and primary are often only 8–14 pips away and are frequently reached. They are reached about as often as the same distances from a random entry, so they carry no information. The extended destinations (median 25–35 pips) are reached before the stop in about a quarter of cases.

**Trade management vs holding** (b00c72b's immediate-entry trades, same fills):

| Sample | Compared | Managed | Hold to stop/primary | Break-even exits: managed / hold | 20:30 close: managed / hold | Take profit (extended / half at primary): managed / hold |
|---|---:|---:|---:|---|---|---|
| dev | 420 | −687.5 | −1,115.9 | +325.3 / +561.9 | +171.8 / −216.0 | +928.8 / +573.4 |
| val1 | 453 | −739.8 | −1,110.6 | +321.7 / +504.3 | +177.0 / −201.5 | +702.6 / +404.9 |
| genuine | 156 | −248.5 | −493.0 | +82.4 / +55.9 | +76.8 / +9.6 | +283.1 / +164.4 |
| journal | 68 | −54.3 | −53.9 | +22.6 / +86.1 | +31.4 / +8.3 | +200.3 / +156.1 |

Losing trades: 248 / 274 / 86 / 42, with a median MFE before the loss of 2.3 / 1.9 / 2.6 / 1.9 pips. Management is not turning winners into losers; the losers were rarely winning.

## Phase 4: recommendation quality

Groups whose hold expectancy is above or below their sample's average in all four samples:

- **▼ Countertrend reversal:** −0.25 / −0.34 / −0.38 / −0.39 R; n = 149 / 223 / 66 / 19.
- **▼ Against STP's dominant 4-hour direction:** −0.25 / −0.33 / −0.37 / −0.40 R; n = 128 / 203 / 53 / 16.
- **▼ Market condition INDETERMINATE:** −0.36 / −0.39 / −0.34 / −0.36 R; n = 86 / 70 / 25 / 14.
- **▼ Fill 17:00–24:00 UK:** −0.42 / −0.51 / −0.57 / −0.87 R; n = 144 / 174 / 50 / 13. Most of these are outside the 06:00–20:30 trading window.
- **▲ Fill 00:00–06:00 UK:** −0.18 / −0.20 / 0.00 / +0.17 R; n = 159 / 184 / 59 / 31. It is negative or zero in three of four samples, and outside STP structural's trading hours.
- **▼ 4–9 earlier tests of the zone:** −0.33 / −0.49 / −0.28 / −0.19 R.
- **Artefacts, not findings:** "Major" class and "daily/weekly level in the zone" are flagged only because almost every recommendation has them (the other group has 0–11).

What the breakdown also shows:

- **No group is positive in all four samples.** Every group with at least 10 recommendations in each sample loses in dev and val1.
- **These measures don't distinguish good from bad recommendations.** Direction, zone width, confluence (3 vs 4+ families), reachability, distance to the primary and planned reward:risk change sign or rank between samples. Their race edges against the baseline wander across zero.
- **Zone tests.** The D-8 key at the first interaction is test 1 for 99% (1,159 of 1,172 rebuilt trades, 85 of 86 journal). Second and later D-8 tests cannot be assessed from first interactions. The planner's own zone-test count is shown instead.
- **Excluding the weak groups isn't proposed.** The brief rules out optimisation, and no remaining group has a positive expectancy in every sample.

## Conclusion

STP does not predict GBPUSD direction better than the market itself, matched for time of day and volatility. That holds across 1,669 recommendations in four chronological samples, two of them on genuine IG bid/ask (339 recommendations, 105 of them actually published). Its entry zones, stops and primary destinations perform like the same distances placed at random. The plans set the primary nearer than the stop, so a no-edge direction call loses about a quarter of the risk per recommendation, and the spread adds to that. Execution and trade management are not the cause: they reduce the loss slightly.

There is not enough evidence of a predictive edge to justify further STP execution or management development. A further phase would need a source of directional information that STP's current inputs don't provide.

## Full tables

## Samples

| Sample | Recommendations | Reached the zone (executable) | Never reached | BUY reached | SELL reached |
|---|---:|---:|---:|---:|---:|
| Rebuilt, estimated spread, 22 Mar–30 Jun | 786 | 630 | 156 | 324 | 306 |
| Rebuilt, estimated spread, 1 Jul–24 Oct | 867 | 700 | 167 | 351 | 349 |
| Rebuilt, genuine bid/ask, 25 Oct–4 Dec | 294 | 234 | 60 | 97 | 137 |
| Published (journal), genuine bid/ask, 18 Nov–11 Dec | 146 | 105 | 41 | 40 | 65 |

## Phase 1 — directional accuracy

### Races: +X pips before −X pips (exit side), share won; STP vs the matched baseline (conservative: a candle reaching both counts as lost)

**Rebuilt, estimated spread, 22 Mar–30 Jun**

| Dir | X | n | STP | Baseline | Edge (pp) | 95% CI (pp) | Edge if ambiguous = won (pp) | Ambiguous |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 5 | 630 | 33% | 34% | -1.1 | -4.0 to +1.7 | -2.2 | 3 |
| All | 10 | 630 | 39% | 40% | -1.3 | -4.2 to +1.5 | -1.5 | 1 |
| All | 15 | 630 | 42% | 42% | -0.1 | -3.0 to +2.8 | -0.2 | 0 |
| All | 20 | 630 | 43% | 45% | -1.2 | -4.0 to +1.3 | -1.3 | 0 |
| All | 30 | 630 | 47% | 47% | -0.7 | -3.8 to +2.1 | -0.7 | 0 |
| All | 40 | 629 | 48% | 48% | -0.3 | -3.0 to +2.3 | -0.3 | 0 |
| All | 50 | 620 | 49% | 48% | +0.9 | -2.5 to +4.1 | +0.9 | 0 |
| BUY | 5 | 324 | 35% | 33% | +2.3 | -2.6 to +7.4 | +1.2 | 2 |
| BUY | 10 | 324 | 38% | 38% | -0.4 | -5.9 to +5.2 | -0.6 | 0 |
| BUY | 15 | 324 | 41% | 39% | +1.9 | -3.9 to +7.5 | +1.8 | 0 |
| BUY | 20 | 324 | 42% | 41% | +0.9 | -5.9 to +7.5 | +0.8 | 0 |
| BUY | 30 | 324 | 47% | 45% | +1.7 | -6.2 to +9.3 | +1.7 | 0 |
| BUY | 40 | 324 | 48% | 47% | +1.5 | -6.8 to +10.2 | +1.5 | 0 |
| BUY | 50 | 318 | 50% | 47% | +2.6 | -5.6 to +11.7 | +2.6 | 0 |
| SELL | 5 | 306 | 31% | 36% | -4.7 | -9.5 to -0.2 | -5.9 | 1 |
| SELL | 10 | 306 | 41% | 43% | -2.3 | -8.4 to +3.3 | -2.3 | 1 |
| SELL | 15 | 306 | 43% | 46% | -2.2 | -8.2 to +3.9 | -2.3 | 0 |
| SELL | 20 | 306 | 45% | 49% | -3.5 | -10.5 to +3.8 | -3.5 | 0 |
| SELL | 30 | 306 | 46% | 50% | -3.3 | -10.8 to +4.2 | -3.3 | 0 |
| SELL | 40 | 305 | 47% | 50% | -2.3 | -11.2 to +6.3 | -2.3 | 0 |
| SELL | 50 | 302 | 48% | 49% | -1.0 | -10.8 to +8.3 | -1.0 | 0 |

**Rebuilt, estimated spread, 1 Jul–24 Oct**

| Dir | X | n | STP | Baseline | Edge (pp) | 95% CI (pp) | Edge if ambiguous = won (pp) | Ambiguous |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 5 | 700 | 36% | 35% | +1.3 | -1.6 to +4.4 | +1.0 | 2 |
| All | 10 | 700 | 39% | 39% | -0.2 | -3.1 to +2.8 | -0.4 | 1 |
| All | 15 | 700 | 42% | 41% | +0.5 | -2.3 to +3.2 | +0.4 | 1 |
| All | 20 | 700 | 44% | 44% | -0.2 | -3.7 to +2.9 | -0.3 | 0 |
| All | 30 | 700 | 47% | 46% | +0.4 | -2.5 to +3.9 | +0.4 | 0 |
| All | 40 | 700 | 48% | 48% | +0.3 | -3.1 to +3.6 | +0.3 | 0 |
| All | 50 | 684 | 51% | 49% | +2.5 | -0.5 to +5.5 | +2.5 | 0 |
| BUY | 5 | 351 | 38% | 35% | +3.1 | -2.6 to +8.7 | +3.0 | 2 |
| BUY | 10 | 351 | 38% | 39% | -0.1 | -5.1 to +5.1 | -0.2 | 1 |
| BUY | 15 | 351 | 41% | 42% | -1.1 | -7.1 to +4.9 | -1.1 | 1 |
| BUY | 20 | 351 | 43% | 44% | -0.8 | -7.4 to +5.9 | -0.9 | 0 |
| BUY | 30 | 351 | 43% | 45% | -2.0 | -9.2 to +5.9 | -2.0 | 0 |
| BUY | 40 | 351 | 45% | 47% | -2.7 | -10.5 to +5.8 | -2.7 | 0 |
| BUY | 50 | 343 | 49% | 49% | -0.3 | -9.0 to +9.2 | -0.3 | 0 |
| SELL | 5 | 349 | 34% | 34% | -0.5 | -4.6 to +4.0 | -1.0 | 0 |
| SELL | 10 | 349 | 39% | 39% | -0.3 | -5.6 to +5.2 | -0.6 | 0 |
| SELL | 15 | 349 | 43% | 41% | +2.1 | -3.5 to +7.4 | +1.9 | 0 |
| SELL | 20 | 349 | 45% | 44% | +0.4 | -5.8 to +7.7 | +0.3 | 0 |
| SELL | 30 | 349 | 50% | 48% | +2.8 | -5.2 to +11.0 | +2.8 | 0 |
| SELL | 40 | 349 | 52% | 48% | +3.3 | -5.7 to +12.6 | +3.3 | 0 |
| SELL | 50 | 341 | 53% | 48% | +5.2 | -4.0 to +14.2 | +5.2 | 0 |

**Rebuilt, genuine bid/ask, 25 Oct–4 Dec**

| Dir | X | n | STP | Baseline | Edge (pp) | 95% CI (pp) | Edge if ambiguous = won (pp) | Ambiguous |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 5 | 234 | 36% | 33% | +2.8 | -1.4 to +7.3 | +2.3 | 0 |
| All | 10 | 234 | 42% | 38% | +3.4 | -1.2 to +8.3 | +3.9 | 2 |
| All | 15 | 234 | 46% | 43% | +3.2 | -1.0 to +7.6 | +3.1 | 0 |
| All | 20 | 234 | 50% | 46% | +4.9 | -0.1 to +10.7 | +4.9 | 0 |
| All | 30 | 234 | 52% | 49% | +2.5 | -2.4 to +7.6 | +2.5 | 0 |
| All | 40 | 234 | 53% | 52% | +1.7 | -4.9 to +8.3 | +1.7 | 0 |
| All | 50 | 234 | 53% | 53% | +0.5 | -6.4 to +6.8 | +0.5 | 0 |
| BUY | 5 | 97 | 36% | 32% | +4.1 | -2.9 to +10.5 | +3.7 | 0 |
| BUY | 10 | 97 | 36% | 34% | +2.4 | -7.2 to +11.2 | +2.3 | 0 |
| BUY | 15 | 97 | 38% | 36% | +2.5 | -11.0 to +15.0 | +2.4 | 0 |
| BUY | 20 | 97 | 38% | 38% | +0.3 | -13.4 to +12.8 | +0.3 | 0 |
| BUY | 30 | 97 | 38% | 37% | +0.9 | -15.0 to +16.4 | +0.9 | 0 |
| BUY | 40 | 97 | 35% | 34% | +0.9 | -16.0 to +18.4 | +0.9 | 0 |
| BUY | 50 | 97 | 30% | 32% | -1.9 | -20.5 to +15.6 | -1.9 | 0 |
| SELL | 5 | 137 | 36% | 34% | +1.8 | -5.6 to +9.5 | +1.4 | 0 |
| SELL | 10 | 137 | 46% | 42% | +4.1 | -4.5 to +11.1 | +5.1 | 2 |
| SELL | 15 | 137 | 52% | 48% | +3.7 | -6.3 to +12.8 | +3.6 | 0 |
| SELL | 20 | 137 | 59% | 51% | +8.2 | -4.6 to +19.6 | +8.2 | 0 |
| SELL | 30 | 137 | 61% | 58% | +3.6 | -10.9 to +16.5 | +3.6 | 0 |
| SELL | 40 | 137 | 66% | 64% | +2.3 | -12.1 to +14.9 | +2.3 | 0 |
| SELL | 50 | 137 | 69% | 67% | +2.2 | -11.7 to +15.1 | +2.2 | 0 |

**Published (journal), genuine bid/ask, 18 Nov–11 Dec**

| Dir | X | n | STP | Baseline | Edge (pp) | 95% CI (pp) | Edge if ambiguous = won (pp) | Ambiguous |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 5 | 105 | 35% | 34% | +1.4 | -7.6 to +11.3 | +1.0 | 0 |
| All | 10 | 105 | 45% | 39% | +5.6 | -4.6 to +15.8 | +6.3 | 1 |
| All | 15 | 105 | 45% | 43% | +1.3 | -7.6 to +12.3 | +1.8 | 1 |
| All | 20 | 104 | 51% | 46% | +4.8 | -5.2 to +16.5 | +4.5 | 0 |
| All | 30 | 104 | 52% | 50% | +2.4 | -5.9 to +11.8 | +2.4 | 0 |
| All | 40 | 104 | 51% | 52% | -1.4 | -9.1 to +8.5 | -1.4 | 0 |
| All | 50 | 103 | 51% | 52% | -0.7 | -9.0 to +8.6 | -0.7 | 0 |
| BUY | 5 | 40 | 35% | 34% | +0.9 | -15.8 to +16.3 | +0.7 | 0 |
| BUY | 10 | 40 | 48% | 35% | +12.6 | -8.8 to +30.8 | +14.9 | 1 |
| BUY | 15 | 40 | 45% | 39% | +6.1 | -15.3 to +26.5 | +8.1 | 1 |
| BUY | 20 | 40 | 55% | 44% | +11.0 | -14.9 to +32.9 | +11.0 | 0 |
| BUY | 30 | 40 | 48% | 40% | +7.6 | -22.1 to +33.6 | +7.6 | 0 |
| BUY | 40 | 40 | 32% | 35% | -2.6 | -28.0 to +24.7 | -2.6 | 0 |
| BUY | 50 | 40 | 20% | 29% | -9.3 | -24.8 to +8.6 | -9.3 | 0 |
| SELL | 5 | 65 | 35% | 34% | +1.6 | -9.1 to +12.0 | +1.1 | 0 |
| SELL | 10 | 65 | 43% | 42% | +1.3 | -9.2 to +12.3 | +1.1 | 0 |
| SELL | 15 | 65 | 45% | 46% | -1.7 | -14.0 to +13.5 | -2.1 | 0 |
| SELL | 20 | 64 | 48% | 47% | +1.0 | -16.1 to +18.3 | +0.5 | 0 |
| SELL | 30 | 64 | 55% | 56% | -0.9 | -21.2 to +18.8 | -0.9 | 0 |
| SELL | 40 | 64 | 62% | 63% | -0.7 | -24.3 to +22.9 | -0.7 | 0 |
| SELL | 50 | 63 | 71% | 67% | +4.7 | -17.2 to +23.8 | +4.7 | 0 |

### Movement after 15–240 minutes (exit-side close minus fill, pips in the recommended direction)

**Rebuilt, estimated spread, 22 Mar–30 Jun**

| Dir | Minutes | n | STP mean | Baseline mean | Difference | 95% CI | STP share up | Baseline share up |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 15 | 630 | -1.9 | -1.7 | -0.2 | -0.7 to 0.4 | 38% | 36% |
| All | 30 | 630 | -2.1 | -1.7 | -0.4 | -0.9 to 0.1 | 37% | 39% |
| All | 60 | 628 | -2.1 | -1.6 | -0.5 | -1.1 to 0.1 | 41% | 42% |
| All | 120 | 626 | -1.6 | -1.6 | 0.0 | -0.9 to 1.0 | 43% | 44% |
| All | 240 | 615 | -1.3 | -1.6 | 0.2 | -1.1 to 1.7 | 46% | 46% |
| BUY | 15 | 324 | -1.3 | -1.7 | 0.4 | -0.4 to 1.2 | 38% | 35% |
| BUY | 30 | 324 | -1.2 | -1.7 | 0.4 | -0.5 to 1.3 | 40% | 39% |
| BUY | 60 | 323 | -1.8 | -1.5 | -0.3 | -1.5 to 0.8 | 42% | 41% |
| BUY | 120 | 322 | -1.3 | -1.4 | 0.1 | -1.5 to 1.7 | 45% | 43% |
| BUY | 240 | 316 | -1.2 | -1.2 | -0.0 | -2.8 to 3.0 | 47% | 44% |
| SELL | 15 | 306 | -2.4 | -1.7 | -0.7 | -1.6 to 0.1 | 37% | 36% |
| SELL | 30 | 306 | -2.9 | -1.7 | -1.2 | -2.2 to -0.3 | 35% | 40% |
| SELL | 60 | 305 | -2.4 | -1.8 | -0.7 | -1.8 to 0.5 | 39% | 42% |
| SELL | 120 | 304 | -1.9 | -1.9 | -0.0 | -1.9 to 2.1 | 40% | 45% |
| SELL | 240 | 299 | -1.5 | -2.0 | 0.5 | -2.1 to 3.7 | 45% | 47% |

**Rebuilt, estimated spread, 1 Jul–24 Oct**

| Dir | Minutes | n | STP mean | Baseline mean | Difference | 95% CI | STP share up | Baseline share up |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 15 | 700 | -1.9 | -1.7 | -0.2 | -0.5 to 0.1 | 32% | 33% |
| All | 30 | 700 | -1.9 | -1.7 | -0.3 | -0.7 to 0.2 | 35% | 37% |
| All | 60 | 699 | -2.1 | -1.6 | -0.4 | -1.0 to 0.2 | 38% | 40% |
| All | 120 | 693 | -2.1 | -1.6 | -0.5 | -1.3 to 0.4 | 41% | 42% |
| All | 240 | 683 | -1.6 | -1.8 | 0.1 | -1.0 to 1.2 | 42% | 44% |
| BUY | 15 | 351 | -1.9 | -1.8 | -0.1 | -0.6 to 0.4 | 32% | 32% |
| BUY | 30 | 351 | -1.7 | -1.7 | -0.0 | -0.7 to 0.7 | 36% | 37% |
| BUY | 60 | 351 | -1.8 | -1.6 | -0.3 | -1.1 to 0.6 | 40% | 40% |
| BUY | 120 | 349 | -2.2 | -1.5 | -0.7 | -2.1 to 0.6 | 42% | 42% |
| BUY | 240 | 342 | -2.3 | -1.6 | -0.7 | -2.6 to 1.5 | 40% | 43% |
| SELL | 15 | 349 | -2.0 | -1.7 | -0.3 | -0.8 to 0.2 | 32% | 33% |
| SELL | 30 | 349 | -2.2 | -1.7 | -0.5 | -1.1 to 0.2 | 33% | 37% |
| SELL | 60 | 348 | -2.3 | -1.7 | -0.6 | -1.6 to 0.4 | 36% | 40% |
| SELL | 120 | 344 | -1.9 | -1.7 | -0.2 | -1.5 to 1.2 | 41% | 42% |
| SELL | 240 | 341 | -1.0 | -1.9 | 0.9 | -1.2 to 3.1 | 45% | 44% |

**Rebuilt, genuine bid/ask, 25 Oct–4 Dec**

| Dir | Minutes | n | STP mean | Baseline mean | Difference | 95% CI | STP share up | Baseline share up |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 15 | 234 | -1.8 | -1.7 | -0.1 | -0.7 to 0.4 | 32% | 34% |
| All | 30 | 234 | -1.4 | -1.7 | 0.4 | -0.3 to 1.1 | 42% | 39% |
| All | 60 | 234 | -1.7 | -1.8 | 0.1 | -0.9 to 1.0 | 42% | 40% |
| All | 120 | 233 | -1.4 | -1.4 | 0.0 | -1.3 to 1.1 | 44% | 43% |
| All | 240 | 230 | -0.9 | -1.3 | 0.4 | -1.6 to 2.3 | 50% | 45% |
| BUY | 15 | 97 | -1.5 | -1.6 | 0.2 | -0.6 to 0.9 | 30% | 33% |
| BUY | 30 | 97 | -1.5 | -1.9 | 0.4 | -0.7 to 1.4 | 39% | 38% |
| BUY | 60 | 97 | -2.8 | -2.3 | -0.4 | -2.3 to 1.2 | 35% | 38% |
| BUY | 120 | 96 | -4.6 | -2.7 | -1.9 | -5.1 to 0.7 | 39% | 39% |
| BUY | 240 | 95 | -7.3 | -4.3 | -3.0 | -9.2 to 2.4 | 43% | 39% |
| SELL | 15 | 137 | -2.0 | -1.7 | -0.3 | -1.2 to 0.5 | 34% | 34% |
| SELL | 30 | 137 | -1.3 | -1.6 | 0.4 | -0.8 to 1.3 | 44% | 39% |
| SELL | 60 | 137 | -0.9 | -1.3 | 0.5 | -1.4 to 2.2 | 47% | 41% |
| SELL | 120 | 137 | 0.9 | -0.5 | 1.4 | -1.5 to 4.0 | 48% | 46% |
| SELL | 240 | 135 | 3.6 | 0.8 | 2.8 | -2.6 to 8.0 | 55% | 50% |

**Published (journal), genuine bid/ask, 18 Nov–11 Dec**

| Dir | Minutes | n | STP mean | Baseline mean | Difference | 95% CI | STP share up | Baseline share up |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| All | 15 | 105 | -1.2 | -1.7 | 0.5 | -0.5 to 1.7 | 42% | 34% |
| All | 30 | 105 | -1.2 | -1.5 | 0.4 | -1.4 to 1.8 | 41% | 39% |
| All | 60 | 105 | -1.1 | -1.4 | 0.3 | -1.6 to 2.2 | 40% | 41% |
| All | 120 | 105 | -0.4 | -1.1 | 0.7 | -2.1 to 3.7 | 46% | 44% |
| All | 240 | 105 | 1.6 | -1.1 | 2.7 | -1.1 to 7.4 | 49% | 46% |
| BUY | 15 | 40 | -2.1 | -1.8 | -0.3 | -1.5 to 0.8 | 40% | 32% |
| BUY | 30 | 40 | -2.1 | -1.9 | -0.2 | -1.3 to 0.6 | 32% | 37% |
| BUY | 60 | 40 | -3.1 | -2.2 | -0.9 | -3.8 to 1.9 | 28% | 38% |
| BUY | 120 | 40 | -3.9 | -3.4 | -0.5 | -4.7 to 3.3 | 40% | 38% |
| BUY | 240 | 40 | -6.8 | -5.9 | -0.9 | -8.2 to 5.5 | 38% | 38% |
| SELL | 15 | 65 | -0.6 | -1.6 | 1.0 | -0.6 to 2.8 | 43% | 36% |
| SELL | 30 | 65 | -0.6 | -1.3 | 0.7 | -2.2 to 3.4 | 46% | 40% |
| SELL | 60 | 65 | 0.2 | -0.9 | 1.1 | -1.8 to 4.2 | 48% | 44% |
| SELL | 120 | 65 | 1.8 | 0.3 | 1.5 | -3.3 to 6.9 | 49% | 48% |
| SELL | 240 | 65 | 6.8 | 1.9 | 4.9 | -2.1 to 13.9 | 55% | 50% |

### MFE and MAE (exit side, pips)

| Sample | Dir | n | MFE 240 min median | MAE 240 min median | MFE 240 mean (baseline) | MAE 240 mean (baseline) | MFE 1 day median | MAE 1 day median | MFE−MAE 1 day mean vs baseline |
|---|---|---:|---:|---:|---|---|---:|---:|---|
| dev | All | 630 | 10.1 | 15.0 | 15.6 (15.9) | 18.6 (19.5) | 32.8 | 38.3 | -4.9 vs -3.4 |
| dev | BUY | 324 | 9.8 | 15.0 | 15.5 (16.0) | 18.5 (19.8) | 32.3 | 38.1 | -4.9 vs -5.1 |
| dev | SELL | 306 | 10.3 | 15.0 | 15.7 (15.8) | 18.7 (19.2) | 34.6 | 38.7 | -4.9 vs -1.6 |
| val1 | All | 700 | 7.8 | 12.6 | 11.4 (11.5) | 15.3 (15.4) | 23.4 | 28.4 | -4.6 vs -3.9 |
| val1 | BUY | 351 | 7.8 | 12.5 | 11.6 (11.5) | 15.6 (15.0) | 22.1 | 31.5 | -4.4 vs -2.2 |
| val1 | SELL | 349 | 7.4 | 12.6 | 11.3 (11.4) | 15.1 (15.7) | 23.9 | 25.2 | -4.8 vs -5.7 |
| genuine | All | 234 | 10.2 | 12.6 | 13.7 (13.0) | 17.0 (16.4) | 34.9 | 32.1 | -2.0 vs -1.2 |
| genuine | BUY | 97 | 6.8 | 15.6 | 10.9 (11.5) | 20.3 (18.0) | 20.2 | 48.9 | -26.2 vs -15.9 |
| genuine | SELL | 137 | 12.8 | 11.2 | 15.6 (14.0) | 14.6 (15.3) | 42.9 | 22.7 | 15.1 vs 9.2 |
| journal | All | 105 | 8.7 | 11.0 | 14.6 (14.2) | 15.4 (17.6) | 31.6 | 29.2 | 3.4 vs -0.4 |
| journal | BUY | 40 | 6.6 | 10.1 | 10.1 (11.0) | 16.5 (18.9) | 20.8 | 41.7 | -25.8 vs -20.2 |
| journal | SELL | 65 | 10.7 | 11.9 | 17.4 (16.2) | 14.7 (16.8) | 43.5 | 23.9 | 21.4 vs 11.8 |

## Phase 2 — stop accuracy

Stop = production's frozen_plan stop (the zone-break close + STP's stop buffer). Horizon: 5 trading days (1,440 five-minute candles) from the fill.

| Sample | Dir | Reached | Stop hit (5 days) | Stop before primary | Primary later (after the stop, 5 days) | Primary within 24 h of the stop | Extended later | Beyond the stop before back to the fill: median / p75 / p90 | Back to the fill | Hourly close beyond the zone break first (before the stop) | Confirmed in the stop's hour or the next 4 h | Not confirmed (broker stop only) | of which primary later | 4-hour structure break within 5 days |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| dev | All | 630 | 592 (94%) | 350 (56%) | 497 (84%) | 389 (66%) | 409/564 | 10.1 / 29.3 / 67.6 | 550 (93%) | 63 (11%) | 449 (76%) | 80 (14%) | 77/80 | 268 (45%) |
| dev | BUY | 324 | 306 (94%) | 179 (55%) | 258 (84%) | 202 (66%) | 216/293 | 11.7 / 35.0 / 84.8 | 279 (91%) | 49 (16%) | 222 (73%) | 35 (11%) | 34/35 | 131 (43%) |
| dev | SELL | 306 | 286 (93%) | 171 (56%) | 239 (84%) | 187 (65%) | 193/271 | 9.0 / 23.2 / 57.2 | 271 (95%) | 14 (5%) | 227 (79%) | 45 (16%) | 43/45 | 137 (48%) |
| val1 | All | 700 | 643 (92%) | 408 (58%) | 532 (83%) | 406 (63%) | 421/612 | 7.5 / 22.1 / 54.0 | 603 (94%) | 105 (16%) | 422 (66%) | 116 (18%) | 112/116 | 324 (50%) |
| val1 | BUY | 351 | 323 (92%) | 204 (58%) | 265 (82%) | 205 (63%) | 215/310 | 8.2 / 25.9 / 70.4 | 295 (91%) | 59 (18%) | 216 (67%) | 48 (15%) | 46/48 | 144 (45%) |
| val1 | SELL | 349 | 320 (92%) | 204 (58%) | 267 (83%) | 201 (63%) | 206/302 | 6.2 / 18.0 / 37.0 | 308 (96%) | 46 (14%) | 206 (64%) | 68 (21%) | 66/68 | 180 (56%) |
| genuine | All | 234 | 213 (91%) | 132 (56%) | 169 (79%) | 127 (60%) | 123/188 | 12.2 / 47.2 / 135.3 | 184 (86%) | 24 (11%) | 157 (74%) | 32 (15%) | 32/32 | 114 (54%) |
| genuine | BUY | 97 | 94 (97%) | 64 (66%) | 58 (62%) | 40 (43%) | 45/93 | 29.8 / 101.1 / 168.8 | 71 (76%) | 16 (17%) | 74 (79%) | 4 (4%) | 4/4 | 74 (79%) |
| genuine | SELL | 137 | 119 (87%) | 68 (50%) | 111 (93%) | 87 (73%) | 78/95 | 8.9 / 25.6 / 63.6 | 113 (95%) | 8 (7%) | 83 (70%) | 28 (24%) | 28/28 | 40 (34%) |
| journal | All | 105 | 97 (92%) | 61 (58%) | 72 (74%) | 64 (66%) | 47/77 | 8.3 / 40.6 / 134.8 | 82 (85%) | 13 (13%) | 61 (63%) | 23 (24%) | 22/23 | 64 (66%) |
| journal | BUY | 40 | 40 (100%) | 27 (68%) | 15 (38%) | 13 (32%) | 10/40 | 23.7 / 134.8 / 153.4 | 25 (62%) | 10 (25%) | 24 (60%) | 6 (15%) | 5/6 | 40 (100%) |
| journal | SELL | 65 | 57 (88%) | 34 (52%) | 57 (100%) | 51 (89%) | 37/37 | 7.1 / 14.6 / 40.6 | 57 (100%) | 3 (5%) | 37 (65%) | 17 (30%) | 17/17 | 24 (42%) |

### After the stop: the primary within 24 hours, confirmed vs not confirmed

| Sample | Dir | Not confirmed | Primary within 24 h | Confirmed (incl. before the stop) | Primary within 24 h |
|---|---|---:|---:|---:|---:|
| dev | All | 80 | 71 (89%) | 512 | 318 (62%) |
| dev | BUY | 35 | 32 (91%) | 271 | 170 (63%) |
| dev | SELL | 45 | 39 (87%) | 241 | 148 (61%) |
| val1 | All | 116 | 108 (93%) | 527 | 298 (57%) |
| val1 | BUY | 48 | 46 (96%) | 275 | 159 (58%) |
| val1 | SELL | 68 | 62 (91%) | 252 | 139 (55%) |
| genuine | All | 32 | 29 (91%) | 181 | 98 (54%) |
| genuine | BUY | 4 | 3 (75%) | 90 | 37 (41%) |
| genuine | SELL | 28 | 26 (93%) | 91 | 61 (67%) |
| journal | All | 23 | 22 (96%) | 74 | 42 (57%) |
| journal | BUY | 6 | 5 (83%) | 34 | 8 (24%) |
| journal | SELL | 17 | 17 (100%) | 40 | 34 (85%) |

### STP's stop and primary vs the same distances from matched random entries

Each reached recommendation with a primary ahead: its own risk (fill to stop) and primary distance, applied to up to 300 baseline entries of the same sample, UK hour, volatility quintile and direction (5-minute candle opens). Primary first = primary before the stop (a candle reaching both = the stop; 5 days). Hold pips = the stop or the primary, as Phase 3's hold.

| Sample | Dir | n | STP primary first | Random entries, same distances | Difference (pp) | 95% CI (pp) | STP hold pips | Random hold pips | Difference | 95% CI |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| dev | All | 614 | 45% | 45% | -0.8 | -3.8 to +2.1 | -2.6 | -2.4 | -0.2 | -1.3 to 0.8 |
| dev | BUY | 319 | 44% | 44% | +0.0 | -5.1 to +5.3 | -2.9 | -3.0 | 0.0 | -1.7 to 1.8 |
| dev | SELL | 295 | 45% | 47% | -1.8 | -6.1 to +2.7 | -2.2 | -1.7 | -0.5 | -2.0 to 1.1 |
| val1 | All | 685 | 42% | 44% | -1.5 | -4.7 to +1.6 | -2.9 | -2.4 | -0.5 | -1.3 to 0.4 |
| val1 | BUY | 346 | 42% | 43% | -0.8 | -6.7 to +4.6 | -2.7 | -2.5 | -0.2 | -1.6 to 1.4 |
| val1 | SELL | 339 | 42% | 44% | -2.2 | -7.2 to +2.3 | -3.2 | -2.3 | -0.8 | -2.0 to 0.5 |
| genuine | All | 231 | 44% | 47% | -2.5 | -7.6 to +3.0 | -2.7 | -2.2 | -0.5 | -1.8 to 0.9 |
| genuine | BUY | 97 | 34% | 40% | -5.7 | -16.2 to +5.7 | -4.9 | -3.5 | -1.4 | -3.7 to 0.8 |
| genuine | SELL | 134 | 51% | 52% | -0.1 | -8.2 to +8.0 | -1.1 | -1.4 | 0.2 | -1.8 to 2.6 |
| journal | All | 105 | 42% | 41% | +0.6 | -8.4 to +10.7 | -1.0 | -2.1 | 1.1 | -1.7 to 5.2 |
| journal | BUY | 40 | 32% | 37% | -4.3 | -21.2 to +17.0 | -3.6 | -3.5 | -0.1 | -5.5 to 7.8 |
| journal | SELL | 65 | 48% | 44% | +3.6 | -5.1 to +15.2 | 0.6 | -1.3 | 1.9 | -1.3 to 5.5 |

### Stop size

| Sample | n | Risk (fill to stop) median / p25 / p75, pips | Zone width median | Fill to zone-break close median | Primary distance median | Planned reward:risk (primary) median |
|---|---:|---|---:|---:|---:|---:|
| dev | 630 | 13.3 / 9.8 / 16.9 | 11.0 | 8.6 | 11.4 | 0.98 |
| val1 | 700 | 11.3 / 9.0 / 14.1 | 8.6 | 7.4 | 9.8 | 0.92 |
| genuine | 234 | 11.9 / 9.4 / 14.9 | 9.6 | 7.7 | 9.7 | 0.89 |
| journal | 105 | 12.7 / 9.9 / 16.1 | 10.0 | 9.3 | 13.6 | 1.37 |

## Phase 3 — target accuracy

Destinations on the chart (bid) price. 'Before the stop': reached in an earlier candle than the stop (a candle reaching both is counted as the stop). 'Within 5 days': at any time in the horizon, stop or not.

| Sample | Dir | Destination | With this destination | Already beyond at the fill | Reached before the stop | Ambiguous with the stop | Reached within 5 days | Median share of the distance reached before the stop | Distance median (pips) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| dev | All | intermediate | 630 | 0 | 319 (51%) | 3 | 590 (94%) | 100% | 9.1 |
| dev | All | primary | 630 | 0 | 280 (44%) | 3 | 571 (91%) | 79% | 11.4 |
| dev | All | extended | 602 | 0 | 158 (26%) | 0 | 485 (81%) | 31% | 29.0 |
| dev | BUY | intermediate | 324 | 0 | 168 (52%) | 0 | 306 (94%) | 100% | 8.7 |
| dev | BUY | primary | 324 | 0 | 145 (45%) | 0 | 296 (91%) | 79% | 10.5 |
| dev | BUY | extended | 311 | 0 | 86 (28%) | 0 | 255 (82%) | 31% | 27.4 |
| dev | SELL | intermediate | 306 | 0 | 151 (49%) | 3 | 284 (93%) | 95% | 9.5 |
| dev | SELL | primary | 306 | 0 | 135 (44%) | 3 | 275 (90%) | 79% | 12.4 |
| dev | SELL | extended | 291 | 0 | 72 (25%) | 0 | 230 (79%) | 31% | 30.5 |
| val1 | All | intermediate | 700 | 0 | 346 (49%) | 10 | 656 (94%) | 97% | 7.8 |
| val1 | All | primary | 700 | 0 | 292 (42%) | 7 | 625 (89%) | 63% | 9.8 |
| val1 | All | extended | 666 | 0 | 156 (23%) | 0 | 495 (74%) | 24% | 25.0 |
| val1 | BUY | intermediate | 351 | 0 | 167 (48%) | 1 | 325 (93%) | 85% | 7.3 |
| val1 | BUY | primary | 351 | 0 | 147 (42%) | 1 | 312 (89%) | 62% | 9.1 |
| val1 | BUY | extended | 338 | 0 | 81 (24%) | 0 | 254 (75%) | 23% | 24.9 |
| val1 | SELL | intermediate | 349 | 0 | 179 (51%) | 9 | 331 (95%) | 100% | 8.4 |
| val1 | SELL | primary | 349 | 0 | 145 (42%) | 6 | 313 (90%) | 63% | 10.7 |
| val1 | SELL | extended | 328 | 0 | 75 (23%) | 0 | 241 (73%) | 27% | 25.2 |
| genuine | All | intermediate | 234 | 0 | 123 (53%) | 4 | 215 (92%) | 100% | 8.4 |
| genuine | All | primary | 234 | 0 | 102 (44%) | 3 | 208 (89%) | 83% | 9.7 |
| genuine | All | extended | 208 | 0 | 59 (28%) | 2 | 159 (76%) | 34% | 25.1 |
| genuine | BUY | intermediate | 97 | 0 | 46 (47%) | 0 | 79 (81%) | 91% | 7.8 |
| genuine | BUY | primary | 97 | 0 | 33 (34%) | 0 | 73 (75%) | 61% | 9.7 |
| genuine | BUY | extended | 96 | 0 | 19 (20%) | 0 | 56 (58%) | 21% | 27.0 |
| genuine | SELL | intermediate | 137 | 0 | 77 (56%) | 4 | 136 (99%) | 100% | 8.6 |
| genuine | SELL | primary | 137 | 0 | 69 (50%) | 3 | 135 (99%) | 100% | 9.7 |
| genuine | SELL | extended | 112 | 0 | 40 (36%) | 2 | 103 (92%) | 41% | 23.7 |
| journal | All | intermediate | 105 | 0 | 57 (54%) | 0 | 97 (92%) | 100% | 9.8 |
| journal | All | primary | 105 | 0 | 44 (42%) | 0 | 90 (86%) | 83% | 13.6 |
| journal | All | extended | 83 | 0 | 15 (18%) | 1 | 56 (67%) | 27% | 34.5 |
| journal | BUY | intermediate | 40 | 0 | 19 (48%) | 0 | 32 (80%) | 94% | 9.3 |
| journal | BUY | primary | 40 | 0 | 13 (32%) | 0 | 25 (62%) | 66% | 11.8 |
| journal | BUY | extended | 40 | 0 | 4 (10%) | 1 | 13 (32%) | 18% | 35.4 |
| journal | SELL | intermediate | 65 | 0 | 38 (58%) | 0 | 65 (100%) | 100% | 10.5 |
| journal | SELL | primary | 65 | 0 | 31 (48%) | 0 | 65 (100%) | 98% | 14.3 |
| journal | SELL | extended | 43 | 0 | 11 (26%) | 0 | 43 (100%) | 36% | 33.7 |

### Profitable movements that reversed to the stop before the primary

| Sample | Primary ahead of the fill | Stop before the primary | of which had reached ≥ 1R first | ≥ 50% of the primary distance | ≥ intermediate destination | ≥ 10 pips |
|---|---:|---:|---:|---:|---:|---:|
| dev | 630 | 350 | 43 (12%) | 97 (28%) | 39 | 54 (15%) |
| val1 | 700 | 408 | 43 (11%) | 93 (23%) | 54 | 39 (10%) |
| genuine | 234 | 132 | 17 (13%) | 44 (33%) | 21 | 21 (16%) |
| journal | 105 | 61 | 9 (15%) | 19 (31%) | 13 | 11 (18%) |

### Losing trades: MFE before the losing exit (immediate-entry trades of report b00c72b, session rules, conservative)

| Sample | Trades | Losing trades | Losing pips | MFE before the loss median | ≥ 5 pips | ≥ 10 pips | ≥ the intermediate | ≥ half the primary distance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | 476 | 248 | -2574.3 | 2.3 | 74 | 18 | 9 | 46 |
| val1 | 521 | 274 | -2468.3 | 1.9 | 46 | 3 | 14 | 47 |
| genuine | 175 | 86 | -804.5 | 2.6 | 20 | 5 | 5 | 24 |
| journal | 86 | 42 | -401.5 | 1.9 | 9 | 2 | 1 | 10 |

### Trade management vs holding to the stop or the primary (the same trades, same fills)

Managed = report b00c72b's immediate-entry trade (session rules, conservative): half at the primary with an extended destination, break-even, STP's hourly zone-break and 4-hour structure-break exits, the 20:30 UK close. Hold = the same fill held to the original stop or the primary only (5-day horizon, conservative).

| Sample | Exit reason (managed) | Trades | Managed pips | Hold pips | Hold − managed | Hold reached the primary | Hold stopped |
|---|---|---:|---:|---:|---:|---:|---:|
| dev | the stop | 161 | -1916.6 | -1883.9 | 32.7 | 2 | 159 |
| dev | the stop (break-even) | 128 | 325.3 | 561.9 | 236.6 | 105 | 23 |
| dev | (entry candle differs: not compared) | 56 | – | – | – | 0 | 0 |
| dev | 20:30 UK close | 55 | 171.8 | -216.0 | -387.8 | 26 | 29 |
| dev | take profit | 50 | 928.8 | 573.4 | -355.4 | 50 | 0 |
| dev | the stop (fill candle) | 16 | -135.0 | -137.1 | -2.1 | 0 | 16 |
| dev | zone break (hourly close) | 7 | -51.8 | -35.0 | 16.8 | 1 | 6 |
| dev | structure break (4-hour close) | 2 | -8.8 | 21.1 | 29.9 | 2 | 0 |
| dev | period end | 1 | -1.2 | -0.3 | 0.9 | 1 | 0 |
| dev | **all compared** | 420 | -687.5 | -1115.9 | -428.4 | 187 | 233 |
| val1 | the stop | 162 | -1653.5 | -1628.5 | 25.0 | 3 | 159 |
| val1 | the stop (break-even) | 132 | 321.7 | 504.3 | 182.6 | 101 | 31 |
| val1 | 20:30 UK close | 75 | 177.0 | -201.5 | -378.5 | 36 | 39 |
| val1 | (entry candle differs: not compared) | 68 | – | – | – | 0 | 0 |
| val1 | take profit | 46 | 702.6 | 404.9 | -297.7 | 46 | 0 |
| val1 | zone break (hourly close) | 24 | -234.2 | -143.5 | 90.7 | 6 | 18 |
| val1 | the stop (fill candle) | 9 | -64.0 | -67.3 | -3.3 | 1 | 8 |
| val1 | period end | 4 | 17.4 | 32.2 | 14.8 | 3 | 1 |
| val1 | structure break (4-hour close) | 1 | -6.8 | -11.2 | -4.4 | 0 | 1 |
| val1 | **all compared** | 453 | -739.8 | -1110.6 | -370.8 | 196 | 257 |
| genuine | the stop | 54 | -588.4 | -588.4 | 0.0 | 0 | 54 |
| genuine | the stop (break-even) | 50 | 82.4 | 55.9 | -26.5 | 34 | 16 |
| genuine | take profit | 21 | 283.1 | 164.4 | -118.7 | 21 | 0 |
| genuine | 20:30 UK close | 19 | 76.8 | 9.6 | -67.2 | 12 | 7 |
| genuine | (entry candle differs: not compared) | 19 | – | – | – | 0 | 0 |
| genuine | zone break (hourly close) | 9 | -84.4 | -109.1 | -24.7 | 0 | 9 |
| genuine | the stop (fill candle) | 2 | -13.3 | -13.3 | -0.0 | 0 | 2 |
| genuine | structure break (4-hour close) | 1 | -4.7 | -12.1 | -7.4 | 0 | 1 |
| genuine | **all compared** | 156 | -248.5 | -493.0 | -244.5 | 67 | 89 |
| journal | the stop | 28 | -285.5 | -278.0 | 7.5 | 1 | 27 |
| journal | the stop (break-even) | 20 | 22.6 | 86.1 | 63.5 | 12 | 8 |
| journal | (entry candle differs: not compared) | 18 | – | – | – | 0 | 0 |
| journal | take profit | 10 | 200.3 | 156.1 | -44.2 | 10 | 0 |
| journal | 20:30 UK close | 8 | 31.4 | 8.3 | -23.1 | 4 | 4 |
| journal | zone break (hourly close) | 1 | -15.3 | -18.6 | -3.3 | 0 | 1 |
| journal | the stop (fill candle) | 1 | -7.8 | -7.8 | -0.0 | 0 | 1 |
| journal | **all compared** | 68 | -54.3 | -53.9 | 0.4 | 27 | 41 |

## Phase 4 — recommendation quality by planner characteristic

Measures per group, by sample: n (reached); hold expectancy per recommendation in R and pips (to the stop or the primary, conservative); race-20 edge over the matched baseline (pp); the immediate-entry managed trades' pips per trade (b00c72b, session rules). 'Consistent' = the group's hold expectancy (R) is above (▲) or below (▼) its own sample's average in all four samples, with at least 10 recommendations in each.

| Sample | n | Hold R | Hold pips | Primary before stop | Race-20 edge | Managed trades | Managed pips/trade |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev | 630 | -0.24 | -2.7 | 44% | -1.2 | 476 | -1.8 |
| val1 | 700 | -0.26 | -3.1 | 42% | -0.2 | 521 | -1.7 |
| genuine | 234 | -0.26 | -3.0 | 44% | +4.9 | 175 | -1.4 |
| journal | 105 | -0.13 | -1.0 | 42% | +4.8 | 86 | -1.0 |

### Recommendation type

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| corrective reversal | 107 / -0.15 / -1.2 / -2.7 / 85: -3.4 | 168 / -0.33 / -3.4 / +0.2 / 128: -2.0 | 56 / 0.07 / 0.3 / +13.6 / 45: -0.9 | 32 / 0.07 / -0.2 / -2.5 / 26: -2.1 |  |
| countertrend reversal | 149 / -0.25 / -2.6 / -1.4 / 114: -2.4 | 223 / -0.34 / -4.1 / -3.9 / 170: -2.0 | 66 / -0.38 / -4.1 / -8.7 / 49: -2.7 | 19 / -0.39 / -3.6 / +28.8 / 14: -3.2 | ▼ |
| healthy-trend pullback | 20 / -0.54 / -8.3 / -6.4 / 14: -3.7 | 51 / -0.36 / -4.8 / -3.6 / 41: -3.3 | 23 / -0.41 / -4.9 / +11.4 / 20: -0.7 | 3 / 1.02 / 17.5 / +48.0 / 3: 4.3 |  |
| no type named | 354 / -0.25 / -2.8 / -0.5 / 263: -1.0 | 258 / -0.14 / -1.8 / +3.3 / 182: -0.9 | 89 / -0.34 / -3.8 / +7.9 / 61: -0.9 | 51 / -0.22 / -1.6 / -2.2 / 43: 0.1 |  |

### Direction

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| BUY | 324 / -0.23 / -2.8 / +0.9 / 243: -1.2 | 351 / -0.24 / -2.8 / -0.8 / 260: -2.3 | 97 / -0.38 / -4.9 / +0.3 / 73: -3.3 | 40 / -0.32 / -3.6 / +11.0 / 33: -3.3 |  |
| SELL | 306 / -0.26 / -2.6 / -3.5 / 233: -2.5 | 349 / -0.29 / -3.4 / +0.4 / 261: -1.1 | 137 / -0.18 / -1.7 / +8.2 / 102: -0.0 | 65 / -0.01 / 0.6 / +1.0 / 53: 0.5 |  |

### Zone width (dev tertiles, pips)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 9.8–11.7 | 210 / -0.33 / -4.0 / -0.5 / 150: -1.7 | 226 / -0.24 / -3.2 / -3.1 / 170: -1.9 | 96 / -0.42 / -4.9 / -0.7 / 72: -2.7 | 64 / -0.19 / -1.3 / +2.1 / 52: -1.1 |  |
| < 9.8 | 204 / -0.26 / -2.7 / -3.2 / 159: -0.9 | 474 / -0.28 / -3.1 / +1.1 / 351: -1.6 | 138 / -0.15 / -1.7 / +8.8 / 103: -0.4 | 41 / -0.03 / -0.5 / +9.3 / 34: -0.7 |  |
| ≥ 11.7 | 216 / -0.14 / -1.4 / -0.1 / 167: -2.9 | 0 / – / – / – / 0: – | 0 / – / – / – / 0: – | 0 / – / – / – / 0: – |  |

### Zone class

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| Major | 627 / -0.24 / -2.7 / -1.1 / 476: -1.8 | 689 / -0.27 / -3.2 / -0.7 / 514: -1.8 | 232 / -0.27 / -3.1 / +4.5 / 173: -1.4 | 103 / -0.13 / -1.0 / +4.1 / 84: -1.0 | ▼ |
| Moderate | 3 / -0.18 / -0.1 / -24.7 / 0: – | 11 / 0.14 / 0.8 / +29.0 / 7: 3.5 | 2 / 1.10 / 13.7 / +51.7 / 2: 2.1 | 2 / 0.23 / -0.4 / +42.1 / 2: 2.1 |  |

### Confluence (zone families)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 2 | 3 / -0.18 / -0.1 / -24.7 / 0: – | 8 / -0.03 / -1.6 / +20.5 / 4: 0.8 | 2 / 1.10 / 13.7 / +51.7 / 2: 2.1 | 2 / 0.23 / -0.4 / +42.1 / 2: 2.1 |  |
| 3 | 236 / -0.24 / -3.0 / -2.0 / 176: -2.2 | 283 / -0.27 / -3.3 / -2.9 / 214: -1.8 | 101 / -0.32 / -3.4 / +3.0 / 77: -1.6 | 37 / -0.19 / -0.8 / +3.4 / 31: -1.4 |  |
| 4+ | 391 / -0.25 / -2.5 / -0.6 / 300: -1.6 | 409 / -0.26 / -3.0 / +1.2 / 303: -1.7 | 131 / -0.24 / -3.0 / +5.7 / 96: -1.2 | 66 / -0.10 / -1.2 / +4.5 / 53: -0.8 |  |

### Daily/weekly level in the zone

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| False | 0 / – / – / – / 0: – | 5 / -0.04 / 0.6 / +32.9 / 4: 3.3 | 1 / 1.47 / 15.4 / +44.7 / 1: 12.8 | 1 / 1.47 / 15.4 / +34.3 / 1: 12.8 |  |
| True | 630 / -0.24 / -2.7 / -1.2 / 476: -1.8 | 695 / -0.27 / -3.1 / -0.5 / 517: -1.8 | 233 / -0.27 / -3.1 / +4.8 / 174: -1.5 | 104 / -0.14 / -1.2 / +4.6 / 85: -1.1 | ▼ |

### Zone test (D-8 key at the first interaction)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 1st | 630 / -0.24 / -2.7 / -1.2 / 476: -1.8 | 696 / -0.26 / -3.1 / -0.3 / 517: -1.7 | 234 / -0.26 / -3.0 / +4.9 / 175: -1.4 | 105 / -0.13 / -1.0 / +4.8 / 86: -1.0 |  |
| 2nd | 0 / – / – / – / 0: – | 4 / -0.31 / -4.9 / +2.6 / 4: -4.0 | 0 / – / – / – / 0: – | 0 / – / – / – / 0: – |  |

### Earlier tests of the zone (the planner's count)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 10+ | 567 / -0.22 / -2.5 / -1.2 / 432: -1.5 | 664 / -0.25 / -3.0 / -0.6 / 494: -1.7 | 160 / -0.28 / -3.0 / +5.3 / 117: -1.3 | 38 / -0.11 / -0.1 / +3.5 / 30: -0.3 |  |
| 1–3 | 16 / -0.66 / -8.0 / -11.8 / 12: -8.3 | 4 / -0.33 / -1.9 / +5.8 / 2: 1.0 | 26 / -0.14 / -0.9 / +0.1 / 21: -1.0 | 14 / 0.08 / 1.8 / +10.1 / 12: 2.1 |  |
| 4–9 | 47 / -0.33 / -3.0 / +2.2 / 32: -3.6 | 32 / -0.49 / -5.9 / +5.9 / 25: -2.2 | 48 / -0.28 / -4.0 / +6.4 / 37: -1.9 | 53 / -0.19 / -2.4 / +4.4 / 44: -2.2 | ▼ |

### Distance to the primary (dev tertiles, pips)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 9.0–14.9 | 215 / -0.27 / -2.7 / -3.0 / 168: -1.5 | 222 / -0.27 / -2.7 / -0.8 / 174: -1.6 | 76 / -0.24 / -2.0 / +1.8 / 56: -1.6 | 31 / -0.32 / -3.2 / -1.4 / 26: -2.8 |  |
| < 9.0 | 204 / -0.12 / -1.9 / +1.1 / 141: -0.5 | 299 / -0.22 / -2.5 / +2.7 / 202: -1.2 | 100 / -0.27 / -3.4 / +4.6 / 71: -1.4 | 26 / -0.24 / -3.5 / -3.1 / 18: -1.3 |  |
| ≥ 14.9 | 211 / -0.33 / -3.5 / -1.8 / 167: -3.3 | 179 / -0.34 / -4.7 / -4.5 / 145: -2.6 | 58 / -0.28 / -3.7 / +9.5 / 48: -1.0 | 48 / 0.06 / 1.8 / +13.1 / 42: 0.3 |  |

### Planned reward:risk (primary)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 1–2 | 222 / -0.29 / -2.9 / -3.8 / 178: -2.0 | 229 / -0.37 / -4.1 / -1.2 / 175: -2.1 | 70 / -0.26 / -2.8 / +7.3 / 57: -1.1 | 45 / 0.11 / 2.7 / +15.9 / 39: -0.4 |  |
| 2–4 | 66 / -0.35 / -2.8 / -0.4 / 56: -2.4 | 79 / -0.14 / -1.4 / +1.9 / 68: -1.1 | 23 / -0.51 / -6.2 / -9.0 / 18: -0.5 | 16 / -0.62 / -8.2 / -16.7 / 13: -3.4 |  |
| < 1 | 319 / -0.15 / -2.0 / -0.1 / 224: -1.1 | 376 / -0.21 / -2.8 / -0.3 / 263: -1.5 | 132 / -0.20 / -2.5 / +5.4 / 93: -1.4 | 37 / -0.27 / -4.0 / -5.6 / 27: -2.6 |  |
| ≥ 4 | 23 / -0.78 / -9.6 / +5.1 / 18: -8.0 | 16 / -0.58 / -5.9 / +4.5 / 15: -3.7 | 9 / -0.49 / -3.4 / +14.9 / 7: -5.5 | 7 / 0.31 / 7.4 / +39.4 / 7: 6.8 |  |

### Time of day (fill)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| 00–06 UK | 159 / -0.18 / -1.4 / +3.6 / 55: -3.2 | 184 / -0.20 / -2.6 / -0.2 / 58: -2.8 | 59 / 0.00 / -0.5 / +2.8 / 19: 0.4 | 31 / 0.17 / 0.9 / +5.4 / 16: -1.3 | ▲ |
| 06–12 UK | 143 / -0.11 / -0.3 / -0.5 / 143: -0.9 | 158 / -0.09 / -1.5 / +0.6 / 158: -1.6 | 67 / -0.40 / -4.6 / +1.4 / 67: -2.5 | 28 / -0.31 / -3.3 / +6.2 / 28: -3.0 |  |
| 12–17 UK | 184 / -0.26 / -3.6 / -4.4 / 184: -2.0 | 184 / -0.25 / -2.4 / -3.7 / 184: -1.8 | 58 / -0.10 / -1.1 / +4.0 / 58: -1.4 | 33 / 0.05 / 2.4 / -3.4 / 33: 1.5 |  |
| 17–24 UK | 144 / -0.42 / -5.3 / -3.2 / 94: -2.2 | 174 / -0.51 / -5.9 / +2.6 / 121: -1.2 | 50 / -0.57 / -6.0 / +13.3 / 31: 0.0 | 13 / -0.87 / -9.3 / +21.1 / 9: -3.2 | ▼ |

### Prevailing direction (STP's dominant 4-hour direction)

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| against the dominant direction | 128 / -0.25 / -2.3 / +1.0 / 97: -1.6 | 203 / -0.33 / -3.9 / -3.9 / 152: -1.6 | 53 / -0.37 / -4.3 / -14.7 / 41: -3.0 | 16 / -0.40 / -4.2 / +22.2 / 11: -4.7 | ▼ |
| dominant NEUTRAL | 321 / -0.24 / -2.6 / -0.3 / 245: -0.9 | 219 / -0.11 / -1.6 / +4.2 / 151: -0.3 | 80 / -0.39 / -4.2 / +8.9 / 53: -0.7 | 48 / -0.20 / -1.4 / -1.5 / 40: 0.1 |  |
| dominant TRANSITIONAL | 33 / -0.31 / -4.9 / -1.9 / 18: -1.7 | 39 / -0.28 / -2.8 / -1.7 / 31: -3.7 | 9 / 0.08 / -0.3 / -0.9 / 8: -2.8 | 3 / -0.43 / -5.8 / -12.7 / 3: 0.0 |  |
| with the dominant direction | 148 / -0.21 / -2.7 / -5.1 / 116: -4.0 | 239 / -0.34 / -3.9 / -1.0 / 187: -2.6 | 92 / -0.12 / -1.4 / +13.4 / 73: -0.8 | 38 / 0.11 / 1.1 / +6.8 / 32: -1.1 |  |

### Market condition

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| CONTINUATION | 52 / -0.25 / -2.7 / -2.7 / 42: -3.2 | 89 / -0.27 / -4.1 / +0.5 / 67: -2.1 | 27 / -0.45 / -5.1 / +7.3 / 24: -1.7 | 7 / 0.22 / 4.5 / +15.4 / 7: 0.0 |  |
| CORRECTION_ACTIVE | 456 / -0.23 / -2.5 / +0.0 / 339: -1.7 | 471 / -0.26 / -3.0 / -0.6 / 342: -1.5 | 171 / -0.23 / -2.8 / +3.8 / 125: -1.2 | 76 / -0.21 / -2.4 / -0.8 / 58: -1.8 |  |
| CORRECTION_LIKELY | 4 / -0.28 / -5.6 / +9.5 / 3: -4.4 | 15 / 0.13 / 2.4 / +32.1 / 12: 3.5 | 0 / – / – / – / 0: – | 0 / – / – / – / 0: – |  |
| EXHAUSTION | 1 / 1.09 / 12.7 / +38.8 / 1: 6.4 | 6 / -0.02 / 1.3 / -10.1 / 4: 0.5 | 5 / 0.03 / 1.6 / +14.6 / 2: -3.2 | 1 / 0.65 / 7.5 / +21.1 / 1: 7.5 |  |
| INDETERMINATE | 86 / -0.36 / -4.3 / -12.2 / 67: -3.5 | 70 / -0.39 / -4.2 / -1.5 / 59: -2.9 | 25 / -0.34 / -2.9 / +13.8 / 19: -1.3 | 14 / -0.36 / -4.3 / +17.3 / 13: 0.9 | ▼ |
| REVERSAL_RISK | 31 / -0.17 / -0.4 / +9.9 / 24: 3.4 | 49 / -0.25 / -3.0 / -4.8 / 37: -2.9 | 6 / -0.29 / -3.0 / -18.4 / 5: -3.2 | 7 / 0.78 / 13.5 / +28.2 / 7: 0.4 |  |

### Reachability

| Group | dev n / R / pips / edge20 / trades pips/tr | val1 n / R / pips / edge20 / trades pips/tr | genuine n / R / pips / edge20 / trades pips/tr | journal n / R / pips / edge20 / trades pips/tr | Consistent |
|---|---|---|---|---|---|
| NEAR | 581 / -0.26 / -3.0 / -1.2 / 434: -2.0 | 639 / -0.27 / -3.0 / -0.1 / 463: -1.8 | 218 / -0.26 / -2.9 / +5.0 / 163: -1.4 | 84 / -0.15 / -1.4 / +3.5 / 65: -0.5 |  |
| PLAUSIBLE | 49 / 0.01 / 1.6 / -2.0 / 42: -0.6 | 61 / -0.25 / -4.5 / -1.7 / 58: -1.4 | 16 / -0.26 / -3.8 / +4.4 / 12: -0.9 | 21 / -0.02 / 0.7 / +10.1 / 21: -2.3 |  |

### Consistent groups

- ▼ Recommendation type: countertrend reversal
- ▼ Zone class: Major
- ▼ Daily/weekly level in the zone: True
- ▼ Earlier tests of the zone (the planner's count): 4–9
- ▲ Time of day (fill): 00–06 UK
- ▼ Time of day (fill): 17–24 UK
- ▼ Prevailing direction (STP's dominant 4-hour direction): against the dominant direction
- ▼ Market condition: INDETERMINATE

### Managed immediate-entry trades by recommendation type (net pips, b00c72b, session rules, conservative)

| Type | dev trades / net / share of net | val1 trades / net / share of net | genuine trades / net / share of net | journal trades / net / share of net |
|---|---|---|---|---|
| corrective reversal | 85 / -291.2 / 33% | 128 / -254.1 / 28% | 45 / -39.5 / 16% | 26 / -53.7 / 65% |
| countertrend reversal | 114 / -271.3 / 31% | 170 / -344.4 / 39% | 49 / -131.4 / 55% | 14 / -45.1 / 54% |
| healthy-trend pullback | 14 / -51.8 / 6% | 41 / -136.5 / 15% | 20 / -13.3 / 6% | 3 / 12.9 / -16% |
| no type named | 263 / -260.5 / 30% | 182 / -158.4 / 18% | 61 / -56.9 / 24% | 43 / 2.8 / -3% |

