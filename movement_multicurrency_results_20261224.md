# Movement-based multi-currency build: acceptance results (24 December 2026)

Specification: *AutoBot Movement-Based Multi-Currency Implementation Specification*, 24 December 2026, with the seven further requirements.
Code: branch `dev/movement-multicurrency-20261224`, commit `5087e69`, on `rebuild/v1.15-20261224` (85a21eb). Nothing was deployed, activated or changed in production.

## Result

**NO FINANCIAL ACCEPTANCE. No profile passed the financial gates.**

* The best profile, confirmed intraday (E), made **+53.0 pips (+£53, +0.53%) in all of 2025**, profit factor 1.09 where 1.20 is required, and
  lost £55 under the combined cost stress. It lost 8.7 pips in 2024 and 13.7 in January and February 2026.
* The long campaigns (B, C) opened four trades in 26 months and lost money. They are not shown to work.
* The portfolio (F) did not beat E, its strongest part.
* The target of 2,000 pips a month is missed by about 1,996 a month in 2025 by the best profile.
* The movement filter does remove most of the raw triggers' losses (2025: −888 pips to +53), mainly by not trading. That is not a profit.
* All profiles that need other pairs' history (D, three of them) are **NOT TESTED**: no synchronised history of the 28 pairs exists here.
* v1.15 itself is unchanged and still **fails** its functional acceptance (109 of 118 requirements, −9.0 pips over 11 days). This build does not repair that.

## Financial tests

GBPUSD, recorded ticks with the recorded spread, £10,000 at the start of each period, 0.25% risk a trade, smallest stake £0.50 a pip, one
second from decision to fill, stops filled at the price that reached them. 2024 is development, 2025 the pseudo-holdout the gates are judged
on, January and February 2026 a robustness check; none of it is unseen data. The prospective holdout is NOT TESTED.

| Profile | Period | Trades (groups) | Won / lost | Net pips | Net £ | Return | PF | Max drawdown | Nights |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B LONG_SLOW | 2024 | 2 (2) | 1 / 1 | -37.6 | -17.35 | -0.17% | 0.143 | 0.326% | 0 |
| B LONG_SLOW | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| B LONG_SLOW | Jan–Feb 2026 | 1 (1) | 0 / 1 | -23.0 | -11.50 | -0.12% | – | 0.181% | 0 |
| C LONG_CROSS | 2024 | 2 (2) | 1 / 1 | -37.6 | -17.35 | -0.17% | 0.143 | 0.326% | 0 |
| C LONG_CROSS | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| C LONG_CROSS | Jan–Feb 2026 | 1 (1) | 0 / 1 | -23.0 | -11.50 | -0.12% | – | 0.181% | 0 |
| C, cross agreement on every entry | 2024 | 1 (1) | 0 / 1 | -40.5 | -20.25 | -0.20% | – | 0.326% | 0 |
| C, cross agreement on every entry | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| C, cross agreement on every entry | Jan–Feb 2026 | 0 (0) | 0 / 0 | +0.0 | +0.00 | +0.00% | – | 0.0% | 0 |
| C, held through news | 2024 | 2 (2) | 1 / 1 | -25.8 | -5.55 | -0.06% | 0.726 | 1.053% | 3 |
| C, held through news | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| C, held through news | Jan–Feb 2026 | 1 (1) | 0 / 1 | -23.0 | -11.50 | -0.12% | – | 0.181% | 0 |
| C, flat every evening | 2024 | 2 (2) | 1 / 1 | -37.6 | -17.35 | -0.17% | 0.143 | 0.326% | 0 |
| C, flat every evening | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| C, flat every evening | Jan–Feb 2026 | 1 (1) | 0 / 1 | -23.0 | -11.50 | -0.12% | – | 0.181% | 0 |
| C, held over weekends | 2024 | 2 (2) | 1 / 1 | -37.6 | -17.35 | -0.17% | 0.143 | 0.326% | 0 |
| C, held over weekends | 2025 | 1 (1) | 0 / 1 | -43.3 | -21.65 | -0.22% | – | 0.227% | 0 |
| C, held over weekends | Jan–Feb 2026 | 1 (1) | 0 / 1 | -23.0 | -11.50 | -0.12% | – | 0.181% | 0 |
| E INTRADAY | 2024 | 41 (33) | 19 / 22 | -8.7 | -8.70 | -0.09% | 0.971 | 1.636% | 0 |
| E INTRADAY | 2025 | 83 (59) | 40 / 43 | +53.0 | +53.00 | +0.53% | 1.094 | 1.808% | 0 |
| E INTRADAY | Jan–Feb 2026 | 3 (3) | 1 / 2 | -13.7 | -13.70 | -0.14% | 0.545 | 0.166% | 0 |
| E, native triggers without the filter | 2024 | 1117 (768) | 524 / 592 | -910.1 | -961.40 | -9.61% | 0.883 | 9.872% | 0 |
| E, native triggers without the filter | 2025 | 1172 (772) | 551 / 621 | -888.2 | -888.20 | -8.88% | 0.894 | 10.002% | 0 |
| E, native triggers without the filter | Jan–Feb 2026 | 192 (123) | 93 / 99 | -126.4 | -126.40 | -1.26% | 0.903 | 3.019% | 0 |
| E, ended by the movement | 2024 | 39 (35) | 14 / 25 | +32.6 | +32.60 | +0.33% | 1.175 | 1.344% | 0 |
| E, ended by the movement | 2025 | 70 (59) | 25 / 45 | -95.5 | -95.50 | -0.95% | 0.788 | 2.319% | 0 |
| E, ended by the movement | Jan–Feb 2026 | 3 (3) | 1 / 2 | -4.4 | -4.40 | -0.04% | 0.788 | 0.117% | 0 |
| F PORTFOLIO | 2024 | 42 (34) | 19 / 23 | -57.1 | -36.85 | -0.37% | 0.884 | 1.607% | 0 |
| F PORTFOLIO | 2025 | 83 (59) | 40 / 43 | +25.1 | +46.75 | +0.47% | 1.082 | 1.869% | 0 |
| F PORTFOLIO | Jan–Feb 2026 | 4 (4) | 1 / 3 | -36.7 | -25.20 | -0.25% | 0.394 | 0.281% | 0 |

"Trades (groups)": related entries of one movement count as one group. Where pips and pounds differ in sign or size, the stakes differed.

### Gates (2025)

| Profile | net positive | profit factor 1.20 | drawdown at most 10% | median month positive | 50 independent groups | positive under combined stress | no trade over a quarter of the gains | financing known | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| B LONG_SLOW | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| C LONG_CROSS | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| C, cross agreement on every entry | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| C, held through news | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| C, flat every evening | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| C, held over weekends | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | FAIL | PASS | **FAIL** |
| E INTRADAY | PASS | FAIL | PASS | FAIL | PASS | FAIL | PASS | PASS | **FAIL** |
| E, native triggers without the filter | FAIL | FAIL | FAIL | FAIL | PASS | FAIL | PASS | PASS | **FAIL** |
| E, ended by the movement | FAIL | FAIL | PASS | FAIL | PASS | FAIL | PASS | PASS | **FAIL** |
| F PORTFOLIO | PASS | FAIL | PASS | FAIL | PASS | FAIL | PASS | PASS | **FAIL** |

"Financing known" passes only because no counted position was held overnight. The broker's overnight rates are not known here, so any
overnight result would be BLOCKED, not a net pass.

### Cost stress (2025, net £, trades in brackets)

| Profile, 2025 net £ | recorded | slip | spread | night | combined | small_stake |
|---|---:|---:|---:|---:|---:|---:|
| B LONG_SLOW | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -67.01 (12) |
| C LONG_CROSS | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -67.01 (12) |
| C, cross agreement on every entry | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -52.66 (8) |
| C, held through news | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -25.77 (9) |
| C, flat every evening | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -67.92 (14) |
| C, held over weekends | -21.65 (1) | -22.15 (1) | -21.95 (1) | -21.65 (1) | -22.45 (1) | -44.94 (12) |
| E INTRADAY | +53.00 (83) | -32.60 (79) | +30.90 (78) | same | -55.20 (76) | +70.78 (83) |
| E, native triggers without the filter | -888.20 (1172) | -907.60 (428) | -904.50 (597) | same | -905.10 (394) | -865.49 (1105) |
| E, ended by the movement | -95.50 (70) | -165.50 (70) | -132.10 (68) | same | -200.10 (68) | -102.81 (70) |
| F PORTFOLIO | +46.75 (83) | -38.35 (79) | +24.05 (78) | +46.75 (83) | -61.55 (76) | +33.68 (85) |

slip: 0.5 pip worse on each side. spread: 1.5 times the recorded one. night: 1.5 pips a night. combined: all three. small_stake: any stake
size allowed, to show the campaigns without the £0.50 minimum. That minimum is why they hardly trade: 0.25% of £10,000 is £25, and a structural
stop beyond 50 pips then needs less than the smallest stake. Without it they made 28 trades in 26 months (C) and still lost: £7.71, £67.01 and
£7.39 in the three periods, before any financing.

### Net pips per month (recorded costs, trades in brackets)

| Month | LONG_SLOW | LONG_CROSS | INTRADAY | INTRADAY_MOVEMENT_EXIT | INTRADAY_NATIVE | PORTFOLIO |
|---|---:|---:|---:|---:|---:|---:|
| 2024-01 | +0.0 (0) | +0.0 (0) | +0.0 (0) | +0.0 (0) | -200.9 (90) | +0.0 (0) |
| 2024-02 | +0.0 (0) | +0.0 (0) | +0.0 (0) | +0.0 (0) | -213.5 (89) | +0.0 (0) |
| 2024-03 | +0.0 (0) | +0.0 (0) | -11.6 (2) | +8.9 (2) | +162.1 (81) | -11.6 (2) |
| 2024-04 | +0.0 (0) | +0.0 (0) | +54.7 (8) | +55.3 (5) | +24.2 (93) | +54.7 (8) |
| 2024-05 | +0.0 (0) | +0.0 (0) | -15.0 (1) | -1.0 (1) | +69.8 (80) | -15.0 (1) |
| 2024-06 | +2.9 (1) | +2.9 (1) | -52.5 (7) | -39.5 (8) | -134.0 (81) | -49.6 (8) |
| 2024-07 | +0.0 (0) | +0.0 (0) | -15.2 (1) | -3.5 (1) | -92.0 (73) | -15.2 (1) |
| 2024-08 | +0.0 (0) | +0.0 (0) | -5.8 (4) | -23.5 (5) | -88.5 (98) | -5.8 (4) |
| 2024-09 | +0.0 (0) | +0.0 (0) | -6.6 (5) | -20.7 (5) | -231.8 (110) | -6.6 (5) |
| 2024-10 | +0.0 (0) | +0.0 (0) | -15.1 (1) | -10.8 (1) | -35.8 (106) | -15.1 (1) |
| 2024-11 | -40.5 (1) | -40.5 (1) | +52.2 (8) | +74.5 (7) | -112.8 (104) | +0.9 (8) |
| 2024-12 | +0.0 (0) | +0.0 (0) | +6.2 (4) | -7.1 (4) | -108.2 (101) | +6.2 (4) |
| 2025-01 | +0.0 (0) | +0.0 (0) | +134.8 (7) | +42.7 (5) | -234.2 (124) | +134.8 (7) |
| 2025-02 | +0.0 (0) | +0.0 (0) | -16.1 (11) | +3.0 (8) | -63.9 (97) | -16.1 (11) |
| 2025-03 | +0.0 (0) | +0.0 (0) | +38.1 (8) | +45.7 (6) | -25.1 (103) | +38.1 (8) |
| 2025-04 | +0.0 (0) | +0.0 (0) | +8.4 (6) | -35.6 (5) | -86.7 (135) | +8.4 (6) |
| 2025-05 | +0.0 (0) | +0.0 (0) | +0.6 (3) | +7.5 (2) | -121.0 (127) | +0.6 (3) |
| 2025-06 | +0.0 (0) | +0.0 (0) | -59.5 (6) | -63.7 (6) | -123.7 (113) | -59.5 (6) |
| 2025-07 | +0.0 (0) | +0.0 (0) | +17.5 (11) | +6.0 (8) | +129.4 (122) | +17.5 (11) |
| 2025-08 | +0.0 (0) | +0.0 (0) | +17.6 (3) | +24.0 (3) | -37.4 (89) | +17.6 (3) |
| 2025-09 | +0.0 (0) | +0.0 (0) | -11.2 (4) | -8.0 (3) | -46.4 (90) | -11.2 (4) |
| 2025-10 | -43.3 (1) | -43.3 (1) | -9.1 (15) | -52.1 (15) | -131.0 (100) | -37.0 (15) |
| 2025-11 | +0.0 (0) | +0.0 (0) | -42.3 (3) | -25.2 (3) | -148.2 (72) | -42.3 (3) |
| 2025-12 | +0.0 (0) | +0.0 (0) | -25.8 (6) | -39.8 (6) | +0.0 (0) | -25.8 (6) |
| 2026-01 | +0.0 (0) | +0.0 (0) | -13.7 (3) | -4.4 (3) | -162.4 (94) | -13.7 (3) |
| 2026-02 | -23.0 (1) | -23.0 (1) | +0.0 (0) | +0.0 (0) | +36.0 (98) | -23.0 (1) |

INTRADAY_NATIVE stops in November 2025 because the account reached its 10% drawdown limit.

### Why trades were refused

E in 2025: 6,013 triggers, 83 trades. An idea may fail several checks: hourly structure not confirmed 2,250; against the Daily or 4-hour
direction 2,219; no price within three seconds of the trigger 1,548; outside hours 1,264; 5-minute structure not confirmed 867; too little room
498. Long campaigns in 2025, 151 signals: first hourly obstacle nearer than the stop 80, Daily not confirmed 76,
Weekly opposed 50, 4-hour not confirmed 28, the movement had already failed 25, stake below the minimum 20.

### Recovered research and controls

| Item | Result |
|---|---|
| REF3 hourly rejection study | reproduced: +23.38 / +15.78 / +30.66 net pips a month |
| REF4 cross-confirmation study | reproduced, output files identical |
| Ported hourly channel against the original events | identical: 94, 53 and 51 events |
| G, trend-following control | reproduced: 2024 +271.6 pips (67 trades, PF 1.33), 2025 +313.3 (54, PF 1.37) |
| A, v1.15 on its 11 fixed days | −9.0 pips, 108 trades, PF 0.98 |
| A-risk, the same trades at 0.25% risk, one position per pair | −£40.25, 68 trades, PF 0.86 |
| A and A-risk over the whole archive | NOT TESTED: about eight minutes of computing for each day |

The control G beats every new profile in both years. It is a control, not a proposal, and its trades were not put through these gates.

## Functional tests

| Check | Result |
|---|---|
| Full v1.15 functional acceptance on this branch, all 11 fixed days including the whole of 22 and 23 December | **FAILED: 109 of 118 requirements**, 108 trades, −9.0 pips, 381 s (limit 600 s, target 300 s missed) |
| Parity with v1.15 | EXACT: every trade, decision, paper order, context change and reading of the 11 days is byte-identical |
| Full test suite on the final code | PASS: 5,235 passed, 0 failed, 7 skipped; the 11 replay-accounting tests that need numpy passed separately. An earlier run had six failures, all in new code; they were fixed there and no existing test was changed for them |
| Orders | through the real order sender and safety rules, against a pretend broker only. No broker confirmation exists: NOT TESTED |
| Collection from the broker's live stream for 28 pairs | NOT TESTED: pretend stream only |

The timed acceptance judges v1.15's own strategies. The new profiles were run separately over 14 to 23 December and the archive (above and below).

### The nine requirements v1.15 did not meet

v1.15's own results are unchanged by this build. What the new assessment and profiles did in the same windows:

| Day | v1.15 requirement not met | In this build |
|---|---|---|
| 15 Dec 2026 | Range trades on the wrong side of the middle (2 of 3 right) | No range model is wired in. E refused all 7 triggers. Avoided, not solved |
| 15 Dec 2026 | Failed breakout not recognised by 19:42 | **Still not met.** The hourly reading stayed "ranging"; the 5-minute turned down at 19:35 |
| 16 Dec 2026 | A pullback once called a reversal | Hourly never read a reversal ("emerging down", "ranging" from 14:25), though the 5-minute read up from 14:10 to 15:50. No buy opened |
| 17 Dec 2026 | Reversal not recognised by 16:06 | **Still not met.** The hourly changed seven times and the Daily stayed down |
| 17 Dec 2026 | No buy in the reversal | **Still not met.** All 3 buys refused: against the Daily, hourly not confirmed |
| 21 Dec 2026 | No buy in the rise | **Still not met.** "Developing reversal up" was read at 10:45, but all 4 buys were refused |
| 22 Dec 2026 | No buy in the emerging rise | **Still not met.** All 3 buys refused. The unfiltered triggers bought twice: +9.9 and −12.0 |
| 23 Dec 2026 | Fall not recognised by 12:18 | **Still not met.** Hourly confirmed the fall at 13:00. One sell, 15:15, −15.3 pips |
| 24 Sep 2025 | No sell in the slow fall | **Still not met.** "Emerging down" from 07:40, but all 13 sells refused. The unfiltered triggers sold four times: +12.8 net |

The filter that spares losses is the same one that misses these moves: it waits for an established hourly direction and will not trade against
the Daily. v1.15 also has one component never exercised on these days, the failed premise exit; it is not shown to work.

On 14 to 23 December E and F each opened one trade (−15.3 pips); the long campaigns opened none.

## What was built

* **Collection:** finished 5-minute candles for up to 28 major pairs on the existing stream and store, bigger candles built from them, ticks for
  set-ups and open positions, permanent compressed and checked tick files with an archive copy, all apart from trading. It was tested against a pretend
  stream only: which pairs the broker offers this account is not yet known, and it starts only after the owner runs the market look-up.
* **Assessment:** currency strength from the other pairs, one pair assessment from Weekly to 5 minutes, movement identity, protected levels.
* **Trading:** 13 fixed profiles, campaigns that may be held overnight and for days with a stop at the broker, account-wide risk limits, restart
  recovery, and one dashboard card. Orders use the existing sender and safety rules. A profile can be loaded only by the replay.
* **Not built:** a range model and range-edge events for the new profiles. Details and labels (recovered, proposed, not available): `docs/MOVEMENT_MULTICURRENCY.md`.

## What to know about these figures

* **Tick clock.** The archive's correction file is an hour out in the weeks between the American and British clock changes and five hours out in
  January and February 2026. These tests use the clock verified on 565 weekdays against the candles. Older studies that used the file are affected in those weeks.
* **2024 starts late.** The archive begins in December 2023, so the recovered hourly channel has no direction until March 2024: no filtered trade before then.
* From January 2026 the candles and the ticks come from different sources, about 0.8 pip apart.
* The stake is also capped at 1.5 times the account in one currency. With a 15-pip stop that cap, not the 0.25%, sets the size.
* The first run let hourly swings of any age block a campaign. That was my error: v1.15 looks back 600 hourly candles. It was corrected to match v1.15 and
  **everything was run again**; the figures above are the second run. E changed from +21.2 to +53.0 pips in 2025. The verdict is the same in both.
* Every fill of the 57 archive runs (10,521 trades) was checked again against the ticks by separate code: no disagreements.
* Margin (4%) is an estimate.

## Decisions needed from the owner before any demo use

1. Which pairs may be traded, and the look-up of what the broker offers.
2. Holding overnight (proposed yes), over weekends (no) and through big news (no).
3. No fixed take profit on campaigns and movement exits.
4. The risk, exposure, margin and drawdown limits, and the starting equity.
5. The financial acceptance thresholds.
6. A source for multi-pair history and overnight rates, and where the archive copy is kept.
7. v1.15's own open policies P1 to P4.

With no profile accepted, there is no case for activating any of them.

## Files

`movement_multicurrency_20261224_summary.json` (all figures, costs and refusals), `_monthly.csv`, `_trades.csv` (every trade), `_nine.json` (readings in the nine windows), `_manifest.json` (hashes of inputs, profiles and runs).
