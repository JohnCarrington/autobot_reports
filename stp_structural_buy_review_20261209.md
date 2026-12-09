# STP structural BUY, 9 December 2026, and comparison with the SELL

Read-only investigation of one trade, using the same method as the SELL report
(`stp_structural_sell_loss_20261209.md`). No code, settings or trade changes, and no backtests.
Times are UTC (the same as UK time in December).

- Trade: AB261209070745-68dc2060, broker deal DIAAAAY2XS42DB5.
- STP opportunity: STP-GBPUSD-20261209-0700-134, key #t1.
- **The trade is still open** at the time of writing (09:58 UTC). Half the position has been closed. The other half (the rest) is open with its stop at break-even.

## Summary

- The half close and break-even both worked as the design says.
  - The half was closed at exactly the primary target, 13010.9.
  - The rest is protected at the open price, 13008.2.
- The primary target was only **2.7 pips** above the fill, so the half close banked just **£13.50**.
  - The primary was the near edge of the next zone, the same placement as in the SELL.
  - Buying at the ask took up 1.4 of the 4.1 pips between the bid and the primary (34%).
- Moving the stop to break-even took **16 minutes, in eight steps**. The broker's 4-pip minimum stop distance meant the stop could not go to 13008.2 until the bid reached 13012.2.
- What separates the two trades is the **extended target**:
  - the BUY had one, so it got the half close and break-even;
  - the SELL had none, so it had no protection at all.
- Two other weaknesses appear in both trades and are not specific to direction:
  - the primary target sits on the near edge of the next zone and equals the intermediate;
  - STP marks the target "reached" before the broker price gets there.

## Sources

- The broker's open, half-close and stop-move confirmations, as kept in the order record.
- The trade journal, the trade manager's decisions and saved state.
- STP's opportunity and recommendation records, and the price service log.
- AutoBot keeps no raw tick file. Highs and lows come from the 5-minute bid and ask candles, which are built from every streamed tick. The stream had no drops from 07:00 to 09:35. The bot's quotes at each management step come from the broker's own position reads.

## The structural recommendation

| Item | Value |
|---|---|
| Opportunity | Created 07:00:07, BUY, Major zone (higher-timeframe structure, pivot, structure), 13 tests, NEAR. Expected movement: "DOWN into support, then UP". |
| Entry zone | **13000.5–13010.5**. Its lower edge is the top of the SELL's target zone (12990.5–13000.5). |
| Intermediate target | **13010.9**, the same price as the primary. |
| Primary target | **13010.9**, the lower (near) edge of the Major resistance zone 13010.9–13020.8. That zone overlaps the SELL's entry zone (13007–13018). |
| Extended target | **13035.6**, the lower edge of the Major zone 13035.6–13044.4 (4-hour swing high 13035.6, daily R2 13044.2). |
| Invalidation | An hourly close at or below 12997.5 (zone break); a 4-hour close at or below 12975.4 (structure break). |
| STP's reward-to-risk | 1.0 (primary 7.6 pips from the zone reference when the opportunity was issued). |
| STP lifecycle | ACTIVE at 07:10. Marked **COMPLETED at 07:15**: the 07:10 candle's bid high, 13010.1, was within STP's 3-pip touch rule of 13010.9. The trade's plan is fixed at entry, so this did not affect the trade. |

## The trade

| Item | Value |
|---|---|
| Trigger | 07:07:43, a confirmed rejection, trigger price 13006.7. The broker quoted 13006.8 / 13008.3 at the check, so the ask was inside the entry zone. |
| Entry | 07:07:45, filled at **13008.2**, size **£10 per pip**. That is 0.1 better than the checked ask. |
| Stop | Planned 12994.5 (zone break 12997.5 minus 3.0). At the broker: **12994.4**. |
| Take profit at the broker | **13035.5**. The extended target is 13035.6. |
| Half close | Planned at the primary, 2.7 pips from the fill. Done at **13010.9**, as shown in the table below. |
| Highest BID so far | **13029.8**, in the 09:30 candle. This is the price a buy closes at. |
| Highest ASK so far | 13030.7, in the 09:30 candle |
| Best profit so far | **21.6 pips** (13029.8 − 13008.2). The manager's saved best is 21.6. On the 5 still open that is **£108**; on the full 10 it would have been £216. |
| Shortfall to the take profit so far | The highest bid, 13029.8, is **5.7 pips** below the broker's take profit, 13035.5. |
| Restart | The service was restarted at 09:35. The trade was found at the broker with size 5, its saved best (21.6) was restored, and the saved state shows the half done. |

## Do the closing prices match the structural targets?

**Yes, exactly, for this BUY.**
- STP draws its levels on the bid, which matches the owner's chart.
- A buy closes on the bid, so a buy's targets are filled at the chart prices themselves.
  - The half close was set off when the bid reached 13010.9. The broker confirmed it at **13010.9**, exactly the primary.
  - The take profit, 13035.5, is filled when the bid reaches it. That is 0.1 pips before the extended target on the chart.
- A buy pays the spread on the way **in** instead: it opens at the ask.
  - At the check the bid was 13006.8, 4.1 pips below the primary.
  - The fill at the ask, 13008.2, left only 2.7 pips to the primary.
  - So buying at the ask (1.4 pips above the bid, after the 0.1 better fill) took up 34% of the room to the primary.

## The half close and break-even: when and why

The plan used the strategy's own exit calculation:
- take profit 27.4 pips (the extended target);
- half close at 2.7 pips (the primary);
- break-even at 2.7 pips. The intermediate target is not before the primary, so under D-6 break-even comes with the half close.

1. **Half close, 07:16:27–07:16:28.**
   - The bid reached 13010.9 in the 07:15 candle (bid high 13011.3). It had not reached it before: the 07:10 candle's bid high was 13010.1.
   - The half guard read the broker position first. The broker then confirmed the half closed at 13010.9: **+2.7 pips on 5 = +£13.50**.
   - At 07:16:28 the broker's stop (12994.4) and limit (13035.5) on the rest were read back and found present.
2. **Break-even, 07:16:29–07:32:42.**
   - The rule's level is the open price, 13008.2. The broker will not accept a stop closer than **4.0 pips** to the market. With the bid at 13010.8, the closest stop allowed was 13006.8.
   - The manager therefore moved the stop up in steps, each to the nearest level the broker allowed at that moment: 13006.8, 13007.0, 13007.1, 13007.2, 13007.7, 13008.0, 13008.1.
   - It reached **13008.2 at 07:32:42**, when the bid reached 13013.5.
   - In between, the manager logged many "stop not moved" decisions, each because the nearest allowed level was no closer than the stop already in place. Eleven times it "gave up after 3 attempts". Two of those were sent to Telegram as PROBLEM alerts; the other nine were held back as repeats.
   - The worst stop on the rest while this went on was 13006.8: −1.4 pips on 5, which is −£7.
   - The bid's lowest point in this window was **13008.5** (the 07:25 and 07:30 candles), 0.4 pips above the stop at the time (13008.1). The stop was not hit.
3. Since 07:32:42 the rest has had its stop at the open price and its take profit at 13035.5. Nothing else moves its stop: the emerging-trend ladder is off for STP structural, and it has no trail.

## Money

| | Pips | £ |
|---|---|---|
| Realised (half, 5 at 13010.9) | +2.7 | **+13.50** |
| Rest (5) at the 09:50 close (bid 13021.9) | +13.7 | +68.50 (open, not realised) |
| Rest (5) if the stop at the open price is hit | 0.0 | 0.00 (before any slippage) |
| Rest (5) if the take profit at 13035.5 is hit | +27.3 | **+136.50** |
| Whole trade if the take profit is hit | | **+150.00** |

**Remaining exposure:** £5 per pip on the rest.
- Downside is limited to slippage through the stop at 13008.2.
- The rest closes at whichever comes first: the take profit, the stop, the bot's 20:30 UK close, or STP's zone or structure break.

## Did spread or rounding affect any management decision?

- **Spread: no management decision depended on it.**
  - The half close, the break-even trigger and the broker's stop all act on the bid for a buy.
  - The spread mattered only at entry, where it cut the room to the primary from 4.1 to 2.7 pips. That cut is why the half close was worth only £13.50.
  - In this period the spread switched between 0.9 and 1.5 pips (from the position reads).
- **Rounding and slippage: tiny.**
  - The stop and limit were sent as distances from the checked ask (13.8 and 27.3 pips), and the broker applied them from the 13008.2 fill.
  - The take profit came out 0.1 pips nearer than the extended target; the stop came out 0.1 pips further away.
  - The half close price, the fill plus 2.7, is exactly the primary.
- **The broker's 4-pip minimum stop distance did affect break-even.** It is a broker dealing rule, not spread or rounding. It delayed full break-even by 16 minutes and left the rest slightly exposed (worst −£7) in the meantime.
- **Candle closes: none involved.** The half close and break-even acted on the live price. STP's hourly and 4-hour invalidations were never close to triggering.

## Comparison with the SELL

| | SELL 06:22 (closed) | BUY 07:07 (open) |
|---|---|---|
| Primary placement | Near (top) edge of the support zone, 13000.5 | Near (bottom) edge of the resistance zone, 13010.9 |
| Intermediate | Same price as the primary | Same price as the primary |
| Extended target | **None** | 13035.6 |
| Primary distance from the fill | 9.8 pips | 2.7 pips |
| Spread is paid | On the way **out**: target and stop act on the ask | On the way **in**: entry at the ask |
| Target fills at the chart level? | **No**: needs the bid a spread beyond the level | **Yes**: the bid is the chart price |
| Primary reached on the broker price? | No: the ask was 0.8 short (0.5 short of the broker's limit) | Yes: the half close was confirmed at 13010.9 |
| STP marked COMPLETED by its 3-pip rule | 06:45, before any broker fill was possible | 07:15, one minute before the half close |
| Half close / break-even | Not possible by design | Both done: half at 07:16, break-even complete at 07:32 |
| Broker 4-pip minimum stop distance | Did not apply (no break-even) | Delayed full break-even by 16 minutes |
| Best profit | 9.0 pips | 21.6 pips so far |
| Result | −14.0 pips, −£140 | +£13.50 realised; rest at break-even, up to +£136.50 more |

### Which weaknesses are specific to what

- **Direction (the bid-drawn levels against the side a trade closes on): specific to the SELL side.**
  - STP's levels are on the bid. A sell's target and stop act on the ask, so a sell needs the bid to go a full spread past a level before its target fills.
  - The same spread also brings a sell's stop a spread closer on the chart.
  - A buy fills its targets and stop at the chart prices. It pays the spread at entry instead, which shrinks its room to the primary.
  - Both directions pay the spread once. Where it is paid decides whether the target fills at the chart level: it does for buys and needs an overshoot for sells.
- **Spread size: affects both, in different places.**
  - In the SELL it decided the outcome: a 1.5-pip spread against a 0.7-pip overshoot of the target by the bid.
  - In the BUY it decided the size of the half-close profit (2.7 pips banked instead of 4.1), but not whether the half close or break-even happened.
- **Target placement: common to both, not direction-specific.**
  - In both trades the primary is the near edge of the next zone and equals the intermediate.
  - The SELL needed price to go into support by a spread; the support held at its edge.
  - The BUY's primary was so close to the fill that its half close was worth only £13.50.
- **No extended target: specific to the SELL, and the decisive difference in the result.**
  - With an extended target, the BUY's design gave it the half close and break-even as soon as the primary was reached.
  - Without one, the SELL was all-or-nothing: one take profit at the primary and the full stop.
- **STP's "reached" record: common to both.** STP's 3-pip touch rule on the bid marks a target reached before the broker price gets there.
  - In the BUY the gap was one minute and the target was then hit.
  - In the SELL the target never filled.
  - It affects only STP's records and display; the trades' plans are fixed at entry.
- **The broker's 4-pip minimum stop distance: seen only in the BUY,** because only the BUY had a break-even. It applies to break-even in either direction whenever the primary is closer than about 4 pips plus the spread.

## Conclusion

The BUY was managed exactly as designed. Its closing prices match the structural targets exactly, because a buy closes on the bid that STP draws its levels on.

Its weaknesses are common to both trades: the primary placed on the near edge of the next zone, and the intermediate equal to the primary. For the BUY these made the half close small and break-even slow, not a loss.

The SELL's full loss came from two things the BUY did not have:
- **direction**: a sell's target fills on the ask, a spread away from the bid-drawn level;
- **no extended target**: so no half close and no break-even.

This review is provisional until the BUY's rest closes.
