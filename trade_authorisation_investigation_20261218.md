# Why AutoBot authorised the losing trades of 18 December 2026

**Scope:** read-only, to 11:56 UTC.

**Not done:** no replay of profitability, no optimisation, no code or configuration change, no deployment. The approved build queue was not touched.

**Sources:**
- the broker's own records (a read-only records check run inside the price service at 11:56 UTC; copy in `~/research/trade_authorisation_20261218/`);
- the bot's trade, decision, Market Context, analyser and planner records;
- the production code at efc7754 and the production switches (read through the loader);
- the stored candles and ticks;
- the news calendar.

**The analyser was reconstructed read-only from the stored candles:** the production state machine stepped over the week (`analyser_trace.py`). It reproduces every live state change of the day exactly.

## 0. Broker reconciliation
- The broker's nine closed deals today total **−£676.50**, deal for deal the same as the bot's records.
- Its four open positions match the bot's four open trades:
  - STP SELL rest, £5;
  - Momentum SELL;
  - LSR SELL;
  - STP BUY 10:43.

| Opened | Strategy | Broker open → close | £ |
|---|---|---|---|
| 06:10:05 | Breakout BUY | 12809.6 → 12797.6 (its stop) | −120.00 |
| 06:10:07 | Level reversal BUY | 12809.5 → 12799.6 | −99.00 |
| 07:05:13 | STP BUY (198) | 12814.5 → 12797.7 (its stop) | −168.00 |
| 08:03:37 | Level reversal SELL | 12780.2 → 12796.0 | −158.00 |
| 08:21:18 | Slow grind SELL | 12782.5 → 12797.5 (its stop) | −150.00 |
| 09:40:05 | Range trade SELL | 12787.2 → 12796.1 | −89.00 |
| (winners and flat) | STP SELL half +43.50; range trade SELL +64.00; STP BUY 0.00 | | +107.50 |

Every fill was within 0.6 pips of its trigger, and every stop was a genuine price touch. **Execution did not contribute to any loss.**

## 1. Level reversal

### 1a. The 06:10 BUY (−£99): its own record said its destination had already been reached

**Timeline:**
- pierce 05:55 (low 12800.9, within 0.9 of round number 12800: a "near" touch counts as a pierce);
- reversal 06:00;
- confirmation 06:05 (closed 12807.0);
- trigger 12807.5, reached on the tick at 06:10:03, 3 seconds after the confirmation candle closed.

Pierce to entry took 15 minutes.

**Why it was authorised:**
1. **The strategy itself (design 3.6)** checks only the level type, the pierce allowance and the trigger. It has no rule about room to the next level.
2. **Market regime admission:** the regime was AT BARRIER up (the up journey arrived at Major 12810.5–12817.2 at 06:05). Approved design A-3 (phase4_strategy_admission_design_20261208.md, P4-D3) says: *"Rejection strategies with the journey follow the existing checks."* The code does exactly that (`analyser/regime.py:393`). The record reads: "regime AT BARRIER up: a rejection strategy with the journey (the existing checks decide)".
3. **"Already arrived at entry"** is the trade's *premise* (`arrived_before_entry`, `analyser/regime.py:518`). The premise is used only by Phase 5 trade management, never by admission. Management did use it: the 07:25 "rejected at Major 12810.5–12817.2" exit closed the trade 4.9 pips better than its stop.
4. **The fill was 1.0 pip under the Major zone.** The ask was 12809.5 against a zone bottom of 12810.5. The 20-pip take profit (12829.5) lay beyond the zone's top (12817.2).

**Safeguards that would have refused it, and why they didn't act:**

| Safeguard | Would have refused? | Why it did not act |
|---|---|---|
| STP alignment C2 (stp/alignment.py: no entry into a live opposing STP zone) | **Yes**: three STP SELL zones were live. 197 (12810.5–12817.2, published 06:00:07) and 193/195 (12792.2–12800.6, not yet broken). The entry 12807.5 was at C2's touch line, 12810.5 − 3 | runs only while STP_AUTHORISES_ENTRIES is on (`trading/engine.py:528`). Off by the owner's decisions of 27 Nov and 8 Dec ("STP authority and C2 stay off") |
| ENTRY_NEAR_EMA8 (entry filter rule 2, 5 pips) | **Yes**: 6.0 pips above the 8 EMA (12801.5) | off since 21 Nov (owner) |
| Regime admission A-3 | No | by design it passes rejection trades *with* the journey |
| Big-news close / no-new-trades window | No | see 5f: UK retail sales is "medium" in the owner's news table |

**Verdict:** it matches the approved design. The gap is in design A-3: the regime knew the journey had arrived, and the premise recorded that there was no room, but that fact never reaches admission.

### 1b. The 08:03 SELL (−£158): entered far below the level it reacted to

**Timeline (setup #1806):**
- pierce 07:30 (high 12803.2, 3.2 past round number 12800; allowance 5);
- reversal 07:35 (body 5.3× the pierce candle);
- confirmation 07:40, known at its close at 07:45:00 (close 12780.7, trigger at its low 12780.3);
- trigger reached at **08:03:36**.

| Stage | Time | Minutes after pierce | Minutes after confirmation |
|---|---|---|---|
| Pierce | 07:30 | 0 | – |
| Reversal | 07:35 | 5 | – |
| Confirmation closes | 07:45:00 | 15 | 0 |
| Entry | 08:03:36 | 33.6 | 18.6 |

**Distance:**
- the entry 12780.3 was 19.7 pips below the level (12800) and 22.9 below the pierce extreme;
- stop 12809.2 (28.9 pips) against a take profit of 20 pips.

**Why it entered so far below:**
1. **The entry rule** (design 3.6 rule 3 / rejection design 3.3 step 4) is "below the confirmation candle's low". Here the reversal and confirmation candles were the post-news impulse itself (12796.7 → 12780.3), so the trigger sat 20 pips from the level by construction.
2. **The trigger never expires.** The rejection watcher has a 3-candle limit for the reversal and another for the confirmation. The bounce trigger has none (`rejection/watch.py`: only the *range* version expires, lines 354–360). It is cancelled only if price goes above the reversal high (12796.7). It waited 18.6 minutes.
3. **The regime's band changed when the regime changed:**
   - At 07:40 a level reversal SELL at **12787.8** was **refused**: "regime REVERSAL RISK up: the entry 12787.8 is past the band at the top … at or below the inner zone Major 12792.2–12800.6: chasing after the rejection".
   - At 07:55 the hourly layer turned RANGING, and the regime became RANGING 12711.6–12803.2.
   - The same structure then became the range's **edge** zone (Major 12792.0–12803.2), and the band ran down to the next inner zone (Moderate 12767.6–12776.2).
   - At 08:03 an entry at **12780.3**, 7.5 pips *lower* than the one refused, was admitted: "the band ends at the inner zone … an entry above 12776.2".
   - Nothing in price changed in between. Only the regime label did, which moved the chase limit 24 pips (12800.6 → 12776.2) in 15 minutes.

**Safeguards:**

| Safeguard | Would have refused? | Why not |
|---|---|---|
| Regime A-2 band (RANGING) | No | entry 4.1 pips inside the band (above 12776.2) |
| ENTRY_NEAR_EMA8 | **Yes**: 10.9 pips below the 8 EMA (12791.2) | off since 21 Nov (owner) |
| Big-news window | No | ended 07:30 had it applied; retail sales is "medium" anyway |

**Verdict:** it matches the approved designs (3.3/3.6 and A-2). There are two **limitations**:
- the bounce trigger has no expiry;
- the admission band jumps when the regime changes from REVERSAL RISK to RANGING on the same structure.

**Poor signal timing** is the accurate description of this trade.

## 2. Breakout: the 06:10 BUY (−£120)

**Why it was authorised (design 3.5, every rule met):**
- **Rule 1:** the analyser moved into an emerging trend at 06:05 because the close 12807.0 broke above the upper band 12806.0 "out of the consolidation".
  - That consolidation was **one candle long**. The 05:40 emerging trend was cancelled at 06:00 by 2 closes back inside the bands, and the next candle broke out again.
  - So the "breakout" was a re-acceleration of a rally already 15 pips old. Design 3.5 sets no minimum consolidation length.
- **Rule 2:** the next candle opened past the breakout candle's high (12807.5), at 12808.1.
- **Rule 4:** above the day's 00:00 UK open 12791.5.

**Was the resistance known to AutoBot?** Yes, in four places, all before 06:10:
1. **The Market Context barriers layer:**
   - 05:55: "above: Major 12810.5–12817.2 (historical daily swing high 12810.5), 8.7 pips";
   - 06:10: "1.3 pips".
2. **The journey:** its destination was that zone, and it ARRIVED at 06:05. The regime was **AT BARRIER up** from 06:05.
3. **STP:** SELL 197 was published at 06:00:07 on that zone (and activated at 06:10); SELLs 193/195 were live on 12792.2–12800.6 below. STP's direction was BEARISH, CORRECTION_ACTIVE all day.
4. **Not** in the strategies' own level set (`levels.current`):
   - the historical daily swing high is not one of its level types;
   - its nearest level above was R1 12823.5 (plus turning lows 12812/12813.6).

**Did the strategy consider the distance to resistance?** No. Design 3.5 reads no level. Two controls that do consider resistance existed but did not apply:

| Control | Would have refused? | Why it did not act |
|---|---|---|
| Regime admission A-3 ("continuation in the journey's direction is refused" at AT BARRIER) | **Yes** | TREND_STRATEGIES_INDEPENDENT (owner, 9 Dec, P-TREND-IND / C-1) exempts the breakout, the slow grind and the EMA pullback. The record: "market regime at entry: not applied …". When C-1 was proposed on 9 Dec, the risk was reported: two 8 Dec trades it would admit went straight to −12 |
| STP alignment C2 | **Yes**: at C2's touch line of SELL zone 197, and past SELL zones 193/195 | off with STP_AUTHORISES_ENTRIES (owner) |
| ROOM_TO_LEVEL (approved 19 Nov, built, never merged) | **No**: it reads only the pivot, R1–R3 and S1–S3. R1 was 15.4 pips ahead, beyond the stop distance, and the swing high is not one of its levels | not deployed; would not have acted |
| ENTRY_NEAR_EMA8 | No: the breakout is exempt | – |

**Consistent with the original specification?** Yes, fully. The breakout has never been specified to look at resistance. The approved machinery that does (A-3) was switched off for it by the 9 Dec exemption.

## 3. Slow grind and the Market Analyser

### Why the post-news fall was called a down trend (08:00)
The trend proof passed on the 08:00 candle. The reason given was: "a bounce failed under the 21 EMA and middle band, then a new low 12778.7 on the lower band 12778.5; EMAs 7/13/21 stacked down for 6 candles, close 12783.1 below them and the 100 EMA 12795.1; band sloping −3.0 pips/candle".

Every element came from **one news-driven leg** (07:15–07:40, 37 pips) plus a single 10-pip bounce (07:45–07:55, high 12791). The bands were 45 pips wide and sloping steeply because of that leg. The proof has no notion of an impulse versus a trend, so it was met as written.

### What maintained it to 10:50 (per-candle reconstruction)
| Period | Consolidation reading | Ranging reading | What kept the trend |
|---|---|---|---|
| 08:00–09:25 | fails | fails | Bollinger bands still 45 → 9 pips wide from the news leg; "both bands reached" and "EMAs weaving" false. Neither reading *could* pass until the 20-candle bands lost the impulse |
| 09:00 | – | – | a 5.2-pip lower low (12773.5) counted as a **new extreme**. It reset the 24-candle fade (to 11:00) and moved the "last pullback" to 12793 |
| **09:30–09:45** | **passes, 4 candles in a row** | fails | **ST-2 (ANALYSER_SLOW_TREND, owner 9 Dec):** "the consolidation and the ranging readings do not end it while its last pullback holds". Closes stayed at or below 12793 |
| **09:50** | fails | **passes** | ST-2 again |
| 09:55 | – | – | one close above the 100 EMA (12794.5 vs 12791.8); the next close went back below, so no 2-candle persistence |
| 10:40 | – | passes | ST-2 again |
| 10:45, 10:50 | – | – | 2 closes above the 100 EMA → consolidation at 10:50 |

**How the trend could end:**
- 2 closes beyond the 100 EMA;
- the consolidation or ranging reading for 2 candles (unless ST-2 holds);
- 24 candles without a new low;
- (a possible reversal is excluded for a trend, as designed).

**Were the exit conditions met but not acted on?** Yes: the consolidation reading passed from 09:30 and the ranging reading at 09:50 and 10:40. Approved rule ST-2 overrode them, working exactly as designed. Without ST-2 the trend would have ended at 09:35. That is after the slow grind entry, so it does not explain that loss.

### Did the slow grind assess price independently?
No. Its own rules (design 3.1) are a pause of 2 or more candles below the 21 EMA, then a break of the pause's low; there is no trend test. Admission is the analyser's state table ("trend only"). The regime's RANGING call (from 07:55) did not apply because of the 9 Dec exemption.

- **Under approved A-1 the regime would have refused it:** "moves within the range are not a trend (continuation waits for a confirmed breakout)".
- **The entry:** pause 08:05–08:15 (low 12782.5), break at 08:21:17.
- **The exit:** stopped at 10:00:24 at the ask of 12797.5. That was the top of a 20-pip spike (09:50–10:00, alongside a medium EU release at 10:00), a genuine touch with a normal 1.5-pip spread.

## 4. Admission, structural awareness and conflicts

### Who authorised each losing trade
| Trade | Strategy's own rule | 5-minute state table | Regime (Phase 4) | Direction rule | Entry filters | Safety rules (1–12) | Read STP? | Read support/resistance? | Read room to destination? | Read opposing positions? |
|---|---|---|---|---|---|---|---|---|---|---|
| 06:10 Breakout BUY | yes | emerging up ✔ | **exempt** (P-TREND-IND) | exempt | rule 2 exempt | ✔ | no | no | no | rule 12: none open |
| 06:10 Level reversal BUY | yes (round 12800) | emerging up ✔ | AT BARRIER: **passed through** (A-3) | n/a | rule 3 ✔; rule 2 off | ✔ | no (C2 off) | only its own level | no (premise only) | none open |
| 07:05 STP BUY 198 | STP zone entry | not governed | independent | – | – | ✔ (STP outside rule 12) | is STP | its zone | its primary 12849 | STP is outside rule 12 by design (D-10) |
| 08:03 Level reversal SELL | yes (round 12800) | emerging down ✔ | RANGING: inside the A-2 band | n/a | rule 3 ✔; rule 2 off | ✔ | no | only its own level | no | no buys open |
| 08:21 Slow grind SELL | yes | trend down ✔ | **exempt** | exempt | ✔ | ✔ | no | no | no | no buys open |
| 09:40 Range trade SELL | yes (edge test 3) | timing only (RT-1) | RANGING: rejected at the top ✔ | n/a | ✔ | ✔ | no | the range edge | no | STP BUY open, outside rule 12 by design |

The safeguards that *did* act today worked:
- 2 LSR entries were refused by rule 12;
- 4 second entries were refused by the one-per-strategy rule;
- 9 night entries were refused by trading hours;
- the 07:40 level reversal SELL was refused by the regime band.

### Conflicting assessments at each entry
| Time | 5-minute analyser | Market regime | Hourly layer | STP | Trade |
|---|---|---|---|---|---|
| 06:10 | emerging trend **up** | **AT BARRIER up** (no continuation) | established up | **BEARISH**; SELL zones 197 and 193/195 live | 2 BUYs into the resistance |
| 07:05 | consolidation | AT BARRIER up (REVERSAL RISK from 07:20) | established up | **SELL 197 and BUY 198 on the same zone 12804.9–12815.4, published together** | STP BUY |
| 08:03–08:21 | trend **down** | **RANGING** | ranging | BEARISH; SELL 199 at the range top | sells |
| 09:40 | trend down | RANGING | ranging | BUY 201 at the range bottom, open | range SELL |
| 10:00 | trend **down** | **TREND up** | established **up** | BEARISH; at 10:00:10 SELL 202 **and** BUY 203 on the same zone | sells closed, slow grind stopped |

Between 08:00 and 10:50 three components gave three readings of the same market:
- the 5-minute analyser said down trend;
- the regime said range, then up trend;
- STP said bearish correction, publishing both directions.

Because of the 9 Dec exemption, each trend-continuation strategy reads only the 5-minute state.

### Operating as designed?
Yes, every component did what its approved design says. **No code defect caused any of today's losses.**

Section 5 names two pre-existing defects: the hourly swings include rollover-spread prices (5e), and a stale STP planner reference was used (5g, note only).

## 5. Root causes and recommendations

Each item below states what happened, the evidence, what the approved design says, whether it is a defect or a design limitation, a targeted correction, and whether a pending approved change covers it.

### 5a. Continuation trades exempt from the regime that would refuse them (breakout −£120, slow grind −£150)

**What happened:**
- The breakout BUY at 06:10 was trading into AT BARRIER.
- The slow grind SELL at 08:21 was trading inside a RANGING regime.

**Evidence:**
- `strategies/common.py:149–156`: `trend_independent` returns before admission;
- both records say "not applied: … TREND_STRATEGIES_INDEPENDENT".

**What the design says:** A-1 and A-3 refuse both. P-TREND-IND (9 Dec) deliberately removed them for these strategies.

**Classification:** not a defect. It is the approved exemption working, with its known cost.

**Targeted correction (owner decision):** narrow the exemption rather than add anything new, by keeping the exemption for TREND, EMERGING and CORRECTION but restoring the existing A-1 (RANGING) and A-3 (AT BARRIER / REVERSAL RISK) refusals for continuation strategies.

C-1 was introduced because the *5-minute proof* starved the slow grind, not because of A-1 or A-3. Whether a narrower exemption still gives the slow grind the trades C-1 was meant to protect needs live observation, not a replay.

**Pending changes:** none cover this.

### 5b. A rejection trade "with the journey" into an arrived destination (level reversal BUY −£99)

**What happened:** the trade entered 1 pip under the Major destination the journey had already reached, with its target beyond it.

**Evidence:**
- `analyser/regime.py:389–393`: the A-3 with-journey branch passes it through;
- the premise flag `arrived_before_entry` is computed at entry but read only by management.

**What the design says:** A-3 sends these trades to "the existing checks", and none of those checks measures room.

**Classification:** a design limitation of A-3. Its own reasoning ("trading into a destination that is being tested") applies equally to a rejection trade *with* the journey once the journey has ARRIVED.

**Targeted correction (owner decision):** in A-3, while the regime is AT BARRIER, treat a rejection strategy *with* the journey the same as continuation. This uses the existing journey state and adds no number or indicator. In REVERSAL RISK the with-journey branch would stay as it is.

**Pending changes:** none. ROOM_TO_LEVEL would not have acted (see 2).

### 5c. The level reversal triggered late and far from its level (level reversal SELL −£158)

**What happened:** entry 33.6 minutes after the pierce and 19.7 pips below the level. The admission band had widened 24 pips with the regime label.

**Evidence:**
- `rejection/watch.py:354–360`: only the range version expires;
- the 07:40 refusal against the 08:03 admission, both in decisions.jsonl;
- `analyser/regime.py:366–385` (A-2) against `396–407` (A-3).

**What the design says:** design 3.3 has no trigger expiry. The A-2 band runs to the first inner zone, and the A-3 band runs from the destination zone.

**Classification:** design limitations, not defects.

**Two targeted options, both owner decisions:**
- **(i)** Make the regime band consistent across REVERSAL RISK → RANGING when the range top is the same structure, for example by keeping the earlier inner limit. This is a change to existing machinery.
- **(ii)** Re-enable the existing ENTRY_NEAR_EMA8 rule 2 for the level reversal only. It would have refused both level reversal trades today. It is an existing filter that the owner switched off on 21 Nov; it would have to be judged on the live demo.

I do **not** recommend adding a trigger expiry. It would be a new number.

**Pending changes:** none.

### 5d. The analyser read a news impulse as a trend and held it through a range (slow grind −£150 and context for every 08:00–10:50 decision)

**What happened:** one 37-pip news leg plus one bounce met the trend proof at 08:00. The Bollinger-based readings could not pass for about 90 minutes. ST-2 then overrode the readings that did pass.

**Evidence:** the per-candle reconstruction in section 3; `analyser/states.py:568–585` and `629–652`.

**What the design says:** exactly this behaviour. ST-2 exists so that slow trends survive a pause, and here it kept a non-trend alive.

**Classification:** a limitation (market assessment), not a defect.

**Targeted correction (owner decision):** none recommended for the analyser yet.
- The direct cause of the loss was the exemption in 5a: the regime called RANGING correctly from 07:55.
- ST-2's effect today came after the slow grind entry.

**Pending changes:** none.

### 5e. Rollover-spread prices inside the hourly structure (pre-existing defect, small effect today)

**What happened:** the hourly up trend at 05:50 and 10:00 is "protected by the swing low 12759.8".

**Evidence:**
- the 22:15 5-minute candle on 17 Dec: bid 12759.8 against ask 12776.7, a 17-pip spread;
- `planner/structure.py:87` `swings` and the levels' turning lows read bid candles with no spread rule. The rejection watcher has such a rule (`rejection.max_spread_pips`, 3).

**What the design says:** the rejection design already treats wide-spread candles as unusable for structure.

**Classification:** **defect** (pre-existing).

**Effect today:** the 12759.8 low is also listed as a turning level. I have not verified whether the 10:00 TREND up flip would still have happened without it. The 01:00 high 12803.2 → 06:00 high 12817.7 higher high is genuine.

**Targeted correction:** apply the existing `rejection.max_spread_pips` rule to swing detection. This would be a correction to existing machinery, needing approval and a separate impact check.

**Pending changes:** none.

### 5f. UK retail sales did not count as big news

**What happened:** the 07:00 release (actual 0.3 against an estimate of −0.2) was followed by a 37-pip fall. No no-new-trades window or close-before-news applied, so the 06:10 level reversal BUY and STP SELL 197 stayed open through it, and STP BUY 198 opened at 07:05.

**Evidence:**
- `config/news_table.toml:331`: retail sales is a `[[middle]]` rule;
- `news.ignore_medium_and_small_news = true`;
- `big_news_windows` returned none for today.

**What the design says:** the owner's news table (from 161) rates it medium.

**Classification:** neither a defect nor a design flaw; it is the owner's table.

**Correction:** none recommended. Whether UK retail sales should be big is a configuration decision for the owner, and I make no recommendation.

**Pending changes:** none.

### 5g. STP published both directions on the same zone (STP BUY 198 −£168)

**What happened:**
- At 07:05:04 STP moved SELL 197 to zone 12804.9–12815.4 and created BUY 198 on the same zone ("countertrend reversal", primary 12849), against its own BEARISH direction.
- The executor entered at 07:05:14 at the zone top. That was the first eligible tick after publication, by the approved rule ("only ticks stamped at or after the recommendation's creation time").
- The 07:00 re-plan ran at 07:05 because the 06:15 restart delayed the 06:00 hourly candle.

**What the design says:** OD-33 alternatives, STP_BIDIRECTIONAL. The owner has ruled that opposing STP entry rules stay unchanged and that there is no first-trade-wins restriction.

**Classification:** as designed.

**Correction:** none recommended, per the owner's instruction.

**Pending changes:** the STP planning cadence build (items 1–6) does not address opposite directions on one zone. Item 4 covers same-direction re-entries only.

### 5h. The 10:00 structural exit closed two sells at the top of the spike

**What happened:** at 10:00 the hourly layer flipped RANGING → established up trend. The 06:00 swing high 12817.7, confirmed only after three lower hourly highs, made a higher high over 01:00's 12803.2. That invalidated the range premise of the level reversal SELL and the range trade SELL at 12796.0 and 12796.1.

**Evidence:** the context_changes 09:55 record; the close reasons.

**What the design says:** Phase 5 M-rules plus the hourly layer, working as designed. H-3 discounts a *false breakout's* extreme, but 12817.7 was the extreme of a journey *rejected at its destination*. That rejection happened before the range existed (07:55), so H-3 could not apply.

**Classification:** a limitation of H-3's scope.

**Effect against the records as of 11:50 (not a replay):**
- the range SELL's stop (12799.2) was reached at 11:45, so holding it would have cost −£121 against the −£89 taken;
- the level reversal SELL would be about −22.5 pips open.

The exit therefore cost nothing as of now.

**Correction:** none recommended now. Record it for the H-3 review if the owner opens one.

**Pending changes:** none.

## Summary for decision

1. **No code defect caused today's losses.**
   - Execution, fills, stops and the broker records are all correct.
   - Each loss was admitted by an approved design.
2. **The structure was known.** The regime (AT BARRIER, RANGING), STP (BEARISH, SELL zones) and the Market Context barriers all identified the 06:10 resistance and the 08:00 range correctly.
3. **That knowledge did not reach the strategies, through three approved choices:**
   - the 9 Dec exemption of continuation strategies;
   - A-3 passing rejection trades *with* the journey;
   - C2 dormant with STP authority.
4. **Two signal-timing limitations in the level reversal:** a trigger with no expiry, and a regime band that moves with the regime label.
5. **One pre-existing defect:** rollover-spread prices in the hourly swings (5e).

**For approval** (nothing is built or changed):
- **(A)** Narrow TREND_STRATEGIES_INDEPENDENT so that the existing A-1 and A-3 refusals apply to continuation strategies again (5a).
- **(B)** In A-3, treat a rejection strategy *with* an ARRIVED journey as continuation (5b).
- **(C)** Either keep the regime's inner limit across a REVERSAL RISK → RANGING change on the same structure, or re-enable ENTRY_NEAR_EMA8 for the level reversal only (5c). Choose one or neither.
- **(D)** Apply the existing spread rule to hourly swing detection (5e).
- **(E)** No change for 5d, 5f, 5g and 5h; each is recorded for the owner.

**Pending approved changes:** none of the changes in the queue addresses these losses. That queue is tick routing, broker-close, both-plans and the STP cadence build; ROOM_TO_LEVEL is approved but unmerged and would not have acted.
