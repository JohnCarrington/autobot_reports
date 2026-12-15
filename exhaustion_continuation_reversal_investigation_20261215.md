# AutoBot: exhaustion, continuation and reversal. Investigation and proposals

**Server 167 (London), GBP/USD, 15 December 2026.**

This is an investigation and proposal only. Nothing was changed: no code, no settings, no restarts, no production files.

The evidence comes from four sources:
- the live journals;
- the code at the running commit;
- analyser replays for the reference days only, each a few seconds;
- single-moment Market Context look-ups at the named trades.

No long historical replay was run, and no profit totals are given. Per-trade results are quoted only to identify trades.

Where a conclusion is not demonstrated by live evidence, it is marked **UNVERIFIED**.

All times are UTC unless marked UK. In December, UK time equals UTC.

---

## 1. Verified baseline

| Item | Verified value (15 Dec, 09:26 UTC) |
|---|---|
| Service | `autobot-prices`: active, PID **2229529**, started 08:54:37 UTC, 0 restarts, 0 errors since start |
| Running commit | `/opt/autobot` detached at **`5b5019e`**, no tracked changes |
| Status file | trading on, not paused, no warnings |
| Undo tags | `pre-deploy-momentum-news-20261215` = `93b3b98`; `pre-deploy-d-mi-1-20261215` = `6fb56da` |

The commits since `f8760c0` (the LSR/Momentum deployment) are listed below. Each matches its deployment record.
- `d8a8950`, `0a00c3b`, `f5a12c8`, `a068678`, `1d11b1f`, `c1db9d1`, `e73dfb9`, `af5e1e1`, `724847d`, `6fb56da`: STP zone entry (DEP-STPZ).
- `93b3b98`: D-MI-1.
- `5b5019e`: MN-1.

The running commit is the expected one, so no clarification was needed.

**Configuration**, read with `config.switches.read_switches(.env)`; no warnings.

| Group | Switches |
|---|---|
| RST-01 | `OPPOSITE_POSITION_RULE=all`, `EMERGING_LADDER=on` |
| STP zone entry | `STP_STRUCTURAL_ZONE_ENTRY`, `STP_EXACT_DESTINATION`, `STP_ZONE_ENTRY_VISIT_DEPARTURE`, `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` on; `STP_MINIMUM_ZONE_WIDTH` off |
| Slow trend | `ANALYSER_SLOW_TREND=on` (since 14 Dec 20:54:58) |
| Rule 3 | `COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING`, `COUNTER_TREND_HOURLY_CONFIRMED` on (RST-02) |
| D-MI-1 | in code (`93b3b98`) |
| Momentum news | `MOMENTUM_NEWS_NO_OPENS=on` |
| Market intelligence | `MARKET_CONTEXT`, `REGIME_ADMISSION`, `REGIME_MANAGEMENT`, `REGIME_EXHAUSTION` on |
| Trend independence | `TREND_STRATEGIES_INDEPENDENT=on` (C-1) |
| The six controls in this brief | **all off**: `EMA_PULLBACK_TREND_ONLY`, `EMA_PULLBACK_NO_R3_S3`, `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_TREND_HOLDS_TO_100EMA`. `ANALYSER_SLOW_TREND` is the exception: on |
| Also off | `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` (P2), `RSI_STRETCH`, `HOURLY_CONTEXT`, `EMA_PULLBACK_SLOPE_DIRECTION` |
| Strategies on | slow grind, EMA pullback, range trade, breakout, level reversal, STP structural, LSR, Momentum |
| Strategies off | Bollinger bounce (both), Asian range breakout, session sweep, New York open reversal |

**Data limits.**
- The analyser journal runs from 1 Nov.
- The Market Context journal runs from 29 Nov. Entries before 8 Dec are reconstructions marked [R]; Market Intelligence was not live in November.
- 5-minute candles start 25 Oct, hourly candles in Aug, daily candles in Nov 2024.

## 2. Existing mechanisms (what AutoBot already has)

The owner describes exhaustion as a sequence: **extension → arrival at structure → failed continuation → confirmation away**, ending through consolidation. AutoBot already has machinery for each step, split across three layers.

### A. Market understanding

**5-minute analyser** (`analyser/states.py`, mandatory, always on). Its five states are ranging, emerging trend, trend (slow grind / strong push), possible reversal and consolidation.

*Recognising consolidation.*
- `consolidation()` (states.py:201) requires all of:
  - bands at most 14 pips wide (`narrow_band_max_pips`) or narrowing;
  - a flat middle band, at most 0.5 pips a candle;
  - small bodies;
  - quiet trading.
- A trend "ran out of steam" goes to consolidation (states.py:432).
- An emerging trend "settled into consolidation" (states.py:416–420).

*Arrival and failure at a level.*
- The rejection watcher pierces levels and confirms rejections.
- Only **strong levels** (`strong_level_types`, settings.toml:611) may start or replace an emerging trend (`strong_levels`, states.py:507). These are: pivot, R1–R3, S1–S3, round numbers 00/50, and the previous day's high and low.

*Reversal.*
- "Possible reversal" needs a move of at least 30 pips (`min_trend_move_pips`) plus a confirmed strong-level rejection against it.
- The reversal is cancelled by two closes back beyond the level (`_cancel_check`, states.py:532).

*Ending consolidation.*
- A close beyond a band starts a breakout emerging trend.
- A strong-level rejection also starts an emerging trend from consolidation (states.py:446–481). P2 (`ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`, states.py:453) would allow breakouts only.

*Slow trend, ST-1/ST-2* (`proof` states.py:259; `_pullback_holds` states.py:483).
- ST-2: while the trend's last pullback extreme holds, a consolidation or ranging reading does **not** end an emerging trend or trend.

**Hourly layer** (`analyser/context_hourly.py`).
- Swing sequence.
- Two-close breakout and FALSE BREAKOUT (H-3).
- A stall: no new extreme for 24 five-minute candles turns an emerging trend into ranging.
- "Consolidation began" events.

**Journey** (`analyser/journey.py`).
- Origin, destination (the next Major zone), "arrived", "rejected at destination", "continued through", and the 4-hour journey.

**Regime** (`analyser/regime.py`).
- TREND, EMERGING, AT BARRIER (arrived at the destination), REVERSAL RISK (rejected there), CORRECTION, RANGING and UNKNOWN.
- **This is the owner's sequence almost word for word**: arrival at structure is AT BARRIER, failed continuation is a rejection or false breakout, and consolidation is a stall leading to RANGING.
- P6-D3 forbids *predictive* exhaustion. Exhaustion is only read from events that have happened.

### B. How each enabled strategy consumes it

| Strategy | 5-minute state table (`ALLOWED_IN`, common.py:92) | Phase 4 admission (`admission` regime.py:345, A-1..A-4, X-1 regime.py:665) | Phase 5/6 management (`management_event` regime.py:561, `exhaustion_event` regime.py:712) |
|---|---|---|---|
| Slow grind | trend only, with the trend | **exempt** (C-1, `trend_independent` common.py:137) | **none**: no premise (C-1) |
| EMA pullback | emerging or trend, with the trend | **exempt** (C-1) | **none** (C-1) |
| Breakout | emerging or trend, with the trend | **exempt** (C-1) | **none** (C-1) |
| Range trade | ranging | applies (rejection group, RT-1..3) | applies |
| Level reversal | every state except consolidation | applies (rejection group) | applies |
| STP structural | any | exempt (P-STP-IND, `INDEPENDENT_OF_MARKET_INTELLIGENCE` common.py:126) | own exits |
| LSR, Momentum (tick) | none (tick branch of `may_open`, common.py:299) | exempt | own management; Momentum now has the big-news no-opens window (MN-1) |

**Consequence.** The three continuation strategies see only the 5-minute state, plus their own rules and entry filters. The AT BARRIER, REVERSAL RISK, RANGING (stall) and X-2 "developing reversal" readings never reach them. This was the owner's decision on 9 Dec (C-1, `TREND_STRATEGIES_INDEPENDENT`).

That decision is approved and in force. This report does not treat it as a defect (see the decision in section 8, D-A).

### C. EMERGING classification

The M5 simplification assessment (9 Dec) found:
- "emerging trend" covers about half of all time;
- its direction predicts nothing beyond chance;
- about 9% of emerging trends become trends;
- it flips often (187 flips).

Options S-A to S-E still await the owner.

Two findings here add to that:
- A single strong-level rejection with the trend restarts an emerging trend from consolidation. The "strong" levels include round numbers and P/R1/S1, which the owner says are not turn points on a trend day.
- With ST-2 on, the consolidation reading does not end an emerging trend at all while the last pullback holds.

Both keep "emerging trend" alive through post-exhaustion consolidation (section 4).

### D. The six controls

These are covered in full in section 7.

### E. Trade management

- **Emerging ladder** (`ladder_applies`, `trade_manager/manager.py:321`): +5 at +10, +10 at +15. It applies only to trades *opened* in an emerging trend.
- **Trades opened in trend**: their own TP or TP100 lock.
- **"Watching a level"** (manager.py:65, 171): an existing state for the close-on-rejection design.
- **X-2**: break-even if in profit on the hourly developing reversal. Not available to the exempt strategies.

## 3. Reference-day findings

The method uses no hindsight. At each transition the report gives what the bot read at the time (live journal), what the hourly layer and regime read (reconstructed before 8 Dec), and what happened.

Analyser variant replays ran each analyser control on its own at the reference days, using the production configuration with one switch changed. The base replay can differ from the live journal where code has changed since November (18 Nov 16:20/16:37, 23 Nov 16:15, 4 Dec 01:08, 15 Dec 00:48). The live state is the authority for what happened.

### 13 Nov: range trading

**The market.**
- A range day: high 13250.9, low 13199.9 only at 21:55.
- Every trade fell between S1 and P.
- The hourly regime was RANGING 13219.9–13281.9 (reconstructed).

**What the bot read and did.**
- The 5-minute analyser called "emerging trend" for 73% of UK hours (consolidation 19%).
- Breakout and EMA pullback sells at 10:28 opened on an "emerging trend down" (both −12). The range buy at 09:55 also lost (−12).

**What it should have recognised.** A range: no extension, so no exhaustion question. The continuation entries were the "inappropriate entries in a range" failure.

**Could existing functionality have done it?**
- Phase 4 A-1 would have refused all three continuation entries ("moves within the range are not a trend"). It would also have refused the 06:40 breakout buy, which the owner closed at +5.2.
- C-1 removed that refusal.
- None of the four analyser controls changes the state at these entries.

### 18 Nov: established down trend

**The market.**
- Trend from 13206.9 (02:00) to a low of 13135.5 at **16:20**, between S2 13140.2 and S3 13112.4.
- The bot was in trend for 60% of UK hours.

**What the bot did.**
- ARB sell 07:30: +21.7.
- EMA pullback sell 12:37: −12.6.
- Breakout sell 15:44: −12; it had been +16.1.
- EMA pullback sell 16:20 (strong push): −12.
- Slow grind sell 16:37 (strong push): −15.

**What it should have recognised.** Late in the day the trend extended to S2 (a turn point) at the day's low. The 16:20 and 16:37 sells were continuation entries at the exhaustion point. In the owner's terms, the opportunity had passed.

**What already recognises this.**
- Regime (reconstructed): AT BARRIER down at 16:20 and 16:37. Phase 4 A-3 would have refused both ("continuation into the journey's destination waits until the journey continues through it"). C-1 exempts them.
- 5-minute controls:
  - `TREND_ENDS_IN_CONSOLIDATION` (TEIC) would have read 16:20 as consolidation and 16:37 as emerging. Both would have been refused by the state table.
  - Without ST (noST), the same.
  - CF, H100 and P2: no change.

**The breakout giveback.** The 15:44 breakout reached +16.1 and then lost −12. That is a management failure (retaining profit), not an admission failure.

### 23 Nov: sustained down day

**The market.**
- Up to 13142.1 at 08:40, just above R3 13129.3.
- Then a sustained fall to 13010.1 at 17:45, through S3 13052.5.

**What the bot did.**
- EMA pullback buy 06:45 at R3+0.8, emerging: −12.
- Sells:
  - LR 10:21: +20.
  - Slow grind 10:57: +20.
  - EMA 14:39 (S3–S2): +30.
  - LR 14:50: +20.
  - EMA 15:54, 23.7 below S3: owner close +6.7.
  - Slow grind 16:15, 36.5 below S3: owner close −6.1.

**What it should have recognised.**
- 06:45: the up move extended to R3, so a late buy (the owner's definition).
- 15:54 and 16:15: the down trend extended far beyond S3.

**The controls.**
- TEIC: makes the day "trend" for 83% of hours. It would have refused the 10:57 slow grind (+20), which it reads as emerging up.
- P2: refuses 01:47 (+20), 06:45, 10:21 (+20) and 10:57 (+20).
- Phase 4: refuses all six continuation entries checked, including 14:39 (+30) (REVERSAL RISK up, and the 4-hour journey rejected).

**This is the day that shows a blanket refusal costs trend trading.**

### 4 Dec: extended down trend, exhaustion, then an up move

**The market.**
- A fall to 12917.3 at **10:15**, 4.7 pips above S2 12912.6, a turn point.
- Then an upward move to 13012.7 at 13:35, at daily R1.

**What the bot did.**
- EMA pullback sell 07:40: −12.
- Slow grind sell 07:45: −15.
- EMA pullback sell 08:50: best **+22.1**, then −12.
- Slow grind sell 09:29: −15.

**What it recognised, and when.** In trend down until 11:35, "the down trend is over" (100 EMA crossed back), 1h20 after the low and back at the entry prices.
- The hourly stall (RANGING) came at 12:15.
- The breakout up came at 12:50; it was a false breakout at 13:05, then confirmed at 13:35.

**What it should have recognised.**
- The extension to S2 by 10:15.
- At about 10:15–11:00, no new low and recovery: a failed continuation.
- The 08:50 trade's +22.1 should have been retained in part.

**The controls.**
- No analyser control changes any of these four entry states. H100 changes only 01:08.
- Phase 4 refuses only 08:50 (AT BARRIER); 07:40, 07:45 and 09:29 are admitted.

**The 4 Dec failure is mainly one of management** (retaining profit at a turn point). No existing mechanism recognised exhaustion in time:
- the 100-EMA exit, the hourly stall and the consolidation call all came after the price had returned to the entries;
- the ladder did not apply, because the trade opened in "trend".

### 7–8 Dec: inappropriate entries in a range

**The market.** 7 Dec had a high of 13020.5 at 08:40 (R3 13007.6). After that both days ranged.

**What the bot did.**
- Level reversals:
  - 7 Dec 10:46 −12.9, 11:24 −18.4, 12:50 −16.4, 15:58 −8.0.
  - 8 Dec 07:45 −13.2, 11:06 −17.8.
- Breakout buys on 7 Dec at 11:24 and 17:10: −12 each.
- The analyser read "emerging trend" for 65% and 50% of the day.

**What it should have recognised.** A range after the morning extension. The hourly regime said RANGING 12972.8–13012.7 (7 Dec, reconstructed).

**The controls.**
- Phase 4 A-1 would have refused both breakouts. The level reversals are already under Phase 4: that path admitted or refused them by the range-edge rules. There was no exemption.
- P2 would have refused the 7 Dec 15:58 and 8 Dec 07:45 and 11:06 level reversals.
- The "owner turn levels" check (section 8, P-1) refuses 8 Dec 11:06 and makes 7 and 8 Dec consolidation for 20–25% of the day.
- These range losses are classification failures (emerging trend in a range), not exhaustion failures.

### 14 Dec: giveback and exhaustion

The morning was a clean trend day **below S3 12891.3** from 08:46 onwards.
- Slow grind 08:46: +20.
- EMA pullback 08:47: +30.
- LR 08:51: +20.
- EMA pullback 11:21: +30.
- EMA pullback 11:45: −12 (best +4.9).
- Slow grind 12:18: −15 (best −0.1).

The forensic audit's 10:15 and 13:25 consolidation calls are reconciled in section 5. The afternoon is assessed in section 4.

**What it should have recognised.** The trend was intact until 12:15. The 12:18 slow grind came after the 12:15 low, at the start of the 13:25 consolidation.

**The controls.**
- The state was "trend" at 12:18 under every control except P2. P2 refuses 12:18, and also the 08:46, 08:47, 08:51 and 11:21 winners.
- Phase 4 admits 12:18 (EMERGING down) and refuses 08:46 and 08:47 (AT BARRIER at S3).

**No existing mechanism separates the 12:18 entry from the 11:21 winner.**

### 15 Dec: Momentum 07:00 and LSR

- **Momentum 07:00 sell** (−26.3) was a news-spike entry at S1 on the UK labour release. Cause: the D-18(a) news exemption. It is now closed by MN-1 (`MOMENTUM_NEWS_NO_OPENS=on`, live 08:54:37).
- **LSR sell 07:38** (−18.0) came after the spike. Its 30-minute window ran 12818.9–12833.6 (14.7 pips), and it sold 4 pips off the high.

LSR and Momentum are tick strategies, independent of Market Intelligence by the owner's decision (11 Dec). Neither uses market state, so they have no exhaustion logic to develop.

Momentum's inability to tell a new move from an exhausted one is documented in `momentum_entry_methodology_exhaustion_20261215.md` (no filter recommended).

**D-MI-1 and MN-1 are not exhaustion solutions.**
- D-MI-1 fixed the context look-up time for management.
- MN-1 stops Momentum opening in big-news windows.

## 4. 14 December afternoon (13:05–21:00 UTC)

5-minute indicator values were taken at the key times (production `prices.indicators`, bid). MACD and RSI are listed as supporting evidence only.

| Time | Close | BB width | Middle band slope / candle | 7−21 EMA | MACD hist | RSI 3 | What the bot read (live) |
|---|---|---|---|---|---|---|---|
| 13:30 | 12875.7 | 9.6 | +0.17 | −0.3 | +0.78 | 43 | consolidation (13:25/13:30) |
| 14:15 | 12888.5 | 20.4 | +0.60 | +4.3 | +1.66 | 83 | emerging up; hourly **stall → RANGING** 12867.7–12897.3, top Major zone = daily S3 |
| 14:50 | 12862.6 | 29.7 | −0.45 | −5.3 | **−2.27** | 9 | emerging down; regime **EMERGING down** (breakout) |
| 15:30 | 12862.2 | 40.6 | −0.92 | −5.9 | −1.08 | 48 | emerging down |
| 15:55 | 12857.5 | 28.0 | −1.42 | −5.3 | −0.46 | 10 | regime **AT BARRIER** (weekly S1 12850–12854) |
| 16:15 | 12868.4 | 13.8 | −0.34 | −0.8 | +1.27 | 67 | 5m possible reversal up 16:05 → emerging up 16:10; regime false breakout → RANGING |
| 17:15 | 12848.8 | 26.4 | −0.62 | −6.3 | −1.34 | 4 | reversal cancelled 17:00; breakout down 17:05; journey **continued through** weekly S1 |
| 18:00 | 12841.3 | 30.6 | −1.22 | −5.8 | −0.38 | 13 | emerging down (**day low 12839.6**) |
| 18:30 | 12845.3 | 12.2 | −0.85 | −3.6 | +0.50 | 57 | emerging down |
| 19:15 | 12850.4 | 10.7 | +0.15 | +0.2 | +1.12 | 71 | hourly **consolidation began**; 5m consolidation |
| 19:30 | 12845.6 | 10.2 | −0.08 | −0.7 | +0.47 | 15 | 5m emerging down again (19:25: rejection at round number 12850) |
| 20:00 | 12848.8 | 8.6 | +0.14 | −0.5 | +0.42 | 73 | hourly **stall → RANGING** 12839.6–12867.7; 5m consolidation |
| 20:45 | 12844.4 | 7.6 | −0.20 | −0.7 | −0.03 | 11 | 5m emerging down (rejection at 12850) |

New lows after 14:15 came at 14:20–14:55, 15:15–15:25, 15:50, 16:55, 17:00–17:25 and **18:00 (12839.6). After that there was no new low through 21:00.** The next fall came on 15 Dec, starting with the 07:00 news spike.

**What the owner's sequence reads, without hindsight.**

1. **14:15 high: a healthy pullback, not exhaustion.** Price retested the broken daily S3 and Major zone from below. The hourly layer reported a rejection at the range top at 14:25.
   - The 14:30 EMA pullback sell (+30) was the correct continuation.
   - Phase 4 would have *refused* it (RANGING).
2. **14:50–15:55: extension to structure.** The fall reached the weekly S1 zone (AT BARRIER at 15:55).
   - Lows advanced only about 6 pips in an hour.
   - MACD histogram shrank from −2.27 to −0.46 while price made marginal new lows: a supporting divergence.
   - The 15:26 EMA sell (−12, best +2.5) opened 3.4 pips above that zone, in "emerging down".
3. **16:05: exhaustion is not reversal.** The 5-minute analyser called a possible reversal up at the NY session low, and cancelled it at 17:00.
   - The regime called a false breakout (RANGING), and then the journey continued through.
   - **The machinery behaved as the owner describes**: the state change produced no reversal trade, and it was undone.
4. **16:45–17:30: renewed selling.** Bands widened (12.7 → 33.3) and the EMAs separated (−7.2).
   - It was a genuine continuation through weekly S1 (breakout sell 17:12, owner closed it at −2.0).
5. **18:00 low: exhaustion.** This is extension beyond every daily and weekly level the bot knew: 51 pips below daily S3, and through weekly S1.
   - Failed continuation: no new low from 18:00.
   - Supporting signals: MACD histogram −0.38 against −2.27 and −1.34 at earlier lows; bands contracting 30.6 → 12.2 by 18:30 and 7.6 by 20:45; 7/21 EMAs converged to about 0 by 19:00.
   - Confirmation away: none. Price did not break up. It went into **post-exhaustion consolidation** (12839.6–12851.9), which broke down the next morning.
   - Correct reading: consolidation, wait for the next opportunity. Not reversal.
6. **19:38 EMA pullback sell** (−4.7, best +1.4) opened in "emerging down" in the middle of that consolidation. The regime still read EMERGING down: the hourly stall came at 20:00, 22 minutes later.

**Why the bot read "emerging trend down" at 19:38.**
- The live analyser (ST was then off; it was activated at 20:54:58) called consolidation at 19:15. At 19:25 it restarted the emerging trend because of a 5-minute rejection with the trend at **round number 12850**.
- The same happened at 19:45, 20:10 and 20:45. Each restart was at 12850 (rejection setups #137, #139, #142, #144: their only strong level was `round_number 12850`).

**Since 20:54:58 the production analyser runs with ST on.** A replay of 14 Dec with today's configuration produces **no change of state at all from 17:25 to 21:00**. ST-2 holds the emerging down trend because the last pullback's high, 12851.9, "holds". The 19:10 consolidation reading is therefore suppressed as well.

**With today's production configuration, the evening's post-exhaustion consolidation would not be recognised at all.** This was found by replay, not live, so it is **UNVERIFIED**. It is within the approved ST-2 design.

## 5. Reconciliation: Research 6 and the forensic audit's 10:15 and 13:25 calls

**Research 6** (4 Dec) studied 2,894 trend-end calls.
- After them price reversed 47% of the time and continued 50%, which equals chance at matched pullbacks.
- Median lag: 18.4 pips and 50 minutes.
- No feature separated pullbacks from reversals.

**The forensic audit (14 Dec)** described the 10:15 and 13:25 consolidation calls. Both were accurate descriptions; the 13:25 call came 12 pips and 25 minutes after the 12:15 low. Closing at 13:25 would have scaled about +23.6 on the open trades.

**Reconciliation.** The two findings are consistent.

| Question | Answer | Evidence |
|---|---|---|
| Accurate? | Yes, as a description of the present | Both were consolidations. |
| Predictive of the end? | **No** | Both were followed by continuation: 10:15 by the 11:21 +30 sell; 13:25 by the 14:15 pullback and a 50-pip fall. Matches Research 6 (chance). |
| Timing | Lagged | 13:25 came 12 pips and 25 minutes after the low, inside Research 6's 18.4-pip / 50-minute median. |
| Entry restriction (no new continuation while consolidation stands) | **Partly suitable** | The state table already refuses continuation in consolidation (`ALLOWED_IN`). On 14 Dec the problem was the *restart* out of consolidation (section 4), not the refusal inside it. |
| Management signal ("watch") | **Suitable in principle** | Matches the owner's "a state change should cause watching". The action under watching is an owner decision (section 8, P-3). |
| Automatic exit | **Not suitable** | Research 6: closing on the call is chance; on 14 Dec it would have closed before two continuations. The owner also excludes it ("not an automatic close"). |

The audit's +23.6 at 13:25 is one example in which closing helped. Research 6 shows that the same rule is break-even over 2,894 calls. It is not evidence for an exit.

## 6. Root causes

| # | Failure | Kind | Classification | Evidence |
|---|---|---|---|---|
| RC-1 | Post-exhaustion consolidation restarts "emerging trend" on a rejection at a round number or P/R1/S1. Not a turn point per the owner. | **Classification** | **GENUINE FUNCTIONAL GAP.** The strong-level list (settings.toml:611) predates the owner's turn-point description. P2 is a broader cure, off by decision. | 14 Dec 19:25/19:45/20:10/20:45 (12850); 19:38 EMA sell |
| RC-2 | ST-2 suppresses the consolidation reading while the last pullback holds, even when no new extreme has been made since the low and bands have contracted to under 9 pips. | **Recognition** | **APPROVED BUT ON, side effect UNVERIFIED live.** ST-2 works as designed (approved 9 Dec, active since 14 Dec 20:54:58). This interaction was not in the design's cases. | 14 Dec replay with ST on: no state change 17:25–21:00 |
| RC-3 | Continuation strategies do not receive the regime's arrival and stall readings (AT BARRIER, RANGING) or its X-2 "developing reversal". | **Information delivery** | **APPROVED (C-1).** Not a defect. Reconnecting as is would refuse trend-day winners (section 8, D-A). | 18 Nov 16:20/16:37; 14 Dec 15:26 |
| RC-4 | "Late in a trended day = at R3/S3 or beyond" is implemented as "anywhere beyond the static daily S3/R3". | **Admission** | **INTENTIONALLY RETAINED OFF** (E-3, 14 Dec). The rule as built conflicts with the owner's trend-day description. | 14 Dec: all six EMA sells below S3, including three +30 winners |
| RC-5 | No profit retention for trades opened in "trend" when the move reaches a turn point and fails. | **Management** | **GENUINE FUNCTIONAL GAP** for continuation strategies. The ladder covers only emerging-opened trades; X-2 only Phase 5/6 trades. | 4 Dec 08:50 (+22.1 → −12); 18 Nov 15:44 breakout (+16.1 → −12, opened in emerging; the ladder did not exist until 21 Nov) |
| RC-6 | No mechanism separates "the trend is still young" from "the trend is extended" at the moment of a continuation entry. | **Recognition** | **GENUINE FUNCTIONAL GAP.** Research 6, Research 3 (remaining travel) and the termination studies found no separating feature. P6-D3 forbids prediction. | 14 Dec 12:18 vs 11:21; 4 Dec 09:29 |
| RC-7 | Range days are read as "emerging trend" (50–73% of time). | **Classification** | **OUTSTANDING owner decision** (M5 simplification S-A..S-E, 9 Dec) | 13 Nov, 7 Dec, 8 Dec |
| RC-8 | Next opportunity after post-exhaustion consolidation | **Next-opportunity recognition** | **Exists**: breakout out of consolidation (close beyond a band) starts a breakout emerging trend. | 14 Dec 17:05 (genuine); 15 Dec morning |
| — | Momentum 07:00 news entry | Admission | **DEFECT closed** by MN-1 (live). Not an exhaustion fix. | 15 Dec |
| — | Context look-up time (D-MI-1) | Information delivery | **DEFECT closed** (live). Not an exhaustion fix. | 15 Dec |

No defect in the sense of code that does not do what was approved was found in this investigation.

## 7. The six controls

Effects come from the analyser variant replays: one switch changed, the rest as in production. "(X)" means the state table refuses the entry under that switch.

**`EMA_PULLBACK_TREND_ONLY` (E-2)**

| Aspect | Detail |
|---|---|
| Purpose | EMA pullback only in "trend", not "emerging" |
| Decision | Approved 25 Nov; retained off (DX-03, 14 Dec) |
| Configuration | off |
| Implementation | `EMA_PULLBACK_TREND_ONLY_IN` (common.py:107), applied at common.py:551 and engine.py:1036 |
| Effect on reference days | Refuses every EMA entry opened in emerging, including winners: 14 Dec 11:21 (live emerging, +30) and 14:30 (+30); 23 Nov 14:39 (+30) and 15:54 (+6.7); 7 Dec 06:20 (+10.6) and 08:02 (+3.8). It would also refuse 14 Dec 15:26 and 19:38. |
| Adverse effects | Blanket: costs trend winners. Not an exhaustion control. |

**`EMA_PULLBACK_NO_R3_S3` (E-3)**

| Aspect | Detail |
|---|---|
| Purpose | No EMA pullback at or beyond R3/S3 ("late") |
| Decision | Approved 25 Nov; retained off (DX-03) |
| Configuration | off |
| Implementation | `strategies/entry_filters.py:400`, entry price against the day's static pivots |
| Effect on reference days | Refuses all six 14 Dec EMA sells (three +30), 23 Nov 06:45 (−12) and 23 Nov 15:54 (+6.7) |
| Adverse effects | "Beyond S3" was true from 08:46 on a trend day; it cannot tell the first arrival from the extension. See P-4. |

**`TREND_ENDS_IN_CONSOLIDATION` (TEIC, MI-13)**

| Aspect | Detail |
|---|---|
| Purpose | A trend ends only through consolidation |
| Decision | 24 Nov; Retain, Priority 2 (DX-04 undecided) |
| Configuration | off |
| Implementation | `stay` (states.py:376) |
| Effect on reference days | 18 Nov 16:20 EMA (−12) and 16:37 slow grind (−15): both refused. 23 Nov 10:57 slow grind (+20): refused. 23 Nov becomes trend for 83% of hours. 14 Dec entries unchanged. |
| Adverse effects | Holds "trend" longer, which defeats the late exit on the reversal days. Mixed. |

**`ANALYSER_CONSOLIDATION_FIRST` (CF/P1, MI-14)**

| Aspect | Detail |
|---|---|
| Purpose | Read consolidation before ranging |
| Decision | 3 Dec (deployed then), Retain (DX-04) |
| Configuration | off |
| Implementation | `base` (states.py:233) |
| Effect on reference days | No entry state changed on any reference day |
| Adverse effects | None seen; also no benefit seen |

**`ANALYSER_TREND_HOLDS_TO_100EMA` (H100, MI-16)**

| Aspect | Detail |
|---|---|
| Purpose | An emerging trend from a breakout holds to the 100 EMA |
| Decision | 25 Nov; Retain (DX-04) |
| Configuration | off |
| Implementation | `_cancel_check` (states.py:538, 574) |
| Effect on reference days | 18 Nov 12:37 trend → emerging (still allowed). 4 Dec 01:08 slow grind (+8.7) admitted. 18 Nov becomes trend for 73% of hours. |
| Adverse effects | Holds the trend longer; the opposite of exhaustion recognition |

**`ANALYSER_SLOW_TREND` (ST-1/ST-2, MI-12)**

| Aspect | Detail |
|---|---|
| Purpose | Recognise slow trends; consolidation does not end a trend whose pullback holds |
| Decision | Approved 9 Dec; activated 14 Dec (ACT-ST) |
| Configuration | **on** |
| Implementation | `proof` (states.py:259), `_pullback_holds` (states.py:483) |
| Effect on reference days | 15 Dec 00:48 slow grind (+10.5) and the 18 Nov late entries depend on it. 14 Dec evening: suppresses post-exhaustion consolidation (RC-2). |
| Adverse effects | Works against exhaustion recognition after an extended low. **Live action still UNVERIFIED** (activated less than 24 hours ago). |

The related P2 control, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` (MI-15, off by decision), refuses the 14 Dec 19:38 entry. It also refuses the 08:46, 08:47, 08:51 and 11:21 winners and four 23 Nov winners. This confirms the 3 Dec reason for keeping it off ("costs trend winners").

**None of the six controls, alone, recognises exhaustion as the owner describes it.**
- TEIC and H100 make trends longer.
- CF changes nothing at any entry.
- E-2 and E-3 are blanket admission rules.
- ST-2 delays the recognition of post-exhaustion consolidation.

## 8. Proposed changes (smallest coherent set, existing machinery only)

There is one architectural decision (D-A) and four proposals (P-1 to P-4). Each proposal is a switch, off if left out, and **nothing is built**.

### D-A: architectural decision (owner): exempt strategies vs stopping exhausted continuation

The regime layer already recognises arrival (AT BARRIER), failed continuation (REVERSAL RISK, false breakout) and stall (RANGING). The three continuation strategies are exempt from it by C-1.

To test the obvious alternative, the existing Phase 4 admission was read at each continuation entry on the reference days. This was a single-moment look-up, not an outcome replay.

| Outcome | Entries |
|---|---|
| Refused (23 entries; 12 ended positive) | 14 Dec 08:46 (+20), 08:47 (+30), 14:30 (+30); 23 Nov 01:47 (+20), 10:57 (+20), 14:39 (+30); 7 Dec 06:20; 15 Dec 00:48; and others |
| Admitted (9 entries; 8 lost) | 14 Dec 15:26 and 19:38; 4 Dec 07:40, 07:45 and 09:29 |

**Reconnecting the exempt strategies to Phase 4 as it stands is not exhaustion recognition.** It refuses trend-day winners at the first breach of a destination and misses the two afternoon entries this brief is about. This is what C-1 was approved to remove.

Options:
- **D-A(i), recommended:** keep C-1. Develop exhaustion recognition in the 5-minute analyser that the continuation strategies already obey (P-1, P-2), plus continuation-trade management (P-3).
- **D-A(ii):** reconnect continuation strategies to Phase 4 A-3 only (AT BARRIER / REVERSAL RISK), not A-1 (RANGING).
  - It would have refused 18 Nov 16:20/16:37 and 4 Dec 08:50.
  - It would also have refused 14 Dec 08:46/08:47 and 23 Nov 10:57/14:39/15:54.
  - It would not have refused 14 Dec 15:26 or 19:38.
  - Not recommended.
- **D-A(iii):** reverse C-1 (full Phase 4–6). Not recommended. It is the evidence above.

This report does **not** extend Market Intelligence Phases 4–6 to the exempt strategies. That is the owner's decision.

### P-1: consolidation ends only on a breakout or on a rejection at a turn level (RC-1)

- **Problem:** a 5-minute rejection at a round number or P/R1/S1 restarts the emerging trend out of post-exhaustion consolidation (14 Dec 19:25 and three more). Continuation entries then open inside the consolidation (19:38).
- **Existing functionality:**
  - the consolidation test (states.py:201);
  - the breakout start (close beyond a band);
  - `strong_levels` (states.py:507);
  - P2 (states.py:453).
- **Why insufficient:** P2 removes *all* rejection restarts and costs trend winners (section 7). The strong-level list treats every pivot and round number as a turn point.
- **Behaviour:** out of consolidation, a rejection restarts an emerging trend only at the owner's turn levels. Breakouts are unchanged. Every other use of strong levels (emerging start from ranging, flips, possible reversal) is unchanged.
- **Cases changed (quick check, UNVERIFIED for this narrower form):** the global form was replayed (the strong-level list restricted to R2/R3/S2/S3 and the previous day's high/low, everywhere).
  - Refused: 14 Dec 19:38 EMA (−4.7), 23 Nov 06:45 EMA (−12), 8 Dec 11:06 LR (−17.8), and 7 Dec 06:20 EMA (+10.6, which became emerging down).
  - 14 Dec consolidation share rose from 7% to 27% and 13 Nov from 19% to 48%.
  - **No 14 Dec, 18 Nov or 23 Nov trend-day winner changed.**
  - The consolidation-only form proposed here changes fewer paths. Its effect must be checked on the reference days before any deployment.
- **Decisions affected:** P2 stays off; this is a narrower alternative. The owner's 7 Nov strong-level rule is kept for every other use.
- **Trend opportunities at risk:** a trend that resumes from a consolidation via a round-number rejection waits for a band breakout. The delay is unknown (**UNVERIFIED**).
- **Parameter needing approval:** the turn-level list.
  - Do round numbers (00/50) count?
  - Do the previous day's high and low count as the owner's "previous significant highs/lows", or are significant highs and lows meant to be hourly or 4-hour swings? The latter exist in the hourly layer but are not 5-minute levels today.
- **Acceptance:** see section 11.

### P-2: ST-2 does not hold a trend through consolidation after a failed extension (RC-2)

- **Problem:** with ST on, the 14 Dec evening's consolidation is never read.
- **Existing functionality:**
  - ST-2 `_pullback_holds` (states.py:483);
  - the consolidation test;
  - the extreme tracking (`_after_extreme`).
- **Behaviour:** ST-2 keeps the trend through a consolidation reading only while the trend is still making new extremes. Once the consolidation reading follows a failed extension (no new extreme since the trend's last low or high), ST-2 does not apply.
- **Cases changed (UNVERIFIED):**
  - 14 Dec 19:10 consolidation would be read, as without ST.
  - The ST-dependent winners (15 Dec 00:48) are unaffected only if no consolidation reading occurred between their pullback and entry. To be checked.
- **Decisions affected:** ST-2 (approved 9 Dec, activated 14 Dec). This changes approved functionality and needs the owner's decision.
- **Trend opportunities at risk:** slow trends that pause after a new extreme before resuming.
- **Parameter needing approval:** how long without a new extreme counts as "failed". No number has been agreed. The existing figures are:
  - 24 candles, the hourly stall;
  - 3 hourly candles (`no_new_extreme_hourly_candles`);
  - the consolidation test's own narrowing count.
  - **The owner chooses; none is assumed here.**

### P-3: watching, not closing, for continuation trades (RC-5, management)

- **Problem:** the 4 Dec 08:50 trade reached +22.1 at a turn point (S2) and gave it all back. No mechanism watches trades opened in "trend".
- **Existing functionality:**
  - the emerging ladder (+5 at +10, +10 at +15; manager.py:321);
  - the trade manager's "watching" state (manager.py:171);
  - X-2 break-even (for non-exempt trades).
- **Behaviour:** when the 5-minute state of an open continuation trade changes from trend or emerging to consolidation (or to possible reversal), the trade becomes **watching**. This is shown and journalled, with no automatic close. The action under watching is the owner's choice, using existing parameters only:
  - (a) watch only (information);
  - (b) the existing emerging ladder applies from then on;
  - (c) break-even if in profit (the X-2 action).
- **Cases changed:**
  - 4 Dec 08:50: the state change came at 11:35, at entry price, so too late for (b) or (c). **P-3 does not save 4 Dec.**
  - Profit retention at 4 Dec 10:15 requires the ladder from entry. An alternative is (d): the existing ladder for all continuation trades, not only emerging-opened ones. Effect on trend-day winners UNVERIFIED.
- **Decisions affected:** the 21 Nov emerging ladder decision (scope); C-1 (no premise for continuation trades). P-3 works from the 5-minute state, not from Market Intelligence.
- **Trend opportunities at risk:** (b), (c) and (d) can cut winners that pull back before reaching TP.
- **Parameters:** none new. The choice between (a), (b), (c) and (d) is the owner's.

### P-4: R3/S3 "late" means arriving at the level, not the whole day beyond it (RC-4)

- **Problem:** E-3 refuses every EMA pullback beyond R3/S3. On a day that breaks S3 early (14 Dec), that means all of them.
- **Existing functionality:** E-3 (entry_filters.py:400); `build_levels`; the rejection watcher's pierced levels.
- **Behaviour:** EMA pullback is refused at R3/S3 or beyond **only while the 5-minute analyser is not in "trend" with the move**. A trend that has *proved* itself through S3 keeps trading. An emerging trend arriving at S3 is late.
- **Cases changed (from the trade tables, UNVERIFIED by replay):**
  - 14 Dec 08:47 and 11:21 (trend) kept.
  - 14 Dec 14:30 (+30, emerging) refused. **This is a cost.**
  - 14 Dec 15:26 and 19:38 refused.
  - 23 Nov 15:54 refused.
- **Alternative:** refuse only beyond R3/S3 *and* with P-1's consolidation recognised. That is P-1 again, so E-3 stays off.
- **Parameters needing approval:**
  - whether "beyond" has a distance limit (none agreed);
  - whether the reference is the static day pivot or "where the day first breached it".
- **Recommendation:** keep E-3 off until P-1 has been observed; P-4 is optional.

**Not proposed:**
- Reversal entries on exhaustion (the owner: exhaustion is not reversal).
- Automatic closes on state change.
- New indicators (MACD and RSI 3 stay supporting evidence only).
- Changes to LSR, Momentum or STP (all independent by decision).
- The M5 simplification options S-A..S-E (a separate outstanding decision).

## 9. Affected approved functionality

| Approved item | P-1 | P-2 | P-3 | P-4 | D-A(ii)/(iii) |
|---|---|---|---|---|---|
| 7 Nov strong-level rule (`strong_level_types`) | narrowed out of consolidation only | – | – | – | – |
| P2 off by decision (3 Dec) | kept off; P-1 is narrower | – | – | – | – |
| ST-1/ST-2 (9 Dec; ACT-ST 14 Dec) | – | **changed** | – | – | – |
| Emerging ladder (21 Nov; RST-01) | – | – | scope widened under (b)/(d) | – | – |
| C-1 `TREND_STRATEGIES_INDEPENDENT` (9 Dec) | kept | kept | kept | kept | **reversed in part or in whole** |
| E-3 retained off (14 Dec) | – | – | – | redefined | – |
| P6-D3 no predictive exhaustion | kept (event-based) | kept | kept | kept | kept |
| State table `ALLOWED_IN` | unchanged | unchanged | unchanged | unchanged | – |
| D-MI-1, MN-1, RST-01, RST-02, STP zone entry | untouched | untouched | untouched | untouched | untouched |

## 10. Risks to trend trading

- **P-1:** a trend resuming out of a pause by a round-number rejection waits for a band breakout. On 14 Dec the morning trend never entered a 5-minute consolidation before its winners, so no morning winner changed. Days with frequent mid-trend pauses (18 Nov) were unchanged in the check, but that is three days, not a sample (**UNVERIFIED**).
- **P-2:** slow trends that pause flat after a new extreme lose ST-2's protection sooner. This is the case ST-2 was built for, so the owner must weigh it.
- **P-3 (b)/(c)/(d):** profit protection cuts some winners. Without it, givebacks like 4 Dec 08:50 continue. No measurement exists for trend-opened trades (**UNVERIFIED**).
- **P-4:** costs emerging-state EMA winners beyond S3 (14 Dec 14:30, +30).
- **D-A(ii)/(iii):** demonstrated cost to trend-day winners (section 8).
- **General:** Research 6 stands. No proposal predicts the end of a trend. They stop *new* continuation entries once a consolidation has formed after a failed extension, and they watch open trades. Opportunities between exhaustion and the consolidation being recognised (the 25–50 minute lag) are not affected.

## 11. Acceptance checks per reference day

These are checks on code once a proposal is approved and built. They are not profit targets. Each is a targeted check on named moments.

| Day | Must hold after any change |
|---|---|
| 13 Nov | No continuation trade newly admitted. With P-1, consolidation share up; the 10:28 entries unchanged or refused. |
| 18 Nov | The 07:30 ARB and every trend-state entry before 16:00 unchanged. The 16:20 and 16:37 entries: report the state under P-1/P-2; no requirement. |
| 23 Nov | **14:39 EMA (+30), 10:21 LR, 10:57 slow grind, 14:50 LR still admitted.** 06:45 EMA buy at R3: refused under P-1 is acceptable. |
| 4 Dec | 07:40–09:29 states unchanged (no exhaustion claim before 10:15). P-3: watching set when the state leaves trend; no automatic close. |
| 7–8 Dec | No new breakout or LR entries admitted. P-1: 8 Dec 11:06 refused is acceptable. Report 7 Dec 06:20 (+10.6) explicitly. |
| 14 Dec | **08:46, 08:47, 08:51, 11:21, 14:30 still admitted.** 19:25/19:45/20:10/20:45 round-number restarts do not happen (P-1). Consolidation recognised by about 19:15 with ST on (P-2). 19:38 EMA refused. 16:05 possible reversal still cancelled at 17:00 (no reversal trade). |
| 15 Dec | Momentum 07:00 refused (MN-1, already live). 00:48 slow grind (+10.5) still admitted. LSR unchanged. |
| All days | No automatic close on a state change. No reversal entry created by an exhaustion reading. Full suite passes. Live demo is the judge after deployment. |

## 12. Outstanding owner decisions

1. **D-A:** exempt strategies vs stopping exhausted continuation. The options are (i) keep C-1 and develop the 5-minute analyser (recommended), (ii) Phase 4 A-3 only, or (iii) reverse C-1.
2. **P-1:** approve or reject. If approved, decide the turn-level list: do round numbers count, and are "previous significant highs/lows" the previous day's high and low, or hourly/4-hour swings?
3. **P-2:** approve or reject the ST-2 change. If approved, how long without a new extreme counts as a failed extension? No number has been agreed.
4. **P-3:** the action when a continuation trade starts watching: (a) watch only, (b) emerging ladder from then on, (c) break-even if in profit, or (d) ladder for all continuation trades from entry.
5. **P-4:** keep E-3 off (recommended for now), or redefine "late" as arriving at R3/S3 while not in a proved trend. If redefined, decide whether there is a distance limit and which reference is used (static pivot or first breach).
6. **DX-04** (TEIC, CF, H100): disposition still undecided. This study found:
   - TEIC refuses the 18 Nov late losers but also a 23 Nov winner;
   - CF changes nothing;
   - H100 lengthens trends.
   None of them is an exhaustion control.
7. **M5 simplification S-A..S-E** (9 Dec): still outstanding; it bears on RC-7 (range days read as emerging).
8. **P2** (`ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`): confirm it stays off. The evidence again shows it costs trend winners.

**Nothing has been implemented.** Production remains `5b5019e` (PID 2229529) with the configuration in section 1.
