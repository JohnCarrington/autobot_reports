# Overnight findings, 16 Dec 2026: integrated regression, O-1 test failures, STP Bi difference

Findings only. Nothing was changed, merged or deployed. Production is still paused for new entries (`/opt/autobot` at `5b5019e`).

## 1. Integrated regression suite (P-2/PEC + PR-2 + Bi)

- **Code:** integration worktree `874f8d4`, which is production `5b5019e` plus three patches: P-2/PEC (`aad098d8`), PR-2 (`e1e62ab9`) and Bi (`3480bdb`). All new switches are off by default.
- **Run:** 15 Dec 20:13–21:57 UTC.
- **Result: 3 failed, 3,998 passed, 6 skipped.** The 6 skips are long-standing ones that need data not supplied, such as a vendor tick archive.
- **The 3 failures:**

| Failing test | Cause | Source | Passes on production `5b5019e` |
|---|---|---|---|
| `test_planner::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet` | `analyser/structural_levels.py`, which only P-1 uses, imports the planner's 4-hour swing code. The architecture rule says no trading part may use the planner | exhaustion patch, P-1 code. P-1 failed acceptance and is kept off | yes |
| `test_stp_exit_corrections_20261209::test_the_trade_manager_still_never_names_stp` | the PR-2 docstring in `trade_manager/manager.py` names "STP structural" | PR-2 | yes |
| `test_stp_integration::test_T49_the_analyser_never_sees_stp_levels` | the same docstring | PR-2 | yes |

- **Bi caused no failure.**
- **PR-2 follow-up:**
  - After the suite, the PR-2 docstring was reworded; the tests were not changed (integration-local commit `3281513`).
  - The re-run of the affected tests gave 142 passed and 1 failed. The one failure is the P-1 planner-boundary test.
  - The reworded PR-2 has not been through a full suite.
- **Targeted tests of each intended enabled configuration (same run):**

| Feature | Tests | Result |
|---|---|---|
| P-2/PEC | `test_pec_20261215`, `test_exhaustion_p1_p2_20261215`, `test_pec_real_candles_20261215`, `test_exhaustion_p1_p2_real_candles_20261215` | 20, 44, 13 and 12 passed |
| PR-2 | `test_emerging_ladder_ema_pullback_opt_out_20261215`, `test_emerging_ladder` | 14 and 41 passed |
| Bi | `test_stp_observed_extreme_20261215` | 16 passed |

- **Not tested:** all the new switches on together. Each feature's tests switch on only that feature.
- **Open owner decision:** what to do about the P-1 planner-boundary failure. The exhaustion report (`09582ab`, options a/b/c) recommends (a): it keeps P-2 + PEC free of the boundary breach.
- **Sources:** `stp_observed_extreme_verification_20261215.md` §3.3–3.4 and `exhaustion_pec_implementation_20261215.md` §5. This section brings the two together; it adds no new run.

## 2. The three O-1 test failures, checked against unchanged production code

- **O-1 full suite:**
  - Branch `opportunity-recording-20261215` at `251fd22`.
  - Ran 15 Dec 21:58 – 16 Dec 01:09 UTC.
  - Result: **3 failed, 3,893 passed, 6 skipped.**
- **Check run on 16 Dec:**
  - The same three tests were run on clean archives of `5b5019e` and `251fd22`.
  - Both runs used the same interpreter, at `nice 19`.

| Test | Production `5b5019e` | O-1 `251fd22` |
|---|---|---|
| `test_market_context::test_only_strategy_admission_reads_the_context` | pass | **fail** |
| `test_planner::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet` | pass | **fail** |
| `test_regime_admission::test_only_the_admission_path_reads_the_regime_and_the_context` | pass | **fail** |

- **Cause:** all three are architecture-boundary tests, and all three trip on one new file, `trading/opportunity.py`.
  - It imports `analyser.context.ContextBefore` and `analyser.context.published_before`. Only the admission path, `strategies/replay.py` and `trading/engine.py` may do that.
  - It reads the planner's published `current.json` through `stp.source`. The planner test forbids any mention of "planner" in a trading part.
- **What the module does:**
  - It is the O-1 recording module. Its output is written onto idea and trade records and is never read back.
  - The only engine changes are extra record fields (`**opportunity_fields(...)`). With the switch off, nothing is added.
  - No decision path changes.
- **Production code is not involved:** the failures exist only because of O-1's new file.
- **Owner decision required. Either:**
  - **(i)** approve adding `trading/opportunity.py` to the three tests' allowed lists as a recording-only reader, or
  - **(ii)** have O-1 move or reshape the recorder so that it stays within the existing boundaries.
- No test was amended.

## 3. STP with Bi: the −100.1-pip difference, trade by trade

### 3.1 What was compared

- **Replay:**
  - Run by lane A on the integration code `874f8d4`.
  - Weeks: 16–20 Nov, 7–11 Dec, and 14 Dec to 15 Dec 13:00.
  - The only difference between the variants is `STP_OBSERVED_EXTREME_REFERENCE`.
- **Results:**
  - STP net: baseline **+42.6**, Bi **−57.5**, a difference of **−100.1**.
  - Other strategies are identical in both variants: 99 trades, +109.9.
- **Matching:** trades are matched by direction, open time and fill.
  - 46 trades are in both variants with identical pips: 0 difference.
  - 46 trades are only in Bi: **−116.4**.
  - 6 trades are only in the baseline: **−16.3**.
  - −116.4 − (−16.3) = **−100.1**.
- **Recommendation quality**, independent of execution:
  - Start at the trade's entry candle.
  - Question: does the bid reach the recommendation's first destination (intermediate, otherwise primary) before it reaches the recommendation's structure-break invalidation?
  - Horizon: to the end of the replay week.
  - Source: the stored 5-minute candles, read-only.
- **Execution:** fill against the zone, and the stop.
- **Management:** exit kind, and best and worst excursion while open.
- **Caveats:**
  - The replay fills on four synthetic ticks per candle (open, the two extremes, close).
  - Outcomes are measured on the bid side.
  - Three weeks are a code and behaviour check, not a profitability verdict.

### 3.2 Where the −100.1 comes from

| Component | Trades | Pips | What it is |
|---|---|---|---|
| Observed-extreme recommendations that were **invalidated first** | 17 (15 BUY) | **−120.1** | recommendation quality |
| Observed-extreme recommendations that reached **neither** destination nor invalidation by week end | 6 (all BUY) | **−43.6** | recommendation not delivered; the trades closed on the zone-break stop (5) or by a close (1) |
| Observed-extreme recommendations that reached the **destination first** | 17 | **+53.2** | recommendation good; 10 wins, 5 flat, 2 losses |
| Confirmed-swing trades shifted in time by Bi's extra positions | 6 Bi-only (−5.9) against 6 baseline-only (−16.3) | **+10.4** | execution timing: the same zones (16, 18, 19 and 20 Nov), entered minutes apart |
| **Total** | | **−100.1** | |

### 3.3 Recommendation quality against execution and management

- **Recommendation quality is the main cause.**
  - Of the 40 observed-extreme trades, 17 were invalidated before they reached a destination. They lost −120.1.
  - In 12 of the 17, the invalidation level (the observed extreme) was under 6 pips from the fill. The median was 3.5 pips, against 9.7 for the recommendations that worked.
  - These recommendations were published while price was still at, or extending beyond, the observed extreme. Clear examples:
    - 14 Dec 17:04–19:57: four BUYs, invalidation 0.2–0.6 pips away, −29.7 in total.
    - 19 Nov 15:02–17:09: four BUYs into a falling market, −31.8 in total.
    - 15 Dec 06:00–06:12: two BUYs, −20.5 in total.
- **Recommendations not delivered:** −43.6 over 6 trades, all BUYs.
  - Price went neither way far enough within the week.
  - The trades were closed by their zone-break stop, which is tighter than the recommendation's invalidation (5 of them), or by a close (1).
- **Execution:**
  - Every fill was inside its zone. No fill was outside the zone or late against it.
  - The +10.4 from timing shifts favours Bi.
  - In 23 of the 40 observed-extreme trades the stop was wider than the distance to the invalidation level. The zone-break stop sits beyond the observed extreme, so these trades could only lose at the full stop once invalidated.
- **Management:** about −12 pips realised, and some value not captured.
  - 7 of the 17 good recommendations ended at or below 0. Two were losses (−12.1); five closed at 0.0.
  - In 5 of these 7 trades, price went further than the first destination, but the trade still closed at 0.0 or below.
  - The trade manager moved the stop to break-even once price reached the first-destination distance. The take profit is a farther destination, and price came back to entry first.
  - Example: 20 Nov 11:57 BUY. It reached +34.1, the stop moved to break-even at 13:00, and it closed at 0.0 at 18:35.
  - This is the approved break-even rule working as designed, not a defect. It costs the good recommendations about 12 pips realised.
- **Conclusion:** the −100.1 is almost entirely recommendation quality. Observed-extreme recommendations that were invalidated or never delivered cost −163.7. The good ones earned +53.2. Execution was clean, and its timing shift was +10.4 in Bi's favour.

### 3.4 Every trade that differs between the variants (52)

The distance columns are in pips from the fill. "Best / worst" are the best and worst excursions while the trade was open.

| # | Variant | Opened (UTC) | Dir | Recommendation reference | Fill | Stop pips | To first destination | To invalidation | Recommendation outcome (time) | Best / worst while open | Close | Pips |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | baseline only | 11-16 07:01 | SELL | confirmed swing | 13195.9 | 12.2 | 5.4 | 58.0 | destination first (11-16 09:35) | 0 / 10.6 | stopped by IG | -12.2 |
| 2 | Bi only | 11-16 07:04 | SELL | confirmed swing | 13202 | 6.1 | 11.5 | 51.9 | destination first (11-16 09:35) | 4.6 / 4.5 | stopped by IG | -6.1 |
| 3 | Bi only | 11-16 08:02 | BUY | observed extreme | 13202.1 | 14.9 | 2.2 | 9.7 | destination first (11-16 08:00) | 2.9 / 1.5 | stopped by IG | +1.1 |
| 4 | Bi only | 11-16 09:01 | BUY | observed extreme | 13216.5 | 7.3 | 10.6 | 24.1 | invalidated first (11-16 09:30) | 8.0 / 6.5 | stopped by IG | -7.3 |
| 5 | Bi only | 11-16 10:01 | BUY | observed extreme | 13190.2 | 17.6 | 3.0 | 7.7 | destination first (11-16 10:10) | 3.7 / 5.6 | stopped by IG | +1.5 |
| 6 | Bi only | 11-16 12:01 | BUY | observed extreme | 13195.5 | 9.4 | 8.8 | 16.4 | destination first (11-16 13:30) | 9.7 / 4.7 | stopped by IG | +4.4 |
| 7 | Bi only | 11-16 15:01 | BUY | observed extreme | 13186.1 | 13.7 | 7.1 | 7.0 | destination first (11-16 15:15) | 14.9 / 1.5 | stopped by IG | +3.5 |
| 8 | Bi only | 11-17 14:01 | BUY | observed extreme | 13183.3 | 15.3 | 6.4 | 18.3 | destination first (11-17 14:00) | 17.1 / 1.5 | take profit hit at IG | +12.3 |
| 9 | Bi only | 11-18 09:02 | BUY | observed extreme | 13150.7 | 7.0 | 17.3 | 3.1 | destination first (11-18 09:40) | 24.9 / 2.7 | stopped by IG | +8.7 |
| 10 | baseline only | 11-18 12:37 | SELL | confirmed swing | 13154.3 | 11.2 | 14.1 | 76.6 | destination first (11-18 16:20) | 3.1 / 9.9 | stopped by IG | -11.2 |
| 11 | Bi only | 11-18 12:46 | SELL | confirmed swing | 13158.4 | 7.1 | 18.2 | 72.5 | destination first (11-18 16:20) | 7.2 / 4.1 | stopped by IG | -7.1 |
| 12 | baseline only | 11-18 16:01 | SELL | confirmed swing | 13148.8 | 17.2 | 8.6 | 82.1 | destination first (11-18 16:20) | 4.7 / 5.1 | close | +7.1 |
| 13 | Bi only | 11-18 16:04 | BUY | observed extreme | 13148.7 | 8.2 | 19.3 | 3.7 | invalidated first (11-18 16:00) | 3.7 / 6.0 | stopped by IG | -8.2 |
| 14 | Bi only | 11-18 16:06 | SELL | confirmed swing | 13149 | 17.0 | 8.8 | 81.9 | destination first (11-18 16:20) | 4.9 / 4.9 | close | +7.3 |
| 15 | Bi only | 11-18 16:52 | BUY | observed extreme | 13150.5 | 10.0 | 17.5 | 5.5 | invalidated first (11-18 16:50) | 7.0 / 7.1 | forced close | +6.8 |
| 16 | Bi only | 11-18 20:01 | BUY | observed extreme | 13139.1 | 11.5 | 8.9 | 6.6 | destination first (11-18 20:20) | 9.3 / 1.5 | forced close | +8.9 |
| 17 | baseline only | 11-19 08:01 | SELL | confirmed swing | 13155.2 | 9.8 | 15.3 | 75.7 | destination first (11-19 14:50) | 11.4 / 7.0 | stopped by IG | +0.0 |
| 18 | Bi only | 11-19 08:02 | BUY | observed extreme | 13148.1 | 6.6 | 14.4 | 32.0 | destination first (11-19 10:30) | 12.6 / 5.8 | close | -3.6 |
| 19 | Bi only | 11-19 08:04 | SELL | confirmed swing | 13148.4 | 16.6 | 8.5 | 82.5 | destination first (11-19 14:50) | 4.6 / 13.8 | stopped by IG | +0.0 |
| 20 | Bi only | 11-19 15:02 | BUY | observed extreme | 13136.9 | 8.9 | 11.1 | 20.8 | invalidated first (11-19 15:15) | 4.1 / 5.3 | stopped by IG | -8.9 |
| 21 | Bi only | 11-19 16:02 | BUY | observed extreme | 13115.6 | 8.9 | 19.9 | 11.4 | invalidated first (11-19 17:00) | 4.0 / 7.8 | stopped by IG | -8.9 |
| 22 | Bi only | 11-19 16:37 | BUY | observed extreme | 13116.3 | 9.6 | 19.2 | 12.1 | invalidated first (11-19 17:00) | 2.3 / 7.1 | stopped by IG | -9.6 |
| 23 | Bi only | 11-19 17:09 | BUY | observed extreme | 13103.6 | 11.6 | 11.0 | 2.2 | invalidated first (11-19 17:05) | 9.7 / 11.4 | close | -4.4 |
| 24 | baseline only | 11-20 08:01 | SELL | confirmed swing | 13114 | 14.4 | 14 | 60.9 | destination first (11-20 08:45) | 14.1 / 1.5 | stopped by IG | +0.0 |
| 25 | Bi only | 11-20 08:07 | BUY | observed extreme | 13112.1 | 7.4 | 23.4 | 38.1 | neither by week end  | 1.9 / 5.6 | stopped by IG | -7.4 |
| 26 | Bi only | 11-20 08:11 | SELL | confirmed swing | 13112.4 | 16.0 | 12.4 | 62.5 | destination first (11-20 08:45) | 12.5 / 3.1 | stopped by IG | +0.0 |
| 27 | Bi only | 11-20 08:52 | BUY | observed extreme | 13099.9 | 14.2 | 11.7 | 25.9 | destination first (11-20 09:40) | 16.5 / 1.5 | stopped by IG | +0.0 |
| 28 | Bi only | 11-20 10:16 | BUY | observed extreme | 13099.4 | 13.9 | 12.2 | 25.4 | destination first (11-20 11:20) | 13.7 / 1.5 | stopped by IG | +0.0 |
| 29 | Bi only | 11-20 11:57 | BUY | observed extreme | 13094.5 | 9.1 | 17.1 | 20.5 | destination first (11-20 12:55) | 34.1 / 1.5 | stopped by IG | +0.0 |
| 30 | Bi only | 11-20 18:40 | BUY | observed extreme | 13095.4 | 10.5 | 16.2 | 21.4 | neither by week end  | 1.6 / 7.5 | stopped by IG | -10.5 |
| 31 | baseline only | 11-20 19:27 | BUY | confirmed swing | 13086.2 | 16.6 | 6.0 | 12.2 | destination first (11-20 19:40) | 7.6 / 2.2 | stopped by IG | +0.0 |
| 32 | Bi only | 11-20 19:30 | BUY | confirmed swing | 13086.9 | 17.3 | 5.3 | 12.9 | destination first (11-20 19:40) | 6.9 / 2.9 | stopped by IG | +0.0 |
| 33 | Bi only | 12-09 08:01 | SELL | observed extreme | 13024.6 | 11.5 | 3.8 | 5.6 | destination first (12-09 08:00) | 4.6 / 1.2 | stopped by IG | +1.1 |
| 34 | Bi only | 12-09 12:22 | SELL | observed extreme | 13036.9 | 13.9 | 6.9 | 2.2 | invalidated first (12-09 12:35) | 4.5 / 9.7 | stopped by IG | -13.9 |
| 35 | Bi only | 12-09 14:01 | SELL | observed extreme | 13054.9 | 6.8 | 10.5 | 3.2 | invalidated first (12-09 14:25) | 10.1 / 6.0 | stopped by IG | +1.4 |
| 36 | Bi only | 12-09 17:01 | SELL | observed extreme | 13043 | 8.5 | 13.0 | 22.8 | destination first (12-09 19:00) | 7.7 / 5.5 | stopped by IG | -8.5 |
| 37 | Bi only | 12-10 15:04 | BUY | observed extreme | 12952 | 10.4 | 8.3 | 3.5 | invalidated first (12-10 15:00) | 13.8 / 7 | stopped by IG | +0.0 |
| 38 | Bi only | 12-10 16:01 | BUY | observed extreme | 12931.5 | 9.9 | 18.5 | 4.0 | destination first (12-10 16:10) | 23.4 / 1.3 | stopped by IG | +0.0 |
| 39 | Bi only | 12-10 19:02 | BUY | observed extreme | 12924.6 | 16.9 | 11.1 | 2.6 | invalidated first (12-10 19:05) | 2.8 / 16.4 | stopped by IG | -16.9 |
| 40 | Bi only | 12-11 09:32 | BUY | observed extreme | 12957 | 14.8 | 11.7 | 62.7 | destination first (12-11 10:00) | 15.4 / 9.4 | stopped by IG | +0.0 |
| 41 | Bi only | 12-11 10:47 | BUY | observed extreme | 12955.9 | 13.7 | 12.9 | 61.6 | neither by week end  | 9.4 / 12.3 | close | -11.3 |
| 42 | Bi only | 12-11 15:01 | BUY | observed extreme | 12918.7 | 9.8 | 31.3 | 24.4 | neither by week end  | 16.8 / 6.2 | stopped by IG | -9.8 |
| 43 | Bi only | 12-11 18:01 | BUY | observed extreme | 12902.6 | 14.1 | 14.7 | 8.3 | destination first (12-11 21:15) | 13.7 / 1.5 | forced close | +12.7 |
| 44 | Bi only | 12-14 12:17 | BUY | observed extreme | 12869.2 | 15.0 | 22.1 | 3.1 | destination first (12-14 14:15) | 22.1 / 1.5 | stopped by IG | +11.1 |
| 45 | Bi only | 12-14 17:04 | BUY | observed extreme | 12851.4 | 9.4 | 9.8 | 0.4 | invalidated first (12-14 17:00) | 4.4 / 4.9 | stopped by IG | -9.4 |
| 46 | Bi only | 12-14 17:37 | BUY | observed extreme | 12851.6 | 9.6 | 9.6 | 0.6 | invalidated first (12-14 17:35) | 0.3 / 6.0 | stopped by IG | -9.6 |
| 47 | Bi only | 12-14 19:00 | BUY | observed extreme | 12851.2 | 9.3 | 10.0 | 0.2 | invalidated first (12-14 19:00) | 0.5 / 8.1 | stopped by IG | -9.3 |
| 48 | Bi only | 12-14 19:57 | BUY | observed extreme | 12850.7 | 8.8 | 10.5 | 0.3 | invalidated first (12-14 19:55) | 0 / 6.3 | close | -1.4 |
| 49 | Bi only | 12-15 06:00 | BUY | observed extreme | 12849.2 | 15.6 | 3.3 | 12.6 | invalidated first (12-15 06:05) | 0 / 5.5 | stopped by IG | -15.6 |
| 50 | Bi only | 12-15 06:12 | BUY | observed extreme | 12842.5 | 8.9 | 10.0 | 5.9 | invalidated first (12-15 06:10) | 0 / 10.6 | forced close | -4.9 |
| 51 | Bi only | 12-15 10:01 | BUY | observed extreme | 12844.7 | 11.6 | 7.8 | 34.1 | neither by week end  | 0 / 10.2 | stopped by IG | -11.6 |
| 52 | Bi only | 12-15 12:02 | BUY | observed extreme | 12815.8 | 9.1 | 18.4 | 5.2 | neither by week end  | 13.6 / 3.8 | open at the end of the data | +7.0 |

The 46 trades in both variants have identical pips (+58.9) and are not listed.

**Reproduction:**
- `~/research/stp_bi_attribution_20261216/attrib.py` (inputs: lane A's `replay/out/{off,on}_*.json` and the read-only candle store).
- Output: `trades.csv`, `summary.txt`.
- The totals match lane A's report exactly: Bi-only 46 trades, −116.4; baseline-only 6 trades, −16.3.
