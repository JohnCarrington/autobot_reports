# Retrospective validation of the 15 Dec reference-forecast method

**Date:** 15 December 2026. **Scope:** standalone research only. No AutoBot change, no replay, no production contact.

**Inputs:**
- Production GBPUSD 5-minute **mid** candles, using only candles **closed** before each publication time.
- DeMark code `td.py` from the 5 Dec DeMark study (default options), unchanged.
- The rules were frozen in `PROTOCOL.md` before any earlier forecast was calculated.

**Files:** `~/research/reference_forecast_validation_20261215/` on the server (`PROTOCOL.md`, `validate.py`, `cases.py`, `cases_output.txt`). The identification study is in `~/research/reference_forecast_20261215/REPORT.md`.

## Summary

- The method found on 15 Dec **does not reproduce any earlier reference forecast**.
  - Across the 3 earlier forecasts with entry, stop and target, **0 of 9** calculated levels fall within 10 pips of the published ones. The smallest error is 19.1 pips.
  - The mean absolute error (MAE) is **88.1 pips**.
- The UTC-aligned H4 setup 9 that fitted 15 Dec is **absent from all three earlier cases**.
- The published stop distances are 4.7, 52, 25 and 40 pips, so there is **no fixed 40-pip stop**.
- The 15 Dec fit is reproduced exactly by the frozen rules: −2.1, −2.1 and +1.2 pips.
  - That is expected, because those rules were derived from 15 Dec.
  - It carries no evidence that the external analyst uses them.
- The 15 Dec match is best treated as **coincidence or in-sample fitting**, not a recovered method.
- With only three comparable forecasts, the test can rule out "**consistently** reproduces". It cannot rule out that the external analyst sometimes uses DeMark and AB=CD among other tools.

## 1. Forecast library

### Sources searched
- The reference forecasts register: `research/trend_termination_analysis_20261204/reference_forecasts_register.md`, compiled 4 Dec from every session transcript, the AutoBot docs and branches, and `~/research`.
- Every owner message from 5 to 15 Dec, searched again today.
- This repository.

### What exists
- **No original publication is stored anywhere.** The values come from the owner's typed summaries, plus one GitHub issue (#3) transcribed from a screenshot.
- No new forecast was quoted between 4 and 15 Dec.
- **Confidence** is recorded only for 15 Dec (80%).

| # | Published (UTC) | Dir | Entry | Stop | Target | Commentary (as relayed by the owner) | Type | Used |
|---|---|---|---|---|---|---|---|---|
| 1 | week of 9 Nov, time not recorded | — | — | — | — | "will go down before bouncing"; turning level 1.3295 | corrective (level only) | Excluded: no time, no levels |
| 2 | 17 Nov 07:32 | (rally) | — | — | — | "corrective rally despite maintaining a bearish outlook", "declining bearish momentum", resistance 1.3245 | corrective | DeMark description only |
| 3 | 20 Nov 08:57 | SELL | 1.31114 | 1.31161 | 1.3078 (extended 1.2981) | "bearish structure", "RSI declining", "doji from high", H1 EMA20 | **trend-continuation** | Counted |
| 4 | 23 Nov 09:11 (approx.) | BUY | 1.3081 | 1.3029 | 1.3222 | "bullish divergence", "weakening bearish momentum" | **corrective** | Counted |
| 5 | 4 Dec 06:13 | BUY | 1.2925 | 1.2900 | 1.3000 | "exhaustion" in the selloff, "exhaustion count" | **corrective** | Counted |
| 6 | 15 Dec 06:26 | BUY | 1.2810 | 1.2770 | 1.2918 | correction after the selloff from 1.3062; confidence 80% | **corrective** | Identification case, **excluded** from the statistics |

## 2. Frozen methodology (from `PROTOCOL.md`)

### Rules
- **H4 setup 9:** UTC-aligned H4 bars (00/04/08/12/16/20). Take the most recent completed setup 9 in the forecast's direction: a buy setup for a BUY, a sell setup for a SELL. Record whether it is perfected, its age, its TD risk level and whether that level held.
- **H1 and M30 countdown 13:** the most recent Sequential 13 in the same direction. Record its risk level and whether it is intact at publication.
- **Entry:** AB=CD. For a BUY, D = C − (A − B). For a SELL it is mirrored: D = C + (B − A).
- **Target:** the TDST of the most recent H1 setup 9 in the forecast's direction.
- **Stop:** the calculated entry ∓ 40 pips.

### Ambiguities found before running, and how they were frozen

1. **Swing selection was not defined on 15 Dec.** The 15 Dec swings were read by eye, and A was checked against the published "origin of selloff". No single zigzag threshold yields all three swings. Frozen rule, for a BUY (mirrored for a SELL):
   - **C** = the last swing high confirmed by a 40-pip zigzag on 5-minute mid candles.
   - **B** = the confirmed zigzag low before C.
   - **A** = the highest high in the 5 FX trading days (1,440 five-minute candles) up to B.
   - The 5-day window is my choice and was not tuned on any case. On 15 Dec it recovers A 1.30632, B 1.28980 and C 1.29731.
2. **How recent an H4 9 must be** was not defined. Frozen as "present": perfected, completed within the last 6 closed H4 bars, and its risk level not traded through before publication.
3. **Price basis:** mid throughout. **Two published targets (20 Nov):** the first published target counts. The extended target is shown for information.
4. **Mirroring for a SELL:** a sell setup 9 measures exhaustion of a rise. The only SELL (20 Nov) is a trend-continuation call, so the corrective method is tested on it as instructed, and corrective-only figures are also given.

## 3. Results per forecast

Times are in UTC. Prices are in bot units (13081 = 1.3081). Differences are calculated minus published, in pips.

### 20 Nov 08:57 SELL: trend-continuation

| Item | Value |
|---|---|
| H4 sell setup 9 | Last completed 4 Nov 16:00 (bar 12:00–16:00), perfected, 72 bars old. Live sell setup 0. **Absent** |
| H1 sell 13 | 30 Oct 08:00. Risk level 13431.5, broken |
| M30 sell 13 | 10 Nov 02:00. Risk level broken |
| AB=CD (sell) | A 19 Nov 03:10 13119.9 (low), B 19 Nov 10:45 13172.6, C 20 Nov 02:10 13077.8. **D = 13130.5** |
| Entry | Published 13111.4, calculated 13130.5: **+19.1** |
| Stop | Published 13116.1, calculated 13170.5: **+54.4**. Published distance 4.7 (vs 40: −35.3) |
| Target | Published 13078.0, calculated H1 TDST 13345.8: **+267.8**. Extended target 12981: +364.8 |

### 23 Nov 09:11 BUY: corrective

| Item | Value |
|---|---|
| H4 buy setup 9 | Last completed 11 Nov 20:00 (bar 16:00–20:00), perfected, 47 bars old, risk level 13215.7 broken. Live buy setup 0. **Absent** |
| H4 buy 13 (information) | 19 Nov 16:00, risk level 13050.8, intact |
| H1 buy 13 | 19 Nov 17:00. Risk level 13089.9, broken |
| M30 buy 13 | 19 Nov 03:30. Risk level 13107.9, broken |
| AB=CD (buy) | A 13 Nov 14:50 13251.6, B 20 Nov 02:10 13077.8, C 20 Nov 13:10 13129.4. **D = 12955.5** |
| Entry | Published 13081.0, calculated 12955.5: **−125.5** |
| Stop | Published 13029.0, calculated 12915.5: **−113.5**. Published distance 52 (vs 40: +12.0) |
| Target | Published 13222.0, calculated H1 TDST 13165.1: **−56.9** |

At publication price was rising: the last confirmed pivot was the 20 Nov 21:20 low of 13075.8. The frozen rule still takes the last confirmed high as C.

### 4 Dec 06:13 BUY: corrective

| Item | Value |
|---|---|
| H4 buy setup 9 | Last completed 30 Nov 20:00 (bar 16:00–20:00), perfected, 20 bars old, risk level 12965.5 broken. Live buy setup 2, countdown 6. **Absent** |
| H1 buy 13 | **3 Dec 21:00**. Risk level 12930.9, intact |
| M30 buy 13 | **4 Dec 00:00**. Risk level 12937.5, intact |
| AB=CD (buy) | A 27 Nov 12:15 13135.5, B 30 Nov 15:00 13014.6, C 1 Dec 10:30 13093.1. **D = 12972.3** |
| Entry | Published 12925.0, calculated 12972.3: **+47.3** |
| Stop | Published 12900.0, calculated 12932.3: **+32.3**. Published distance 25 (vs 40: −15.0) |
| Target | Published 13000.0, calculated H1 TDST 13075.9: **+75.9** |

The lower-timeframe 13s were present and intact, as on 15 Dec, but the H4 9 was not. The 4 Dec selloff had no 40-pip rebound after 1 Dec 10:30, so AB=CD could only use the older structure.

### 17 Nov 07:32: corrective rally, no levels (description only)

- **H4:** live buy setup 0, countdown 5. The last buy 9 was on 11 Nov 20:00, 21 bars old, risk level broken. **Absent.**
- **H1:** buy 13 on 16 Nov 15:00, risk level 13170.8 broken.
- **M30:** buy 13 on 12 Nov 13:30, broken.
- **Effect:** no DeMark state like that of 15 Dec.

### 15 Dec 06:26 BUY: identification case (excluded)

- **H4:** perfected buy setup 9 completed at 04:00, 0 bars old, risk level 12823.7 intact. **Present.**
- **13s:** H1 13 at 14 Dec 18:00 (risk 12828.5, intact). M30 13 at 15 Dec 03:00 (risk 12828.5, intact).
- **AB=CD:** A 9 Dec 15:10 13063.2, B 11 Dec 04:10 12898.0, C 11 Dec 10:05 12973.1. D = 12807.9.
- **Entry:** 12810 vs 12807.9, **−2.1**. **Stop:** 12770 vs 12767.9, **−2.1**. **Target:** 12918 vs 12919.2, **+1.2**.

Note on 13 times: this report gives bar **close** times. The 15 Dec identification report gave bar **start** times (H1 14 Dec 17:00, M30 15 Dec 02:30), so they are the same bars.

## 4. Statistics (15 Dec excluded)

| Level | n | ≤ 1 pip | ≤ 3 | ≤ 5 | ≤ 10 | MAE (pips) | Errors |
|---|---|---|---|---|---|---|---|
| Entry | 3 | 0% | 0% | 0% | 0% | 64.0 | 19.1, 125.5, 47.3 |
| Stop | 3 | 0% | 0% | 0% | 0% | 66.8 | 54.4, 113.5, 32.3 |
| Target | 3 | 0% | 0% | 0% | 0% | 133.5 | 267.8, 56.9, 75.9 |
| **Pooled** | 9 | **0%** | **0%** | **0%** | **0%** | **88.1** | |
| Corrective only (23 Nov, 4 Dec) | 6 | 0% | 0% | 0% | 0% | 75.2 | 125.5, 47.3, 113.5, 32.3, 56.9, 75.9 |
| Published stop distance vs 40 | 3 | 0% | 0% | 0% | 0% | 20.8 | 35.3, 12.0, 15.0 |
| H4 setup 9 present | 3 (+1 description) | | | | | | 0 of 3 counted; 0 of 4 including 17 Nov |

**Context, not part of the method:** simply quoting the last 5-minute close before publication as the entry gives errors of 10.3, 44.5 and 28.4 pips (MAE 27.7). The frozen AB=CD entry is further from the published entries than the current price is.

## 5. Conclusion

1. **The 15 Dec method does not consistently reproduce the external analyst's forecasts.**
   - In the three earlier forecasts with levels, no entry, stop or target falls within 10 pips.
   - Errors run from 19 to 268 pips.
   - The DeMark condition that defined 15 Dec, a fresh perfected UTC-aligned H4 setup 9, is absent in every earlier case, including the two that the external analyst described in corrective or exhaustion terms.
2. **The 15 Dec matches were most likely coincidental or the result of fitting.**
   - **Free choices made after seeing the forecast:**
     - A was read against the published origin.
     - The H1 TDST was chosen from several TDSTs (H4 mid 12928.8, H4 bid 12922.9, H1 12919.2, M15 12918.8).
     - The 40-pip stop rule is the published 15 Dec distance itself.
     - About 25 formulas were scanned on 15 Dec.
   - **The one truly prior choice,** AB=CD on the obvious swings, gives entry errors of 19–126 pips out of sample.
   - **The stop distances** (4.7, 52, 25, 40) show stops are set per case, not as a fixed amount.
3. **Limits.**
   - **Small sample.** There are only three comparable forecasts, two of them corrective, and all relayed second-hand.
   - **What the result shows.** It is enough to reject consistent reproduction (0 of 9, with no near miss). It cannot exclude that DeMark counts and AB=CD are among the external analyst's tools on some days.
   - **4 Dec.** The intact H1 and M30 13s are consistent with the owner's report that the external analyst mentioned an "exhaustion count". The published levels were not reproduced, though.
   - **More data.** A meaningful test needs the original publications: times, all levels, commentary and confidence, collected going forward.
4. **Recommendation.**
   - Do not treat the 15 Dec method as the external analyst's method, and do not build on it.
   - If the comparison is to continue, record each reference forecast in full when it is published (time, levels, confidence, wording). Then re-run this frozen protocol unchanged once there are at least 15–20 new cases.
