# STP structural: may a setup trigger an entry into a later same-direction recommendation?

11 December 2026. Research and replay only. IG DEMO, the deployed rules and /opt/autobot were not changed, and no service was restarted.

All figures below are **replay figures**, not broker results. They come from the offline harness `~/research/stp_sg_20261210` (commits cfb18e2 and fd08503).

## Summary

- **10 December 14:00 SELL.** Under both alternatives an eligible trigger fired after recommendation -146 became available at 14:00:10. It is the 12996.6 trigger of a setup that pierced at 13:10 against the previous recommendation, -145. The replay fills it at 12996.3 and it reaches the take-profit at 19:30: **+78.1**. The approved baseline does not take it.
- **Outside 10 December (17 Nov to 9 Dec):**
  - **Alternative A** admits 2 new trades, and both lose (−4.5 and −12.5). Net change: **−17.0 pips**; maximum drawdown rises from 41.5 to 46.0.
  - **Alternative B** never applies: no setup carried over from a completed recommendation to its successor on any other day. Its result is identical to the baseline.
- **On 10 December itself**, A also admits three more trades besides the 14:00 SELL (+6.8, −11.7, −3.3).
- **Recommendation:**
  - **Do not adopt A.** Outside the example it adds only losing trades.
  - **For B, the history is too thin to decide.** It applied once in 18 trading days, and that once is the example that prompted it. There is no evidence for or against it outside 10 December.

## 1. Reconstruction of 10 December

Sources: the planner's timestamped records (`issued.jsonl`, `recommendations.jsonl`), copied read-only on 11 Dec 09:17; the 5-minute bid/offer candles; and the other strategy's idea and fill times in the live journal.

| Time (UTC) | Event |
|---|---|
| 13:00:12 | -145 SELL created; zone 13002.5–13012.7 |
| 13:10 | -145 ACTIVE |
| 13:10, 13:15 | SELL setups pierce -145's zone (and the 13007–13018 group) |
| 13:20–13:45 | further SELL setups pierce only the 13007–13018 group (no live SELL recommendation's zone) |
| 13:35:00 | -145 COMPLETED (primary destination 13000.5 reached) |
| 14:00:00 | 14:00 candle opens: bid 12998.7 (offer 13000.2), high 12999.0, low 12982.7, close 12983.0 |
| **14:00:10** | **-146 SELL created and WAITING**: zone 12990.5–13000.5, intermediate 12978.6, primary 12917.3, invalidation on an hourly close ≥ 13003.5 |
| 14:00:25 | the other strategy's idea at 12993.6 (first reached then) |
| 14:00:26 | the other strategy's fill at 12992.7 |
| 14:05 | -146 "ambiguous" (the 14:00 candle began before creation; recorded only) |
| 14:10 | -146 ACTIVE |
| 19:20 / 19:25 | primary 12917.3 reached; -146 COMPLETED |

**Triggers in the 14:00 candle.** There were six SELL triggers: three at 12996.6 and three at 12998.1, from setups pierced between 13:10 and 13:45.

| Rule | Eligible trigger after 14:00:10? | Setup's original recommendation | First executable entry |
|---|---|---|---|
| Baseline | No. No setup pierced -146's zone, and the 14:00 candle's rejection does not count as reaching it at order time. | n/a | none |
| A | Yes. Any of the six triggers; the highest is 12998.1, inside -146's zone. | the 13:10/13:15 setups: -145; the others: none (they pierced only a zone that no live SELL recommendation used) | the first tick after about 14:00:10 with bid ≤ trigger; bid in (12993.6, 12998.1] |
| B | Yes, but only the 12996.6 triggers of the setups pierced at 13:10/13:15, which belonged to -145 (completed 13:35; -146 is its immediate same-direction successor) | -145 | the first tick after about 14:00:10 with bid ≤ 12996.6; bid in (12993.6, 12996.6] |

The other strategy's 14:00:25 idea at 12993.6 was *first reached* then. So from 14:00:10 to 14:00:25 the bid stayed above 12993.6 and at or below the 12999.0 high: always inside -146's zone, as the brief says.

**The replay** reads the state 15 s after the 5-minute boundary, so it sees -146. It takes the 12996.6 trigger and fills at 12996.3 after slippage, under both A and B. Key -146#t1; closed 19:30 at the take-profit destination; **+78.1**.

**Ordering the data cannot resolve:**
1. **Order of the bid against -146's creation.** No ticks are recorded, so it cannot be shown whether the bid crossed 12998.1 or 12996.6 before or after 14:00:10. Live re-checks the forming candle on every tick, so under A or B it would still enter at the first tick after creation with the price at or below the trigger. The data bounds the entry price but not the second.
2. **When the recommendation file was written.** Its exact second is not recorded (created 14:00:10 in the journal); the first tick after the write would see it.
3. **"Active".** I read "currently active" as production's live status (WAITING or ACTIVE). If only the ACTIVE status counts, -146 was not ACTIVE until 14:10. Then **neither A nor B** takes the 14:00 SELL: neither rule qualified any trigger in a later candle on 10 December.

## 2. Method

| Item | Setting (identical for all three runs) |
|---|---|
| Code | STP structural as deployed (5f7365f), only STP structural switched on (harness configuration STPFAST) |
| Dates | 4 engine runs per rule: 17 Nov 21:00 → 20 Nov 22:00, 22 Nov 21:00 → 27 Nov 22:00, 29 Nov 21:00 → 4 Dec 22:00, 6 Dec 21:00 → 10 Dec 21:00 UTC. Each week starts a fresh engine. |
| Planner | recorded live recommendations (journal copy 11 Dec 09:17), read 15 s after each 5-minute boundary |
| Costs | recorded bid/offer spread; slippage 0.3 pips; the broker's minimum-stop rule (4.0) as in dbbe48e |
| Rule change only | `qualify.py`, as follows. A trigger with no baseline match may qualify for another live same-direction recommendation whose zone contains the executable price: **A**, any such recommendation; **B**, only the immediate same-direction successor of a COMPLETED recommendation the setup pierced. For a qualified idea, the order-time "rejection candle reached the zone" check is satisfied for that zone and that candle only. Every other check is production's, unchanged: catch-up, zone break, binding, the D-8 one-trade-per-test key, trading hours, one position each way, price inside the zone at order time, and the recommendation's own targets, stop and invalidation. |

The baseline mode of the patched harness reproduced the efbb64c STP structural run trade for trade (12 of 12 identical), so the patch changes nothing when it is off.

## 3. Results (replay)

### Outside 10 December (17 Nov 21:00 – 9 Dec)

| Rule | Trades | Wins | Losses | Break-evens | Net pips | Change vs baseline | Max drawdown (pips) |
|---|---|---|---|---|---|---|---|
| Baseline | 24 | 9 | 12 | 3 | +73.4 | — | 41.5 |
| A | 26 | 9 | 14 | 3 | +56.4 | **−17.0** | 46.0 |
| B | 24 | 9 | 12 | 3 | +73.4 | 0.0 | 41.5 |

### 10 December only

| Rule | Trades | Wins | Losses | Break-evens | Net pips | Change vs baseline | Max drawdown (pips) |
|---|---|---|---|---|---|---|---|
| Baseline | 2 | 0 | 1 | 1 | −15.7 | — | 15.7 |
| A | 6 | 2 | 3 | 1 | +54.2 | +69.9 | 23.9 |
| B | 3 | 1 | 1 | 1 | +62.4 | +78.1 | 15.7 |

### Whole period (17 Nov 21:00 – 10 Dec 21:00)

| Rule | Trades | Wins | Losses | Break-evens | Net pips | Change vs baseline | Max drawdown (pips) |
|---|---|---|---|---|---|---|---|
| Baseline | 26 | 9 | 13 | 4 | +57.7 | — | 41.5 |
| A | 32 | 11 | 17 | 4 | +110.6 | +52.9 | 49.1 |
| B | 27 | 10 | 13 | 4 | +135.8 | +78.1 | 41.5 |

Notes on the tables:
- Break-even means a trade that closed at exactly 0.0.
- Drawdown is the largest peak-to-trough fall of cumulative pips, taken in closing order.

### Newly admitted trades

| Opened (UTC) | Dir | Fill | Pips | Close | Qualified for | Setup formed against | Rule |
|---|---|---|---|---|---|---|---|
| 24 Nov 19:00 | SELL | 13112.8 | −4.5 | 20:30 UK trading-hours close | 20261124-1900-24 | 20261124-1700-23 (SUPERSEDED at 19:00, not completed) | A |
| 4 Dec 17:05 | BUY | 13007.8 | −12.5 | stop | 20261204-1700-101 | no live recommendation | A |
| 10 Dec 08:00 | SELL | 13024.6 | +6.8 | take-profit | 20261210-0800-141 | no live recommendation | A |
| 10 Dec 12:00 | SELL | 13015.6 | −11.7 | stop | 20261210-1200-143 | no live recommendation | A |
| 10 Dec 13:00 | SELL | 13010.1 | −3.3 | closed before big news | 20261210-1300-145 | no live recommendation | A |
| 10 Dec 14:00 | SELL | 12996.3 | +78.1 | take-profit | 20261210-1400-146 | 20261210-1300-145 (COMPLETED 13:35) | A and B |

**Displaced baseline trades: none under either rule.** Every baseline trade opened and closed exactly as in the baseline.

**Why most of A's qualifications did not trade.** A qualified triggers on 22 distinct candles but opened only 6 trades. The other 16 were refused at order time by unchanged production rules:
- 8 were outside the trading hours;
- 5 found one STP structural trade already open in that direction;
- 3 found the D-8 test key already used by a baseline trade.

This is production's existing duplicate-order handling, applied unchanged.

B qualified a trigger exactly once in the whole history: 10 Dec 14:00. On 24 Nov 19:00 the earlier recommendation was superseded rather than completed, so B did not carry the setup over.

## 4. Dates covered and data limitations

- **Coverage.** Timestamped planner recommendations start on 17 Nov at 20:24; issued records start on 18 Nov at 00:00. The study therefore covers 17 Nov 21:00 to 10 Dec 21:00 UTC: 18 trading days, with 26 baseline trades.
- **Price gap.** The live price stream stopped from 29 Nov 23:10 to 30 Nov 11:55. Candles were later filled, but the planner issued no live recommendations in that window. There are also smaller gaps.
- **Planner versions.** The planner changed version during the period. The recorded live output is used as it was issued, not regenerated.
- **Timing.** The replay acts on 5-minute candles, with entries at the trigger price and the state read 15 s after each boundary. The earlier efbb64c runs read it at 4 s, which never sees the hourly analysis written about 10 s after the hour. With 15 s, an entry in the first 10 seconds of the hour may be credited when live would have needed a tick after the write.
- **No ticks.** Fill seconds and the order of events within a candle are not observable.
- **Sample size.** It is small: A changes 2 trades outside the example, and B none.

## 5. Recommendation

- **Alternative A: do not adopt.** Outside 10 December it admitted two trades, both from setups that had not formed against a completed recommendation, and both lost (−17.0 pips, drawdown +4.5). On 10 December its three extra trades besides 14:00 also net −8.2. A's gain comes entirely from the one 14:00 trade, which B also takes.
- **Alternative B: the history is too thin to decide.** It is the narrower rule and changed nothing on any other day. It neither displaced nor added a trade, so it carries no measured cost. But its only evidence is the 10 December example, and that example depends on reading "active" as WAITING-or-ACTIVE (see §1, point 3).
- **If the owner wants B anyway**, it is the version to consider. The evidence for it would be one replay trade. A way to build evidence without changing trading would be to log B-eligible triggers live, as an observation only. That would need the owner's approval, and nothing has been built for it.

## Files

- Harness `~/research/stp_sg_20261210`:
  - cfb18e2: qualify.py, tests/test_qualify.py, and the run.py/stpsrc.py settings.
  - fd08503: qual_report.py, qual_outcomes.py, results_qual_20261211.md, results_qual_outcomes_20261211.txt and the job files.
- Run outputs are in `out/qual/` (not committed). The journal copy is in `snap_journal_1211/` (not committed).
