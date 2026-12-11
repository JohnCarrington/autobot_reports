# Why this morning's rise was not held as "trend up" (Fri 11 Dec 2026)

Follow-on to `pivot_trend_rule_prebuild_20261211.md`. **Report only: nothing built, changed or switched on.** No branch, no code, no `.env` edit, no restart, no IG call. The switches were turned on **in memory, in an offline replay process only** (`StateTracker(record=False)`, which writes nothing; nice 19, 1.5 GB memory cap, 5-minute timeout). All times are UTC, which is UK time today. Prices are the sell (bid) side the analyser uses. The daily pivot is 12951.1 (`data/levels/GBPUSD/current.json`: "daily candle Thu 10 Dec (sell H 13049.5 L 12897.8 C 12905.9)").

## Summary

- **On the live settings, the morning rise never reached "trend up".** From 07:10 to 07:50 there were seven new highs on the upper band. The EMAs were stacked up, the close was above all four EMAs and the band was sloping, so every condition of the trend test passed except "a bounce failed on an earlier candle": every candle in the climb was green. At 07:55 the breakout cancel ("2 closes back inside the Bollinger bands") ended it. From then until 09:55 the reading was "consolidation", even as price rose to 12968.8.
- **With `ANALYSER_TREND_HOLDS_TO_100EMA` on, it reaches "trend up" at 08:25 but loses it at 08:40.** Two existing rules do this:
  - **08:40, possible reversal down** (`analyser/states.py:383-393`). After an up move of 49.5 pips, a sell rejection was confirmed at three minor levels (turning lows 12956.7 and 12960.3, London session high 12962.6). The price had dipped 8.6 pips from its high (close 12956.1 against the high of 12964.7). This rule accepts **any** level except the bands. It does not need a "strong" level, as starting an emerging trend does.
  - **08:45, emerging trend down** (`:350-353`). The reversal "triggered" because the low (12954.2) went 0.5 pips under the trigger (12954.7), even though the candle closed **up** at 12960.5.
  - **08:55, consolidation** (`:532-557`). That new emerging down trend was cancelled by 2 closes back above the London session high 12962.6 (12962.8 at 08:50, 12967.1 at 08:55). A cancel always falls back to "consolidation" or "ranging" (`base()`, `:232-244`), **never back to the trend it interrupted**.
- **From 09:30 to 13:30 with the switch on**, the reading is the same as live: consolidation until 09:55, emerging trend up 09:55–11:50 (rejection at round number 12950 / pivot), consolidation 11:50–12:45, emerging trend up 12:45, emerging trend down at 13:35.
- **With `TREND_ENDS_IN_CONSOLIDATION` also on** (an existing switch, off in `.env`), "trend up" holds from 08:25 to **11:50**, when the narrow-band consolidation reading ends it (`:431-432`).
- **13:05 (Johnny's emerging-down point).** The sell rejection off the upper band was confirmed at 13:05. But its levels were the upper band and the New York session high, which are not "strong", so it could not replace the emerging trend up (`:377-382`, `:339-345`). It also could not make a possible reversal, because the up trend had moved only 6.0 pips and that needs 30 (`:387`, `config/settings.toml:277`).

## 1. Why 07:30–09:30 was not read as "trend up" (live settings)

From the offline replay of the live code and settings. It matches the live journal: 189 of 189 changes this week, shown in the earlier reports. Conditions are numbered as in `analyser/states.py:249-274`, for an up trend: 1 new high; 2 a failed bounce on an earlier candle (a **red** candle with its low ≥ min(21 EMA, middle) − 1 pip, `:334-337`), cleared at each new high (`:497-500`); 3 high ≥ upper band − 1; 4–5 7/13/21 stacked up for ≥ 3 candles; 6 close above the 7, 13, 21 and 100 EMAs; 7 upper band slope ≥ 0.5 pips a candle. The last column is the breakout cancel test (close inside the bands).

| candle | state before → after | O / H / L / C | upper band | 1 new high | 2 failed bounce before | 3 high on upper band (≥ band − 1) | 4–5 EMAs stacked up ≥3 | 6 close above 7/13/21/100 | 7 upper band slope ≥ 0.5 | cancel: close inside bands (back count) | change |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 07:00 | consolidation none → consolidation none | 12907.1 / 12913.6 / 12907.1 / 12909.8 | 12913.5 | — | — | — | — | — | — | inside |  |
| 07:05 | consolidation none → emerging trend up | 12909.6 / 12916.6 / 12907.6 / 12915.2 | 12914.6 | — | — | — | — | — | — | OUTSIDE | broke out of the consolidation: close 12915.2 above the upper band 12914.6 |
| 07:10 | emerging trend up → emerging trend up | 12915.5 / 12923.7 / 12915.2 / 12920.7 | 12917.1 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:15 | emerging trend up → emerging trend up | 12920.4 / 12922.8 / 12919.6 / 12921.1 | 12919.2 | fail: high 12922.8 not above 12923.7 | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:20 | emerging trend up → emerging trend up | 12921.0 / 12924.6 / 12920.6 / 12924.2 | 12921.7 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:25 | emerging trend up → emerging trend up | 12924.3 / 12928.3 / 12924.3 / 12927.8 | 12924.7 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:30 | emerging trend up → emerging trend up | 12927.9 / 12933.6 / 12927.8 / 12933.4 | 12928.8 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:35 | emerging trend up → emerging trend up | 12933.3 / 12939.0 / 12932.9 / 12937.3 | 12933.2 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:40 | emerging trend up → emerging trend up | 12938.0 / 12946.9 / 12937.6 / 12944.0 | 12938.6 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:45 | emerging trend up → emerging trend up | 12944.1 / 12950.6 / 12943.3 / 12948.8 | 12944.1 | PASS | fail | PASS | PASS | PASS | PASS | OUTSIDE |  |
| 07:50 | emerging trend up → emerging trend up | 12948.6 / 12951.0 / 12939.7 / 12944.4 | 12947.6 | PASS | fail | PASS | PASS | PASS | PASS | inside |  |
| 07:55 | emerging trend up → consolidation none | 12943.6 / 12944.2 / 12939.3 / 12942.8 | 12950.4 | fail: high 12944.2 not above 12951.0 | fail | fail: high 12944.2 is 5.2 below 12949.4 | PASS | PASS | PASS | inside | the emerging up trend was cancelled: 2 closes in a row back inside the Bollinger bands after the breakout (last 12942.8) |
| 08:00 | consolidation none → consolidation none | 12942.9 / 12946.9 / 12939.6 / 12940.5 | 12952.1 | — | — | — | — | — | — | inside |  |
| 08:05 | consolidation none → consolidation none | 12940.4 / 12942.3 / 12936.5 / 12941.3 | 12953.8 | — | — | — | — | — | — | inside |  |
| 08:10 | consolidation none → consolidation none | 12941.4 / 12945.1 / 12940.4 / 12943.6 | 12955.6 | — | — | — | — | — | — | inside |  |
| 08:15 | consolidation none → consolidation none | 12944.1 / 12945.4 / 12940.3 / 12944.7 | 12957.1 | — | — | — | — | — | — | inside |  |
| 08:20 | consolidation none → consolidation none | 12944.9 / 12948.4 / 12944.6 / 12947.7 | 12958.7 | — | — | — | — | — | — | inside |  |
| 08:25 | consolidation none → consolidation none | 12947.4 / 12962.6 / 12946.8 / 12956.3 | 12961.6 | — | — | — | — | — | — | inside |  |
| 08:30 | consolidation none → consolidation none | 12956.0 / 12962.5 / 12954.6 / 12961.1 | 12964.8 | — | — | — | — | — | — | inside |  |
| 08:35 | consolidation none → consolidation none | 12961.0 / 12964.7 / 12959.0 / 12959.8 | 12966.4 | — | — | — | — | — | — | inside |  |
| 08:40 | consolidation none → consolidation none | 12959.6 / 12960.1 / 12954.7 / 12956.1 | 12966.5 | — | — | — | — | — | — | inside |  |
| 08:45 | consolidation none → consolidation none | 12956.0 / 12961.3 / 12954.2 / 12960.5 | 12967.4 | — | — | — | — | — | — | inside |  |
| 08:50 | consolidation none → consolidation none | 12960.3 / 12963.6 / 12960.1 / 12962.8 | 12968.8 | — | — | — | — | — | — | inside |  |
| 08:55 | consolidation none → consolidation none | 12963.1 / 12968.7 / 12961.8 / 12967.1 | 12970.3 | — | — | — | — | — | — | inside |  |
| 09:00 | consolidation none → consolidation none | 12966.9 / 12968.8 / 12963.2 / 12965.5 | 12971.1 | — | — | — | — | — | — | inside |  |
| 09:05 | consolidation none → consolidation none | 12965.3 / 12966.5 / 12962.1 / 12965.8 | 12971.8 | — | — | — | — | — | — | inside |  |
| 09:10 | consolidation none → consolidation none | 12965.7 / 12967.1 / 12959.6 / 12959.9 | 12971.7 | — | — | — | — | — | — | inside |  |
| 09:15 | consolidation none → consolidation none | 12960.2 / 12966.5 / 12959.8 / 12964.3 | 12972.4 | — | — | — | — | — | — | inside |  |
| 09:20 | consolidation none → consolidation none | 12964.2 / 12967.6 / 12962.8 / 12965.8 | 12973.6 | — | — | — | — | — | — | inside |  |
| 09:25 | consolidation none → consolidation none | 12965.7 / 12968.2 / 12964.5 / 12965.7 | 12974.8 | — | — | — | — | — | — | inside |  |
| 09:30 | consolidation none → consolidation none | 12965.6 / 12967.5 / 12955.5 / 12956.9 | 12974.7 | — | — | — | — | — | — | inside |  |

Two things stopped it:

- **07:10–07:50:** conditions 1 and 3–7 passed on each of the seven new-high candles. Condition 2 failed on every one: all the candles of the climb were green, and the only red candles (07:50, 07:55) came at the end. 07:50 was itself a new high, so it doesn't count (`:309-311`).
- **07:55, the cancel** (`analyser/states.py:546-549`, with `ANALYSER_TREND_HOLDS_TO_100EMA` off):

  ```
  546:        else:
  547:            back = f.lower is not None and f.lower < f.c < f.upper
  548:            how = "back inside the Bollinger bands after the breakout"
  549:            need = self.m.persistence_candles
  ```

  The 07:50 close (12944.4) and the 07:55 close (12942.8) were inside the bands, so the count reached 2 and it fell to "consolidation". After that, nothing could start a new up trend until 09:55. No close went above the upper band (for example 12967.1 against 12970.3 at 08:55), and every confirmed rejection from 07:55 to 09:50 (sell 08:40, buy 08:50, sell 09:10) was at non-strong levels (turning lows, session highs).

## 2. `ANALYSER_TREND_HOLDS_TO_100EMA`: what it does and today with it on

The code is `analyser/states.py:538-545` (the cancel) and `:574-577` (what is recorded when it starts):

```
538:        elif switch_on(self.s, "analyser_trend_holds_to_100ema"):
539:            # ANALYSER_TREND_HOLDS_TO_100EMA (owner, 25 November 2026): from a breakout, cancelled only by one close
540:            # back past the 5-minute 100 EMA (above it for a down trend, below it for an up trend), not by closes
541:            # back inside the Bollinger bands
542:            back = f.ema100 is not None and (f.c > f.ema100 if d == DOWN else f.c < f.ema100)
...
545:            need = 1
...
574:        elif switch_on(self.s, "analyser_trend_holds_to_100ema"):
575:            self.origin = ("breakout", None, None)
576:            ev.append(f"a breakout: cancelled only by a close back {'above' if d == DOWN else 'below'} the 100 EMA "
577:                      "(ANALYSER_TREND_HOLDS_TO_100EMA)")
```

It only changes the cancel of an emerging trend that **started from a breakout**. It never upgrades anything to "trend" by itself, and it has no effect on emerging trends that started at a level, or on "trend". It is registered in `config/switches.py:286` and is `ANALYSER_TREND_HOLDS_TO_100EMA=off` in `.env`.

The replay with it on (whole week replayed from the open; this changes earlier days too, 187 changes instead of 189):

```
code: /opt/autobot/analyser/states.py
switches on in memory: {'analyser_trend_holds_to_100ema': True}
at 07:00: consolidation none  since Fri 06:20
07:05 emerging trend up  | broke out of the consolidation: close 12915.2 above the upper band 12914.6
08:25 trend up slow grind | the rejection became a trend: a bounce failed under the 21 EMA and middle band, then a new high 12962.6 on the upper band 12961.6; EMAs 7/13/21 stacked up for 40 candles, close 12956.3 above them and the 100 EMA 12918.7; band sloping 1.9 pips/candle
08:40 possible reversal down  | rejection at a level (turning_low 12956.7, turning_low 12960.3, london_session_high 12962.6) confirmed after a up move of 49.5 pips: closed 12956.1 below the reversal low 12959; trigger at below 12954.7
08:45 emerging trend down  | the reversal triggered: price went below 12954.7 (during this candle)
08:55 consolidation none  | the emerging down trend was cancelled: 2 closes in a row back above the london_session_high 12962.6 it was rejected at (last 12967.1)
09:55 emerging trend up  | rejected at a level: closed 12962.9 above the reversal high 12956.5; trigger at above 12963.6
11:50 consolidation none  | the emerging up trend settled into consolidation: bands 14.4 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.3 pips/candle, no close outside the bands for 6 candles, average body 1.4 pips, green/red 1.0
12:45 emerging trend up  | rejected at a level: closed 12959.3 above the reversal high 12956; trigger at above 12960.1
13:35 emerging trend down  | rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9
changes this week: 187
```

**Does it hold "trend up" through the morning?** Only from 08:25 to 08:40. **From 09:30 to 13:30 it reads:** consolidation (from 08:55) → emerging trend up 09:55 → consolidation 11:50 → emerging trend up 12:45 → emerging trend down 13:35. That is the same as live.

## 3. Why "trend up" ended at 08:40, and why it became "consolidation" at 08:55 (switch on)

Per candle from the same replay. "before" is the machine's memory before the candle, and the events are the rejection watcher's, with the levels each setup pierced and which of them are "strong".

**07:55: the switch holds the trend.** The close was 12942.8, above the 100 EMA (12915.2):

```
--- 07:45  O 12944.1 H 12950.6 L 12943.3 C 12948.8 | upper 12944.13597411725775051233517 middle 12919.1 lower 12894.06402588274224948766483 | ema21 12922.59812516803060327344441 ema100 12914.05111659813237493710378
    before: emerging trend up; extreme 12946.9 start 12915.2 moved 31.7 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: bounce pierce sell setup 647 | high 12950.6 reached upper Bollinger band 12944.1, london_session_high 12946.9, round_number 12950, pivot 12951.1 (within 0.5 pips), turning_low 12951.5 (within 0.9 pips); outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['upper Bollinger band 12944.1', 'london_session_high 12946.9', 'round_number 12950', 'pivot 129
    event: range expired sell setup 656 | no red candle within 1 candle(s) of the pierce | pierced: ['upper Bollinger band 12938.6'] | strong: []
    event: range pierce sell setup 657 | high 12950.6 reached upper Bollinger band 12944.1; outside the watch windows; counts | pierced: ['upper Bollinger band 12944.1'] | strong: []
    after: emerging trend up
--- 07:50  O 12948.6 H 12951 L 12939.7 C 12944.4 | upper 12947.62806851697078828799304 middle 12920.985 lower 12894.34193148302921171200696 | ema21 12924.58011378911873024858583 ema100 12914.65208458628816949280470
    before: emerging trend up; extreme 12950.6 start 12915.2 moved 35.4 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: bounce reversal sell setup 647 | reversal candle O 12948.6 H 12951 L 12939.7 C 12944.4; size against the piercing candle: body 0.89x, high-low 1.55x | pierced: ['upper Bollinger band 12944.1', 'london_session_high 12946.9', 'round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: range reversal sell setup 657 | rejection candle O 12948.6 H 12951 L 12939.7 C 12944.4; size against the piercing candle: body 0.89x, high-low 1.55x | pierced: ['upper Bollinger band 12944.1'] | strong: []
    after: emerging trend up
--- 07:55  O 12943.6 H 12944.2 L 12939.3 C 12942.8 | upper 12950.44272734303421052737442 middle 12922.525 lower 12894.60727265696578947262558 | ema21 12926.23646708101702749871439 ema100 12915.20946904992602752265015
    before: emerging trend up; extreme 12951 start 12915.2 moved 35.8 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: range trigger sell setup 657 | price went below 12939.7 (during this candle) | pierced: ['upper Bollinger band 12944.1'] | strong: []
    after: emerging trend up
--- 08:00  O 12942.9 H 12946.9 L 12939.6 C 12940.5 | upper 12952.10070965678022375642205 middle 12924.27 lower 12896.43929034321977624357795 | ema21 12927.53315189183366136246763 ema100 12915.71027164299679925487490
    before: emerging trend up; extreme 12951 start 12915.2 moved 35.8 pips; origin ('breakout', None, None); back 0; candles since news 1
    after: emerging trend up
--- 08:05  O 12940.4 H 12942.3 L 12936.5 C 12941.3 | upper 12953.83630214599386034023309 middle 12925.805 lower 12897.77369785400613965976691 | ema21 12928.78468353803060123860694 ema100 12916.21699893719488243794668
    before: emerging trend up; extreme 12951 start 12915.2 moved 35.8 pips; origin ('breakout', None, None); back 0; candles since news 2
    event: bounce expired sell setup 647 | no close below the reversal low within 3 candle(s) of the reversal candle | pierced: ['upper Bollinger band 12944.1', 'london_session_high 12946.9', 'round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    after: emerging trend up
--- 08:10  O 12941.4 H 12945.1 L 12940.4 C 12943.6 | upper 12955.61732421646881643447141 middle 12927.44 lower 12899.26267578353118356552859 | ema21 12930.13153048911872839873358 ema100 12916.75923658200290456788833
    before: emerging trend up; extreme 12951 start 12915.2 moved 35.8 pips; origin ('breakout', None, None); back 0; candles since news 3
    after: emerging trend up
```

**08:25 to 09:00:**

```
--- 08:25  O 12947.4 H 12962.6 L 12946.8 C 12956.3 | upper 12961.55537051515136058315217 middle 12933.25 lower 12904.94462948484863941684783 | ema21 12935.05697256883450668575025 ema100 12918.67436515763921057954664
    before: emerging trend up; extreme 12951 start 12915.2 moved 35.8 pips; origin ('breakout', None, None); back 0; candles since news 6
    event: bounce pierce sell setup 658 | high 12962.6 reached upper Bollinger band 12961.6, round_number 12950, london_session_high 12951, pivot 12951.1, turning_low 12951.5, turning_low 12956.7, turning_low 12960.3; outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['upper Bollinger band 12961.6', 'round_number 12950', 'london_session_high 12951', 'pivot 1
    event: range pierce sell setup 659 | high 12962.6 reached upper Bollinger band 12961.6; outside the watch windows; counts | pierced: ['upper Bollinger band 12961.6'] | strong: []
    after: trend up slow grind  <== CHANGE: the rejection became a trend: a bounce failed under the 21 EMA and middle band, then a new high 12962.6 on the upper band 12961.6; EMAs 7/13/21 stacked up for 40 candles, close 12956.3 above them and the 100 EMA 12918.7; band sloping 1.9 pips/candle
--- 08:30  O 12956 H 12962.5 L 12954.6 C 12961.1 | upper 12964.84030661024306541362398 middle 12935.65 lower 12906.45969338975693458637602 | ema21 12937.42452051712227880522750 ema100 12919.51447673867605789480314
    before: trend up; extreme 12962.6 start 12915.2 moved 47.4 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: bounce pierce sell setup 658 | high 12962.5 reached turning_low 12956.7, turning_low 12960.3, london_session_high 12962.6 (within 0.1 pips); outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['turning_low 12956.7', 'turning_low 12960.3', 'london_session_high 12962.6'] | strong: []
    event: range expired sell setup 659 | no red candle within 1 candle(s) of the pierce | pierced: ['upper Bollinger band 12961.6'] | strong: []
    after: trend up slow grind
--- 08:35  O 12961 H 12964.7 L 12959 C 12959.8 | upper 12966.37800161616874556883078 middle 12938.225 lower 12910.07199838383125443116922 | ema21 12939.45865501556570800475227 ema100 12920.31220987256366070876743
    before: trend up; extreme 12962.6 start 12915.2 moved 47.4 pips; origin ('breakout', None, None); back 0; candles since news 1
    event: bounce reversal sell setup 658 | reversal candle O 12961 H 12964.7 L 12959 C 12959.8; size against the piercing candle: body 0.24x, high-low 0.72x | pierced: ['turning_low 12956.7', 'turning_low 12960.3', 'london_session_high 12962.6'] | strong: []
    event: bounce pierce buy setup 660 | low 12959 reached turning_low 12956.7 (within 2.3 pips), turning_low 12960.3; outside the watch windows; levels line up; counts | pierced: ['turning_low 12956.7', 'turning_low 12960.3'] | strong: []
    after: trend up slow grind
--- 08:40  O 12959.6 H 12960.1 L 12954.7 C 12956.1 | upper 12966.49113870334016768961362 middle 12940.54 lower 12914.58886129665983231038638 | ema21 12940.97150455960518909522934 ema100 12921.02087898399804366502946
    before: trend up; extreme 12964.7 start 12915.2 moved 49.5 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: bounce confirmation sell setup 658 | closed 12956.1 below the reversal low 12959; trigger at below 12954.7 | pierced: ['turning_low 12956.7', 'turning_low 12960.3', 'london_session_high 12962.6'] | strong: []
    event: bounce pierce buy setup 660 | low 12954.7 reached turning_low 12956.7; outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['turning_low 12956.7'] | strong: []
    after: possible reversal down   <== CHANGE: rejection at a level (turning_low 12956.7, turning_low 12960.3, london_session_high 12962.6) confirmed after a up move of 49.5 pips: closed 12956.1 below the reversal low 12959; trigger at below 12954.7
--- 08:45  O 12956 H 12961.3 L 12954.2 C 12960.5 | upper 12967.38543734354618841756183 middle 12942.805 lower 12918.22456265645381158243817 | ema21 12942.74682232691380826839031 ema100 12921.80264375659214181027640
    before: possible reversal down; extreme 12964.7 start 12915.2 moved 49.5 pips; origin ('breakout', None, None); back 0; candles since news 0
    event: bounce trigger sell setup 658 | price went below 12954.7 (during this candle) | pierced: ['turning_low 12956.7', 'turning_low 12960.3', 'london_session_high 12962.6'] | strong: []
    event: bounce reversal buy setup 660 | reversal candle O 12956 H 12961.3 L 12954.2 C 12960.5; size against the piercing candle: body 1.29x, high-low 1.31x | pierced: ['turning_low 12956.7'] | strong: []
    event: bounce pierce sell setup 661 | high 12961.3 reached turning_low 12956.7, turning_low 12960.3; outside the watch windows; levels line up; counts | pierced: ['turning_low 12956.7', 'turning_low 12960.3'] | strong: []
    after: emerging trend down   <== CHANGE: the reversal triggered: price went below 12954.7 (during this candle)
--- 08:50  O 12960.3 H 12963.6 L 12960.1 C 12962.8 | upper 12968.75759107331388303801995 middle 12944.91 lower 12921.06240892668611696198005 | ema21 12944.56983847901255297126392 ema100 12922.61447259309526771502340
    before: emerging trend down; extreme 12954.2 start 12960.5 moved 6.3 pips; origin ('level', 'london_session_high', Decimal('12962.6')); back 0; candles since news 0
    event: bounce confirmation buy setup 660 | closed 12962.8 above the reversal high 12961.3; trigger at above 12963.6 | pierced: ['turning_low 12956.7'] | strong: []
    event: bounce pierce sell setup 661 | high 12963.6 reached turning_low 12960.3, london_session_high 12964.7 (within 1.1 pips); outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['turning_low 12960.3', 'london_session_high 12964.7'] | strong: []
    after: emerging trend down
--- 08:55  O 12963.1 H 12968.7 L 12961.8 C 12967.1 | upper 12970.28907277166914260085359 middle 12947.21 lower 12924.13092722833085739914641 | ema21 12946.61803498092050270114902 ema100 12923.49537412590526241373581
    before: emerging trend down; extreme 12954.2 start 12960.5 moved 6.3 pips; origin ('level', 'london_session_high', Decimal('12962.6')); back 1; candles since news 1
    event: bounce trigger buy setup 660 | price went above 12963.6 (during this candle) | pierced: ['turning_low 12956.7'] | strong: []
    event: bounce pierce sell setup 661 | high 12968.7 reached london_session_high 12964.7, turning_low 12971.3 (within 2.6 pips); outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['london_session_high 12964.7', 'turning_low 12971.3'] | strong: []
    event: bounce pierce buy setup 662 | low 12961.8 reached turning_low 12960.3 (within 1.5 pips); outside the watch windows; levels line up; counts | pierced: ['turning_low 12960.3'] | strong: []
    after: consolidation none   <== CHANGE: the emerging down trend was cancelled: 2 closes in a row back above the london_session_high 12962.6 it was rejected at (last 12967.1)
--- 09:00  O 12966.9 H 12968.8 L 12963.2 C 12965.5 | upper 12971.10615892480286993341470 middle 12949.275 lower 12927.44384107519713006658530 | ema21 12948.33457725538227518286275 ema100 12924.32714889568931662336480
    before: consolidation none; extreme 12954.2 start 12960.5 moved 6.3 pips; origin ('level', 'london_session_high', Decimal('12962.6')); back 2; candles since news 0
    event: bounce reversal sell setup 661 | reversal candle O 12966.9 H 12968.8 L 12963.2 C 12965.5; size against the piercing candle: body 0.35x, high-low 0.81x | pierced: ['london_session_high 12964.7', 'turning_low 12971.3'] | strong: []
    event: bounce pierce buy setup 662 | low 12963.2 reached turning_low 12960.3 (within 2.9 pips); outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['turning_low 12960.3'] | strong: []
    after: consolidation none
```

### 08:40: "trend up" → "possible reversal down". `analyser/states.py:383-393`

```
383:            for e in bounce:
384:                if e.kind == CONFIRMATION and _move(e.direction) == _opposite(d) and not stay:
385:                    stp = setup_of(e.setup)
386:                    at = self._levels_of(stp)
387:                    if moved >= self.s.possible_reversal.min_trend_move_pips and at:
388:                        signs = self.reversal_signs(f, d, stp)
389:                        self.before = (st, d, self.now.trend_type)
390:                        self.reversal_setup = e.setup
391:                        return self._change(f, POSSIBLE_REVERSAL, _opposite(d), None,
```

The values at 08:40:
- `e.kind == CONFIRMATION`, sell: "closed 12956.1 below the reversal low 12959";
- `moved` = 49.5 pips (extreme 12964.7 − start 12915.2), against `min_trend_move_pips = 30`;
- `at` = `['turning_low 12956.7', 'turning_low 12960.3', 'london_session_high 12962.6']` (`_levels_of`, `:502-505`: every pierced level except the bands). None of them is strong (`strong: []`);
- `stay` is False because `TREND_ENDS_IN_CONSOLIDATION=off` in `.env` (`:376`).

### 08:45: "possible reversal down" → "emerging trend down". `analyser/states.py:350-353`

```
350:            for e in bounce:
351:                if e.setup == self.reversal_setup and e.kind == TRIGGER:
352:                    return self._start_emerging(f, _move(e.direction), f"the reversal triggered: {e.note}",
353:                                                setup_of(e.setup))
```

The trigger was "price went below 12954.7 (during this candle)". The low was 12954.2, 0.5 pips under, and the candle **closed at 12960.5, up 4.5 pips from its open**. The "old trend carried on" path (`:354-359`, a new high) comes after the trigger, so it was never reached. The new emerging trend's cancel level is the London session high 12962.6, because no strong level was pierced (`_rejected_level`, `:527-528`: "self.strong_levels(setup) or [the other pierced levels]").

### 08:55: "emerging trend down" → "consolidation". `analyser/states.py:534-537, 550-557`

```
534:        if kind == "level":
535:            back = f.c > level if d == DOWN else f.c < level
...
537:            need = self.m.persistence_candles
...
553:        state, why = self.base(f)
554:        return self._change(f, state, NONE, None,
555:                            f"the emerging {d} trend was cancelled: "
```

The closes were 12962.8 (08:50) and 12967.1 (08:55), both above 12962.6, so the count went to 2 and the trend was cancelled. `base()` (`:240-244`) returns "ranging" if the ranging reading passes, otherwise "consolidation". Neither reading passed (band width 47.7 and 46.2 pips at 08:50 and 08:55), so it was "consolidation, no direction any more: watch and wait". **No path goes back to the trend that the false reversal interrupted.** From consolidation, a new up trend needs a strong-level rejection or a close above the upper band. The first was the 09:55 rejection at round number 12950 / pivot 12951.1 / turning low 12951.5.

### With `TREND_ENDS_IN_CONSOLIDATION` also on (in memory)

```
code: /opt/autobot/analyser/states.py
switches on in memory: {'analyser_trend_holds_to_100ema': True, 'trend_ends_in_consolidation': True}
at 07:00: consolidation none  since Fri 06:20
07:05 emerging trend up  | broke out of the consolidation: close 12915.2 above the upper band 12914.6
08:25 trend up slow grind | the rejection became a trend: a bounce failed under the 21 EMA and middle band, then a new high 12962.6 on the upper band 12961.6; EMAs 7/13/21 stacked up for 40 candles, close 12956.3 above them and the 100 EMA 12918.7; band sloping 1.9 pips/candle
11:50 consolidation none  | the up trend ran out of steam: bands 14.4 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.3 pips/candle, no close outside the bands for 6 candles, average body 1.4 pips, green/red 1.0
12:45 emerging trend up  | rejected at a level: closed 12959.3 above the reversal high 12956; trigger at above 12960.1
13:35 emerging trend down  | rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9
changes this week: 167
```

The trend now ends at 11:50 by `:431-432` ("the {d} {st} ran out of steam: {consolidation reading}"): bands 14.4 pips wide and narrowing for 8 candles, a flat middle band, small bodies. The last new high was 12972.4 at 10:05.

## 4. 13:05: why "emerging trend down" did not show

Replay of the live settings, 13:00–13:35:

```
--- 13:00  O 12964.1 H 12964.4 L 12958.7 C 12960 | upper 12963.15446319203153131098598 middle 12958.125 lower 12953.09553680796846868901402 | ema21 12958.53668103342786584812651 ema100 12945.61753901496333015252902
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 0
    event: bounce reversal sell setup 684 | reversal candle O 12964.1 H 12964.4 L 12958.7 C 12960; size against the piercing candle: body 1.95x, high-low 1.24x | pierced: ['upper Bollinger band 12963.0', 'new_york_session_high 12963.1'] | strong: []
    event: bounce cancelled buy setup 685 | price went below the reversal candle's low 12960.7 | pierced: ['turning_low 12956.7'] | strong: []
    event: range reversal sell setup 687 | rejection candle O 12964.1 H 12964.4 L 12958.7 C 12960; size against the piercing candle: body 1.95x, high-low 1.24x | pierced: ['upper Bollinger band 12963.0'] | strong: []
    event: bounce pierce buy setup 688 | low 12958.7 reached turning_low 12956.7 (within 2.0 pips), turning_low 12960.3; in a reversal watch window; levels line up; counts | pierced: ['turning_low 12956.7', 'turning_low 12960.3'] | strong: []
    after: emerging trend up
--- 13:05  O 12959.7 H 12961.2 L 12955.6 C 12955.7 | upper 12963.17431769341693242715919 middle 12958.045 lower 12952.91568230658306757284081 | ema21 12958.27880093947987804375137 ema100 12945.81719170773633351584528
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 1
    event: bounce confirmation sell setup 684 | closed 12955.7 below the reversal low 12958.7; trigger at below 12955.6 | pierced: ['upper Bollinger band 12963.0', 'new_york_session_high 12963.1'] | strong: []
    event: range trigger sell setup 687 | price went below 12958.7 (during this candle) | pierced: ['upper Bollinger band 12963.0'] | strong: []
    event: bounce pierce buy setup 688 | low 12955.6 reached turning_low 12956.7; in a reversal watch window; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['turning_low 12956.7'] | strong: []
    after: emerging trend up
--- 13:10  O 12955.8 H 12956.5 L 12952.1 C 12952.5 | upper 12963.48508666599902263230303 middle 12957.86 lower 12952.23491333400097736769697 | ema21 12957.75345539952716185795579 ema100 12945.94952454520690116899686
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 2
    event: bounce trigger sell setup 684 | price went below 12955.6 (during this candle) | pierced: ['upper Bollinger band 12963.0', 'new_york_session_high 12963.1'] | strong: []
    event: bounce pierce buy setup 688 | low 12952.1 reached lower Bollinger band 12952.2, round_number 12950 (within 2.1 pips), pivot 12951.1 (within 1.0 pips), turning_low 12951.5 (within 0.6 pips), new_york_session_low 12952.2; in a reversal watch window; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['lower Bollinger band 12952.2', 'round_number 12950', 'pivot 12951.1', 'turni
    event: bounce pierce sell setup 689 | high 12956.5 reached turning_low 12956.7 (within 0.2 pips); in a reversal watch window; levels line up; counts | pierced: ['turning_low 12956.7'] | strong: []
    event: range pierce buy setup 690 | low 12952.1 reached lower Bollinger band 12952.2; in a reversal watch window; counts | pierced: ['lower Bollinger band 12952.2'] | strong: []
    after: emerging trend up
--- 13:15  O 12952.3 H 12953.3 L 12950.1 C 12952.1 | upper 12963.74103887343684920528574 middle 12957.58 lower 12951.41896112656315079471426 | ema21 12957.23950490866105623450526 ema100 12946.07131613837112094782861
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 3
    event: bounce pierce buy setup 688 | low 12950.1 reached lower Bollinger band 12951.4, round_number 12950 (within 0.1 pips), pivot 12951.1, turning_low 12951.5, new_york_session_low 12952.1; in a reversal watch window; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['lower Bollinger band 12951.4', 'round_number 12950', 'pivot 12951.1', 'turning_low 12951.5', 'new_york_session_l
    event: bounce reversal sell setup 689 | reversal candle O 12952.3 H 12953.3 L 12950.1 C 12952.1; size against the piercing candle: body 0.06x, high-low 0.73x | pierced: ['turning_low 12956.7'] | strong: []
    event: range expired buy setup 690 | no green candle within 1 candle(s) of the pierce | pierced: ['lower Bollinger band 12952.2'] | strong: []
    event: range pierce buy setup 691 | low 12950.1 reached lower Bollinger band 12951.4; in a reversal watch window; counts | pierced: ['lower Bollinger band 12951.4'] | strong: []
    after: emerging trend up
--- 13:20  O 12952.2 H 12953.7 L 12948.8 C 12949.5 | upper 12964.16574942865745481116083 middle 12957.11 lower 12950.05425057134254518883917 | ema21 12956.53591355332823294045933 ema100 12946.13921086830436607757458
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 4
    event: bounce pierce buy setup 688 | low 12948.8 reached lower Bollinger band 12950.1, round_number 12950, new_york_session_low 12950.1, pivot 12951.1, turning_low 12951.5; in a reversal watch window; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['lower Bollinger band 12950.1', 'round_number 12950', 'new_york_session_low 12950.1', 'pivot 12951.1', 'turning_low 12951.5'] | str
    event: bounce cancelled sell setup 689 | price went above the reversal candle's high 12953.3 | pierced: ['turning_low 12956.7'] | strong: []
    event: range expired buy setup 691 | no green candle within 1 candle(s) of the pierce | pierced: ['lower Bollinger band 12951.4'] | strong: []
    event: bounce pierce sell setup 692 | high 12953.7 reached turning_low 12956.7 (within 3.0 pips); in a reversal watch window; levels line up; counts | pierced: ['turning_low 12956.7'] | strong: []
    event: range pierce buy setup 693 | low 12948.8 reached lower Bollinger band 12950.1; in a reversal watch window; counts | pierced: ['lower Bollinger band 12950.1'] | strong: []
    after: emerging trend up
--- 13:25  O 12949.4 H 12953.1 L 12949.2 C 12952.3 | upper 12964.26980115298843412585460 middle 12956.915 lower 12949.56019884701156587414540 | ema21 12956.15083050302566630950848 ema100 12946.26120669269437863049390
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 1; candles since news 5
    event: bounce reversal buy setup 688 | reversal candle O 12949.4 H 12953.1 L 12949.2 C 12952.3; size against the piercing candle: body 1.07x, high-low 0.80x | pierced: ['lower Bollinger band 12950.1', 'round_number 12950', 'new_york_session_low 12950.1', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: bounce pierce sell setup 692 | high 12953.1 reached round_number 12950, pivot 12951.1, turning_low 12951.5; outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: range reversal buy setup 693 | rejection candle O 12949.4 H 12953.1 L 12949.2 C 12952.3; size against the piercing candle: body 1.07x, high-low 0.80x | pierced: ['lower Bollinger band 12950.1'] | strong: []
    after: emerging trend up
--- 13:30  O 12952.5 H 12953.2 L 12947.4 C 12948.3 | upper 12964.67035670144287071365823 middle 12956.435 lower 12948.19964329855712928634177 | ema21 12955.43711863911424209955316 ema100 12946.30157883739349984573164
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 0; candles since news 6
    event: bounce cancelled buy setup 688 | price went below the reversal candle's low 12949.2 | pierced: ['lower Bollinger band 12950.1', 'round_number 12950', 'new_york_session_low 12950.1', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: bounce reversal sell setup 692 | reversal candle O 12952.5 H 12953.2 L 12947.4 C 12948.3; size against the piercing candle: body 1.45x, high-low 1.49x | pierced: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: range cancelled buy setup 693 | price went below the rejection candle's low 12949.2 (this candle went both ways; from candles alone the order is unknown, so it is treated as cancelled) | pierced: ['lower Bollinger band 12950.1'] | strong: []
    event: bounce pierce buy setup 694 | low 12947.4 reached lower Bollinger band 12948.2, new_york_session_low 12948.8, round_number 12950, pivot 12951.1, turning_low 12951.5; outside the watch windows; levels line up; counts | pierced: ['lower Bollinger band 12948.2', 'new_york_session_low 12948.8', 'round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turn
    event: range pierce buy setup 695 | low 12947.4 reached lower Bollinger band 12948.2; outside the watch windows; counts | pierced: ['lower Bollinger band 12948.2'] | strong: []
    after: emerging trend up
--- 13:35  O 12947.7 H 12948.8 L 12943.9 C 12945.2 | upper 12965.48457093458022251179801 middle 12955.9 lower 12946.31542906541977748820199 | ema21 12954.50647149010385645413924 ema100 12946.27976539506887608641022
    before: emerging trend up; extreme 12965.3 start 12959.3 moved 6.0 pips; origin ('level', 'turning_low', Decimal('12951.5')); back 1; candles since news 7
    event: bounce confirmation sell setup 692 | closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9 | pierced: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5'] | strong: ['round_number 12950', 'pivot 12951.1', 'turning_low 12951.5']
    event: bounce pierce buy setup 694 | low 12943.9 reached lower Bollinger band 12946.3, new_york_session_low 12947.4; outside the watch windows; levels line up; counts (pierced again: the reversal count starts again) | pierced: ['lower Bollinger band 12946.3', 'new_york_session_low 12947.4'] | strong: []
    event: range expired buy setup 695 | no green candle within 1 candle(s) of the pierce | pierced: ['lower Bollinger band 12948.2'] | strong: []
    event: range pierce buy setup 696 | low 12943.9 reached lower Bollinger band 12946.3; outside the watch windows; counts | pierced: ['lower Bollinger band 12946.3'] | strong: []
    after: emerging trend down   <== CHANGE: rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9
```

- **13:05:** the sell confirmation "closed 12955.7 below the reversal low 12958.7" was at the upper band and the New York session high 12963.1, `strong: []`. Replacing an emerging trend needs a strong level (`:377-382` via `important_rejection`, `:339-345`). A possible reversal needs a 30-pip move, and the emerging trend up from 12:45 had moved 6.0 pips.
- **13:35:** the sell confirmation at round number 12950 / pivot 12951.1 / turning low 12951.5, which are strong, replaced it: "emerging trend down".

## 5. The pivot and the closes. Please check this against Johnny's chart

Sell-side 5-minute closes below the pivot 12951.1, 07:45–13:40, with the buy side and the mid for comparison (`data/candles/GBPUSD/5m/2026-12-11.csv`):

```
07:45 sell close 12948.8 (-2.3) | buy close 12950.3 | mid 12949.55
07:50 sell close 12944.4 (-6.7) | buy close 12945.9 | mid 12945.15
07:55 sell close 12942.8 (-8.3) | buy close 12944.3 | mid 12943.55
08:00 sell close 12940.5 (-10.6) | buy close 12942 | mid 12941.25
08:05 sell close 12941.3 (-9.8) | buy close 12942.8 | mid 12942.05
08:10 sell close 12943.6 (-7.5) | buy close 12945.1 | mid 12944.35
08:15 sell close 12944.7 (-6.4) | buy close 12946.2 | mid 12945.45
08:20 sell close 12947.7 (-3.4) | buy close 12949.2 | mid 12948.45
09:35 sell close 12950.2 (-0.9) | buy close 12951.7 | mid 12950.95
11:10 sell close 12950.6 (-0.5) | buy close 12952.1 | mid 12951.35
13:20 sell close 12949.5 (-1.6) | buy close 12951 | mid 12950.25
13:30 sell close 12948.3 (-2.8) | buy close 12949.8 | mid 12949.05
13:35 sell close 12945.2 (-5.9) | buy close 12946.7 | mid 12945.95
```

On the sell side, the first close above the pivot after the morning breakout was **08:25** (12956.3), and the closes stayed above it **except 09:35 (−0.9) and 11:10 (−0.5)**, until 13:20. On the buy side, neither 09:35 nor 11:10 closed below. A pivot-based end of "trend up" would therefore fire at 09:35 on the sell side, unless the rule says otherwise. Which price Johnny's chart shows, and whether a sub-pip dip counts, decides this. Both are Johnny's call (question B below).

## Ways to keep a real trend like this as "trend up". Suggestions only, nothing changed

1. **`TREND_ENDS_IN_CONSOLIDATION=on`** (exists). A trend never goes to "possible reversal". This removes the 08:40 false reversal; with `ANALYSER_TREND_HOLDS_TO_100EMA` also on, today reads "trend up" 08:25–11:50 (above). It still ends at 11:50 on the consolidation reading.
2. **Require a strong level for a possible reversal from a trend**, as already required to start or replace an emerging trend (`:344`). The 08:40 reversal was at turning lows and a session high only.
3. **Require the reversal trigger candle to close past the trigger**, not just touch it. At 08:45 it went 0.5 pips under and closed 4.5 pips up.
4. **When an emerging trend that came from a reversal is cancelled, go back to the old trend** (as `:354-363` already does while still in "possible reversal"), not to consolidation.
5. **Johnny's pivot as the trend's hold.** While in "trend up", the consolidation, ranging and fade readings would not end it while closes stay above the daily pivot. "Trend up" ends on a close below the pivot. This needs question B answered first, because of 09:35 and 11:10.
6. **Fix the failed-bounce test** so a one-way climb can prove itself (see `emerging_to_trend_proof_20261211.md`, options A–D). On the live settings, that is why 07:10–07:50 never became "trend".

None of these has been built or tested beyond the in-memory replays above, which are code checks on today, not performance tests.

## Questions for Johnny before the pivot rule is built

**A. Johnny's answer to question 3, as I read it.** In "trend up", the down move first shows as "emerging trend down" by the analyser's own signs (he points to the bounce off the upper band at 13:05 and the 3 red candles after it). Then a close on the other side of the pivot confirms "trend down". That is option (b): no direct flip from "trend up" to "trend down". Is that right?

Two consequences need his decision:
- At 13:05 the code didn't call "emerging trend down", because the upper band and the session high are not "strong" levels (section 4). Does he want that changed too, and how? The code has no "3 red candles" rule today.
- Should a close below the pivot while still in "trend up" (no emerging trend down yet) do anything? Under option (b) as written, nothing happens until an emerging trend down appears.

**B. Which price and how close.** The bot works on the sell (bid) side. On that side, 09:35 (−0.9) and 11:10 (−0.5) closed just below the pivot; on the buy side they did not. Should the pivot rule use the sell side as the rest of the analyser does, and should any dip below the pivot count?

**C. Which of suggestions 1–6, if any**, to keep the morning as "trend up". Without one of them, the pivot rule alone cannot fix the morning, because the bot is never in "trend up" to begin with.

Already confirmed: the flip opens nothing itself; the candle that starts an emerging trend never flips it, and the first close beyond the pivot on a later candle does; the buy mirror is included; the existing trend test is kept.
