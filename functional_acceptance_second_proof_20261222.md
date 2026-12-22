# Functional acceptance test: second proof, whole-day timing and ten-day estimate

22 December 2026. Harness commit b8b7d98 on `dev/functional-acceptance-20261222`; AutoBot code 391c9d0 (deployed), unchanged. The ten-day harness is **not** built. Times are UTC.

## Result

- **Same behaviour: identical again.** 16 December 09:20 to 11:15, plain engine against accelerated: 2,020 trace lines and 1,099 files, no difference.
- **Whole day on the committed code: 497.9 s.** All 84,264 ticks of 16 December, run alone.
- **Refusal works.** If a production function the accelerator stands in for has changed, the first line says so and names it. Nothing is replayed and it is never a pass.
- **Ten whole days will probably not fit in 15 minutes.** My estimate is 16 to 19 minutes on this machine with one core left for the live bot.
- **One run hung.** One of seven side-by-side copies locked up. This must be fixed before building further, and the proof repeated after the fix.

## Not covered or not settled: read this first

1. **The hang is not fixed.** The copy had finished its preparation and its results were never used. The process states fit a lock-up in Python's helper-process pool as it shuts down: a replacement helper started just as the pool was closing. That is my reading, not a proven cause. The fix is to close the pool in the normal way, in `acceptance/prepare.py`. I stopped here as instructed.
2. **The proof covers two stretches, not the whole day.** 08:00 to 09:00 was proven on the earlier commit; 09:20 to 11:15 on this one. The accelerator's own file, `fast.py`, and `prepare.py` are the same in both.
3. **14 December cannot be replayed from midnight.** Tick recording began that day at 08:40:51.
4. **22 December is not finished.** Its ticks are complete only after midnight tonight.
5. **The refusal check covers 33 named functions.** It does not notice a change in something those functions call. In that case the changed code still runs, but the accelerator may reuse its result within a run. A comment-only change is accepted.
6. **Not run:** the technical forecast and the structure recorder. As deployed they only observe or record.
7. **Not built:** the 15-minute stop with its bottleneck report, archive candles, the archive news rule, and the multi-day run.

No calls to the broker, nothing written under `/opt/autobot/data`, no production file, switch or setting changed, and the live service was not restarted.

## 1. Same-behaviour proof

I tried four start times with the accelerated run first. All four gave the same trades from 09:30 onwards. I stated about 30 minutes for the plain run before starting it; it took 21.3.

| Opened | Strategy | Closed in the stretch |
|---|---|---|
| 09:30:00 | **EMA pullback** sell | 09:33:38, loss |
| 09:30:00 | slow grind sell | 09:36:04, loss |
| 09:50:04 | **range trade** sell | 10:36:04, win |
| 10:03:49 | LSR sell | still open |
| 10:22:03 | level reversal sell | still open |
| 10:52:50 | **STP structural** buy | still open |
| 11:10:04 | slow grind sell | still open |

The comparison covers every decision, every file written in order, and every final file. An STP structural close is not in this stretch.

## 2. Whole-day timing

497.9 s, against 500.7 s before. The same 18 trades, and the decision trace is identical to the earlier whole day.

## 3. Refusal

Tested on a throwaway copy of the code: one function changed, one renamed, and one given only a comment. The first two were refused by name with a failing exit code, before any tick. There is no fallback to the plain engine or to candles.

## Ten-day estimate

Seven copies side by side ran 1.28 times slower than one alone. The six that finished gave the same trace as the copy run alone.

| Day | Seconds with ticks | Alone | Side by side, with start-up |
|---|---|---|---|
| 14 Dec 2026 (from 08:40:51) | 22,349 | 256 s | 388 s |
| 15 Dec 2026 | 35,569 | 407 s | 581 s |
| 16 Dec 2026 | 37,033 | 424 s (measured) | 602 s |
| 17 Dec 2026 | 38,878 | 445 s | 629 s |
| 21 Dec 2026 | 32,385 | 371 s | 535 s |
| 22 Dec 2026 | about 36,500 (day unfinished) | 418 s | 595 s |
| 24 Sep 2025, slow grind | 32,500 | 372 s | 536 s |
| 8 Oct 2025, failed breakout | 31,738 | 363 s | 525 s |
| 3 Dec 2025, strong upward trend | 31,160 | 357 s | 517 s |
| 17 Dec 2025, consolidation | 33,535 | 384 s | 551 s |

- **Seven cores, one left for the live bot:** 834 s for the days, plus 86 to 320 s of preparation depending on how much the days can share. That is **15.3 to 19.2 minutes**. I expect 16 to 17 if sharing works as hoped, but it is not built.
- **All eight cores:** 13.6 to 17 minutes, but the live bot would compete for the processor. Heavy replays have stalled it before, so I advise against this.
- **Not included:** the final report, the archive candles, and the planner's memory at each midnight. The memory takes about five and a half minutes of one core per day. I would prepare it beforehand and keep it, but it must be rebuilt whenever the planner's code changes.

## Archive days: rules recorded

- **Candles** are built from the real bid and offer ticks. The stored offer (bid plus 1.5) is not used.
- **News:** forecast and previous are visible from the start of the day. The result is visible only from its scheduled release time. The stored forecast and previous figures may include later revisions.
- **Ticks:** CLEAN days only, manifest unchanged, no 2026 archive days. For all four days, the day and the day before are both CLEAN, so each can run from midnight.
- **Two gaps follow from these rules.** Three or four Sunday evenings in the five weeks before each day are not CLEAN, so those hours would be missing from the candles. Ticks start in January 2024, so weekly candles before then cannot be built from them. I would leave both as gaps.

## Decisions needed

1. **Time limit.** I recommend 20 minutes for ten whole days. The alternative is to keep 15 and drop two or more days, or use a faster machine.
2. **14 December.** I recommend keeping it and starting at 08:40:51, as the one exception to midnight.
3. **The hang.** May I fix it and repeat the 09:20 to 11:15 proof? The plain run takes about 21 minutes.

## Raw output

**Plain run**
```
plain run started 18:24:52 UTC
start-up: candles, levels, states, context 228.6s
start-up: engine 342.3s
start-up: 5-minute structure warm-up 95.6s
start-up: planner 0.1s
unaccelerated 2026-12-16 09:20 to 2026-12-16 11:15 UTC: ticks given 5260 of 5260, 5-minute candles 23, wall 1276.8s, cpu 1287.5s
        0.9s  load
      228.6s  start-up: candles, levels, states, context
      342.3s  start-up: engine
       95.6s  start-up: 5-minute structure warm-up
        0.1s  start-up: planner
        4.9s  every tick
      476.1s  every second
       79.7s  candles
       48.0s  planner
      609.2s  ticks loop, total
  opened EMA pullback sell 16 09:30:00 at 12764.5 ref AB261216093000-00000001
  opened slow grind sell 16 09:30:00 at 12764.3 ref AB261216093000-00000002
  opened range trade sell 16 09:50:04 at 12778.3 ref AB261216095004-00000003
  opened LSR sell 16 10:03:49 at 12782.9 ref AB261216100349-00000004
  opened level reversal sell 16 10:22:03 at 12775.2 ref AB261216102203-00000005
  opened STP structural buy 16 10:52:50 at 12762.3 ref AB261216105250-00000006
  opened slow grind sell 16 11:10:04 at 12761.7 ref AB261216111004-00000007
  slowest candles [('16 09:35', 53.75), ('16 09:30', 48.11), ('16 09:55', 45.09), ('16 09:40', 41.91), ('16 10:00', 40.76)]
```
**Accelerated run**
```
start-up: past readings, in parallel 73.4s
prepared {'higher': 185, 'levels': 717, 'window': 2156}
start-up: candles, levels, states, context 4.1s
start-up: engine 32.2s
start-up: 5-minute structure warm-up 6.7s
start-up: planner 0.0s
fast 2026-12-16 09:20 to 2026-12-16 11:15 UTC: ticks given 5260 of 5260, 5-minute candles 23, wall 149.3s, cpu 77.8s
        1.1s  load
       73.4s  start-up: past readings, in parallel
        4.1s  start-up: candles, levels, states, context
       32.2s  start-up: engine
        6.7s  start-up: 5-minute structure warm-up
        0.0s  start-up: planner
        2.9s  every tick
       16.6s  every second
        4.2s  candles
        7.8s  planner
       31.7s  ticks loop, total
  opened EMA pullback sell 16 09:30:00 at 12764.5 ref AB261216093000-00000001
  opened slow grind sell 16 09:30:00 at 12764.3 ref AB261216093000-00000002
  opened range trade sell 16 09:50:04 at 12778.3 ref AB261216095004-00000003
  opened LSR sell 16 10:03:49 at 12782.9 ref AB261216100349-00000004
  opened level reversal sell 16 10:22:03 at 12775.2 ref AB261216102203-00000005
  opened STP structural buy 16 10:52:50 at 12762.3 ref AB261216105250-00000006
  opened slow grind sell 16 11:10:04 at 12761.7 ref AB261216111004-00000007
  slowest candles [('16 09:30', 2.96), ('16 10:00', 2.15), ('16 11:15', 2.03), ('16 11:00', 2.02), ('16 10:30', 1.88)]
```
**Comparison** (last trace line shortened)
```
trace lines 2020 and 2020
trace differences 0; files 1099 and 1099, different: []
last line A END ALL 7fbc605ea2505f5845470a6adf2c8487e7905b09b4aa374a465612a271883828 {"candle ideas": 23, "decision": 85, "decision row": 85, "file /data/market
IDENTICAL
```
**Whole day**
```
whole day started 18:46:29 UTC
b8b7d986e250ec83555e1b672baa1f98e630d2f4
0
 18:46:29 up 6 days, 33 min,  4 users,  load average: 1.18, 1.88, 2.05
start-up: past readings, in parallel 35.4s
prepared {'higher': 176, 'levels': 605, 'window': 2044}
start-up: candles, levels, states, context 3.8s
start-up: engine 22.4s
start-up: 5-minute structure warm-up 9.0s
start-up: planner 2.1s
fast 2026-12-16 00:00 to 2026-12-17 00:00 UTC: ticks given 84264 of 84264, 5-minute candles 284, wall 497.9s, cpu 464.0s
        1.1s  load
       35.4s  start-up: past readings, in parallel
        3.8s  start-up: candles, levels, states, context
       22.4s  start-up: engine
        9.0s  start-up: 5-minute structure warm-up
        2.1s  start-up: planner
       36.4s  every tick
      255.4s  every second
       50.6s  candles
       79.4s  planner
      423.8s  ticks loop, total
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
  slowest candles [('16 12:30', 4.05), ('16 12:40', 3.94), ('16 12:45', 3.77), ('16 13:00', 3.76), ('16 16:00', 3.66)]
same decisions trace as the earlier whole day
```
**Refusal tests** (the first attempt at test 3 added no comment, so it was repeated; the "cannot access" lines show that no order file was made)
```
--- 1. one line changed in levels.current.build
NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: levels.current.build (changed). Nothing was replayed; this is not a pass.
exit 3; result.txt line 1: NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: levels.current.build (changed). Nothing was replayed; this is not a pass.
ls: cannot access '/dev/shm/fa/tb/data/orders': No such file or directory
--- 2. prices.indicators.rsi renamed (and its users)
NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: prices.indicators.rsi (not found). Nothing was replayed; this is not a pass.
exit 3; result.txt line 1: NOT TESTED: the accelerator refused to run. production function changed since the same-behaviour proof: prices.indicators.rsi (not found). Nothing was replayed; this is not a pass.
ls: cannot access '/dev/shm/fa/tb/data/orders': No such file or directory
--- 3. a comment added to news.finnhub.read_store: must be accepted
33 production functions, none changed
--- 3 (again, the comment did not land the first time)
136a137
>     # only a comment
33 production functions, none changed
```
**One alone (a1), then seven side by side (c1 to c7; c2 hung)**
```
a1  37.0s start-up: past readings, in parallel; 31.2s start-up: engine; 24.7s ticks loop, total;
c1  223.6s start-up: past readings, in parallel; 42.2s start-up: engine; 31.3s ticks loop, total;
c3  224.0s start-up: past readings, in parallel; 43.0s start-up: engine; 31.3s ticks loop, total;
c4  225.3s start-up: past readings, in parallel; 42.0s start-up: engine; 31.4s ticks loop, total;
c5  224.9s start-up: past readings, in parallel; 42.1s start-up: engine; 31.9s ticks loop, total;
c6  223.1s start-up: past readings, in parallel; 42.8s start-up: engine; 31.3s ticks loop, total;
c7  223.5s start-up: past readings, in parallel; 42.8s start-up: engine; 31.4s ticks loop, total;
copy 1 same trace as alone
copy 3 same trace as alone
copy 4 same trace as alone
copy 5 same trace as alone
copy 6 same trace as alone
copy 7 same trace as alone
    PID    PPID ELAPSED COMMAND
 273429  273413     568 .venv/bin/python -B acceptance/replay.py /dev/shm/fa/c2 2026-12-16T09:20:00Z 2026-12-16T11:15:00Z /dev/shm/fa/out_c2 --fast --
 273600  273429     345 .venv/bin/python -B acceptance/replay.py /dev/shm/fa/c2 2026-12-16T09:20:00Z 2026-12-16T11:15:00Z /dev/shm/fa/out_c2 --fast --
```
**Estimate**
```
rate 11.44 ms per second with ticks; seven side by side 1.28 times slower; start-up 62s
14 Dec 2026   22349 s with ticks, alone  256s, side by side with start-up  388s
15 Dec 2026   35569 s with ticks, alone  407s, side by side with start-up  581s
16 Dec 2026   37033 s with ticks, alone  424s, side by side with start-up  602s
17 Dec 2026   38878 s with ticks, alone  445s, side by side with start-up  629s
21 Dec 2026   32385 s with ticks, alone  371s, side by side with start-up  535s
22 Dec 2026   36500 s with ticks, alone  418s, side by side with start-up  595s
24 Sep 2025   32500 s with ticks, alone  372s, side by side with start-up  536s
8 Oct 2025    31738 s with ticks, alone  363s, side by side with start-up  525s
3 Dec 2025    31160 s with ticks, alone  357s, side by side with start-up  517s
17 Dec 2025   33535 s with ticks, alone  384s, side by side with start-up  551s
sum 5460
7 cores, shared preparation 0 core-s: 0 + 834 = 834 s 13.9 min
7 cores, shared preparation 600 core-s: 86 + 834 = 919 s 15.3 min
7 cores, shared preparation 900 core-s: 129 + 834 = 962 s 16.0 min
7 cores, shared preparation 1200 core-s: 171 + 834 = 1005 s 16.8 min
7 cores, shared preparation 2240 core-s: 320 + 834 = 1154 s 19.2 min
8 cores, shared preparation 0 core-s: 0 + 743 = 743 s 12.4 min
8 cores, shared preparation 600 core-s: 75 + 743 = 818 s 13.6 min
8 cores, shared preparation 900 core-s: 112 + 743 = 855 s 14.3 min
8 cores, shared preparation 1200 core-s: 150 + 743 = 893 s 14.9 min
8 cores, shared preparation 2240 core-s: 280 + 743 = 1023 s 17.0 min
```
**Commit hook** (scoped route, not the full suite)
```
====================== 1357 passed in 1205.26s (0:20:05) =======================
pre-commit: scoped tests passed: tests/technical/test_planner.py tests/technical/test_no_historical_prices.py tests/technical/test_history_door.py tests/functional/test_tick_strategies_isolation.py tests/technical/test_settings.py tests/technical/test_orders.py tests/technical/test_execution_integrity.py tests/technical/test_trade_manager.py tests/technical/test_safety.py tests/technical/test_rules_9_and_11.py tests/functional/test_opposite_position_engine.py tests/functional/test_safety_real_calendar.py tests/technical/test_news.py
exit 0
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
9c4bf2bad141c1ff4b22f1ea31b90e9dd6ecb6c8854804f8580245f7cbb56c80  acceptance/pins.py
ba2b9763e4ec9650eda7c603d8a83b6cd799bab9cf060779c09bf76b9c0e3dfd  acceptance/planner_warm.py
1c0d7dd939822edfea1a607df8a36ba4478b54d1f726849866f52437f981e95f  acceptance/prepare.py
c546b1002081c7be049746aeaa83fdd189eee7a6db83293f5dba752a066523da  acceptance/replay.py
356af12895d64b900f6daf8fbf925c78e3427f2ea8cc96f1500163b4e5c30011  acceptance/sample.py
c9ce1ea97a0f4117147d9da3d801b4a53228a86006f3a6d648cddb6a17bf08c1  acceptance/pins.json
```
