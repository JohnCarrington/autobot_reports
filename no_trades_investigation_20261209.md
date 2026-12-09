# Why only STP Structural has traded since the morning: investigation, 9 December 2026

Written 14:40 UTC. Read-only investigation. No code or configuration changes, no deployments, no profitability backtesting. Records: `data/records/GBPUSD/decisions.jsonl`, `trades.jsonl`, `data/orders/GBPUSD/orders.jsonl`, `logs/prices.log`, `data/analyser/GBPUSD/state_changes.jsonl`, 5-minute candles.

## 1. Root cause (summary)

**The trading engine in the running process crashed at 11:56:25 UTC and has been switched off since then.** The service still records prices, but no strategy has been evaluated, no idea recorded and no order possible for any strategy since 11:56. The last decision record is 11:56:25.

```
11:56:25 ERROR autobot.prices.service: Trading stopped after a problem on the latest price.
  File "/opt/autobot/prices/service.py", line 167, in every_second
    engine.on_price(feed.last_tick)
  File "/opt/autobot/trading/engine.py", line 824, in on_price
    self._after_bars()
  File "/opt/autobot/trading/engine.py", line 704, in _after_bars
    h = next(d for d in mt.decisions if d.kind == "half close")
StopIteration
11:56:25 ALERT trading-stopped ... (Telegram message 13537)
```

On any exception, `prices/service.py` sets `trading["engine"] = None` (around line 170). Trading stays off until the service is restarted.

**How it happened:**
1. 07:07: the STP structural buy AB261209070745-68dc2060 opened.
2. 07:16: it half closed (+2.7 pips, £13.50).
3. 09:35: the service was restarted for the C-1 deployment. The trade manager took the trade over from `open_trades.json`. `restore()` (`trade_manager/manager.py` lines 462–476) gives back `half_done`, `half_pips` and `half_share`. It does **not** give back the trade's list of decisions, so the restored trade has no "half close" decision.
4. 11:56:24: IG hit the take profit at 13035.5.
5. `_after_bars()` (`trading/engine.py:703–704`) saw `half_pips` set and looked for the "half close" decision with a bare `next()`. There was none, so `StopIteration` was raised, and the service turned trading off.

**Which change is responsible:** neither the Market Intelligence programme nor C-1. The faulty lines are old:
- the save and restore of the half close: commit 0c5ffa0d, 8 November;
- the `next()` in `_after_bars`: d16e913 / dfa9075, 8–11 November.

Neither was changed by the 8 December releases or by 5f329da. This was a latent fault, triggered by an operational event: a restart while a half-closed trade was open, and that trade closing later. Any restart in that situation would have triggered it, whatever was being deployed. This is its first occurrence in the logs (all `prices.log*` searched). Every previous restart took over either no trade or a trade that had not half closed.

**Second effect:** the crash happened before the trade was written to the trade record. The STP buy's close (at IG: take profit 13035.5; rest of the position +27.3 pips × 5 = £136.50; whole trade £150.00) is in `orders.jsonl` but **not in `trades.jsonl`**. Today's bot results in the trade record and on the dashboard are understated by £150 until it is corrected.

## 2. The premise checked against the records

"Nothing other than STP Structural has opened a trade today" is not what the records show. Two other strategies opened trades before the crash:

| Opened (UTC) | Strategy | Result |
|---|---|---|
| 03:05 | EMA pullback buy | −12.0 pips, −£120.00 (stopped 05:40) |
| 06:22 | STP structural sell | −14.0, −£140.00 |
| 07:07 | level reversal buy | **+20.0, +£200.00** (take profit 08:16) |
| 07:07 | STP structural buy | half +2.7, rest +27.3; **+£150.00** (close missing from `trades.jsonl`, §1) |

Today so far: 4 trades, **+£90.00** (+£60.00 is what the trade record shows without the missing close).

## 3. Each strategy, before and after the C-1 restart

Each idea is written twice in the decision record (once "live", once "already sent live"). The counts below are distinct ideas, one per strategy, direction and candle. An "idea" is an entry signal from the strategy's own rules. Setups that never reach a signal are not recorded by production, apart from slow grind, which is reconstructed in §5.

**Before the restart (00:00 to 09:35)**

| Strategy | Ideas | Admitted | Refused, by reason |
|---|---|---|---|
| slow grind | 10 | 0 | 5-minute state table (pre-programme) 10; 3 of them also had a regime reason (00:40 A-1, 01:15 and 02:15 A-3) |
| EMA pullback | 3 | 1 (03:05, opened) | 5-minute state table / its direction rule 2 (00:55, 02:00); both also had a regime reason |
| breakout | 1 | 1 (03:05) | — ; then refused by the order sender: outside the trading hours |
| range trade | 11 | 3 (02:10, 03:55, 04:15) | 5-minute state table 8; the 3 admitted refused by the order sender: outside the trading hours |
| level reversal | 3 | 3 (07:05 opened; 07:15, 07:20) | 07:15 and 07:20 refused by the order sender: "already has 1 trade open (at most 1)" |
| Bollinger bounce 5m | 35 | 0 | 5-minute state table 34; regime RT-1 edge rule 1 (00:55) |
| Asian range breakout | 12 | 0 | its own switch is off |
| session sweep | 1 | 0 | its own switch is off |

**After the restart, while the engine ran (09:38 to 11:56)**

| Strategy | Ideas | Admitted | Refused, by reason |
|---|---|---|---|
| slow grind | 0 | — | — |
| EMA pullback | 0 | — | — |
| breakout | 0 | — | — |
| range trade | 8 | 0 | 5-minute state table 4; regime RT-1 edge rule 4 (buys near the range top 12998.5–13024.2, latest edge event at the top or none) |
| Bollinger bounce 5m | 8 | 0 | 5-minute state table 3; regime RT-1 edge rule 5 (buys at 13023–13028, at or above the range top) |
| Asian range breakout | 4 | 0 | its own switch is off |

**After 11:56:** no ideas from any strategy, because the engine was off (§1).

**Who refused what:**
- **The programme was never the sole reason a trend-strategy idea was refused today.** Every slow grind, EMA pullback and breakout idea carrying a regime reason was also refused by the 5-minute state table, which predates the programme.
- The regime-only refusals (Phase 4 / RT-1) were all **range trade and Bollinger bounce 5m buys near or above the top of the hourly range**. That is the intended range rule. Price then broke up out of the range at 11:50.

**Code paths:**
- 5-minute state table: `strategies/common.py` `check()` / `ALLOWED_IN` (pre-programme).
- Regime: `strategies/common.py` `allowed()` → `range_admission()` / `regime_admission()` → `analyser.regime.admission()`.
- Order sender: `safety` (trading hours, one trade per strategy).
- Strategy switches: `check()`.

**Admitted ideas that did not reach execution:** 7, all refused by the order sender's account-wide rules, which predate the programme:
- 5 outside the trading hours: range trade 02:10, 03:55 and 04:15; breakout 03:05;
- 2 because level reversal already had a trade open: 07:15 and 07:20.

Before the crash, no admitted idea was lost for any other reason.

## 4. Is C-1 working in the running process?

What can be shown:
- The process started at 09:35:21 UTC. That is after `/opt/autobot` was moved to 5f329da, so `strategies/common.py` with `trend_independent()` is the code it loaded.
- The settings loaded the way the service loads them give `trend_strategies_independent` on.
- Every trend-strategy idea with a regime reason is **before** 09:38. Every regime refusal after 09:38 was for range trade or Bollinger bounce 5m, whose behaviour C-1 does not change.

What cannot yet be shown: **no slow grind, EMA pullback or breakout idea was produced between 09:38 and 11:56**, and none could be after 11:56. So there is not yet a live decision in which the process exempted a trend idea from the regime. C-1 is loaded and switched on, but it is **unproven in live trading**. It has not been exercised.

C-1 did not cause the crash. The crash is in the trade-close bookkeeping of `trading/engine.py`, which 5f329da does not touch. The restart for C-1 created the state that triggered it (§1).

## 5. Today's market and missed opportunities

Price path:
- ranging 12998.5–13024.2 until 11:50;
- hourly breakout confirmed 11:55 (2 closes above 13024.2);
- up to about 13051 by 14:15, roughly +26 pips while the engine was off.

5-minute states (`state_changes.jsonl`):
- emerging up 11:25;
- **trend up (slow grind) 12:55**;
- possible reversal 13:20, emerging down 13:25, emerging up 13:35.

**Slow grind's own rules on today's candles** (read-only, the strategy class on the stored candles, no results computed):
- Before 11:56 they give exactly the live slow grind ideas: sell 06:20; buys 08:15, 08:30, 09:10, 09:25. That confirms the check matches production.
- After 11:56 they give buys at **12:20 (13035.3), 12:55 (13045.1) and 13:45 (13051.6)**, none of them seen by production.
- Under S-0 (the 5-minute state table kept), 12:20 and 13:45 would have been refused, because the state was emerging trend.
- 12:55 broke during the 12:55 candle. The 5-minute "trend" is decided at that candle's close (13:00), so the idea would most likely also have been refused as emerging.

So for slow grind, the crash cost no admissible entry. The continuing obstacle is the 5-minute state table (S-0), as reported in the morning review.

Not established: what breakout, EMA pullback, range trade and level reversal would have done after 11:56. Their ideas depend on the analyser, levels and the live engine and were not generated. Answering that needs a code-check replay of 11:56 onward (ideas and admission only, no results), which I have not run without approval.

## 6. Compared with the code before the Market Intelligence deployments

Before d210374 (8 Dec 11:24), the 5-minute state table, the strategy switches, the trading hours and the one-trade limit gave the same refusals as listed in §3. The programme's own refusals today were:
- 3 slow grind and 2 EMA pullback ideas, all also refused by the old state table;
- 10 rejection-strategy buys near or above the range top.

No trend trade was lost to the programme today. The trades the bot did not take after 11:56 were lost to the engine crash, which is not in the programme's code.

## 7. What is needed (for the owner's decision; nothing done)

1. **Restore trading now: restart autobot-prices.**
   - No trade is open at IG.
   - `open_trades.json` is empty, so the restart cannot hit the same fault.
   - The fault stays latent: it will fire again whenever a half-closed trade is open at a restart and closes later.
   - Until it is fixed, restart only when no half-closed trade is open.
   - **This also matters for tonight's ST-1/ST-2 restart.**
2. **Correction (needs approval; not a strategy change).** In `_after_bars`, when the half close isn't in the decisions list, build it from the restored `half_pips`; alternatively, `restore()` could add a half-close decision. Plus a technical test reproducing today: restart with a half-closed trade, then a take profit at IG.
3. **Records.** The STP buy's close (+£150.00) needs adding to `trades.jsonl`. After the restart, the engine may record it from the order record as a trade closed at IG. If it doesn't, it needs a separate, approved records correction.
