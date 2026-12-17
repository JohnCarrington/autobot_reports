# Independent verification of the V scoring (tools/v_eval.py), 17 Dec 2026

Scope: a read-and-recompute audit of `stage2/results/V/tools/v_eval.py` and its outputs (`V_RESULTS.md/.csv`, `V_summary.json`), which report 7 of 70 lines passing (S2-23, 25, 28, 29, 31, 32, 33). No original file was modified. Every script ran at nice 19, single process, under 5 minutes each. Holdout H was not used in any computation (see section 7 for two disclosures).

Scripts and outputs (this folder):

| Script | Check | Output |
|---|---|---|
| `01_integrity.py` | 1 (hashes, frozen vs V copies), 2 (V window), 3 (D reference values) | `01_integrity.out` |
| `02_rescore_rows.py` | 4 and 5: own scoring of all 70 lines from the V per-row files, own bootstrap | `02_rescore_rows.out/.csv` |
| `03_bootstrap_noise.py` | 4: exact reproduction of the reported CIs; Monte Carlo spread of a 1,000-resample CI | `03_bootstrap_noise.out/.csv` |
| `04_independent_stage2.py` | 5: independent rebuild of 12 stage 2 lines from the precomputed bars and DeMark events | `04_independent_stage2.out/.csv` |
| `05_c1_yearend_gap.py` | 2: bounds the impact of defect D-2 | `05_c1_yearend_gap.out` |
| `06_control_draw_sensitivity.py` | 5: verdict across 200 independent control draws | `06_control_draw_sensitivity.out/.csv` |
| `07_control_pool_check.py` | 5: are the V run's controls drawn from the same pools as mine? | `07_control_pool_check.out` |

## 1. Frozen files and the definitions v_eval uses

- All 8 files in `frozen_20261216/` match `SHA256SUMS`. No file in that folder is outside the list.
- v_eval reads the line list from the frozen `HYPOTHESES_DRAFT.md` and the line keys and D values from the frozen `interesting.csv`.
- The V outputs come from copies in `results/V/run/`, written by `tools/patch_v.py`. I diffed every copy against the frozen file:
  - `compare_all.py` and `stage4.py` are identical to the frozen files.
  - `common.py`, `stage2.py` and `stage56.py` differ only in these ways:
    - the period constants (D → V);
    - the C1 and C6 cache-file filters;
    - the tercile cut-points, which are fixed at the stored D values instead of being re-estimated on V.
  - That last change is what METHODOLOGY section 4 requires ("cut-points from D").
  - `dcut_tf.log` shows that the stored D cut-points equal the ones frozen `common.py` computes (0 mismatches). My own D cut-points, computed from the bars (04), agree to about 1e-4, which is the 4-decimal rounding of ATR in the precomputed files.
- There are no other changes to definitions, measures, matching, events or conditions.
- The S1 planner swings rebuilt for V (`run/s1_swings.csv`) are identical to the D build for every swing known before 1 Jul 2025 (1920 of 1920).

## 2. V window, leakage and timezone

- Every time is a UTC epoch.
  - Sessions (C4) use the UTC hour of the bar's last 5-minute candle.
  - The FX day (C5) is 17:00 America/New_York, with DST.
  - Bootstrap day-blocks are the UTC calendar day of the signal close, the same as in D.
- **Events:**
  - Signal close in [2025-07-01 00:00, 2026-01-01 00:00) UTC.
  - In the stored V output, stage 2 events run from 2025-07-01 00:10 to 2025-12-31 20:30 (sell_c6, mid_c6 and g22). All stage 2, 4 and 5 row days fall between 2025-07-01 and 2025-12-31.
- **Outcomes:**
  - Bars are loaded only up to a close of 2026-01-01 00:00.
  - Events whose 12-bar horizon ends later are dropped.
  - Remaining travel is censored at 2026-01-01.
  - No outcome uses an H price.
- **D data in V:**
  - D data is used only as causal look-back: ATR, the 20-bar extension, the 100-bar ATR median, the daily ATR, and the TDST of setups completed before 1 Jul.
  - D data also supplies the D cut-points, by design.
  - Controls are drawn only from V bars. My count of control-eligible bars equals the V run's exactly: M5 35,619 and M15 11,875.
  - One negligible overlap: the bar closing exactly at 2025-07-01 00:00 is control-eligible in both D and V. No event sits on it.
- **H access:** see defect D-2 and section 7.

## 3. Statistic and D sign

- The per-line statistic is the mean over events of (event measure − mean of up to 5 matched controls), in ATR14 of the timeframe.
  - Controls are matched on prior-move direction, extension tercile, session block and the cell's condition levels. This is what METHODOLOGY section 4 and the draft define.
  - Recomputed from the V row files (02): n and diff equal v_eval for **70 of 70** lines (n exact; diff within the 4-decimal rounding).
- **D values:**
  - For 70 of 70 lines, the D n and D diff agree across `HYPOTHESES_DRAFT.md`, the frozen `interesting.csv`, the stored D cells (`out/`, `out4/`, `out56/` sell_c6) and the `D_n`/`D_diff` in `V_RESULTS.csv`.
  - The sign comparison uses the frozen D diff.
- **Stage 4, "(c) beats (a)":** the V cell diff is compared, sign-oriented, with the V diff of the matching "(a) reading alone" cell. My recomputation agrees for all 9 stage 4 lines. Stage 6 has no lines.

## 4. The day-block bootstrap

- **How v_eval does it:**
  - Multinomial(G, 1/G) weights over the G distinct days. This is the same as resampling days with replacement.
  - The statistic is the ratio of weighted sums, which is the mean of all rows on the resampled days.
  - The CI is the 2.5 and 97.5 percentiles, with B = 1000 resamples and seed 20261216.
  - This is the same procedure as the frozen `compare_all.py` used for D.
- One generator is shared across the 70 lines in draft order, so each line's CI depends on its position in the list.
- Re-running that exact procedure reproduces every reported CI end exactly (max difference 0; 03(a)). The implementation is correct as specified.
- **The problem is the number of resamples (defect D-1).** With B = 1000, the Monte Carlo error of a CI end is about ±0.03–0.10 ATR on these small, heavy-tailed cells, which is enough to flip borderline verdicts:

| Line | v_eval CI (B=1000) | Reference CI (B=200,000) | Own CI (B=10,000, 2 seeds) | P(CI excl. 0) at B=1000 | Effect on verdict |
|---|---|---|---|---|---|
| **S2-33** | [+0.052, +1.325] | **[−0.009, +1.329]** | [−0.015, +1.329] / [−0.016, +1.328] | 0.42 | Reported **PASS** comes from the resampling draw; with a precise CI it **fails** |
| S4-8 | [−0.691, +0.013] | [−0.694, **−0.0045**] | [−0.691, −0.006] / [−0.691, −0.005] | 0.67 | Reported fail. With a precise CI it meets the section 7 rule (same sign, CI excludes 0, (c) beats (a)), but it is a countdown-13 line that is A3 feed-specific in V, so `pass_incl_A3` stays fail |
| S2-24 | [+0.018, +7.355] | [−0.029, +7.522] | [−0.008, +7.536] / [−0.022, +7.554] | 0.33 | Reported "significant with the opposite sign": not significant with a precise CI. Fail either way |
| S2-38 | [−0.012, +1.908] | [−0.032, +1.862] | | 0.28 | Fail either way |
| S2-23, 25, 29, 31 | lower ends +0.014 to +0.071 | all exclude 0 | all exclude 0 | 0.99–1.00 | PASS stands at a precise CI (but see the control-draw fragility in section 5) |

## 5. Independent re-implementation

**Two levels:**
- **(A) Rows level, all 70 lines (02).** My own selection of rows by cell, side and type (my own decoder for the stage 5 cell codes), my own day-block bootstrap with 10,000 resamples on a different seed, and the pass rule applied again.
  - n and diff are identical for all 70 lines.
  - The only pass/fail disagreements are S2-33 and S4-8, both from D-1.
- **(B) From the input series (04).** For 12 stage 2 lines (the 7 passes, S2-24, S2-36, and random S2-6, S2-22, S2-34), recomputed without stage2.py, common.py or v_eval code:
  - ATR14 and the 20-bar extension (they agree with the precomputed columns to 5e-5);
  - the TDST of every setup from its true high or low (0 of 3,629 M5 and 0 of 1,244 M15 TDST values differ from the stage 1 events);
  - the E1, E2, E3 and E4 events, plus the E5 bars that are kept out of the control pool;
  - the A2 holes;
  - the C1, C3, C4, C5 and C7 levels, with D cut-points computed afresh;
  - the outcomes;
  - matched control pools and my own draw of 5 controls.
  - Random lines were picked with `random.Random(20261217)` from the 60 lines that are not passes or opposite-sign lines: S2-6, S2-22, S2-34, S4-3, S5-18. S4-3 and S5-18 (and the opposite-sign S5-14) were checked at rows level (A) only. Rebuilding the stage 4 readings and the stage 5 Fibonacci/AB=CD projections from source was outside the time budget.
- **Result of (B):**
  - n and the event mean match v_eval exactly for all 12 lines.
  - Control means differ only through the random draw. 07 shows the V run's per-event control means are consistent with random draws from my pools: every one is within the feasible range, and the mean z is within about 2 standard errors of 0 on every line.

**Recomputed lines (mine vs v_eval).** "Rows" = (A). "Indep." = (B), with my own draw of 5 controls. "Pool" = (B) using the whole matched pool instead of a draw. "Draw pass share" = the share of 200 independent control draws that pass section 7 (06).

| Line | v_eval n / diff [CI] / verdict | Rows (A) n / diff [CI 10k] | Indep. (B) n / event mean (v_eval) / diff5 [CI] | Pool diff [CI] | Draw pass share | My verdict |
|---|---|---|---|---|---|---|
| S2-23 E3H M5 ALL mae6 | 280 / +0.262 [+0.038, +0.539] / PASS | 280 / +0.262 [+0.033, +0.539] | 280 / 1.5620 (1.5620) / +0.232 [+0.001, +0.507] | +0.198 [−0.015, +0.450] | 0.25 | PASS as scored, **fragile**: control-draw dependent |
| S2-25 E3T M15 ALL mfe3 | 70 / +0.326 [+0.026, +0.610] / PASS | 70 / +0.326 [+0.037, +0.638] | 70 / 1.3337 (1.3337) / +0.406 [+0.131, +0.701] | +0.359 [+0.097, +0.644] | 0.86 | PASS |
| S2-28 E3T M5 ALL mfe3 | 261 / +0.276 [+0.126, +0.427] / PASS | 261 / +0.276 [+0.131, +0.429] | 261 / 1.2557 (1.2557) / +0.303 [+0.155, +0.453] | +0.296 [+0.154, +0.441] | 1.00 | PASS (robust) |
| S2-29 E3T M5 ALL mfe6 | 261 / +0.213 [+0.014, +0.410] / PASS | 261 / +0.213 [+0.021, +0.413] | 261 / 1.6291 (1.6291) / +0.266 [+0.090, +0.445] | +0.226 [+0.051, +0.410] | 0.85 | PASS |
| S2-31 E3T M5 C3=high & C7=no_news mfe12 | 91 / +0.498 [+0.071, +0.978] / PASS | 91 / +0.498 [+0.049, +0.962] | 91 / 2.2937 (2.2937) / +0.471 [+0.035, +0.933] | +0.552 [+0.151, +1.022] | 0.93 | PASS |
| S2-32 E3T M5 C3=high & C7=no_news mfe6 | 91 / +0.480 [+0.211, +0.764] / PASS | 91 / +0.480 [+0.204, +0.787] | 91 / 1.7063 (1.7063) / +0.444 [+0.175, +0.738] | +0.473 [+0.217, +0.749] | 1.00 | PASS (robust) |
| S2-33 E3T M5 C4=late mfe12 | 30 / +0.662 [+0.052, +1.325] / PASS | 30 / +0.662 [−0.015, +1.329] | 30 / 3.0978 (3.0978) / +0.593 [−0.209, +1.393] | +0.603 [−0.052, +1.251] | 0.21 | **fail** (D-1; also control-draw dependent) |
| S2-24 E3H M5 sell C3=mid & C4=overlap mfe6 (D −) | 12 / +2.844 [+0.018, +7.355] / fail, opposite sign | 12 / +2.844 [−0.008, +7.535] | 12 / 4.4363 (4.4363) / +2.738 [+0.167, +7.213] | +2.755 [+0.072, +7.374] | 0 | fail. Opposite sign; significance is borderline. Driven by the 1 Aug 2025 12:25 event (US payrolls) |
| S2-36 E3T M5 C7=news mfe12 (D −) | 12 / +1.851 [+0.328, +3.307] / fail, opposite sign | 12 / +1.851 [+0.293, +3.291] | 12 / 3.0451 (3.0451) / +1.746 [+0.199, +3.202] | +1.531 [+0.134, +2.835] | 0 | fail, significant with the opposite sign (confirmed) |
| S5-14 T5_RET0.500 H1 C2=slope_with_move & C4=London ft12 (D −) | 17 / +0.594 [+0.149, +0.988] / fail, opposite sign | 17 / +0.594 [+0.149, +1.038] | rows level only | | | fail, significant with the opposite sign (confirmed) |
| S2-6 E1P M15 buy C1=trend_with & C4=Asia mae3 | 18 / −0.074 [−0.540, +0.425] / fail | 18 / −0.074 [−0.519, +0.422] | 18 / 0.9220 (0.9220) / −0.494 [−1.176, +0.229] | −0.161 [−0.553, +0.318] | | fail |
| S2-22 E2 M5 buy C3=high & C4=overlap ret12 | 15 / +0.230 [−1.056, +1.521] / fail | 15 / +0.230 [−1.028, +1.518] | 15 / −0.1808 (−0.1808) / −0.799 [−1.990, +0.409] | −0.222 [−1.518, +1.048] | | fail |
| S2-34 E3T M5 C5=mid mfe6 | 108 / +0.129 [−0.125, +0.416] / fail | 108 / +0.129 [−0.136, +0.399] | 108 / 1.6605 (1.6605) / +0.181 [−0.087, +0.453] | +0.154 [−0.099, +0.414] | | fail |
| S4-3 C_BB_9 M5 C4=London mfe12 | 10 / +0.062 [−1.772, +1.891] / fail | 10 / +0.062 [−1.863, +1.870] | rows level only | | | fail |
| S5-18 T5_RET0.786 M5 sell C1=emerging_against & C4=late mfe12 | 29 / +0.412 [−0.300, +1.256] / fail | 29 / +0.412 [−0.321, +1.224] | rows level only | | | fail |

**Control-draw fragility.** This is not a defect: the protocol prescribes up to 5 random controls drawn with a fixed seed, and the V run follows it.
- **S2-23 and S2-33** pass in only 25% and 21% of independent control draws. On the whole pool (no draw), their CIs include 0.
- S2-23's reported diff (+0.262) sits above the 95th percentile of my 200 draws (+0.137 / +0.195 / +0.258 at the 5th / 50th / 95th). The pools themselves are the same (07), so the V run's draw was simply favourable.
- **S2-28 and S2-32** pass in every draw. **S2-25, S2-29 and S2-31** pass in 85–93% of draws and on the whole pool.

## 6. Defects

**D-1: 1,000 bootstrap resamples are too few for the borderline verdicts.**
- The code is correct and reproduces exactly. The issue is precision, not a coding error: B = 1000 is the frozen D setting, and it is also used for V.
- The Monte Carlo error is large enough to decide lines.
- Impact on specific lines:
  - **S2-33:** reported PASS. With a precise CI (B = 200,000) the CI is [−0.009, +1.329], which includes 0, so it **fails**. A 1,000-resample run passes it only 42% of the time.
  - **S4-8:** reported fail. A precise CI excludes 0 (upper end −0.0045), so it meets the section 7 rule. It stays fail once A3 is applied (feed-specific in V).
  - **S2-24:** the opposite-sign significance disappears with a precise CI. Fail either way.
  - No other line changes.
- **Corrected count:** 6 of 70 pass on a precise CI (S2-23, 25, 28, 29, 31, 32), not 7. S4-8 passes section 7 without A3 but fails A3. Significant opposite-sign lines: S2-36 and S5-14; S2-24 is borderline.

**D-2: C1 analyser state is missing for 28–31 Dec 2025 in V.**
- The V copies skip any C1 week file whose name date is ≥ 2026-01-01; the code comment says "no week file starting in H".
- But the name is the week's *last* day: `states_2025-12-26` holds 21 Dec 22:05 to 26 Dec 21:55. So `states_2026-01-02`, which starts 28 Dec 2025, was skipped.
- As a result, every V bar from 28 Dec 22:00 to 31 Dec 2025 has C1 = na. That is 92 stage 2 events, and the same applies in stage 5.
- The D run instead loaded the straddling file and filtered by row time.
- **Impact:** only lines with a C1 condition (16 lines), none of which pass. Each could be missing between 0 and 9 events (05).
  - S2-38 (n = 10, reference CI [−0.032, +1.862], 1 candidate missing) and S5-7 (n = 27, [−0.022, +0.306], 1 candidate) are close enough to the line that a flip cannot strictly be ruled out.
  - The others are far from significance.
  - This cannot be settled without the C1 states for 29–31 Dec. Those live in a file that also holds H rows, so I did not open it.
- **Fix:** load that file with a row filter `t + 300 <= 2026-01-01`, as D did, or regenerate C1 for 28–31 Dec only.

## 7. Notes (not defects)

- **H rows are read and discarded:**
  - The V run parses the whole `pre/*_events.jsonl.gz` files, H events included, and discards them by bar index.
  - `load_bars` parses the first bar after 31 Dec, then stops.
  - No H value reaches any statistic. The D run did the same with V and H rows.
- **The bootstrap generator is shared across lines in draft order**, so each line's CI depends on its position. It is reproducible, but fragile to reordering. D-1 makes this matter.
- **My own H exposure:**
  - While inspecting the file format, I printed the last row of `pre/sell_M5_bars.csv.gz`, one M5 bar from 11 Dec 2026. Nothing was used.
  - An attempt to look at `c1/states_2026-01-02.csv.gz` was blocked before anything was read.
  - My scripts stop reading each series at the first bar closing after 2026-01-01 and never open C1 files dated 2026.
- **S2-24's large V effect (+2.8 ATR) is driven by a news event:** one event at the 1 Aug 2025 payroll release (12:25), in a cell with no news condition. It is real data, not a defect.

## Verdict

**DEFECTS FOUND**

- **D-1 (bootstrap precision):**
  - S2-33 PASS → fail.
  - S4-8 fail → passes section 7 without A3; still fails with A3.
  - S2-24 opposite-sign significance → not significant.
  - Pass count: **6 of 70, not 7**.
- **D-2 (C1 missing for 28–31 Dec 2025):** affects the 16 lines with a C1 condition, by up to 9 events each. No passing line is affected; S2-38 and S5-7 cannot strictly be ruled out.
- **Everything else verified:**
  - frozen-file integrity;
  - the V window, with no D or H leakage into the outcomes or controls;
  - the definitions of every statistic;
  - the D sign references;
  - the stage 4 (c)>(a) rule;
  - exact n and event means in an independent rebuild of 12 stage 2 lines;
  - controls drawn from the same pools.
- **Separate robustness note:** S2-23 passes in only 25% of independent control draws and fails on the whole pool. The robust passes are S2-28 and S2-32 (100% of draws), then S2-31, S2-25 and S2-29 (85–93%).
