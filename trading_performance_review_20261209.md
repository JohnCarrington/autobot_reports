# IG DEMO trading performance review — Wednesday 9 December 2026 (opening review)

Written 9 December 2026, about 05:45 UTC (UK time equals UTC in December), before today's trading hours (06:00–20:30 UK). Development is frozen: nothing here is a change. Every figure comes from the live records: `records/GBPUSD/trades.jsonl` (IG's deal confirmation prices), `records/GBPUSD/decisions.jsonl`, `orders/GBPUSD/orders.jsonl`, `market_context/GBPUSD/context_changes.jsonl` and the stored 5-minute candles. There are no replays, no simulated totals and no profitability backtesting. Owner closes (IG channels SYSTEM/WEB not at the stop or take profit) are kept out of the bot's results.

The price paths after refused ideas are given to show what the market did next for each named idea. They are not trades, they are not added up, and they are on the bid (a buy pays about 1.5 pips more).

## 1. Summary

1. **Results since the Market Intelligence programme went live** (Phases 1–4 at 8 Dec 11:24:45 UTC, consolidated release at 22:02:49): 3 bot trades, 0 winners, **−15.2 pips, −£152**. No open trades. Since the consolidated release: 1 trade (EMA pullback), −12.0 pips, −£120.
2. **Week to date** (Mon 7 Dec – now): 18 bot trades, 5 winners, **−114.2 pips, −£1,142**. Level reversal accounts for −94.5 of that (7 trades, 0 winners), all before the admission rules went live.
3. **There has been no clean trend since the programme went live.** Price drifted up from 12978 to 13024 in 15 hours (8 Dec 12:00 to 9 Dec 03:00) against the daily R1 barrier (Major 13010.5–13020.5). The range top 13010.9 broke and failed four times. There is not yet enough live evidence to say whether the programme has compromised trend trading. The evidence so far points neither way strongly, and is listed in §4.
4. **The trend strategies were only marginally profitable before the programme.** From 23 Nov to 8 Dec 11:24 the three trend strategies made +14.7 pips (+£147) over 33 trades: slow grind +38.2, EMA pullback −19.5, breakout −4.0. Over the whole live record from 9 Nov they made −205.2 pips. "Previously profitable" is true only of slow grind over the last two weeks, and only modestly.
5. **The main blocker of slow grind is the older 5-minute state table, not the new programme.** 15 of the 16 slow grind ideas since the programme went live were refused by the 5-minute analyser state ("emerging trend / consolidation / ranging does not allow slow grind"). Through the whole 15-hour drift the 5-minute state never once reached "trend up". It changed 34 times between emerging up, emerging down and consolidation. The hourly context called "established up trend" at 01:55 on 9 Dec.
6. **The programme's own trend refusals so far** (4 distinct ideas) were followed by a stop-sized loss in 2 cases and about breakeven in 2. None was a missed winner.
7. **The one admitted trend trade was entered at the top of the move and lost.** The EMA pullback buy at 03:05 was admitted the moment the regime turned TREND up. It was entered at 13025.1, 2.5 pips below its destination (Major 13027.6–13037.3), never went into profit (best −0.9) and was stopped at −12.0 at 05:40. It was entered overnight, which EMA pullback alone may do (EMA_PULLBACK_TRADING_HOURS=off).
8. **Range trading:** none of the range corrections RT-1 to RT-3 has yet had a market in trading hours to act in. Every RANGING period since 22:02 was overnight, and the four admitted range trade ideas were refused by the 06:00–20:30 trading hours. On 8 Dec, before RT went live, the Phase 4 band refused three bounce 5m buys in the lower half of the range. Price then rose 15–20 pips (§5).
9. **STP Structural, independent since 22:02:** no trade since. Its ideas were refused only by its own entry-zone rule (10 times, price outside 13007–13018) and by the trading hours (5 times). None was refused by a programme rule, as intended. Since it went live on 7 Dec 22:36: 3 trades, −3.6 pips, −£36.
10. **Phases 5 and 6 have taken no management action yet.** No premise trade has reached its destination.

## 2. Results (live, IG prices, bot exits only)

### 2.1 Since the programme went live (8 Dec 11:24:45 UTC)

| Opened (UTC) | Strategy | Side | Entry (IG) | Closed | How | Pips | £ | Best |
|---|---|---|---|---|---|---|---|---|
| 8 Dec 12:40 | Bollinger bounce 5m | buy | 12988.8 | 13:35 | the level exit: confirmed rejection at 12990.5 / 12992.5 | −1.4 | −14.00 | +5.3 |
| 8 Dec 20:18 | STP structural | buy | 13016.6 | 20:30 | the 20:30 UK close | −1.8 | −18.00 | +0.5 |
| 9 Dec 03:05 | EMA pullback | buy | 13025.1 | 05:40 | stopped at IG (13013.1) | −12.0 | −120.00 | −0.9 |
| **Total** | | | | | | **−15.2** | **−£152.00** | |

### 2.2 Week to date (Mon 7 Dec – now), by strategy

| Strategy | Trades | Won | Pips | £ |
|---|---|---|---|---|
| level reversal | 7 | 0 | −94.5 | −945 |
| breakout | 2 | 0 | −24.0 | −240 |
| STP structural | 3 | 1 | −3.6 | −36 |
| Bollinger bounce 5m | 3 | 1 | −0.6 | −6 |
| EMA pullback | 3 | 2 | +2.4 | +24 |
| range trade | 1 | 1 | +6.1 | +61 |
| **Total** | **18** | **5** | **−114.2** | **−£1,142** |

Only 3 of these 18 trades opened after the programme went live.

### 2.3 Reference: the trend strategies before the programme (live record)

| Period | EMA pullback | Slow grind | Breakout | Three together |
|---|---|---|---|---|
| 9 Nov – 8 Dec 11:24 | 32 trades, −158.1 | 30, −54.2 | 17, +7.1 | 79 trades, 22 won, **−205.2 pips (−£2,052)** |
| 23 Nov – 8 Dec 11:24 | 10, −19.5 | 15, +38.2 | 8, −4.0 | 33 trades, 13 won, **+14.7 pips (+£147)** |
| Since the programme | 1, −12.0 | 0 | 0 | 1 trade, −12.0 |

Bot exits only. Owner closes in the same windows are kept apart: for 9 Nov – 8 Dec, slow grind 6 trades +32.3, breakout 2 trades +16.9 and EMA pullback 3 trades −2.6.

## 3. What the market did

| UTC | Price (bid) | Hourly context / regime |
|---|---|---|
| 8 Dec 11:25 | 12989 | False breakout above 13007: **RANGING 12977–13007** |
| 12:00–15:00 | 12978–13003 | Range. The bottom was rejected at 11:55 and 12:10; the top was tested at 13:50, 13:55 and 14:20 |
| 15:00–16:00 | 12981 → 13010 | Rally to the range top (range re-drawn 12978.4–13010.9) |
| 16:00–20:30 | 13002–13018 | A slow drift into the daily R1 barrier. Breakout at 17:30, false at 17:40; breakout at 18:50 (**AT BARRIER up**) |
| 22:10–00:55 | 12999–13017 | False at 22:10, breakout at 23:05, false at 00:25, breakout at 00:55 |
| 9 Dec 01:55 | 13019 | Hourly **established up trend** |
| 03:00 | 13023 (high 13024.2) | Regime **TREND up**; destination re-planned to Major 13027.6–13037.3 |
| 03:10–05:40 | 13024 → 13013 | Fell back below the barrier |

This is a market trending slowly into a major barrier and failing to break it, with no clean trend. It does not test the trend strategies well.

## 4. Trend strategies: EMA pullback, slow grind, breakout

### 4.1 Generated, admitted, executed

| Strategy | Ideas (distinct) | Refused by the 5-minute state (old rule) | Refused by the programme only | Admitted | Executed |
|---|---|---|---|---|---|
| Slow grind | 16 | 15 | 1 (12:30 sell) | 0 | 0 |
| EMA pullback | 4 | 2 | 1 (19:20 buy) | 1 (03:05) | 1 |
| Breakout | 3 | 0 | 2 (14:30, 19:20 buys) | 1 (03:05) | 0: outside trading hours |

Where an idea carries both refusals, the old rule alone would have refused it before the programme existed.

### 4.2 The programme's refusals of trend ideas (all of them)

| Idea | Refusal | Next 3 hours (bid) |
|---|---|---|
| 8 Dec 12:30 slow grind sell 12979.1 | RANGING: a move within the range is not a trend | Never went 1 pip in profit; −12 reached at 13:05. **Correct refusal** |
| 14:30 breakout buy 13000.3 | RANGING: continuation waits for a confirmed breakout | Fell to −18.8 first (−12 at 15:00), then recovered. **Correct refusal**: it would have been stopped |
| 19:20 breakout buy 13014.4 | AT BARRIER up: continuation waits until the journey continues through | Best +4.0; −9.7 overnight; at the 20:30 close about +1.7 before spread. **Neutral** |
| 19:20 EMA pullback buy 13016.1 | the same | Best +2.3; at the 20:30 close about 0. **Neutral** |

### 4.3 The six questions

| Question | Finding so far |
|---|---|
| Legitimate trend entries refused by the new admission rules | **None found.** Of the four, two would have been stopped and two were about breakeven. |
| Delayed recognition of genuine trends | **Yes, but by the older 5-minute state.** It never reached "trend up" during the 15-hour drift, so it blocked 15 of 16 slow grind ideas. The 16:15–17:15 slow grind buys (13007.7–13009.0) were blocked by both the old rule and RANGING; price was 7–8 pips higher at the 20:30 close. The hourly layer called the established trend at 01:55, after most of the move. |
| Continuation opportunities missed at structural destinations | Four times between 17:30 and 00:55 the barrier rule held trend entries back at 13010.5–13020.5. The journey went through only at 03:00. The one entry admitted there, at the high, lost. In this market the wait **avoided** losses rather than missed continuation. One episode, not a verdict. |
| Premature closure of profitable trend trades | **None.** No trend trade was in profit after the programme went live. |
| Failure to re-enter a healthy trend | **Not testable yet**: no healthy trend. |
| Profits surrendered unnecessarily | **None in trend trades.** In range trading, the 12:40 bounce buy reached +5.3 and was closed at −1.4 by the older level exit (§5). |

### 4.4 Technically correct, not effective: the 03:05 EMA pullback

Every rule did what it was approved to do. The regime turned TREND up on the destination re-plan, so the barrier refusal no longer applied. The idea passed the EMA rules and was entered at the open past its trigger. Phase 5 recorded a journey premise with destination 13027.6–13037.3. Even so:
- the entry (13025.1 at IG) was 2.5 pips from the first destination, with a 12-pip stop and a 30-pip target;
- it came on the breakout candle at the high of a 46-pip, 15-hour drift;
- it was entered at 03:05, in thin overnight trading, which EMA pullback alone may do.

The trade never went into profit and lost £120. This one case is recorded under outstanding issues (OI-PERF-2), not acted on.

## 5. Range trading

**RT-1 to RT-3 (live since 22:02):**
- No RANGING period has fallen inside trading hours yet (RANGING 22:10–23:05 and 00:25–00:55).
- The range trade was admitted four times, at 02:10, 03:55 and 04:15 (and once more), and refused each time by the safety check "outside the trading hours 06:00 to 20:30 UK". Admission was not the obstacle.
- First live RT-3 case: at 22:55 a range trade sell at 13006.6, the candle after the 22:50 top rejection, was refused because it was "below the rejection line 13007.5". Price then went to −13.6 against it first, so the refusal was **correct**. (It would also have been outside the trading hours.)
- RT-1 (the edge rule replacing the 5-minute state table) has not yet decided an in-hours idea.

**8 Dec, under Phase 4 before RT** (range 12977–13007/13011):
- Bounce 5m and range trade ideas in trading hours were refused mainly by the older 5-minute state table: 98 of about 110 bounce 5m idea records cite it. This is the problem RT-1 was built to correct.
- The Phase 4 band alone refused three bounce 5m buys in the lower half of the range, at 12:50 (12989.1), 13:00 (12990.9) and 13:45 (12992.1). They were "past the band at the bottom", about 10 pips above the rejected bottom zone. Price then reached +15.5, +20.4 and +19.2 (bid), with +12 coming before −12 each time. **These are missed range opportunities**: one position, since only one bounce trade can be open.
- The band also refused level reversal sells in the upper half, at 11:45–11:55 and 14:45–15:00. One (11:45) reached +12 first; the other five reached −12 first. **These refusals were correct.**
- The one bounce trade taken (12:40 buy 12988.8) was right about direction. It was closed at 13:35 at −1.4 by the older level exit ("a confirmed rejection at 12990.5 / 12992.5"), 50 minutes before price reached 13003. This is an existing exit rule, not the programme.

**Range trading's effectiveness is not yet measured.** The corrections have not had a trading-hours range to act in.

## 6. STP Structural (independent of the programme since 22:02)

- **Since the consolidated release:** no trade. STP issued live ideas on both sides as price moved through its zones.
- **Refused only by its own rules and the account-wide controls:**
  - 10 times by its mandatory entry zone (price outside 13007–13018 at the trigger, for example 01:01, 01:15, 01:41, 01:57, 02:39, 02:55, 03:00, 03:05, 04:46, 04:51);
  - 5 times by the trading hours.
- **No refusal by any Market Intelligence or RT rule since 22:02**, as P-STP-IND requires. Before 22:02 it was still under P4-Q1 and 6 of its sells were refused by the regime. In 5 of those 6, price went to −12 first.
- **Live record since it went live** (7 Dec 22:36):

  | Opened | Side | Pips | £ | Exit |
  |---|---|---|---|---|
  | 8 Dec 07:45 | sell | −16.0 | −160 | stopped |
  | 8 Dec 09:22 | buy | +14.2 | +142 | take profit |
  | 8 Dec 20:18 | buy | −1.8 | −18 | 20:30 close |
  | **Total** | | **−3.6** | **−£36** | |

  Three trades are too few to judge.

## 7. Technical correctness against trading effectiveness

| Area | Technically correct? | Effective in live trading so far? |
|---|---|---|
| Programme admission of trend ideas | Yes: each refusal matches the approved rule | Neutral to protective in 4 cases (2 avoided stops); no winner missed |
| Barrier / journey wait (Phase 4/6) | Yes | Held entries through a failing barrier; the one admitted on confirmation lost −12 |
| 5-minute state table (older rule) | Yes, as built | **Ineffective in this market**: never recognised the slow up trend; blocked almost every slow grind and range idea |
| Phase 4 band in ranges | Yes | Mixed: correct on the upper-half sells, missed the lower-half bounce buys (one +15–20 move) |
| RT-1 to RT-3 | Yes on the one live RT-3 case | Not yet measured: no in-hours range |
| Phases 5/6 management | Not exercised | Not exercised |
| STP independence | Yes: no programme refusal since 22:02 | No trade since; 3 trades in total, −3.6 |
| Trading hours | Yes | Blocked all overnight range ideas, but let the overnight EMA pullback through (by setting) |

Passing tests has not shown profitability. Since the programme went live the bot is −15.2 pips, on three trades.

## 8. Outstanding issues (recorded only; nothing implemented)

| ID | Issue | Evidence |
|---|---|---|
| OI-PERF-1 | The 5-minute state table fails to recognise a slow trend. It blocked 15 of 16 slow grind ideas during a 46-pip drift; the hourly layer called the trend. RT-1 corrects this only inside RANGING. | §4.1, §4.3 |
| OI-PERF-2 | A trend entry admitted at confirmation, at the barrier high, 2.5 pips from its destination, overnight. One case. | §4.4 |
| OI-PERF-3 | The Phase 4 band at the range bottom refused the lower-half bounce buys before a +15–20 move. One episode, before RT. | §5 |
| OI-PERF-4 | The older level exit closed a correct bounce buy at −1.4 before its move. One case. | §5 |
| OI-PERF-5 | EMA pullback may trade overnight while every other strategy is held to 06:00–20:30 (owner setting EMA_PULLBACK_TRADING_HOURS=off). | §4.4 |

These stand with RT-OI-1, RT-O1, OI-START, OI-LIVE-1, OI-NGINX, OI-STREAM and OI-RECORDER from the freeze. Each would need your explicit approval before any work.

## 9. Still to come today

- Today's 06:00–20:30 UK session is the first full trading session of the consolidated release. It is the first chance to see RT-1/RT-2/RT-3 decide in-hours range ideas, Phase 5/6 management act, and STP Structural trade independently.
- I will add the day's trades, refusals and price paths to this report after the 20:30 close, in the same form.
