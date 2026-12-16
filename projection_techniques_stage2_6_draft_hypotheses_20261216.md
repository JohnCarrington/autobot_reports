# Projection programme: consolidated draft hypothesis list, stages 2–6, development period D only (16 December 2026)

**For the owner's review (roadmap B6), before any validation (V) or holdout (H) run.** No V or H outcome was read. These figures are from development data only and are not a verdict on any technique.

- **One false-discovery family at 10%:** 302,593 tests, threshold p ≤ 0.000112.
- **Passed:** 341 rows. 72 are interesting, meaning they also have n ≥ 30. That gives 70 draft lines covering 57 cells.
- **Lines by stage:** stage 2: 43; stage 4: 9; stage 5: 18; stage 6: 0.
- **Feed-specific countdown-13 rows (A3):** none.
- **Not yet independently re-checked:** the outcome code of stages 4–6 (stage 2 was checked, 20/20).

Source: `~/research/projection_techniques_20261215/stage2/results/final/` (`interesting.csv`, `summary.json`); `REPORT.md` sections 5–8; open items OP-1 to OP-31 in `STATUS.md`.

---

# Draft frozen hypothesis list, stages 2-6, development period D (final)

**DRAFT for the owner's review (roadmap B6). Not frozen and not committed. No V or H data has been read.**

One BH family at 10% across every examined D cell of stages 2-6: 302593 tests; BH threshold p <= 0.000112.
A line needs: BH pass, n >= 30 in D, beats its baseline (stage 2/5/6 conditional cells: the unconditional row; stage 4: the AutoBot reading alone, or for E5 every 9/13 of the timeframe), D day-block bootstrap 95% CI excluding 0, and for countdown-13 lines A3-robustness.

V pass rule (methodology section 7): the same sign as D, the V bootstrap 95% CI of event minus control excludes 0, and for stages 4 and 6 (c) beats (a) / confluent beats placebo-confluent.

Measures are in ATR14 of the timeframe (reach: probability difference). Types: E1P/E1U/E1D setup 9 perfected/unperfected/deferred, E2 13, E3H/E3T TDST hold/through, E4 risk-level break, E5 stack; C_<reading>_<9|13> DeMark with MD MACD divergence, BB Bollinger rejection, SZ planner zone, FB failed breakout; C_MTF = E5; D5/T5 destination/turning test of a projection ratio (FIB pooled, RET/EXT ratios, ABCD); D6C/T6C confluent projections.

## Stage 2/3: DeMark events against matched controls (43 lines)

| # | Type | TF | Side | Condition cell | Measure | Effect | n (D) | D diff [95% CI] | Baseline diff | A3 |
|---|---|---|---|---|---|---|---|---|---|---|
| S2-1 | E1D | M5 | both | C3=high & C5=high | mfe12 | - (less turn/reach (continuation)) | 30 | -0.902 [-1.180, -0.634] | -0.259 (unconditional) | setup 9: robust |
| S2-2 | E1D | M5 | both | C3=high & C5=high | ret12 | - (less turn/reach (continuation)) | 30 | -1.503 [-2.148, -0.861] | -0.313 (unconditional) | setup 9: robust |
| S2-3 | E1D | M5 | both | C4=London | mfe12 | - (less turn/reach (continuation)) | 38 | -0.811 [-1.204, -0.427] | -0.259 (unconditional) | setup 9: robust |
| S2-4 | E1P | M15 | both | C2=slope_with_move & C4=overlap | mfe6 | - (less turn/reach (continuation)) | 57 | -0.643 [-0.921, -0.366] | -0.002 (unconditional) | setup 9: robust |
| S2-5 | E1P | M15 | buy | C1=emerging_against & C7=no_news | ret3 | + (more turn/reach) | 37 | +0.562 [+0.272, +0.817] | +0.085 (unconditional) | setup 9: robust |
| S2-6 | E1P | M15 | buy | C1=trend_with & C4=Asia | mae3 | - (more turn/reach) | 57 | -0.557 [-0.791, -0.300] | -0.090 (unconditional) | setup 9: robust |
| S2-7 | E1P | M30 | both | C2=slope_with_move & C6=near_Major | travel | - (more turn/reach) | 57 | -0.685 [-1.020, -0.323] | +0.011 (unconditional) | setup 9: robust |
| S2-8 | E1P | M30 | both | C7=no_news & C6=near_Major | travel | - (more turn/reach) | 95 | -0.539 [-0.782, -0.296] | +0.011 (unconditional) | setup 9: robust |
| S2-9 | E1P | M30 | buy | C1=emerging_against & C7=no_news | mae6 | - (more turn/reach) | 34 | -0.645 [-0.924, -0.341] | -0.051 (unconditional) | setup 9: robust |
| S2-10 | E1P | M5 | both | C2=slope_against_move & C5=low | ft12 | + (more turn/reach) | 381 | +0.219 [+0.118, +0.321] | +0.029 (unconditional) | setup 9: robust |
| S2-11 | E1P | M5 | sell | C1=emerging_against | mae12 | - (more turn/reach) | 59 | -0.694 [-1.017, -0.354] | +0.043 (unconditional) | setup 9: robust |
| S2-12 | E1U | M5 | both | C1=consolidation & C5=high | mfe6 | - (less turn/reach (continuation)) | 31 | -0.873 [-1.287, -0.441] | -0.024 (unconditional) | setup 9: robust |
| S2-13 | E1U | M5 | both | C1=consolidation & C5=high | ret3 | - (less turn/reach (continuation)) | 31 | -0.661 [-0.985, -0.343] | +0.049 (unconditional) | setup 9: robust |
| S2-14 | E1U | M5 | both | C4=London | mfe12 | - (less turn/reach (continuation)) | 129 | -0.594 [-0.846, -0.321] | -0.010 (unconditional) | setup 9: robust |
| S2-15 | E1U | M5 | both | C5=high & C4=London | mfe12 | - (less turn/reach (continuation)) | 53 | -0.671 [-0.999, -0.349] | -0.010 (unconditional) | setup 9: robust |
| S2-16 | E1U | M5 | both | C7=no_news & C4=London | mfe12 | - (less turn/reach (continuation)) | 128 | -0.442 [-0.656, -0.210] | -0.010 (unconditional) | setup 9: robust |
| S2-17 | E2 | M5 | both | C5=high & C4=overlap | mae12 | - (more turn/reach) | 91 | -0.707 [-1.036, -0.379] | +0.051 (unconditional) | robust |
| S2-18 | E2 | M5 | both | C5=high & C4=overlap | mae3 | - (more turn/reach) | 91 | -0.322 [-0.474, -0.152] | +0.035 (unconditional) | robust |
| S2-19 | E2 | M5 | both | C5=high & C4=overlap | mae6 | - (more turn/reach) | 91 | -0.511 [-0.716, -0.287] | +0.023 (unconditional) | robust |
| S2-20 | E2 | M5 | both | C5=high & C4=overlap | travel | - (more turn/reach) | 91 | -0.632 [-0.898, -0.367] | -0.057 (unconditional) | robust |
| S2-21 | E2 | M5 | buy | C3=high & C4=overlap | mae12 | - (more turn/reach) | 41 | -0.725 [-1.022, -0.368] | +0.081 (unconditional) | robust |
| S2-22 | E2 | M5 | buy | C3=high & C4=overlap | ret12 | + (more turn/reach) | 41 | +1.397 [+0.733, +2.086] | +0.128 (unconditional) | robust |
| S2-23 | E3H | M5 | both | ALL | mae6 | + (less turn/reach (continuation)) | 734 | +0.269 [+0.138, +0.404] | +0.269 (unconditional) | setup 9: robust |
| S2-24 | E3H | M5 | sell | C3=mid & C4=overlap | mfe6 | - (less turn/reach (continuation)) | 36 | -0.623 [-0.895, -0.343] | +0.011 (unconditional) | setup 9: robust |
| S2-25 | E3T | M15 | both | ALL | mfe3 | + (more turn/reach) | 250 | +0.346 [+0.182, +0.521] | +0.346 (unconditional) | setup 9: robust |
| S2-26 | E3T | M15 | both | C3=high | mfe3 | + (more turn/reach) | 104 | +0.395 [+0.218, +0.565] | +0.346 (unconditional) | setup 9: robust |
| S2-27 | E3T | M15 | sell | C3=high | mfe3 | + (more turn/reach) | 57 | +0.494 [+0.275, +0.707] | +0.333 (unconditional) | setup 9: robust |
| S2-28 | E3T | M5 | both | ALL | mfe3 | + (more turn/reach) | 753 | +0.209 [+0.112, +0.317] | +0.209 (unconditional) | setup 9: robust |
| S2-29 | E3T | M5 | both | ALL | mfe6 | + (more turn/reach) | 753 | +0.293 [+0.163, +0.426] | +0.293 (unconditional) | setup 9: robust |
| S2-30 | E3T | M5 | both | C1=emerging_with & C4=late | mfe12 | + (more turn/reach) | 53 | +1.455 [+0.786, +2.160] | +0.352 (unconditional) | setup 9: robust |
| S2-31 | E3T | M5 | both | C3=high & C7=no_news | mfe12 | + (more turn/reach) | 290 | +0.500 [+0.273, +0.713] | +0.352 (unconditional) | setup 9: robust |
| S2-32 | E3T | M5 | both | C3=high & C7=no_news | mfe6 | + (more turn/reach) | 290 | +0.340 [+0.200, +0.481] | +0.293 (unconditional) | setup 9: robust |
| S2-33 | E3T | M5 | both | C4=late | mfe12 | + (more turn/reach) | 82 | +1.386 [+0.750, +2.129] | +0.352 (unconditional) | setup 9: robust |
| S2-34 | E3T | M5 | both | C5=mid | mfe6 | + (more turn/reach) | 288 | +0.385 [+0.202, +0.579] | +0.293 (unconditional) | setup 9: robust |
| S2-35 | E3T | M5 | both | C5=mid & C7=no_news | mfe6 | + (more turn/reach) | 278 | +0.382 [+0.202, +0.576] | +0.293 (unconditional) | setup 9: robust |
| S2-36 | E3T | M5 | both | C7=news | mfe12 | - (less turn/reach (continuation)) | 33 | -1.058 [-1.582, -0.550] | +0.352 (unconditional) | setup 9: robust |
| S2-37 | E3T | M5 | both | C7=no_news & C6=inside_Major | mfe6 | + (more turn/reach) | 297 | +0.348 [+0.162, +0.528] | +0.293 (unconditional) | setup 9: robust |
| S2-38 | E3T | M5 | sell | C1=emerging_with & C4=late | mfe12 | + (more turn/reach) | 32 | +1.785 [+0.878, +2.662] | +0.435 (unconditional) | setup 9: robust |
| S2-39 | E4_9 | M5 | both | C3=low & C4=Asia | mae12 | - (more turn/reach) | 62 | -0.792 [-1.137, -0.397] | +0.117 (unconditional) | setup 9: robust |
| S2-40 | E4_9 | M5 | sell | C3=low & C4=Asia | mae12 | - (more turn/reach) | 37 | -0.973 [-1.410, -0.552] | +0.222 (unconditional) | setup 9: robust |
| S2-41 | E4_9 | M5 | sell | C5=high & C6=near_Major | ret12 | - (less turn/reach (continuation)) | 36 | -1.317 [-1.932, -0.713] | -0.193 (unconditional) | setup 9: robust |
| S2-42 | E5 | H1 | both | C3=mid | mfe6 | - (less turn/reach (continuation)) | 60 | -0.639 [-0.933, -0.339] | -0.128 (unconditional) | robust |
| S2-43 | E5 | H1 | sell | C3=mid | mfe6 | - (less turn/reach (continuation)) | 35 | -0.755 [-1.062, -0.435] | -0.048 (unconditional) | robust |

## Stage 4: combinations (9 lines)

| # | Type | TF | Side | Condition cell | Measure | Effect | n (D) | D diff [95% CI] | Baseline diff | A3 |
|---|---|---|---|---|---|---|---|---|---|---|
| S4-1 | C_BB_9 | M5 | both | C2=slope_with_move | mfe6 | - (less turn/reach (continuation)) | 32 | -0.652 [-0.946, -0.320] | -0.152 ((a) BB alone) | setup 9: robust |
| S4-2 | C_BB_9 | M5 | both | C2=slope_with_move | ret12 | - (less turn/reach (continuation)) | 32 | -1.412 [-2.062, -0.675] | -0.253 ((a) BB alone) | setup 9: robust |
| S4-3 | C_BB_9 | M5 | both | C4=London | mfe12 | - (less turn/reach (continuation)) | 30 | -1.111 [-1.554, -0.577] | -0.308 ((a) BB alone) | setup 9: robust |
| S4-4 | C_BB_9 | M5 | both | C4=London | ret6 | - (less turn/reach (continuation)) | 30 | -0.854 [-1.251, -0.406] | -0.068 ((a) BB alone) | setup 9: robust |
| S4-5 | C_BB_9 | M5 | both | C7=no_news | mfe12 | - (less turn/reach (continuation)) | 71 | -0.710 [-1.071, -0.367] | -0.211 ((a) BB alone) | setup 9: robust |
| S4-6 | C_SZ_13 | M30 | sell | C3=mid | ft12 | + (more turn/reach) | 30 | +0.653 [+0.346, +0.913] | -0.055 ((a) SZ alone) | robust |
| S4-7 | C_SZ_13 | M30 | sell | C3=mid | mae3 | - (more turn/reach) | 30 | -0.533 [-0.774, -0.306] | +0.059 ((a) SZ alone) | robust |
| S4-8 | C_SZ_13 | M30 | sell | C3=mid | mae6 | - (more turn/reach) | 30 | -0.791 [-1.159, -0.388] | -0.023 ((a) SZ alone) | robust |
| S4-9 | C_SZ_13 | M30 | sell | C3=mid | travel | - (more turn/reach) | 30 | -0.843 [-1.200, -0.471] | +0.033 ((a) SZ alone) | robust |

## Stage 5: AB=CD and Fibonacci (18 lines)

| # | Type | TF | Side | Condition cell | Measure | Effect | n (D) | D diff [95% CI] | Baseline diff | A3 |
|---|---|---|---|---|---|---|---|---|---|---|
| S5-1 | D5_ABCD1.000 | M5 | both | C5=high & C4=Asia | reach | + (more turn/reach) | 588 | +0.089 [+0.045, +0.129] | +0.011 (unconditional) | n/a |
| S5-2 | D5_ABCD1.272 | M15 | both | C2=slope_with_move & C3=low | reach | - (less turn/reach (continuation)) | 650 | -0.076 [-0.110, -0.038] | -0.009 (unconditional) | n/a |
| S5-3 | D5_EXT1.272 | M30 | sell | C1=trend_with & C4=Asia | reach | - (less turn/reach (continuation)) | 81 | -0.239 [-0.324, -0.138] | -0.022 (unconditional) | n/a |
| S5-4 | D5_RET0.382 | M15 | buy | C1=emerging_with & C6=near_other | reach | + (more turn/reach) | 30 | +0.335 [+0.200, +0.477] | +0.017 (unconditional) | n/a |
| S5-5 | D5_RET0.382 | M15 | buy | C5=high | reach | + (more turn/reach) | 374 | +0.087 [+0.045, +0.129] | +0.017 (unconditional) | n/a |
| S5-6 | D5_RET0.382 | M15 | buy | C5=high & C7=no_news | reach | + (more turn/reach) | 353 | +0.087 [+0.044, +0.131] | +0.017 (unconditional) | n/a |
| S5-7 | D5_RET0.618 | H1 | both | C1=emerging_against & C5=mid | reach | + (more turn/reach) | 48 | +0.323 [+0.191, +0.449] | +0.006 (unconditional) | n/a |
| S5-8 | D5_RET0.786 | M30 | buy | C1=emerging_against & C3=low | reach | + (more turn/reach) | 154 | +0.141 [+0.078, +0.208] | +0.033 (unconditional) | n/a |
| S5-9 | D5_RET0.786 | M30 | buy | C2=slope_against_move & C6=near_other | reach | + (more turn/reach) | 72 | +0.216 [+0.116, +0.309] | +0.033 (unconditional) | n/a |
| S5-10 | T5_FIB | H1 | sell | C3=high & C5=mid | ft12 | - (less turn/reach (continuation)) | 69 | -0.496 [-0.726, -0.245] | +0.005 (unconditional) | n/a |
| S5-11 | T5_RET0.382 | M5 | both | C4=NewYork | ft12 | + (more turn/reach) | 694 | +0.151 [+0.078, +0.218] | +0.030 (unconditional) | n/a |
| S5-12 | T5_RET0.382 | M5 | both | C5=low & C4=NewYork | ft12 | + (more turn/reach) | 285 | +0.231 [+0.121, +0.334] | +0.030 (unconditional) | n/a |
| S5-13 | T5_RET0.382 | M5 | buy | C1=trend_with & C6=near_Major | mfe12 | - (less turn/reach (continuation)) | 65 | -0.936 [-1.377, -0.464] | -0.007 (unconditional) | n/a |
| S5-14 | T5_RET0.500 | H1 | both | C2=slope_with_move & C4=London | ft12 | - (less turn/reach (continuation)) | 43 | -0.850 [-1.118, -0.577] | -0.021 (unconditional) | n/a |
| S5-15 | T5_RET0.500 | M30 | sell | C1=trend_with & C5=mid | ft12 | + (more turn/reach) | 38 | +0.649 [+0.333, +0.956] | +0.043 (unconditional) | n/a |
| S5-16 | T5_RET0.500 | M5 | sell | C1=consolidation & C4=overlap | mae12 | - (more turn/reach) | 77 | -0.799 [-1.130, -0.488] | +0.003 (unconditional) | n/a |
| S5-17 | T5_RET0.786 | M15 | both | C6=near_other & C4=Asia | ft12 | + (more turn/reach) | 151 | +0.279 [+0.138, +0.411] | +0.024 (unconditional) | n/a |
| S5-18 | T5_RET0.786 | M5 | sell | C1=emerging_against & C4=late | mfe12 | - (less turn/reach (continuation)) | 71 | -0.869 [-1.250, -0.442] | +0.006 (unconditional) | n/a |

## Stage 6: confluence (0 lines)

None.

## Countdown-13 lines that passed on bid but are feed-specific (A3): reported, not proposed (0)

