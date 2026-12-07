# Live review: Sunday 6 Dec 21:00 UTC to Monday 7 Dec 10:37 UTC (GBPUSD)

**Read-only review of live market behaviour and live trading.** No backtest, no optimisation, no development, no
production change. The production build is `1f9ca5c`: the restored configuration plus EMA_PULLBACK_TP100_LOCK and
STRUCTURE_OBSERVE.

**Sources:**
- `data/records/GBPUSD/trades.jsonl` and `decisions.jsonl`;
- `data/trade_manager/GBPUSD/decisions.jsonl` and `open_trades.json`;
- `data/orders/GBPUSD/orders.jsonl` (IG's deal confirmations and levels);
- `data/candles/GBPUSD/5m` and `1h`;
- `data/analyser/GBPUSD/state_changes.jsonl`;
- `data/structure_watch/GBPUSD/` (events, candles, daily report).

No separate IG session was opened, because trading was live. The IG figures are the confirmations IG returned to the
bot.

## Summary

- **No trade reached 40 pips.** The best unrealised profits were 28.2, 21.4 and 10.8 pips, all on the 08:40 candle,
  each confirmed from the 5-minute candles at the closing-side price. At that moment the three buys together were
  +60.4 pips (about £604). They realised +6.6 pips (+£66).
- **EMA_PULLBACK_TP100_LOCK did not apply.** Both EMA trades had the normal 30-pip take profit: there was no big-news
  day and no trend day. Not applying it was correct, and it has not yet had a live trade to act on.
- **One defect.** The Bollinger bounce 5m half close at the opposite band can never be carried out live. While it
  keeps being refused, the trade's management is frozen, which delayed its break-even (§3).
- **The structure recorder described the market better** for most of the session. It called "ranging" from 01:55
  while the analyser switched direction 15 times. It recognised the false breakout at 09:25, 35 minutes before the
  analyser ended "trend up".

## 1. Market classification

**What the price did (sell price):**

| Period (UTC) | Price |
|---|---|
| Sun 21:00 – Mon 08:00 | Held 12975–12998 for 11 hours |
| 08:00 – 08:40 | Rallied to 13020.5 |
| 08:40 – 10:00 | Fell back to 12991.7 |
| Since 10:00 | Around 12995–13000 |

**Chronological comparison:**

| Time (UTC) | Market Analyser | Structure recorder | Which matched price better |
|---|---|---|---|
| Sun 21:00 | Emerging down, then consolidation at 21:40 | Established down trend (hourly swings 13012.7 → 13010.5 and 12960.3 → 12917.3; protected by 13010.5) | Neither: price went sideways |
| 23:00 – 01:45 | Emerging up and down alternately, plus consolidation | Down trend and "temporary correction" alternately. These six switches followed the analyser's own calls | Neither |
| **01:55 – 08:20** | **12 more up/down switches inside about 20 pips**, consolidation at 05:15 and 07:05 | **Ranging, unchanged for about 6½ hours.** Range 12917.3–13012.7 from the hourly swings. Compression noted 05:05–05:25 and 07:45–08:05 | **Structure.** Price never left 12975–12998 |
| 08:20 | Trend up ("strong push", then "slow grind" at 08:35) | Still ranging. A single close above 13012.7 at 08:30 was not confirmed | Analyser registered the push about 20 minutes sooner |
| 08:40 | Trend up | **Breakout confirmed:** two closes above 13012.7 (13019.5) | Both up. The 08:40 candle was the high of the session |
| 09:00 and 09:10 | Trend up | Two single closes back below 13012.7, not confirmed | — |
| **09:20** (known at 09:25) | **Trend up, slow grind** | **False breakout:** two closes back inside. Range narrowed to 12972.8–13012.7 | **Structure, 35 minutes ahead.** Price fell to 12991.7 |
| 10:00 | Consolidation ("closed back below the 100 EMA: the up trend is over") | Ranging | Analyser caught up |
| 10:05 – 10:37 | Emerging up (rejection at a level) | Ranging | So far, ranging: 12995–13000 |

The recorder's own daily table for the UK day gives:
- structure: ranging 76%, temporary correction 10%, established down trend 8%, emerging trend 6% of candles;
- analyser: emerging trend 72%, trend 16%, consolidation 12%.

**Assessment:**
- **Range versus trend.** From 01:55 the recorder separated movement within the range from trends correctly.
- **Breakouts.** It confirmed the breakout at the top of the move and called the false breakout promptly.
- **Its weaknesses:**
  - Before 01:55, its "temporary correction" calls were driven by the analyser's switching, so they were as noisy.
  - The lower boundary was 95 pips away (12917.3) until 09:25, so only the top boundary was useful this morning.
- This is one morning of evidence. The recorder is observe-only: no part of trading reads it.

## 2. Trades

| | EMA pullback buy | EMA pullback buy | Level reversal buy | Bollinger bounce 5m sell |
|---|---|---|---|---|
| Reference | AB261207062042 | AB261207080239 | AB261207082220 | AB261207094038 |
| Opened (IG fill) | 06:20:42 at 12992.3 | 08:02:38 at 12999.1 | 08:22:20 at 13009.7 | 09:40:38 at 13003.3 |
| Analyser at entry | Emerging up | Emerging up | Emerging up (trend up from the 08:20 candle) | Trend up, slow grind |
| Structure at entry | Ranging, mid-range | Ranging (compression) | Ranging, **3 pips under the range top 13012.7** | Ranging, just after the false breakout |
| Stop / take profit | 12 (12980.3) / 30 (13022.3) | 12 (12987.1) / 30 (13029.1) | 23, set by the level-stop rule (12986.7) / 20 (13029.7) | 12 (13015.3) / 100 (12903.3) |
| Best unrealised | +28.2 at 08:40 | +21.4 at 08:40 | +10.8 at 08:40 | +10.5 on the 10:00 candle; the bot recorded 7.8 (§3) |
| Worst | −5.7 | −6.1 | −9.4 | −3.4 |
| How it was managed | No break-even, trail or lock. Take profit missed by 1.8 pips | Same. Take profit missed by 8.6 pips | No break-even or trail. Take profit missed by 9.2 pips | Half close at the opposite band, break-even from +6, take profit 100 |
| Protection that fired | None | None | None | Break-even at 10:05:02 (IG confirmed). The half close was refused about 40 times |
| Exit (IG level) | 09:40:41 at 13002.9 | 09:40:42 at 13002.9 | 09:40:43 at 13001.9 | Still open: +6.2 at 10:37, stop at break-even |
| Why it closed | A bounce sell opened at R3 13007.6 "with price moving slowly", and that rule closes every trade open the other way | Same | Same | — |
| Result | +10.6 (+£106) | +3.8 (+£38) | −7.8 (−£78) | open |
| TP100 lock | Not applicable (30-pip take profit); correctly not used | Not applicable; correctly not used | Not an EMA trade | Not an EMA trade |

Other decisions this morning:
- A second level-reversal buy at 08:25 was refused by the one-trade-at-a-time limit.
- Three bounce sells were refused at 09:18, 09:20 and 09:38 as "not at a significant level", before the fourth was
  allowed at 09:40.
- Three further bounce sells, at 09:50, 09:57 and 10:00, were refused by the one-sell-at-a-time limit.

**Why the open profit was given back.** In the restored configuration chosen on 6 Dec, no rule protects an EMA
pullback with a 30-pip take profit, or a level reversal, before its take profit:
- the emerging-trend stop ladder (EMERGING_LADDER) is off;
- break-even applies only to the Bollinger bounce 5m;
- the trail applies only to the bounce and the session strategies;
- the profit lock applies only to the slow grind and to EMA pullbacks with a 100-pip take profit.

After 08:40 nothing acted while price fell about 18 pips. The first exit to fire was the bounce rule at 09:40, and
that close protected the trades: by 10:00 the sell price was 12991.7, where the three would have stood at −0.6, −7.4
and −18.0 pips.

## 3. Findings and problems for the owner's review

1. **Defect: the Bollinger bounce 5m half close can never happen live.**
   - The 6 Dec restoration brought back the original behaviour of closing half at the opposite band
     (`trade_manager/manager.py` `band_close_share`).
   - The order sender still refuses any half close except for a range trade (`orders/sender.py` `close`: "only a range
     trade is closed by half, and only once"). It has done so since the 27 Nov execution-integrity fix.
   - From 09:43:50 to 10:04:44 the half close was asked for and refused about 40 times, every 30 seconds. The
     refusals happened inside the bot, and none reached IG.
   - Even working, it would have banked almost nothing: the band was reached at about +0.5, 3 minutes after entry,
     because the sell had entered almost on the opposite band.
2. **Knock-on effect: break-even was held back for about 15 minutes.**
   - After each refused close the trade manager puts the trade back exactly as it was before that price
     (`manager.py` `on_bar`, `_put_back`). That also discards each new best price.
   - Price was 7.3 pips up at 09:50 and 10.5 up on the 10:00 candle, but the stop only moved to break-even at
     10:05:02, after the band stopped being reached. The recorded best is 7.8, not 10.5.
   - It cost nothing today, because price never came back toward the stop. But while the refusals continue, the
     trade's management is frozen.
3. **No profit protection on EMA pullbacks with a 30-pip take profit, or on level reversals.** This is intended in the
   chosen configuration, not a malfunction. Today 60.4 pips of combined open profit came back to +6.6.
4. **The structure recorder described these trades' surroundings better than the analyser:**
   - All four trades opened while it said "ranging".
   - The level-reversal buy opened 3 pips under the range top, where its 20-pip target needed a breakout.
   - It recognised the failed breakout at 09:25, while the analyser called "trend up, slow grind" until 10:00. The
     give-back happened in that window.
5. **No discrepancy in the TP100 lock.** It correctly stayed off on both EMA trades.

Nothing was changed in production.
