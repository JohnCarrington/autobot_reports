# Projection programme: validation (V) results for the frozen 70-line list (16 December 2026)

V period: 1 Jul – 31 Dec 2025. **The holdout (H) was not touched.** The list and code were frozen as `stage2/frozen_20261216` (`588dca2`). Stage 4–6 outcomes were independently verified before V (VERIFIED).

> **Correction (17 Dec 2026, independent verification `projection_v_eval_verification_20261217.md`: DEFECTS FOUND).** The scoring code reproduces its numbers exactly, but 1,000 bootstrap resamples are too few for borderline lines: with 200,000, **S2-33 fails**, so **6 of 70 pass** (S2-23, 25, 28, 29, 31, 32). S2-24's opposite-sign significance is borderline. S4-8 would meet the §7 interval but fails A3. A second defect, missing C1 analyser state for 28–31 Dec 2025, affects only lines that do not pass. S2-23 passes in only 25% of random control draws. **The holdout has NOT been run:** the owner's approval is conditional on the verification passing.

**Result:** 7 of 70 lines pass the methodology §7 rule (same sign as in D, and the V day-block bootstrap 95% CI excludes 0). All 7 are TDST lines (stage 2/3, M5/M15). No stage 4 or stage 5 line passes.

**Caveats:**
- V is about a third as long as D: 41 lines have V n < 30.
- The V evaluation script is new and has not been independently checked (UNVERIFIED).

**Next:** by the methodology, H runs only for the 7 passes, and only on the owner's decision. The live DEMO use of the techniques in STP does not depend on these results.

---

# V run of the frozen 70-line list (validation period V, 1 Jul - 31 Dec 2025)

Pass rule (METHODOLOGY section 7): same sign as D; V day-block bootstrap 95% CI of event minus control excludes 0; stage 4: (c) beats (a) in V. A3 in V is reported for countdown-13 lines (OP-32). Measures in ATR14 (reach: probability). H not run. Facts only.

```
{
 "lines": 70,
 "pass": 7,
 "pass_incl_A3": 7,
 "same_sign": 41,
 "ci_excl_0": 10,
 "no_V_events": 0,
 "by_stage": {
  "2": {
   "lines": 43,
   "pass": 7,
   "same_sign": 29
  },
  "4": {
   "lines": 9,
   "pass": 0,
   "same_sign": 4
  },
  "5": {
   "lines": 18,
   "pass": 0,
   "same_sign": 8
  },
  "6": {
   "lines": 0,
   "pass": 0,
   "same_sign": 0
  }
 },
 "distinct_cells_passing": 5,
 "V_n_lt_30": 41
}
```

| # | Type | TF | Side | Cell | Measure | D n | D diff | V n | V diff [95% CI] | same sign | CI excl 0 | (c)>(a) | A3 (V) | V pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S2-1 | E1D | M5 | both | C3=high & C5=high | mfe12 | 30 | -0.902 | 11 | -0.121 [-0.835, +0.582] | yes | no | - | n/a | **fail** |
| S2-2 | E1D | M5 | both | C3=high & C5=high | ret12 | 30 | -1.503 | 11 | +0.093 [-1.528, +1.369] | no | no | - | n/a | **fail** |
| S2-3 | E1D | M5 | both | C4=London | mfe12 | 38 | -0.811 | 12 | +0.274 [-0.504, +1.128] | no | no | - | n/a | **fail** |
| S2-4 | E1P | M15 | both | C2=slope_with_move & C4=overlap | mfe6 | 57 | -0.643 | 27 | -0.102 [-0.666, +0.558] | yes | no | - | n/a | **fail** |
| S2-5 | E1P | M15 | buy | C1=emerging_against & C7=no_news | ret3 | 37 | +0.562 | 16 | +0.085 [-0.385, +0.541] | yes | no | - | n/a | **fail** |
| S2-6 | E1P | M15 | buy | C1=trend_with & C4=Asia | mae3 | 57 | -0.557 | 18 | -0.074 [-0.540, +0.425] | yes | no | - | n/a | **fail** |
| S2-7 | E1P | M30 | both | C2=slope_with_move & C6=near_Major | travel | 57 | -0.685 | 14 | +0.001 [-0.737, +0.810] | no | no | - | n/a | **fail** |
| S2-8 | E1P | M30 | both | C7=no_news & C6=near_Major | travel | 95 | -0.539 | 21 | -0.092 [-0.707, +0.627] | yes | no | - | n/a | **fail** |
| S2-9 | E1P | M30 | buy | C1=emerging_against & C7=no_news | mae6 | 34 | -0.645 | 10 | -0.143 [-1.027, +1.109] | yes | no | - | n/a | **fail** |
| S2-10 | E1P | M5 | both | C2=slope_against_move & C5=low | ft12 | 381 | +0.219 | 129 | +0.105 [-0.085, +0.270] | yes | no | - | n/a | **fail** |
| S2-11 | E1P | M5 | sell | C1=emerging_against | mae12 | 59 | -0.694 | 21 | -0.221 [-0.720, +0.338] | yes | no | - | n/a | **fail** |
| S2-12 | E1U | M5 | both | C1=consolidation & C5=high | mfe6 | 31 | -0.873 | 8 | +0.675 [-0.350, +2.008] | no | no | - | n/a | **fail** |
| S2-13 | E1U | M5 | both | C1=consolidation & C5=high | ret3 | 31 | -0.661 | 8 | -0.286 [-1.302, +0.713] | yes | no | - | n/a | **fail** |
| S2-14 | E1U | M5 | both | C4=London | mfe12 | 129 | -0.594 | 44 | -0.070 [-0.603, +0.520] | yes | no | - | n/a | **fail** |
| S2-15 | E1U | M5 | both | C5=high & C4=London | mfe12 | 53 | -0.671 | 21 | -0.049 [-0.618, +0.511] | yes | no | - | n/a | **fail** |
| S2-16 | E1U | M5 | both | C7=no_news & C4=London | mfe12 | 128 | -0.442 | 43 | +0.045 [-0.563, +0.624] | no | no | - | n/a | **fail** |
| S2-17 | E2 | M5 | both | C5=high & C4=overlap | mae12 | 91 | -0.707 | 42 | +0.256 [-0.472, +1.054] | no | no | - | feed-specific | **fail** |
| S2-18 | E2 | M5 | both | C5=high & C4=overlap | mae3 | 91 | -0.322 | 42 | -0.024 [-0.262, +0.277] | yes | no | - | robust | **fail** |
| S2-19 | E2 | M5 | both | C5=high & C4=overlap | mae6 | 91 | -0.511 | 42 | +0.072 [-0.351, +0.519] | no | no | - | feed-specific | **fail** |
| S2-20 | E2 | M5 | both | C5=high & C4=overlap | travel | 91 | -0.632 | 42 | -0.021 [-0.502, +0.533] | yes | no | - | robust | **fail** |
| S2-21 | E2 | M5 | buy | C3=high & C4=overlap | mae12 | 41 | -0.725 | 15 | -0.151 [-1.017, +0.528] | yes | no | - | feed-specific | **fail** |
| S2-22 | E2 | M5 | buy | C3=high & C4=overlap | ret12 | 41 | +1.397 | 15 | +0.230 [-1.056, +1.521] | yes | no | - | feed-specific | **fail** |
| S2-23 | E3H | M5 | both | ALL | mae6 | 734 | +0.269 | 280 | +0.262 [+0.038, +0.539] | yes | yes | - | n/a | **PASS** |
| S2-24 | E3H | M5 | sell | C3=mid & C4=overlap | mfe6 | 36 | -0.623 | 12 | +2.844 [+0.018, +7.355] | no | yes | - | n/a | **fail** |
| S2-25 | E3T | M15 | both | ALL | mfe3 | 250 | +0.346 | 70 | +0.326 [+0.026, +0.610] | yes | yes | - | n/a | **PASS** |
| S2-26 | E3T | M15 | both | C3=high | mfe3 | 104 | +0.395 | 31 | +0.002 [-0.254, +0.264] | yes | no | - | n/a | **fail** |
| S2-27 | E3T | M15 | sell | C3=high | mfe3 | 57 | +0.494 | 17 | +0.023 [-0.296, +0.329] | yes | no | - | n/a | **fail** |
| S2-28 | E3T | M5 | both | ALL | mfe3 | 753 | +0.209 | 261 | +0.276 [+0.126, +0.427] | yes | yes | - | n/a | **PASS** |
| S2-29 | E3T | M5 | both | ALL | mfe6 | 753 | +0.293 | 261 | +0.213 [+0.014, +0.410] | yes | yes | - | n/a | **PASS** |
| S2-30 | E3T | M5 | both | C1=emerging_with & C4=late | mfe12 | 53 | +1.455 | 19 | +0.553 [-0.254, +1.260] | yes | no | - | n/a | **fail** |
| S2-31 | E3T | M5 | both | C3=high & C7=no_news | mfe12 | 290 | +0.500 | 91 | +0.498 [+0.071, +0.978] | yes | yes | - | n/a | **PASS** |
| S2-32 | E3T | M5 | both | C3=high & C7=no_news | mfe6 | 290 | +0.340 | 91 | +0.480 [+0.211, +0.764] | yes | yes | - | n/a | **PASS** |
| S2-33 | E3T | M5 | both | C4=late | mfe12 | 82 | +1.386 | 30 | +0.662 [+0.052, +1.325] | yes | yes | - | n/a | **PASS** |
| S2-34 | E3T | M5 | both | C5=mid | mfe6 | 288 | +0.385 | 108 | +0.129 [-0.125, +0.416] | yes | no | - | n/a | **fail** |
| S2-35 | E3T | M5 | both | C5=mid & C7=no_news | mfe6 | 278 | +0.382 | 103 | +0.107 [-0.157, +0.383] | yes | no | - | n/a | **fail** |
| S2-36 | E3T | M5 | both | C7=news | mfe12 | 33 | -1.058 | 12 | +1.851 [+0.328, +3.307] | no | yes | - | n/a | **fail** |
| S2-37 | E3T | M5 | both | C7=no_news & C6=inside_Major | mfe6 | 297 | +0.348 | 121 | +0.222 [-0.079, +0.527] | yes | no | - | n/a | **fail** |
| S2-38 | E3T | M5 | sell | C1=emerging_with & C4=late | mfe12 | 32 | +1.785 | 10 | +0.960 [-0.012, +1.908] | yes | no | - | n/a | **fail** |
| S2-39 | E4_9 | M5 | both | C3=low & C4=Asia | mae12 | 62 | -0.792 | 20 | +0.509 [-0.378, +1.571] | no | no | - | n/a | **fail** |
| S2-40 | E4_9 | M5 | sell | C3=low & C4=Asia | mae12 | 37 | -0.973 | 14 | +0.761 [-0.380, +2.168] | no | no | - | n/a | **fail** |
| S2-41 | E4_9 | M5 | sell | C5=high & C6=near_Major | ret12 | 36 | -1.317 | 8 | +1.039 [-1.539, +4.250] | no | no | - | n/a | **fail** |
| S2-42 | E5 | H1 | both | C3=mid | mfe6 | 60 | -0.639 | 13 | +0.632 [-0.033, +1.396] | no | no | - | feed-specific | **fail** |
| S2-43 | E5 | H1 | sell | C3=mid | mfe6 | 35 | -0.755 | 6 | +0.652 [-0.379, +2.150] | no | no | - | feed-specific | **fail** |
| S4-1 | C_BB_9 | M5 | both | C2=slope_with_move | mfe6 | 32 | -0.652 | 14 | -0.006 [-0.868, +0.814] | yes | no | yes | n/a | **fail** |
| S4-2 | C_BB_9 | M5 | both | C2=slope_with_move | ret12 | 32 | -1.412 | 14 | +0.421 [-1.496, +1.966] | no | no | no | n/a | **fail** |
| S4-3 | C_BB_9 | M5 | both | C4=London | mfe12 | 30 | -1.111 | 10 | +0.062 [-1.772, +1.891] | no | no | no | n/a | **fail** |
| S4-4 | C_BB_9 | M5 | both | C4=London | ret6 | 30 | -0.854 | 10 | -0.139 [-0.994, +0.677] | yes | no | yes | n/a | **fail** |
| S4-5 | C_BB_9 | M5 | both | C7=no_news | mfe12 | 71 | -0.710 | 27 | +0.110 [-0.575, +0.943] | no | no | no | n/a | **fail** |
| S4-6 | C_SZ_13 | M30 | sell | C3=mid | ft12 | 30 | +0.653 | 10 | -0.100 [-0.601, +0.380] | no | no | no | feed-specific | **fail** |
| S4-7 | C_SZ_13 | M30 | sell | C3=mid | mae3 | 30 | -0.533 | 10 | +0.098 [-0.240, +0.495] | no | no | no | feed-specific | **fail** |
| S4-8 | C_SZ_13 | M30 | sell | C3=mid | mae6 | 30 | -0.791 | 10 | -0.337 [-0.691, +0.013] | yes | no | yes | feed-specific | **fail** |
| S4-9 | C_SZ_13 | M30 | sell | C3=mid | travel | 30 | -0.843 | 10 | -0.426 [-1.093, +0.229] | yes | no | yes | robust | **fail** |
| S5-1 | D5_ABCD1.000 | M5 | both | C5=high & C4=Asia | reach | 588 | +0.089 | 202 | +0.020 [-0.062, +0.101] | yes | no | - | n/a | **fail** |
| S5-2 | D5_ABCD1.272 | M15 | both | C2=slope_with_move & C3=low | reach | 650 | -0.076 | 190 | -0.018 [-0.089, +0.049] | yes | no | - | n/a | **fail** |
| S5-3 | D5_EXT1.272 | M30 | sell | C1=trend_with & C4=Asia | reach | 81 | -0.239 | 30 | -0.048 [-0.198, +0.108] | yes | no | - | n/a | **fail** |
| S5-4 | D5_RET0.382 | M15 | buy | C1=emerging_with & C6=near_other | reach | 30 | +0.335 | 8 | -0.125 [-0.375, +0.000] | no | no | - | n/a | **fail** |
| S5-5 | D5_RET0.382 | M15 | buy | C5=high | reach | 374 | +0.087 | 105 | -0.026 [-0.108, +0.052] | no | no | - | n/a | **fail** |
| S5-6 | D5_RET0.382 | M15 | buy | C5=high & C7=no_news | reach | 353 | +0.087 | 100 | -0.027 [-0.108, +0.052] | no | no | - | n/a | **fail** |
| S5-7 | D5_RET0.618 | H1 | both | C1=emerging_against & C5=mid | reach | 48 | +0.323 | 27 | +0.145 [-0.020, +0.299] | yes | no | - | n/a | **fail** |
| S5-8 | D5_RET0.786 | M30 | buy | C1=emerging_against & C3=low | reach | 154 | +0.141 | 37 | +0.003 [-0.129, +0.153] | yes | no | - | n/a | **fail** |
| S5-9 | D5_RET0.786 | M30 | buy | C2=slope_against_move & C6=near_other | reach | 72 | +0.216 | 30 | -0.070 [-0.220, +0.061] | no | no | - | n/a | **fail** |
| S5-10 | T5_FIB | H1 | sell | C3=high & C5=mid | ft12 | 69 | -0.496 | 16 | +0.304 [-0.126, +0.723] | no | no | - | n/a | **fail** |
| S5-11 | T5_RET0.382 | M5 | both | C4=NewYork | ft12 | 694 | +0.151 | 258 | +0.091 [-0.027, +0.215] | yes | no | - | n/a | **fail** |
| S5-12 | T5_RET0.382 | M5 | both | C5=low & C4=NewYork | ft12 | 285 | +0.231 | 119 | +0.058 [-0.135, +0.236] | yes | no | - | n/a | **fail** |
| S5-13 | T5_RET0.382 | M5 | buy | C1=trend_with & C6=near_Major | mfe12 | 65 | -0.936 | 25 | +0.120 [-0.664, +0.901] | no | no | - | n/a | **fail** |
| S5-14 | T5_RET0.500 | H1 | both | C2=slope_with_move & C4=London | ft12 | 43 | -0.850 | 17 | +0.594 [+0.149, +0.988] | no | yes | - | n/a | **fail** |
| S5-15 | T5_RET0.500 | M30 | sell | C1=trend_with & C5=mid | ft12 | 38 | +0.649 | 6 | -0.417 [-1.167, +0.417] | no | no | - | n/a | **fail** |
| S5-16 | T5_RET0.500 | M5 | sell | C1=consolidation & C4=overlap | mae12 | 77 | -0.799 | 30 | -0.459 [-1.208, +0.484] | yes | no | - | n/a | **fail** |
| S5-17 | T5_RET0.786 | M15 | both | C6=near_other & C4=Asia | ft12 | 151 | +0.279 | 63 | -0.183 [-0.423, +0.044] | no | no | - | n/a | **fail** |
| S5-18 | T5_RET0.786 | M5 | sell | C1=emerging_against & C4=late | mfe12 | 71 | -0.869 | 29 | +0.412 [-0.300, +1.256] | no | no | - | n/a | **fail** |
