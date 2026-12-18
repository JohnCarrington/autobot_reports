# R5: Trade management, 18 December 2026 (read-only investigation)

**Question (owner, 18 Dec):** why did Momentum and LSR hold positions for several hours after their original movements had ended? Does STP's existing trade management use its structural levels appropriately?

**Scope:** read-only.
- No replay, no totals for any alternative rule, no code or configuration change.
- The build queue was untouched.

**Sources:**
- code at `efc7754`: `strategies/tick/lsr.py`, `strategies/tick/momentum.py`, `trading/tick_strategies.py`, `strategies/stp_structural/strategy.py` (`trade_exits`, `structural_break`), `trade_manager/manager.py`;
- `config/settings.toml` (sections `[lsr]` and `[momentum]`);
- approved decisions: `lsr_momentum_integration_review_20261211.md` (D-10, D-16, D-17, D-19), `lsr_momentum_readiness_20261213.md`, and `stp_structural_exit_corrections_design_20261209.md` (D-1 to D-8), with exact destination STP D6 (14 Dec);
- the research per-trade file `recovered_50.csv` (the approved reference: LSR 148 trades, Momentum 135);
- today's tick log, trade records, STP plans and decision records.

Trade numbers follow `day_investigation_20261218.md`.

## 1. The exit rules as built and as approved

| Strategy | Exits (all checked on every tick, by the bot; the broker's stop is a backstop) | Approved by |
|---|---|---|
| Momentum | **Ratchet trail:** closed once price is 30 pips back from the best price since entry. Tightens to 10 pips only while the profit is at least +20; it does not latch. No initial stop, no take profit. Own close at 18:00 UK | research `ratchet_30_10_20`; owner 11 Dec (D-10, D-16) |
| LSR | **Initial stop** at −18. **Protection** once +20: stop locked at +10. **Trail** 35 pips from the best price. Own close at 19:55 GMT. No take profit | research v1_fix, I profile; owner 11 Dec |
| Both | **Independent of market intelligence** (D-17: no analyser, regime or premise management). **Excluded from level-rejection closes** (D-19, `NO_LEVEL_CLOSE`: "researched") | owner 11 Dec |
| STP structural | Plan frozen at entry. Stop = zone break + buffer. **Break-even** at the intermediate when it lies ahead of the fill *and before* the primary; otherwise together with the half close. **Half close** at the primary when an extended destination exists, rest to the extended (D-5, D-6). Closed on an hourly close beyond the zone break, a 4-hour close beyond the structure break, or the DeMark risk level (R3-4). Spread-aware targets (D-1, D-2). Single-target protection (D-3, D-4) **only when the plan has no extended destination**. Break-even stepping (D-7). Destinations count **only on an exact touch** (D6, 14 Dec). The emerging ladder and regime management do not apply | owner 7–17 Dec |

So nothing in either tick strategy refers to time (other than the end-of-day close), to structure, or to the market's state. STP's management refers only to the levels frozen in its own plan at entry.

## 2. The named trades, tick by tick

**Profit measure:** on the closing side of the quote (a buy on the bid, a sell on the ask). "Move ended" is defined from the data: the extreme of the move the trade entered on, after which price did not make a new extreme before the exit.

### Momentum #5: SELL 07:40:59 at 12787.7, closed 13:13:41 at −16.3 (332 minutes)

**The move it entered on:**
- the retail-sales drop from 12817.7 (06:45);
- it signalled 30 pips below the 60-minute high;
- the drop ended at the **low 12773.5 at 09:02:50**, where the best was +12.7.

**What the exits saw from then on:**
- the trail sat at the best price + 30, which is 12803.5 on the ask;
- tightening needed +20, which was never reached;
- price then ranged **12773.5–12803.2 for four hours**, a 30-pip range, exactly the width of the trail;
- so only a break of the range top could close it. That came at 13:13 (ask 12803.8), 4 h 11 min after the move ended.

**Information available at 09:02, not used:**
- the regime was RANGING, with the range top Major 12792.0–12803.2 tested and rejected;
- STP had just published BUY 201 at 12767.6–12778.7 (the daily pivot) at 09:00, and opened it at 09:01;
- the sell's best price lay inside that STP BUY zone.

### LSR #9: SELL 08:35:37 at 12785.8, closed 13:13:41 at −18.0 (278 minutes)

**The move:**
- a 15-pip window with the swing high at 12793;
- the swing ended at the same **09:02:50 low**, with a best of +10.8.

**What the exits saw from then on:**
- protection needs +20, which was never reached;
- the stop sat at 12803.8, 18 pips away;
- inside a 30-pip range, both thresholds lay outside the range, so neither could fire until the range broke;
- closed by the broker stop at 13:13:41, 4 h 11 min after the move ended. In the same second LSR's own exit sent a close, which the broker refused.

**The same refused close has happened five times since 14 Dec:**
- 14 Dec 09:35;
- 15 Dec 07:38;
- 15 Dec 12:57;
- 17 Dec 07:10;
- 18 Dec 08:35.

The broker stop and the bot's tick exit sit at the same level and fire together. The recorded close is correct each time, and nothing was lost. This is a noise point, not a defect.

### LSR #14: SELL 13:29:47 at 12800.4 (open, +16.5 at 16:55)

- Best **+35.1 at 15:44:19**, at the New York low 12763.9. That point sits inside STP BUY zone 205 (12765.1–12776.2, the daily pivot), where STP bought at 15:36.
- The stop was locked at +10 at 14:35.
- The 35-pip trail can now give back 25 of the 35 pips. It has given back 18.6 so far.

### Momentum #16: SELL 14:35:33 at 12779.1 (open, −4.8)

- Entered 30.1 pips below the 60-minute high: 30 pips into the 13:40–15:45 move, by construction.
- Best **+13.8 at the same 15:44 low**, again below the +20 tightening.
- It now sits in the rebound with the trail at 12796.6.
- Unless price falls 20 pips more, the only remaining exits are its 18:00 UK close or a 30-pip move against its best.

### STP

The frozen plans are from the trade records.

| # | Plan (zone; intermediate / primary / extended) | Path | What management did | Structural levels reached and not used |
|---|---|---|---|---|
| 3 SELL 197 | 12810.5–12817.2; **12800.6 / 12800.6** / 12750 | half at 12802 (07:22); best **+35.7 at 09:02** | intermediate = primary, so break-even came with the half (D-6). The rest's only targets were 12750 or break-even. Closed at break-even at 13:46 after 4 h 43 min | at 09:02 the rest was inside STP's own **BUY 201 zone**, published 09:00 and traded 09:01, at the daily pivot and the regime's range bottom. Nothing in management sees a later opposite STP zone |
| 10 BUY 201 | 12767.6–12778.7; 12792.0 / 12810.5 / 12849 | break-even at the intermediate (+13.2, 09:54); best **+17.7 at 10:00:25**; back to break-even at 10:14 | correct by D-5/D-6 | the best was inside the **SELL 199/202 zone** 12792.0–12803.2 (weekly S2, the regime's range top, rejected four times). No step between the intermediate and the 31-pip primary |
| 12 BUY 203 | 12792.0–12803.2; **12810.5 / 12810.5** / 12849 | best **+16.9 at 13:46** (bid 12809.2); stopped at −7.9 at 14:31 | intermediate = primary, so both break-even and half needed 18.2 pips on an exact touch (D6). **1.3 pips short.** Single-target protection (D-3/D-4) does not apply, because the plan has an extended destination | the regime layer declared the journey **ARRIVED** at 12810.5 at 13:40 (its 3-pip rule) while STP's exact rule said not reached. The plan's own zone top 12803.2 was passed at 13:05 and 13:40 with no step |
| 15 SELL 202 | 12792.2–12803.2; 12789.6 / 12776.2 / 12750 | break-even 14:10; half 14:38 (+25.8); best **+37.9 at 15:44** | correct | at 15:44 the rest was inside STP's **BUY 205 zone** (published 15:00, traded 15:36). Now +19.3, protected only at break-even |
| 19 BUY 205 | 12765.1–12776.2; 12789.6 / 12809.2 / 12849 | best +19.7 at 16:38, 3.4 short of the intermediate | correct so far | the **SELL 206 zone** 12792.2–12803.2 (published 16:00) lies just above the intermediate |

## 3. Matches the approved research, or diverges?

**Holding time is as researched. It is not a defect.**

| | Research reference (approved) | Live since 14 Dec |
|---|---|---|
| LSR | 148 trades: median **146 min**; 59 held ≥ 3 h, 42 held ≥ 4.5 h; 17 *losers* held ≥ 3 h (9 of them to the initial stop) | 11 trades, median 166 min; today's 278 min is in the research range |
| Momentum | 135 trades: median **106 min**; 36 held ≥ 3 h, 14 held ≥ 4.5 h; 15 losers held ≥ 3 h; 57 of 69 losers never reached +20 | 7 trades, median 74 min; today's 332 min is the longest live, within the research tail |

- The integration review already recorded that LSR's reference result **depends on its end-of-day exit**: the 35 trades closed at 19:55 made more than the whole total (F-4). The long hold is part of what was approved.
- The integration review also recorded that LSR's SELL side lost outside the development days (F-4).
- Both exits were implemented as approved: parity 148/148 and 135/135, `lsr_momentum_readiness_20261213.md`.

**Why they held:** the exits are fixed pip distances (−18 / +20 / 35; 30 / +20 / 10), with no time, structure or state input, by D-17 and D-19. On a day whose range after the move (30 pips) was narrower than the distance to every exit, nothing can fire until the range breaks. That is a property of the design on range days. It is not a malfunction.

**STP's management also behaved exactly as approved:**
- D-5, D-6, D6, D-1, D-2 and D-7 all acted as written;
- every stop, half and break-even matched the frozen plan.

## 4. Does STP's management use its structural levels appropriately?

**It uses only the four levels frozen in the plan at entry:** zone break, intermediate, primary, extended. Today shows three gaps.

1. **Later opposite STP zones are invisible to open trades.**
   - Three times today an open STP position reached the zone where STP itself had published, and traded, the opposite direction: #3 at 09:02, #10 at 10:00, #15 at 15:44.
   - The open trade kept running to its far target (12750 or 12849) with only break-even protection.
   - This is the management side of R4's same-zone question.
2. **"Intermediate = primary" leaves no step.**
   - On #3 and #12 the plan has one level before the far extended destination.
   - Break-even is then postponed until the half close (18.2 pips on #12).
   - D-3/D-4 single-target protection covers only plans *without* an extended destination, so this case falls between the two approved rules.
   - The zone's own far edge (12803.2 on #12), a frozen structural level, is not used as a step.
3. **Arrival is defined two ways in the system.**
   - STP: an exact touch (D6, approved 14 Dec, because the 3-pip touch inflated completions, HT-09).
   - The Market Context journey: within 3 pips.
   - On #12 one component said "arrived" while the other management said "not reached". This is an R3 coherence point, not an R5 defect.

**What works:** zone-break stops, break-even at a real intermediate (#10, #15), and the half close at the primary (#3, #15).

## 5. Design options for approval

Every option below uses structures the bot already computes. None adds an entry filter or a new number.

**Tick strategies (Momentum, LSR):**

| Option | What it does | Today, qualitatively | Decisions touched |
|---|---|---|---|
| T0 | Keep as researched | #5 and #9 hold through the range, as today | none |
| T1 | **Structural protection:** when an open tick trade reaches a level the Market Context already holds, apply the strategy's *existing* protection step (LSR's lock, Momentum's tight trail) instead of waiting for +20. Levels: the regime's range edge, a journey destination, or an opposite live STP zone | #5 and #9 at 09:02 (inside BUY 201 / range bottom) are protected near their bests of +12.7 / +10.8 and close in the range. #14 and #16 at 15:44 (inside BUY 205) lock more of +35.1 / +13.8 | reopens **D-17 and D-19** (independence; no level close). The research never tested it |
| T2 | **Thesis-ended exit:** close a tick trade when the regime transition it entered on is replaced (for example REVERSAL RISK → RANGING at 07:55) | #5 closes near entry at 07:55–08:05. Would also cut the long holds that made LSR's reference result | reopens D-17. Conflicts with F-4 (the end-of-day holds carry the research) |

**STP:**

| Option | What it does | Today | Decisions touched |
|---|---|---|---|
| S1 | **Opposite STP zone as a management step:** when an open STP trade reaches a zone STP published *after* entry in the opposite direction, move the stop to the last passed plan level, or take the half if it is not yet done | #3's rest is protected at 09:02 (+35.7 available). #10 is half-closed at 10:00 instead of stopped at break-even. #15's rest is protected at 15:44 | extends D-5/D-6; interacts with R4 |
| S2 | **Zone far edge as a step when intermediate = primary:** use the plan's own far zone edge as the break-even point | #12 moves to break-even at 12803.2 (+10.9, reached at 13:05) and closes flat instead of −7.9. #3 is unchanged (break-even already with the half) | extends D-6 within D-3/D-4's intent |
| S3 | Reuse the 3-pip arrival for management steps only | #12 half-closes and moves to break-even at 12808.3–12809.2 | **reopens D6**. Not recommended: the reason D6 was approved still stands |

## 6. Recommendation and open questions

1. **Tick strategies:** the multi-hour holds are the approved research behaving as designed, not a defect. The live durations are inside the research distribution.
   - No change is recommended until R3 has settled which component's structure a tick strategy may consult.
   - T1 is the option to bring back, because it uses existing levels and existing protection steps. It needs the owner to reopen D-17/D-19, and the research never tested it.
   - T2 is not recommended: it removes the holds the reference result depends on (F-4).
2. **STP:** recommend **S2**, then **S1** after R4's decision on same-zone opposite recommendations.
   - Both use only STP's own levels and close the two gaps seen today.
   - Keep D6 (exact touch): **S3 not recommended**.
3. **Open questions for the owner:**
   - (a) May tick strategies consult Market Context or STP levels for *protection* (not entry), reopening D-19?
   - (b) Should the arrival definition be unified (R3), or should the two definitions stay deliberately different?
   - (c) With S1, should the rest's stop go to the last passed plan level, or should the half be taken? This decides how much of +35.7 / +37.9 style moves is kept, against the reach to the extended destination.

**Limits:**
- No rule was run.
- "Today, qualitatively" follows the recorded tick paths, not replay results.
- Positions #14, #15, #16 and #19 are still open.
