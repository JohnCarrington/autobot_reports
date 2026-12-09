# STP structural: exit corrections design, 9 December 2026

**Status: design for approval. Nothing is built, and no code, settings or trades are changed.**

This design answers the owner's brief of 9 December 2026. It covers three corrections that come out of this morning's two
investigations:
- `stp_structural_sell_loss_20261209.md` (the 06:22 SELL);
- `stp_structural_buy_review_20261209.md` (the 07:07 BUY).

The two trades are the functional acceptance cases.

**Scope (owner):**
- No change to STP's analysis, recommendations, entry zones or entry method, and no new entry restrictions.
- No change to other strategies.
- No backtesting or parameter optimisation.
- No interference with the ST-1/ST-2 deployment. This design touches only STP structural's exits and its stop moves,
  not the analyser.

Times are UTC (the same as UK time in December). Prices are in IG points: 1 pip = 1 point.

## 0. The BUY's final records

The 07:07 BUY is **still open** at the time of writing (11:33 UTC).
- The half close (5 at 13010.9, +£13.50) is final.
- The rest (5) has its stop at break-even (13008.2) and its take profit at 13035.5.
- The highest bid since entry is 13029.8 (09:30), and the bid was 13016.9 at 11:25.
- This section will be completed from its closing records when the rest closes: at the take profit, the stop, or the
  20:30 UK close at the latest.
- None of the corrections below depends on how the rest closes.

## 1. Correction 1: spread-aware structural exits

### The problem

STP draws every level on the **bid**, as the owner's chart does. A trade closes on the side opposite to the one it
opened on:
- a buy closes on the bid, the same price STP draws on;
- a sell closes on the **ask**, one spread above the bid.

Today the sell's targets act on the ask, in two places:
- the broker's take profit (a limit order, which IG fills on the ask for a sell);
- the trade manager's own half-close target, measured on the price the trade closes on.

So a sell's target fills only when the bid has gone a full spread **past** STP's level.
- At 06:55 the SELL's bid reached 12999.8, 0.7 pips through the primary 13000.5.
- With a 1.5-pip spread, the ask got no lower than 13001.3, and the take profit never filled.

### Proposed behaviour (recommended, D-1 A)

1. **The trigger is STP's own price.**
   - For an STP structural trade, a structural destination counts as reached when the **bid** reaches it, in both
     directions.
   - Destinations: the half at the primary, the whole at the primary when there is no extended target, and the whole
     at the extended target.
   - A sell: the bid at or below the destination. A buy: the bid at or above it, which is what happens today.
2. **The close is at the real executable price.**
   - When the bid reaches the destination, the bot closes the part due at market, through the existing close and
     half-close paths with their existing confirmation and retry.
   - A sell therefore closes at the ask at that moment: the destination plus the spread actually quoted then.
   - There is no fixed spread allowance; the spread paid is whatever IG quotes at the trigger.
3. **The broker take profit stays as a backstop, unchanged.**
   - It is still sent where it is sent today.
   - For a sell, IG's limit can only fill after the bid has already passed the destination, so the bot's close comes
     first. The limit matters only if the bot cannot act, for example during a restart.
4. **Buys are unchanged in effect.**
   - A buy's half close already triggers on the bid.
   - Its broker take profit fills on the bid at the destination, about 0.1 pips sooner because of rounding, so IG
     still closes a buy's final target.
5. Stops are not part of this correction. The broker stop and STP's close-based breaks are unchanged.

### Alternatives considered

- **D-1 B: the broker limit at the destination plus the spread seen at entry.**
  - This uses a real spread, but a stale one: the 06:22 spread (1.5) happened to equal the 06:55 spread, but the
    spread switches between 0.9 and 1.5 pips through the morning.
  - It would either still miss or give away up to 0.6 pips.
- **D-1 C: move the broker limit every time the spread changes.**
  - This means many amend requests, and IG's own distance rules apply to limits too.
  - Rejected as fragile.
- **Not used: STP's 3-pip "reached" touch rule.** STP uses it to record a destination as reached, but it is a fixed
  allowance and part of STP's analysis, which the scope excludes.

### Effect on the two trades

| | Live | With correction 1 |
|---|---|---|
| SELL 06:22 | Ask low 13001.3, 0.5 short of IG's limit 13000.8. Stopped at 13024.3: **−14.0 pips, −£140** | The bid first reached 13000.5 in the **06:50–06:55** candle (bid low 13000.2; the 06:45 candle's low was 13001.7). Closed at market at the ask. That candle's ask low was 13001.7, and its spread was 1.5 throughout, so the close was between **13001.7 and 13002.0**: **+8.3 to +8.6 pips, +£83 to +£86** |
| BUY 07:07 | Half at 13010.9 when the bid reached it (07:16:28) | **No change**: same trigger, same price. The final target is still IG's limit at 13035.5 on the bid. |

AutoBot keeps no raw tick file. The SELL's close price is bounded by that candle's ask low and by the spread quoted
throughout the 06:20–07:00 candles; the exact tick cannot be shown.

## 2. Correction 2: single-target profit protection

### The problem

STP structural's exits come from `trade_exits` (designs D-5 and D-6):
- the half close happens only with an extended target;
- break-even happens only at an intermediate target that lies before the primary, or together with the half close.

When STP publishes **no extended target and the intermediate equals the primary**, there is neither a half close nor
a break-even. The trade is all or nothing: the primary, or the full original stop. The 06:22 SELL was such a trade.
- It moved 9.0 pips (on the ask; 10.5 on the bid) of the 9.8 to the primary.
- It was still exposed to its full 14.0-pip stop.

### Proposed behaviour (recommended, D-3 A: break-even half-way to the primary)

1. **When it applies (D-4):** only when the plan gives no break-even today, that is, no extended target and the
   intermediate not before the primary. Every other plan keeps D-5 and D-6 exactly.
2. **The trigger:** once the trade has gone **half the distance from its fill to the primary**, measured on STP's
   price (the bid, as in correction 1).
3. **The action:** the stop moves to the **open price**, through correction 3's stepping, respecting IG's minimum stop
   distance.
4. **The structural objective is untouched.** The whole position stays on for the primary:
   - no part is closed early;
   - the take profit, STP's close-based breaks and the 20:30 UK close are unchanged.
5. The half-way point stands in for the intermediate target STP did not supply. It is a structural midpoint, not a pip
   amount, and it scales with each trade's own distance to the primary. One half is the design choice offered for
   approval; it has not been optimised.

### Alternatives considered

- **D-3 B: break-even once price leaves the entry zone on the destination side.**
  - This is purely structural, but how far that is depends on where the fill sat in the zone: anywhere from 0 to the
    zone's width, 11 pips for the SELL.
  - A fill near the edge would be moved to break-even almost at once.
- **D-3 C: close half at the half-way point, then break-even.**
  - This banks profit, but takes half the position off before the structural objective. It changes the objective
    rather than protecting it.

### Effect on the two trades

| | Live | With correction 2 only | With corrections 1 and 2 |
|---|---|---|---|
| SELL 06:22 | No protection; −£140 | Half-way = 4.9 pips, so a bid at or below 13005.4. The bid reached it in the **06:35–06:40** candle (bid low 13004.1). The stop at the open price 13010.3 needs the ask at or below 13006.3 (IG's 4.0-pip minimum); that candle's ask low was 13005.6, so it was placeable in the same candle. The 07:45 rally then closes the trade at the open price: **about 0.0 pips, £0** (before any slippage at the stop) | Break-even in place from about 06:40; correction 1 closes the trade at 06:50–06:55 for +£83 to +£86. **Correction 1 decides the result.** |
| BUY 07:07 | Has an extended target, so D-5/D-6 apply | **Not applicable: no change** | No change |

## 3. Correction 3: break-even execution

### The problem

IG will not accept a stop closer than its minimum distance to the market: 4.0 pips on 9 December. A buy's stop at its
open price, 13008.2, was therefore allowed only once the bid reached 13012.2.

The stop-move path already sends the nearest level IG allows. But when that level is no closer than the stop IG
already holds, it records "stop not moved", counts this as a failed attempt, and after 3 attempts gives up with a
PROBLEM alert.

The BUY's records, 07:16:29–07:32:42:
- **52** broker position reads for **8** actual moves:
  - 40 "not moved: the nearest level IG allows now … is not closer than the stop IG has";
  - 8 moves sent and confirmed;
  - 4 found already at IG.
- **Not one** genuine broker failure: IG confirmed every stop that was actually sent.
- **11** "gave up after 3 attempts" PROBLEM alerts. Two were sent to Telegram (07:18:19, 07:29:11) and nine were held
  back as repeats.
- **5** info messages, "the stop … is now at X at IG, after N move(s) IG did not confirm" (07:17, 07:19, 07:20, 07:21,
  07:32). Each was set off by the earlier minimum-distance waits.
- **Delay:** full break-even was allowed once the bid reached 13012.2, first in the **07:20–07:25** candle (bid high
  13012.5). It was completed only at **07:32:42**. Between attempts the manager waited 30 seconds and missed the moment.

### Proposed behaviour (recommended, D-5 and D-6)

1. **Minimum distance is a wait, not a failure.**
   - When IG's minimum distance is the only reason a stop cannot yet go where the rule wants, the move is "waiting for
     room".
   - The wait is recorded once when it starts, and again when the allowed level changes the stop.
   - It counts no attempt, gives no "gave up" and sends no alert.
2. **Best allowed protection, at once.**
   - On each live price the bot works out, from the streamed bid or ask and the last minimum distance IG gave, the
     closest level IG allows.
   - It sends a move when that level is closer than the stop IG holds. The position is still read just before
     sending, as today.
   - Improving steps are sent at most once per `orders.close_retry_seconds` (the existing 30 seconds), so a rising
     market does not produce a request every tenth of a pip.
   - **The final move to break-even is sent as soon as IG allows it**, without that wait.
3. **Genuine failures still alert, unchanged:**
   - IG rejects or does not confirm a level that met its minimum distance;
   - IG's position cannot be read;
   - IG has no position for the deal;
   - IG's stop differs from what the bot sent;
   - IG's minimum distance is unknown.
   These keep the existing 3 attempts, the PROBLEM alert and the 10-minute hold-back.
4. **One info message when break-even is complete (D-6 A).** It replaces the "after N move(s) IG did not confirm"
   messages that were caused only by minimum-distance waits.
5. **Scope (D-7 A): STP structural's stop moves only.**
   - The same noise can come from the Bollinger bounce trail and the emerging-trend ladder, which share this path.
   - Changing their alerts would change other strategies, which the scope forbids. It is recorded as an observation
     only.

### Effect on the two trades

| | Live | With correction 3 |
|---|---|---|
| BUY 07:07 | Stop stepped 13006.8 → 13008.2 over 07:16:29–07:32:42. 7 Telegram messages (2 PROBLEM, 5 info) and 9 held back. 52 position reads | The same steps, each sent as soon as IG allowed a closer level (at most every 30 seconds). **Break-even complete in the 07:20–07:25 candle**, as soon as the bid first reached 13012.2, about 7–12 minutes earlier. **0 PROBLEM alerts and 1 info message** ("break-even complete"). About one position read per move sent. **Money: no change.** The bid's low in the window was 13008.5, above every stop in place, so the stop was never hit live or under the correction. |
| SELL 06:22 | No break-even (none in its plan) | No effect alone. With correction 2, the break-even at 13010.3 needed the ask at or below 13006.3, which was met in the 06:35–06:40 candle; at most one wait, no alert. |

## 4. The two trades with all three corrections

| | Live | All three on |
|---|---|---|
| SELL 06:22 | −14.0 pips, **−£140** | Break-even from about 06:40 (correction 2 through correction 3). Closed at market when the bid reached 13000.5 at 06:50–06:55 (correction 1): **+8.3 to +8.6 pips, +£83 to +£86** |
| BUY 07:07 | +£13.50 on the half; rest open at break-even | **The same money.** Break-even complete about 7–12 minutes sooner; 7 Telegram messages become 1 |

These are checks of the corrections' logic on the two named trades, not profitability results.

## 5. Implementation outline (for approval, not built)

- **Switches:** three, each **off if left out**, each changing STP structural only:
  - `STP_SPREAD_AWARE_EXITS` (correction 1);
  - `STP_SINGLE_TARGET_PROTECTION` (correction 2);
  - `STP_BREAK_EVEN_STEPPING` (correction 3).
  All three off reproduces today's behaviour exactly.
- **Files:**
  - `strategies/stp_structural/strategy.py` (`trade_exits` gives the trigger price side and the half-way break-even);
  - generic options in `trade_manager/manager.py` (the isolation tests T49/T55 keep "stp" and "planner" out of the
    manager);
  - in `orders/sender.py`, `move_stop` returns a distinct "waiting for room" result instead of a refusal, used only
    when the trade's options ask for it.
- **Not touched:**
  - `planner/`, `stp/` (analysis, recommendations, entry zones), the entry check, the order sender's entry path,
    the rejection watcher;
  - every other strategy, the analyser and ST-1/ST-2.
  - The branch would start from production as it stands after the ST-1/ST-2 deployment. It has no files in common
    with that work.
- **Functional acceptance tests** (on the real 9 December candles, through the real engine, bounded by 5-minute
  resolution):
  - **FAC-1** SELL, correction 1 on: a market close is decided in the 06:50 candle when the bid reaches 13000.5, at
    the ask: between 13001.7 and 13002.0.
  - **FAC-2** BUY, correction 1 on: the half at 13010.9 at the same moment; the final target is left to IG's limit.
  - **FAC-3** SELL, correction 2 on: break-even is asked for in the 06:35 candle, placed at 13010.3 once the ask is
    at or below 13006.3, and the trade ends at the open price in the 07:45 candle.
  - **FAC-4** BUY, correction 3 on: no PROBLEM alerts, stepped stops, break-even complete in the 07:20 candle, one
    info message.
  - **FAC-5** a simulated genuine refusal (IG rejects an allowed level): the PROBLEM alert is still sent after 3
    attempts.
  - **FAC-6** all three off: the live records of both trades are reproduced exactly.
  - Plus technical tests for each switch, and the full suite.

## 6. Decisions for the owner

| # | Decision | Recommended |
|---|---|---|
| D-1 | How STP structural's targets are triggered | **A**: on STP's own price (the bid) in both directions, closed by the bot at market at the real executable price; the broker take profit kept as a backstop. (B: limit plus entry spread; C: limit moved with the spread) |
| D-2 | Which destinations correction 1 covers | **All of them**: the half at the primary, the whole at the primary when single, the whole at the extended target |
| D-3 | Single-target protection mechanism | **A**: break-even half-way to the primary, measured on the bid. (B: break-even on leaving the entry zone; C: half close at half-way, then break-even) |
| D-4 | When correction 2 applies | **Only** when the plan has no break-even today (no extended target and the intermediate not before the primary) |
| D-5 | Break-even execution | Minimum distance is a wait, not a failure. The best allowed stop is sent from live prices, at most every 30 seconds, and the final break-even move as soon as IG allows it |
| D-6 | Alerts | **A**: PROBLEM alerts only for genuine failures, plus one info message when break-even is complete. (B: no completion message) |
| D-7 | Scope of correction 3 | **A**: STP structural only. (B: also the shared stop-move path for other strategies, which needs a separate approval) |
| D-8 | Delivery | Three switches, off if left out. Built and tested on a branch from production after ST-1/ST-2, then a separate deployment request |

## 7. Limits of the evidence

- AutoBot keeps no raw tick file. Timings and prices come from the 5-minute bid and ask candles built from every
  streamed tick, so a tick's exact moment cannot be shown.
- The stream had no drops on 9 December up to 09:35, when the service was restarted.
- Two trades are the acceptance cases, not evidence of profitability. No backtest or optimisation was done.
