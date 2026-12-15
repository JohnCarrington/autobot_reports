# Post-exhaustion consolidation (PEC): implementation, IDEA-1 and integrated regression

**AutoBot, server 167 (London), GBP/USD, 15 December 2026.** Implementation report for the owner. **Not deployed, not activated.** Production is unchanged: `5b5019e`, PID 2229529.

## 1. Owner's decisions in force (15 Dec)

| Decision | Status |
|---|---|
| PEC design (`exhaustion_post_exhaustion_consolidation_design_20261215.md`): approved for implementation behind its own switch, off if left out | **Built** (this report) |
| P-2: held for a combined deployment decision with PEC | Held; not deployed |
| Original P-1: kept OFF (failed functional acceptance, not approved for activation) | Code kept, off |
| IDEA-1: compare production, P-2 alone and P-2 + PEC at idea level, outside trading hours | **Done** (section 4). Run at 17:17–20:13 UTC under the owner's 17:15 instruction (research priority, demo entries paused 17:14 UTC), started by the roadmap session's chain |
| One integrated regression suite (P-2/PEC + STP Bi + PR-2), isolated worktree, not merged | Run by the coordinator (STP Bi session), section 5 |

## 2. What was built

- **Switch:** `ANALYSER_POST_EXHAUSTION_CONSOLIDATION`, on/off, **off if left out**. It is registered in `config/switches.py` and documented in `.env.example` (`=off`), `docs/SETTINGS.md`, `docs/ANALYSER.md` and the `analyser/states.py` docstring.
- **Begins:** an emerging trend that carries a failed extension settles into consolidation. A failed extension is a recorded pullback: a new extreme after a failed bounce, where that extreme failed the trend proof. The analyser then keeps `pec = (exhausted direction, extreme of the failed extension)` and notes it in the state's evidence.
- **Ordinary consolidation is unchanged.** This covers:
  - a proved trend's pause;
  - a cancelled emerging trend;
  - a faded emerging trend;
  - an emerging trend that never extended;
  - the 100 EMA exit;
  - the week's start.
- **Persists:** while the state is consolidation or ranging.
- **Ends:** any change out of consolidation or ranging (`_change`), or the weekly reset (a new machine).
- **During PEC** (`_pec_holds`):
  - A confirmed level rejection in the exhausted direction restarts an emerging trend only if its confirming close is **beyond the extreme**. Exactly at the extreme is not beyond.
  - Otherwise the rejection is skipped, noted once per setup, and the consolidation holds. The same candle can still restart through the existing band breakout.
  - The opposite direction is unchanged (rejection or breakout). No reversal state comes from exhaustion.
  - This also applies inside P-1's branch if P-1 were ever on.
- **No new number.** It uses the consolidation reading, ST-2's pullback tracking, the trend proof, `extreme`, the band breakout and the strong levels.
- **Code:** `analyser/states.py` (+54 lines), `config/switches.py`, the docs. Branch `analyser-exhaustion-p1-p2-20261215` on `5b5019e`. Frozen patch `exh_p2_pec_on_5b5019e.patch`, sha256 `aad098d8…`, 12 files; it also carries P-1/P-2. Commit: see section 8.

## 3. Tests

| Test | Result |
|---|---|
| `tests/technical/test_pec_20261215.py`: 20 tests. Switch off if left out and reads on; `.env.example`; begins only after a failed extension and keeps direction and extreme; not from a proved trend's pause, an emerging trend without extension, a cancelled emerging trend, or the week start; held rejection inside the extreme (noted once); off: restarts as before; beyond the extreme restarts; exactly at the extreme is held; breakout restarts; held rejection on a breakout candle restarts by the breakout; opposite rejection and breakout as before; no opposite state from exhaustion alone; persists into ranging; ends on leaving; with P-1 on a qualifying rejection inside the extreme is held | **PASS** (20/20, worktree) |
| Related technical suites (analyser states, slow trend, regime corrections, P-1/P-2, settings and settings-documented) | **PASS** (1,084, worktree) |
| `tests/functional/test_pec_real_candles_20261215.py` (real candles, production switches; variants off/absent/p2/p2pec/pec) | PASS 13/13 (integrated run, first run) |
| `tests/functional/test_exhaustion_p1_p2_real_candles_20261215.py` | PASS 12/12 (integrated run) |
| Integrated full suite (section 5) | integrated full suite on 874f8d4 (15 Dec 20:13–21:57 UTC): **3 failed, 3998 passed, 6 skipped**. One failure is this patch's: `test_planner.py::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet`, because `analyser/structural_levels.py` (P-1 only) imports the planner's 4-hour swing code. The architecture rule says no trading part may use the planner. The other two failures (`test_the_trade_manager_still_never_names_stp`, `test_T49_the_analyser_never_sees_stp_levels`) come from PR-2's `trade_manager/manager.py` docstring. The roadmap session reports it has reworded that docstring (22:0x UTC, 217 affected tests pass). I have not verified this, and the integrated suite has not been re-run. All three tests pass on production `5b5019e` (re-run separately); the first one fails in this worktree alone. **FAIL: not amended; owner decision required** |

## 4. IDEA-1: idea-level comparison (all recorded weeks, 1 Nov – 15 Dec)

**Method.** `strategies/replay.run` replays each week from its open, through the analyser and every strategy on stored candles, with production's switches of 15 Dec. Each variant changes only the named switches. Every idea was compared on (time, strategy, direction):

- **new:** allowed only in the variant;
- **suppressed:** allowed only in the baseline;
- **delayed:** a suppressed idea followed by a new idea of the same strategy and direction later the same day.

There are no results and no totals: ideas only. The replay does not apply the trading-hours window, so each idea's time is shown; new trades are allowed 06:00–20:30 UTC.

Totals: production 679 allowed ideas (457 inside trading hours); P-2 684 (460); P-2 + PEC 684 (460).

**PEC on top of P-2 (the effect of PEC itself):**

| Week | Change | Time (UTC) | Inside hours | Why |
|---|---|---|---|---|
| 14 Dec | **suppressed** EMA pullback sell 12844.8 | 19:35 | yes | PEC held the 19:25 rejection restart (close 12847.3, not below the extreme 12839.6): consolidation, which does not allow the EMA pullback. This is the live 19:38 trade. Range trade buy 19:55 and slow grind buy 20:20 were already blocked under P-2 (emerging trend) and stay blocked (consolidation) |
| 2 Dec | **new** breakout buy 13016.9 | 20:15 | yes | PEC held the 20:05 rejection buy (close 13015.8, not above the extreme 13018.0). The 20:10 candle then broke out above the upper band (close 13016.5, still below the extreme). That restarts as a **breakout**, and the breakout strategy trades consolidation → emerging-by-breakout transitions. Under P-2 the restart was by rejection one candle earlier, which gives no breakout idea |
| other 5 weeks | none | – | – | The 3 Nov and 11 Nov holds (genuine resumptions recognised 20 minutes later) and the 26 Nov holds changed no idea |

- No idea was **delayed** by PEC.
- The **two breakout sells re-admitted by P-2 remain admissible with PEC**: 10 Nov 09:10 (13432.6) and 10 Dec 11:25 (13023.5). They are opposite-direction breakouts, which PEC deliberately leaves unchanged.

**P-2 alone vs production (for the combined decision):**

| Week | Change | Time (UTC) | Inside hours |
|---|---|---|---|
| 1 Nov wk | new slow grind sell 13409.5 (trend down; production: emerging up) | 2 Nov 19:40 | yes |
| | new breakout buy 13423.5 | 3 Nov 18:05 | yes |
| | suppressed range trade buy 13414.9 (P-2: emerging down; production: ranging) | 3 Nov 20:10 | yes |
| | suppressed level reversal buy 13468.2 (P-2: consolidation) | 4 Nov 20:00 | yes |
| | new breakout buys 13470.6 and 13475.2 | 4 Nov 20:05, 20:35 | yes, no |
| 8 Nov wk | new breakout sell 13432.6 | 10 Nov 09:10 | yes |
| | new breakout buy 13350.4 | 11 Nov 05:20 | no |
| | breakout buy 01:30 → 01:10 (20 minutes **earlier**) | 13 Nov | no |
| 6 Dec wk | new breakout sell 13023.5 | 10 Dec 11:25 | yes |

- P-2's mechanism: a post-exhaustion consolidation that ST-2 used to suppress now exists. A band breakout out of it starts an emerging trend, and the breakout strategy trades that.
- These idea-level effects are wider than the existing-trade effects reported earlier (2 trades). In the 1 Nov week P-2 also changes states that reach slow grind, range trade and level reversal ideas.

**P-2 + PEC vs production:** the union of the two lists above. 7 new and 4 suppressed ideas inside trading hours over 7 weeks, plus 2 new and 1 earlier outside them.

## 5. Integrated regression (coordinator: STP Bi session)

- **Worktree:** `/home/autobot/dev/integration-20261215`, head `874f8d4`, local only, never merged. It is `5b5019e`, plus this frozen patch (`aad098d8`, verified byte-identical to the worktree), plus PR-2 (`e1e62ab9`), plus STP Bi `3480bdb`. All new switches default off.
- **Full suite:** integrated full suite on 874f8d4 (15 Dec 20:13–21:57 UTC): **3 failed, 3998 passed, 6 skipped**. One failure is this patch's: `test_planner.py::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet`, because `analyser/structural_levels.py` (P-1 only) imports the planner's 4-hour swing code. The architecture rule says no trading part may use the planner. The other two failures (`test_the_trade_manager_still_never_names_stp`, `test_T49_the_analyser_never_sees_stp_levels`) come from PR-2's `trade_manager/manager.py` docstring. The roadmap session reports it has reworded that docstring (22:0x UTC, 217 affected tests pass). I have not verified this, and the integrated suite has not been re-run. All three tests pass on production `5b5019e` (re-run separately); the first one fails in this worktree alone. **FAIL: not amended; owner decision required**.
- The switch-on tests listed in section 3 are part of that run and are reported per file from it: test_pec_20261215 20/20, test_exhaustion_p1_p2_20261215 44/44, test_pec_real_candles_20261215 13/13 (first run; variant p2pec = intended enabled configuration), test_exhaustion_p1_p2_real_candles_20261215 12/12: **all PASS**.

## 6. Acceptance criteria (design section 5)

| Ref | Result |
|---|---|
| PEC-1 begins only after a failed extension; not from ordinary consolidation | PASS (technical tests) |
| PEC-2 holds direction and extreme; persists into ranging; ends on leaving | PASS (technical tests) |
| PEC-3 exhausted direction: breakout as now; rejection only beyond the extreme; noted | PASS (technical tests; IDEA-1 14 Dec, 2 Dec) |
| PEC-4 opposite direction identical | PASS (technical; IDEA-1: 10 Nov and 10 Dec breakout sells kept) |
| PEC-5 switch off = production | PASS (functional: off == absent on 14 Dec and 8 Dec; PEC alone leaves 14 Dec evening = production) |
| REF-14D consolidation 19:15, no restart 19:25/19:45/20:10/20:45, 19:38 refused, others unchanged, no reversal | IDEA-1: 19:35 EMA pullback suppressed, nothing else changed on 14 Dec. Functional: PASS (19:15 consolidation; first restart 21:55 breakout down; 19:38 consolidation, not emerging) |
| REF-15D 00:48 slow grind still admitted | IDEA-1: unchanged. Functional: PASS (00:48 trend down) |
| REF-23N, REF-08D unchanged | IDEA-1: no change in those weeks. Functional: PASS (p2pec == p2 on 8 Dec and 23 Nov) |
| GEN-1 all weeks: changes limited and listed | PASS (section 4) |
| IDEA-1 new ideas checked | **Done.** One new idea from PEC (2 Dec 20:15 breakout buy) that the state-level check could not see |
| LIVE | UNVERIFIED (not deployed) |

## 7. Risks and observations for the combined decision

1. **PEC can create a breakout idea** (2 Dec 20:15). Holding a rejection restart lets the next band breakout start the emerging trend, and the breakout strategy trades it. That breakout closed below the extreme, so it was not "renewed progress" by PEC's own test. Requiring breakouts to exceed the extreme (C4) was rejected in the design because it refuses the 15 Dec 00:48 slow grind. Any change is a new design decision.
2. **P-2 re-admits opposite-direction breakout ideas** after exhaustion (10 Nov, 10 Dec, 1 Nov week). PEC keeps them by design: exhaustion does not restrict the opposite direction.
3. The 14 Dec 19:35 suppression is the only refusal attributable to PEC in 7 weeks. The sample is small; generality is UNVERIFIED.
4. Live operation is UNVERIFIED until deployed.

## 8. Branch, commit and links

- **Not committed.** The repository's pre-commit hook runs the full suite, which fails on the P-1 boundary test (section 5). I did not bypass the hook. The content is staged in `/home/autobot/worktrees/exh-p1p2` on branch `analyser-exhaustion-p1-p2-20261215` (still at `5b5019e`). It is identical to the frozen patch `/home/autobot/research/integration_20261215/exh_p2_pec_on_5b5019e.patch` (sha256 `aad098d8…`) that the integrated suite tested.
- **Owner decision required to proceed** (any of these is a change, so none has been made):
  (a) Take P-1 (`analyser/structural_levels.py` and its hooks) out of the deployable P-2 + PEC commit and keep it OFF on a separate branch. P-2 and PEC do not use it.
  (b) Add `analyser/structural_levels.py` to the test's read-as-context list. This amends an approved architecture test, and P-1 would feed the 5-minute state, not context only.
  (c) Rewrite P-1's 4-hour swings inside the analyser without importing the planner. This is a new P-1 change.
  Recommendation: (a). P-1 has failed acceptance and is retained OFF; (a) leaves P-2 + PEC free of the boundary breach.

## 9. Deployment (for the owner's decision; not done)

- **Requested configuration, if approved as a combined decision:** code commit (section 8); `.env` adds `ANALYSER_SLOW_TREND_FAILED_EXTENSION=on` and `ANALYSER_POST_EXHAUSTION_CONSOLIDATION=on`; `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` stays absent or off; `ANALYSER_SLOW_TREND=on` as now.
- **Deploy:**
  1. In `/opt/autobot`, tag `pre-deploy-exhaustion-pec-<date>` at `5b5019e` and check out the commit.
  2. Back up `.env` and append the two lines.
  3. The owner restarts with `sudo systemctl restart autobot-prices.service`.
  4. Verify: service active with 0 errors; both switches read at start-up; positions reconciled; `state_changes.jsonl` continues. The first `ANALYSER_POST_EXHAUSTION_CONSOLIDATION` evidence note appears only when an emerging trend with a failed extension settles.
- **Rollback:** set both lines off (or remove them) and restart. Code with the switches off behaves as `5b5019e`. Alternatively, check out the tag and restore the `.env` backup.
- Deployment readiness is **not claimed** until every item in section 3 and section 5 is PASS.
