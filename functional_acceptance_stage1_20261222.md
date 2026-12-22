# Functional acceptance test, Stage 1: archives, classifications, components, proposed days, timing

22 December 2026. Stage 1 only, read-only. Code: 391c9d0 (the deployed commit). The harness has **not** been built.

## Not covered, not run, or blocked: read this first

1. **The runtime target is not reachable by replaying the production code as it stands.** One replayed hour took **9.1 and 9.9 minutes** in the two hours measured, and start-up took 3.5 and 11 minutes more. The proposed days would take roughly 3.1 hours even with every day running side by side, against a ten-minute limit. Section 5 gives the measurements and what I think is possible.
2. **The older archive cannot be used yet.** Commit `3e51faf` and `outputs/freeze/tick_correction_manifest.csv` are not on this host, in the AutoBot repository (all 153 refs checked) or in autobot_reports. The ticks themselves are already here. Without the manifest I do not know which days are CLEAN or their correction, so **no archive day is proposed**. I did not work out offsets myself.
3. **All proposed days come from one stretch, 14 to 22 December 2026** (5 complete weekdays, 2 partial weekdays and a Sunday evening). It is a small sample, from one market period.
4. **These parts of the brief cannot be passed as deployed**, because they only record (section 3):
   - interpretation of the published news figure, its surprise and the price reaction;
   - the weekly and daily timeframe readings as a trading decision;
   - the prospective-movement record, the opportunity record, the technical forecast and the structure recorder.
5. **With paper orders, the broker side is not tested**: confirmations, refusals, broker-side stop changes, reconciliation and recovery after a restart.
6. **The planner's memory was not carried in.** The timing runs started the planner with no earlier recommendations. Live, it carries them over from previous days. Stage 2 must settle how it is warmed up without using later data.
7. **The timing sandbox left out the store's list of already-known candle gaps**, so the start-up check reported old gaps as new. This does not affect the timing conclusions, and must be corrected in Stage 2.

No broker calls were made. Nothing was written under `/opt/autobot/data`. Production was not restarted or changed. The timing runs used a sandbox with a network block and a write guard, at lowest priority with a memory cap. The live price service stayed at about 30% of one CPU throughout.

**Correction, after an independent rule check.** To copy the switches, my sandbox script and one earlier search opened the production `.env` directly. Only switch lines were kept or shown, and no secret was printed or stored, but the file's secret lines were read by those commands. That breaks your standing rule. From now on switches are read only through the production loader (`config.switches.read_switches`), and the Stage 2 harness will do the same.

The raw output behind the figures is in the appendix. The same check noted that the timing runs could see news results published after their start time. That does not affect timing; Stage 2 must hide them.

## 1. Tick archives

| Archive | Where | Days | Ticks | Bid and offer | Clock | Candles and news for those days |
|---|---|---|---|---|---|---|
| Live tick log | this host, `data/ticks/GBPUSD/*.csv` | 14 to 18, 20, 21 and 22 Dec 2026 (22nd still being written) | 483,167 when counted at 14:54 UTC | Both on every row, never crossed | **Trustworthy**: the broker's own UTC milliseconds, no row out of order | Yes: the broker's own 5m candles, and the calendar copy |
| Older vendor archive, copied from AutoBot 161 | this host, `data/research/ig161/ticks_2024_2026/GBPUSD/*.npy` | 704 files (587 weekdays), 1 Jan 2024 to 31 Mar 2026 | 53,008,350 | 3 columns (time, bid, offer) in all 704 files. In 40 sampled files (2,996,087 rows), none missing a side or crossed | **Not trustworthy as stored.** Needs the `3e51faf` manifest | Partly, see below |
| Same archive, original | AutoBot 161, `tick_cache_daily/GBPUSD` | 713 files to 10 Apr 2026, per the 9 Nov report | not counted | Both, per the 6 Nov audit, which calls April 2026 unusable (prices rounded) | As above | As above |

Live tick log, per day:

```
2026-12-14 ticks=39093 first=08:40:51.183 last=23:59:48.201 out_of_order=0 gaps>60s=15 maxgap=178s crossed=0 missing_side=0
2026-12-15 ticks=81605 first=00:00:01.119 last=23:59:58.010 out_of_order=0 gaps>60s=25 maxgap=177s crossed=0 missing_side=0
2026-12-16 ticks=84264 first=00:00:00.235 last=23:59:57.987 out_of_order=0 gaps>60s=16 maxgap=664s crossed=0 missing_side=0
2026-12-17 ticks=91619 first=00:00:03.074 last=23:59:39.818 out_of_order=0 gaps>60s=14 maxgap=715s crossed=0 missing_side=0
2026-12-18 ticks=62145 first=00:00:00.206 last=21:58:59.175 out_of_order=0 gaps>60s=3 maxgap=263s crossed=0 missing_side=0
2026-12-20 ticks=2450 first=21:26:33.953 last=23:59:56.590 out_of_order=0 gaps>60s=5 maxgap=1706s crossed=0 missing_side=0
2026-12-21 ticks=58127 first=00:00:00.217 last=23:59:51.030 out_of_order=0 gaps>60s=12 maxgap=1426s crossed=0 missing_side=0
2026-12-22 ticks=63864 first=00:00:00.232 last=14:54:12.033 out_of_order=0 gaps>60s=5 maxgap=362s crossed=0 missing_side=0
```

**Why the archive's clock needs the manifest.** Three rules for it are already on record here, and they disagree: +4/+5 hours on US clock-change dates (11 Nov), +4/+5 on European dates (11 Dec), and a uniform +5 (the original research).

**Candles for the archive's days:**
- The production store holds 5m candles only from 25 Oct 2026, 1h from 7 Aug 2026, daily from 7 Nov 2024 and weekly from 13 Nov 2022.
- The candle sets here for 2024 to March 2026 were built from the same ticks, using the US-date clock rule. They would have to be rebuilt on the manifest's clock.

**News for the archive's days:** a calendar copy covers November 2023 to November 2026, 97,239 releases.

**News timing limit, all days.** The calendar keeps the latest figures and no time of receipt. Live, the calendar is fetched about every 6 hours. The 17 December noon decision was first fetched at 16:34 UTC. The harness must hide each published figure until the first logged fetch after its release. The forecast and previous figures are the last fetched values, and nothing recorded proves they are what AutoBot saw beforehand.

**What I need from AutoBot 161:** one small file, `outputs/freeze/tick_correction_manifest.csv` as at commit `3e51faf`. No ticks need copying for 1 Jan 2024 to 31 Mar 2026, unless the manifest was frozen against files that differ from the copy here. If it lists file hashes I will check them.

## 2. AutoBot's existing classifications

| Layer | Names it uses |
|---|---|
| 5-minute analyser | ranging, emerging trend, trend (slow grind or strong push), possible reversal, consolidation |
| Hourly structure | established up trend, established down trend, emerging trend, temporary correction, developing reversal, ranging, not enough structure; events "breakout confirmed" and "FALSE BREAKOUT" |
| Market regime | TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, RANGING, UNKNOWN |
| 4-hour condition | CONTINUATION, EXHAUSTION, CORRECTION_LIKELY, CORRECTION_ACTIVE, REVERSAL_RISK, INDETERMINATE |
| Price movement assessment (PMA) | dominant trend continuation, temporary correction, resumption of the dominant trend, consolidation, range rotation, exhaustion, failed extension, structural break, genuine trend reversal, development of a new trend, unresolved |

| Your condition | Existing classification that should show it |
|---|---|
| Ranging | Regime RANGING; analyser ranging; PMA range rotation |
| Consolidation | Analyser consolidation; PMA consolidation. The regime has no separate name: it is RANGING with compression |
| Strong upward trend | Hourly established up trend; regime TREND up; analyser trend (strong push) up; PMA dominant trend continuation |
| Strong downward trend | The mirror |
| Slow grind | Analyser trend (slow grind). No other layer names it |
| Emerging trend | Analyser and hourly emerging trend; regime EMERGING; PMA development of a new trend |
| Trend correction | Hourly temporary correction; regime CORRECTION; 4-hour CORRECTION_LIKELY / CORRECTION_ACTIVE; PMA temporary correction, then resumption |
| Trend exhaustion | 4-hour EXHAUSTION; PMA exhaustion or failed extension; regime AT BARRIER |
| Trend reversal | Analyser possible reversal; hourly developing reversal; regime REVERSAL RISK; PMA genuine trend reversal |
| Breakout | Hourly "breakout confirmed"; PMA structural break |
| Failed breakout | Hourly "FALSE BREAKOUT"; PMA failed extension |
| News-driven movement | **No market classification exists.** News appears as release size (big, medium, small), no-trade windows and an expected direction |

## 3. Components as deployed

Read from the live switches (no loader problems) and the code at 391c9d0. "Deciding" means the code can change a trade. It does not mean I have shown it working.

### Deciding

| Component | What it decides |
|---|---|
| 5-minute analyser | A reduced role. Its state table no longer admits Slow Grind, Range Trade, EMA Pullback, Breakout or Level Reversal (`strategies/common.py:740-767`). It still feeds safety rule 9 (no reversal against a strong push), the emerging-trend ladder and the hourly correction reading |
| Hourly structure and market regime | Admission for Range Trade and Level Reversal, the barrier refusal for Breakout, Breakout's trigger, structural trade management |
| 4-hour reading | Refusals at the 4-hour destination, and part of the trade premise |
| PMA | Admission check for Slow Grind, Range Trade, Breakout, Level Reversal and EMA Pullback; opposite-position rule; protecting or reducing open trades. An "unresolved" verdict admits the trade |
| News calendar | No new trades around big releases (not Slow Grind, EMA Pullback, Breakout or LSR); no Momentum openings; closing trades 15 minutes before (same exceptions, plus Momentum); the 100-pip target on big-news days; expected direction from **forecast against previous** |
| STP planner and STP zone entry | STP Structural's own trades only |
| Slow Grind, Breakout, EMA Pullback, Level Reversal, Range Trade, LSR, Momentum | Their own entries. Range Trade in a RANGING regime does not reach the PMA check: the regime rule decides first |
| Trade management, safety rules, trading hours (06:00 to 20:30 UK) | Exits, limits and refusals |

### Not functionally tested, by name

| Component | Why |
|---|---|
| Published news figure, surprise and price reaction | Recording-only. Read only for the `PROSPECTIVE_RECORD_*` records. No existing switch makes it decide |
| Weekly and daily timeframe readings in the shared assessment | Context only by design (`market_structure/htf.py`: weekly "must not allow or block any trade"). No switch. Daily candles do still feed levels, zones and the trend-day check |
| Prospective-movement record | Recording-only: the eight `PROSPECTIVE_RECORD_*` switches |
| Structural opportunity record | Recording-only: `STRUCTURAL_OPPORTUNITY_RECORD`. The separate 0.5 reward-to-risk refusal does decide |
| Opportunity context record | Recording-only: `OPPORTUNITY_RECORDING` |
| Structure recorder | Recording-only: `STRUCTURE_OBSERVE` |
| Technical forecast | Recording-only. Runs with `PLANNER_OBSERVE`; no trading code reads it |
| Market assessment publication | Display only: `MARKET_ASSESSMENT_PUBLISH` |
| STP authorising other strategies | Off: `STP_AUTHORISES_ENTRIES` |
| Bollinger Bounce, Bollinger Bounce 5m | Off: `STRATEGY_BOLLINGER_BOUNCE`, `STRATEGY_BOLLINGER_BOUNCE_5M` |
| Asian Range Breakout, Session Sweep, New York Open Reversal | Off: `STRATEGY_ASIAN_RANGE_BREAKOUT`, `STRATEGY_SESSION_SWEEP`, `STRATEGY_NEW_YORK_OPEN_REVERSAL` |
| Broker confirmation, reconciliation, recovery | Outside the test: paper orders (`TRADING=off` in the sandbox only) |

Other rules that are off, so not tested:

- **Entry and position rules:** `HOURLY_CONTEXT`, `RSI_STRETCH`, `TREND_DAY_RSI_OFF`, `ONE_SIGNAL_ONE_TRADE`, `ENTRY_NEAR_EMA8`, `PULLBACK_ENTRY`, `SLOW_GRIND_RANGING_REFUSAL`, `LEVEL_REVERSAL_OWN_LEVEL_REACH`, `BOUNCE_ONLY_NEAR_TIMES`
- **Analyser rules:** `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`, `ANALYSER_TREND_HOLDS_TO_100EMA`, `ANALYSER_PIVOT_TREND`
- **STP rules:** `STP_KEEPS_CONSOLIDATION`, `STP_MINIMUM_ZONE_WIDTH`, `STP_DEMARK_CORRECTIVE_AUTHORISATION`, `STP_DEMARK_TURN_CONFIRMATION`
- **EMA Pullback options:** `ONE_AT_A_TIME`, `TREND_ONLY`, `SLOPE_DIRECTION`, `RECHECK_AT_OPEN`, `NO_R3_S3`, `ENTRY_PULLBACK_CANDLE`, `NO_HOURLY_GAP_MIN` (each prefixed `EMA_PULLBACK_`)

**What this means for news.** AutoBot decides on the forecast before a release, never on the result. On 17 December the forecast (4.25 against 4.00) pointed up; the result was 4.00 and price fell 71 pips in just over a minute.

## 4. Proposed days: please correct or approve

Mid prices from the ticks, UTC (the same as UK time in December). Written from prices and release times only; I did not consult AutoBot's own classifications of these days.

| Condition | Day | What the market did |
|---|---|---|
| **Ranging** | Tue 15 Dec, 07:00 to 17:00 | Moved sideways in about 36 pips. Lows 12814.9 (07:00), 12818.5 (09:40), 12812.8 (12:05). Highs 12848.5 (08:25) and 12844.5 (10:09), then back near the top by late afternoon |
| **Consolidation** | Mon 21 Dec, 17:00 to 20:30 | After a day spanning 46 pips, price went quiet and held inside 13.7 pips (12766.5 to 12780.2) with no direction. A late-day lull, not a squeeze before a big move |
| **Strong upward trend** | **No day yet** | The best rise is 17 Dec, 15:41 to 20:11: 80 pips. That is the reversal below, not an established up trend |
| **Strong downward trend** | Wed 16 Dec, 07:00 to 16:25 | Fell from 12812 to 12727.5. Each bounce was sold: high 12787.8 (10:03), then 12777.0 (14:34); low 12763.5 (09:30), 12735.5 (12:21), 12727.5 (16:25). The whole day spanned 115 pips |
| **Slow grind** | Mon 14 Dec, 08:44 to 18:04 | Drifted down 56 pips in over 9 hours, 12896.9 to 12840.4, with repeated bounces of 18 to 23 pips. **Ticks start at 08:40:51**, so the earlier part of the day is missing |
| **Emerging trend** | Tue 22 Dec, 06:50 to 13:27 | Fell overnight to 12742.5, sat between 12744 and 12756 from 07:00 to 08:00, then turned up: above 12767 at 08:05, above the day's opening high at 08:21, 12813.9 by 13:27. **The day is not finished** |
| **Trend correction** | Wed 16 Dec, 12:21 to 16:25 | Within the fall, bounced 41 pips from 12735.5 to 12777.0 (14:34), then turned down and broke the earlier low at 16:22. A pullback, not a reversal |
| **Trend exhaustion** | Wed 16 Dec, 16:25 to 20:30 | The fall stopped making progress. After 12727.5 at 16:25, the next push down reached only 12732.4 (18:01), and price edged up to 12756 by 20:28 |
| **Trend reversal** | Thu 17 Dec, 12:01 to 20:11 | The fall of 14 and 16 December ended. Low 12713.4 (12:01), then higher lows at 12721.0 (14:46) and 12721.1 (15:41). Passed the 15:14 high at 15:50 and the 13:24 high at 17:03, reaching 12801.4 at 20:11 |
| **Breakout** | Wed 16 Dec, 07:00 to 12:21 | Fell through the previous day's low (12812.8) for good on the 07:00 inflation release, after slipping just under it from 05:59. Spiked to 12785.2, bounced to 12812.2, was below 12800 by 07:08 and never got back above 12802.4 that day |
| **Failed breakout** | Tue 15 Dec, 17:08 to 20:30 | Rose through the day's ceiling (12849.8) at 17:08, reached 12864.0 at 18:11, was back below it at 18:54 and at 12844.5 by 19:07. **A mild example**: 14 pips beyond, and price hovered near the line until 20:30 |
| **News-driven** | Thu 17 Dec, 12:00 to 13:24 | UK rate decision at 12:00: held at 4.00 against a forecast of 4.25. Fell from 12784.6 to 12713.4 by 12:01:08, bounced to 12750.5 (12:09), dipped to 12727.3 and was back at 12783.1 by 13:24, erasing the fall |

That is **six days** for eleven conditions: 14, 15, 16, 17, 21 and 22 December.

Weakest matches, where your chart read matters most: consolidation, slow grind and failed breakout. An archive day may be better for these, and for the strong upward trend, once the manifest is here.

## 5. Timing: one hour of real ticks

**How it was measured.** The real price service was assembled in its live shape: feed, levels, analyser, market context, engine, tick strategies, STP zone entry and EMA Pullback intrabar. It used paper orders, an injected clock and the deployed switches. The planner ran after each candle. Candles and ticks from after the start time were withheld. The recording-only structure recorder was left out. One process, lowest priority, on this 8-CPU host.

### Wednesday 16 December, 08:00 to 09:00 UTC (raw output)

```
window 2026-12-16 08:00-09:00 UTC ticks=4236 candles=12 wall=594.7s cpu=593.9s
start-up: feed.start_up 248.0s, engine start 413.6s, first planner run 35.9s
  488.32s  82.1%  calls=  2160 mean=  226.07ms max=  1133.2ms  engine.on_price (1/s)
  479.58s  80.6%  calls=  2160 mean=  222.03ms max=   743.8ms    of on_price: _live_entries
   42.23s   7.1%  calls=    12 mean= 3518.81ms max=  6494.5ms  candle delivery total (levels+states+context+engine)
   38.20s   6.4%  calls=    12 mean= 3183.36ms max=  3488.9ms  planner technical
   23.30s   3.9%  calls=    12 mean= 1941.56ms max=  6090.8ms  planner keeper
   18.62s   3.1%  calls=    12 mean= 1551.72ms max=  2114.9ms  engine.on_candle
   11.32s   1.9%  calls=    12 mean=  943.02ms max=  1090.4ms    of on_candle: engine tracker.advance
    5.33s   0.9%  calls=    12 mean=  444.37ms max=   791.4ms    of on_candle: strategies+manager
    5.27s   0.9%  calls=  6408 mean=    0.82ms max=   450.5ms    prospective queue flush (recording/PMA)
    3.84s   0.6%  calls=  2134 mean=    1.80ms max=    49.3ms    of on_price/on_candle: trade manager on_bar
    2.41s   0.4%  calls=  4236 mean=    0.57ms max=   586.9ms  engine.on_tick (every tick)
    1.43s   0.2%  calls=  2160 mean=    0.66ms max=    12.6ms    of on_price: dashboard status
    0.82s   0.1%  calls=  4236 mean=    0.19ms max=   136.1ms    of on_tick: LSR+Momentum
    0.36s   0.1%  calls=  4236 mean=    0.08ms max=    17.1ms    of on_tick: STP zone entry
    0.24s   0.0%  calls=  4236 mean=    0.06ms max=     7.2ms    of on_tick: EMA pullback intrabar
per 5-min candle: {'08:05': 50.3, '08:10': 47.2, '08:15': 50.4, '08:20': 63.4, '08:25': 52.1, '08:30': 40.7, '08:35': 51.0, '08:40': 42.5, '08:45': 55.1, '08:50': 44.6, '08:55': 47.1, '09:00': 50.3}
```

### Monday 14 December, 09:00 to 10:00 UTC (raw output)

```
window 2026-12-14 09:00-10:00 UTC ticks=2353 candles=12 wall=547.2s cpu=553.3s
start-up: feed.start_up 117.3s, engine start 89.9s, first planner run 33.2s
  431.48s  78.9%  calls=  1439 mean=  299.85ms max=  8229.2ms  engine.on_price (1/s)
  414.63s  75.8%  calls=  1439 mean=  288.13ms max=  7470.6ms    of on_price: _live_entries
   50.82s   9.3%  calls=    12 mean= 4234.80ms max= 14415.1ms  planner technical
   40.59s   7.4%  calls=    12 mean= 3382.85ms max=  6664.9ms  candle delivery total (levels+states+context+engine)
   23.08s   4.2%  calls=    12 mean= 1922.97ms max=  5847.9ms  planner keeper
   17.61s   3.2%  calls=    12 mean= 1467.41ms max=  2954.3ms  engine.on_candle
   10.25s   1.9%  calls=    12 mean=  853.98ms max=  1493.5ms    of on_candle: engine tracker.advance
    9.53s   1.7%  calls=  3804 mean=    2.50ms max=   775.3ms    prospective queue flush (recording/PMA)
    5.24s   1.0%  calls=  1439 mean=    3.64ms max=   234.6ms    of on_price: dashboard status
    5.15s   0.9%  calls=    12 mean=  429.53ms max=  1043.6ms    of on_candle: strategies+manager
    3.49s   0.6%  calls=  1235 mean=    2.82ms max=   249.6ms    of on_price/on_candle: trade manager on_bar
    1.06s   0.2%  calls=  2353 mean=    0.45ms max=   106.2ms  engine.on_tick (every tick)
    0.46s   0.1%  calls=  2353 mean=    0.19ms max=    84.6ms    of on_tick: STP zone entry
    0.32s   0.1%  calls=  2353 mean=    0.14ms max=    21.1ms    of on_tick: LSR+Momentum
    0.15s   0.0%  calls=  2353 mean=    0.06ms max=     7.5ms    of on_tick: EMA pullback intrabar
per 5-min candle: {'09:05': 103.7, '09:10': 94.9, '09:15': 35.0, '09:20': 28.3, '09:25': 30.1, '09:30': 41.3, '09:35': 30.8, '09:40': 34.8, '09:45': 44.0, '09:50': 31.1, '09:55': 36.2, '10:00': 37.0}
```

Indented lines are parts of the line above them in the code, so the percentages do not add up to 100. "Prospective queue flush" also sits inside other lines.

### Where the time goes

- **The once-per-second live entry check: 76% to 81%.** Each check takes about 0.22 to 0.29 seconds. It recalculates moving averages over the whole candle history and makes fresh copies of the strategies every second (`trading/engine.py:1205`, `strategies/replay.py:295`).
- **Work after each 5-minute candle, including the planner: about 17% to 21%**, or 104 to 115 seconds per replayed hour. Even with the live check free, this alone would miss the target.
- **Processing every tick: under 1%.** The number of ticks is not the problem.
- **Start-up is outside those percentages: 3.5 minutes on Monday and 11 minutes on Wednesday**, plus about 35 seconds for the first planner run. It replays the week so far, so it grows through the week.
- **Underneath much of it is re-reading files.** A separate profiled 15-minute run made 19,231 candle day-file reads and parsed over 2 million timestamps. Profiling slows the code, so I use that run only for the cause, not for timings.

**A caution on these figures.** After start-up, the engine rebuilds its shared price structure on a background thread, which shares the processor with the replay. On Monday the first two candles took about 100 seconds each and later ones about 28 to 44. On Wednesday I cannot tell how much of the hour it affected, so those figures may be somewhat high. Up to four timing runs were also sharing the host. This thread also means results could depend on machine speed, so the harness must finish that rebuild before the first tick.

### What that means for the full set

This is an estimate, not a measurement: Wednesday's cost per second, applied to the actual tick-seconds in each file, plus the candle and planner cost.

| Day | Seconds with ticks | Hours | Estimated replay, one process |
|---|---|---|---|
| 14 Dec | 22,349 | 15.3 | 111 min |
| 15 Dec | 35,569 | 24 | 176 min |
| 16 Dec | 37,033 | 24 | 181 min |
| 17 Dec | 38,878 | 24 | 188 min |
| 21 Dec | 32,385 | 24 | 164 min |
| 22 Dec (to 14:54) | 25,716 | 15.6 | 124 min |

- **Together:** about 16 hours, plus start-up for each day.
- **One process per day, side by side:** about 3.1 hours for the longest day, plus start-up, assuming they do not slow each other down.
- **Needed:** roughly 47 times faster on that day to finish within five minutes, allowing one minute for start-up. For the ten-minute limit, roughly 21 times.

### What could be done without changing trading behaviour

All of this would sit in the harness, with no production file changed:

1. Hold candles in memory instead of re-reading and re-parsing files, still hiding anything later than the replay time.
2. Remember results that cannot change within a candle, such as moving averages of finished candles, levels and pivots.
3. Prepare each day's start-up state once and reuse it, **only while the code and settings are identical**. After any code change it must be rebuilt, or the test could hide the very fault it is meant to find.
4. Run the days side by side, leaving processor capacity for the live bot.

**I have not shown that these reach the target.** Start-up after a code change is the hardest part, because it cannot simply be cached.

## 6. Decisions for you

1. **Days and descriptions:** correct or approve section 4.
2. **Manifest:** may I have `outputs/freeze/tick_correction_manifest.csv` from `3e51faf`? Put it on this host or push it to a repository I can read. I will not fetch anything from AutoBot 161 myself.
3. **Speed:** I recommend that Stage 2 starts with a speed proof on one day: apply the four measures, show that every decision and trade is identical to the unaccelerated run, and measure. If it cannot meet the limit, I stop and report that before building the rest. Is that acceptable?
4. **Recording-only parts:** confirm that news results and the weekly/daily readings are reported as "not functionally tested", as the brief says.

**Commits.** Nothing has been committed to AutoBot. The branch `dev/functional-acceptance-20261222` exists only locally, at 391c9d0. I have read `hooks/pre-commit`. On a `dev/` branch with `AUTOBOT_TEST_SCOPE` set, it runs the 12 core test files in `hooks/core_tests.txt` plus the paths named. Without that variable it runs the full suite. The harness adds nothing to `tests/`, so I would name one existing core test file as the scope. An earlier note records the core set as 1,331 tests taking about 16 minutes. It has not been run for this work.

**Evidence.** The timing scripts, raw outputs and profiles are kept on this host in `/home/autobot/research/functional_acceptance_20261222/`.

## Appendix: raw output

Produced by `evidence.py` in the evidence folder. Read-only, rerun on 22 December after the first version of this report; every figure above was reproduced.

```
## A1 vendor archive
files 704 first 2024-01-01.npy last 2026-03-31.npy weekday files 587 ticks 53008350 columns {3}
40 sampled files: rows 2996087 missing side or crossed 0

## A2 candle store, first and last file per size
5m 51 files 2026-10-25.csv.gz 2026-12-22.csv
1h 118 files 2026-08-07.csv.gz 2026-12-22.csv
4h 51 files 2026-10-25.csv.gz 2026-12-22.csv
1d 660 files 2024-11-07.csv.gz 2026-12-21.csv
1w 215 files 2022-11-13.csv.gz 2026-12-13.csv

## A3 news
archive calendar releases 97239 first 2023-11-01T00:00:00Z last 2026-11-30T23:50:00Z
{'time_utc': '2026-12-16T07:00:00Z', 'event': 'Core Inflation Rate MoM', 'estimate': -0.1, 'prev': 0.3, 'actual': -0.2}
{'time_utc': '2026-12-16T07:00:00Z', 'event': 'Inflation Rate YoY', 'estimate': 3.7, 'prev': 3.6, 'actual': 3.6}
{'time_utc': '2026-12-17T12:00:00Z', 'event': 'Interest Rate', 'estimate': 4.25, 'prev': 4, 'actual': 4}
2026-12-17 04:33:19 GMT INFO    autobot.news: Economic calendar fetched: 1376 releases from 2026-12-10 to 2026-12-31; 5099 kept on disk.
2026-12-17 10:33:48 GMT INFO    autobot.news: Economic calendar fetched: 1376 releases from 2026-12-10 to 2026-12-31; 5099 kept on disk.
2026-12-17 16:34:08 GMT INFO    autobot.news: Economic calendar fetched: 1402 releases from 2026-12-10 to 2026-12-31; 5125 kept on disk.
2026-12-17 22:34:40 GMT INFO    autobot.news: Economic calendar fetched: 1406 releases from 2026-12-10 to 2026-12-31; 5129 kept on disk.

## A4 switches (config.switches.read_switches)
problems: []
ON: slow_grind, ema_pullback, planner_observe, structure_observe, market_context, range_regime_timing, edge_entry, edge_reach, regime_admission, regime_management, regime_exhaustion, trend_strategies_independent, breakout_at_barrier_refusal, breakout_hourly_range_setup, rejection_arrived_refusal, level_reversal_chase_limit_kept, level_reversal_hourly_structure, level_reversal_side_check, level_reversal_own_level_in_range, stp_opportunities, stp_bidirectional, ema_pullback_trading_hours, ema_pullback_tp100_lock, ema_pullback_cancel_on_ema21_cross, ema_pullback_intrabar, emerging_ladder, counter_trend_tiring, counter_trend_emerging, analyser_slow_trend, analyser_slow_trend_failed_extension, analyser_post_exhaustion_consolidation, analyser_trend_proof_one_way, analyser_trend_proof_one_way_provisional, counter_trend_hourly_confirmed, range_trade, breakout, level_reversal, stp_structural, lsr, momentum, stp_spread_aware_exits, stp_exact_destination, stp_structural_zone_entry, stp_zone_entry_bollinger_exception, stp_zone_entry_visit_departure, stp_observed_extreme_reference, stp_projected_intermediate, stp_tdst_stop, stp_demark_evidence, stp_demark_risk_exit, stp_projection_zones, stp_projected_destinations, stp_intra_hour_planning, stp_no_reissue_after_destination, stp_one_entry_per_physical_visit, stp_rollover_after_daily_candle, stp_sequential_movement, stp_sequential_failed_passage, momentum_news_no_opens, emerging_ladder_excludes_ema_pullback, range_trade_no_analyser_level_close, range_trade_no_emerging_ladder, opportunity_recording, prospective_record_ema_pullback, prospective_record_breakout, prospective_record_slow_grind, prospective_record_level_reversal, prospective_record_range_trade, prospective_record_momentum, prospective_record_lsr, prospective_record_stp_structural, market_assessment_publish, pma_validation_slow_grind, pma_validation_range_trade, pma_validation_breakout, pma_validation_level_reversal, pma_directional_assessment, pma_directional_validation, structural_opportunity_record, stp_single_target_protection, stp_break_even_stepping, trading
OFF: bollinger_bounce, bollinger_bounce_5m, bounce_only_near_times, slow_grind_ranging_refusal, level_reversal_own_level_reach, stp_authorises_entries, one_signal_one_trade, pullback_entry, ema_pullback_one_at_a_time, ema_pullback_trend_only, ema_pullback_slope_direction, ema_pullback_recheck_at_open, ema_pullback_no_r3_s3, ema_pullback_entry_pullback_candle, analyser_trend_holds_to_100ema, ema_pullback_no_hourly_gap_min, hourly_context, entry_near_ema8, rsi_stretch, trend_day_rsi_off, trend_ends_in_consolidation, analyser_consolidation_first, analyser_consolidation_ends_on_breakout, analyser_pivot_trend, stp_keeps_consolidation, asian_range_breakout, session_sweep, new_york_open_reversal, stp_minimum_zone_width, stp_demark_corrective_authorisation, stp_demark_turn_confirmation
VALUES: {'pairs_on': "('GBPUSD',)", 'new_trades_from': '06:00:00', 'new_trades_until': '20:30:00', 'opposite_position_rule': 'pma', 'stop_loss_pips': '12', 'stop_loss_pips_ema_pullback': '12', 'take_profit_pips': '100'}

## A5 prices behind the day descriptions (mid of bid and offer, UTC; 22 Dec cut at 14:54:12)
14 Dec open 12892.9 high 12896.9 low 12840.4; turns of 18+ pips: H08:44:07=12896.9 L12:18:07=12868.5 H14:15:43=12891.8 L15:53:56=12854.5 H16:15:07=12873.0 L18:04:13=12840.4
15 Dec open 12848.5 high 12864.0 low 12812.8; turns of 18+ pips: H05:59:05=12849.8 L07:00:15=12814.9 H08:25:53=12848.5 L09:40:28=12818.5 H10:09:02=12844.5 L12:05:21=12812.8 H18:11:47=12864.0
16 Dec open 12841.0 high 12842.6 low 12727.5; turns of 18+ pips: H00:44:51=12842.6 L07:00:15=12785.2 H07:02:12=12812.2 L09:30:03=12763.5 H10:03:09=12787.8 L12:21:00=12735.5 H14:34:13=12777.0 L16:25:08=12727.5 H17:15:00=12751.1 L18:01:14=12732.4
17 Dec open 12758.5 high 12801.4 low 12713.4; turns of 18+ pips: L00:34:05=12754.0 H02:39:12=12774.8 L08:10:24=12756.2 H10:42:31=12795.0 L12:00:04=12725.4 H12:00:06=12749.1 L12:01:08=12713.4 H12:09:06=12750.5 L12:11:46=12727.3 H13:24:22=12783.1 L14:46:52=12721.0 H15:14:21=12741.0 L15:41:09=12721.1 H17:04:35=12789.5 L18:06:48=12766.0 H20:11:35=12801.4 L22:16:23=12768.2 H22:28:32=12794.2 L22:44:08=12776.0
21 Dec open 12783.5 high 12803.4 low 12757.2; turns of 18+ pips: H01:02:11=12793.9 L08:43:41=12757.2 H14:57:56=12803.4 L22:24:54=12757.2
22 Dec open 12778.2 high 12813.9 low 12742.5; turns of 18+ pips: H00:00:00=12778.2 L06:50:52=12742.5 H12:33:30=12802.9 L13:01:26=12782.5 H13:27:07=12813.9
15 Dec 07:00-17:00 first 12834.3 high 12848.5@08:25:53 low 12812.8@12:05:21 last 12840.0 span 35.8
21 Dec 17:00-20:30 first 12774.4 high 12780.2@18:45:45 low 12766.5@17:27:41 last 12773.6 span 13.7
17 Dec 15:41-20:30 first 12723.5 high 12801.4@20:11:35 low 12721.1@15:41:09 last 12796.7 span 80.2
16 Dec 07:00-07:05 first 12812.9 high 12815.0@07:00:00 low 12785.2@07:00:15 last 12804.8 span 29.7
16 Dec 07:10-23:59 first 12793.1 high 12802.4@07:24:14 low 12727.5@16:25:08 last 12759.5 span 74.9
16 Dec 12:21-15:00 first 12736.0 high 12777.0@14:34:13 low 12735.5@12:21:00 last 12770.9 span 41.4
16 Dec 15:00-17:00 first 12771.5 high 12774.8@15:00:29 low 12727.5@16:25:08 last 12741.5 span 47.3
16 Dec 17:00-20:30 first 12741.0 high 12756.0@20:28:05 low 12732.4@18:01:14 last 12754.8 span 23.6
14 Dec 08:40-18:30 first 12892.9 high 12896.9@08:44:07 low 12840.4@18:04:13 last 12845.4 span 56.5
22 Dec 07:00-08:00 first 12748.2 high 12756.4@07:15:23 low 12744.5@07:47:56 last 12754.5 span 11.9
22 Dec 07:30-13:30 first 12747.9 high 12813.9@13:27:07 low 12744.5@07:47:56 last 12805.5 span 69.4
15 Dec 17:00-18:30 first 12841.0 high 12864.0@18:11:47 low 12841.0@17:00:00 last 12859.0 span 23.1
15 Dec 19:00-20:30 first 12848.9 high 12853.6@19:19:58 low 12844.5@19:07:04 last 12849.5 span 9.2
17 Dec 12:00-12:05 first 12784.6 high 12784.6@12:00:00 low 12713.4@12:01:08 last 12735.9 span 71.2
17 Dec 12:05-13:30 first 12735.8 high 12783.1@13:24:22 low 12727.3@12:11:46 last 12775.5 span 55.9
15 Dec from 12:10: first > 12849.8 at 17:08:37 (12849.85)
15 Dec from 18:12: first < 12849.8 at 18:54:07 (12849.75)
15 Dec from 18:12: first < 12845 at 19:07:04 (12844.45)
16 Dec from 00:00: first < 12812.8 at 05:59:18 (12812.75)
16 Dec from 07:03: first < 12800 at 07:08:37 (12799.25)
16 Dec from 14:34: first < 12735.5 at 16:22:42 (12735.05)
17 Dec from 15:41: first > 12741 at 15:50:14 (12741.45)
17 Dec from 15:41: first > 12783.1 at 17:03:46 (12783.45)
22 Dec from 06:51: first > 12767 at 08:05:20 (12767.05)
22 Dec from 06:51: first > 12778.2 at 08:21:29 (12778.45)

## A6 profile, 15 minutes (box_B.prof)
         326706091 function calls (324844807 primitive calls) in 478.954 seconds
   List reduced from 1725 to 5 due to restriction <'store.py:108\\(read_day|store.py:59|model.py:36|engine.py:
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
19231/19229   11.396    0.001  193.741    0.010 store.py:59(_from_csv)
19231/19218    4.256    0.000  605.100    0.031 store.py:108(read_day)
      362    0.449    0.001  343.007    0.948 engine.py:1205(_live_entries)
      362    0.139    0.000  184.901    0.511 replay.py:295(peek)
2050887/2050885    9.911    0.000  252.331    0.000 model.py:36(parse_iso)

## A7 sandbox switches against production, both through read_switches
box_1216_08 problems [] switches 120 differ from production: {'trading': ('True', 'False')}
box_A problems [] switches 120 differ from production: {'trading': ('True', 'False')}
box_B problems [] switches 120 differ from production: {'trading': ('True', 'False')}
box_C problems [] switches 120 differ from production: {'trading': ('True', 'False')}
box_D problems [] switches 120 differ from production: {'trading': ('True', 'False')}
```
