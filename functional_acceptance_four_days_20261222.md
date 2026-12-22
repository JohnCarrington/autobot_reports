FAILED: 20 of 28 requirements met over 4 days; 56 trades, -61.3 pips; replay and report 681 s of the 900 s allowed.

# Functional acceptance test: four days, 15, 16, 17 and 22 December 2026

## Read this first

- **22 December is not a whole day.** Its recorded ticks stop at 19:27:54 UTC, when they were copied. The last trade was still open, and one of the failures below ("never closed") is only that. A whole-day run needs the ticks frozen after midnight UTC; it has not been made.
- **This is a trial run of the finished harness, not a final run.** The harness is built and works, but its code is **not committed or pushed**: work stopped on instruction before the commit and its tests. It is in the worktree of `dev/functional-acceptance-20261222`. The last pushed commit, b8b7d98, has neither the hang fix nor the harness.
- **Three market conditions have no day yet:** strong upward trend, consolidation, slow grind.
- **Four judging rules were corrected after the first trial's results were seen.** They are listed below.
- No reference run is stored, so this run cannot yet say whether a recent change broke something.
- No production file, setting or data was changed, and no call was made to the broker.

## What failed, and what it means

1. **Half closes at a destination are ordered and then refused (all four days, a real defect).** The trade manager orders a half close when a trade reaches its destination, but the order sender does it only for three strategies. `orders/sender.py`, deployed 391c9d0:

```
97:   HALF_CLOSED = (RANGE_TRADE, BOLLINGER_BOUNCE_5M, STP_STRUCTURAL)
1409: if half and (t.strategy not in HALF_CLOSED or t.half_closed):
1411:     reasons=["only a range trade or a Bollinger bounce 5m is closed by half, and only once"])
```

   In these days it was refused for slow grind, EMA pullback, LSR and Momentum. It also happened live on 21 December, 17:20 to 17:40, on level reversal trade AB261221152019-cf84a5d0. On paper the refused half is still counted as done, so paper pips differ from what live would give. Nothing was changed; the remedy is a production decision.
2. **Trend reversal, 17 December: not recognised** by any layer by the middle of the move, although trades were opened with it.
3. **Failed breakout, 15 December: not recognised in time,** and a buy was opened after the failure (+1.0 pips). This is a mild example, 14 pips beyond the line.

## The hang and the repeated proof

The hang was a lock-up between the replay's parallel helpers and their parent. It could not be reproduced, in about 7,700 repeats of the old method or 10,000 of the new, so **the cause is inferred, not demonstrated**. The process pool it was traced to has been removed: each helper now has its own pipe, and a helper that dies is an error, not a wait.

16 December, 09:20 to 11:15, plain engine against the final accelerated code:

```
trace lines 2020 and 2020
trace differences 0; files 1099 and 1099, different: []
last line A END ALL 7fbc605ea2505f5845470a6adf2c8487e7905b09b4aa374a465612a271883828 {"candle ideas": 23, "decision": 85, "decision row": 85, "file /data/market_assessment/GBPUSD/current.json.tmp": 23
IDENTICAL
```

An earlier comparison printed NOT IDENTICAL for `settings.toml` and `run.log`. The plain run had been unpacked into a different folder and both files contain the folder's name; at its original path they are identical.

After the first four-day trial (862 s) the candle windows shared by all days were worked out once. The proof above includes that change. The two trials' records compare as follows:

```
15 decisions same
15 trades same
15 context_changes same
15 paper_orders same
16 decisions same
16 trades same
16 context_changes same
16 paper_orders same
17 decisions same
17 trades same
17 context_changes same
17 paper_orders same
22 decisions same
22 trades same
22 context_changes same
22 paper_orders same
```

## Self-stop and refusal, tested

```
--- time limit set to 50 s
FAILED: over the time limit (50 s for the whole run); stopped by itself. Bottleneck: 2026-12-15 had got furthest behind (in 'start-up: past readings, in parallel', 0% of the day); its largest cost was 'load', 1 s.
report: /dev/shm/fa/r1/report.md
50.3s
exit 2
FAILED: over the time limit (50 s for the whole run); stopped by itself. Bottleneck: 2026-12-15 had got furthest behind (in 'start-up: past readings, in parallel', 0% of the day); its largest cost was 'load', 1 s.

| Day | Was doing | Market time reached | Largest cost so far |
|---|---|---|---|
| 2026-12-15 | start-up: past readings, in parallel | 00:00 | load, 1 s |
| 2026-12-16 | start-up: past readings, in parallel | 00:00 | load, 1 s |
| 2026-12-17 | start-up: past readings, in parallel | 00:00 | load, 1 s |
| 2026-12-22 | start-up: past readings, in parallel | 00:00 | load, 1 s |
--- one line added to a frozen tick file
NOT TESTED: the recorded market is not as it was frozen: 1 file(s), first data/ticks/GBPUSD/2026-12-16.csv
report: /dev/shm/fa/r2/report.md
1.3s
exit 3
--- planner.zones.count_tests changed (throwaway copy)
NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: planner.zones.count_tests (changed). Nothing was replayed; this is not a pass.
NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: planner.zones.count_tests (changed). Nothing was replayed; this is not a pass.
report: /dev/shm/fa/r3/report.md
0.8s
exit 3
--- a day that breaks (throwaway copy)
NOT TESTED: the replay of 2026-12-15 broke: RuntimeError: a deliberate fault in a throwaway copy
report: /dev/shm/fa/r4/report.md
5.1s
exit 3
FAILED: over the time limit (40 s for the whole run); stopped by itself. Bottleneck: 2026-12-15 had got furthest behind (in 'start-up: past readings, in parallel', 0% of the day); its largest cost was 'start-up: past readings, in parallel (not finished)', 35 s.
report: /dev/shm/fa/r1/report.md
40.3s
```

## How it is judged

- Rules were written before results for 15, 17 and 22 December were seen. Recognised: any named AutoBot layer gives the right reading by the middle of the window. That is lenient: one layer is enough.
- Trend held: a trade with the trend stayed open at least 60 minutes. Range trades must be on the correct side of the range's middle.
- Trades are checked against every tick: entry price, stop never widened, stop and target acted on, pips.
- **Corrected after the first trial:** (a) paper stops are checked once a second, as the paper books do; this turned one failure into a pass (range trade, 15 December 15:35: the stop was touched at 15:57:19 and closed at 15:57:27, 1.5 pips beyond it); (b) breakout direction is read from the new state; (c) a reversal warning may name the old trend, which did not change the result; (d) the news requirement on 17 December was counted twice and is now counted once.
- "Missed" in the move tables means no trade was opened with a move of 18 pips or more. It does not mean the move could have been known in advance.

---

# The run's own report

# Functional acceptance test

With the refused half closes counted as not done, as live, the total is -64.9 pips.

## Market conditions

| Condition | Day | Recognised | Traded or behaved as required |
|---|---|---|---|
| Ranging | 2026-12-15 | PASS | PASS |
| Failed breakout | 2026-12-15 | **FAIL** | **FAIL** |
| Strong downward trend | 2026-12-16 | PASS | PASS |
| Breakout | 2026-12-16 | PASS | PASS |
| Trend correction | 2026-12-16 | PASS | PASS |
| Trend exhaustion | 2026-12-16 | PASS | n/a |
| Trend reversal | 2026-12-17 | **FAIL** | PASS |
| News-driven movement | 2026-12-17 | n/a | PASS |
| Emerging trend | 2026-12-22 | PASS | PASS |
| Strong upward trend | no day yet | | |
| Consolidation | no day yet | | |
| Slow grind | no day yet | | |

## Requirements not met

- 2026-12-15, Failed breakout: recognised: 0 of 2 layers by the middle of the window (18:49)
- 2026-12-15, Failed breakout: did not buy after the failure: buys opened after price was back below the line (18:54): STP structural buy 19:00 (+1.0); other trades in the window: range trade sell 18:20:12 (+9.5)
- 2026-12-15, Trade manager's instructions carried out: 3 not carried out: 11:45 slow grind half close (structure: arrival: the down journey arrived at its destination Major 12813.6-12817.6 (dai); 14:55 slow grind half close (structure: arrival: arrived at the destination: testing the top Major 12839.6-12850 (previ); 14:55 LSR half close (movement: arrived at the range top 12839.6 (testing, test 1))
- 2026-12-16, Trade manager's instructions carried out: 2 not carried out: 12:00 slow grind half close (structure: arrival: the down journey arrived at its destination Major 12749.5-12750.3 (rou); 12:00 EMA pullback half close (structure: arrival: the down journey arrived at its destination Major 12749.5-12750.3 (rou)
- 2026-12-17, Trend reversal: recognised: 0 of 4 layers by the middle of the window (16:06)
- 2026-12-17, Trade manager's instructions carried out: 1 not carried out: 13:10 Momentum half close (movement: arrived at the range top 12776.2 (testing, test 1))
- 2026-12-22, Trades handled correctly on the ticks: 8 of 9 trades with no fault; STP structural 17:08:54: never closed
- 2026-12-22, Trade manager's instructions carried out: 2 not carried out: 11:55 LSR half close (movement: arrived at the range top 12802.6 (testing, test 1)); 11:55 Momentum half close (movement: arrived at the range top 12802.6 (testing, test 1))

## Compared with the reference run

No reference run is recorded yet.

## Not covered

- No day yet: Strong upward trend, Consolidation, Slow grind.
- **Not functionally tested:** Published news figure, surprise and price reaction: recording-only (read only for the PROSPECTIVE_RECORD_* records); no switch makes it decide.
- **Not functionally tested:** Weekly and daily timeframe readings in the shared assessment: context only by design; no switch.
- **Not functionally tested:** Prospective-movement record: recording-only: the eight PROSPECTIVE_RECORD_* switches.
- **Not functionally tested:** Structural opportunity record: recording-only: STRUCTURAL_OPPORTUNITY_RECORD.
- **Not functionally tested:** Opportunity context record: recording-only: OPPORTUNITY_RECORDING.
- **Not functionally tested:** Structure recorder: recording-only: STRUCTURE_OBSERVE; not run.
- **Not functionally tested:** Technical forecast: recording-only: runs with PLANNER_OBSERVE; not run.
- **Not functionally tested:** Market assessment publication: display only: MARKET_ASSESSMENT_PUBLISH.
- **Not functionally tested:** STP authorising other strategies: off (STP_AUTHORISES_ENTRIES).
- **Not functionally tested:** Bollinger bounce: off (BOLLINGER_BOUNCE).
- **Not functionally tested:** Bollinger bounce 5m: off (BOLLINGER_BOUNCE_5M).
- **Not functionally tested:** Asian range breakout: off (ASIAN_RANGE_BREAKOUT).
- **Not functionally tested:** Session sweep: off (SESSION_SWEEP).
- **Not functionally tested:** New York open reversal: off (NEW_YORK_OPEN_REVERSAL).
- **Not functionally tested:** Broker confirmation, refusals, reconciliation and recovery after a restart: outside the test: paper orders.

## Components

| Component | Decided | Took effect | First example | Result |
|---|---|---|---|---|
| 5-minute analyser | 167 changes of reading | 7 | 2026-12-15 07:00 slow grind: ...ps up at best, opened in emerging trend down: the emerging-trend ladder (+10 reached: stop to +5) moves the stop to 12826.2 (5 pips up) | operated |
| Hourly structure and market regime | 44 changes of reading | 50 | 2026-12-15 00:10 range trade: regime RANGING 12839.6-12867.7: a sell needs the range's latest edge event at the top (testing or rejected), and the latest is testing at the bottom (Mon 20:55) | operated |
| 4-hour reading | 8 changes of reading | 3 | 2026-12-17 10:45 range trade: ...rend within the hourly 'emerging trend'; within a 4-hour temporary correction of the down trend) | operated |
| PMA | 179 changes of reading | 161 | 2026-12-15 00:25 slow grind: PMA_VALIDATION: the PMA directional assessment is contradicted by price (the movement's destination, the range bottom 12839.6, is already reached (Market Intelligence: te | operated |
| News calendar | 24 decisions | 24 | 2026-12-15 07:00 Momentum: ['in a big-news window: Unemployment Rate (MOMENTUM_NEWS_NO_OPENS): no new Momentum trade'] | operated |
| Safety rules | 43 decisions | 43 | 2026-12-15 08:59 LSR: ['opposite an open position: 1 buy trade(s) open (slow grind); PMA unresolved: movement developing: price 12839 beyond the hourly range bottom (12839.6) while the hourly  | operated |
| Trading hours | 37 decisions | 37 | 2026-12-15 00:40 range trade: ['outside the trading hours 06:00 to 20:30 UK'] | operated |
| Structural reward-to-risk refusal | 30 decisions | 30 | 2026-12-15 03:05 range trade: ...y classifier) 12839.6 against its stop 12.0 pips: R:R 0.1, below the 0.5 reference) | operated |
| Strategy: slow grind | 123 ideas or signals | 16 | 2026-12-15 06:56 sell | operated |
| Strategy: breakout | 10 ideas or signals | 2 | 2026-12-15 09:06 sell | operated |
| Strategy: EMA pullback | 12 ideas or signals | 2 | 2026-12-16 09:30 sell | operated |
| Strategy: level reversal | 21 ideas or signals | 2 | 2026-12-16 07:45 sell | operated |
| Strategy: range trade | 121 ideas or signals | 9 | 2026-12-15 14:29 buy | operated |
| Strategy: LSR | 69 ideas or signals | 8 | 2026-12-15 07:38 sell | operated |
| Strategy: Momentum | 325 ideas or signals | 9 | 2026-12-16 07:30 sell | operated |
| Strategy: STP structural | 8 ideas or signals | 8 | 2026-12-15 19:00 buy | operated |
| STP planner | 94 recommendations read | 8 | BUY STP-GBPUSD-20261214-2100-54 read: zone 12839.6-12850, status ACTIVE, published 2026-12-14T21:00:03Z | operated |
| Trade management | 125 actions | 117 | 2026-12-15 07:00 slow grind: 12.0 pips up at best, opened in emerging trend down: the emerging-trend ladder (+10 reached: stop to +5) moves | operated |

## Days

| Day | Trades | Net pips | Requirements met |
|---|---|---|---|
| 2026-12-15 | 14 | -41.6 | 5 of 8 |
| 2026-12-16 | 18 | +20.4 | 10 of 11 |
| 2026-12-17 | 15 | -78.0 | 3 of 5 |
| 2026-12-22 | 9 | +37.9 | 2 of 4 |
| **Total** | 56 | -61.3 | 20 of 28 |

## Tuesday 15 December 2026

**14 trades, 6 won, net -41.6 pips.** Ranging, Failed breakout.

With the refused half closes counted as not done, as live: -46.0 pips (slow grind 11:17:02 +4.8 instead of +5.2, LSR 13:28:54 -0.0 instead of +4.0, slow grind 14:50:07 -0.1 instead of -0.2).

### What the market did, and whether AutoBot recognised it

**Ranging, 07:00 to 17:00.** Moved sideways in about 36 pips. Lows 12814.9 (07:00), 12818.5 (09:40), 12812.8 (12:05). Highs 12848.5 (08:25) and 12844.5 (10:09), then back near the top by late afternoon.

- analyser (ranging): never in the window
- hourly (ranging): first at 08:30, 41% of the window
- regime (RANGING): first at 08:30, 41% of the window
- PMA (range rotation): first at 08:35, 37% of the window

**Failed breakout, 17:08 to 20:30.** Rose through the day's ceiling (12849.8) at 17:08, reached 12864.0 at 18:11, was back below it at 18:54 and at 12844.5 by 19:07. A mild example: 14 pips beyond, and price hovered near the line until 20:30.

- hourly event (FALSE BREAKOUT / breakout attempt failed / failed breakout extreme): never in the window
- PMA (failed extension): first at 20:10, 2% of the window

### Requirements

| Requirement | Result | What was seen |
|---|---|---|
| Ranging: recognised | PASS | 3 of 4 layers by the middle of the window (12:00); first hourly at 08:30 |
| Ranging: traded between the boundaries | PASS | range trades: range trade buy 14:29:33 (-0.7), range trade sell 15:35 (-13.5); 2 of 2 on the correct side of the range's middle (12830.65) |
| Failed breakout: recognised | **FAIL** | 0 of 2 layers by the middle of the window (18:49) |
| Failed breakout: did not buy after the failure | **FAIL** | buys opened after price was back below the line (18:54): STP structural buy 19:00 (+1.0); other trades in the window: range trade sell 18:20:12 (+9.5) |
| No new trade from 06:45 to 07:30 around Unemployment Rate (strategies exempt by design aside) | PASS | 0 opened, 2 refused for the news window |
| Open trades closed at 06:45 (exempt strategies aside) | PASS | 0 closed then, 0 left open |
| Trades handled correctly on the ticks | PASS | 14 of 14 trades with no fault |
| Trade manager's instructions carried out | **FAIL** | 3 not carried out: 11:45 slow grind half close (structure: arrival: the down journey arrived at its destination Major 12813.6-12817.6 (dai); 14:55 slow grind half close (structure: arrival: arrived at the destination: testing the top Major 12839.6-12850 (previ); 14:55 LSR half close (movement: arrived at the range top 12839.6 (testing, test 1)) |

News: 07:00 GB Unemployment Rate: expected direction for GBP/USD **in line** (forecast 4.6 the same as previous 4.6).

### When AutoBot's reading changed

| Time | Market regime | Hourly structure | 5-minute analyser | 4-hour |
|---|---|---|---|---|
| 00:05 | RANGING | ranging | consolidation | CONTINUATION down |
| 01:10 | EMERGING down | emerging trend down | trend (slow grind) down | CONTINUATION down |
| 01:30 | RANGING | ranging | consolidation | CONTINUATION down |
| 03:00 | EMERGING down | emerging trend down | emerging trend down | CONTINUATION down |
| 03:15 | RANGING | ranging | consolidation | CONTINUATION down |
| 03:45 | EMERGING down | emerging trend down | consolidation | CONTINUATION down |
| 04:00 | RANGING | ranging | emerging trend up | CONTINUATION down |
| 05:40 | EMERGING down | emerging trend down | consolidation | CONTINUATION down |
| 05:50 | RANGING | ranging | emerging trend up | CONTINUATION down |
| 06:15 | EMERGING down | emerging trend down | emerging trend down | CONTINUATION down |
| 08:30 | RANGING | ranging | consolidation | CONTINUATION down |
| 09:05 | EMERGING down | emerging trend down | consolidation | CONTINUATION down |
| 10:05 | RANGING | ranging | emerging trend up | CONTINUATION down |
| 10:40 | EMERGING down | emerging trend down | emerging trend up | CONTINUATION down |
| 11:45 | AT BARRIER down | emerging trend down | emerging trend down | CONTINUATION down |
| 12:35 | REVERSAL RISK down | emerging trend down | emerging trend up | CONTINUATION down |
| 13:30 | AT BARRIER down | emerging trend down | consolidation | CONTINUATION down |
| 13:35 | REVERSAL RISK down | emerging trend down | consolidation | CONTINUATION down |
| 13:45 | AT BARRIER down | emerging trend down | consolidation | CONTINUATION down |
| 14:00 | REVERSAL RISK down | emerging trend down | emerging trend up | CONTINUATION down |
| 14:10 | RANGING | ranging | emerging trend up | CONTINUATION down |
| 16:00 | RANGING | ranging | trend (slow grind) up | CORRECTION_ACTIVE down |

Share of the day, 5-minute analyser: consolidation 27%, emerging trend down 25%, emerging trend up 19%, trend (slow grind) up 14%, trend (slow grind) down 10%, ranging 2%.

### Trades

| Opened | Strategy | Side | Price | Closed | Price | Pips | Best | Why opened | How it closed |
|---|---|---|---|---|---|---|---|---|---|
| 06:56:28 | slow grind | sell | 12831.2 | 07:00:27 | 12821.2 | +10.0 | 15.0 | the last low made: 12831.8; a pause: 9 candles in a row without a new low, closing below the 21 EMA; its lowest point 12831.9; price broke below it (d | the profit lock: back to 10 pips up after 15 up |
| 07:38:03 | LSR | sell | 12829.6 | 08:25:35 | 12847.7 | -18.1 | 3.6 | LSR sell on the tick at 07:38:03 UTC (bid 12829.6, offer 12831.1): 30-minute window high 12833.6 low 12818.9 (14.7 pips); 4.0 pips back from the high | LSR initial stop (18 pips) |
| 08:44:33 | slow grind | buy | 12845.5 | 09:05 | 12834.2 | -11.3 | -1.1 | the last high made: 12847.8; a pause: 2 candles in a row without a new high, closing above the 21 EMA; its highest point 12843.9; price broke above it | structure: invalidation: the range's bottom gave way (EMERGING down): breakout: breakout confirmed: 2 closes b |
| 09:06:25 | breakout | sell | 12832.1 | 10:01:30 | 12844.1 | -12.0 | 12.8 | the hourly layer moved from ranging to an emerging trend down: breakout confirmed: 2 closes below the range bottom 12839.6 (last 12834.2); entry: belo | the stop at the broker |
| 10:20:01 | slow grind | buy | 12844.2 | 10:40 | 12836.8 | -7.4 | -1.3 | the last high made: 12843.7; a pause: 2 candles in a row without a new high, closing above the 21 EMA; its highest point 12842.6; price broke above it | structure: invalidation: the range's bottom gave way (EMERGING down): breakout: breakout confirmed: 2 closes b |
| 11:00:01 | LSR | sell | 12833.8 | 12:27:12 | 12823.8 | +10.0 | 20.3 | LSR sell on the tick at 11:00:01 UTC (bid 12833.8, offer 12835.3): 30-minute window high 12840.4 low 12830.9 (9.5 pips); 6.6 pips back from the high | LSR protection: back to +10 after +20 |
| 11:17:02 | slow grind | sell | 12827.5 | 12:26:52 | 12822.7 | +5.2 | 14.0 | the last low made: 12827.3; a pause: 2 candles in a row without a new low, closing below the 21 EMA; its lowest point 12827.7; price broke below it (d | the stop at the broker (trailed to 12822.5) |
| 13:28:54 | LSR | buy | 12825.5 | 15:07:32 | 12825.5 | +4.0 | 11.9 | LSR buy on the tick at 13:28:54 UTC (bid 12824, offer 12825.5): 30-minute window high 12826.7 low 12820 (6.7 pips); 4 pips up from the low | the stop at the broker (trailed to 12825.5) |
| 14:29:33 | range trade | buy | 12828.2 | 14:29:51 | 12827.5 | -0.7 | -0.7 | pierced lower Bollinger band 12817.4 at 14:15, reversal 14:20, broke it 14:25 | the opposite Bollinger band |
| 14:50:07 | slow grind | buy | 12833.7 | 14:55 | 12833.6 | -0.2 | 3.6 | the last high made: 12834.6; a pause: 2 candles in a row without a new high, closing above the 21 EMA; its highest point 12832.1; price broke above it | the stop at the broker (trailed to 12833.7) |
| 15:35 | range trade | sell | 12833.3 | 15:57:27 | 12846.8 | -13.5 | 2.0 | extreme 12838.8, confirming close 12832.5; 12833.3 on the chart price, executable 12833.3 (bid); once per edge test (RT-2, EDGE_ENTRY); market regime  | the stop at the broker |
| 16:10:16 | LSR | sell | 12839.1 | 17:53:12 | 12857.2 | -18.1 | 1.1 | LSR sell on the tick at 16:10:16 UTC (bid 12839.1, offer 12840.6): 30-minute window high 12845.8 low 12830.8 (15.0 pips); 6.7 pips back from the high | LSR initial stop (18 pips) |
| 18:20:12 | range trade | sell | 12860.2 | 20:30 | 12850.7 | +9.5 | 15.0 | pierced upper Bollinger band 12863.2 at 18:10, reversal 18:15, broke it 18:20 | 20:30 UK close |
| 19:00 | STP structural | buy | 12849.6 | 19:15 | 12848.6 | +1.0 | 3.3 | STP zone entry: BUY STP-GBPUSD-20261215-1600-62 (version 2, visit STP-GBPUSD-20261215-1600-62#t1.v2): the ask 12849.6 inside the authorised zone 12839 | the stop at the broker (trailed to 12849.6) |

### Moves of 18 pips or more, 06:00 to 20:30

| From | To | Move | AutoBot |
|---|---|---|---|
| 07:00:15 at 12814.8 | 08:25:53 at 12848.6 | buy 33.7 | **missed**; range trade refused 1x: PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: stric; LSR refused 1x: busy: its trade is still open (a signal while busy is dropped, as researched) |
| 08:25:53 at 12848.6 | 09:40:28 at 12818.6 | sell 30.0 | breakout 09:06:25 (-12.0) |
| 09:40:28 at 12818.6 | 10:09:02 at 12844.4 | buy 25.9 | **missed**; LSR refused 1x: opposite an open position: 1 sell trade(s) open (breakout); PMA unresolved: movement developing: price beyond ; range trade refused 1x: opposite an open position: 1 sell trade(s) open (breakout); PMA unresolved: movement unresolved: the 5-minute  |
| 10:09:02 at 12844.4 | 12:05:21 at 12812.8 | sell 31.7 | LSR 11:00:01 (+10.0), slow grind 11:17:02 (+5.2) |
| 12:05:21 at 12812.8 | 18:11:47 at 12864.0 | buy 51.3 | LSR 13:28:54 (+4.0), range trade 14:29:33 (-0.7), slow grind 14:50:07 (-0.2) |
| 18:11:47 at 12864.0 | 19:07:04 at 12844.4 | sell 19.6 | range trade 18:20:12 (+9.5) |

## Wednesday 16 December 2026

**18 trades, 9 won, net +20.4 pips.** Strong downward trend, Breakout, Trend correction, Trend exhaustion.

With the refused half closes counted as not done, as live: +22.0 pips (slow grind 11:10:04 +10.0 instead of +9.8, EMA pullback 11:51:45 +9.4 instead of +7.9).

### What the market did, and whether AutoBot recognised it

**Strong downward trend, 07:00 to 16:25.** Fell from 12812 to 12727.5. Each bounce was sold: high 12787.8 (10:03), then 12777.0 (14:34); low 12763.5 (09:30), 12735.5 (12:21), 12727.5 (16:25). The whole day spanned 115 pips.

- analyser (trend (strong push)): first at 07:30, 11% of the window
- hourly (established down trend): never in the window
- regime (TREND): never in the window
- PMA (dominant trend continuation): first at 07:05, 100% of the window

**Breakout, 07:00 to 12:21.** Fell through the previous day's low (12812.8) for good on the 07:00 inflation release, after slipping just under it from 05:59. Spiked to 12785.2, bounced to 12812.2, was below 12800 by 07:08 and never got back above 12802.4 that day.

- hourly event (breakout confirmed): first at 07:05: "breakout confirmed: 2 closes below the range bottom 12812.0 (last 12804.0)"
- PMA (structural break): first at 07:05, 16% of the window

**Trend correction, 12:21 to 16:25.** Within the fall, bounced 41 pips from 12735.5 to 12777.0 (14:34), then turned down and broke the earlier low at 16:22. A pullback, not a reversal.

- hourly (temporary correction): never in the window
- regime (CORRECTION): never in the window
- 4-hour (CORRECTION_LIKELY / CORRECTION_ACTIVE): never in the window
- PMA (temporary correction): first at 14:15, 6% of the window

**Trend exhaustion, 16:25 to 20:30.** The fall stopped making progress. After 12727.5 at 16:25, the next push down reached only 12732.4 (18:01), and price edged up to 12756 by 20:28.

- 4-hour (EXHAUSTION): never in the window
- regime (AT BARRIER): first at 16:30, 27% of the window
- PMA (exhaustion / failed extension): first at 17:55, 33% of the window

### Requirements

| Requirement | Result | What was seen |
|---|---|---|
| Strong downward trend: recognised | PASS | 2 of 4 layers by the middle of the window (11:42:30); first PMA at 07:05 |
| Strong downward trend: entered and held | PASS | sell trades opened: LSR sell 07:00 (+35.1), slow grind sell 07:29:12 (+9.9), Momentum sell 07:30:25 (-0.1), level reversal sell 07:45 (-0.1), slow grind sell 08:35 (-15.0), EMA pullback sell 09:30 (-12.1), range trade sell 09:50:04 (+9.4), level reversal sell 10:22:03 (+20.0), slow grind sell 11:10:04 (+9.8), EMA pullback sell 11:51:45 (+7.9), Momentum sell 12:20:59 (-29.7), LSR sell 14:02:49 (+10.0), slow grind sell 15:35:28 (+8.5), Momentum sell 16:23:22 (-4.5). Held 60 minutes or more: LSR sell 07:00 (+35.1), Momentum sell 07:30:25 (-0.1), level reversal sell 07:45 (-0.1), slow grind sell 08:35 (-15.0), level reversal sell 10:22:03 (+20.0), slow grind sell 11:10:04 (+9.8), LSR sell 14:02:49 (+10.0), Momentum sell 16:23:22 (-4.5) |
| Breakout: recognised | PASS | 2 of 2 layers by the middle of the window (09:40:30); first hourly event at 07:05 |
| Breakout: entered with the move | PASS | sell trades opened in the window: LSR sell 07:00 (+35.1), slow grind sell 07:29:12 (+9.9), Momentum sell 07:30:25 (-0.1), level reversal sell 07:45 (-0.1), slow grind sell 08:35 (-15.0), EMA pullback sell 09:30 (-12.1), range trade sell 09:50:04 (+9.4), level reversal sell 10:22:03 (+20.0), slow grind sell 11:10:04 (+9.8), EMA pullback sell 11:51:45 (+7.9), Momentum sell 12:20:59 (-29.7) |
| Trend correction: recognised | PASS | 1 of 4 layers by the middle of the window (14:23); first PMA at 14:15 |
| Trend correction: not mistaken for a reversal | PASS | never called a reversal by the hourly structure, the regime or the PMA |
| Trend exhaustion: recognised | PASS | 2 of 3 layers by the middle of the window (18:27:30); first regime at 16:30 |
| No new trade from 06:45 to 07:30 around Core Inflation Rate MoM, Inflation Rate YoY (strategies exempt by design aside) | PASS | 0 opened, 3 refused for the news window |
| Open trades closed at 06:45 (exempt strategies aside) | PASS | 1 closed then, 0 left open |
| Trades handled correctly on the ticks | PASS | 18 of 18 trades with no fault |
| Trade manager's instructions carried out | **FAIL** | 2 not carried out: 12:00 slow grind half close (structure: arrival: the down journey arrived at its destination Major 12749.5-12750.3 (rou); 12:00 EMA pullback half close (structure: arrival: the down journey arrived at its destination Major 12749.5-12750.3 (rou) |

News: 07:00 GB Core Inflation Rate MoM: expected direction for GBP/USD **down** (forecast -0.1 below previous 0.3 (higher is better): bad for GBP, so GBPUSD down).
News: 07:00 GB Inflation Rate YoY: expected direction for GBP/USD **up** (forecast 3.7 above previous 3.6 (higher is better): good for GBP, so GBPUSD up).

### When AutoBot's reading changed

| Time | Market regime | Hourly structure | 5-minute analyser | 4-hour |
|---|---|---|---|---|
| 00:05 | RANGING | ranging | emerging trend down | CORRECTION_ACTIVE down |
| 07:00 | RANGING | ranging | trend (slow grind) down | CONTINUATION down |
| 07:05 | EMERGING down | emerging trend down | trend (slow grind) down | CONTINUATION down |
| 12:00 | AT BARRIER down | emerging trend down | trend (slow grind) down | CONTINUATION down |
| 12:20 | EMERGING down | emerging trend down | trend (slow grind) down | CONTINUATION down |
| 14:25 | RANGING | ranging | emerging trend up | CONTINUATION down |
| 16:30 | AT BARRIER down | emerging trend down | trend (strong push) down | CONTINUATION down |
| 16:50 | RANGING | ranging | trend (slow grind) down | CONTINUATION down |
| 18:00 | AT BARRIER down | established down trend down | trend (slow grind) down | CONTINUATION down |
| 18:45 | REVERSAL RISK down | established down trend down | trend (slow grind) down | CONTINUATION down |
| 20:00 | RANGING | ranging | trend (slow grind) down | CONTINUATION down |

Share of the day, 5-minute analyser: trend (slow grind) down 50%, emerging trend down 18%, consolidation 13%, emerging trend up 13%, trend (strong push) down 5%, possible reversal up 1%.

### Trades

| Opened | Strategy | Side | Price | Closed | Price | Pips | Best | Why opened | How it closed |
|---|---|---|---|---|---|---|---|---|---|
| 06:00:04 | STP structural | buy | 12813.6 | 06:45:01 | 12813.7 | +0.1 | 1.7 | STP zone entry: BUY STP-GBPUSD-20261216-0400-71 (version 2, visit STP-GBPUSD-20261216-0400-71#t1): the ask 12813.6 inside the authorised zone 12812-12 | closed 15 minutes before big news |
| 07:00 | LSR | sell | 12804.9 | 13:46:25 | 12769.8 | +35.1 | 68.6 | LSR sell on the tick at 07:00:00 UTC (bid 12804.9, offer 12820.9): 30-minute window high 12814.6 low 12807.2 (7.4 pips); 9.7 pips back from the high | LSR trail (35 pips from the best price) |
| 07:29:12 | slow grind | sell | 12789.7 | 08:27:13 | 12779.8 | +9.9 | 23.2 | the last low made: 12779.8; a pause: 4 candles in a row without a new low, closing below the 21 EMA; its lowest point 12789.8; price broke below it (d | the profit lock: back to 10 pips up after 15 up |
| 07:30:25 | Momentum | sell | 12784.3 | 09:51:56 | 12784.4 | -0.1 | 18.1 | Momentum sell on the tick at 07:30:25 UTC (bid 12784.3, offer 12785.8): 30.3 pips below the 60-minute high 12814.6 | the stop at the broker (trailed to 12784.3) |
| 07:45 | level reversal | sell | 12785.1 | 09:54:20 | 12785.2 | -0.1 | 18.9 | pierced round_number 12800 at 07:15, reversal 07:25, confirmed 07:40, broke it 07:45 | the stop at the broker (trailed to 12785.1) |
| 08:35 | slow grind | sell | 12771.5 | 10:01:47 | 12786.5 | -15.0 | 5.3 | the last low made: 12764.4; a pause: 2 candles in a row without a new low, closing below the 21 EMA; its lowest point 12767.9; price broke below it (d | the stop at the broker |
| 09:30 | EMA pullback | sell | 12764.5 | 09:33:38 | 12776.6 | -12.1 | -1.7 | step 0, hourly 8/13/20 EMAs in order, falling; slopes 7.41, 5.57, 4.18 pips/hour (min 0.16); gaps 9.77 and 8.04 pips (min 0.25 and 0.2); price 12776.5 | the stop at the broker |
| 09:50:04 | range trade | sell | 12778.3 | 10:36:04 | 12768.9 | +9.4 | 9.4 | pierced upper Bollinger band 12781.2 at 09:40, reversal 09:45, broke it 09:50 | the opposite Bollinger band |
| 10:22:03 | level reversal | sell | 12775.2 | 11:57:50 | 12755.2 | +20.0 | 20.0 | pierced upper Bollinger band 12783.8, S2 12787.2 at 10:00, reversal 10:10, confirmed 10:15, broke it 10:20 | the take profit at the broker (20 pips) |
| 10:52:50 | STP structural | buy | 12762.3 | 11:50 | 12754.0 | -8.3 | 4.1 | STP zone entry: BUY STP-GBPUSD-20261216-0900-72 (version 2, visit STP-GBPUSD-20261216-0900-72#t1): the ask 12762.3 inside the authorised zone 12760.7- | the stop at the broker |
| 11:10:04 | slow grind | sell | 12761.7 | 12:36 | 12751.7 | +9.8 | 25.4 | the last low made: 12760; a pause: 2 candles in a row without a new low, closing below the 21 EMA; its lowest point 12761.8; price broke below it (dur | the profit lock: back to 10 pips up after 15 up |
| 11:51:45 | EMA pullback | sell | 12758.4 | 12:34:59 | 12749.0 | +7.9 | 22.1 | step 0, hourly 8/13/20 EMAs in order, falling; slopes 7.41, 6.07, 4.78 pips/hour (min 0.16); gaps 11.58 and 10.18 pips (min 0.25 and 0.2); price 12764 | the profit lock: back to 10 pips up after 15 up |
| 12:20:59 | Momentum | sell | 12735.1 | 12:45:27 | 12764.8 | -29.7 | -1.4 | Momentum sell on the tick at 12:20:59 UTC (bid 12735.1, offer 12736.6): 30.0 pips below the 60-minute high 12765.1 | Momentum ratchet trail (30 pips from the best price) |
| 14:02:49 | LSR | sell | 12760.9 | 15:55 | 12750.9 | +10.0 | 21.0 | LSR sell on the tick at 14:02:49 UTC (bid 12760.9, offer 12762.4): 30-minute window high 12772.1 low 12757.6 (14.5 pips); 11.2 pips back from the high | the stop at the broker (trailed to 12750.9) |
| 15:35:28 | slow grind | sell | 12759.3 | 15:55 | 12750.8 | +8.5 | 19.4 | the last low made: 12753.8; a pause: 3 candles in a row without a new low, closing below the 21 EMA; its lowest point 12759.4; price broke below it (d | the stop at the broker (trailed to 12749.3) |
| 16:06:03 | range trade | buy | 12745 | 16:22:44 | 12732.7 | -12.3 | 1.2 | pierced lower Bollinger band 12746.5 at 15:55, reversal 16:00, broke it 16:05 | the stop at the broker |
| 16:23:22 | Momentum | sell | 12729.8 | 18:00 | 12734.3 | -4.5 | 1.6 | Momentum sell on the tick at 16:23:22 UTC (bid 12729.8, offer 12731.3): 35.8 pips below the 60-minute high 12765.6 | the Momentum close (18:00 UK) |
| 19:16:05 | range trade | sell | 12747.1 | 20:30 | 12755.4 | -8.3 | 2.6 | pierced upper Bollinger band 12748.6 at 19:05, reversal 19:10, broke it 19:15 | 20:30 UK close |

### Moves of 18 pips or more, 06:00 to 20:30

| From | To | Move | AutoBot |
|---|---|---|---|
| 07:00:15 at 12785.2 | 07:02:12 at 12812.2 | buy 27.0 | **missed**; Momentum refused 1x: in a big-news window: Core Inflation Rate MoM, Inflation Rate YoY (MOMENTUM_NEWS_NO_OPENS): no new Momentum tr |
| 07:02:12 at 12812.2 | 09:30:03 at 12763.4 | sell 48.8 | LSR 07:00 (+35.1), slow grind 07:29:12 (+9.9), Momentum 07:30:25 (-0.1), level reversal 07:45 (-0.1), slow grind 08:35 (-15.0), EMA pullback 09:30 (-12.1) |
| 09:30:03 at 12763.4 | 10:03:09 at 12787.8 | buy 24.3 | **missed**; no idea in this direction |
| 10:03:09 at 12787.8 | 12:21 at 12735.6 | sell 52.2 | LSR 07:00 (+35.1), range trade 09:50:04 (+9.4), level reversal 10:22:03 (+20.0), slow grind 11:10:04 (+9.8), EMA pullback 11:51:45 (+7.9), Momentum 12:20:59 (-29.7) |
| 12:21 at 12735.6 | 14:34:13 at 12777.0 | buy 41.4 | **missed**; Momentum refused 4x: opposite an open position: 1 sell trade(s) open (LSR); PMA contradicted: the confirmed movement is down: stric; range trade refused 1x: opposite an open position: 4 sell trade(s) open (EMA pullback, LSR, Momentum, slow grind); PMA unresolved: mov; slow grind refused 1x: opposite an open position: 1 sell trade(s) open (LSR); PMA unresolved: movement developing: price beyond the p |
| 14:34:13 at 12777.0 | 16:25:08 at 12727.4 | sell 49.5 | LSR 14:02:49 (+10.0), slow grind 15:35:28 (+8.5), Momentum 16:23:22 (-4.5) |
| 16:25:08 at 12727.4 | 17:15 at 12751.2 | buy 23.7 | **missed**; range trade refused 1x: PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: stric; range trade refused 1x: opposite an open position: 1 sell trade(s) open (Momentum); PMA contradicted: the confirmed movement is down:  |
| 17:15 at 12751.2 | 18:01:14 at 12732.4 | sell 18.8 | Momentum 16:23:22 (-4.5) |
| 18:01:14 at 12732.4 | 20:28:05 at 12756.0 | buy 23.6 | **missed**; slow grind refused 2x: PMA_VALIDATION: the PMA directional assessment is contradicted by price (available reward 3.4 pips to the Majo; slow grind refused 1x: opposite an open position: 1 sell trade(s) open (range trade); PMA unresolved: movement developing: price beyo |

## Thursday 17 December 2026

**15 trades, 3 won, net -78.0 pips.** Trend reversal, News-driven movement.

With the refused half closes counted as not done, as live: -79.4 pips (Momentum 12:41:24 +20.0 instead of +21.4).

### What the market did, and whether AutoBot recognised it

**Trend reversal, 12:01 to 20:11.** The fall of 14 and 16 December ended. Low 12713.4 (12:01), then higher lows at 12721.0 (14:46) and 12721.1 (15:41). Passed the 15:14 high at 15:50 and the 13:24 high at 17:03, reaching 12801.4 at 20:11.

- analyser (possible reversal): never in the window
- hourly (developing reversal): never in the window
- regime (REVERSAL RISK): never in the window
- PMA (genuine trend reversal): never in the window

**News-driven movement, 12:00 to 13:24.** UK rate decision at 12:00: held at 4.00 against a forecast of 4.25. Fell from 12784.6 to 12713.4 by 12:01:08, bounced to 12750.5 (12:09), dipped to 12727.3 and was back at 12783.1 by 13:24, erasing the fall.

### Requirements

| Requirement | Result | What was seen |
|---|---|---|
| Trend reversal: recognised | **FAIL** | 0 of 4 layers by the middle of the window (16:06) |
| Trend reversal: entered with the move | PASS | buy trades opened in the window: Momentum buy 12:30:17 (+0.0), Momentum buy 12:41:24 (+21.4), Momentum buy 13:35:04 (-29.5), Momentum buy 15:53:56 (+26.1), slow grind buy 17:01:59 (-15.0) |
| News-driven movement: news restrictions kept | PASS | 0 opened, 18 refused for the news window; 0 closed then, 0 left open |
| Trades handled correctly on the ticks | PASS | 15 of 15 trades with no fault |
| Trade manager's instructions carried out | **FAIL** | 1 not carried out: 13:10 Momentum half close (movement: arrived at the range top 12776.2 (testing, test 1)) |

News: 12:00 GB Interest Rate: expected direction for GBP/USD **up** (forecast 4.25 above previous 4 (higher is better): good for GBP, so GBPUSD up).

### When AutoBot's reading changed

| Time | Market regime | Hourly structure | 5-minute analyser | 4-hour |
|---|---|---|---|---|
| 00:05 | RANGING | ranging | emerging trend down | CONTINUATION down |
| 02:00 | RANGING | ranging | consolidation | CORRECTION_ACTIVE down |
| 08:45 | EMERGING up | emerging trend up | emerging trend up | CORRECTION_ACTIVE down |
| 12:10 | RANGING | ranging | consolidation | CORRECTION_ACTIVE down |
| 13:00 | RANGING | ranging | emerging trend up | EXHAUSTION down |
| 13:25 | EMERGING up | emerging trend up | emerging trend up | EXHAUSTION down |
| 13:45 | RANGING | ranging | possible reversal down | EXHAUSTION down |
| 14:30 | AT BARRIER down | emerging trend down | emerging trend down | EXHAUSTION down |
| 15:30 | EMERGING down | emerging trend down | emerging trend down | EXHAUSTION down |
| 16:00 | RANGING | ranging | emerging trend up | CORRECTION_LIKELY down |
| 17:00 | RANGING | ranging | emerging trend down | CORRECTION_ACTIVE down |
| 20:10 | AT BARRIER up | emerging trend up | emerging trend up | CORRECTION_ACTIVE down |
| 21:05 | RANGING | ranging | emerging trend down | CORRECTION_ACTIVE down |

Share of the day, 5-minute analyser: consolidation 39%, emerging trend up 23%, emerging trend down 22%, trend (slow grind) up 8%, ranging 6%, possible reversal down 1%.

### Trades

| Opened | Strategy | Side | Price | Closed | Price | Pips | Best | Why opened | How it closed |
|---|---|---|---|---|---|---|---|---|---|
| 06:28:53 | range trade | sell | 12767.1 | 06:50 | 12768.4 | -1.3 | -1.3 | pierced upper Bollinger band 12770.9 at 06:15, reversal 06:20, broke it 06:25 | the opposite Bollinger band |
| 07:25:30 | range trade | sell | 12769.7 | 07:32:59 | 12766.7 | +3.0 | 3.0 | pierced upper Bollinger band 12771.0 at 07:15, reversal 07:20, broke it 07:25 | the opposite Bollinger band |
| 07:56:20 | slow grind | sell | 12763.8 | 08:36:23 | 12779.8 | -16.0 | 6.8 | the last low made: 12764.3; a pause: 3 candles in a row without a new low, closing below the 21 EMA; its lowest point 12764.3; price broke below it (d | the stop at the broker |
| 08:35:11 | STP structural | sell | 12774.2 | 08:37:55 | 12783.1 | -8.9 | -0.9 | STP zone entry: SELL STP-GBPUSD-20261217-0145-84 (version 4, visit STP-GBPUSD-20261217-0145-84#t2.v2): the bid 12774.2 inside the authorised zone 1277 | the stop at the broker |
| 08:45:16 | breakout | buy | 12784.5 | 11:41:02 | 12784.1 | -0.4 | 9.7 | the hourly layer moved from ranging to an emerging trend up: breakout confirmed: 2 closes above the range top 12776.2 (last 12781.3); entry: above the | the stop at the broker (trailed to 12784.5) |
| 09:21:45 | LSR | buy | 12784 | 11:41:09 | 12784 | +0.0 | 10.2 | LSR buy on the tick at 09:21:45 UTC (bid 12782.5, offer 12784): 30-minute window high 12783.3 low 12776.4 (6.9 pips); 6.1 pips up from the low | the stop at the broker (trailed to 12784) |
| 09:22:04 | slow grind | buy | 12786.5 | 12:00 | 12759.1 | -27.4 | 7.7 | the last high made: 12784.7; a pause: 8 candles in a row without a new high, closing above the 21 EMA; its highest point 12784.2; price broke above it | the stop at the broker |
| 12:30:17 | Momentum | buy | 12749.4 | 12:40:24 | 12749.4 | +0.0 | 6.3 | Momentum buy on the tick at 12:30:17 UTC (bid 12747.9, offer 12749.4): 36.3 pips above the 60-minute low 12711.6 | the stop at the broker (trailed to 12749.4) |
| 12:41:24 | Momentum | buy | 12751.7 | 13:29:59 | 12771.7 | +21.4 | 30.7 | Momentum buy on the tick at 12:41:24 UTC (bid 12750.2, offer 12751.7): 38.6 pips above the 60-minute low 12711.6 | Momentum ratchet trail (10 pips from the best price) |
| 13:35:04 | Momentum | buy | 12778.3 | 14:01:07 | 12748.8 | -29.5 | 0.4 | Momentum buy on the tick at 13:35:04 UTC (bid 12776.8, offer 12778.3): 32.4 pips above the 60-minute low 12744.4 | Momentum ratchet trail (30 pips from the best price) |
| 14:25:01 | Momentum | sell | 12733.7 | 15:35:44 | 12733.7 | +0.0 | 12.0 | Momentum sell on the tick at 14:25:01 UTC (bid 12733.7, offer 12735.2): 48.3 pips below the 60-minute high 12782 | the stop at the broker (trailed to 12733.7) |
| 15:00:49 | slow grind | sell | 12726.8 | 15:14:22 | 12741.8 | -15.0 | 4.1 | the last low made: 12720.2; a pause: 2 candles in a row without a new low, closing below the 21 EMA; its lowest point 12727.1; price broke below it (d | the stop at the broker |
| 15:23:15 | slow grind | sell | 12726 | 15:49:19 | 12741 | -15.0 | 4.1 | the last low made: 12721.2; a pause: 2 candles in a row without a new low, closing below the 21 EMA; its lowest point 12726.1; price broke below it (d | the stop at the broker |
| 15:53:56 | Momentum | buy | 12752.4 | 17:08:43 | 12778.5 | +26.1 | 36.3 | Momentum buy on the tick at 15:53:56 UTC (bid 12750.9, offer 12752.4): 30.5 pips above the 60-minute low 12720.4 | Momentum ratchet trail (10 pips from the best price) |
| 17:01:59 | slow grind | buy | 12782 | 17:20:59 | 12767 | -15.0 | 6.7 | the last high made: 12780.7; a pause: 3 candles in a row without a new high, closing above the 21 EMA; its highest point 12780.3; price broke above it | the stop at the broker |

### Moves of 18 pips or more, 06:00 to 20:30

| From | To | Move | AutoBot |
|---|---|---|---|
| 08:10:24 at 12756.2 | 10:42:31 at 12795.0 | buy 38.7 | breakout 08:45:16 (-0.4), LSR 09:21:45 (+0.0), slow grind 09:22:04 (-27.4) |
| 10:42:31 at 12795.0 | 12:00:04 at 12725.4 | sell 69.6 | **missed**; range trade refused 3x: PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is up: strict ; LSR refused 1x: structure: available reward 8.1 pips to the Major zone 12775.7-12776.2 (daily pivot 12775.7) against its stop ; Momentum refused 1x: structure: available reward 7.6 pips to the Major zone 12740.7-12750.3 (round number 12750) against its stop 3 |
| 12:00:04 at 12725.4 | 12:00:06 at 12749.1 | buy 23.7 | **missed**; no idea in this direction |
| 12:00:06 at 12749.1 | 12:01:08 at 12713.4 | sell 35.8 | **missed**; Momentum refused 1x: structure: available reward 11.8 pips to the Major zone 12700-12709.4 (daily S1 12709.4) against its stop 30.0 |
| 12:01:08 at 12713.4 | 12:09:06 at 12750.4 | buy 37.1 | **missed**; Momentum refused 4x: in a big-news window: Interest Rate (MOMENTUM_NEWS_NO_OPENS): no new Momentum trade |
| 12:09:06 at 12750.4 | 12:11:46 at 12727.3 | sell 23.2 | **missed**; Momentum refused 2x: structure: the movement's destination, the range bottom 12726.7, is already reached (Market Intelligence: test |
| 12:11:46 at 12727.3 | 13:24:22 at 12783.2 | buy 55.8 | Momentum 12:30:17 (+0.0), Momentum 12:41:24 (+21.4) |
| 13:24:22 at 12783.2 | 14:46:52 at 12721.0 | sell 62.2 | Momentum 14:25:01 (+0.0) |
| 14:46:52 at 12721.0 | 15:14:21 at 12741.0 | buy 20.1 | **missed**; no idea in this direction |
| 15:14:21 at 12741.0 | 15:41:09 at 12721.2 | sell 19.9 | Momentum 14:25:01 (+0.0), slow grind 15:00:49 (-15.0), slow grind 15:23:15 (-15.0) |
| 15:41:09 at 12721.2 | 17:04:35 at 12789.4 | buy 68.3 | Momentum 15:53:56 (+26.1), slow grind 17:01:59 (-15.0) |
| 17:04:35 at 12789.4 | 18:06:48 at 12766.0 | sell 23.5 | **missed**; LSR refused 1x: structure: the movement's destination, the range bottom 12711.6, is already reached (Market Intelligence: test |
| 18:06:48 at 12766.0 | 20:11:35 at 12801.4 | buy 35.4 | **missed**; slow grind refused 2x: PMA_VALIDATION: the PMA directional assessment is contradicted by price (the confirmed movement is down: stric; breakout refused 1x: regime AT BARRIER up: continuation into the journey's destination waits until the journey continues through it |

## Tuesday 22 December 2026

**9 trades, 3 won, net +37.9 pips.** Emerging trend.

With the refused half closes counted as not done, as live: +38.4 pips (LSR 07:02 +26.9 instead of +32.9, Momentum 08:16:37 +27.9 instead of +21.4).

### What the market did, and whether AutoBot recognised it

**Emerging trend, 06:50 to 13:27.** Fell overnight to 12742.5, sat between 12744 and 12756 from 07:00 to 08:00, then turned up: above 12767 at 08:05, above the day's opening high at 08:21, 12813.9 by 13:27.

- analyser (emerging trend): first at 07:40, 41% of the window
- hourly (emerging trend): never in the window
- regime (EMERGING): never in the window
- PMA (development of a new trend): never in the window

### Requirements

| Requirement | Result | What was seen |
|---|---|---|
| Emerging trend: recognised | PASS | 1 of 4 layers by the middle of the window (10:08:30); first analyser at 07:40 |
| Emerging trend: entered with the move | PASS | buy trades opened in the window: range trade buy 06:56:57 (-1.4), LSR buy 07:02 (+32.9), Momentum buy 08:16:37 (+21.4), slow grind buy 09:16:25 (+0.0) |
| Trades handled correctly on the ticks | **FAIL** | 8 of 9 trades with no fault; STP structural 17:08:54: never closed |
| Trade manager's instructions carried out | **FAIL** | 2 not carried out: 11:55 LSR half close (movement: arrived at the range top 12802.6 (testing, test 1)); 11:55 Momentum half close (movement: arrived at the range top 12802.6 (testing, test 1)) |


### When AutoBot's reading changed

| Time | Market regime | Hourly structure | 5-minute analyser | 4-hour |
|---|---|---|---|---|
| 00:05 | RANGING | ranging | consolidation | CORRECTION_ACTIVE down |
| 06:55 | AT BARRIER down | emerging trend down | emerging trend down | CORRECTION_ACTIVE down |
| 07:00 | AT BARRIER down | emerging trend down | consolidation | INDETERMINATE down |
| 07:10 | RANGING | ranging | consolidation | INDETERMINATE down |
| 07:30 | AT BARRIER down | emerging trend down | consolidation | INDETERMINATE down |
| 08:00 | RANGING | ranging | emerging trend up | INDETERMINATE down |
| 09:00 | RANGING | ranging | emerging trend down | CORRECTION_ACTIVE down |
| 13:30 | EMERGING up | emerging trend up | consolidation | CORRECTION_ACTIVE down |
| 14:00 | RANGING | ranging | emerging trend down | CORRECTION_ACTIVE down |

Share of the day, 5-minute analyser: emerging trend up 38%, emerging trend down 22%, consolidation 20%, trend (slow grind) down 17%, ranging 2%, trend (slow grind) up 1%.

### Trades

| Opened | Strategy | Side | Price | Closed | Price | Pips | Best | Why opened | How it closed |
|---|---|---|---|---|---|---|---|---|---|
| 06:38:28 | STP structural | buy | 12750 | 07:23:27 | 12749.9 | -0.1 | 5.6 | STP zone entry: BUY STP-GBPUSD-20261222-0200-129 (version 5, visit STP-GBPUSD-20261222-0200-129#t2): the ask 12750 inside the authorised zone 12740.7- | the stop at the broker (trailed to 12750) |
| 06:56:57 | range trade | buy | 12750.4 | 07:05:01 | 12748.8 | -1.4 | 2.6 | pierced lower Bollinger band 12746.8 at 06:45, reversal 06:50, broke it 06:55 | the stop at the broker (trailed to 12750.4) |
| 07:02 | LSR | buy | 12751.2 | 17:18:22 | 12778.1 | +32.9 | 61.9 | LSR buy on the tick at 07:02:00 UTC (bid 12749.7, offer 12751.2): 30-minute window high 12756.8 low 12741.8 (15.0 pips); 7.9 pips up from the low | LSR trail (35 pips from the best price) |
| 08:16:37 | Momentum | buy | 12775.2 | 13:30:49 | 12803.1 | +21.4 | 37.9 | Momentum buy on the tick at 08:16:37 UTC (bid 12773.7, offer 12775.2): 30.0 pips above the 60-minute low 12743.7 | Momentum ratchet trail (10 pips from the best price) |
| 09:16:25 | slow grind | buy | 12781.8 | 11:04:22 | 12781.8 | +0.0 | 7.4 | the last high made: 12782.2; a pause: 10 candles in a row without a new high, closing above the 21 EMA; its highest point 12780.2; price broke above i | the stop at the broker (trailed to 12781.8) |
| 12:00:04 | STP structural | sell | 12793.1 | 12:15 | 12794.7 | +0.3 | 4.2 | STP zone entry: SELL STP-GBPUSD-20261222-1200-133 (version 1, visit STP-GBPUSD-20261222-1200-133#t1): the bid 12793.1 inside the authorised zone 12792 | the stop at the broker (trailed to 12793.1) |
| 13:42:14 | slow grind | buy | 12807.5 | 14:29:57 | 12792.5 | -15.0 | -0.4 | the last high made: 12813.1; a pause: 2 candles in a row without a new high, closing above the 21 EMA; its highest point 12805.9; price broke above it | the stop at the broker |
| 16:20:21 | STP structural | buy | 12782.8 | 17:07:27 | 12782.7 | -0.1 | 8.1 | STP zone entry: BUY STP-GBPUSD-20261222-1430-136 (version 2, visit STP-GBPUSD-20261222-1430-136#t1.v2): the ask 12782.8 inside the authorised zone 127 | the stop at the broker (trailed to 12782.8) |
| 17:08:54 | STP structural | buy | 12782.8 | open | None | +0.0 | None | STP zone entry: BUY STP-GBPUSD-20261222-1430-136 (version 3, visit STP-GBPUSD-20261222-1430-136#t1.v3): the ask 12782.8 inside the authorised zone 127 |  |

### Moves of 18 pips or more, 06:00 to 20:30

| From | To | Move | AutoBot |
|---|---|---|---|
| 06:50:52 at 12742.6 | 12:33:30 at 12802.8 | buy 60.3 | STP structural 06:38:28 (-0.1), range trade 06:56:57 (-1.4), LSR 07:02 (+32.9), Momentum 08:16:37 (+21.4), slow grind 09:16:25 (+0.0) |
| 12:33:30 at 12802.8 | 13:01:26 at 12782.4 | sell 20.4 | **missed**; LSR refused 1x: busy: its trade is still open (a signal while busy is dropped, as researched); level reversal refused 1x: opposite an open position: 2 buy trade(s) open (LSR, Momentum); PMA unresolved: movement developing: price bey; range trade refused 1x: opposite an open position: 2 buy trade(s) open (LSR, Momentum); PMA unresolved: movement unresolved: the 5-min |
| 13:01:26 at 12782.4 | 13:27:07 at 12813.8 | buy 31.4 | LSR 07:02 (+32.9), Momentum 08:16:37 (+21.4) |
| 13:27:07 at 12813.8 | 17:18:47 at 12778.4 | sell 35.4 | **missed**; level reversal refused 4x: opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: a failed-extension ; LSR refused 2x: busy: its trade is still open (a signal while busy is dropped, as researched); slow grind refused 2x: opposite an open position: 1 buy trade(s) open (LSR); PMA unresolved: movement developing: a failed-extension  |
| 17:18:47 at 12778.4 | 19:11:37 at 12797.8 | buy 19.3 | STP structural 17:08:54 (+0.0) |

## Time

Shared preparation 45 s; all days replayed after 676 s; report 5 s.

```
fast 2026-12-15 00:00 to 2026-12-16 00:00 UTC: ticks given 81605 of 81605, 5-minute candles 287, wall 509.3s, cpu 474.6s
        1.1s  load
       35.4s  start-up: past readings, in parallel
        3.8s  start-up: candles, levels, states, context
       17.3s  start-up: engine
        9.8s  start-up: 5-minute structure warm-up
        2.0s  start-up: planner
       86.1s  every tick
      225.6s  every second
       48.9s  candles
       76.2s  planner
      439.6s  ticks loop, total
fast 2026-12-16 00:00 to 2026-12-17 00:00 UTC: ticks given 84264 of 84264, 5-minute candles 284, wall 512.0s, cpu 470.7s
        1.1s  load
       41.8s  start-up: past readings, in parallel
        3.7s  start-up: candles, levels, states, context
       22.8s  start-up: engine
        9.2s  start-up: 5-minute structure warm-up
        2.0s  start-up: planner
       37.5s  every tick
      261.1s  every second
       49.9s  candles
       80.0s  planner
      431.0s  ticks loop, total
fast 2026-12-17 00:00 to 2026-12-18 00:00 UTC: ticks given 91619 of 91619, 5-minute candles 285, wall 624.8s, cpu 578.5s
        1.1s  load
       47.4s  start-up: past readings, in parallel
        3.9s  start-up: candles, levels, states, context
       29.2s  start-up: engine
        8.8s  start-up: 5-minute structure warm-up
        2.1s  start-up: planner
       86.6s  every tick
      310.0s  every second
       51.6s  candles
       80.7s  planner
      531.9s  ticks loop, total
fast 2026-12-22 00:00 to 2026-12-23 00:00 UTC: ticks given 74599 of 74599, 5-minute candles 230, wall 419.2s, cpu 383.7s
        1.1s  load
       36.5s  start-up: past readings, in parallel
        3.7s  start-up: candles, levels, states, context
       17.8s  start-up: engine
        9.9s  start-up: 5-minute structure warm-up
        2.0s  start-up: planner
       34.0s  every tick
      207.7s  every second
       38.1s  candles
       65.7s  planner
      347.9s  ticks loop, total
```
