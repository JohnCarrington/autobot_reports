# Profit retention: investigation and recommendations

**AutoBot, server 167 (London), GBP/USD, 15 December 2026. Investigation and proposal only.**

Nothing was changed: no code, no settings, no restarts, no production files.

**Evidence:**
- the live trade journal (`data/records/GBPUSD/trades.jsonl`: 239 trades closed by the bot since 9 Nov; owner closes excluded);
- the live analyser journal (`state_changes.jsonl`);
- the stored 5-minute candles, close side (a buy on the sell price, a sell on the buy price);
- the code at the running commit;
- the earlier reports named in each section.

**Method:** a read-only walk of each trade's own 5-minute path, using each existing protection rule's own numbers.
- A protection arms on a candle's best price and acts from the next candle. This matches the profit-lock chronology fix (MG-03), so a same-candle arm and hit is never counted.
- The entry candle is not used to arm, because it contains prices from before the fill.
- The walk takes a few seconds. No long replay was run, and no full suite.

**What the results are.** Each trade is listed by name. The counts say how many named trades a rule would protect and how many winners it would cut. No pip totals are given (owner's rule: the live demo is the judge).

Scripts: `~/research/profit_retention_20261215/` on server 167.

All times are UTC (UK time in December).

---

## 1. Baseline (verified 15 Dec, about 13:10 UTC)

| Item | Value |
|---|---|
| Process | `autobot-prices` PID **2229529**, started 08:54:37 UTC |
| Code | `/opt/autobot` detached at **`5b5019e`**; no tracked changes |
| `.env` | last written 08:53:06 UTC (MN-1). Relevant switches: `EMERGING_LADDER=on` (since RST-01, 14 Dec 20:09), `EMA_PULLBACK_TP100_LOCK=on`, `TREND_STRATEGIES_INDEPENDENT=on` (C-1), `REGIME_MANAGEMENT=on`, `REGIME_EXHAUSTION=on`, `EMA_PULLBACK_ONE_AT_A_TIME=off` (reversed by decision, ENT-15) |
| Matrix | matches the reconciliation of 15 Dec 08:58 UTC. No change since |
| Other sessions | not touched: STP Bi, P-2/PEC and their scheduled tests |

**Owner decisions in force that this report does not reopen:**
- D-A(i), keep C-1;
- P-1 off;
- P-2 held with PEC;
- P-3 deferred to this investigation;
- P-4, E-3 off;
- DX-04 unchanged;
- one-at-a-time reversed (ENT-15);
- P6-D3, no predictive exhaustion rule.

## 2. Summary

1. **Two of the three named cases are already covered today by approved mechanisms that were not live when they happened.**
   - 18 Nov breakout (+16.1 → −12): the emerging-trend ladder would have stopped it at **+10 at 16:25**.
   - 4 Dec 08:50 EMA pullback (+22.1 → −12): it opened with take profit 100. The TP100 lock (deployed 6 Dec) would have closed it at **+10 at 10:25**.
   - **Correction to `f7889b8`.** RC-5 and P-3 ("P-3 does not save 4 Dec") missed the TP100 lock.
2. **The 14 Dec giveback was an open-profit drawdown, not a realised giveback.**
   - The three trades that stood far below their peak at the 14:00 forensic mark all went on to their take profit: the 08:47 EMA pullback +30, the 08:51 level reversal +20 and the 11:21 EMA pullback +30.
   - The two realised losers never had profit to protect: the 11:45 EMA pullback (best +4.9) and the 12:18 slow grind (best −0.1).
   - Any protection arming at +10 or +15 would have **cut** those winners.
3. **The emerging ladder, live again since 14 Dec, suits the breakout and the level reversal but works against the EMA pullback.**

   | Strategy, opened in "emerging trend" | Trades protected | Winners cut |
   |---|---|---|
   | Breakout and level reversal | 11 | 2 |
   | EMA pullback | 2 | 6 |

   Four of the six EMA pullbacks cut were trend-day winners that reached their take profit (or 27.9 with TP 100): 23 Nov 14:39, 10 Dec 17:26, 14 Dec 11:21 and 14 Dec 14:30.

   **No enabled strategy has ever been laddered live.** The five live ladder actions (25 Nov to 4 Dec) were all on strategies that are now off.
4. **Protection triggered by a change of market state (P-3 (b) and (c)) is exhaustion prediction under another name.**
   - It protects about as many trades as it cuts (P-3(c): 4 protected, 6 cut).
   - It cuts both 14 Dec trend-day winners at the 10:15 consolidation.
   - This is the same result as Research 6.
5. **The giveback-against-cut trade-off is set by the retracement allowance (arm level minus protected level), not by the arm level.**
   - Of the 30 trades that reached +10 and finished at +15 or more, 13 dipped below +5 on the way.
   - Of the 29 that reached +15 and finished at +15 or more, 6 dipped below +10 and 3 below break-even.
   - A 5-pip allowance (the ladder, the 15/10 lock) is inside the normal pullback of a trend winner on this system.
6. **The remaining gap is small:** EMA pullbacks opened in "trend" with the normal take profit of 30.
   - Three cases in 5 weeks: 25 Nov 11:00, 1 Dec 09:16, 1 Dec 15:47.
   - No rule using existing numbers protects them without cutting 11 Nov 07:32 or 14 Dec 08:47 (both +30).
   - **Recommendation:** accept this as a design limitation. Do not add a mechanism.

**Recommended:**
- PR-1: confirm. No change for the named cases.
- PR-2: take the EMA pullback out of the emerging ladder, through the existing per-strategy opt-out. Owner decision.
- PR-3: no state-triggered protection; P-3 (b), (c) and (d) rejected; (a) optional.
- PR-4: correct the matrix.
- PR-5: review the ladder's first live actions.

## 3. Existing protection: what exists, what applies, what is enabled

| Mechanism | Ref | Applies to (enabled strategies) | Numbers | Enabled | Live evidence |
|---|---|---|---|---|---|
| Emerging-trend ladder | MG-07 | every candle strategy whose trade **opened** in "emerging trend": EMA pullback, breakout, level reversal, range trade. Not STP structural (`ladder: False`) or the tick strategies | stop to +5 at +10; stop to +10 at +15 | **on** since 14 Dec 20:09 (off 6–14 Dec, restoration R) | 5 live actions 25 Nov – 4 Dec, all on strategies now off; **none since RST-01** (UNVERIFIED) |
| Slow grind profit lock | MG-01 | slow grind | close when back to +10 after +15 | on | acts (e.g. 15 Dec 00:48: +10.5 after +23.1) |
| EMA TP100 lock | MG-02 | EMA pullback with take profit 100 (big-news day or trend day) | as slow grind | on since 6 Dec | acts (10 Dec) |
| Break-even | MG-05 | Bollinger bounce 5m only (off) | +6 | – | – |
| Trails | MG-04 | hourly bounce, session strategies (all off) | from +12, 3 candles | – | – |
| Fixed take profit | MG-14 | EMA 30 (100 on news/trend days), slow grind 20 (100), level reversal 20, breakout 50 | – | on | – |
| Phase 5/6 structural management (M-2 half close and break-even on arrival, M-3/M-4 close, X-2 break-even on a developing reversal) | MG-08 | **range trade and level reversal only.** Continuation strategies are exempt by C-1 (no premise) | – | on; live since D-MI-1 (15 Dec 08:05); action UNVERIFIED | none |
| Tick exits | MG-10 | LSR (+20 protect to +10, trail 35), Momentum (ratchet) | – | on | acts (15 Dec 12:05, LSR to +10) |
| Closing on a state change | MG-17 | **none, by decision** (Research 6, P6-D3) | – | – | – |

**Matrix inconsistency (PR-4).** Row ST-02 says the EMA pullback has "no trail, break-even or ladder in production". MG-07, and the code (`ladder_applies`, `trade_manager/manager.py:321`), apply the ladder to EMA pullbacks opened in "emerging trend". The code is right, so the row needs correcting.

## 4. The named cases

### 4.1 18 Nov, 15:44 breakout sell

| Item | Value |
|---|---|
| Entry | 13153.7, analyser **emerging trend down**, stop 12, take profit 50 |
| Best | +16.1 (16:20 candle, 5-minute path +16.9) |
| Result | **−12**, stopped at 22:58. The breakout is not closed at 20:30 on Monday to Thursday (MG-11) |
| Protection then | none. The ladder was built on 21 Nov and deployed on 23 Nov |
| Today | the ladder applies (breakout, opened in emerging): stop to +10 after the 16:20 candle, hit by the 16:25 candle (low +9.2). **Result +10** |
| Classification | **Functional gap at the time, closed since by an approved mechanism (MG-07).** The same shape recurred while the restoration R had the ladder off: 9 Dec 19:05 (+19.5 → −12), 10 Dec 07:20 (+20.1 → −12) and 10 Dec 11:25 (+14.1 → −12). Each would be +10, +10 and +5 today. That was a **configuration issue**, resolved by RST-01 |

### 4.2 4 Dec, 08:50 EMA pullback sell

| Item | Value |
|---|---|
| Entry | 12940.8, analyser **trend down, slow grind**, stop 12, **take profit 100** (big-news day) |
| Best | +22.1 at 10:15, 4.7 pips above daily S2 |
| Result | **−12**, stopped at 12:10 |
| Protection then | none. The ladder did not apply (opened in trend), and the TP100 lock was deployed only on 6 Dec |
| Today | the **TP100 lock** applies (EMA pullback with take profit 100): armed by the 09:35 candle (+15.0), closes when back to +10, reached by the 10:25 candle. **Result about +10** |
| State changes | the analyser left "trend" only at 11:35 ("closed back above the 100 EMA"), at the entry price. A state-triggered rule could not have helped |
| Classification | **Functional gap at the time, closed since by an approved mechanism (MG-02).** Not a current gap |

### 4.3 14 Dec, the concurrent trades

The forensic audit (`906d02b`) measured 72.5 pips "given back" at its **14:00 mark** across five open or closed trades. What happened afterwards:

| Trade | Opened in | Best (time) | At the 14:00 mark | Final |
|---|---|---|---|---|
| 08:46 slow grind | trend | +19.9 (11:53) | – | **+20** (take profit 11:55) |
| 08:47 EMA pullback, TP 30 | trend | +19.6 (12:18) | +5.0 | **+30** (take profit 15:26) |
| 08:51 level reversal | trend | +17.2 (12:18) | +2.6 | **+20** (take profit 14:41) |
| 11:21 EMA pullback, TP 30 | **emerging** | +14.4 (12:18) | −0.2 | **+30** (take profit 17:02) |
| 11:45 EMA pullback | trend | +4.9 | – | **−12** |
| 12:18 slow grind | trend | −0.1 | – | **−15** |
| 09:35 LSR buy (against) | trend | +10.6 | −1.2 | −18 (its own exits) |

**Why nothing protected the profit.**
- No rule applied: TP 30, no lock, and the ladder was off that day.
- The 19-pip retracement (12:15 low to 13:50 high) was a healthy trend pullback. It was followed by a 50-pip fall.

**What today's configuration would have done.**
- **The ladder now applies to the 11:21 and 14:30 EMA pullbacks** (both opened in "emerging trend down"). It would have stopped them at +5 (12:20) and +10 (15:00) instead of +30 and +30.
- Every alternative tested that arms at +10 or +15 also cuts the 08:47 or 08:51 winners (section 6).

**Classification:** **Not a defect or a gap.** The realised losers had no profit to protect. The drawdown on the winners was the price of holding a trend through its pullback. The adverse effect is the ladder's, on the EMA pullback (PR-2).

## 5. Census: every bot trade that reached +10 and closed at +2 or worse (9 Nov – 15 Dec)

There are 22 such trades. Their cover under **today's** configuration:

| Cover today | Trades |
|---|---|
| Ladder (opened in emerging) | 16 Nov 08:40 LR, 16 Nov 14:26 EMA, 17 Nov 10:05 LR, 18 Nov 15:44 breakout, 20 Nov 06:07 LR, 23 Nov 06:00 LR, 7 Dec 08:22 LR, 9 Dec 19:05 breakout, 9 Dec 20:15 LR, 10 Dec 07:20 and 11:25 breakouts (plus 17 Nov hourly bounce, now off) |
| TP100 lock | 4 Dec 08:50 EMA |
| Slow grind lock, **not armed** (best below +15) | 1 Dec 09:03 (+14.7 → −15.1), 11 Dec 17:15 (+10.4 → −1.8) |
| Tick exits (protection at +20 not reached) | 14 Dec 09:35 LSR |
| Strategies now off | 20 Nov 13:32 Bollinger bounce 5m, 20 Nov 13:35 session sweep, 7 Dec 13:15 Bollinger bounce 5m |
| **Nothing** (enabled strategy) | **25 Nov 11:00 EMA (+10.4 → −12), 1 Dec 09:16 EMA (+14.9 → −12), 1 Dec 15:47 EMA (+10.4 → +1.8)**: all EMA pullbacks opened in "trend" with TP 30 |

On 1 Dec 09:16 the analyser stayed "trend up" until the stop at 12:08. No state-based rule could have acted.

## 6. Protection against cost (two-sided evidence)

### 6.1 How deep trend winners pull back

These are bot trades from the enabled strategies that reached the arm level. "Winners" are those that finished at +15 or more.

| After first reaching | Winners | Went below +10 | Went below +5 | Went below 0 |
|---|---|---|---|---|
| +10 | 30 | 21 | **13** | 5 |
| +15 | 29 | **6** | 4 | **3** |

So a stop placed 5 pips behind the arm level cuts many trend winners. A stop 15 pips behind cuts few.

### 6.2 Each rule on the enabled strategies' trades (count of named trades; lists in the scripts' output)

| Rule (existing numbers) | Opened in emerging: protected / cut | Opened in trend or other: protected / cut | Winners at take profit cut |
|---|---|---|---|
| Ladder (+5 at +10, +10 at +15), today's rule | 13 / 8 | (not applied) | 23 Nov 14:39, 14 Dec 11:21, 14 Dec 14:30 (EMA, +30 each) |
| Ladder extended to trend-opened (P-3 (d)) | – | 8 / 17 (3 / 4 excluding slow grind and TP100) | 11 Nov 07:32 EMA, 24 Nov 08:55 breakout (+50), 14 Dec 08:47 EMA, 14 Dec 08:51 LR, slow grind +20s |
| Lock 15/10 | 9 / 4 | 5 / 4 | EMA +30s: 23 Nov 14:39, 14 Dec 11:21, 14:30, 08:47, 11 Nov 07:32; 14 Dec 08:51 LR +20 |
| Break-even at +10 | 11 / 5 | 6 / 9 | 14 Dec 11:21, 08:46, 08:47, 08:51; 11 Nov 07:32 |
| Break-even at +15 | **7 / 0** | 3 / 3 | 11 Nov 07:32, 14 Dec 08:47, 14 Dec 08:51 (trend-opened only) |

### 6.3 The ladder by strategy (trades opened in "emerging trend")

| Strategy | Trades | Protected | Cut |
|---|---|---|---|
| Breakout | 19 | 4: 18 Nov 15:44, 9 Dec 19:05, 10 Dec 07:20, 10 Dec 11:25 (all −12 → +5/+10) | 1: 12 Nov 11:30 (best +43.2, finished +21.1 → +5) |
| Level reversal | 23 | 7: 16 Nov 08:40, 17 Nov 10:05, 20 Nov 06:07, 23 Nov 06:00, 24 Nov 15:30, 7 Dec 08:22, 9 Dec 20:15 | 1: 16 Nov 12:37 (+8.3 → +5) |
| **EMA pullback** | 25 | **2**: 16 Nov 14:26 (−12 → +5), 7 Dec 08:02 (+3.8 → +10) | **6**: 23 Nov 14:39 (+30 → +10), 7 Dec 06:20 (+10.6 → +10), 10 Dec 14:00 (+9.5 → +5), 10 Dec 17:26 (+27.9 → +5), **14 Dec 11:21 (+30 → +5)**, **14 Dec 14:30 (+30 → +10)** |
| Range trade | 4 | 0 | 0 |

**Why.**
- The breakout and the level reversal lose when their move fails, and the ladder locks in the first leg.
- The EMA pullback buys a pullback inside a move. Its winners routinely retrace 10–15 pips before reaching TP 30, so the ladder's 5-pip allowance takes them out.
- This was flagged when the ladder was built: the 21 Nov build note records an 18 Nov EMA pullback cut at +4.3 that went on to +92.

### 6.4 P-3: watching on a change of state (trend-opened continuation trades, 59 trades)

"Watching" starts at the first state change that leaves "trend" in the trade's direction, known at that candle's end.

| Option | Protected | Cut | Notes |
|---|---|---|---|
| (b) ladder from the state change | 3 (1 Dec 15:47, 10 Dec 14:56, 11 Dec 17:15) | 5 (incl. **14 Dec 08:46 +20 and 08:47 +30**, cut at the 10:15 consolidation) | 4 Dec 08:50: watching begins at 11:35, at the entry price. Too late |
| (c) break-even if in profit at the change | 4 (17 Nov 16:46, 25 Nov 11:00, 30 Nov 14:56, 11 Dec 17:15) | 6 (incl. 9 Nov 05:25 +20, 11 Nov 10:51 +30, 14 Dec 08:46 +20, 08:47 +30) | same 14 Dec cut |
| (d) the ladder from entry for all continuation trades | see 6.2 | | the most cuts of any option |
| (a) watching only (display and journal) | – | – | no trading effect |

**Conclusion.** A state change is no better than chance as a protection trigger: 3–4 protected against 5–6 cut. This is Research 6's finding (2,894 end calls, chance at matched pullbacks), seen here on actual trades.

Protecting accumulated profit is a function of **how much** profit and **how far back** the price comes. It is not a function of what the analyser now calls the market.

## 7. Root causes

| # | Finding | Classification | Evidence |
|---|---|---|---|
| PR-RC1 | Breakouts and level reversals that opened in emerging gave back +14 to +20 between 6 and 14 Dec | **Configuration issue**: the ladder was switched off by restoration R. **Resolved** by RST-01 (14 Dec) | 9 Dec 19:05, 10 Dec 07:20, 11:25, 9 Dec 20:15 |
| PR-RC2 | 18 Nov breakout, 4 Dec 08:50 EMA | **Functional gap at the time; closed since** by approved MG-07 and MG-02 | section 4 |
| PR-RC3 | The ladder cuts EMA pullback trend winners | **Approved design limitation**: the ladder's 5-pip allowance is inside the EMA pullback's normal retracement. It is now live with the switch on | section 6.3 |
| PR-RC4 | EMA pullbacks opened in trend with TP 30 have no protection | **Functional gap, by design** (TP 30 and stop 12 only). Every rule tested with existing numbers cuts as many trend-day +30s as it saves | 25 Nov 11:00, 1 Dec 09:16, 1 Dec 15:47 vs 11 Nov 07:32, 14 Dec 08:47 |
| PR-RC5 | Slow grind trades between +10 and +15 have no protection | **Approved design** (lock from +15) | 1 Dec 09:03, 11 Dec 17:15 |
| PR-RC6 | Continuation trades get no structural management (M-2 half close and break-even on arrival) | **Approved (C-1; D-A(i) re-confirmed 15 Dec)** | – |
| PR-RC7 | Concurrent same-direction EMA pullbacks multiply a drawdown (14 Dec: three open at 12:18) | **Approved (ENT-15, one-at-a-time reversed)** | forensic audit |
| — | Matrix ST-02 says the EMA pullback has no ladder | **Documentation does not reflect the code** | section 3 |

**No defect was found:** every protection mechanism does what it was approved to do.

## 8. Recommendations

### PR-1: confirm the named cases as covered (no change)
- 18 Nov breakout: the ladder (RST-01).
- 4 Dec EMA pullback: the TP100 lock (MG-02).
- 14 Dec: no change justified; the winners recovered.
- Record the correction to `f7889b8` (RC-5, P-3 notes).

### PR-2: take the EMA pullback out of the emerging-trend ladder (owner decision, recommended)

**Behaviour.**
- The EMA pullback leaves the ladder, whatever state it opened in.
- It keeps its stop, its take profit, and the TP100 lock when its take profit is 100.
- The ladder is unchanged for the breakout, the level reversal and the range trade, and the exemptions for STP structural and the tick strategies stay.

**Machinery.** The existing per-strategy opt-out, `exits={"ladder": False}` in `trade_manager.plan` (as STP structural uses it). No new number.

**Control.** A switch, off if left out (for example `EMERGING_LADDER_EXCLUDES_EMA_PULLBACK`). With the switch off, behaviour is identical to production.

**Evidence.** Section 6.3: on EMA pullbacks the ladder protected 2 trades and cut 6, four of them trend-day winners at or near +30. On breakouts and level reversals it protected 11 and cut 2.

**Decision affected.** The 21 Nov ladder decision and its applicability, restored "with existing applicability" by RST-01. This narrows them for one strategy.

**Cost.** Trades like 16 Nov 14:26 (+22.6 → −12) and 7 Dec 08:02 (+21.4 → +3.8) lose the ladder's protection.

**Alternative PR-2b.** The EMA pullback opened in emerging gets **break-even at +15** instead of the ladder.
- It uses the existing break-even stop-move path and the ladder's own +15 step; the combination is new.
- In this sample it protects 16 Nov 14:26 (to 0) and cuts none.
- One protected case is too few to justify the extra rule, so it is offered, not recommended.

### PR-3: no state-triggered protection; P-3 disposition
- **Reject P-3 (b), (c) and (d)** on section 6.4 and 6.2. They cut trend-day winners at the first consolidation and protect no more than they cut.
- **P-3 (a), watching as information only, is optional.** The dashboard already shows the analyser's state, so it adds no trading value. Recommended **not to build** now.
- Do not extend Phase 5 M-2 to continuation trades: that would reverse part of C-1, contrary to D-A(i).
- **Accept PR-RC4** (EMA pullbacks opened in trend with TP 30) as a design limitation. Revisit only if live trading shows repeated givebacks there after PR-2.

### PR-4: matrix correction (documentation)
- ST-02's note says "no ladder". Correct it to: "the ladder applies when it opened in emerging trend (MG-07)", or "no ladder" if PR-2 is approved and enabled.

### PR-5: verify the ladder live
- The ladder has never acted live on an enabled strategy.
- Review its first live stop moves on a breakout or level reversal: level, timing, the broker's minimum distance, and restoration after a restart.
- Keep MG-07 at O = UNVERIFIED until then.

## 9. Alternatives considered and rejected

| Alternative | Why not |
|---|---|
| Close or protect on the 5-minute consolidation or possible-reversal call (P-3 (b)/(c)) | Chance, as in Research 6; cuts 14 Dec 08:46 and 08:47 at 10:15. The owner excludes automatic closes |
| The ladder for all continuation trades (P-3 (d)) | 17 winners cut against 8 protected, including the 24 Nov breakout +50 |
| Break-even at +10 for everything | 14 cut against 17 protected; cuts all four 14 Dec winners |
| Extend the 15/10 lock to every EMA pullback | Cuts the 23 Nov and 14 Dec +30s |
| Trails (5–10 pips, 3 candles, 8 EMA) | Already shown on 21 Nov to cut the runners (emerging-exit research). Not repeated |
| Reconnect Phase 5/6 management to continuation trades | Reverses C-1 in part (D-A(i) decided). On 4 and 14 Dec the regime gave no event before the price came back |
| Re-enable one-at-a-time (ENT-15) | Reversed by decision; this report has no new evidence on it beyond the forensic audit's |

## 10. Risks and adverse consequences

- **PR-2:** EMA pullbacks that fail after +10–20 lose the ladder's +5/+10. Expected to be rarer than the trend winners kept, but the sample is small: 25 EMA trades opened in emerging, 5 weeks, several builds. **UNVERIFIED** until live.
- **PR-3 (no new mechanism):** the PR-RC4 givebacks continue, about one every 1–2 weeks in this sample.
- **The data has limits:**
  - 5-minute candles cannot order prices inside a candle; the walk is conservative (a same-candle arm and hit is not counted).
  - The broker's minimum stop distance is not modelled.
  - Earlier trades ran under other builds, so their entries would not all recur.
- **Live trading is the judge.** None of these counts is a forecast.

## 11. Functional acceptance criteria (PR-2, if approved and built)

| Ref | Criterion |
|---|---|
| PR2-1 | With the switch off, the trade manager's decisions are identical to production, using the existing ladder tests plus a parity check on the named trades below |
| PR2-2 | With the switch on, an EMA pullback opened in "emerging trend" gets no ladder stop move. Its stop, take profit and TP100 lock are unchanged |
| PR2-3 | With the switch on, the breakout, level reversal and range trade opened in emerging are laddered exactly as today: 18 Nov 15:44 breakout to +10 after the 16:20 candle; 9 Dec 19:05 breakout to +10; 9 Dec 20:15 LR to +5 |
| PR2-4 | STP structural, LSR and Momentum: unchanged (no ladder) |
| PR2-5 | After a restart, the opt-out is restored from the trade's strategy (no ladder move appears after a restore) |
| PR2-6 | Named EMA trades, run through the manager on their recorded paths: 14 Dec 11:21 and 14:30 reach their take profit with no ladder move. 4 Dec 08:50 (TP 100) is still closed by the TP100 lock at +10 |
| PR2-7 | The full suite passes, scheduled after the P-2/PEC overnight work, not in competition with it |
| LIVE | The first live EMA pullback opened in emerging shows no ladder move, and the first live breakout or LR in emerging shows one (PR-5) |

## 12. Testing required and scheduling

- **None during trading hours.** Everything above was read-only and took seconds.
- **If PR-2 is approved:**
  - unit tests in `tests/` for `plan()` and the ladder;
  - a targeted manager-path check on the named trades (minutes).
  - The full suite (more than 10 minutes) goes **after** the P-2/PEC overnight work and IDEA-1 (which starts after 20:35 UTC). Check `pgrep -af pytest` first, so two suites do not run at once.
- No historical profitability replay is proposed.

## 13. Owner decisions required

1. **PR-1:** accept that the 18 Nov and 4 Dec cases are covered by MG-07 and MG-02, and record the correction to `f7889b8`.
2. **PR-2:** take the EMA pullback out of the emerging ladder (recommended), or **PR-2b** (break-even at +15 for EMA pullbacks opened in emerging), or keep RST-01's applicability as it is.
3. **P-3:** reject (b), (c) and (d). Build (a) or not (recommended: not now).
4. **PR-RC4:** accept the EMA-in-trend TP 30 gap as a design limitation.
5. **PR-4:** approve the matrix correction of ST-02.

**Nothing has been implemented.** Production remains `5b5019e` (PID 2229529).
