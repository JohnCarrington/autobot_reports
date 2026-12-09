# Slow trend recognition on the 5-minute analyser: minimum corrective design

9 December 2026. **Approved by the owner on 9 December 2026 and built:** commit `e78336b` on branch `analyser-slow-trend` (pushed), behind `ANALYSER_SLOW_TREND`; full suite 3,484 passed. Not deployed: see `deployment_request_slow_trend_20261209.md`. Production is unchanged (f01367a). This design is kept apart from the approved C-1 (P-TREND-IND, `TREND_STRATEGIES_INDEPENDENT`). Each can be approved, built and switched on without the other.

## 1. The problem in the method

The analyser decides whether there is direction from speed, measured over 30 minutes (6 candles) of the Bollinger bands. It does this in three places:

| Where | Test | What a 2–3 pip/hour trend shows |
|---|---|---|
| Trend proof (4fccb1f2) | outer band rising ≥ 0.5 pips/candle | 0.1–0.3: fails |
| Consolidation reading | middle band moving < 0.5 pips/candle, bands ≤ 14 wide | passes: the slow trend counts as consolidation |
| Ranging reading | both bands moving < 0.2 pips/candle, 100 EMA moved < 3 pips in 12 candles | often passes |

The 0.5 figure came from 161's consolidation detector, where it meant "flat". Used as "not flat" for a trend, it leaves a gap. A market moving 1.2 to 6 pips an hour is too slow for the proof, and it is "flat" by the consolidation reading.

The outer band has a second flaw. It is the middle band plus 2 standard deviations, so its slope is the trend's speed plus the change in volatility. After an impulse the bands contract, and the outer band falls while price makes new highs. On 8 December at 17:20 UTC everything in the proof passed except this one test. The upper band was moving −1.0 pips/candle and the middle band +1.0.

So a slow trend fails twice. It is not recognised (the proof fails). If it were recognised, the consolidation or ranging reading would end it within 2 candles ("ran out of steam").

The method needs to change in kind:
- A slow trend shows itself by **persisting**: price stays on one side of its mean, and its pullbacks hold.
- It does not show itself by **speed** over 30 minutes. At these rates the 30-minute displacement is inside the noise.

## 2. The correction (two changes, one switch)

Switch: `ANALYSER_SLOW_TREND`, off if left out. Off means the analyser is exactly as now. The change is in `analyser/states.py`, plus one counter in `analyser/features.py`. There are no new settings and no new numbers.

### ST-1: the proof accepts persistence as well as speed

In the trend proof, the condition "outer band sloping ≥ 0.5 pips/candle in the trend's direction" becomes:

> outer band sloping ≥ 0.5 pips/candle in the trend's direction (unchanged), **or** each of the last `ema100_flat_candles` (12) candles closed beyond the 100 EMA on the trend's side.

- Every other proof condition is unchanged:
  - a bounce failed under the 21 EMA and middle band on an earlier candle;
  - then a new extreme on the outer band;
  - 7/13/21 EMAs stacked for ≥ 3 candles;
  - the close beyond all four EMAs.
- Direction is still confirmed. The persistence must be in the emerging trend's own direction, and the emerging trend still has to start from a strong-level rejection or a breakout, as now.
- Why the 100 EMA: the analyser already uses it as a trend's side. The proof needs the close beyond it, and a trend ends on 2 closes back past it. A close beyond the 100 EMA is exactly the condition for the 100 EMA to move that way on that candle, because the new EMA lies between the old EMA and the close. So "12 closes above it" means "the 100 EMA rose on each of the last 12 candles".
- Why 12: `ema100_flat_candles` is the analyser's existing horizon for judging whether the 100 EMA is moving (the ranging reading's "100 EMA flat"). The question changes from "how many pips" to "which way, consistently" over the same horizon. The value was not tuned.
- Strong trends: any proof that passes today still passes. The speed route is untouched, and so is the strong-push/slow-grind typing.

### ST-2: a 30-minute flatness reading does not end a trend whose structure holds

In an emerging trend or a trend, the consolidation and ranging readings do not end it while its **last pullback holds**. For an up trend that means the last close is above the low of the pullback before the latest new high; for a down trend, below that pullback's high. The pullback is the existing "failed bounce" that comes before a new extreme. When a close breaks that pullback extreme, both readings apply again, exactly as now.

- It adds no exit and removes none. It only delays two existing ones while the trend's structure holds. The other exits are unchanged:
  - 2 closes back past the 100 EMA;
  - the 24-candle fade (no new extreme);
  - the cancel rules of an emerging trend;
  - the possible reversal;
  - an opposite strong-level rejection replacing an emerging trend.
- Why the exits use structure and not the 100 EMA: the 100 EMA lags. After a trend stops, price can range above it for hours (24 November 16:00–22:00; 1 December 03:45–06:30). I tried holding the trend while price stays beyond the 100 EMA. It kept such ranges as trends. The last pullback low gives way as soon as a range forms below it.

### What is not touched

- Slow grind's entry method, stops, targets, profit lock, management and trading hours.
- `strategies/common.py` and every other strategy's method.
- The Market Intelligence programme, STP structural, the planner, the order sender and the engine.
- The settings files: no new values.
- The emerging-trend start, cancel and replace rules.
- The strong-push test.

## 3. Check against the acceptance examples

This is an offline replay of the analyser's states only, through its own code, with the design added in a scratch copy. There are no trades and no P&L. With the switch off, the replay reproduces the recorded state changes for 7–9 December exactly. Times are UTC (UK time is the same in December).

### 8–9 December, the 46-pip rise (12978.6 at 12:00 → 13024.2 at 03:00)

What the move was made of:
- 12:00–15:00: a range from 12978 to 13003.
- 15:35–16:20: an impulse of about 25 pips.
- 16:00–21:00: a staircase of higher hourly highs and lows, about 1.5 pips/hour.
- 22:00–22:15: the rollover.
- 23:00–03:00: another slow staircase of about 10 pips.

| | Now | With ST-1 + ST-2 |
|---|---|---|
| 16:45–17:20 | emerging trend up; settles into consolidation at 18:15 | emerging trend up |
| 17:20 | proof fails (upper band −1.0/candle) | **trend up (slow grind)**: held above the 100 EMA for 22 candles |
| 18:00, 19:15 slow grind buy ideas | refused: state "emerging trend" / "consolidation" | state **trend up**: passes the 5-minute state table |
| 19:30–21:35 | emerging trend **down** from level rejections, consolidation | trend up continues |
| 21:55 | consolidation | ends: a close below the last pullback low, then the consolidation reading |
| 22:30 | **trend down** (caused by the rollover spike on the sell price) | no down trend |
| 23:00–03:00 | consolidation, ranging, emerging down | unchanged: not recognised (see section 4) |

Two points on the 18:00 and 19:15 ideas:
- ST-1/ST-2 alone do not let them trade. The Market Intelligence admission refused them as well: "regime RANGING 12978.4–13010.9" at 18:00, and "AT BARRIER up" at 19:15. With C-1 also on, they would reach slow grind's own checks.
- No new slow grind trade may open from 20:30 UK, so 17:25–20:30 was the tradeable part of this trend.

### Other named examples

**Slow trends, recognised now and not before:**

| Example | Now | With the correction |
|---|---|---|
| Slow up, 9 Nov | no trend | trend up 06:25–08:55 (the morning of the 05:25 live buy) |
| Slow up, 7 Dec | trend from 08:20 (strong push) | trend up from 06:10; strong push still typed at 08:25 |
| Slow down, 30 Nov | no trend | trend down 12:30–14:45 |
| Slow down, 3 Dec | no trend | trend down 02:15–05:40 |
| Slow down, 19 Nov | no trend | trend down 17:00–23:25 |

**Established trends, kept and in some cases held longer:**

| Example | Now | With the correction |
|---|---|---|
| 18 Nov trend day | trend 08:35–14:50 | trend 08:35–16:45 |
| 9 Nov | trend 16:50–19:20 | trend 16:50–21:40 |
| 11 Nov | trend 06:20–11:05 | trend 06:20–11:40 |

**Strong trends: every call is unchanged in start and end.**
- 10 Nov 13:10
- 11 Nov 14:10 (strong push)
- 19 Nov 07:30 (strong push)
- 1 Dec 13:25 (strong push)
- 4 Dec 11:30
- 7 Dec strong push typing

**Genuine ranges: no trend is called.**
- 8 Dec 02:00–08:00
- 9 Dec 01:45–04:15
- 1 Dec 03:45–06:30 (a post-trend range above the 100 EMA)

**The cost.** Across 2 November–9 December the correction adds 22 trend calls (or earlier starts) through the persistence route, 8 Dec included. About 8 of them came before a sustained move. The rest came in quiet markets that then stalled or turned. The existing exits ended most of those within 1.5 hours. Examples:
- 4 Nov 04:05
- 12 Nov 09:00
- 16 Nov 04:25
- 19 Nov 00:30
- 26 Nov 01:05
- 1 Dec 09:15
- 3 Dec 08:50
- 24 Nov 16:15–22:05: the move continued and then ranged above a lagging 100 EMA (the old analyser also called a trend there, 17:50–18:35).

The analyser cannot tell these apart from a slow trend when it makes the call: it is the same structure at the same speed. This is not a profitability test, and I have not judged the design on totals. The live IG DEMO remains the judge.

## 4. What this correction does not fix (owner's decision, not proposed)

1. **The impulse on 8 Dec, 15:35–16:20.** This was lost to the emerging-trend churn, not to the slope test. An emerging down trend came from a level rejection and was cancelled at 15:55; the emerging up trend started only at 16:45.
2. **The rollover.** At 22:00–22:15 the sell price drops while the spread widens: 12998.5 on 8 Dec, below the 100 EMA. The analyser reads that as price. Today it caused a false "trend down" at 22:30. It is a data question, separate from this design.
3. **A trend that starts very quietly** (8–9 Dec 23:00–03:00). No emerging up trend lasted:
   - opposite level rejections replaced it (the owner's 7 November rule);
   - its breakouts were cancelled by 2 closes back inside the bands.
   
   Recognising it would need a new way to *start* an emerging trend, for example from the same persistence. That would be an added mechanism, beyond the minimum, and I have not tested it.

## 5. If approved: build and tests

- A branch from f01367a, kept apart from the C-1 branch.
- `analyser/features.py`: a counter of consecutive closes beyond the 100 EMA, worked out over the warm-up and the week. It is derived from the candles only, so a replay matches a live run.
- `analyser/states.py`, behind `ANALYSER_SLOW_TREND`:
  - the extra proof route (ST-1);
  - the last-pullback tracking and the exit deferral (ST-2);
  - reasons that name which route proved the trend ("held above the 100 EMA for N candles") and why a reading was deferred.
- Documentation: `docs/ANALYSER.md`, the docstring of `states.py`, and `.env.example`.
- Technical tests:
  - each route;
  - the pullback break re-enabling the readings;
  - the switch off giving exactly today's behaviour;
  - the replay matching a run that never stopped.
- Real-candle acceptance tests on the examples in section 3:
  - 8 Dec trend up from 17:20 and no 22:30 down trend;
  - 9 Nov, 3 Dec and 19 Nov slow trends;
  - the strong-trend calls unchanged;
  - 8 Dec 02:00–08:00 and 9 Dec 01:45–04:15 with no trend.
- The full suite, then a deployment request. No production change without the owner's approval.
