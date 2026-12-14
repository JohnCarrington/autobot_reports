# STP: why targets reached 86% of the time still lose — the 46 recommendations stopped before their primary

Monday 14 December 2026. Research only: **production was not changed**. Nothing was optimised and no rule was proposed. Code: `~/research/stp_stopped46_20261214` (`walk.py`, `tables.py`).

## In short

- **Reaching the primary in 86% of cases is not STP's skill.** Matched random entries reach the primary within 5 trading days 88% of the time, using each recommendation's own stop, primary and invalidation distances and the same hour and volatility. They reach it before the stop 42% of the time, the same as STP's 44 of 105.
- **A trade is settled by whichever comes first.** The stop came first 61 times (the 46, plus 15 that never reached the primary) and the primary first 44 times. Median reward and risk are almost equal (12.1 and 12.4 pips), so that is already **−32.4 pips before any cost**.
- **Costs turn that into a real loss.**
  - The spread on SELL exits and stops filled through gaps take it to **−110.0 pips (−1.05 per recommendation)**.
  - Production's management, with the 20:30 close, gives −78.6 (the other session's verification).
  - The 9 real IG DEMO STP structural trades made −45.7.
- **The 46 mostly reached the primary after STP's idea had failed.**
  - **30 of the 46 (65%) came after STP's own structural invalidation**: an hourly close beyond the zone-break level, the condition the planner itself treats as a failed zone.
  - Price went a median 7.5 pips beyond the stop, and more than 20 pips in 12 of the 46.
  - The largest adverse move from the fill before the primary was a median 19.2 pips, against a median stop distance of 11.4.
  - The primary came a median 6.2 hours after the stop, and in 18 of the 46 not until after the 20:30 UK close of the entry day.
- **The planner's success record overstates it.** It recorded 58 COMPLETED, but:
  - only **30** of them reached the primary before the stop;
  - **21** were stopped first and reached the primary later;
  - 2 never touched the exact primary;
  - 5 never had an executable entry.

  The planner counts a destination reached within 3 pips (33 of its 51 entered-and-reached completions were recorded before the bid exactly touched the primary), and it never looks at a stop.

## 1. Independent verification (done first)

The figures come from production's own files: the planner journal (`issued.jsonl` and `recommendations.jsonl`, copied read-only at 08:51 UTC today), the raw IG DEMO 5-minute, hourly and 4-hour candle files, and the trade records. They are checked three separate ways:

| | Entered | Entry time, fill and stop | 5-day outcome (primary first / stop first) |
|---|---:|---|---|
| **This walker** (`walk.py`: no AutoBot code, no replay harness) | 105 of 149 | — | 44 / 61 |
| **The other session's independent verifier** (autobot_reports 81d59ff, its own code) | 105 of 149 | **identical for all 105** | it uses a 24-hour horizon: 43 / 56, 2 ambiguous, 4 neither |
| **The replay harness** behind report c442e39 | 105 | identical for 104; 1 differs | identical for all 105 |

**The one difference is `20261128-1430-64`.** The harness's weekly windows start on Sunday at 22:00 UTC, so it did not see the single-print Sunday-open candle at 21:55 (a 20-pip spread). It entered at 22:50 instead. Its classification is the same.

The rules, all written out in `walk.py`:
- **Entry:** the first 5-minute candle that starts after STP already had the recommendation live (WAITING or ACTIVE) at the previous read, and still has it live. The executable price (a SELL's bid, a BUY's ask) must touch the original published zone. The fill is the open when the open is inside the zone, otherwise the zone edge it crossed.
- **Stop:** the published zone-break level ± STP's buffer, on IG's side.
- **Primary:** reached when the bid touches it (the chart, the planner and production's exits all use the bid).
- **Structural invalidation:** an hourly bid close at or beyond the zone-break level, or a 4-hour close beyond the structure break.
- **Horizon:** 5 trading days, or until the data ends (14 Dec 08:50 UTC; 41 recommendations from 4 Dec onwards have less than 5 days).

**Intrabar order:** no IG ticks exist for the period.
- When a fill is not at its candle's open, that candle's later stop or target touches are not counted, since they may have come before the fill.
- A stop and a primary in the same candle would be "ambiguous". This happened 0 times in 105.
- Overshoot beyond the stop is given both without and with the primary's own candle. They differ in 1 case (10.8 vs 30.0 pips, `20261210-1300-145`).

## 2. Cumulative primary attainment: all 105, vs matched random entries

Each cell is the number of STP recommendations (share of 105), then the matched random baseline's share. The baseline is 300 random entries per recommendation: same direction, same UK hour, same volatility quintile, 18 Nov–11 Dec, each with that recommendation's own stop, primary and invalidation distances, the same intervals and the same horizon.

| Interval | Before the stop | After the stop, before invalidation | After the stop, after invalidation | Ambiguous | Not reached |
|---|---|---|---|---|---|
| 15 minutes | 7 (7%) · 6% | 0 · 0% | 0 · 0% | 0 | 98 (93%) · 93% |
| 30 minutes | 11 (10%) · 12% | 1 (1%) · 0% | 0 · 0% | 0 | 93 (89%) · 88% |
| 1 hour | 23 (22%) · 20% | 2 (2%) · 1% | 0 · 0% | 0 | 80 (76%) · 79% |
| 2 hours | 25 (24%) · 27% | 4 (4%) · 3% | 1 (1%) · 1% | 0 | 75 (71%) · 69% |
| 4 hours | 26 (25%) · 33% | 8 (8%) · 4% | 3 (3%) · 3% | 0 | 68 (65%) · 60% |
| Before 20:30 UK, entry day | 34 (32%) · 36% | 11 (10%) · 6% | 17 (16%) · 15% | 0 | 43 (41%) · 43% |
| 24 hours | 44 (42%) · 41% | 15 (14%) · 7% | 20 (19%) · 21% | 0 | 26 (25%) · 31% |
| 5 trading days | **44 (42%) · 42%** | 16 (15%) · 8% | 30 (29%) · 37% | 0 | 15 (14%) · 12% |

Reached at all within 5 days: STP 90 (86%), random 88%. Primary before the stop: identical. Primary after the stop: STP 46 (44%), random 45%.

STP's "after the stop, before invalidation" share is higher (15% vs 8%). But STP has 16 cases there, the random entries' invalidation is the same distance applied mechanically, and the total of stopped cases later reaching the primary is the same.

## 3. The 46: what happened

The full per-recommendation table is in the appendix: publication, entry, fill, stop, primary, stop time, MAE before the primary, beyond the stop, primary time, invalidation, planner status, 20:30, planner COMPLETED, IG trade.

**Answers to the brief's 10 items, all 46:**
1. **Timestamps:** per row in the appendix. Entries were 5 minutes after publication in 38 of the 46.
2. **Entry, stop, primary:** per row. The median stop distance is 11.4 pips.
3. **Stop reached:** per row. The median time from entry to the stop is short: 26 of the 46 were stopped within 2 hours.
4. **MAE before the primary:** median 19.2 pips (quartiles 16.1 / 34.3), largest 98.4.
5. **Beyond the original stop:**

   | Pips beyond the stop | STP: 46 (without / with the primary's candle) | Random entries stopped then reaching the primary (5,429 cases) |
   |---|---:|---:|
   | 0–2 | 8 / 8 | 9% |
   | 2–5 | 8 / 8 | 12% |
   | 5–10 | 11 / 11 | 14% |
   | 10–15 | 4 / 3 | 11% |
   | 15–20 | 3 / 3 | 7% |
   | 20–30 | 5 / 5 | 11% |
   | 30–50 | 4 / 5 | 14% |
   | over 50 | 3 / 3 | 22% |
   | median | 7.5 / 7.5 | |

   STP's overshoots are smaller than random ones: 27 of 46 under 10 pips (59%) against 35%. But those 27 come from only 10 days and 21 distinct hours: several recommendations on the same day were stopped by the same move. 8 December alone gives 10 of the 46. The share of stopped recommendations that later reach the primary is the same as random (44% vs 45%). This was not tested as a rule (no optimisation).
6. **Primary reached:** a median 6.2 hours after the stop (quartiles 1.9 / 14.2 h), longest 150.8 h.
7. **Structural invalidation before the primary:** 30 of 46, all hourly zone breaks (no 4-hour structure break). In 16 it did not happen.
8. **Did the planner still regard it as valid?** By its status when the stop came and when the primary was reached:
   - **16:** live from the stop until the primary, then COMPLETED on reaching it or still ACTIVE (ACTIVE → COMPLETED 12, ACTIVE → ACTIVE 4).
   - **5:** already COMPLETED by its 3-pip touch rule before the broker stop (4), or BROKEN at the stop and then COMPLETED (1).
   - **25:** invalidated, superseded or broken by the planner before the primary came (ACTIVE → INVALIDATED 15, INVALIDATED already at the stop 6, SUPERSEDED 2, WAITING → INVALIDATED 1, BROKEN → INVALIDATED 1).
9. **Primary before 20:30 UK on the entry day:** 28 of 46. Every STP trade is closed at 20:30 UK, so the other 18 could not have been held to the primary.
10. **Planner recorded COMPLETED:** 21 of the 46. The other 25 were recorded INVALIDATED or SUPERSEDED.

## 4. Reconciliation: the planner's record, the independent outcome and IG DEMO

| Planner's recorded outcome | Published | Entered | Primary before the stop | Stop, then primary (no invalidation first) | Stop, then primary (after invalidation) | Primary not reached | Not entered |
|---|---:|---:|---:|---:|---:|---:|---:|
| COMPLETED | 58 | 53 | 30 | 10 | 11 | 2 | 5 |
| INVALIDATED: destination reached before entry | 36 | 11 | 7 | 2 | 2 | 0 | 25 |
| INVALIDATED: levels changed at the pivot rollover | 22 | 13 | 5 | 2 | 3 | 3 | 9 |
| INVALIDATED: confirmed zone break (hourly close) | 21 | 21 | 1 | 0 | 12 | 8 | 0 |
| SUPERSEDED | 7 | 3 | 1 | 1 | 1 | 0 | 4 |
| INVALIDATED: structure break | 3 | 3 | 0 | 0 | 1 | 2 | 0 |
| INVALIDATED: supporting evidence changed | 2 | 1 | 0 | 1 | 0 | 0 | 1 |
| **All** | **149** | **105** | **44** | **16** | **30** | **15** | **44** |

- **COMPLETED (58):** a trade from the first interaction would have won in only 30.
- **"destination reached before entry" (36):** 11 of these did have an executable entry under this study's rule. The planner's activation and destination checks use its 3-pip touch on the bid, so it can call the destination reached first when the executable price had in fact entered the zone.
- **Confirmed zone breaks (21):** 12 went on to reach the primary later. These are the clearest cases of "STP was wrong, then the market came back anyway".

**IG DEMO, STP structural, 8–11 December (9 trades, −45.7 pips).** STP structural enters on a confirmed rejection, not at the first interaction, so its fills differ.
- **5 trades were on recommendations among the 46:** −16.0, +14.2, −1.8, −14.0, −13.0 = −30.6.
  - The +14.2 (`20261208-0900-121`) entered after the first-interaction path had already been stopped, and reached the primary.
  - `20261209-0000-129`: the planner recorded it COMPLETED, but IG's take profit on the ask was 0.8 pip out of reach and the trade was stopped at −14.0. That rule was corrected on 10 Dec.
- **1 was primary-first:** +15.0.
- **3 never reached the primary:** −1.4, −12.5, −16.2.

## 5. Why a planner whose targets are eventually reached 86% of the time loses money

1. **Eventual attainment says nothing about direction skill here.** A primary 10–14 pips away is usually reached within 5 days from any entry. Matched random entries with the same distances reach it 88% of the time against STP's 86%.
2. **The trade is decided first, and first is a coin flip.** Primary before the stop: STP 44 of 105 (42%), random 42%.
3. **With reward ≈ risk, 42% loses before costs.** +709.4 from 44 primaries against −741.8 from 61 stops = −32.4 pips.
4. **Costs are paid on every trade.** The spread on SELL exits and stops filled at gapped opens make the same 105 trades **−110.0** (−1.05 per recommendation). Production's actual exits (break-even, half close, 20:30 close) give −78.6, and IG DEMO gave −45.7 on 9 trades.
5. **The 46 late successes can't be traded within STP's own plan.**
   - 30 came after STP's own invalidation.
   - 18 came after the 20:30 close.
   - Reaching them meant sitting through a median 19.2 pips against the fill (the 46's median stop distance is 11.4), or 7.5 pips beyond the stop, and up to 98 pips.
   - In random entries the same thing happens just as often.
6. **The planner's own statistics hide all of this.** COMPLETED uses a 3-pip touch and ignores the stop, so it counts 21 stopped-first trades as successes.

## Appendix: tables

## Cumulative primary attainment: the 105 entered recommendations vs matched random entries

Counts of the 105 (STP), and the matched random baseline's share (mean over the 105, 300 random entries each, the recommendation's own stop, primary and invalidation distances). Data end: 2026-12-14 08:50 UTC; 41 recommendations have less than 5 trading days of data after entry.

| Interval | Before the stop | After the stop, before invalidation | After the stop and after invalidation | Ambiguous (same candle) | Not reached | Reached (any) |
|---|---|---|---|---|---|---|
| 15 min | 7 (7%) · random 6% | 0 (0%) · random 0% | 0 (0%) · random 0% | 0 (0%) · random 0% | 98 (93%) · random 93% | 7 (7%) · random 7% |
| 30 min | 11 (10%) · random 12% | 1 (1%) · random 0% | 0 (0%) · random 0% | 0 (0%) · random 0% | 93 (89%) · random 88% | 12 (11%) · random 12% |
| 1 hour | 23 (22%) · random 20% | 2 (2%) · random 1% | 0 (0%) · random 0% | 0 (0%) · random 0% | 80 (76%) · random 79% | 25 (24%) · random 21% |
| 2 hours | 25 (24%) · random 27% | 4 (4%) · random 3% | 1 (1%) · random 1% | 0 (0%) · random 0% | 75 (71%) · random 69% | 30 (29%) · random 31% |
| 4 hours | 26 (25%) · random 33% | 8 (8%) · random 4% | 3 (3%) · random 3% | 0 (0%) · random 0% | 68 (65%) · random 60% | 37 (35%) · random 40% |
| before 20:30 UK, entry day | 34 (32%) · random 36% | 11 (10%) · random 6% | 17 (16%) · random 15% | 0 (0%) · random 0% | 43 (41%) · random 43% | 62 (59%) · random 57% |
| 24 hours | 44 (42%) · random 41% | 15 (14%) · random 7% | 20 (19%) · random 21% | 0 (0%) · random 0% | 26 (25%) · random 31% | 79 (75%) · random 69% |
| 5 trading days | 44 (42%) · random 42% | 16 (15%) · random 8% | 30 (29%) · random 37% | 0 (0%) · random 0% | 15 (14%) · random 12% | 90 (86%) · random 88% |

## The 46 recommendations that hit the stop and later reached the primary (5 trading days)

Times UTC (= UK). Pips. MAE = the largest adverse excursion from the fill before the primary (exit side). Beyond the stop = the largest move past the stop between the stop and the primary, excluding / including the primary's own candle (its order inside the candle is unknown). Planner at the stop / at the primary: the recommendation's status in the planner's journal at that candle. Planner end: its own recorded outcome.

| # | Recommendation | Dir | Type | Published | Entry | Fill | Stop | Primary | Stop reached | MAE before primary | Beyond the stop | Primary reached | Invalidation before the primary | Planner at the stop → at the primary | Primary before 20:30 entry day | Planner recorded COMPLETED | IG trade |
|---|---|---|---|---|---|---:|---:|---:|---|---:|---|---|---|---|---|---|---|
| 1 | 20261120-1300-8 | SELL | corrective reversal | 11-20 13:00 | 11-20 13:05 | 13121.9 | 13128.8 | 13084.1 | 11-20 13:10 | 8.2 | 1.3 / 1.3 | 11-20 19:30 | no | ACTIVE → COMPLETED | yes | yes, 11-20 19:15 | – |
| 2 | 20261123-0100-10 | SELL | corrective reversal | 11-23 01:00 | 11-23 02:25 | 13113.2 | 13129.0 | 13097.1 | 11-23 06:45 | 30.4 | 14.6 / 14.6 | 11-23 11:35 | yes, 11-23 07:00 (hourly) | ACTIVE → INVALIDATED | yes | no (invalidated, 11-23 07:00) | – |
| 3 | 20261124-1000-19 | SELL | corrective reversal | 11-24 10:00 | 11-24 10:05 | 13064.5 | 13078.1 | 13037.3 | 11-24 11:20 | 71.7 | 58.1 / 58.1 | 11-30 13:40 | yes, 11-24 12:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 11-24 12:00) | – |
| 4 | 20261124-1400-21 | SELL | corrective reversal | 11-24 14:00 | 11-24 14:20 | 13103.0 | 13121.2 | 13085.4 | 11-24 17:35 | 24.6 | 6.4 / 6.4 | 11-25 05:05 | yes, 11-24 18:00 (hourly) | SUPERSEDED → SUPERSEDED | no | no (superseded, 11-24 15:00) | – |
| 5 | 20261124-1900-24 | SELL | corrective reversal | 11-24 19:00 | 11-24 19:05 | 13114.1 | 13122.0 | 13084.1 | 11-24 21:55 | 13.5 | 5.6 / 5.6 | 11-25 05:35 | no | INVALIDATED → INVALIDATED | no | no (invalidated, 11-24 20:00) | – |
| 6 | 20261124-2100-25 | SELL | corrective reversal | 11-24 21:00 | 11-24 21:05 | 13111.5 | 13121.8 | 13084.1 | 11-24 21:55 | 16.1 | 5.8 / 5.8 | 11-25 05:35 | no | ACTIVE → SUPERSEDED | no | no (superseded, 11-25 00:00) | – |
| 7 | 20261125-1800-35 | SELL | corrective reversal | 11-25 18:00 | 11-25 18:05 | 13116.5 | 13132.8 | 13093.0 | 11-27 05:30 | 19.7 | 3.4 / 3.4 | 11-27 18:35 | yes, 11-27 11:00 (hourly) | INVALIDATED → INVALIDATED | no | no (invalidated, 11-26 00:00) | – |
| 8 | 20261126-0400-38 | SELL | no type named | 11-26 04:00 | 11-26 04:05 | 13099.6 | 13110.6 | 13084.3 | 11-26 07:30 | 36.6 | 25.6 / 25.6 | 11-30 00:45 | yes, 11-26 10:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 11-26 16:00) | – |
| 9 | 20261126-1200-42 | SELL | no type named | 11-26 12:00 | 11-26 12:05 | 13101.9 | 13109.1 | 13084.3 | 11-26 12:30 | 34.3 | 27.1 / 27.1 | 11-30 00:45 | yes, 11-26 13:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 11-26 16:00) | – |
| 10 | 20261127-0100-51 | SELL | no type named | 11-27 01:00 | 11-27 01:05 | 13096.5 | 13109.2 | 13085.8 | 11-27 01:35 | 39.7 | 27.0 / 27.0 | 11-30 00:40 | yes, 11-27 02:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 11-27 05:00) | – |
| 11 | 20261127-0200-53 | SELL | no type named | 11-27 02:00 | 11-27 02:05 | 13117.0 | 13125.4 | 13103.0 | 11-27 02:30 | 19.2 | 10.8 / 10.8 | 11-27 15:15 | yes, 11-27 03:00 (hourly) | ACTIVE → INVALIDATED | yes | no (invalidated, 11-27 09:00) | – |
| 12 | 20261127-1700-61 | SELL | no type named | 11-27 17:00 | 11-27 17:05 | 13101.4 | 13109.9 | 13077.5 | 11-27 21:55 | 26.2 | 17.7 / 17.7 | 11-30 01:05 | no | ACTIVE → INVALIDATED | no | no (invalidated, 11-28 14:30) | – |
| 13 | 20261128-1430-64 | SELL | no type named | 11-28 14:30 | 11-29 21:55 | 13087.9 | 13099.8 | 13037.3 | 11-29 21:55 | 29.4 | 17.5 / 17.5 | 11-30 13:40 | no | WAITING → INVALIDATED | no | no (invalidated, 11-30 12:00) | – |
| 14 | 20261201-0100-74 | SELL | no type named | 12-01 01:00 | 12-01 02:15 | 13049.3 | 13062.3 | 13014.2 | 12-01 07:40 | 44.6 | 31.6 / 31.6 | 12-01 15:05 | yes, 12-01 08:00 (hourly) | ACTIVE → INVALIDATED | yes | no (invalidated, 12-01 11:00) | – |
| 15 | 20261201-0705-76 | SELL | no type named | 12-01 07:05 | 12-01 07:10 | 13047.3 | 13053.3 | 13014.2 | 12-01 07:25 | 46.6 | 40.6 / 40.6 | 12-01 15:05 | yes, 12-01 08:00 (hourly) | ACTIVE → INVALIDATED | yes | no (invalidated, 12-01 11:00) | – |
| 16 | 20261201-0000-73 | SELL | no type named | 12-01 00:00 | 12-01 08:05 | 13077.0 | 13091.0 | 13019.6 | 12-01 10:05 | 16.9 | 2.9 / 2.9 | 12-01 15:00 | no | ACTIVE → ACTIVE | yes | yes, 12-01 15:05 | – |
| 17 | 20261201-0800-77 | SELL | no type named | 12-01 08:00 | 12-01 08:05 | 13077.0 | 13092.7 | 13055.7 | 12-01 10:30 | 16.9 | 1.2 / 1.2 | 12-01 13:00 | no | ACTIVE → ACTIVE | yes | yes, 12-01 13:05 | – |
| 18 | 20261202-0500-87 | SELL | countertrend reversal | 12-02 05:00 | 12-02 05:05 | 13019.6 | 13025.6 | 13010.1 | 12-02 09:15 | 17.5 | 11.5 / 11.5 | 12-02 13:55 | yes, 12-02 12:00 (hourly) | COMPLETED → COMPLETED | yes | yes, 12-02 06:05 | – |
| 19 | 20261202-0800-88 | SELL | countertrend reversal | 12-02 08:00 | 12-02 08:05 | 13017.4 | 13030.0 | 13011.7 | 12-02 11:20 | 19.7 | 7.1 / 7.1 | 12-02 13:55 | yes, 12-02 12:00 (hourly) | INVALIDATED → INVALIDATED | yes | no (invalidated, 12-02 08:10) | – |
| 20 | 20261202-0900-89 | SELL | corrective reversal | 12-02 09:00 | 12-02 09:05 | 13016.2 | 13030.0 | 13011.7 | 12-02 11:20 | 20.9 | 7.1 / 7.1 | 12-02 13:55 | yes, 12-02 12:00 (hourly) | COMPLETED → COMPLETED | yes | yes, 12-02 10:15 | – |
| 21 | 20261203-0000-93 | BUY | countertrend reversal | 12-03 00:00 | 12-03 00:05 | 13015.7 | 13004.8 | 13027.1 | 12-03 00:55 | 98.4 | 87.5 / 87.5 | 12-09 07:45 | yes, 12-03 01:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 12-03 04:00) | – |
| 22 | 20261204-1400-100 | SELL | corrective reversal | 12-04 14:00 | 12-04 14:05 | 12989.9 | 13008.5 | 12950.0 | 12-04 17:05 | 73.8 | 55.2 / 55.2 | 12-10 15:00 | yes, 12-04 17:00 (hourly) | BROKEN → INVALIDATED | no | no (invalidated, 12-08 19:00) | sell 12-08T07:45 -16.0 |
| 23 | 20261204-1700-101 | BUY | countertrend reversal | 12-04 17:00 | 12-04 17:05 | 13007.4 | 12995.0 | 13016.6 | 12-04 17:40 | 34.6 | 22.2 / 22.2 | 12-07 08:40 | yes, 12-04 18:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 12-04 20:00) | – |
| 24 | 20261207-0700-106 | SELL | corrective reversal | 12-07 07:00 | 12-07 07:05 | 12992.8 | 13006.5 | 12981.9 | 12-07 08:05 | 29.2 | 15.5 / 15.5 | 12-07 12:55 | yes, 12-07 09:00 (hourly) | ACTIVE → COMPLETED | yes | yes, 12-07 12:55 | – |
| 25 | 20261207-0900-109 | BUY | countertrend reversal | 12-07 09:00 | 12-07 09:05 | 13015.6 | 13001.2 | 13027.1 | 12-07 09:40 | 38.5 | 24.1 / 24.1 | 12-09 07:45 | yes, 12-07 10:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 12-07 13:00) | – |
| 26 | 20261207-1400-112 | BUY | countertrend reversal | 12-07 14:00 | 12-07 14:05 | 12987.9 | 12980.8 | 13000.0 | 12-07 15:05 | 7.5 | 0.4 / 0.4 | 12-07 15:30 | no | ACTIVE → COMPLETED | yes | yes, 12-07 15:30 | – |
| 27 | 20261207-1600-113 | SELL | corrective reversal | 12-07 16:00 | 12-07 16:05 | 12994.6 | 13005.9 | 12983.4 | 12-07 18:35 | 13.9 | 2.6 / 2.6 | 12-08 02:10 | no | ACTIVE → COMPLETED | no | yes, 12-07 22:50 | – |
| 28 | 20261208-0100-115 | BUY | countertrend reversal | 12-08 01:00 | 12-08 01:05 | 12994.4 | 12981.0 | 13000.0 | 12-08 04:45 | 16.0 | 2.6 / 2.6 | 12-08 10:15 | yes, 12-08 05:00 (hourly) | COMPLETED → COMPLETED | yes | yes, 12-08 01:35 | – |
| 29 | 20261208-0700-118 | BUY | countertrend reversal | 12-08 07:00 | 12-08 07:05 | 12997.9 | 12981.9 | 12999.1 | 12-08 08:35 | 16.8 | 0.8 / 0.8 | 12-08 10:15 | no | INVALIDATED → INVALIDATED | yes | no (invalidated, 12-08 07:10) | – |
| 30 | 20261208-0800-119 | SELL | corrective reversal | 12-08 08:00 | 12-08 08:05 | 12994.0 | 13004.7 | 12980.9 | 12-08 10:15 | 18.4 | 7.7 / 7.7 | 12-08 12:15 | yes, 12-08 11:00 (hourly) | COMPLETED → COMPLETED | yes | yes, 12-08 08:40 | – |
| 31 | 20261208-0900-120 | SELL | corrective reversal | 12-08 09:00 | 12-08 09:05 | 12987.9 | 13004.9 | 12981.1 | 12-08 10:20 | 24.5 | 7.5 / 7.5 | 12-08 12:15 | yes, 12-08 11:00 (hourly) | INVALIDATED → INVALIDATED | yes | no (invalidated, 12-08 09:10) | – |
| 32 | 20261208-0900-121 | BUY | countertrend reversal | 12-08 09:00 | 12-08 09:05 | 12987.9 | 12981.9 | 12999.1 | 12-08 09:10 | 6.2 | 0.2 / 0.2 | 12-08 10:15 | no | ACTIVE → COMPLETED | yes | yes, 12-08 10:10 | buy 12-08T09:22 14.20 |
| 33 | 20261208-1000-122 | SELL | corrective reversal | 12-08 10:00 | 12-08 10:05 | 12994.8 | 13004.9 | 12981.1 | 12-08 10:20 | 17.6 | 7.5 / 7.5 | 12-08 12:15 | yes, 12-08 11:00 (hourly) | ACTIVE → COMPLETED | yes | yes, 12-08 11:55 | – |
| 34 | 20261208-1300-124 | SELL | corrective reversal | 12-08 13:00 | 12-08 13:05 | 12989.9 | 13004.8 | 12981.6 | 12-08 14:35 | 15.0 | 0.1 / 0.1 | 12-08 15:15 | no | ACTIVE → COMPLETED | yes | yes, 12-08 15:10 | – |
| 35 | 20261208-1600-125 | SELL | corrective reversal | 12-08 16:00 | 12-08 16:05 | 13007.7 | 13017.5 | 12997.9 | 12-08 19:20 | 56.0 | 46.2 / 46.2 | 12-09 19:05 | yes, 12-08 21:00 (hourly) | ACTIVE → COMPLETED | no | yes, 12-08 22:35 | – |
| 36 | 20261208-1900-126 | BUY | countertrend reversal | 12-08 19:00 | 12-08 19:05 | 13013.6 | 13003.0 | 13043.1 | 12-08 22:30 | 15.1 | 4.5 / 4.5 | 12-09 12:40 | yes, 12-08 23:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 12-09 00:00) | buy 12-08T20:18 -1.8 |
| 37 | 20261208-2100-128 | BUY | countertrend reversal | 12-08 21:00 | 12-08 21:05 | 13016.1 | 13003.1 | 13043.1 | 12-08 22:30 | 17.6 | 4.6 / 4.6 | 12-09 12:40 | yes, 12-08 23:00 (hourly) | ACTIVE → INVALIDATED | no | no (invalidated, 12-09 00:00) | – |
| 38 | 20261209-0000-129 | SELL | no type named | 12-09 00:00 | 12-09 00:05 | 13014.8 | 13025.1 | 13000.5 | 12-09 03:05 | 10.9 | 0.6 / 0.6 | 12-09 06:50 | yes, 12-09 03:00 (hourly) | BROKEN → COMPLETED | yes | yes, 12-09 06:45 | sell 12-09T06:22 -14.0 |
| 39 | 20261209-0100-132 | BUY | no type named | 12-09 01:00 | 12-09 01:05 | 13017.6 | 13004.0 | 13027.6 | 12-09 06:40 | 17.8 | 4.2 / 4.2 | 12-09 08:15 | yes, 12-09 07:00 (hourly) | ACTIVE → COMPLETED | yes | yes, 12-09 07:50 | – |
| 40 | 20261209-0900-135 | BUY | no type named | 12-09 09:00 | 12-09 09:05 | 13024.2 | 13018.1 | 13035.6 | 12-09 11:10 | 8.8 | 2.7 / 2.7 | 12-09 11:55 | no | ACTIVE → COMPLETED | yes | yes, 12-09 11:55 | – |
| 41 | 20261210-0800-142 | BUY | no type named | 12-10 08:00 | 12-10 08:05 | 13025.0 | 13015.1 | 13035.6 | 12-10 08:10 | 19.3 | 9.4 / 9.4 | 12-10 10:05 | no | ACTIVE → COMPLETED | yes | yes, 12-10 09:30 | – |
| 42 | 20261210-1200-143 | SELL | no type named | 12-10 12:00 | 12-10 12:05 | 13016.0 | 13027.6 | 13012.7 | 12-10 12:20 | 12.3 | 0.7 / 0.7 | 12-10 12:55 | no | INVALIDATED → INVALIDATED | yes | no (invalidated, 12-10 12:10) | – |
| 43 | 20261210-1300-145 | SELL | no type named | 12-10 13:00 | 12-10 13:05 | 13012.7 | 13020.0 | 13000.5 | 12-10 13:20 | 18.9 | 11.6 / 30.0 | 12-10 13:30 | no | ACTIVE → ACTIVE | yes | yes, 12-10 13:35 | – |
| 44 | 20261211-0700-149 | SELL | no type named | 12-11 07:00 | 12-11 07:10 | 12917.3 | 12925.1 | 12901.8 | 12-11 07:20 | 56.6 | 48.8 / 48.8 | 12-11 17:25 | yes, 12-11 08:00 (hourly) | ACTIVE → INVALIDATED | yes | no (invalidated, 12-11 11:00) | – |
| 45 | 20261211-0800-150 | SELL | no type named | 12-11 08:00 | 12-11 08:25 | 12950.0 | 12967.6 | 12918.1 | 12-11 08:55 | 23.9 | 6.3 / 6.3 | 12-11 15:00 | yes, 12-11 09:00 (hourly) | ACTIVE → COMPLETED | yes | yes, 12-11 15:00 | sell 12-11T08:45 -13.0 |
| 46 | 20261211-1500-151 | SELL | no type named | 12-11 15:00 | 12-11 15:20 | 12919.0 | 12927.4 | 12907.1 | 12-11 15:25 | 18.0 | 9.6 / 9.6 | 12-11 17:15 | yes, 12-11 16:00 (hourly) | ACTIVE → ACTIVE | yes | yes, 12-11 17:20 | – |

### Movement beyond the original stop before the primary (the 46) vs matched random entries stopped first then reaching the primary

| Pips beyond the stop | STP (46), excluding the primary's candle | STP, including it | Random entries (share of 5429 stopped-then-primary cases) |
|---|---:|---:|---:|
| 0–2 | 8 | 8 | 9% |
| 2–5 | 8 | 8 | 12% |
| 5–10 | 11 | 11 | 14% |
| 10–15 | 4 | 3 | 11% |
| 15–20 | 3 | 3 | 7% |
| 20–30 | 5 | 5 | 11% |
| 30–50 | 4 | 5 | 14% |
| over 50 | 3 | 3 | 22% |
| median | 7.5 | 7.5 | |

### MAE before the primary (the 46)

Median 19.2 pips, quartiles 16.1 / 34.3, largest 98.4; the stop distance (risk) median 11.4.

Time from the stop to the primary: median 6.2 h, quartiles 1.9 / 14.2 h, longest 150.8 h. Primary before 20:30 UK on the entry day: 28 of 46.

Structural invalidation before the primary: 30 of 46 (hourly zone break 30, 4-hour structure break 0); not before: 16.

Planner status at the stop → at the primary (the 46): ACTIVE → INVALIDATED: 15; ACTIVE → COMPLETED: 12; INVALIDATED → INVALIDATED: 6; ACTIVE → ACTIVE: 4; COMPLETED → COMPLETED: 4; SUPERSEDED → SUPERSEDED: 1; ACTIVE → SUPERSEDED: 1; WAITING → INVALIDATED: 1; BROKEN → INVALIDATED: 1; BROKEN → COMPLETED: 1.

## Reconciliation: the planner's own record vs the independent outcome (5 trading days)

| Planner's recorded outcome | All published | Entered | Primary before the stop | Stop, then primary (before invalidation) | Stop, then primary (after invalidation) | Primary not reached | Not entered |
|---|---:|---:|---:|---:|---:|---:|---:|
| COMPLETED | 58 | 53 | 30 | 10 | 11 | 2 | 5 |
| INVALIDATED – destination reached before entry | 36 | 11 | 7 | 2 | 2 | 0 | 25 |
| INVALIDATED – other: structural levels changed at the pivot r | 22 | 13 | 5 | 2 | 3 | 3 | 9 |
| INVALIDATED – confirmed zone break (hourly close) | 21 | 21 | 1 | 0 | 12 | 8 | 0 |
| SUPERSEDED | 7 | 3 | 1 | 1 | 1 | 0 | 4 |
| INVALIDATED – structure break | 3 | 3 | 0 | 0 | 1 | 2 | 0 |
| INVALIDATED – other: supporting evidence changed: the primary | 2 | 1 | 0 | 1 | 0 | 0 | 1 |
| **all** | 149 | 105 | 44 | 16 | 30 | 15 | 44 |

The planner recorded 58 COMPLETED of 149 published (39%). Of the 46 stopped-then-primary, it recorded 21 as COMPLETED.

Planner COMPLETED time vs the bid exactly reaching the original primary (entered, reached): 51 cases; completion recorded before the exact touch in 33 (the planner's 3-pip touch rule), median difference -5 minutes.

## IG DEMO trades (STP structural, live since 7 Dec 22:36 UTC)

| Recommendation | IG trade | Close | Pips | Independent outcome of the recommendation (first interaction, 5 days) | Planner's record |
|---|---|---|---:|---|---|
| 20261204-1400-100 | sell 12-08T07:45 at 12990.1, stop 13006.1, TP 12917.3 | 12-08T10:27 the stop at IG | -16.0 | after the stop and after invalidation (stop 12-04 17:05, primary 12-10 15:00) | INVALIDATED – confirmed zone break (hourly close) |
| 20261208-0900-121 | buy 12-08T09:22 at 12991.0, stop 12981.9, TP 13010.5 | 12-08T11:07 the take profit at IG (19.5 pips) | 14.20 | after the stop, before invalidation (stop 12-08 09:10, primary 12-08 10:15) | COMPLETED |
| 20261208-1900-126 | buy 12-08T20:18 at 13016.6, stop 13003.0, TP 13077.0 | 12-08T20:30 20:30 UK close (IG's level) | -1.8 | after the stop and after invalidation (stop 12-08 22:30, primary 12-09 12:40) | INVALIDATED – other: structural levels changed at the pivot r |
| 20261209-0000-129 | sell 12-09T06:22 at 13010.3, stop 13024.3, TP 13000.5 | 12-09T07:47 the stop at IG (IG's level) | -14.0 | after the stop and after invalidation (stop 12-09 03:05, primary 12-09 06:50) | COMPLETED |
| 20261209-0000-130 | buy 12-10T08:30 at 13017.4, stop 12998.1, TP 13095.7 | 12-10T08:52 the stop at IG (trailed to 13016.0) (IG's level) | -1.4 | not reached (stop 12-09 06:55, primary not reached) | INVALIDATED – structure break |
| 20261209-0700-134 | buy 12-09T07:07 at 13008.2, stop 12994.4, TP 13035.6 | 12-09T11:56 the take profit at IG (27.4 pips) (IG's level) | 15.00 | before the stop (stop 12-09 19:05, primary 12-09 07:15) | COMPLETED |
| 20261209-1300-136 | buy 12-09T18:25 at 13041.0, stop 13028.5, TP 13083.8 | 12-09T19:00 not among IG's open positions (after the candle) | -12.5 | not reached (stop 12-09 19:00, primary not reached) | INVALIDATED – other: structural levels changed at the pivot r |
| 20261210-0000-137 | buy 12-10T07:46 at 13035.3, stop 13019.1, TP 13095.7 | 12-10T08:07 the stop at IG | -16.2 | not reached (stop 12-10 08:05, primary not reached) | INVALIDATED – confirmed zone break (hourly close) |
| 20261211-0800-150 | sell 12-11T08:45 at 12954.3, stop 12967.3, TP 12907.1 | 12-11T08:56 the stop at IG (IG's level) | -13.0 | after the stop and after invalidation (stop 12-11 08:55, primary 12-11 15:00) | COMPLETED |
| **total** | | | **-45.7** | | |

## Why eventual attainment does not pay: the arithmetic on the 105

- Primary before the stop: 44 × median 12.1 pips = +709.4 pips (bid distance, before the spread).
- Stop first (including the 46): 61 × median 12.4 pips = −741.8 pips.
- Neither stop nor primary within the horizon: 0.
- Stop-or-primary result: -32.4 pips on 105 recommendations (-0.31 per recommendation) before spread and management.

