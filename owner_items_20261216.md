# Owner's items of 16 Dec 2026: status and findings

This report covers the owner's instructions of 16 Dec 2026.
- Nothing has been deployed or activated.
- Production is unchanged: `/opt/autobot` at `5b5019e`, with the pause file on.

## 1. Decisions recorded (`e2e00eb`)

- **Projection programme:**
  - A1–A3 were approved explicitly on the evening of 15 Dec.
  - §11 decisions 1–5 were approved on 15 Dec.
  - None of these decisions is to be reopened.
  - Recorded in the methodology (§11 decision record), the stage 1 report (§6–7) and roadmap decision 6 (B5/B6).
- **Bi retained.** Owner: "Historical replay performance is not grounds for abandoning an approved feature that addresses a genuine functional deficiency."
  - Recorded in the decision register (STP-Bi), the matrix (ND-12 and changelog) and roadmap decision 2.
  - Deployment and activation still need the owner's approval.

## 2. The three STP findings: design behaviour or defect

Full analysis with file:line evidence: `stp_three_findings_design_or_defect_20261216.md`.

| Finding | Verdict | Mechanism (short) |
|---|---|---|
| Published invalidation 0.2–0.6 pips from the entry | **(A) intended design behaviour.** This is the approved-design limitation already recorded in verification §1 | With Bi on, the reference is the lowest price since the last confirmed swing, including the current price (`planner/assess.py:343-363`). The structure break is that reference minus 3 pips (`assess.py:541`, D-20). The entry zone can contain the same extreme, because "New York session low (so far)" is one of the zone's levels. A BUY zone is UNLIKELY only if its top is below the reference (`assess.py:294-295`), so the zone may straddle it. No approved text orders the structure break relative to the zone. The structure break is a 4-hour **close** test (`planner/opportunities.py:250-260`). The broker stop is the zone break plus the buffer. **STP-Bi-fixed works as designed:** in all 92 Bi trades the structure break equals the level published for that recommendation. The lower levels later on belong to new recommendations |
| Successive BUYs while the fall continued | **(A) intended design behaviour** | Both directions are planned every hour. A plan against the 4-hour direction is a "countertrend reversal" (`assess.py:438`, `471-474`), governed by OD-06 ("H4 direction is context, not a restriction"), OD-16, OD-17 and strategy D-2. **Bi does not change direction or condition:** these are decided from the confirmed structure before Bi's reference applies (`assess.py:451`). Bi removes the swing-low barrier that made every lower support UNLIKELY. STP-Bi explicitly supersedes the old "no BUY proposal" expectation. **Why they repeat:** each new low gives a new recommendation; repeated entries on one recommendation come from the approved 5-minute visit rule (OD-Z1) |
| Trades reaching the first destination gave back all profit | **(A) intended design behaviour** | The code matches the approved exits exactly (`strategies/stp_structural/strategy.py:258-296`; `trade_manager/manager.py:703-718`): take profit at the extended destination; half closed at the primary; break-even from the intermediate (D-5, D-6); half-way break-even only without one (C2 / D-3 A). No partial close or trail at the intermediate was ever approved; the option "close half at the half-way point, then break-even" (D-3 C) was considered and not chosen. None of the nine examples reached the primary. Example: 20 Nov 11:57, break-even at +17.1, best +34.1, primary 41.0 pips away, stopped at 0.0. **The replay's synthetic ticks did not cause this:** the break-even move and the stop-out fall in different 5-minute candles, and the recorded candles cross the level |

- **Implementation defects found:** none.
- **Design gap (C) found in passing.**
  - The failed-breakout reclaim (OD-31) is tested against the zone's **current** edge (`planner/opportunities.py:185-200`). Integration §6.2 does not say which edge.
  - On 14 Dec, recommendation 1600-12 broke at 18:00 against a zone bottom of 12850. A re-plan at 18:00:03 moved the bottom to 12841.8, the new session low.
  - The 19:00 close at 12849.8 then counted as "back inside", restored the recommendation, and enabled the 19:00 and 19:57 BUYs.
  - This is reported for the owner only. No change is proposed and no filter is suggested.
- **Correction to `overnight_findings_regression_o1_stp_bi_20261216.md` §3:**
  - That attribution counted a recommendation as invalidated when price **touched** its structure break inside a candle. The approved invalidation is a **4-hour close** at or beyond it.
  - Re-run with the approved test (`~/research/stp_bi_attribution_20261216/attrib_4h.py`) for the 40 observed-extreme trades:
    - invalidated first: 15 trades, −121.5 (was 17, −120.1);
    - destination first: 19 trades, +54.6 (was 17, +53.2);
    - neither by week end: 6 trades, −43.6 (unchanged).
  - With the +10.4 timing shift, the total is still −100.1. The reading is unchanged.

## 3. O-1: recording-only dependency permitted in the boundary tests

Owner, 16 Dec: "permit the approved recording-only dependency within the boundary tests, while explicitly retaining enforcement that admission, execution, safety and trade management cannot consume the recorded information".

- **Change:** O-1 worktree, branch `opportunity-recording-20261215` on `251fd22`, uncommitted; patch sha256 `75ec8c35…`.
  - `tests/technical/test_market_context.py`: `trading/opportunity.py` added as a context reader.
  - `tests/technical/test_regime_admission.py`: `trading/opportunity.py` allowed `analyser.context.ContextBefore` and `published_before` only.
  - `tests/technical/test_planner.py`: `trading/opportunity.py` treated like the context readers. It may read the planner's published file, but `planner.keeper`, `planner.opportunities`, `planner.panel` and `PLANNER_AUTHORISES` stay forbidden.
- **New test:** `test_admission_execution_safety_and_management_never_consume_the_recording`. It checks that:
  - no module in `strategies`, `orders`, `safety`, `trade_manager`, `rejection`, `analyser`, `levels`, `stp`, `planner` or `records` imports the recorder;
  - only `trading/engine.py` (`OpportunityRecorder`, `fields`) and `trading/stp_zone_entry.py` (`fields`) import it;
  - each use only adds the field to a record being written;
  - the engine never reads its recorder elsewhere.
  - The existing test that nothing outside the recorder names the field is kept.
- **Result:** O-1 tests plus the three boundary files, **127 passed** (16 Dec, 24 min, `nice 19`).
- **Not yet committed.** The repository's pre-commit hook runs the full suite. The hook will not be bypassed. The commit will be made when the integrated suite below has finished, so that only one full suite runs at a time.

## 4. Option (a) for the P-1 architectural dependency: exact wording

This is the wording of option (a), as written in `exhaustion_pec_implementation_20261215.md` §8 (`09582ab`):

> "(a) Take P-1 (`analyser/structural_levels.py` and its hooks) out of the deployable P-2 + PEC commit and keep it OFF on a separate branch. P-2 and PEC do not use it."

**What it would remove from the deployable P-2 + PEC commit.** Everything P-1 only, from the frozen patch `aad098d8`:
- the new file `analyser/structural_levels.py`;
- P-1's branch in the consolidation block of `analyser/states.py` (the restart at structural levels, behind `analyser_consolidation_structural_restart`), and its level hook;
- the structural levels that `analyser/market_state.py` `StateTracker` gives the machine;
- `rejection/watch.py` `RejectionWatcher.pierces` (used only by P-1);
- the switch `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` in `config/switches.py`, `.env.example`, `docs/SETTINGS.md` and `docs/ANALYSER.md`;
- the P-1 test cases in `test_exhaustion_p1_p2_20261215.py` and `test_exhaustion_p1_p2_real_candles_20261215.py`, and the PEC test case "with P-1 on a qualifying rejection inside the extreme is held".

**What stays the same:**
- P-1's own status stays as it is: it failed functional acceptance and is retained OFF. Its code is kept, unchanged, on a separate branch.
- P-2 and PEC keep their behaviour and tests.
- The architecture test is **not** amended. Without P-1's file, the planner-boundary test passes on the deployable commit.

**Approval requested:** option (a) as worded above. Once approved, the split would be made and the P-2 + PEC commit's tests re-run, and nothing would be deployed.

## 5. Integrated regression testing, with all the new switches on together

- **Integration v2 tree** (local, never pushed): `/home/autobot/dev/integration-v2-20261216`.
  - Base: `3281513`, which is `5b5019e` + P-2/PEC `aad098d8` + PR-2 `e1e62ab9` with its reworded comment + Bi `3480bdb`.
  - Added: O-1 `251fd22` and the O-1 boundary-test change, both staged.
  - The only conflicts were adjacent new-switch lines, and both lines were kept.
- **Full suite:** running since 10:41 UTC (`accel-allon-suite-20261216`).
  - Expected about 13:00–14:00 UTC, because it shares the CPUs.
  - The P-1 planner-boundary failure is expected until option (a) is decided.
- **All switches on: full trading engine replay.** Run on the three reference weeks: 16–20 Nov, 7–11 Dec, and 14–15 Dec to 13:00.
  - **ALLON:** P-2, PEC, PR-2, Bi and O-1 on, P-1 off.
  - **ALLON_NOO1:** the same without O-1. It must give identical trades, since O-1 only records.
  - **ALLOFF:** every new switch off, for parity.
  - Worker 1 has been running since 10:24 UTC; worker 2 starts after the suite. Expected about 16:00–17:00 UTC.
  - Each new switch on its own has already passed its targeted tests (15 Dec).

## 6. W-4 four-configuration trading replay: results (diagnostic evidence)

These are diagnostic results, not an acceptance or rejection criterion; live DEMO trading remains the judge.

**Setup:**
- Full engine with paper orders, the trade manager and STP zone entry (lane A's sandboxed, network-blocked harness).
- Code: the local combined tree, which is `5b5019e` + P-2/PEC + the ND-01 one-way proof, with the research attributes 3-candle minimum and option B.
- Production's switch list; Bi is off.
- 7 weeks, 2 Nov – 15 Dec 21:00, 28 runs, all exit 0, **0 keeper errors**.
- Synthetic ticks: 4 per 5-minute candle. LSR and Momentum (tick strategies) are therefore not exercised.

**Totals (pips per trade, unsized):**

| Configuration | Trades | Wins | Losses | Net pips | Max drawdown |
|---|---|---|---|---|---|
| Production | 445 | 194 | 215 | +889.0 | 205.0 |
| P-2/PEC | 447 | 195 | 216 | +850.2 (−38.8) | 205.0 |
| One-way, min 3 + B | 447 | 196 | 215 | +935.5 (+46.5) | 217.0 |
| One-way, min 3 + B, + P-2/PEC | 448 | 197 | 215 | +908.7 (+19.7) | 217.0 |

**By week, net pips:**

| Week | Production | P-2/PEC | One-way | Both |
|---|---|---|---|---|
| 2–6 Nov | +192.8 | +200.4 | +193.7 | +201.3 |
| 9–13 Nov | +299.9 | +259.9 | +299.9 | +259.9 |
| 16–20 Nov | −144.2 | −144.2 | −156.2 | −156.2 |
| 23–27 Nov | +45.0 | +45.0 | +77.6 | +89.6 |
| 30 Nov – 4 Dec | +213.9 | +198.2 | +238.9 | +223.2 |
| 7–11 Dec | +238.0 | +243.0 | +238.0 | +243.0 |
| 14–15 Dec | +43.6 | +47.9 | +43.6 | +47.9 |

**By strategy, net pips (trades):**

| Strategy | Production | P-2/PEC | One-way | Both |
|---|---|---|---|---|
| Slow grind | +391.4 (52) | +389.6 (53) | +450.9 (56) | +449.1 (57) |
| EMA pullback | +256.7 (114) | +261.0 (113) | +247.7 (115) | +264.0 (113) |
| STP structural | +146.5 (190) | +146.5 (190) | +146.5 (190) | +146.5 (190) |
| Level reversal | +79.2 (32) | +79.2 (32) | +96.9 (30) | +96.9 (30) |
| Range trade | +13.9 (26) | +13.3 (25) | +9.2 (25) | +8.6 (24) |
| Breakout | +1.3 (31) | −39.4 (34) | −15.7 (31) | −56.4 (34) |

**What the differences consist of:**
- **STP is identical in all four configurations.** That is consistent with STP's independence from the analyser.
- **P-2/PEC against production:** 6 trades only here (−4.5); 4 only in production (+34.3).
  - Most of the −38.8 is one trade: the 10 Nov 11:50 breakout SELL, +50.0, is replaced by a 09:10 breakout SELL, +10.0.
- **One-way against production:** 15 trades only here (+13.0), 13 only in production (−30.5), 2 changed (+3.0).
  - Mostly slow grind entries that open earlier: for example 2 Nov 08:25 against 08:00, and 4 Nov 00:15 against 01:00.
  - Plus four level reversal and range trades no longer taken.
- **Both against production:** 21 trades only here (+120.5), 18 only in production (+103.8), 2 changed (+3.0).
  - It includes the 10 Nov slow grind +100 entered at 09:25 instead of 13:30.
- **Full trade lists:** `~/research/w4_trading_replay_20261215/results.txt`, produced by `compare.py`.

## 7. Projection stage 2

Resumed on 16 Dec at about 10:30 UTC from the projection workspace (`~/research/projection_techniques_20261215/stage2/`, `STATUS.md`).
- Work is on the development period only, with A1–A3 applied.
- V and H are not read.
- The frozen hypothesis list goes to the owner before any V run.
- Long computing waits for the integrated suite to finish.
