# STP on 10 December: reconciliation with the broker, and why the afternoon beat the morning (11 December 2026)

**Sources**
- **Broker results:** IG DEMO's activity and transaction history. I fetched them read-only on 11 Dec at 05:03 UTC, through the price service's own IG login (`orders/ig_records.py`).
- **Live ledger and journals:** the trade ledger (`trades.jsonl`), the order journal (`orders.jsonl`) and the decision journal (`decisions.jsonl`).
- **Replay figures:** taken from report efbb64c and labelled as replay wherever they appear.

All times are UTC, which is UK time in December.

## 1. Today's status (Friday 11 December, 05:10 UTC)

| Check | Result |
|---|---|
| Deployed commit | 5f7365f (deploy-23nov), autobot-prices PID 2004286, running since 10 Dec 10:29:19 |
| Account | IG DEMO (`IG_ACC_TYPE=DEMO`) |
| Trading switch | `TRADING=on`; status file: trading on, not paused |
| STP settings | `STRATEGY_STP_STRUCTURAL=on`; `STP_SPREAD_AWARE_EXITS`, `STP_SINGLE_TARGET_PROTECTION` and `STP_BREAK_EVEN_STEPPING` all on; `STP_AUTHORISES_ENTRIES=off` (Stage B gate off; STP structural trades on its own) |
| Candles | 5-minute candle stored at 05:00:00; ticks flowing |
| Planner | analysis written at 05:10:05, current and fresh. No live opportunity: the overnight SELL -147 completed at 02:40 |
| Order sender and IG session | the read-only IG check at 05:03 answered: activity, transactions, positions and funds |
| Broker vs local positions | none open at IG; none open locally |
| Before 06:00 | the order records show "safety refused: outside the trading hours 06:00 to 20:30 UK". This is expected and normal |

**Verdict:** the execution path is healthy and waiting for a qualifying signal. Today there is no broker-confirmed STP fill yet; trading hours open at 06:00 UK. No restart was needed and none was made.

## 2. STP activity on 10 December

### Orders at the broker

| | STP structural |
|---|---|
| Submitted to IG | 2 |
| Accepted | 2 |
| Rejected by IG | 0 |
| Filled | 2 |
| Fills recorded under another strategy label | none: no other order carried an STP key |
| Refused before sending: outside trading hours | 4 |
| Refused before sending: trigger outside the entry zone | 17 |

The two fills:

| Deal | Opened | Direction | IG fill | IG close | Pips | £ | STP key |
|---|---|---|---|---|---|---|---|
| DIAAAAY3GRHYGBN | 07:46:19 | BUY | 13035.3 | 13019.1 (stop, 08:07:39) | −16.2 | −162 | -137#t1 |
| DIAAAAY3GT6BCAE | 08:30:31 | BUY | 13017.4 | 13016.0 (break-even step stop, 08:52:22) | −1.4 | −14 | -130#t3 |

STP did place trades on 10 Dec. The impression that it did not probably comes from the dashboard's STP tab:
- The tab shows planner recommendations only; it never shows fills.
- Its "authorises" flag follows `STP_AUTHORISES_ENTRIES`, which is off, so every row reads as not authorising.

The STP structural strategy trades on its own regardless of that flag. This is a presentation gap, not an execution fault. I did not change it; it is a separate decision.

### Replay compared with live

The replay is report efbb64c, baseline, cutoff 12:40.

| Trade | Replay | Live (broker) | Difference |
|---|---|---|---|
| 1st: -137 BUY | idea 07:45; fill 13035.0 (modelled: trigger 13033.2 + spread + 0.3); stop 15.7 → **−15.7** | idea 07:46:18 within the 07:45 candle; quote 13033.7/13035.2; fill 13035.3; stop 13019.1 → **−16.2** | −0.5: the real fill was 0.3 worse, and the stop distance was measured from the real quote |
| 2nd: -130 BUY | idea 08:30; fill 13017.8; break-even step put the stop at the fill → **0.0** | idea 08:30:29; fill 13017.4. Break-even was due at 13017.4, but IG's 4-point minimum stop distance only allowed 13014.4 → 13016.0 → **−1.4** | −1.4: the replay does not model IG's minimum stop distance |

**First point of divergence:** the replay and live made the same decisions (same two trades, same directions, same opportunities and same refusals). They first differ at the fill price of the 07:45 trade, where the replay's modelled fill was 0.3 pips better than IG's. The second trade differs at the break-even stop, because of IG's minimum stop distance.

### Every distinct opportunity, followed from the planner to the order sender

Repeated evaluations of the same recommendation are grouped. "First decisive reason" is the first rule that stopped the opportunity from trading.

| Opportunity | Direction and entry zone | Live window | Evaluations | Outcome and first decisive reason |
|---|---|---|---|---|
| -137 | BUY 13027.6–13037.3 | 00:30–12:00, then BROKEN | 00:56, 01:50: ask 13042.9 / 13042.6, above the zone. 02:31–05:10: four triggers refused by the trading-hours rule. 06:05: ask 13038.0, 0.7 above. 06:36: ask 13039.4 | **Filled at 07:46 (−16.2).** Earlier triggers: ask above the zone, or before 06:00 |
| -130 | BUY 13007–13018 (from 9 Dec) | ACTIVE until it broke at 14:00 | **Filled at 08:30 (−1.4).** Then 08:51, 08:55, 09:00, 09:11, 09:16, 09:25, 12:15, 12:21, 12:25, 13:20 and 13:26 were refused: ask 13020.7–13032.8, above the zone | Price had already left the zone when the watcher triggered (late trigger) |
| -138 | BUY 13035.6–13044.4 | 01:00–05:00 | no trigger matched this zone | broke at 05:00; invalidated at 11:00 |
| -139 | SELL 13035.6–13044.4 | 04:00–04:25 | none | completed at 04:25, before trading hours |
| -140 | BUY 13024.2–13027.6 | 05:00–05:10 | none | invalidated: destination reached before entry |
| -141 | SELL 13023.8–13027.6 | 08:00–08:10 | none | invalidated: destination reached before entry |
| -142 | BUY 13023.8–13027.6 | 08:10–09:30 | its zone was among those at the 08:30 fill, but the fill was keyed to -130 | completed at 09:30 |
| -143 | SELL 13013.9–13020.5 | 12:00–12:10 | none | invalidated: destination 13012.7 reached at 12:05, before entry |
| -144 | BUY 13013.9–13020.5 | 12:10–12:20 | none | completed at 12:20 |
| **-145** | **SELL 13002.5–13012.7** | issued 13:00, ACTIVE 13:10, **COMPLETED 13:35** | **no evaluation** | The watcher's SELL rejections either came before -145 existed (trigger at 13:00), or triggered after it had completed (14:00). Its destination 13000.5 was reached on the 13:30 US CPI candle, while IG's spread was 16 points. **Rule:** a candidate needs a live STP SELL zone matching the setup's pierced zone at the trigger (`strategies/stp_structural/strategy.py`, `on_candle`) |
| **-146** | **SELL 12990.5–13000.5** | issued 14:00, ACTIVE 14:10, completed 19:25 | 14:35: bid 12969.1, 21.4 below the zone. 14:58: bid 12952.6, 37.9 below | **Late trigger.** The rejection candle was 14:15–14:25 and the confirmation 14:30, by which time price had already fallen through the zone. **Rule:** the entry zone is a mandatory execution boundary (`outside_zone`, D-8 design); price is not chased |

**The afternoon SELLs, read-only trace of the watcher (production code, candles and planner journal):**
- At 14:00 the watcher triggered SELL setups at 12996.6–12998.1. Those prices were inside -146's future zone.
- At the 14:00 trigger no STP SELL zone was live: -145 completed at 13:35, and -146 first appeared in the engine's state at 14:05.
- The setups had pierced -145's edges, not -146's, so no candidate was raised.
- These were the only afternoon SELL triggers at an executable price. Price then fell to 12930.

**Root cause.** No execution, configuration or broker fault. Every STP opportunity that did not trade was refused by an approved rule:
- the trigger arrived after price had left the entry zone (mandatory boundary, no chasing): -137 early, -130 from 08:51, -146;
- the opportunity had completed or been invalidated before the watcher confirmed: -141, -143, -145;
- the trigger fell outside trading hours: -137 between 02:31 and 05:10.

The trace reproduces production's live refusals exactly (13:20, 13:25, 14:35, 14:55).

**Possible rule changes, left for a separate decision.** Two rules decided the afternoon:
- a SELL setup's zone must be live at the moment of the trigger, with no handover from a completed zone to its successor;
- the late-trigger boundary.

## 3. Morning compared with afternoon: broker results, all strategies

Trades are grouped by entry time: before 12:00 UK, and from 12:00 UK. The session runs to the 20:30 close. IG shows no partial closes on 10 Dec: each position opened and closed at size 10 in one deal. Pips are IG's levels (£ ÷ 10).

| Half | Trades | Wins | Losses | Break-even | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|
| Morning (before 12:00) | 4 | 0 | 4 | 0 | 0.0 | 41.6 | **−41.6** |
| Afternoon (from 12:00) | 11 | 7 | 4 | 0 | 121.4 | 49.8 | **+71.6** |
| Afternoon without the 14:30 slow-grind SELL | 10 | 6 | 4 | 0 | 99.3 | 49.8 | **+49.5** |
| Whole day | 15 | 7 | 8 | 0 | 121.4 | 91.4 | **+30.0** |

- **Morning trades:**
  - breakout SELL 07:20, 13027.3 → 13039.3: −12.0;
  - STP BUY 07:46: −16.2;
  - STP BUY 08:30: −1.4;
  - breakout SELL 11:25, 13023.4 → 13035.4: −12.0.
- **Afternoon trades:**
  - EMA pullback SELL 12:48: −12.0 (stopped by the CPI spike);
  - EMA pullback SELL 13:36: +23.4;
  - EMA pullback SELL 14:00: +9.5;
  - **slow grind SELL 14:30, 12978.1 → 12956.0: +22.1**;
  - EMA pullback SELL 14:32: +19.0;
  - slow grind SELL 14:56: +9.7;
  - EMA pullback SELL 15:46: +9.8;
  - Bollinger bounce 5m BUY 16:19: −4.8;
  - level reversal BUY 16:19: −26.9;
  - EMA pullback SELL 17:26: +27.9 (held to the 20:30 close);
  - Bollinger bounce 5m SELL 20:08: −6.1.

The afternoon beat the morning by 113.2 pips. The 14:30 slow-grind SELL accounts for 22.1 of that (about 20%). Without it the afternoon was still +49.5.

**Why the afternoon was better:**
1. **Market direction and follow-through (the main cause).**
   - From 06:00 to 12:00 the bid ranged between about 13016 and 13046, with two-way swings. The breakout SELLs and the support-zone STP BUYs were all stopped inside that range.
   - After the 13:30 US CPI release, price spiked to 13036.6 and then fell about 105 pips, to 12907 by 20:00, with shallow pullbacks.
2. **Strategy mix, which follows from the market.**
   - The trend strategies (EMA pullback and slow grind) only qualify in a directional market. They made no trades in the morning. In the afternoon they made 8 SELLs: 7 wins, 1 loss, +109.4 pips.
   - Counter-trend entries lost in both halves. In the afternoon, the 16:19 bounce and level-reversal BUYs and the 20:08 bounce SELL lost 37.8 pips between them.
3. **Entry timing.**
   - The afternoon winners entered on pullbacks in the direction of the fall.
   - The one trend loss, the 12:48 EMA pullback SELL, was entered before the CPI release and was stopped by the release spike.
4. **Exits limited the gain; they did not create it.**
   - The profit lock ("back to 10 up after 15 up") closed most winners between +9.5 and +23.4 while the move ran about 100 pips.
   - Only the 17:26 trade was held to the 20:30 close (+27.9).

## 4. Changes

None. I found no execution, configuration or reporting defect that caused the discrepancy, so nothing was built, deployed or restarted. These items are for the owner to decide:
- (a) the dashboard STP tab could show STP structural fills and refusals against each recommendation;
- (b) whether a SELL setup should carry over from a completed zone to the next zone in the same direction (the -145 → -146 handover);
- (c) the replay could model IG's minimum stop distance for break-even steps.
