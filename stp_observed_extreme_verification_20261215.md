# STP observed-extreme reference (Bi): remaining verification (15 December 2026)

**Host:** AutoBot, new London server. **Code:** AutoBot branch `stp-observed-extreme-20261215`, commit `3480bdb`
(switch `STP_OBSERVED_EXTREME_REFERENCE`, off if left out). **Implementation report:**
`stp_observed_extreme_implementation_20261215.md`.

**Status:** nothing was changed in the implementation, and nothing was merged, deployed, restarted or activated.
Production was not touched (`/opt/autobot` `5b5019e`, `autobot-prices` PID 2229529), and neither were the other
sessions' worktrees.

---

## 1. Structure break inside the entry zone

### 1.1 The cases

Every switch-on recommendation in the reference sets (14–15 Dec, 18–20 Nov, 9–10 Dec) whose 4-hour structure-break
level lies inside its own entry zone is listed below. The last row is production's own recommendation, which does the
same with the switch off.

The **band** is the part of the zone beyond the structure break: for a BUY, from the zone bottom up to the level; for
a SELL, from the level up to the zone top. A 4-hour close inside the band invalidates the recommendation, even though
price there is still inside the zone.

| Published | Trade | Zone | Structure break (reference) | Zone break | Band / zone width | What happened next (recorded candles, bid) |
|---|---|---|---|---|---|---|
| 19 Nov 17:00 | BUY | 13100–13104.4 | 13101.4 (observed low 13104.4) | 13097.0 | 1.4 / 4.4 | zone reached 17:10; hourly close beyond the zone break 22:00; 4-hour close 13085.4 at 00:00, beyond the zone break |
| 19 Nov 19:05 | BUY | 13084.1–13094.8 | 13091.8 (observed low 13094.8) | 13081.1 | 7.7 / 10.7 | zone reached 19:55; hourly zone break **22:00**; 4-hour close 13085.4 **inside the band** at 00:00, 2 hours later |
| 19 Nov 20:00 | BUY | 13084.1–13092.2 | 13089.2 (observed low 13092.2) | 13081.1 | 5.1 / 8.1 | as above: hourly zone break first (22:00), 4-hour close inside the band at 00:00 |
| 9 Dec 12:00 | SELL | 13035.6–13044.4 | 13039.1 (observed high 13036.1) | 13047.4 | 5.3 / 8.8 | zone reached 12:25; hourly zone break **13:00**; 4-hour close 13050.7 at 16:00, beyond the zone break |
| 9 Dec 21:00 | SELL | 13062.8–13072.4 | 13065.8 (observed high 13062.8) | 13075.4 | 6.6 / 9.6 | zone never reached; primary reached 10 Dec 00:20 (ended, destination before entry) |
| 14 Dec 12:00 | BUY | 12861.2–12869.9 | 12866.1 (observed low 12869.1) | 12858.2 | 4.9 / 8.7 | zone reached 12:20; primary 12891.3 reached 14:20 (COMPLETED) |
| 14 Dec 16:00 | BUY | 12850–12854 | 12851 (observed low 12854); re-plan at 17:00 wanted 12850.8, **kept 12851** | 12847.0 | 1.0 / 4.0 | zone reached 17:05; hourly zone break **18:00**; 4-hour close 12849.3 at 20:00, below the zone but above the zone break |
| *19 Nov 11:00 (production, switch off)* | *BUY* | *13162.5–13172.8* | *13165 (confirmed swing low 13168)* | *13159.5* | *2.5 / 10.3* | *hourly zone break 12:00; 4-hour close 13117.2 at 16:00* |

Production publishes this arrangement already: **9 of the 159 recommendations published live since 23 Nov** (6 %)
have their structure break inside the zone, all from confirmed swings. Examples:
- STP-GBPUSD-20261201-1600-83 BUY 13003.9–13014.2, level 13010.9;
- STP-GBPUSD-20261214-0200-158 BUY 12891.3–12900, level 12894.3.

With the switch on, the reference sets give 7 such publications out of about 60 distinct recommendations (about
12 %). The arrangement is more frequent because the zone is often built around the extreme itself: the zone
includes "New York session low (so far)", which is the observed low.

### 1.2 Consistent with the approved methodology?

**Yes.**
1. **The zone may contain the reference.**
   - Reachability marks a zone UNLIKELY only when it lies **wholly** beyond the reference. That is design D-14 ("beyond
     the 4-hour invalidation point"); the planner implements it as "wholly above the last 4-hour lower high"
     (`planner/assess.py` lines 45, 294).
   - A zone that straddles the reference is therefore reachable, and that is approved behaviour, with or without Bi.
2. **The structure break is 3 pips beyond the reference** (ARCH 10.2, D-20). So whenever the reference lies more than
   3 pips inside a zone's far edge, the level is inside the zone.
   - Bi changes only which price is the reference. It does not change this rule or how zones are built.
3. **No approved rule orders the two levels.** ARCH 10.2 lists the zone break (1-hour close beyond the far edge) and
   the failure of a significant level (4-hour close) as separate invalidations. Neither the design nor the decisions
   require the structure break to lie beyond the zone break, or outside the zone.

### 1.3 Does it create contradictory entry and invalidation conditions?

**There is no logical contradiction**, because the conditions are tested on different evidence:
- entry is a **tick** inside the zone (zone entry, D-3 amended);
- the structure break is a **finished 4-hour close** beyond the level.

A tick in the band does not invalidate anything. **But the band creates an inconsistency in risk:**
1. **Entry is allowed at prices that, if held to a 4-hour close, end the premise.** A trade entered in the band can be
   closed by trade management's structural exit at or near its own entry price. The exit is
   `strategies/stp_structural/strategy.py structural_break`: a 4-hour close at or beyond the frozen `structure_break`.
   The trade's stop, at the zone break plus the buffer, is never reached in that case.
2. **The protection is tighter than the stop.** In all of these cases the structure break lies between the zone and
   the zone break.
   - For the planner: a 4-hour close in the band invalidates the recommendation, so no further entries are made,
     while price is still inside the zone.
   - For an open trade: it is closed on the 4-hour close, not at the stop.
3. **In the reference data the risk never materialised.**
   - In every case where the 4-hour level was crossed, the hourly zone break had already happened (2 to 3 hours
     earlier) or happened in the same candle. The recommendation and any trade were therefore already ended by the
     zone break.
   - Two 4-hour closes fell inside the band (19 Nov 00:00, 13085.4). Both came 2 hours after the 22:00 hourly zone
     break.
   - No live trade has ever been closed by an STP structure break (no "STP's structure break" exit in the production
     records).
4. **It can happen.** A 4-hour close inside the band without any earlier hourly close beyond the zone break is
   possible: price goes into the lower part of a BUY zone and the 4-hour candle closes there. Then:
   - the recommendation is invalidated while price is inside the zone;
   - an open trade is closed by the structural exit above its stop, possibly at a small loss or near break-even.
   This behaviour is the same for production's 9 live cases.

**Classification: APPROVED DESIGN LIMITATION** (it exists without Bi; Bi makes it more frequent). It is not a defect
of the Bi build.

**For the owner, if wanted (not built, not proposed for this change):**
- (a) refuse a zone whose structure break lies inside it;
- (b) move the zone's far edge to the structure break;
- (c) accept as is.
Each would be a methodology change across both reference types. None is required for Bi as approved.

---

## 2. Dashboard presentation

**Checked.**
- The running dashboard's code (PID 2042106, started 11 Dec, `810ce30`) is identical to the branch's
  `dashboard/stp.py` (no difference).
- Its data functions (`dashboard/stp.py overview`) were run offline, from the branch, on the planner output of the
  real tracker replay of 14 Dec 11:55–17:00 with the switch on (a temporary copy; nothing written to production).

| Shown | Value for BUY STP-GBPUSD-20261214-1600-3 at 17:00:30 |
|---|---|
| Entry zone | 1.28500–1.28538 (after the 17:00 edge update, FC-05) |
| Chart lines | "Invalidation: 1h close beyond" 1.28470; **"Structure break: 4h close beyond" 1.28510**, the published level that was kept (the re-plan's 1.28508 is not shown) |
| Invalidation conditions (text) | "a 4-hour close at or below 1.28510 (beyond the observed low 1.28540 (price is beyond the last confirmed 4-hour swing low 1.28973; not a confirmed swing))" |
| Opportunities list | the recommendation, with its zone |
| "Last 4-hour opposite swing" (forecast panel) | the main plan's confirmed swing (unchanged field `h4_last_swing`) |

**Findings:**
1. **Correct.** The dashboard shows the published (kept) structure break and names the observed extreme as "not a
   confirmed swing".
2. **Not shown:**
   - whether the reference is a confirmed swing or an observed extreme, except through the text
     (`invalidation.structure_reference`);
   - the level a re-plan would have set (`observations.structure_break_replan`).
   Neither field is needed to trade or to read the plan. Showing them would be a dashboard change, which is not part
   of Bi.
3. **Cosmetic:** the condition text has nested brackets. This is in the planner's wording, not the dashboard.
4. With the switch on, the chart's structure-break line can sit inside the shaded entry zone (section 1).
5. No dashboard restart is needed for Bi: it reads the planner's file.

---

## 3. Testing: schedule and integrated regression suite

### 3.1 Schedule as run

- **Stopped trading-hours replays.** A first pair of Bi replays was started at 13:20 UTC on 15 Dec, during trading
  hours, contrary to the agreed operational constraint. They were stopped at 13:29 UTC on the owner's challenge.
  During those nine minutes production was unaffected: the planner ran on time, candles were complete and the
  journal had no errors. No result from them is used.
- **Integrated plan.** The owner then asked for one integrated regression suite covering P-2/PEC, PR-2 and Bi, in an
  isolated integration worktree, followed by the three STP reference weeks, all research to stop before 06:00 UTC.
  The three sessions agreed the order. This session (STP Bi) was nominated as coordinator. The order was: AN-5, then
  IDEA-1, then the integrated suite, then the targeted enabled-configuration tests, then the reference weeks. The
  separate full suites for P-2/PEC and PR-2 were dropped as redundant.
- **Brought forward.** On the owner's instruction of about 17:13 UTC on 15 Dec (research priority; new DEMO entries
  paused from 17:14 UTC, open trades still managed), the roadmap session started the same jobs at once. It ran them
  in the same order, with the same inputs and the same scripts, as `accel-laneA-20261215`, with only the
  time-of-day start removed.
- **Timings (UTC).** AN-5 ran 17:15–17:17. IDEA-1 ran 17:17–20:13. The integrated suite ran 20:13–21:57. The
  replays ran 21:57 to 01:53 on 16 Dec. Everything ended well before 06:00.

### 3.2 Integration worktree

The worktree is local and was never pushed or merged. It was built on production `5b5019e` with:
- the exhaustion frozen patch (sha256 `aad098d8…`, P-1/P-2/PEC plus their tests);
- the PR-2 patch (`e1e62ab9…`, plus its opt-out test);
- Bi `3480bdb`.

Its head is `874f8d4`. Every new switch is off by default. At the suite's start both patch inputs were checked to be
unchanged from the ones the worktree was built from, and the worktree was clean.

### 3.3 Integrated full suite on `874f8d4`

**3 failed, 3998 passed, 6 skipped** (1 h 44 min). All six skips are long-standing, for example a vendor tick archive
that was not supplied.

| Failing test | Cause | Bi? |
|---|---|---|
| `test_planner::test_no_trading_part_uses_the_planner_and_there_is_no_authorisation_switch_yet` | Exhaustion patch, P-1 code: `analyser/structural_levels.py` mentions the planner's weekly levels | No |
| `test_stp_exit_corrections_20261209::test_the_trade_manager_still_never_names_stp` | PR-2: the docstring in `trade_manager/manager.py` names "STP structural" | No |
| `test_stp_integration::test_T49_the_analyser_never_sees_stp_levels` | PR-2: same docstring | No |

- All three tests pass on production `5b5019e`; the exhaustion session re-ran them there to check.
- No test was amended.
- **PR-2 follow-up (after the suite).** The PR-2 owner reworded its docstring; the tests were not changed. The
  change was applied to the integration worktree as local commit `3281513`; the pre-commit full suite was not run.
  The two failing tests, the PR-2 tests and the planner test were then re-run: **142 passed, 1 failed**. The one
  failure is the P-1 planner-boundary test, which awaits the owner's decision through the exhaustion session.
- **Not covered by a full suite.** The PR-2 rewording has not been through a full suite.
- **Bi.** Bi caused no failure.

### 3.4 Targeted tests of the intended enabled configurations (from the same run)

| Feature | Test file | Result | Configuration |
|---|---|---|---|
| P-2/PEC | `test_pec_20261215` | 20 passed | PEC on with P-2 and slow trend on; off parity |
| P-2/PEC | `test_exhaustion_p1_p2_20261215` | 44 passed | P-2 on cases |
| P-2/PEC | `test_pec_real_candles_20261215` | 13 passed | real candles, P-2 + PEC (the intended enabled configuration), first run ever |
| P-2/PEC | `test_exhaustion_p1_p2_real_candles_20261215` | 12 passed | real candles, P-2 alone and P-1 variants |
| PR-2 | `test_emerging_ladder_ema_pullback_opt_out_20261215` | 14 passed | switch on, off and left out |
| PR-2 | `test_emerging_ladder` | 41 passed | ladder unchanged for the other strategies |
| Bi | `test_stp_observed_extreme_20261215` | 16 passed | switch on and off, real candles, real tracker |

**Not tested:** all new switches on together. Each feature's tests switch on only that feature, and the replays
below change only the Bi switch.

---

## 4. STP trade replay: baseline against Bi

### 4.1 What was run

- **Code and switches.** The integration worktree `874f8d4`, with production's switches (credentials removed,
  `TRADING=off`). The only difference between the variants is `STP_OBSERVED_EXTREME_REFERENCE`: off is the baseline,
  on is Bi. The other new switches are off.
- **Engine.** A sandboxed week replay drives the real engine, zone entry and recommendation keeper on 5-minute
  candles.
- **Ticks.** Each candle gives four synthetic ticks (open, the two extremes in candle order, close), so fills inside
  a candle are approximate.
- **Weeks.** 16–20 Nov, 7–11 Dec, and 14 Dec to 15 Dec 13:00. All three ran in full. The keeper had no errors in
  either variant.
- **Pips.** Pips are per trade, unsized. Maximum drawdown is the largest fall from a running peak in cumulative
  pips.

### 4.2 Results

**STP structural, three weeks together**

| Variant | Trades | Wins | Losses | Flat | Net pips | Max drawdown |
|---|---|---|---|---|---|---|
| Baseline | 52 | 20 | 24 | 8 | **+42.6** | 63.0 |
| Bi | 92 | 33 | 45 | 14 | **−57.5** | 90.6 |

**All strategies, three weeks together**

| Variant | Trades | Wins | Losses | Flat | Net pips | Max drawdown |
|---|---|---|---|---|---|---|
| Baseline | 151 | 62 | 81 | 8 | +152.5 | 296.9 |
| Bi | 191 | 75 | 102 | 14 | +52.4 | 328.0 |

The other strategies are identical in both variants: 99 trades, +109.9 pips. This is consistent with STP's
independence.

**By week, STP structural** (recs = recommendations issued, baseline / Bi; observed = Bi recommendations whose
reference is an observed extreme)

| Week | Baseline: trades, W/L/flat, net, DD | Bi: trades, W/L/flat, net, DD | Recs | Observed |
|---|---|---|---|---|
| 16–20 Nov | 21, 7/8/6, +10.5, 31.7 | 41, 15/17/9, −0.7, 61.7 | 38 / 76 | 38 |
| 7–11 Dec | 30, 12/16/2, +15.1, 63.0 | 41, 15/21/5, −30.1, 82.9 | 56 / 76 | 21 |
| 14–15 Dec (to 13:00) | 1, 1/0/0, +17.0, 0.0 | 10, 3/7/0, −26.7, 61.8 | 12 / 20 | 8 |

**By week, all strategies**

| Week | Baseline: trades, net, DD | Bi: trades, net, DD |
|---|---|---|
| 16–20 Nov | 67, −144.2, 192.0 | 87, −155.4, 203.2 |
| 7–11 Dec | 70, +238.0, 179.5 | 81, +192.8, 199.4 |
| 14–15 Dec | 14, +58.7, 28.0 | 23, +15.0, 68.1 |

### 4.3 Where the difference comes from

| Trades | Count | Net pips |
|---|---|---|
| Only in Bi | 46 (37 BUY, 9 SELL) | −116.4 (BUY −90.6, SELL −25.8) |
| Only in the baseline | 6 | −16.3 |
| In both | 46 | identical in both |

- **Bi-only trades.** They closed as follows: 35 at the broker stop (several at breakeven after a trail), 4 forced
  closes (news or 20:30), 2 on the zone break, 2 on the 4-hour structure break, 1 at the broker take profit, 1 at
  the destination, and 1 still open at the end of the data.
- **Main loss.** Most of the loss comes from BUY trades taken while price was still extending below the last
  confirmed swing low. For example, on 19 Nov 15:00–17:00 there were four BUYs into a falling market: −8.9, −8.9,
  −9.6 and −4.4.
- **Structure break inside the zone (section 1).** This was seen in 2 of the 46 Bi-only trades, which the bot
  closed on the structure break. In both, the hourly zone break did not come first.

### 4.4 Reading of the replay

- **What the replay shows.** On these three weeks, Bi does what it was built to do: it publishes recommendations
  while price is beyond the last confirmed swing (2 to 4 times as many observed-extreme recommendations), and it
  leaves every other strategy unchanged. The extra STP trades it produces lost 116.4 pips in total.
- **What it does not show.** Three weeks with synthetic intrabar ticks are a code and behaviour check, not a
  profitability verdict. The live demo record remains the judge.
- **Change.** No change to the implementation was made because of these results.

---

## 5. Governance coordination

- **ND number.** The exhaustion session's uncommitted matrix edits use ND-10 and ND-11. Bi's row, already pushed as
  ND-11, was renumbered **ND-12** (`f6caf47`) so that theirs stand.
- **Order of edits.** The exhaustion session will stash, pull, pop and push its matrix and register edits, keeping
  Bi's STP-15, ND-12, changelog and register rows. Bi makes no further matrix or register edit until that push. This
  report is a new file and touches no shared document.
- **Done after their push (`09582ab`).** A matrix changelog line for this verification was added, and the ND-12 and
  register status rows were updated (integrated suite and replay results).
