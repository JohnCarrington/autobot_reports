# Stage 1 consolidated deployment recommendation (16 December 2026)

**This is a recommendation only.** Nothing is deployed or enabled. New DEMO entries stay paused
(`data/control/pause_new_trades`). Deployment, enabling the switches and resuming DEMO entries are three separate owner
approvals.

## 1. What is proposed

- **Commit `a81e9ce`.** Branch `stage1-deploy-20261216`, on production `5b5019e`. It is local and has not been pushed.
  The full suite ran inside the commit hook and passed: **4,015 passed, 6 skipped, 0 failed** (6 h 36 min, finished
  18:05:51 UTC, 16 Dec).
- **It contains five owner-approved features.** Each has its own switch, and each switch is off if left out:

| Feature | Switch(es) | Matrix row | Deficiency it addresses |
|---|---|---|---|
| P-2: slow trend holds only a proved trend | `ANALYSER_SLOW_TREND_FAILED_EXTENSION` | MI-18 | ST-2 kept a trend after a failed extension (exhaustion investigation, 15 Dec) |
| PEC: post-exhaustion consolidation | `ANALYSER_POST_EXHAUSTION_CONSOLIDATION` | MI-19 | After a failed extension, rejections in the exhausted direction restarted too easily |
| One-way trend proof, at least 3 candles, plus option B | `ANALYSER_TREND_PROOF_ONE_WAY`, `ANALYSER_TREND_PROOF_ONE_WAY_PROVISIONAL`; setting `[market_states] one_way_min_candles = 3` | ND-01 (one-way part) | One-way slides never proved a trend (11 Dec) |
| PR-2: EMA pullback out of the emerging-trend ladder | `EMERGING_LADDER_EXCLUDES_EMA_PULLBACK` | ND-13 | The ladder cut EMA pullback trades that its own design manages |
| Bi: STP observed-extreme reference | `STP_OBSERVED_EXTREME_REFERENCE` | STP-15 | STP issued no recommendations at a fresh extreme, for example after 14 Dec 08:00 |
| O-1: opportunity recording, recording only | `OPPORTUNITY_RECORDING` | ND-14 | Ideas and trades did not record the regime, journey or STP context they were taken in |

- **Left out on purpose:**
  - P-1 is retained OFF on its own branch (`c2e051d`), under option (a). This is not a withdrawal.
  - `ANALYSER_PIVOT_TREND` is in the code but stays off.

## 2. Functional readiness (the basis of this recommendation)

| Feature | Functional evidence | Ready? |
|---|---|---|
| **All, with every switch off** | State-level parity over 2 Nov – 15 Dec (9,240 candles): identical to `5b5019e` (1,200 state changes). The full suite passes. Trade-level parity on three weeks: identical (section 4) | **Yes** |
| **P-2 + PEC** | Acceptance passed on the reference days (15 Dec report). Technical and real-candle tests pass, including a 19/19 subset. With the switches on, state parity is identical to the research tree that was accepted. P-1 has been removed, and no test or code path needs it | **Yes** |
| **One-way, min 3 + B** | 14 dedicated tests. The setting is validated (1–50) and documented. With min 1 and B off it is identical to the ND-01 build. The full all-on state parity is identical to the research tree (1,255 changes) | **Yes** |
| **PR-2** | Dedicated tests. In the all-on replay its only effect is on EMA pullback exits: 4 trades exit by their own rules instead of the ladder. The trade manager never names STP | **Yes** |
| **Bi** | Dedicated tests. In the replay it issues recommendations at fresh extremes, which was the deficiency. **Three findings (16 Dec) are all intended behaviour.** One design gap is known: the OD-31 reclaim uses the current zone edge (Q4). Four design questions are open (Q1–Q4, `acf2214`). None is a defect, and none blocks deployment | **Yes** (design questions open) |
| **O-1** | Recording only. The owner-approved boundary test enforces that admission, execution, safety and trade management never consume the recording. In the all-on replay the field is present (1,559 occurrences in the 6–11 Dec records). Trade parity with O-1 on and off: identical on three weeks (section 4) | **Yes** |

## 3. Historical replay performance (diagnostic only, not the basis)

These figures **do not** support or reject any feature. Live DEMO is the judge.

**W-4, seven weeks (2 Nov – 15 Dec), net pips:**

| Variant | Net pips | Max drawdown |
|---|---|---|
| Production | +889.0 | 205 |
| P-2 + PEC | +850.2 | 205 |
| One-way, min 3 + B | +935.5 | 217 |
| Both | +908.7 | 217 |

Two strategies were not covered: the W-4 replay did not exercise LSR or Momentum. STP was identical in all four
variants, because Bi was not in W-4.

**All switches on, three reference weeks:**
- Every entry outside STP is identical to the W-4 "both" variant.
- PR-2 changed 4 EMA pullback exits, by +34.5 pips in total.
- STP: all of the differences come from Bi:
  - 15–20 Nov: −0.7 vs +10.5;
  - 6–11 Dec: −30.1 vs +15.1.
- The 16 Dec attribution found that the Bi-only recommendations lose historically. That is behaviour as designed, not
  execution or management faults.
- No trade-keeper errors occurred in any run.

## 4. Trade-level parity (completed 16 Dec, 19:56 UTC)

Both conditions passed. The runs used the deployable code `a81e9ce` over the three reference weeks. Script:
`~/research/allon_integration_20261216/compare_parity.py`; output in `parity_results.txt`.

| Week | O-1 on vs off (all other new switches on) | All new switches off vs production (`5b5019e`, W-4 PROD) |
|---|---|---|
| 15–20 Nov | **Identical**: 88 trades, 76 STP recommendations, 1,222 zone-entry events | **Identical**: 67 of 67 trades |
| 6–11 Dec | **Identical**: 82 trades, 76 recommendations, 997 events | **Identical**: 70 of 70 trades |
| 13–15 Dec (to 13:00) | **Identical**: 22 trades, 20 recommendations, 253 events | **Identical**: 14 of 14 trades opened before 13:00 |

How the comparison was made:
- The O-1 comparison ignores only two things: the O-1 field itself, and the random suffix the sandboxed broker adds to
  simulated deal references.
- The O-1 field is present only with O-1 on: 1,370, 1,559 and 405 occurrences, against 0 with it off.
- No run had a trade-keeper error.

**Owner decisions still needed:**
- approve deployment of `a81e9ce`;
- approve which switches to enable;
- separately, approve resuming DEMO entries.

## 5. Recommendation

- **Deploy `a81e9ce`, and enable all five features together.** Both parity conditions have passed (section 4).
- **Why together:** this is the combination that was integration-tested, both in the suite and in the all-on replay.
  O-1 records the context each feature acts in, so DEMO can attribute outcomes without enabling the features one at a
  time.
- **Alternative:** enable them in steps. For example, P-2 + PEC + one-way + O-1 first, then PR-2 and Bi. This gives
  cleaner live attribution but slower DEMO evidence. It is the owner's choice; neither option is a test condition.

**The `.env` lines to add.** There are 7 lines. The setting `one_way_min_candles = 3` is already in
`config/settings.toml` in this commit.

```
ANALYSER_SLOW_TREND_FAILED_EXTENSION=on
ANALYSER_POST_EXHAUSTION_CONSOLIDATION=on
ANALYSER_TREND_PROOF_ONE_WAY=on
ANALYSER_TREND_PROOF_ONE_WAY_PROVISIONAL=on
EMERGING_LADDER_EXCLUDES_EMA_PULLBACK=on
STP_OBSERVED_EXTREME_REFERENCE=on
OPPORTUNITY_RECORDING=on
```

`ANALYSER_PIVOT_TREND` is left out, so it is off.

**Procedure:**
1. Tag `pre-deploy-stage1-20261216` at `5b5019e`.
2. Check out `a81e9ce`, detached, in `/opt/autobot`.
3. Add the lines above to `.env`.
4. The owner restarts the price service. The pause file stays on until the owner separately approves resuming
   entries.
5. Verify the start-up log lists the switches as on, and that the first decisions carry `opportunity_context`.

**Undo:**
- **One feature:** set its line to `off` and restart. The code is byte-identical to production when off.
- **Everything:** check out `5b5019e`, remove the 7 lines and restart.

**Matrix, in the same change:**
- MI-18, MI-19, ND-01 (one-way part), ND-13, STP-15 and ND-14 move from section 3.10 to deployed and enabled, with
  the time.
- Add `ANALYSER_TREND_PROOF_ONE_WAY_PROVISIONAL`, which has no row yet.
- P-1 stays in 3.10, retained OFF.

**Housekeeping, not part of this change.** `LEVEL_STOPS=on` in `.env` is read by no code. This is already in the matrix
(section 3.9, forensic O-3, open).
