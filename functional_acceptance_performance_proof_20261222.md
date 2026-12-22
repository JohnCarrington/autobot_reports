# Functional acceptance test: single-day performance proof, 16 December 2026

22 December 2026. Engine code: 391c9d0 (deployed). The complete harness has **not** been built.

## Result

- **Same behaviour, much faster.** For 16 December 08:00 to 09:00 the accelerated run is identical to the unaccelerated engine: 2,278 trace lines and 1,099 files, no difference. It took 90 s instead of 1,273 s. The tick part alone took 14 s instead of 588 s.
- **One whole day, every tick: 500.7 s** (84,264 of 84,264 ticks), run alone. That is inside ten minutes, but not five.
- **Six whole days would not reliably finish in ten minutes on this machine.** My estimate is 10.5 to 11.5 minutes once shared preparation is built, and about 13 minutes as the code stands.
- **Six days limited to the hours each condition needs should finish in about 8 to 9 minutes**, still using every tick in those hours. This is an estimate, not a measurement. Five minutes is out of reach on this machine either way.

## Not covered, not proven or blocked: read this first

1. **Equivalence is proven for one hour, not the whole day.** The other 23 hours were not compared, because you ruled out another multi-hour baseline. Only Momentum, level reversal, slow grind and LSR opened trades in the compared hour. Range trade, EMA pullback and STP structural trades appear only in the uncompared part.
2. **The archive manifest is still not here.** This host's read-only key for AutoBot 161 is refused (output below) and there is no other login to that machine here. The frozen record that states the file's SHA-256 is not here either. No archive day was used, nothing was regenerated, and 16 December does not need it.
3. **Not functionally tested, because not run:** the technical forecast and the structure recorder. As deployed they only observe or record.
4. **News forecasts and previous figures may include later revisions.** Results published after each recorded fetch are hidden. The calendar keeps no history of its forecast and previous figures. Some "previous" figures did change during today's work, so this limit is real.
5. **The planner's memory is rebuilt, not a production snapshot.** None exists for that date.
6. **The ten-minute automatic stop, bottleneck report, shared preparation and multi-day run are not built.** This stage did not pass or fail any trading behaviour.
7. **The 500.7 s day was timed just before two small final edits**: which copy of the calendar the sandbox builder reads, and always using a separate helper process. The one-hour proof was repeated on the final code. The day was not.
8. **Machine speed varies.** The same hour's tick part took between 14 s and 21 s across runs.

No calls to the broker. Nothing written under `/opt/autobot/data`. No production file, switch or setting changed, and the live service was not restarted.

## What was corrected first

**News look-ahead.** The calendar is now as it stood at each fetch recorded in the production log, and changes only at those times. It is read from a frozen copy: the live file was refreshed at 17:03:56 during this work and made two otherwise equal runs differ.

**Planner initialisation.** The deployed planner is run forward candle by candle from an earlier date. Starting on 6 December and on 9 December gave the same live opportunities, equal in every field, at all four times checked. Only the running number and the list of older ended ideas differ.

**Start-up warm-up.** The 5-minute structure warm-up, a background task live, is finished before the first tick in both runs, so machine speed cannot change a result.

## What was accelerated

Only the replay machinery (`acceptance/fast.py`, `acceptance/prepare.py`):

- candle and news files are read again only when they have changed;
- averages, bands and bigger candles continue from the last finished candle instead of starting again;
- past levels and higher-timeframe readings are worked out in advance by the deployed functions, each seeing only candles finished by its own time;
- copying, text output and disk syncing are cheaper, with the same results.

No trading decision is remembered: every idea, refusal and order is worked out by the deployed code on every tick, second and candle. The arithmetic is also checked directly against the deployed functions.

## Faults the comparison caught, all in the harness and all fixed

1. **An early accelerated version opened a breakout sale at 08:10:20 that the real engine did not.** A prepared reading had the wrong length, so candles were skipped. All results before that fix were discarded.
2. A start-up log was written in a different order.
3. The live calendar changed between two runs (above).
4. My arithmetic check once wrote into a running replay's sandbox. It now refuses to.

## Can the complete harness meet ten minutes?

Measured: the tick part of the whole day took 425.7 s for 37,033 seconds containing ticks. Six copies side by side slowed the tick part by about 15% and start-up by about a third. Preparation takes about 35 s with six helpers, but about 220 s per day when every day does its own with one helper.

| Day | Whole day, tick part alone | Hours the condition needs (UTC) | Tick part for those hours |
|---|---|---|---|
| 14 Dec | 257 s | 08:40 to 18:05 | 203 s |
| 15 Dec | 409 s | 07:00 to 20:30 | 279 s |
| 16 Dec | 426 s (measured) | 07:00 to 20:30 | 302 s |
| 17 Dec | 447 s | 12:00 to 20:15 | 218 s |
| 21 Dec | 372 s | 17:00 to 20:30 | 40 s |
| 22 Dec | 334 s (day unfinished) | 06:50 to 13:30 | 152 s |

All except 16 December's whole day are estimates from its rate. The run lasts as long as its slowest day:

- **Whole days:** 17 December needs about 515 s side by side, plus about 50 s start-up and an assumed 60 to 120 s of shared preparation: 625 to 685 s.
- **Needed hours only:** 16 December needs about 350 s, plus the same: 460 to 520 s.

What remains in the per-second cost is mostly AutoBot's own live logic, so I do not expect large further gains without touching it.

## Decisions needed

1. **Hours.** I recommend replaying only the hours each condition needs, each starting as a live restart would. The cost is that trades carried in from earlier that day are not present, and behaviour outside those hours is not tested. The alternative is whole days with a longer limit, about 15 minutes.
2. **Manifest.** Either place the original file and the frozen record stating its SHA-256 on this host, or register `~/.ssh/github_ro_autobot_161.pub` as a read-only key on the AutoBot 161 repository, if that commit is pushed there.

## Raw output

**Unaccelerated, 08:00 to 09:00**
```
start-up: candles, levels, states, context 243.9s
start-up: engine 345.5s
start-up: 5-minute structure warm-up 88.2s
start-up: planner 6.0s
unaccelerated 2026-12-16 08:00 to 2026-12-16 09:00 UTC: ticks given 4236 of 4236, 5-minute candles 12, wall 1273.2s, cpu 1262.7s
        1.5s  load
      243.9s  start-up: candles, levels, states, context
      345.5s  start-up: engine
       88.2s  start-up: 5-minute structure warm-up
        6.0s  start-up: planner
        2.0s  every tick
      518.1s  every second
       44.5s  candles
       23.1s  planner
      588.0s  ticks loop, total
  opened Momentum sell 16 08:00:44 at 12781.2 ref AB261216080044-00000001
  opened level reversal sell 16 08:15:02 at 12767.5 ref AB261216081502-00000002
  opened slow grind sell 16 08:35:00 at 12771.5 ref AB261216083500-00000003
  opened LSR sell 16 08:38:10 at 12774.4 ref AB261216083810-00000004
  slowest candles [('16 08:20', 58.83), ('16 08:35', 57.38), ('16 08:25', 57.04), ('16 08:55', 56.35), ('16 08:30', 50.69)]
```
**Accelerated, final code**
```
start-up: past readings, in parallel 33.3s
prepared {'higher': 184, 'levels': 701, 'window': 2140}
start-up: candles, levels, states, context 3.5s
start-up: engine 29.4s
start-up: 5-minute structure warm-up 6.6s
start-up: planner 1.9s
fast 2026-12-16 08:00 to 2026-12-16 09:00 UTC: ticks given 4236 of 4236, 5-minute candles 12, wall 90.1s, cpu 58.1s
        1.2s  load
       33.3s  start-up: past readings, in parallel
        3.5s  start-up: candles, levels, states, context
       29.4s  start-up: engine
        6.6s  start-up: 5-minute structure warm-up
        1.9s  start-up: planner
        1.2s  every tick
        8.6s  every second
        1.8s  candles
        2.4s  planner
       14.0s  ticks loop, total
  opened Momentum sell 16 08:00:44 at 12781.2 ref AB261216080044-00000001
  opened level reversal sell 16 08:15:02 at 12767.5 ref AB261216081502-00000002
  opened slow grind sell 16 08:35:00 at 12771.5 ref AB261216083500-00000003
  opened LSR sell 16 08:38:10 at 12774.4 ref AB261216083810-00000004
  slowest candles [('16 09:00', 1.69), ('16 08:20', 1.57), ('16 08:30', 1.51), ('16 08:45', 1.4), ('16 08:15', 1.31)]
```
**Comparison** (last trace line shortened)
```
trace lines 2278 and 2278
trace differences 0; files 1099 and 1099, different: []
last line A END ALL 3943ba57879a3267597881a4233eb565e7d7990b2c575c9a9901ee030ad6ef6c {"candle ideas": 12, "decision": 77, "decision row": 77, "file /data/market
IDENTICAL
82283 comparisons, all exactly equal
```
**Whole day, 16 December**
```
start-up: past readings, in parallel 34.6s
prepared {'higher': 176, 'levels': 605, 'window': 2044}
start-up: candles, levels, states, context 3.5s
start-up: engine 23.8s
start-up: 5-minute structure warm-up 9.1s
start-up: planner 2.1s
fast 2026-12-16 00:00 to 2026-12-17 00:00 UTC: ticks given 84264 of 84264, 5-minute candles 284, wall 500.7s, cpu 467.3s
        1.5s  load
       34.6s  start-up: past readings, in parallel
        3.5s  start-up: candles, levels, states, context
       23.8s  start-up: engine
        9.1s  start-up: 5-minute structure warm-up
        2.1s  start-up: planner
       37.1s  every tick
      258.8s  every second
       49.2s  candles
       78.7s  planner
      425.7s  ticks loop, total
  opened STP structural buy 16 06:00:04 at 12813.6 ref AB261216060004-00000001
  opened LSR sell 16 07:00:00 at 12804.9 ref AB261216070000-00000002
  opened slow grind sell 16 07:29:12 at 12789.7 ref AB261216072912-00000003
  opened Momentum sell 16 07:30:25 at 12784.3 ref AB261216073025-00000004
  opened level reversal sell 16 07:45:00 at 12785.1 ref AB261216074500-00000005
  opened slow grind sell 16 08:35:00 at 12771.5 ref AB261216083500-00000006
  opened EMA pullback sell 16 09:30:00 at 12764.5 ref AB261216093000-00000007
  opened range trade sell 16 09:50:04 at 12778.3 ref AB261216095004-00000008
  opened level reversal sell 16 10:22:03 at 12775.2 ref AB261216102203-00000009
  opened STP structural buy 16 10:52:50 at 12762.3 ref AB261216105250-0000000a
  opened slow grind sell 16 11:10:04 at 12761.7 ref AB261216111004-0000000b
  opened EMA pullback sell 16 11:51:45 at 12758.4 ref AB261216115145-0000000c
  opened Momentum sell 16 12:20:59 at 12735.1 ref AB261216122059-0000000d
  opened LSR sell 16 14:02:49 at 12760.9 ref AB261216140249-0000000e
  opened slow grind sell 16 15:35:28 at 12759.3 ref AB261216153528-0000000f
  opened range trade buy 16 16:06:03 at 12745 ref AB261216160603-00000010
  opened Momentum sell 16 16:23:22 at 12729.8 ref AB261216162322-00000011
  opened range trade sell 16 19:16:05 at 12747.1 ref AB261216191605-00000012
  slowest candles [('16 13:00', 4.1), ('16 16:00', 3.51), ('16 07:05', 3.44), ('16 12:30', 3.38), ('16 12:40', 3.24)]
```
**First whole-day run, before the last speed-ups (same 18 trades)**
```
fast 2026-12-16 00:00 to 2026-12-17 00:00 UTC: ticks given 84264 of 84264, 5-minute candles 284, wall 603.4s, cpu 569.3s
        1.5s  load
       35.3s  start-up: past readings, in parallel
        3.7s  start-up: candles, levels, states, context
       23.8s  start-up: engine
        8.8s  start-up: 5-minute structure warm-up
        2.0s  start-up: planner
       41.7s  every tick
      326.1s  every second
       52.8s  candles
      104.6s  planner
      527.9s  ticks loop, total
```
**Planner memory from two start dates** (A 6 December, B 9 December)
```
20261214T0840 
  A [] 
  B []
  other keys differing: ['ended_by_identity', 'counter']
20261215T0000 
  A [('ACTIVE', 'BUY', 'STP-GBPUSD-20261214-2100-105')] 
  B [('ACTIVE', 'BUY', 'STP-GBPUSD-20261214-2100-54')]
   "20261214-2100" ACTIVE differing fields: []
  other keys differing: ['ended_by_identity', 'counter']
20261216T0000 
  A [('ACTIVE', 'BUY', 'STP-GBPUSD-20261215-2000-116')] 
  B [('ACTIVE', 'BUY', 'STP-GBPUSD-20261215-2000-65')]
   "20261215-2000" ACTIVE differing fields: []
  other keys differing: ['ended_by_identity', 'counter']
20261216T0800 
  A [('BROKEN', 'BUY', 'STP-GBPUSD-20261216-0200-121'), ('BROKEN', 'BUY', 'STP-GBPUSD-20261216-0400-122')] 
  B [('BROKEN', 'BUY', 'STP-GBPUSD-20261216-0200-70'), ('BROKEN', 'BUY', 'STP-GBPUSD-20261216-0400-71')]
   "20261216-0200" BROKEN differing fields: []
   "20261216-0400" BROKEN differing fields: []
  other keys differing: ['ended_by_identity', 'counter']
2140 planner runs from 2026-12-06 21:00:00+00:00 to 2026-12-16 08:00:00+00:00 in 714.3s
1273 planner runs from 2026-12-09 22:00:00+00:00 to 2026-12-16 08:00:00+00:00 in 406.3s
```
**Planner, 35 runs, plain then accelerated: the saved folders are identical**
```
35 planner runs from 2026-12-16 03:00:00+00:00 to 2026-12-16 06:00:00+00:00 in 78.6s
35 planner runs from 2026-12-16 03:00:00+00:00 to 2026-12-16 06:00:00+00:00 in 15.0s
```
**Manifest access**
```
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.
```
**Harness files (SHA-256)**
```
055cc2ab3befd1d18018c8a17d317f388c0399d7a1009e386aefd22bee805e35  acceptance/__init__.py
ebc04a6a742f16ec8b012b5e297afb1a5c39b098b302d29ced7769efe0fd30bf  acceptance/asof.py
fbacf90d2bfe6a1bf7a7e8f4b1a6625dbad7221a6a27a6f18bc940cee61e859a  acceptance/box.py
cff31eb3bc2f31b354a8014ef211a3fadfe7b07bd372f5593b9b3ffd73f65b47  acceptance/check_fast.py
460e33693256514e22ac1fdf6d624bfdc1d54e0837dd3da6a0e18b8e7465b4a3  acceptance/compare.py
3079d8935f17d9addf8c57406d3bbfffa0a157a52ccdf1970b915637f4aced33  acceptance/fast.py
cbd337ca22da4cc8cf4289c57bc5b067f9c194ba7ee472951d936e3f14844c47  acceptance/guard.py
245bcc7380b209ac8055b5ced32bc17141c8c8347932e43e989d25539f7caa8f  acceptance/planner_warm.py
1c0d7dd939822edfea1a607df8a36ba4478b54d1f726849866f52437f981e95f  acceptance/prepare.py
2177e507e380e7a80ce13b6e7f4f00384f79561ae897487224009b088542291b  acceptance/replay.py
356af12895d64b900f6daf8fbf925c78e3427f2ea8cc96f1500163b4e5c30011  acceptance/sample.py
```
**Commit** e152afe on `dev/functional-acceptance-20261222`, only files under `acceptance/`. The hook ran its scoped route (12 core test files plus `tests/technical/test_news.py`), not the full suite:
```
pre-commit: scoped tests passed: tests/technical/test_planner.py tests/technical/test_no_historical_prices.py tests/technical/test_history_door.py tests/functional/test_tick_strategies_isolation.py tests/technical/test_settings.py tests/technical/test_orders.py tests/technical/test_execution_integrity.py tests/technical/test_trade_manager.py tests/technical/test_safety.py tests/technical/test_rules_9_and_11.py tests/functional/test_opposite_position_engine.py tests/functional/test_safety_real_calendar.py tests/technical/test_news.py
```
