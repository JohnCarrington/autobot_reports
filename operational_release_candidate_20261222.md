# Operational release candidate: one intelligence across the trade lifecycle (22 December 2026)

**Decisions A–G APPROVED by the owner 22 December 2026 ("Approved, report when the full suite finishes"). Status: committed (scoped hook passed); full regression suite running once on the final tree. Not deployed. Deployment awaits the full suite and your approval.**

Release candidate **391c9d0** (product code = 1c49eb7) (`rc/operational-intelligence-20261222`, pushed), from production bd9e90e; tree `a0b3aab` (17 files, about 500 lines). No new switch, analyser, assessment or filter. It reuses Market Intelligence's range and edge events, the PMA reading, the validation step, the structural opportunity calculation (O1), REGIME_MANAGEMENT's premises and events (M-1 to M-5), the exhaustion protect (X-2), and the trade manager's existing break-even and half-close actions.

## What changes, by item of your brief

| # | Change | Built from |
|---|---|---|
| 1 | Slow Grind keeps the common 06:00–20:30 UK hours on every entry path. EMA Pullback keeps them through its existing switch, `EMA_PULLBACK_TRADING_HOURS`, which is switched on at deploy. | `may_open`, which the order sender calls for every order, intrabar and tick entries included |
| 2 | The PMA's reading inside a range adds:<br>• MI's latest edge event: testing, rejection at an edge, or failed breakout back into the range;<br>• the movement's origin and its progress from it. | MI edge events; PMA reading |
| 3 | Destination: for a rotation it is the opposite edge, with its room and whether it has been reached. Otherwise it is the journey's or the STP destination, with invalidation. | `range_destination` and the premise |
| 4 / A / B | **Operational 0.5 R:R check and reached-edge check** in the one validation step for SG, RT, EMA, BO and LR. A trade is refused when:<br>• it continues into a range edge MI has already reached (a breakout beyond the edge is not refused);<br>• the structural reward against its own stop is below 0.5. Reward is the nearest of: the first Major zone, the range edge, the opposing protected level, its own target.<br>STP keeps its own minimum of 1. | `_directional_validation` plus O1's `assess` |
| 5 / A | **EMA Pullback admission** goes through the same validation step. That replaces, for EMA only, the analyser state table and the direction rule. Its setup, stop, target and exits are unchanged. | `allowed()` |
| G | **LSR and Momentum**: the same reached-edge and 0.5 checks against their initial stop. Their signals and trails are unchanged. | tick idea path |
| C | **Destination management is restored for Slow Grind, EMA Pullback and Breakout.** `TREND_STRATEGIES_INDEPENDENT` now applies to admission only.<br>• Inside a range, SG and EMA trade the rotation to the far edge; Breakout gets no premise there.<br>• Trades taken over at a restart get a premise once. | `trade_premise` / `premise()` |
| D | **Management after every candle.** Every trade except STP:<br>• protect (break-even if in profit) when its movement is confirmed against it or failing;<br>• reduce (half close plus break-even if in profit) at its reached range destination.<br>Each action happens once. A stop is never widened. | `_movement`, through the recorder's single PMA read, then the manager's existing actions |
| E | A journey trade whose regime turns RANGING is **protected and handed to the range's edges**, instead of the old M-4 close. | `management_event` |
| F | An opposite idea, or a confirmed opposite PMA movement, leads to protect or reduce, **never an automatic close**. `OPPOSITE_POSITION_RULE=pma` is unchanged. | D |

Not changed:
- news controls;
- broker safeguards;
- stake;
- each strategy's own setup, entry, stop, target and trail;
- STP structural's own management;
- weekly and daily context only.

There is no blanket refusal of ranging or counter-trend trades.

## Failure cases, 21–22 December

The release's code was stepped over the stored 5-minute candles. Each decision uses only what was known at that candle. Trades are taken at their recorded times; no P&L is shown.

**Refused**

| Recorded entry | Under the release | Recorded outcome |
|---|---|---|
| 21 Dec 01:45 SG buy | Refused: outside trading hours | stopped |
| 09:21 LSR sell | Refused: 6.7 pips to S1 against a 17.9-pip stop, R:R 0.4 | closed |
| 11:08 LSR sell | Refused: 0.5 pips to the pivot zone, R:R 0.0 | stopped |
| 14:24 LR sell | Refused: R:R 0.2 | M-4 close 14:55 |
| 15:20 LR sell and RT sell | Refused: the confirmed movement is up | closed |
| 15:48 Momentum sell | Refused: R:R 0.2 | forced close |
| 17:19 SG sell near the floor | Refused: 3.6 pips to S1, R:R 0.3 | forced close |
| 22 Dec 02:35 SG sell, 02:48 EMA sell | Refused: outside trading hours | both stopped |

**Admitted and managed**

| Recorded entry | Management under the release |
|---|---|
| 07:00 LSR sell | Protected in profit at 07:35, when the confirmed movement turned up |
| 16:31 LSR sell | Reduced in profit at the range bottom at 17:20; LSR protected again at 18:30 when the movement failed |
| 13:15 SG sell | Admitted with the rotation premise to S1; failing at 13:55, not in profit, so held; stopped 14:02 |

**Unchanged**
- STP structural entries, including the 06:57 simultaneous buy and sell.
- The 12:30 and 14:10 RT sells, which were admitted.

**14 December test case (decision E)**: the 08:51 level-reversal sell is handed to the range at 14:15 instead of being closed. It half-closes on arrival at the range bottom at 14:40.

Limits:
- Protect and reduce move a stop only when the trade is in profit. Otherwise the decision is recorded and the trade is held.
- Refused trades free their slot. What would have opened instead is not simulated.

## Tests

- **New tests:** 14 for the new behaviour, plus the rotation tests.
- **Updated tests:** each changed only where it asserted replaced behaviour, after checking the actual outputs first:
  - Slow Grind overnight hours;
  - trend premises under TSI;
  - M-4 on RANGING;
  - the 14 December live-context case;
  - the PMA-reader guard. Only the recorder still imports `pma`.
- **Targeted run, 56 files, 4 groups:** the only failures were those replaced-behaviour assertions. They now pass.
- **Full suite:** run once, on 1c49eb7 (tree a0b3aab), in 4 detached low-priority groups, finishing at 10:41 UTC.
  - Result: 4,686 passed, 7 skipped, 3 failed. All 3 were test-side: real-candle expectations for behaviour that decisions C and E replace, checked before updating.
  - **Final release candidate: 391c9d0**, on `rc/operational-intelligence-20261222`, pushed.
  - 391c9d0 changes only those two test files from 1c49eb7; the product code is identical to what the full suite ran.
  - The updated files pass (20 tests), and the commit passed the hook's scoped run.

## Decisions for approval, all together

A–G as listed above (proposed 22 December). Together with deployment of the release candidate to IG DEMO, with these three `.env` lines:

```
EMA_PULLBACK_TRADING_HOURS=on
PMA_VALIDATION_BREAKOUT=on
PMA_VALIDATION_LEVEL_REVERSAL=on
```

All other settings are unchanged. Rollback:
- undo tag `pre-deploy-operational-20261222` at bd9e90e;
- `.env.bak-pre-operational-20261222`.

## Deployment (22 December 2026)

Approved by the owner: "Approved, deploy 391c9d0 with the three .env changes".

- **Code:** /opt/autobot is detached at 391c9d0. The owner restarted both services at 12:02:42 UTC: prices PID 261150, dashboard PID 261170.
- **.env:** three switches changed from off to on: `EMA_PULLBACK_TRADING_HOURS`, `PMA_VALIDATION_BREAKOUT`, `PMA_VALIDATION_LEVEL_REVERSAL`. The other 118 switches are unchanged.
- **Undo:**
  - tag `pre-deploy-operational-20261222` (bd9e90e), pushed;
  - `.env.bak-pre-operational-20261222`.
- **Health checks:**
  - Candle-store check at start-up: 0 problems, 0 new gaps.
  - Order record ready at 12:04:41. Trading ON at 12:08:38, with 1 open trade taken over: an STP structural sell, which keeps its own management.
  - LSR and Momentum warmed up from 5,322 ticks. Price stream connected.
  - The 12:05 and 12:10 candles were processed with no warning or error.
  - The PMA snapshot carries the new range reading, for example "testing the top (test 1)".
