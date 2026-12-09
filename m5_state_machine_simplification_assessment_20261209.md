# The 5-minute state machine: how it can be simplified (assessment)

**Requested by:** the owner, 9 December 2026, after the 05:05–10:10 "emerging trend". Written by autobot-28.

**Scope:** assessment only.
- No code, parameter, rule, switch or deployment change.
- No profitability testing.
- Variants were tried as read-only scripts, outside the product, on the real stored candles, looking at states only.

**Evidence:**
- **Replays:** the analyser's own weekly replay over 2 November – 9 December (7,904 five-minute candles; 4,786 in trading hours, 06:00–20:30 UK), with production's switches.
  - With the same switches, the replay reproduces today's 21 live state changes exactly.
- **Live records:** the decision records (every idea and its refusal reasons) and the trade journal.

## 1. Summary

1. **The machine has five states, but in practice it has three.**
   - In trading hours it reads:
     - emerging trend 53% of the time;
     - consolidation 24%;
     - trend 19%;
     - ranging 2.7%;
     - possible reversal 0.5%.
   - Ranging and possible reversal hardly occur. When ranging does occur, it is followed by much the same price behaviour as consolidation.
2. **"Emerging trend" is the dominant state, and its direction tells us nothing.**
   - Over the next two hours, price after "emerging trend up" or "emerging trend down" behaves exactly like price at any random moment. This holds at 1, 2 and 3 hours.
   - Only 51 of 586 emerging trends (9%) became a trend.
   - 187 ended by flipping straight into an emerging trend the other way.
3. **"Trend" does carry information.** After "trend up", a 10-pip rise in the next 2 hours was twice as common as at a random moment: 37% against 18%. "Trend down" carries less, but some. "Consolidation" is followed by quieter markets.
4. **The state table's refusals fall mostly on that uninformative state.** These are live ideas refused by the state table and by nothing else, 2 November – 9 December:

   | Strategy | Ideas refused | Refused in "emerging trend" |
   |---|---|---|
   | Bollinger bounce 5m | 420 | 293 |
   | range trade | 387 | 213 |
   | slow grind | 264 | 126 |
   | EMA pullback | 160 | 62 |

5. **Local rule changes move the problem; they do not remove it.** The trend proof can only grow out of an emerging trend. So ending emerging trends sooner also means recognising fewer trends (§5).
6. **The simplification that fits the evidence is in what the state means to the strategies, not in the analyser's internals.**
   - Strategies would be gated by **"proven trend (direction, type)"** against **"no proven trend"**.
   - "Emerging trend" stays inside the analyser, as the stage before the trend proof.
   - Separately, removing the code paths that are switched off in production simplifies the code with no change in behaviour.
7. **There are two state systems, and they disagreed all morning.** The 5-minute machine and the hourly market regime both gate strategies.
   - The hourly regime read **TREND up 03:05–07:00** and **CORRECTION up 07:00–07:55** while price fell from 13016 to 13000. It read RANGING only from 10:00.
   - Which timeframe has the final say on "trend or range" for admission is the larger simplification question.

## 2. What the machine is today

**Code and settings:**
- `analyser/states.py` (620 lines), `analyser/features.py` and `analyser/market_state.py`.
- **Five states.**
- **About 17 ways to change state:**
  - starting: a level rejection, a breakout of consolidation, a breakout of the range;
  - in an emerging trend: a flip, the cancel rule, the consolidation reading, the trend proof, fading;
  - in a trend: its type changing, a possible reversal, running out of steam, the 100 EMA exit, turning into a range;
  - possible reversal: its trigger, or back to the old trend;
  - the two readings: consolidation and ranging.
- **25 settings** under `[market_states]`.
- **Analyser switches:**
  - `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`, `ANALYSER_TREND_HOLDS_TO_100EMA` and `ANALYSER_SLOW_TREND`: **all off in production**. Their code paths do not run.
  - `ANALYSER_USES_HOURLY`, `ANALYSER_GOVERNS_ALL` and `TREND_STILL_GOING` are set to on in production's `.env`, but **no code reads them**: they are leftovers from earlier builds.

**Who uses the state:**

| Consumer | What it uses |
|---|---|
| The state table (`strategies/common.py`, `ALLOWED_IN`) | Admission for slow grind, EMA pullback, breakout, range trade, Bollinger bounce 5m and level reversal |
| Breakout (`strategies/breakout`) | Its setup *is* the analyser's change from consolidation or ranging into an emerging trend |
| Safety rule 9 (`safety/rules.py`) | The trend direction (emerging trend or trend), possible reversal, and "against a strong push" |
| The emerging-trend ladder and rule 3 counter-trend tiring | `EMERGING_LADDER` and `COUNTER_TREND_TIRING`, both off |
| The market context (`analyser/context.py`) | Reports the 5-minute state, and reuses the consolidation reading |
| The structure recorder (`structure_watch/recorder.py`) | Reuses the consolidation reading |
| STP structural | Nothing (D-10) |

## 3. What it does in practice (2 November – 9 December, production switches)

**State changes by rule, all hours:**

| Count | Rule |
|---|---|
| 224 | a level rejection starts an emerging trend |
| 187 | a level rejection the other way flips an emerging trend |
| 187 | an emerging trend is cancelled (closes back past the level, or back inside the bands) |
| 155 | an emerging trend settles into consolidation |
| 145 | a breakout of consolidation |
| 57 / 33 | consolidation to ranging / ranging to consolidation |
| 51 | the trend proof |
| 28 | the trend's type changes |
| 18 / 17 | possible reversal / its trigger |
| 16 / 15 / 2 | a trend runs out of steam / the 100 EMA exit / turns into a range |
| 13 | a breakout of the range |
| 4 | fading (24 quiet candles) |

**Durations:**

| State | Episodes | Median length | Longest |
|---|---|---|---|
| emerging trend | 586 | 4 candles (20 min) | |
| trend | 80 | 10 candles | |
| consolidation | 399 | 4 candles | |
| ranging | 72 | 4 candles | |
| possible reversal | 18 | 1 candle | |

- **Unbroken emerging-trend stretches** (direction flips included): 24 lasted 3 hours or more and 4 lasted 5 hours or more. Today's 05:05–10:10 is one of them: 61 candles with 3 flips.

## 4. Does each state carry information?

The measure is what price did over the next 2 hours, at each trading-hours candle. It is a description, not a rule.
- **UP / DOWN:** the close 2 hours later is at least 10 pips away, that way.
- **FLAT:** price never moved 10 pips either way.
- **MIXED:** otherwise.

| State | n | UP | DOWN | FLAT | MIXED |
|---|---|---|---|---|---|
| **any candle** | 4,762 | 17.7% | 25.5% | 20.4% | 36.4% |
| emerging trend up | 1,290 | 18.8% | 26.4% | 21.0% | 33.8% |
| emerging trend down | 1,241 | 18.2% | 26.8% | 17.4% | 37.6% |
| trend up | 339 | **36.6%** | 24.2% | 11.8% | 27.4% |
| trend down | 585 | 16.4% | **30.1%** | 8.9% | 44.6% |
| consolidation | 1,155 | 10.9% | 21.4% | **31.9%** | 35.8% |
| ranging | 127 | 15.0% | 20.5% | 17.3% | 47.2% |

**The same picture at other horizons:** 1 hour with 6 pips, and 3 hours with 15 pips.
- Both emerging-trend directions match "any candle".
- "Trend up" is the most informative state.
- Consolidation is the quietest.
- Ranging is no quieter than average.

**Caveats:**
- The period drifted down overall: DOWN is more common than UP at any random moment.
- "Possible reversal" is too rare to measure (25 candles).

## 5. Simplifications tried (states only, the same candles)

| Variant | What changes | Effect | Verdict |
|---|---|---|---|
| **V1** | An opposite level rejection *ends* an emerging trend, to consolidation or ranging, instead of flipping it. This removes a rule. | Emerging falls from 53% to 46% of the time. Trend calls fall from 52 to 46. Trend states slightly more informative ("trend up" followed by UP 40%). Today: consolidation 07:00–07:15, 08:45–09:25 and 09:35–10:00. | Modest help. Costs some trend calls. |
| **V4** | Level rejections never start or replace an emerging trend; only breakouts do. | Trend calls collapse from 52 to 19. "Trend up" becomes uninformative (UP 18%). | **Breaks trend recognition.** Rejected. |
| **V6** | The six-part consolidation reading replaced by one test: the last 12 candles within 10 pips (or 15). | State changes rise from 1,153 to 1,377 (or 1,824). Trend calls fall to 49 (or 36). The state flickers every 10 minutes this morning. | Not on its own. |
| **V1+V6** | Both. | Trend calls 43 (or 33), more churn. | No. |

**The lesson.** The states depend on each other:
- an emerging trend is where the trend proof's extreme and failed bounce are tracked;
- an emerging trend's lifetime depends on the consolidation reading.

So shortening the emerging trend to free strategies also stops trends from being recognised. Patching its exits trades one fault for another. This is why the analyser has gathered switch after switch since November.

## 6. What could be simplified (options for the owner; nothing built)

**S-A. Remove what does not run (no change in behaviour).**
- Delete the code paths of the four analyser switches that are off in production (`TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`, `ANALYSER_TREND_HOLDS_TO_100EMA`).
- Also `ANALYSER_SLOW_TREND`, if ST-1/ST-2 is not adopted. It made no difference on 9 December.
- Delete the three dead `.env` lines.
- Result: fewer branches, a smaller `docs/ANALYSER.md` and tests, and no change in behaviour.

**S-B. Two levels for the strategies: "proven trend" or "no proven trend" (the main simplification).**
- The analyser's internals stay as they are, including "emerging trend", which the trend proof needs.
- The state table stops treating "emerging trend" as a market of its own: it counts as **no proven trend**, like consolidation, ranging and possible reversal.
- Grounds: its direction carries no information (§4), while "trend" does.
- Per strategy (the second column is the owner's choice where a choice exists):

| Strategy | Today | Under S-B | Live ideas whose state check changes (2 Nov – 9 Dec) |
|---|---|---|---|
| slow grind | trend, its direction | **unchanged** | none; the 08:15–09:25 buys stay refused, consistent with §4 |
| range trade | ranging only | **no proven trend** (still subject to the regime's RANGING rules, RT-1 to RT-3) | 284 refused in emerging trend or consolidation would pass, 6 of them this morning (05:30, 06:05, 07:00, 07:05, 08:00, 08:05); 103 refused in trend stay refused |
| Bollinger bounce 5m | trend against it, possible reversal | (a) unchanged, or (b) also no proven trend | (b): 404 refused in emerging trend, consolidation or ranging would pass, 16 this morning |
| EMA pullback | emerging trend or trend, its direction | (a) **trend only** (stricter), or (b) unchanged | (a): 39 ideas allowed today in emerging trend would be refused (20 of its trades were opened in emerging trend) |
| breakout | emerging trend or trend, its direction | its setup is the analyser's breakout change: **keep it**; refuse only a breakout against a proven trend | essentially none (59 of its 64 allowed ideas were in emerging trend, by construction) |
| level reversal | every state but consolidation | unchanged | none |
| safety rule 9 | the trend direction from emerging trend or trend | (a) unchanged, or (b) from a proven trend only | not measured |

**S-C. Merge ranging into consolidation**, as one "no direction" state inside the analyser.
- Ranging covers 2.7% of the time and is not quieter than average (§4).
- What changes: the breakout-of-range rule (2 closes) and consolidation's (1 close) become one rule. Under S-B the range trade's permission would not depend on it.
- Not replayed yet.

**S-D. Fold "possible reversal" back into the trend it interrupts.**
- It covers 0.5% of the time, 18 times in five weeks, with a median of one candle.
- Its users are the Bollinger bounce 5m and rule 9. Low value; the owner's choice.

**S-E. One authority for "trend or range".**
- The 5-minute machine and the hourly regime both gate strategies. They disagreed throughout this morning (§1, point 7).
- RT-1 already hands the rejection strategies to the regime when it reads RANGING. C-1 already takes the trend strategies away from the regime.
- Settling which layer decides admission for which strategy family would remove the overlap. This is a design decision and is not quantified here.

## 7. This morning, under the options (state check only, not outcomes)

| Option | Effect, 05:05–10:10 |
|---|---|
| S-A | No change. |
| S-B | The six range-trade ideas pass the state check; each would still need the regime's rules and the account-wide rules. The Bollinger bounce 5m ideas pass only under (b). The four slow grind buys stay refused. |
| V1, if wanted as well | The flat 08:45–10:00 period reads mostly as consolidation, not as emerging trend down. |

## 8. Caveats

- **The two-hour measure is hindsight and descriptive.** It says whether a state's label matches what price did next. It is not a trading result.
- **The live refusal counts span several builds,** whose switches changed over November. The replays all use today's production switches.
- **The variants are read-only scripts** on the stored candles. None is in AutoBot's code.

## 9. Decisions for the owner

1. **S-A:** remove the dead code and `.env` lines (no behaviour change)?
2. **S-B:** gate strategies on proven trend / no proven trend? If yes, the per-strategy choices in §6: Bollinger bounce 5m (a or b), EMA pullback (a or b), rule 9 (a or b).
3. **S-C / S-D:** replay these before deciding?
4. **S-E:** which layer, 5-minute or hourly, has the final say on "trend or range" for each strategy family?
5. **ST-1/ST-2:** keep on hold, or withdraw? It did not change today, and S-B covers the slow-trend case differently.
