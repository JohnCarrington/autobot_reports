# Beginnings and endings of substantial GBP/USD movements: is there a measurable advantage at the decision point? (22 Dec 2026)

Research only. No production change, no broker call and no strategy built. The study was declared before any run in `PREREG.md` (sha256 eca589f0…). The 2024 model was frozen (`model_2024.json`, sha256 1dc0fce2…) before the 2025 results were read.

## 1. Answer

**No.** Over 567 unseen days of archived broker ticks (292 in 2024, 275 in 2025):
- the first 5, 10 or 15 pips of the movements that went on to be substantial look the same as the fluctuations that reversed;
- a pullback looks the same as the end of a substantial movement.

**1. Substantial movements start no more often than chance.** From the moment price is 5, 10 or 15 pips off a local extreme, the share of cases that reach 30 pips from the origin before the origin breaks equals the random-walk probability. For a random walk that probability is simply the distance travelled divided by 30.

| Start point | 2024: reached 30 | Random walk | 2025: reached 30 | Random walk |
|---|---|---|---|---|
| 5 pips | 0.178 | 0.174 | 0.175 | 0.175 |
| 10 pips | 0.349 | 0.344 | 0.339 | 0.343 |
| 15 pips | 0.506 | 0.516 | 0.510 | 0.510 |

Trading every such point loses about the spread: −0.8 to −1.2 pips each.

**2. Ordinary fluctuations and genuine starts look the same.** Six new measures were tested at the decision point:
- persistence: path efficiency;
- buying and selling pressure: up-tick against down-tick imbalance;
- failed continuation inside the move: largest retrace;
- failed continuation before the origin: retests of the low or high;
- structural break: the last 1-minute swing taken out;
- rejection at the origin: where the 1-minute candle closed.

Four reference measures were tested alongside: speed, tick activity, size of the prior movement, and spread. On 2025, every measure and the combined model give an AUC of 0.49–0.52 at every start depth.

**3. Pullbacks and endings look the same.** The test covers counter-moves of 5, 10 and 15 pips against a movement that had already run at least 30 pips. The movement ended (30 back before a new extreme) at the random-walk rate:

| Counter-move | 2025: movement ended | Random walk |
|---|---|---|
| 5 pips | 0.194 | 0.184 |
| 10 pips | 0.325 | 0.342 |
| 15 pips | 0.502 | 0.509 |

On 2025 no measure separates the two: AUC 0.47–0.57, with one exception. The spread on 5-pip endings reached 0.610, on 70 events; its result was +0.61 pips with a 95% range of −2.89 to +3.99. That is one chance cell among 66 tests. It also failed in 2024 (0.558). 1d9da7d had already found the same at 10 and 15 pips using 11 other measures.

**4. Measurable advantage: none.** All 66 pre-declared tests fail.
- No top-quintile group has an executable mean above zero with a 95% lower bound above zero.
- The best day-rates are fractions of a pip a day, inside the noise.

**What this means for the ~100 pips a day objective:**
- At these scales GBP/USD behaves like a random walk once spread is paid. Any rule that enters at such a point and waits for 30 pips loses roughly the spread.
- Two or three substantial trades worth about 100 pips would need the chosen starts to succeed far above the random-walk rate. No observable measured here, or in the earlier studies, moves that rate on unseen days.
- On this evidence a new trading strategy built on movement beginnings or endings is not justified.

## 2. Earlier work reviewed and not repeated

- **1d9da7d:** 11 tick measures at matched 10/15-pip counter-moves inside 20-pip zigzag legs; 2025 AUC 0.48–0.56.
- **5578b2a:** swing-break stop-and-reverse.
- **EMA research** (a7b73a6, 1359a21, b2e2c9e, bbc1c3b): stopped by the owner.
- **Movement recovery, 18 December:** model C was no better than A or B.
- **Earlier watcher and validation C, 19–20 December:** turns are confirmed 10–25 minutes and 6–13 pips late.
- **Trend-only, 17 December.**
- **Structural opportunity O1:** a composition, with no predictive claim.
- **Failed breakout, exhaustion and termination research, 4–6 December.**

**New here:**
- the first 5 pips;
- starts from anywhere, including ranges, not only inside a prior 20-pip leg;
- the pressure, persistence, failed-continuation, structure-break and rejection measures;
- the random-walk benchmark, which also serves as the break-even line.

**Not reachable:** the Opportunity Bot research. This host's read-only key is refused.

## 3. Method

**Events.** A directional-change tracker runs on per-second mid prices at X = 5, 10 and 15 pips. The first second in which price is X pips off the running extreme is the decision point. The events are sampling points only, not a trading rule.
- Entry is at the next tick: the offer for a buy, the bid for a sell.
- **Success** means mid reaches 30 pips from the origin before breaking the origin. **Fail** means the origin breaks first.
- The executable result exits at the resolving tick's bid or offer.
- **Endings** are the events whose prior opposite phase was at least 30 pips.

**Data.** Archived broker ticks, clock-corrected only by the frozen manifest 3e51faf. The days are the same CLEAN days as 5578b2a. 2024 was used for development and 2025 for validation, once.

**Pass rule (declared):** a 2025 AUC of at least 0.60, and a top 2024-quintile executable mean above zero with a 95% day-bootstrap lower bound above zero.

## 4. 2025 validation (frozen)


## Base rates

| Group | Events | Per day | Success rate (resolved) | Random-walk benchmark | Mean executable pips/event |
|---|---|---|---|---|---|
| X5 BEG | 31404 | 114.2 | 0.175 | 0.175 | -1.14 |
| X5 END | 310 | 1.1 | 0.194 | 0.184 | -1.05 |
| X10 BEG | 8418 | 30.6 | 0.339 | 0.343 | -1.22 |
| X10 END | 1204 | 4.4 | 0.325 | 0.342 | -1.76 |
| X15 BEG | 3821 | 13.9 | 0.510 | 0.510 | -1.06 |
| X15 END | 1425 | 5.2 | 0.502 | 0.509 | -1.35 |

## Frozen tests (PASS = AUC ≥ 0.60 and top-quintile mean pips > 0 with 95% day-bootstrap lower bound > 0)

| Group | Feature | AUC 2025 (frozen direction) | Top-quintile events | Per day | Success | Mean pips | 95% CI | Pips/day | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| X5 BEG | eff | 0.508 | 7759 | 28.2 | 0.184 | -1.33 | -1.64 to -1.00 | -37.4 | fail |
| X5 BEG | imb | 0.506 | 6834 | 24.9 | 0.182 | -1.19 | -1.52 to -0.85 | -29.6 | fail |
| X5 BEG | dd | 0.503 | 7076 | 25.7 | 0.181 | -1.37 | -1.66 to -1.07 | -35.2 | fail |
| X5 BEG | retest | 0.498 | 7130 | 25.9 | 0.176 | -0.96 | -1.32 to -0.62 | -24.9 | fail |
| X5 BEG | brk | 0.508 | 7454 | 27.1 | 0.184 | -0.79 | -1.03 to -0.53 | -21.5 | fail |
| X5 BEG | rej | 0.518 | 6039 | 22.0 | 0.193 | -0.62 | -0.93 to -0.32 | -13.6 | fail |
| X5 BEG | secs | 0.508 | 7656 | 27.8 | 0.185 | -1.09 | -1.39 to -0.80 | -30.3 | fail |
| X5 BEG | rate | 0.505 | 6505 | 23.7 | 0.182 | -1.28 | -1.58 to -0.97 | -30.2 | fail |
| X5 BEG | prior | 0.506 | 6460 | 23.5 | 0.181 | -0.93 | -1.20 to -0.69 | -21.9 | fail |
| X5 BEG | spread | 0.501 | 9331 | 33.9 | 0.177 | -1.90 | -2.20 to -1.62 | -64.4 | fail |
| X5 BEG | logistic | 0.511 | 5876 | 21.4 | 0.187 | -0.65 | -1.00 to -0.31 | -13.9 | fail |
| X5 END | eff | 0.540 | 60 | 0.2 | 0.267 | -0.70 | -3.92 to +2.56 | -0.2 | fail |
| X5 END | imb | 0.471 | 71 | 0.3 | 0.169 | -2.16 | -4.73 to +0.65 | -0.6 | fail |
| X5 END | dd | 0.555 | 64 | 0.2 | 0.281 | -0.51 | -3.79 to +3.14 | -0.1 | fail |
| X5 END | retest | 0.574 | 157 | 0.6 | 0.229 | -0.35 | -2.44 to +1.82 | -0.2 | fail |
| X5 END | brk | 0.518 | 69 | 0.3 | 0.232 | -0.07 | -3.22 to +3.06 | -0.0 | fail |
| X5 END | rej | 0.594 | 60 | 0.2 | 0.283 | +1.57 | -2.16 to +5.91 | +0.3 | fail |
| X5 END | secs | 0.506 | 59 | 0.2 | 0.271 | -0.78 | -4.49 to +2.96 | -0.2 | fail |
| X5 END | rate | 0.553 | 38 | 0.1 | 0.342 | +1.26 | -2.52 to +5.18 | +0.2 | fail |
| X5 END | prior | 0.478 | 60 | 0.2 | 0.169 | -2.22 | -4.81 to +0.92 | -0.5 | fail |
| X5 END | spread | 0.610 | 70 | 0.3 | 0.333 | +0.61 | -2.89 to +3.99 | +0.2 | fail |
| X5 END | logistic | 0.522 | 78 | 0.3 | 0.234 | -0.89 | -4.27 to +2.68 | -0.3 | fail |
| X10 BEG | eff | 0.507 | 2071 | 7.5 | 0.351 | -1.27 | -1.84 to -0.65 | -9.6 | fail |
| X10 BEG | imb | 0.495 | 1541 | 5.6 | 0.333 | -1.37 | -2.12 to -0.55 | -7.7 | fail |
| X10 BEG | dd | 0.497 | 1646 | 6.0 | 0.350 | -0.86 | -1.50 to -0.14 | -5.2 | fail |
| X10 BEG | retest | 0.490 | 1960 | 7.1 | 0.331 | -1.38 | -2.08 to -0.74 | -9.8 | fail |
| X10 BEG | brk | 0.496 | 1236 | 4.5 | 0.338 | -1.80 | -2.66 to -0.93 | -8.1 | fail |
| X10 BEG | rej | 0.507 | 1682 | 6.1 | 0.364 | -0.39 | -0.95 to +0.21 | -2.4 | fail |
| X10 BEG | secs | 0.504 | 2040 | 7.4 | 0.342 | -1.30 | -1.84 to -0.75 | -9.6 | fail |
| X10 BEG | rate | 0.502 | 1731 | 6.3 | 0.343 | -1.31 | -2.06 to -0.63 | -8.2 | fail |
| X10 BEG | prior | 0.495 | 1714 | 6.2 | 0.323 | -1.67 | -2.39 to -0.98 | -10.4 | fail |
| X10 BEG | spread | 0.503 | 2600 | 9.5 | 0.345 | -1.80 | -2.41 to -1.26 | -17.0 | fail |
| X10 BEG | logistic | 0.499 | 1913 | 7.0 | 0.344 | -1.71 | -2.48 to -0.93 | -11.9 | fail |
| X10 END | eff | 0.515 | 259 | 0.9 | 0.359 | -1.24 | -3.01 to +0.64 | -1.2 | fail |
| X10 END | imb | 0.513 | 291 | 1.1 | 0.330 | -1.81 | -3.46 to -0.20 | -1.9 | fail |
| X10 END | dd | 0.509 | 217 | 0.8 | 0.352 | -1.43 | -3.27 to +0.46 | -1.1 | fail |
| X10 END | retest | 0.522 | 396 | 1.4 | 0.352 | -1.18 | -2.62 to +0.19 | -1.7 | fail |
| X10 END | brk | 0.512 | 266 | 1.0 | 0.361 | -0.92 | -2.51 to +0.76 | -0.9 | fail |
| X10 END | rej | 0.503 | 220 | 0.8 | 0.346 | -1.43 | -3.44 to +0.72 | -1.1 | fail |
| X10 END | secs | 0.508 | 253 | 0.9 | 0.328 | -1.94 | -3.62 to -0.34 | -1.8 | fail |
| X10 END | rate | 0.535 | 222 | 0.8 | 0.344 | -1.84 | -3.83 to +0.22 | -1.5 | fail |
| X10 END | prior | 0.481 | 244 | 0.9 | 0.333 | -1.83 | -3.75 to +0.15 | -1.6 | fail |
| X10 END | spread | 0.509 | 422 | 1.5 | 0.333 | -2.37 | -3.93 to -0.89 | -3.6 | fail |
| X10 END | logistic | 0.502 | 286 | 1.0 | 0.366 | -1.26 | -2.94 to +0.53 | -1.3 | fail |
| X15 BEG | eff | 0.494 | 583 | 2.1 | 0.505 | -1.23 | -2.24 to -0.16 | -2.6 | fail |
| X15 BEG | imb | 0.491 | 816 | 3.0 | 0.505 | -1.37 | -2.33 to -0.22 | -4.1 | fail |
| X15 BEG | dd | 0.495 | 752 | 2.7 | 0.522 | -0.85 | -1.82 to +0.17 | -2.3 | fail |
| X15 BEG | retest | 0.490 | 740 | 2.7 | 0.493 | -1.58 | -2.55 to -0.48 | -4.2 | fail |
| X15 BEG | brk | 0.494 | 519 | 1.9 | 0.506 | -1.66 | -2.97 to -0.36 | -3.1 | fail |
| X15 BEG | rej | 0.501 | 799 | 2.9 | 0.537 | -0.33 | -1.36 to +0.70 | -1.0 | fail |
| X15 BEG | secs | 0.495 | 551 | 2.0 | 0.495 | -1.80 | -2.98 to -0.62 | -3.6 | fail |
| X15 BEG | rate | 0.502 | 725 | 2.6 | 0.520 | -1.00 | -2.06 to -0.00 | -2.6 | fail |
| X15 BEG | prior | 0.493 | 744 | 2.7 | 0.514 | -0.95 | -2.09 to +0.17 | -2.6 | fail |
| X15 BEG | spread | 0.498 | 1200 | 4.4 | 0.509 | -1.78 | -2.73 to -0.97 | -7.8 | fail |
| X15 BEG | logistic | 0.496 | 695 | 2.5 | 0.523 | -0.90 | -2.01 to +0.27 | -2.3 | fail |
| X15 END | eff | 0.507 | 299 | 1.1 | 0.528 | -0.91 | -2.75 to +0.79 | -1.0 | fail |
| X15 END | imb | 0.480 | 287 | 1.0 | 0.493 | -1.86 | -3.50 to -0.17 | -1.9 | fail |
| X15 END | dd | 0.505 | 322 | 1.2 | 0.520 | -1.02 | -2.83 to +0.72 | -1.2 | fail |
| X15 END | retest | 0.478 | 245 | 0.9 | 0.483 | -1.98 | -4.03 to +0.11 | -1.8 | fail |
| X15 END | brk | 0.493 | 174 | 0.6 | 0.500 | -1.94 | -4.34 to +0.56 | -1.2 | fail |
| X15 END | rej | 0.494 | 288 | 1.0 | 0.528 | -0.71 | -2.67 to +1.16 | -0.7 | fail |
| X15 END | secs | 0.504 | 287 | 1.0 | 0.540 | -0.43 | -2.33 to +1.18 | -0.4 | fail |
| X15 END | rate | 0.524 | 237 | 0.9 | 0.555 | -0.14 | -2.24 to +1.67 | -0.1 | fail |
| X15 END | prior | 0.482 | 335 | 1.2 | 0.498 | -1.55 | -3.40 to +0.13 | -1.9 | fail |
| X15 END | spread | 0.496 | 480 | 1.7 | 0.502 | -2.17 | -3.69 to -0.83 | -3.8 | fail |
| X15 END | logistic | 0.498 | 284 | 1.0 | 0.504 | -1.39 | -3.32 to +0.56 | -1.4 | fail |

## 5. 2024 development


## Base rates against the random-walk benchmark

| Group | Events | Per day | Success | Fail | Unresolved | Success rate (resolved) | Random-walk benchmark | Mean executable pips/event | Pips/day if every event traded |
|---|---|---|---|---|---|---|---|---|---|
| X5 BEG | 23119 | 79.2 | 4093 | 18890 | 136 | 0.178 | 0.174 | -0.92 | -73.0 |
| X5 END | 274 | 0.9 | 60 | 214 | 0 | 0.219 | 0.194 | -0.38 | -0.4 |
| X10 BEG | 6132 | 21.0 | 2119 | 3950 | 63 | 0.349 | 0.344 | -0.79 | -16.5 |
| X10 END | 890 | 3.0 | 297 | 591 | 2 | 0.334 | 0.349 | -1.35 | -4.1 |
| X15 BEG | 2809 | 9.6 | 1405 | 1371 | 33 | 0.506 | 0.516 | -1.20 | -11.5 |
| X15 END | 1022 | 3.5 | 517 | 495 | 10 | 0.511 | 0.521 | -1.15 | -4.0 |

## X5 BEG: SUCCESS vs FAIL (4093 vs 18890)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.511 | + | 0.183 | -1.30 | 0.171 |
| imb | new | 0.501 | + | 0.179 | -1.11 | 0.179 |
| dd | new | 0.502 | − | 0.180 | -1.23 | 0.178 |
| retest | new | 0.504 | + | 0.182 | -0.72 | 0.185 |
| brk | new | 0.501 | − | 0.175 | -0.97 | 0.183 |
| rej | new | 0.520 | + | 0.197 | -0.36 | 0.167 |
| secs | reference | 0.517 | − | 0.186 | -1.05 | 0.161 |
| rate | reference | 0.504 | + | 0.186 | -1.15 | 0.182 |
| prior | reference | 0.505 | + | 0.180 | -0.88 | 0.175 |
| spread | reference | 0.504 | + | 0.185 | -1.39 | 0.180 |

Logistic (all features), in-sample 2024 AUC 0.521; top quintile success 0.200, mean pips -0.24

## X5 END: SUCCESS vs FAIL (60 vs 214)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.544 | + | 0.218 | -2.00 | 0.255 |
| imb | new | 0.517 | + | 0.255 | -0.66 | 0.255 |
| dd | new | 0.515 | − | 0.232 | -2.47 | 0.190 |
| retest | new | 0.549 | − | 0.254 | -0.14 | 0.185 |
| brk | new | 0.542 | − | 0.236 | +0.26 | 0.214 |
| rej | new | 0.584 | + | 0.236 | +0.59 | 0.073 |
| secs | reference | 0.558 | − | 0.250 | -0.87 | 0.218 |
| rate | reference | 0.508 | + | 0.182 | -2.92 | 0.182 |
| prior | reference | 0.524 | + | 0.255 | -0.42 | 0.145 |
| spread | reference | 0.558 | + | 0.241 | -1.79 | 0.158 |

Logistic (all features), in-sample 2024 AUC 0.619; top quintile success 0.327, mean pips +1.86

## X10 BEG: SUCCESS vs FAIL (2119 vs 3950)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.506 | + | 0.350 | -1.28 | 0.329 |
| imb | new | 0.504 | − | 0.354 | -0.63 | 0.343 |
| dd | new | 0.502 | + | 0.336 | -1.13 | 0.337 |
| retest | new | 0.512 | + | 0.378 | +0.11 | 0.348 |
| brk | new | 0.509 | + | 0.356 | -1.10 | 0.335 |
| rej | new | 0.511 | + | 0.362 | -0.44 | 0.340 |
| secs | reference | 0.511 | − | 0.358 | -0.84 | 0.324 |
| rate | reference | 0.511 | + | 0.378 | -0.28 | 0.341 |
| prior | reference | 0.512 | − | 0.343 | -0.95 | 0.329 |
| spread | reference | 0.512 | + | 0.372 | -0.80 | 0.352 |

Logistic (all features), in-sample 2024 AUC 0.527; top quintile success 0.392, mean pips -0.20

## X10 END: SUCCESS vs FAIL (297 vs 591)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.542 | + | 0.376 | -1.13 | 0.258 |
| imb | new | 0.522 | + | 0.376 | -0.39 | 0.348 |
| dd | new | 0.517 | − | 0.337 | -2.00 | 0.297 |
| retest | new | 0.506 | − | 0.353 | -1.17 | 0.342 |
| brk | new | 0.510 | − | 0.388 | +0.43 | 0.335 |
| rej | new | 0.513 | + | 0.337 | -1.02 | 0.309 |
| secs | reference | 0.552 | − | 0.406 | +0.17 | 0.270 |
| rate | reference | 0.532 | + | 0.371 | -0.77 | 0.303 |
| prior | reference | 0.512 | − | 0.341 | -1.19 | 0.315 |
| spread | reference | 0.525 | + | 0.357 | -1.50 | 0.323 |

Logistic (all features), in-sample 2024 AUC 0.552; top quintile success 0.416, mean pips +0.12

## X15 BEG: SUCCESS vs FAIL (1405 vs 1371)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.501 | − | 0.545 | +0.28 | 0.522 |
| imb | new | 0.515 | − | 0.540 | -0.22 | 0.498 |
| dd | new | 0.506 | + | 0.556 | +0.40 | 0.511 |
| retest | new | 0.511 | + | 0.517 | -0.82 | 0.479 |
| brk | new | 0.520 | + | 0.528 | -1.60 | 0.495 |
| rej | new | 0.507 | + | 0.504 | -1.16 | 0.495 |
| secs | reference | 0.501 | + | 0.524 | -0.62 | 0.514 |
| rate | reference | 0.510 | + | 0.521 | -1.29 | 0.510 |
| prior | reference | 0.503 | + | 0.506 | -1.23 | 0.490 |
| spread | reference | 0.518 | + | 0.528 | -1.54 | 0.476 |

Logistic (all features), in-sample 2024 AUC 0.534; top quintile success 0.549, mean pips -0.46

## X15 END: SUCCESS vs FAIL (517 vs 495)

| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |
|---|---|---|---|---|---|---|
| eff | new | 0.515 | + | 0.522 | -2.08 | 0.502 |
| imb | new | 0.505 | − | 0.547 | +0.24 | 0.542 |
| dd | new | 0.514 | − | 0.512 | -1.80 | 0.515 |
| retest | new | 0.521 | + | 0.522 | -0.89 | 0.478 |
| brk | new | 0.529 | + | 0.547 | -1.43 | 0.488 |
| rej | new | 0.513 | + | 0.537 | -0.12 | 0.493 |
| secs | reference | 0.512 | − | 0.495 | -2.20 | 0.502 |
| rate | reference | 0.510 | + | 0.488 | -2.69 | 0.512 |
| prior | reference | 0.519 | − | 0.547 | +0.11 | 0.483 |
| spread | reference | 0.515 | + | 0.525 | -1.91 | 0.517 |

Logistic (all features), in-sample 2024 AUC 0.554; top quintile success 0.596, mean pips +0.49

model_2024.json sha256 1dc0fce24864d1aed5a0c6d2ebf57c0d73a39d785fe38bad0a0f2dbc8df69eb9

## 6. Reproduce

Folder `move_onset_20261222/`:
- `events.py <year> <out>`: events, measures and outcomes;
- `analyse.py dev`: 2024 development, which freezes `model_2024.json`;
- `analyse.py val`: the 2025 validation.
