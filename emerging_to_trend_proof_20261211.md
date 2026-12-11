# Why this afternoon's downtrend stayed "emerging trend": Fri 11 Dec 2026, GBPUSD

Follow-on to `emerging_trend_reading_20261211.md`. Investigate-only. Nothing was restarted, and no code, config or order was changed. No IG call was made. All times are UTC, which is UK time today. Prices are the sell (bid) side, which the analyser uses (`config/settings.toml:160`). Candle times are candle starts: "14:55" is the candle from 14:55 to 15:00.

## Answer

From 14:30 to 15:00 GBPUSD made a new low on every 5-minute candle, from 12939 down to 12919.0. From 14:40 it was on the lower Bollinger band, with the 7/13/21 EMAs stacked down, the close below all four EMAs the analyser uses (7, 13, 21 and 100), and the lower band sloping down well past the threshold. Seven of the eight conditions for "trend" passed on each of the last four candles (14:40–14:55).

**One condition blocked the upgrade every time: "a bounce failed on an EARLIER candle, after the last new low".** In code, a failed bounce means a **green** candle whose high stays at or under the 21 EMA / middle band (+1 pip) (`analyser/states.py:328-333`). The flag is cleared on every new low (`:497-500`). So the rule needs this sequence: new low → a green candle that doesn't make a new low → another new low that is also on the band. A clean, one-way slide made of red candles, each with a lower low, never has that green candle, so it can never prove itself. The two green pauses this afternoon (13:45 and 14:15) were each followed by a new low that missed the band, by 0.8 pips at 13:55 and 2.7 pips at 14:25, and the flag was then cleared.

So the analyser is not stuck. It is waiting for a pullback the market didn't give. It still read "emerging trend down" at 15:00 (`current.json`, live through 15:00).

Since 2 Nov, "emerging trend" has become "trend" **74 times**. This week (7–11 Dec) it happened only 6 times, against 11–17 times in each earlier week.

Johnny's chart also shows a 200 EMA. The analyser has no 200 EMA: it works out only the 7, 13, 21 and 100 (`analyser/features.py:99`).

## 1. The code that moves "emerging trend" to "trend"

The upgrade is checked only on a candle that makes a new extreme (`analyser/states.py:398-403`):

```
398:            if new_extreme:
399:                ok, why = self.proof(f, d, True, bounce_failed_before) if st == EMERGING else (False, "")
400:                self._after_extreme(f, d)
401:                if ok:
402:                    return self._change(f, TREND, d, STRONG_PUSH if self.push(f, d) else SLOW_GRIND,
403:                                        f"the rejection became a trend: {why}", [why])
```

The proof, `analyser/states.py:249-274`:

```
249:    def proof(self, f: Features, d: str, new_extreme: bool, bounce_failed_before: bool) -> tuple[bool, str]:
250:        """`bounce_failed_before`: a bounce failed on an earlier candle, after the last new extreme."""
251:        m = self.m
252:        beyond = (lambda a, b: a < b) if d == DOWN else (lambda a, b: a > b)
253:        band = f.lower if d == DOWN else f.upper
254:        band_slope = f.lower_slope if d == DOWN else f.upper_slope
255:        on_band = f.reached_lower if d == DOWN else f.reached_upper
256:        speed = band_slope is not None and (band_slope <= -self.flat if d == DOWN else band_slope >= self.flat)
257:        # ANALYSER_SLOW_TREND, ST-1 (owner, 9 December 2026): or persistence, each of the last ema100_flat_candles
258:        # candles closed beyond the 100 EMA on the trend's side
259:        held = (not speed and self._on("analyser_slow_trend") and f.ema100_side == d
260:                and f.ema100_side_for >= m.ema100_flat_candles)
261:        ok = (new_extreme and bounce_failed_before and on_band and f.stack == d
262:              and f.stacked_for >= m.ema_stacked_candles
263:              and None not in (f.ema7, f.ema13, f.ema21, f.ema100, band_slope)
264:              and all(beyond(f.c, e) for e in (f.ema7, f.ema13, f.ema21, f.ema100))
265:              and (speed or held))
```

Where `bounce_failed_before` and the "failed bounce" come from (`analyser/states.py:309-333`):

```
309:        # design 2.5: the bounce fails first, on an EARLIER candle, then a new extreme; a candle that is
310:        # both a failed bounce and the new extreme does not prove the trend (owner, 12 November 2026; Step 3,
311:        # restored 6 December 2026: the 19 November rebuild had dropped it)
312:        bounce_failed_before = self.failed_bounce
...
328:            # a counter-coloured candle that stays at or under the 21 EMA / middle band is a failed bounce
329:            cap = max(x for x in (f.ema21, f.middle) if x is not None) if (f.ema21 or f.middle) else None
330:            tol = Decimal(self.m.failed_bounce_within_pips) * self.ppp
331:            if cap is not None:
332:                if watched == DOWN and f.green and f.h <= cap + tol:
333:                    self.failed_bounce = True
```

…and the flag is cleared on every new extreme (`analyser/states.py:497-500`):

```python
    def _after_extreme(self, f: Features, d: str) -> None:
        self.extreme = f.l if d == DOWN else f.h
        self.failed_bounce = False
        self.last_news = self.n
```

"On the band" is `reached_lower = lo <= b.lower + near` (`analyser/features.py`, `near = near_band_pips`). The settings are `near_band_pips = 1`, `ema_stacked_candles = 3`, `failed_bounce_within_pips = 1`, and `flat_max_pips_per_candle = 0.5`, with the band slope measured over `flat_slope_candles = 6` (`config/settings.toml:506, 514, 517, 481, 482`). `ANALYSER_SLOW_TREND` is not in `.env`, so it is off and `held` is always False.

**Every condition, for a down trend, all on the same candle:**

1. **New low:** the candle's low is below the trend's extreme so far.
2. **Failed bounce before:** since the last new low, an earlier candle was green with its high ≤ max(21 EMA, middle band) + 1 pip.
3. **On the band:** the low is ≤ the lower band + 1 pip.
4. **Stacked down:** the 7/13/21 EMAs are in down order.
5. **Stacked long enough:** for at least 3 candles.
6. **Below all four EMAs:** the close is below the 7, 13, 21 and 100 EMAs.
7. **Band sloping:** the lower band falls at least 0.5 pips a candle over 6 candles (or, with `ANALYSER_SLOW_TREND` on, 12 closes below the 100 EMA).

Condition 0 is that the state must already be "emerging trend". Once the proof passes, `push()` (`:276-282`) only chooses the type of trend (strong push or slow grind). It never blocks the upgrade.

## 2. This afternoon, candle by candle from 13:30

The values come from an offline replay of the week (`StateTracker(record=False)`: it writes nothing and contacts nobody; run at nice 19 with a 1.5 GB memory cap and a 5-minute timeout). It reproduces the live journal exactly:

```
1356 candles; 189 changes; last 2026-12-11T14:55 emerging trend down
live changes this week: 189
```

The proof is evaluated for each candle as the live code would, using the failed-bounce flag from before the candle. "Short by" is the miss in pips.

| candle (UK) | state before → after | O / H / L / C | 1 new low (low vs extreme) | 2 failed bounce before | 3 on lower band (low vs band+1) | 4 EMAs stacked down | 5 stacked ≥3 | 6 close below 7/13/21/100 | 7 lower band slope ≤ −0.5 | proof |
|---|---|---|---|---|---|---|---|---|---|---|
| 13:30 | emerging trend up → emerging trend up | 12952.5 / 12953.2 / 12947.4 / 12948.3 | (not an emerging trend down before this candle) |||||||| |
| 13:35 | emerging trend up → emerging trend down | 12947.7 / 12948.8 / 12943.9 / 12945.2 | (not an emerging trend down before this candle) |||||||| |
| 13:40 | emerging trend down → emerging trend down | 12946.6 / 12947.8 / 12944.8 / 12946.1 | fail: low 12944.8 not below 12943.9 (by 0.9) | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | not checked (no new low) |
| 13:45 | emerging trend down → emerging trend down | 12946.0 / 12949.7 / 12944.4 / 12947.4 | fail: low 12944.4 not below 12943.9 (by 0.5) | fail: no failed bounce since the last new low | PASS | PASS | PASS | fail: close 12947.4 not below 100 12946.3 (+1.1) | PASS | not checked (no new low) |
| 13:50 | emerging trend down → emerging trend down | 12947.5 / 12948.6 / 12944.8 / 12946.1 | fail: low 12944.8 not below 12943.9 (by 0.9) | PASS | fail: low 12944.8 is 1.0 above 12943.8 | PASS | PASS | PASS | PASS | not checked (no new low) |
| 13:55 | emerging trend down → emerging trend down | 12946.2 / 12948.3 / 12943.6 / 12944.6 | PASS | PASS | fail: low 12943.6 is 0.8 above 12942.8 | PASS | PASS | PASS | PASS | fails |
| 14:00 | emerging trend down → emerging trend down | 12945.0 / 12945.2 / 12940.5 / 12941.1 | PASS | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | fails |
| 14:05 | emerging trend down → emerging trend down | 12941.2 / 12943.8 / 12939.9 / 12940.7 | PASS | fail: no failed bounce since the last new low | fail: low 12939.9 is 0.5 above 12939.4 | PASS | PASS | PASS | PASS | fails |
| 14:10 | emerging trend down → emerging trend down | 12940.8 / 12945.0 / 12939.1 / 12939.7 | PASS | fail: no failed bounce since the last new low | fail: low 12939.1 is 1.3 above 12937.8 | PASS | PASS | PASS | PASS | fails |
| 14:15 | emerging trend down → emerging trend down | 12939.6 / 12947.4 / 12939.6 / 12945.0 | fail: low 12939.6 not below 12939.1 (by 0.5) | fail: no failed bounce since the last new low | fail: low 12939.6 is 2.4 above 12937.2 | PASS | PASS | fail: close 12945.0 not below 7 12943.7 (+1.3) | PASS | not checked (no new low) |
| 14:20 | emerging trend down → emerging trend down | 12945.3 / 12946.3 / 12939.3 / 12940.3 | fail: low 12939.3 not below 12939.1 (by 0.2) | PASS | fail: low 12939.3 is 3.3 above 12936.0 | PASS | PASS | PASS | PASS | not checked (no new low) |
| 14:25 | emerging trend down → emerging trend down | 12940.4 / 12942.4 / 12938.0 / 12940.8 | PASS | PASS | fail: low 12938.0 is 2.7 above 12935.3 | PASS | PASS | PASS | PASS | fails |
| 14:30 | emerging trend down → emerging trend down | 12941.0 / 12943.7 / 12937.0 / 12938.7 | PASS | fail: no failed bounce since the last new low | fail: low 12937.0 is 2.1 above 12934.9 | PASS | PASS | PASS | PASS | fails |
| 14:35 | emerging trend down → emerging trend down | 12938.8 / 12940.0 / 12935.4 / 12936.3 | PASS | fail: no failed bounce since the last new low | fail: low 12935.4 is 0.4 above 12935.0 | PASS | PASS | PASS | PASS | fails |
| 14:40 | emerging trend down → emerging trend down | 12936.1 / 12937.4 / 12933.1 / 12933.2 | PASS | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | fails |
| 14:45 | emerging trend down → emerging trend down | 12933.3 / 12933.6 / 12926.7 / 12930.6 | PASS | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | fails |
| 14:50 | emerging trend down → emerging trend down | 12930.5 / 12931.4 / 12925.8 / 12925.9 | PASS | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | fails |
| 14:55 | emerging trend down → emerging trend down | 12925.1 / 12926.1 / 12919.0 / 12919.3 | PASS | fail: no failed bounce since the last new low | PASS | PASS | PASS | PASS | PASS | fails |

The live state at 15:03 (`data/analyser/GBPUSD/current.json`):

```
emerging trend down 2026-12-11T13:35:00Z 2026-12-11T15:00:00Z
rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9
started at 12945.2
rejected at the turning_low 12951.5: cancelled only by 2 closes in a row back above it
Fri 11 Dec 14:10 GMT level rejection with the trend: closed 12939.7 below the reversal low 12940.5; trigger at below 12939.1
Fri 11 Dec 14:30 GMT level rejection with the trend: closed 12938.7 below the reversal low 12939.3; trigger at below 12937
```

Candle colour and the failed-bounce flag from the same replay. The "cap" is max(21 EMA, middle band) + 1 pip:

```
13:35 red   high 12948.8 cap 12956.9 | failed-bounce flag after the candle: False | new low: False
13:40 red   high 12947.8 cap 12956.4 | failed-bounce flag after the candle: False | new low: False
13:45 green high 12949.7 cap 12955.8 | failed-bounce flag after the candle: True | new low: False
13:50 red   high 12948.6 cap 12955.2 | failed-bounce flag after the candle: True | new low: False
13:55 red   high 12948.3 cap 12954.3 | failed-bounce flag after the candle: False | new low: True
14:00 red   high 12945.2 cap 12953.4 | failed-bounce flag after the candle: False | new low: True
14:05 red   high 12943.8 cap 12952.7 | failed-bounce flag after the candle: False | new low: True
14:10 red   high 12945 cap 12951.9 | failed-bounce flag after the candle: False | new low: True
14:15 green high 12947.4 cap 12951.4 | failed-bounce flag after the candle: True | new low: False
14:20 red   high 12946.3 cap 12950.6 | failed-bounce flag after the candle: True | new low: False
14:25 green high 12942.4 cap 12949.7 | failed-bounce flag after the candle: False | new low: True
14:30 red   high 12943.7 cap 12948.5 | failed-bounce flag after the candle: False | new low: True
14:35 red   high 12940 cap 12947.1 | failed-bounce flag after the candle: False | new low: True
14:40 red   high 12937.4 cap 12945.8 | failed-bounce flag after the candle: False | new low: True
14:45 red   high 12933.6 cap 12944.5 | failed-bounce flag after the candle: False | new low: True
14:50 red   high 12931.4 cap 12943.2 | failed-bounce flag after the candle: False | new low: True
14:55 red   high 12926.1 cap 12941.6 | failed-bounce flag after the candle: False | new low: True
```

Reading the two tables together:

- **13:45** was green with its high (12949.7) under the cap (12955.8), so it was a failed bounce. The flag was set.
- **13:55** made a new low (12943.6), and everything passed except **on the band: the low was 0.8 pips above lower band + 1**. The flag was cleared.
- **14:00–14:10** made three new lows, all of them red. There was no failed bounce in between, so condition 2 failed. At 14:05 and 14:10 the band also missed (by 0.5 and 1.3).
- **14:15** was green under the cap, so the flag was set. **14:20** missed a new low by 0.2 pips.
- **14:25** made a new low, but **2.7 pips off the band**. It was also green, but a candle that is both the bounce and the new low doesn't count (`:309-311`). The flag was cleared.
- **14:30–14:55** made six new lows in a row, all red. From 14:40 conditions 1 and 3–7 all passed. **Only condition 2 failed**, because no green candle came between the new lows.
- **Condition 7 (band slope) passed on every candle** in the emerging trend down. Switching on `ANALYSER_SLOW_TREND`, which only adds an alternative to condition 7, would not have changed anything today.

What price did: from the 13:35 start (close 12945.2) to the 14:55 close (12919.3) is 25.9 pips. The lows went 12943.9 → 12943.6 → 12940.5 → 12939.9 → 12939.1 → 12938.0 → 12937.0 → 12935.4 → 12933.1 → 12926.7 → 12925.8 → 12919.0 (from the 5-minute candles in `data/candles/GBPUSD/5m/2026-12-11.csv`; the last three are quoted below).

```
2026-12-11T14:45:00Z,2026-12-11T14:50:00Z,12934.8,12935.1,12928.2,12932.1,12933.3,12933.6,12926.7,12930.6,1,1
2026-12-11T14:50:00Z,2026-12-11T14:55:00Z,12932,12932.9,12927.3,12927.4,12930.5,12931.4,12925.8,12925.9,1,1
2026-12-11T14:55:00Z,2026-12-11T15:00:00Z,12926.6,12927.6,12920.5,12920.8,12925.1,12926.1,12919,12919.3,1,1
```

## 3. Every "emerging trend" → "trend" since 2 Nov

From the live state-change journal (`data/analyser/GBPUSD/state_changes.jsonl`, 1,195 rows from 1 Nov 21:00 to now, no duplicate times). An upgrade is a row in "trend" straight after a row in "emerging trend". Every one of them carries the proof's reason, "the rejection became a trend: a bounce failed under the 21 EMA and middle band, then a new low/high … on the band …".

```
emerging->trend: 74 ; emerging trend starts: 592 ; rows 1195 2026-11-01T21:00:00Z
```

(592 counts every journal row in "emerging trend", including flips from up to down.) By week, with the week starting at Sunday's open:

```
ISO week 45: emerging spells started 67, upgraded to trend 17
ISO week 46: emerging spells started 81, upgraded to trend 14
ISO week 47: emerging spells started 65, upgraded to trend 11
ISO week 48: emerging spells started 62, upgraded to trend 15
ISO week 49: emerging spells started 58, upgraded to trend 11
ISO week 50: emerging spells started 62, upgraded to trend 6
```

Week 50 is 7–11 Dec, up to 15:00 today. The code comment at `:309-311` records that the "bounce first, on an EARLIER candle" rule was restored on 6 December after the 19 November rebuild had dropped it. The rules live on each date differed, so the weeks are not like for like.

| # | candle (UTC = UK) | direction | type | journal provenance |
|---|---|---|---|---|
| 1 | Mon 02 Nov 07:20 | up | slow grind | (no tag) |
| 2 | Mon 02 Nov 18:35 | down | slow grind | (no tag) |
| 3 | Tue 03 Nov 03:55 | up | slow grind | (no tag) |
| 4 | Tue 03 Nov 05:40 | up | slow grind | (no tag) |
| 5 | Tue 03 Nov 08:05 | up | slow grind | (no tag) |
| 6 | Tue 03 Nov 22:15 | down | slow grind | (no tag) |
| 7 | Wed 04 Nov 00:00 | up | strong push | (no tag) |
| 8 | Wed 04 Nov 07:40 | up | strong push | (no tag) |
| 9 | Wed 04 Nov 13:10 | up | slow grind | (no tag) |
| 10 | Wed 04 Nov 15:10 | down | slow grind | (no tag) |
| 11 | Thu 05 Nov 07:35 | down | strong push | (no tag) |
| 12 | Thu 05 Nov 10:00 | down | slow grind | (no tag) |
| 13 | Thu 05 Nov 17:20 | up | slow grind | (no tag) |
| 14 | Fri 06 Nov 01:35 | down | slow grind | (no tag) |
| 15 | Fri 06 Nov 03:10 | down | slow grind | (no tag) |
| 16 | Fri 06 Nov 07:05 | down | strong push | (no tag) |
| 17 | Fri 06 Nov 13:10 | down | slow grind | (no tag) |
| 18 | Mon 09 Nov 05:10 | up | slow grind | (no tag) |
| 19 | Mon 09 Nov 08:25 | up | strong push | (no tag) |
| 20 | Mon 09 Nov 15:30 | down | slow grind | (no tag) |
| 21 | Mon 09 Nov 19:40 | up | slow grind | (no tag) |
| 22 | Tue 10 Nov 07:40 | up | slow grind | (no tag) |
| 23 | Tue 10 Nov 13:10 | down | slow grind | (no tag) |
| 24 | Tue 10 Nov 22:15 | down | slow grind | (no tag) |
| 25 | Wed 11 Nov 06:10 | down | slow grind | (no tag) |
| 26 | Wed 11 Nov 13:30 | down | slow grind | (no tag) |
| 27 | Wed 11 Nov 17:20 | down | slow grind | (no tag) |
| 28 | Thu 12 Nov 02:30 | down | slow grind | (no tag) |
| 29 | Thu 12 Nov 07:50 | up | slow grind | (no tag) |
| 30 | Thu 12 Nov 12:35 | down | slow grind | (no tag) |
| 31 | Fri 13 Nov 17:25 | down | slow grind | (no tag) |
| 32 | Mon 16 Nov 05:30 | up | slow grind | (no tag) |
| 33 | Mon 16 Nov 09:00 | up | slow grind | (no tag) |
| 34 | Mon 16 Nov 14:50 | down | slow grind | (no tag) |
| 35 | Tue 17 Nov 03:30 | up | slow grind | (no tag) |
| 36 | Tue 17 Nov 16:10 | up | slow grind | (no tag) |
| 37 | Wed 18 Nov 03:10 | down | slow grind | (no tag) |
| 38 | Wed 18 Nov 08:35 | down | slow grind | (no tag) |
| 39 | Thu 19 Nov 07:30 | up | strong push | (no tag) |
| 40 | Thu 19 Nov 21:30 | down | strong push | LIVE_DECISION |
| 41 | Fri 20 Nov 06:30 | up | slow grind | LIVE_DECISION |
| 42 | Fri 20 Nov 13:10 | up | slow grind | LIVE_DECISION |
| 43 | Mon 23 Nov 00:45 | up | slow grind | LIVE_DECISION |
| 44 | Mon 23 Nov 09:55 | down | slow grind | LIVE_DECISION |
| 45 | Mon 23 Nov 14:50 | down | slow grind | LIVE_DECISION |
| 46 | Mon 23 Nov 16:00 | down | slow grind | LIVE_DECISION |
| 47 | Tue 24 Nov 01:35 | up | slow grind | LIVE_DECISION |
| 48 | Tue 24 Nov 05:35 | up | slow grind | LIVE_DECISION |
| 49 | Tue 24 Nov 08:40 | up | slow grind | LIVE_DECISION |
| 50 | Tue 24 Nov 17:50 | up | slow grind | LIVE_DECISION |
| 51 | Tue 24 Nov 22:15 | down | slow grind | LIVE_DECISION |
| 52 | Wed 25 Nov 03:10 | down | slow grind | LIVE_DECISION |
| 53 | Wed 25 Nov 09:40 | down | slow grind | LIVE_DECISION |
| 54 | Wed 25 Nov 16:30 | up | slow grind | LIVE_DECISION |
| 55 | Thu 26 Nov 11:25 | down | slow grind | LIVE_DECISION |
| 56 | Thu 26 Nov 14:05 | up | slow grind | LIVE_DECISION |
| 57 | Fri 27 Nov 13:30 | down | strong push | LIVE_DECISION |
| 58 | Mon 30 Nov 12:00 | down | strong push | LIVE_DECISION |
| 59 | Tue 01 Dec 02:05 | up | slow grind | LIVE_DECISION |
| 60 | Tue 01 Dec 08:05 | up | strong push | LIVE_DECISION |
| 61 | Tue 01 Dec 13:25 | down | strong push | LIVE_DECISION |
| 62 | Wed 02 Dec 07:20 | up | slow grind | LIVE_DECISION |
| 63 | Wed 02 Dec 11:30 | up | slow grind | LIVE_DECISION |
| 64 | Thu 03 Dec 03:30 | down | strong push | LIVE_DECISION |
| 65 | Thu 03 Dec 09:00 | down | slow grind | LIVE_DECISION |
| 66 | Thu 03 Dec 11:30 | up | slow grind | LIVE_DECISION |
| 67 | Fri 04 Dec 00:35 | down | slow grind | LIVE_DECISION |
| 68 | Fri 04 Dec 07:10 | down | slow grind | LIVE_DECISION |
| 69 | Mon 07 Dec 08:20 | up | strong push | LIVE_DECISION |
| 70 | Mon 07 Dec 12:50 | down | slow grind | LIVE_DECISION |
| 71 | Tue 08 Dec 12:15 | down | slow grind | LIVE_DECISION |
| 72 | Tue 08 Dec 22:30 | down | slow grind | LIVE_DECISION |
| 73 | Wed 09 Dec 12:55 | up | slow grind | LIVE_DECISION |
| 74 | Thu 10 Dec 14:00 | down | strong push | LIVE_DECISION |

## 4. Why it fails on a move like today's, and ways to fix it (no change made)

**Why.** The proof is a picture of one particular trend shape: push to a new low on the band → a small green pullback that fails under the 21 EMA → another new low on the band. All of that has to line up on the exact candle that makes the new low, with only 1 pip of tolerance to the band. Today's afternoon was a different, equally real shape: a steady slide of red candles, each with a lower high and a lower low. That shape fails condition 2 on every candle, however far it goes, because:

- a failed bounce must be a **green** candle; a red candle with a lower high is not counted;
- the flag is **cleared on every new low**, so a pullback early in the move doesn't carry forward;
- a green candle that is itself a new low doesn't count.

When a pullback did come (13:45, 14:15), the next new low missed the 1-pip band tolerance (by 0.8 and 2.7 pips) and the chance was lost. Separately, the proof is only looked at on new-low candles. Nothing else (the EMA stack, the slope, the distance travelled) can upgrade the state on its own.

**Ways to fix it, for Johnny to decide.** None has been made or tested. The what-ifs below are arithmetic on today's named candles from the table above, not a performance claim.

- **A. Count the failed bounce since the emerging trend started, not since the last new low.** Clear it only when the trend is replaced. Today: 13:45 was a failed bounce, and at 14:00 every other condition passed (new low 12940.5 on the band, stacked, below all four EMAs, slope passing). That would have read "trend" at 14:00.
- **B. Widen "on the band"** from 1 pip to, say, 2–3 pips. Today: at 13:55 only the band failed (by 0.8 pips) and a failed bounce had come before. That would have read "trend" at 13:55. A tolerance below 2.7 would not have rescued 14:25.
- **C. Accept a pause as the "bounce".** For a down trend, any candle that does not make a new low and stays under the 21 EMA / middle band, red or green, would count. Today this alone would **not** have changed the result: the pauses (13:40–13:50, 14:15–14:20) were already followed by new lows that missed the band (13:55, 14:25), and 14:00–14:10 and 14:30–14:55 had no pause between new lows. It helps in other cases (a red inside candle as the pullback), but only together with A or B.
- **D. A second way to prove a trend for a one-way slide, with no bounce needed.** For example, N new lows in a row (say 4–6) with the EMAs stacked, the close below all four EMAs, and the band sloping. Today, 13:55–14:10 were four new lows in a row, and 14:25–14:55 seven in a row, with conditions 4–7 passing on each. With N = 4 that would have read "trend" at 14:10. This is close to what Johnny described: lower highs and lower lows hugging the band with the EMAs stacked.
- **E. Distance as evidence.** Upgrade once the emerging trend has travelled a set number of pips (for example a fraction of the ADR) with the stack and slope holding. From the 13:35 start to the 14:55 close it was 25.9 pips.
- **F. Johnny's 200 EMA.** If the 200 EMA is part of how Johnny reads a trend, it would need adding to the analyser's features first. Today it isn't calculated at all.

**Not a fix for today:** `ANALYSER_SLOW_TREND` (ST-1) only offers another way to pass condition 7, which already passed on every candle.

Any of A–E would make "trend" come sooner and more often. In "trend", slow grind and Bollinger bounce 5m (against the trend) become allowed, and EMA pullback / breakout remain allowed in the trend's direction (`analyser/states.py:93-99`). That changes trading and is for Johnny to decide. It would then need the usual build, review and live-demo observation.

## Evidence scripts

Read-only scripts, kept in this session's scratch folder on the host: the replay with per-candle proof capture, the condition table, the bounce list and the upgrades list. They read `/opt/autobot/data` and the stored candles only, and wrote nothing under `/opt/autobot`.
