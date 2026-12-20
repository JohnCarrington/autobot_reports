# Price-watcher references: validation C (vendor-price holdout, 21 weeks)

20 Dec 2026. This applies the pass test frozen in `movement_watcher_validation_preregistration_20261219.md` (addendum C)
exactly as written. Nothing was tuned, selected or changed after the runs. Nothing here reaches the live bot.

## What was run

- **Weeks:** the first complete Monday–Friday week of every month, Jan 2025 – Oct 2026. 2026-03-02 has no stored data
  and was not replaced, which leaves 21 weeks.
- **Code:**
  - the frozen `earlier_watch.py` (sha 8b7f9292…, checked before the run, recorded in `validation_C_sha.txt`);
  - `run_vendor.py` (69c406f6…), using the vendor 5-minute store, a 7-day warm-up and bars only.
- **Runs:** detached at lowest priority, finished 19 Dec 22:11 UTC, all 21 with rc=0.
- **Outputs:** `research/movement_recovery/out/earlier/vendor_<week>/summary.json`, scored by `valC/score_C.py`.
- **Reference turns:** 5,405 on 5 minutes, 285 on 1 hour, 54 on 4 hours.
- **Hold-time variants:** not judged, because there are no ticks in this data (as pre-registered).
- **Today's watcher:** the protected swing at the 5-minute close.

The pass test has three parts, all of which must be met:
- turns caught (sum) ≥ today's;
- share of signals after a real turn (pooled) ≥ today's;
- median of the weekly median delays ≤ today's, in minutes and in pips.

Per week, the tables count the weeks in which the candidate meets all three, and the weeks in which it is worse on every
measure.

## 5-minute frame (the one the watcher is for)

| candidate | turns caught | signals | after a real turn | false | delay min | delay pips | holds up pooled | weeks holding up | weeks worse on all |
|---|---|---|---|---|---|---|---|---|---|
| **today's: protected** | 1016 | 1267 | 90.1% | 126 | 20 | 10.6 | — | — | — |
| latest swing K=1 | 1543 | 2105 | 97.8% | 47 | 17.5 | 9.3 | **yes** | **20 of 21** | 0 |
| latest swing K=2 | 1166 | 1462 | 96.8% | 47 | 20 | 10.4 | **yes** | 8 | 0 |
| latest swing K=3 | 956 | 1172 | 93.1% | 81 | 20 | 10.7 | no (fewer turns, later in pips) | 1 | 1 |
| Williams rank ≥1 | 1346 | 1732 | 96.7% | 57 | 20 | 9.9 | **yes** | 17 | 0 |
| Williams rank ≥2 | 460 | 543 | 92.3% | 42 | 25 | 12.7 | no | 0 | 6 |
| pull-back 0.236 | 1505 | 2239 | 77.1% | 512 | 10 | 7.8 | no (more false) | 0 | 0 |
| pull-back 0.382 | 1180 | 1588 | 84.3% | 249 | 15 | 9.4 | no (more false) | 3 | 0 |
| pull-back 0.5 | 900 | 1150 | 86.9% | 151 | 20 | 10.6 | no | 0 | 1 |
| pull-back 0.618 | 687 | 867 | 87.3% | 110 | 20 | 11.9 | no | 0 | 3 |
| pull-back 0.786 | 461 | 561 | 88.6% | 64 | 22.5 | 13.1 | no | 0 | 9 |
| lower-frame flip | — | — | — | — | — | — | not evaluable: it has no 5-minute signal by construction | | |

**Reading:**
- Three candidates hold up on unseen prices: the latest swing point at K = 1 and K = 2, and Williams rank ≥ 1. They
  catch more turns with far fewer false signals: 47–57 false against 126, while catching 15–52% more turns.
- **K = 1 is the only one that holds up week by week**: 20 of 21 weeks, and worse on every measure in none.
- **They are not much earlier.** K = 1's typical delay is 2.5 minutes and 1.3 pips shorter. Williams rank ≥ 1 is equal in
  minutes and 0.7 pips shorter. K = 2 is equal in minutes and 0.2 pips shorter. The gain is mainly *more turns
  recognised with fewer false signals*, not an earlier signal at the 5-minute close.
- The pull-back shares are earlier at 0.236 and 0.382, but they buy that with many more false signals, so they fail.
  This repeats period A and the in-sample result.

## 1-hour and 4-hour frames

On these frames the turns are few (285 and 54 over 21 weeks). Several weeks have no delay to measure, and the
weekly-median delay is taken over different numbers of weeks for each candidate. These results are reported as
pre-registered, but they are thin.

**1 hour:** today's watcher caught 46 turns, with 76.5% of signals after a real turn and a delay of 240 min / 33.8 pips.

| candidate | turns caught | after a real turn | delay min | delay pips | holds up pooled | weeks holding up |
|---|---|---|---|---|---|---|
| latest swing K=1 | 92 | 87.0% | 190 | 26.6 | yes | 5 |
| latest swing K=2 | 77 | 86.3% | 235 | 28.2 | yes | 7 |
| latest swing K=3 | 56 | 85.6% | 235 | 33.6 | yes | 8 |
| Williams rank ≥1 | 71 | 82.7% | 212.5 | 29.4 | yes | 4 |
| pull-back 0.382 | 51 | 81.4% | 190 | 27.8 | yes | 4 |
| others | | | | | no | |

The lower-frame flip is earlier (110 min) but only 60.4% of its signals come after a real turn, so it fails.

**4 hours: no candidate holds up.** Every candidate that catches more turns does it with a lower share of signals after
a real turn than today's 88.4%.

## In-sample comparison: Williams on 14–18 Dec ticks (not independent)

For completeness, the Williams family on the 14–18 Dec ticks (the period the other candidates were found on). The
5-minute frame has 251 turns.

| candidate | turns caught | false | after a real turn | delay min | delay pips |
|---|---|---|---|---|---|
| today's (protected, close) | 43 | 2 | 96.1% | 25 | 13.4 |
| latest swing K=1, held 60 s | 74 | 1 | 99.0% | 15 | 6.4 |
| Williams ≥1, close | 57 | 1 | 98.6% | 20 | 9.1 |
| Williams ≥1, held 60 s | 64 | 1 | 98.8% | 15 | 6.5 |
| Williams ≥1, held 0 s | 85 | 15 | 89.4% | 10 | 5.4 |
| Williams ≥2, close | 25 | 0 | 100% | 20 | 13.5 |

The hold-time variants, where most of the in-sample earliness came from, can only be judged on unseen ticks. That is
validation B, which runs by itself after the first five tick days from 20 Dec 22:00.

## Where this leaves the watcher

- Across 21 unseen weeks, watching the latest 5-minute swing point (K = 1) instead of the protected swing holds up on
  every measure, week by week. Williams rank ≥ 1 and K = 2 hold up pooled but less consistently.
- At the 5-minute close, none of them is materially earlier. Any earliness from holding for T seconds is still unproven
  until B.
- **The owner chooses.** Nothing is selected or built into the watcher from this result. The watcher stays context only
  (owner, 19 Dec), and no candidate reads a 5-minute turn as a higher-timeframe change.
