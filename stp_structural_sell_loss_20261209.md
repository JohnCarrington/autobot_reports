# STP structural SELL, 9 December 2026: why a correct structural call lost in full

Read-only investigation of one trade. No code, settings, backtests or design proposals.
Times are UTC (the same as UK time in December).

- Trade: AB261209062243-74ba6742, broker deal DIAAAAY2VPLEGBH.
- STP opportunity: STP-GBPUSD-20261209-0000-129, key #t1.

## Summary

The trade missed its take profit by **0.5 pips** and was then stopped out in full.
- The **bid** reached the target and went 0.7 pips past it.
- A sell closes at the **ask**, which was 1.5 pips higher, so the ask never reached the target.
- The 50% partial close and break-even could never have triggered on this trade, because of the targets STP published.

## Sources

- The broker's open and close records, as kept in the order record and trade journal.
- STP's opportunity and recommendation records.
- The trade manager's decisions and the price service log.
- AutoBot keeps no raw tick file. The lowest and highest prices come from the 5-minute bid and ask candles, which are built from every streamed tick. The stream had no drops and skipped no ticks, so these extremes are exact, but they can be placed only within a 5-minute window.

## The facts

| Item | Value |
|---|---|
| Entry | 06:22:44, filled at **13010.3**, size **£10 per pip**. The broker quoted 13010.0 / 13011.5 at the check, so the fill was 0.3 pips better than the bid. |
| Entry zone | 13007–13018. The trigger at 13010.1 was a confirmed rejection. |
| Target zone | **12990.5–13000.5**, a Major zone: weekly pivot 13000.5, round number 13000, the hourly 100 EMA, earlier swing highs. |
| Primary target | **13000.5**, the top (near) edge of the zone. The intermediate target is the same price, 13000.5. |
| Extended target | **None**: STP published none. |
| Stop | Planned 13024.0 (zone break 13021 plus 3.0). At the broker: **13024.3**. |
| Take profit at the broker | **13000.8** |
| Lowest ASK | **13001.3**, in the 06:55–07:00 candle |
| Lowest BID | **12999.8**, in the same candle (spread 1.5) |
| Best profit reached | **9.0 pips, £90** (13010.3 − 13001.3). The journal records 9.0 too. |
| Shortfall | The best closing price (13001.3) was **0.8 pips** from the primary target and **0.5 pips** from the broker's take profit. |
| Exit | **07:47:08**, closed by the broker's stop at **13024.3**, with no slippage |
| Result | **−14.0 pips, −£140.00**, after 84 minutes open |

## Did price enter the target zone?

- **On the bid (the chart price): yes, by 0.7 pips.** That is why it looked as if price reached the level and reversed. Price turned at the round number and weekly pivot that make up the zone.
- **On the ask (the price a sell closes at): no.** The ask stopped 0.8 pips above the top of the zone.
- STP itself marked the opportunity **COMPLETED at 06:45**.
  - Its rule counts a destination as reached when the bid comes within 3 pips; that happened at 13002.4.
  - Once a trade is open its plan is fixed, so this had no effect on the trade.
  - It did mean STP's records showed the target as reached while the trade's real take profit had not been hit.

## The 50% partial close and break-even

Neither was triggered, and neither could have been. This is the approved design working as written, not a fault.
- **Partial close:** under D-5 the half is closed at the primary target only when an extended target exists. STP gave none, so the whole position had one take profit at the primary.
- **Break-even:** under D-6 it is used only when the intermediate target lies before the primary. Here they were the same price (13000.5), so no break-even was set.

The trade's fixed plan, run through the strategy's own exit calculation, gives a take profit of 9.8 pips, no half close and no break-even. The trade manager made no decisions on this trade apart from recording the stop.

The trade's entry note says "break-even from the intermediate 13000.5". That wording is misleading: no break-even was ever set for this trade.

## Did spread, rounding, tick handling or candle closes cost the target?

- **Spread: yes, this decided it.**
  - The bid went 0.7 pips through the target.
  - The spread at 06:55 was 1.5 pips (before London opens), which kept the ask 0.5 pips short of the take profit.
  - In the London session the spread is 0.9 pips (as at 09:30). With the same bid low, the ask would have touched 13000.8. This describes how the spread acted here; it is not a replay result.
- **Rounding and slippage: no.** The take profit and stop were sent as distances from the checked bid (9.5 and 14.0 pips), and the broker applied them from the 13010.3 fill.
  - The take profit landed at 13000.8, 0.3 pips easier to reach than 13000.5. This helped.
  - The stop landed at 13024.3, 0.3 pips further away. This cost £3.
- **Tick handling: no.** The take profit and stop are orders held at the broker and filled on the broker's own prices, so AutoBot's tick handling cannot make them miss. The stream had no drops in the period.
- **Candle-close rules: no.** None of the exits that mattered wait for a candle close.
  - The bot's own hourly zone-break exit would have come only at 08:00 (the 07:00 hour closed at 13022.7).
  - The broker stop had already closed the trade at 07:47.
  - There was no GBP or USD news.

## Verdict

- **Not an execution problem:** the fill was better than the bid, and the broker placed and honoured the stop and take profit correctly.
- **Not a trade-management defect:** the manager did exactly what the design says for a plan with no extended target and the intermediate equal to the primary.
- **Price failed to reach the target that could actually be filled, by 0.5 pips.** The structural call was right: the target zone did act as support.

Three things together turned this into a full loss:
1. **Target placement.** The target was the first price of the support zone, measured on the bid. A sell takes profit there only if the ask goes through support by about one spread, and support held almost exactly at its edge.
2. **No protection.** With no extended target and the intermediate equal to the primary, there was no partial close and no break-even. A 9-pip move in the trade's favour did nothing to protect it.
3. **Reward against risk.** The planned reward was 9.8 pips against 14.0 pips of risk. When price rallied back through the entry zone at 07:45, the near miss became a full stop-out.
