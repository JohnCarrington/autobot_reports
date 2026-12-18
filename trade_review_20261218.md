# Trades on 18 Dec 2026 (to 11:50 UTC): review against price action

**Scope:** read-only. No replay, code or configuration change.

**Sources:**
- the bot's trade, trade-manager and order records (not yet reconciled with the broker);
- stored 5-minute and hourly candles and ticks;
- the news calendar.

Prices are the chart (bid) price unless marked as the ask. Every trade is £10 a point.

## Market today
| Time (UTC) | What price did |
|---|---|
| 00:00–05:40 | quiet, 12783–12802 |
| 05:45–06:20 | rally to 12815, out of the overnight range |
| 06:20–07:15 | stalled under **Major resistance 12810.5–12817.2** (historical daily swing high); high 12817.7 at 06:45 |
| 07:00 | **UK retail sales (high impact)**: the 07:00 candle went up to 12815.4 |
| 07:15–07:40 | **fell 37 pips** to 12780.3 |
| 07:40–09:50 | **range 12773.5–12793** |
| 09:50–10:00 | spike to 12796.5 (ask 12798.0 at 10:00:25) |
| 10:00–10:20 | back to 12777.3 |
| 10:30–11:50 | climbed back to 12802 |

**Analyser state:**
- trend up 06:20–06:30;
- consolidation 06:30–07:35;
- emerging down from 07:35;
- **trend down (slow grind) 08:00–10:50**, through what was in fact a 20-pip range;
- consolidation from 10:50.

## P&L by strategy (bot records)
| Strategy | Closed | Pips | £ | Open at 11:50 |
|---|---|---|---|---|
| Level reversal | 2 (0 won) | −25.7 | −257.00 | – |
| STP structural | 2 closed (−16.8, 0.0) + half of 06:12 SELL (+8.7 on £5) | −16.8 + half | −168.00 + 43.50 = **−124.50** | SELL rest (stop at break-even, TP 12750), BUY 10:43 |
| Slow grind | 1 | −15.0 | −150.00 | – |
| Breakout | 1 | −12.0 | −120.00 | – |
| Range trade | 2 (1 won) | −2.5 | −25.00 | – |
| Momentum | 0 | – | – | SELL 07:40 at 12787.7 |
| LSR | 0 | – | – | SELL 08:35 at 12785.9 |
| EMA Pullback | 0 | – | – | – |
| **Total realised** | **8 + one half** | **−72.0** (+ half) | **−676.50** | about −£190 open at 11:50 (bid 12801.3 / ask 12802.8) |

**Open trades at 11:50:**
- **STP SELL rest:** +8.0 on £5, about +£40.
- **STP BUY 10:43:** +9.0, about +£90.
- **Momentum SELL:** −15.1, about −£151. Its trailing stop at the broker is 12807.4.
- **LSR SELL:** −16.9, about −£169. Its stop is 12803.9.

## The losing trades
| Trade | Why it was taken (its records) | Market at entry | Entry justified? | Execution | Management |
|---|---|---|---|---|---|
| **06:10 Breakout BUY 12808.1, −12.0** | consolidation breakout (close 12807.0 over the upper band 12806.0), entered above the breakout candle high 12807.5 | 2.4 pips under Major resistance 12810.5–12817.2, where STP was publishing a SELL | valid by its rules; poorly placed, buying straight into a Major zone | normal: opened 0.6 past its trigger on a candle open | none possible (best +8.1). Stopped at 07:23 in the post-retail-sales drop |
| **06:10 Level reversal BUY 12807.5, −9.9** | bounce off round number 12800 / previous-day high 12800.6 (pierce 05:55, trigger 06:10) | the same resistance; its own premise said the destination (Major 12810.5–12817.2) was "**already arrived at entry**" | **weak:** no room to its destination at entry | normal | **helped:** the "rejected at Major 12810.5–12817.2" exit at 07:25 (12799.6) saved 4.9 pips against its stop |
| **07:05 STP BUY 12814.5 (rec. 198), −16.8** | zone entry, BUY zone 12804.9–12815.4, published 07:05:04 with price already in the zone | the STP SELL 197 (zone 12810.5–12817.2) had been open since 06:12 on the overlapping zone: **opposite STP plans on the same resistance**, as with 185/186 | allowed by the approved rules (OD-33, the zone, no opposing-entry change). Entered 0.9 pips from the zone top, so the stop was 16.8 pips | ask inside the zone, as designed. The 07:00 re-plan ran at 07:05 because the 06:00 hourly candle waited 5 minutes for the 5-minute candle missed during the 06:15 restart | none possible (best +2.9). Price fell through the zone break 12801.9 within 15 minutes; the SELL made +8.7 on its half |
| **08:03 Level reversal SELL 12780.3, −15.8** | bounce sell: pierce of round number 12800 at 07:30 (12803.2), reversal 07:35, confirmation 07:40, trigger 08:00 | **entered 23 pips below the level**, after a 37-pip fall, at the bottom of what became the 12773–12793 range; stop 29 pips away | **late:** the move it reacted to was over by the trigger | normal | closed at 10:00:08 by the hourly structure exit ("the range's top gave way… hourly higher highs and higher lows") at 12796.0, **the top of the 10:00 spike**. Price fell to 12777 by 10:20, then rose to 12802: holding would be about −22.5 now |
| **08:21 Slow grind SELL 12782.5, −15.0** | analyser trend down (slow grind) from 08:00; a 3-candle pause, entered on the break of its low | the "trend" was declared on the single news-driven drop; price then **ranged 12773–12793** for 1.5 hours | valid by its rules; the trend label did not match a ranging market | normal | stopped at 10:00:24 on the ask 12797.5, a genuine touch at the top of the spike with a normal 1.5-pip spread. Best +7.5, below its break-even threshold |
| **09:40 Range trade SELL 12787.1, −8.9** | third rejection test at the range top (Major 12792.0–12803.2, weekly S2) | range intact | yes | normal | closed at 10:00:10 by the same hourly structure exit at 12796.1, on the spike and 3.1 pips before its stop. Price then fell to 12777 (it would have been +10), but is now 12801 |
| **09:01 STP BUY 12778.7 (rec. 201), 0.0** | zone entry, BUY zone 12767.6–12778.7 (daily pivot), entered on the top edge | range low | yes | normal | best **+17.7** at 10:00, break-even at +13.2, then stopped at break-even at 10:14. The plan has no step between entry and the primary 12810.5 (31 pips), so nothing of the +17.7 was kept |

The winner, the **08:10 range trade SELL (+6.4)**, was a first-test rejection at the range top, closed at the opposite band.

## What caused today's loss
1. **Longs at resistance before UK retail sales: −£387.** The breakout BUY, the level reversal BUY and STP BUY 198 all opened at or just below Major 12810.5–12817.2. STP's own SELL 197 was open on the same zone at the same time. The release reversed price within 15 minutes of 07:15.
2. **Down-trend strategies in a range: −£308.** The analyser labelled the post-news drop a slow-grind down trend from 08:00 to 10:50. Price ranged 12773–12793 instead. The slow grind and the late level-reversal sell had no follow-through.
3. **The 10:00 spike.**
   - A 20-pip spike from 09:50 to 10:00 stopped the slow grind.
   - It coincided with the hourly structure exit, which closed the level reversal and range sells at its high.
   - That exit made **both closes worse at the time**. Measured against price now, it made no difference.
4. **No execution fault.**
   - Every fill was at or within 0.6 pips of its trigger.
   - Every stop was a genuine price touch.
   - No slippage, false alert or order problem appears in the records.

## EMA Pullback since this morning's deployment (06:15:51 restart, EMA21 cancel and intrabar on)
- **No trades, no ideas, no entries refused** since the restart. Four ideas were refused before it (23:05, 00:45, 05:35 ×2), on the analyser state (consolidation or ranging).
- **The hourly trend condition (step 0), from the stored hourly candles:**
  - qualified **BUY** 05:00–08:00 (8/13/20 in order and rising; slopes 1.0–1.8 pips/hour);
  - **not in order** 08:00–10:00;
  - in order but **slopes under the minimum** from 10:00 (−1.24 / −0.33 / 0.16).

  So **no SELL could arm** during the down move or the range.
- **In the BUY window:**
  - price touched the 5-minute 8 EMA from 06:40 to 07:35;
  - each entry level (3 pips above the last 5 candles' high) was 12819.6–12820.7, and the day's high was 12817.7, so none was reached;
  - at 07:00 the touch went beyond the 21 EMA (low 12804.9 against 12805.0), which the new immediate cancel would end at once;
  - the analyser state was consolidation from 06:30 to 07:35, so an idea would also have been refused.
- **Verdict:**
  - EMA Pullback correctly stayed out. A BUY in that window would have entered at the top before the 37-pip fall.
  - The revised features have **not yet been tested by a live entry**: no setup reached its entry.
  - The strategy keeps its armings, cancels and expiries in memory only, not in the records. So whether the intrabar arming and the 21 EMA cancel fired today cannot be confirmed from the records; the above is worked out from the candles.

## Limits
- Bot records only. The broker reconciliation of today is not done.
- The day is still running: Momentum, LSR and two STP trades are open.
