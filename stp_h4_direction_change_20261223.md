# Why the planner's 4-hour direction went from NEUTRAL to BULLISH at 04:00 on 23 December 2026

Asked by the owner on 23 December 2026. **Read only:** no code, setting, `.env` or service was changed, and no replay
or backtest was run. Live code: `f9ad055`. All times UTC. All prices are the sell (chart) price.

## Answer

**One new piece of evidence: the 4-hour high of 12813.1, made on Tue 22 Dec in the 12:00 candle, became a confirmed
swing high at 04:00.** The rule needs three finished candles after a high before it counts. The third one, the
00:00-04:00 candle on 23 Dec, finished at 04:00.

| | 02:45 | 04:00 |
|---|---|---|
| Last two swing highs | 12817.7, then 12802.6 (lower) | 12802.6, then **12813.1** (higher) |
| Last two swing lows | 12711.6, then 12741.8 (higher) | 12711.6, then 12741.8 (higher, unchanged) |
| Direction | mixed = NEUTRAL | higher high and higher low = BULLISH |

Four facts about that change:

- **Price was falling when it happened.** The candle that completed the confirmation opened at 12795.3 and closed at
  12771.6. The BULLISH reading came from a high made about 12 hours earlier.
- **12813.1 was still below the 18 December high of 12817.7.** The rule compares only the last two swing highs. When
  12813.1 was added, 12817.7 dropped out of the comparison.
- **No 4-hour candle had closed above the 12802.6 swing high.** The highest 4-hour close after it was 12795.7. The rule
  for BULLISH does not ask for such a close.
- **The planner's other evidence did not support up.** At 04:00 it recorded price below a falling EMA100, a mixed EMA
  stack, and a warning that the daily structure was down. None of these can change the direction.

## 1. The direction and its recorded evidence

**02:45**, plan STP-GBPUSD-20261223-0245-242. `data/planner/GBPUSD/issued.jsonl`, line 239 (fields cut from the full record):

```
"id": "STP-GBPUSD-20261223-0245-242"
"created_utc": "2026-12-23T02:45:03Z"
"dominant_direction": "NEUTRAL"
"direction_evidence": ["4-hour structure: mixed: swing highs 12817.7 then 12802.6, swing lows 12711.6 then 12741.8", "4-hour EMA 7/13/21 stack: mixed", "4-hour close 12795.7 below the EMA100 12898.2", "4-hour EMA200: warming up (not used)", "4-hour EMA100 falling 14.9 pips over 6 candles"]
```

**04:00**, the re-check of the same plan. `data/planner/GBPUSD/recommendations.jsonl`, line 3202 (fields cut):

```
"time_utc": "2026-12-23T04:00:06Z", "event": "changed", "id": "STP-GBPUSD-20261223-0245-242", "why": "re-checked, still supported; changed: opportunity None to countertrend reversal", "direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL"
```

**Missing:** that re-check line does not store the direction evidence, and `issued.jsonl` is written only when a plan is
created. So plan 242's own 04:00 evidence is not in the history.

The same planning run, at the same second, created plan STP-GBPUSD-20261223-0400-243, and its evidence was stored.
`issued.jsonl`, line 240:

```
"id": "STP-GBPUSD-20261223-0400-243"
"created_utc": "2026-12-23T04:00:06Z"
"dominant_direction": "BULLISH"
"direction_evidence": ["4-hour structure: higher highs and higher lows: swing highs 12802.6 then 12813.1, swing lows 12711.6 then 12741.8", "4-hour EMA 7/13/21 stack: mixed", "4-hour close 12771.6 below the EMA100 12895.6", "4-hour EMA200: warming up (not used)", "4-hour EMA100 falling 14.3 pips over 6 candles", "warning: the daily structure (down) is against the 4-hour structure (up)"]
```

The daily structure is recorded identically in both lines (239 and 240), in `observations`:

```
"daily_structure": "lower highs and lower lows: swing highs 13134.7 then 13062.8, swing lows 13010.1 then 12917.3"
```

## 2. The 4-hour candles and swing points

### Swing points (recorded by the planner)

`known_utc` is when the swing became confirmed. The last six of the stored list, at each time.

**02:45**, `issued.jsonl` line 239, `structural_snapshot.swings.4h`:

```
{"kind": "high", "price": "12863.3", "timeframe": "4h", "candle_utc": "2026-12-15T16:00:00Z", "known_utc": "2026-12-16T08:00:00Z"}
{"kind": "low", "price": "12726.7", "timeframe": "4h", "candle_utc": "2026-12-16T16:00:00Z", "known_utc": "2026-12-17T08:00:00Z"}
{"kind": "low", "price": "12711.6", "timeframe": "4h", "candle_utc": "2026-12-17T12:00:00Z", "known_utc": "2026-12-18T04:00:00Z"}
{"kind": "high", "price": "12817.7", "timeframe": "4h", "candle_utc": "2026-12-18T04:00:00Z", "known_utc": "2026-12-18T20:00:00Z"}
{"kind": "high", "price": "12802.6", "timeframe": "4h", "candle_utc": "2026-12-21T12:00:00Z", "known_utc": "2026-12-22T04:00:00Z"}
{"kind": "low", "price": "12741.8", "timeframe": "4h", "candle_utc": "2026-12-22T04:00:00Z", "known_utc": "2026-12-22T20:00:00Z"}
```

**04:00**, `issued.jsonl` line 240, the same field. The last entry is the new one:

```
{"kind": "low", "price": "12726.7", "timeframe": "4h", "candle_utc": "2026-12-16T16:00:00Z", "known_utc": "2026-12-17T08:00:00Z"}
{"kind": "low", "price": "12711.6", "timeframe": "4h", "candle_utc": "2026-12-17T12:00:00Z", "known_utc": "2026-12-18T04:00:00Z"}
{"kind": "high", "price": "12817.7", "timeframe": "4h", "candle_utc": "2026-12-18T04:00:00Z", "known_utc": "2026-12-18T20:00:00Z"}
{"kind": "high", "price": "12802.6", "timeframe": "4h", "candle_utc": "2026-12-21T12:00:00Z", "known_utc": "2026-12-22T04:00:00Z"}
{"kind": "low", "price": "12741.8", "timeframe": "4h", "candle_utc": "2026-12-22T04:00:00Z", "known_utc": "2026-12-22T20:00:00Z"}
{"kind": "high", "price": "12813.1", "timeframe": "4h", "candle_utc": "2026-12-22T12:00:00Z", "known_utc": "2026-12-23T04:00:00Z"}
```

### Candles

**Missing:** the planner does not save the 4-hour candles it used. It builds them in memory from the stored hourly
candles (`planner/measure.py:67-84` and `:207`). I have not rebuilt them. Below are the bot's own **stored 4-hour candles**
for the same hours. Every swing price above from 17 December on matches the high or low of the stored candle with the
same start time.

Finished by 02:45, from 17 December, `data/candles/GBPUSD/4h/2026-12-17.csv`, `-18`, `-20`, `-21` and `-22`. The open,
high, low and close the planner uses are the four `sell_` columns:

```
start_utc,end_utc,buy_open,buy_high,buy_low,buy_close,sell_open,sell_high,sell_low,sell_close,parts,expected_parts
2026-12-17T00:00:00Z,2026-12-17T04:00:00Z,12759.3,12775.5,12754.8,12770.8,12757.8,12774,12753.3,12769.3,48,48
2026-12-17T04:00:00Z,2026-12-17T08:00:00Z,12770.7,12775.1,12763.1,12763.4,12769.2,12774.2,12761.6,12761.9,48,48
2026-12-17T08:00:00Z,2026-12-17T12:00:00Z,12763.2,12795.7,12757,12788.5,12761.7,12794.2,12755.5,12781.3,48,48
2026-12-17T12:00:00Z,2026-12-17T16:00:00Z,12792.6,12792.6,12715.1,12749.7,12776.6,12782.4,12711.6,12748.2,48,48
2026-12-17T16:00:00Z,2026-12-17T20:00:00Z,12749.9,12796.1,12747.3,12794.1,12748.4,12794.6,12745.8,12793.2,48,48
2026-12-17T20:00:00Z,2026-12-18T00:00:00Z,12794.2,12802.7,12776.7,12792,12793.3,12800.6,12759.8,12790.5,45,48
2026-12-18T00:00:00Z,2026-12-18T04:00:00Z,12793,12804.7,12783.8,12795.2,12791.5,12803.2,12782.3,12793.7,48,48
2026-12-18T04:00:00Z,2026-12-18T08:00:00Z,12795.4,12821.8,12781.8,12790.5,12793.9,12817.7,12780.3,12789,47,48
2026-12-18T08:00:00Z,2026-12-18T12:00:00Z,12790.4,12803.4,12775,12794.9,12788.9,12801.9,12773.5,12793.4,48,48
2026-12-18T12:00:00Z,2026-12-18T16:00:00Z,12794.8,12810.7,12765.3,12777.4,12793.3,12809.2,12763.9,12776.5,48,48
2026-12-18T16:00:00Z,2026-12-18T20:00:00Z,12777.9,12789.4,12766.9,12785.8,12776.4,12787.9,12765.6,12784.3,48,48
2026-12-18T20:00:00Z,2026-12-18T22:00:00Z,12785.7,12786,12765,12782.1,12784.9,12784.9,12760.2,12765.6,24,24
2026-12-20T20:00:00Z,2026-12-21T00:00:00Z,12788.1,12792,12770.8,12784.3,12767.1,12783.5,12757.8,12782.8,27,36
2026-12-21T00:00:00Z,2026-12-21T04:00:00Z,12784.2,12794.6,12775.9,12778.2,12782.7,12793.1,12774.4,12776.7,48,48
2026-12-21T04:00:00Z,2026-12-21T08:00:00Z,12777.2,12784.3,12761.7,12764.7,12775.7,12782.8,12760.2,12763.2,48,48
2026-12-21T08:00:00Z,2026-12-21T12:00:00Z,12765.3,12796,12758,12788,12763.8,12794.5,12756.5,12786.5,48,48
2026-12-21T12:00:00Z,2026-12-21T16:00:00Z,12788.1,12804.1,12771,12776.9,12786.6,12802.6,12769.5,12775.4,47,48
2026-12-21T16:00:00Z,2026-12-21T20:00:00Z,12777.2,12784.3,12767.3,12779,12775.7,12782.8,12765.8,12777.5,48,48
2026-12-21T20:00:00Z,2026-12-22T00:00:00Z,12780.5,12792.4,12765.6,12779.1,12779,12779.5,12748.7,12777.6,46,48
2026-12-22T00:00:00Z,2026-12-22T04:00:00Z,12779,12779,12751.1,12760.2,12777.5,12777.5,12749.6,12758.7,47,48
2026-12-22T04:00:00Z,2026-12-22T08:00:00Z,12760.1,12767.6,12743.3,12755.2,12758.6,12766.1,12741.8,12753.7,47,48
2026-12-22T08:00:00Z,2026-12-22T12:00:00Z,12755.4,12794.4,12755.2,12793.7,12753.9,12792.9,12753.7,12792.8,48,48
2026-12-22T12:00:00Z,2026-12-22T16:00:00Z,12797.1,12814.6,12783.2,12793.2,12796.2,12813.1,12781.7,12791.7,47,48
2026-12-22T16:00:00Z,2026-12-22T20:00:00Z,12793.1,12798.5,12779.2,12794.7,12791.6,12797,12777.7,12793.2,48,48
2026-12-22T20:00:00Z,2026-12-23T00:00:00Z,12794.6,12806.5,12789.7,12797.2,12793.1,12796.8,12772.8,12795.7,46,48
```

At 04:00: the same candles plus this one, `data/candles/GBPUSD/4h/2026-12-23.csv`:

```
start_utc,end_utc,buy_open,buy_high,buy_low,buy_close,sell_open,sell_high,sell_low,sell_close,parts,expected_parts
2026-12-23T00:00:00Z,2026-12-23T04:00:00Z,12796.8,12797.7,12772.8,12773.1,12795.3,12796.2,12771.3,12771.6,48,48
```

How the 12813.1 high (candle of 22 Dec 12:00) meets the swing rule on these candles:

| Test | Candles | Met |
|---|---|---|
| Higher than the highs of the 3 candles before | 12777.5, 12766.1, 12792.9 | yes |
| Not lower than the highs of the 3 candles after | 12797, 12796.8, **12796.2** | only once the third finished, at 04:00 |
| Price then at least 40 pips lower (12773.1 or below) within 6 candles | lows 12777.7, 12772.8, 12771.3 | yes, already by 00:00 |

At 02:45 only two candles had finished after the high, so it could not count yet.

## 3. Every change, Tue 15 Dec 00:00 to Wed 23 Dec 12:00

The direction was BEARISH at the start (first reading 15 Dec 00:00:09, `recommendations.jsonl` line 1970). It changed
**twice**. I checked every planner reading in the period.

| Time | Old | New | What changed in the swings |
|---|---|---|---|
| Tue 22 Dec 20:00:10 | BEARISH | NEUTRAL | swing low 12741.8 confirmed: a higher low against lower highs |
| Wed 23 Dec 04:00:06 | NEUTRAL | BULLISH | swing high 12813.1 confirmed: a higher high to go with the higher low |

### Change 1: BEARISH to NEUTRAL, 22 Dec 20:00:10

Last reading before and first reading after, `recommendations.jsonl` lines 3085 and 3087 (fields cut):

```
"time_utc": "2026-12-22T19:45:05Z", "event": "analysis", "id": null, "direction": "BEARISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "BUY"
"time_utc": "2026-12-22T20:00:10Z", "event": "analysis", "id": null, "direction": "NEUTRAL", "condition": "CONTINUATION", "opportunity": null, "trade": "SELL"
```

**Missing:** the evidence text at 20:00:10 was not stored, because no plan was created then. The nearest stored evidence:

Before, 22 Dec 14:30:04, `issued.jsonl` line 233:

```
"id": "STP-GBPUSD-20261222-1430-236"
"created_utc": "2026-12-22T14:30:04Z"
"dominant_direction": "BEARISH"
"direction_evidence": ["4-hour structure: lower highs and lower lows: swing highs 12817.7 then 12802.6, swing lows 12726.7 then 12711.6", "4-hour EMA 7/13/21 stack: 7 < 13 < 21 (down)", "4-hour close 12792.8 below the EMA100 12904.6", "4-hour EMA200: warming up (not used)", "4-hour EMA100 falling 16.8 pips over 6 candles"]
```

After, 22 Dec 23:15:04, `issued.jsonl` line 234:

```
"id": "STP-GBPUSD-20261222-2315-237"
"created_utc": "2026-12-22T23:15:04Z"
"dominant_direction": "NEUTRAL"
"direction_evidence": ["4-hour structure: mixed: swing highs 12817.7 then 12802.6, swing lows 12711.6 then 12741.8", "4-hour EMA 7/13/21 stack: mixed", "4-hour close 12793.2 below the EMA100 12900.2", "4-hour EMA200: warming up (not used)", "4-hour EMA100 falling 15.5 pips over 6 candles"]
```

Line 234 also stores when the new low was confirmed, which is the time of the change:

```
{"kind": "low", "price": "12741.8", "timeframe": "4h", "candle_utc": "2026-12-22T04:00:00Z", "known_utc": "2026-12-22T20:00:00Z"}
```

### Change 2: NEUTRAL to BULLISH, 23 Dec 04:00:06

Last reading before and first reading after, `recommendations.jsonl` lines 3196 and 3200 (fields cut):

```
"time_utc": "2026-12-23T03:45:03Z", "event": "analysis", "id": null, "direction": "NEUTRAL", "condition": "CORRECTION_ACTIVE", "opportunity": null, "trade": "BUY"
"time_utc": "2026-12-23T04:00:06Z", "event": "analysis", "id": null, "direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL"
```

The evidence is in section 1 (`issued.jsonl` line 240).

### A second record of both changes

`data/market_context/GBPUSD/context_changes.jsonl`, lines 1899 and 1939. This log stamps the start of the last 5-minute
candle:

```
{"time_utc": "2026-12-22T19:55:00Z", "layer": "4-hour", "kind": "layer change", "detail": "4-hour NEUTRAL, CONTINUATION", "provenance": "LIVE", "recorded_utc": "2026-12-22T20:00:07Z"}
{"time_utc": "2026-12-23T03:55:00Z", "layer": "4-hour", "kind": "layer change", "detail": "4-hour BULLISH, CORRECTION_ACTIVE; invalidation a 4-hour close at or below 12738.8 (beyond the last 4-hour swing low 12741.8)", "provenance": "LIVE", "recorded_utc": "2026-12-23T04:00:04Z"}
```

Outside your period: the direction then became TRANSITIONAL at 16:00:07 on 23 December (`recommendations.jsonl` line
3377), after the 12:00-16:00 candle closed at 12736, below the 12741.8 swing low.

## 4. The rule that turns NEUTRAL into BULLISH

1. **Find the swing highs and lows** on finished 4-hour candles (`levels/rules.py:124-157`, called from
   `planner/structure.py:87-104`). A swing high must be:
   - higher than the highs of the 3 candles before it;
   - not lower than the highs of the 3 candles after it;
   - followed, within 6 candles, by a low at least 40 pips below it.

   A swing low is the mirror image. The numbers are in `config/settings.toml:798-800`.
2. **Take only the last two swing highs and the last two swing lows** (`planner/structure.py:135-136`).
3. **If the later high is above the earlier one and the later low is above the earlier one, the structure is "up"**
   (`planner/structure.py:140` and `:147-149`). Any amount counts; there is no minimum difference and no close is needed.
4. **"Up" and not broken is BULLISH** (`planner/assess.py:159`).

```python
133: def structure(settings: Any, candles: Sequence[Candle], timeframe: str, found: list[Swing] | None = None) -> Structure:
134:     found = swings(settings, candles, timeframe) if found is None else found
135:     highs = [s for s in found if s.kind == "high"][-2:]
136:     lows = [s for s in found if s.kind == "low"][-2:]
137:     if len(highs) < 2 or len(lows) < 2:
138:         return Structure(timeframe, MIXED, highs, lows, None,
139:                          f"too few confirmed {timeframe} swings ({len(highs)} highs, {len(lows)} lows; 2 of each needed)")
140:     up_h, up_l = highs[1].price > highs[0].price, lows[1].price > lows[0].price
141:     dn_h, dn_l = highs[1].price < highs[0].price, lows[1].price < lows[0].price
142:     said = (f"swing highs {plain(highs[0].price)} then {plain(highs[1].price)}, "
143:             f"swing lows {plain(lows[0].price)} then {plain(lows[1].price)}")
144:     if dn_h and dn_l:
145:         b = broke(settings, candles, highs[1], UP)
146:         return Structure(timeframe, DOWN, highs, lows, (UP, b, highs[1]) if b else None, "lower highs and lower lows: " + said)
147:     if up_h and up_l:
148:         b = broke(settings, candles, lows[1], DOWN)
149:         return Structure(timeframe, UP, highs, lows, (DOWN, b, lows[1]) if b else None, "higher highs and higher lows: " + said)
150:     return Structure(timeframe, MIXED, highs, lows, None, "mixed: " + said)
```

```python
150: def direction(settings: Any, st: Structure) -> tuple[str, list[str]]:
151:     ev = [f"4-hour structure: {st.why}"]
152:     if st.sequence == MIXED:
153:         return NEUTRAL, ev
154:     if st.broken is not None:
155:         way, c, sw = st.broken
156:         ev.append(f"confirmed 4-hour close {plain(cl(c, side_of(settings)))} ({uk_short(c.start)}) "
157:                   f"{'above' if way == UP else 'below'} the last swing {sw.kind} {plain(sw.price)}: structure broken")
158:         return TRANSITIONAL, ev
159:     return (BEARISH if st.sequence == DOWN else BULLISH), ev
```

There is one other way to reach BULLISH from NEUTRAL (`planner/structure.py:153-188`). When an up structure is upset only
by a wick to a lower low, a 4-hour close at least 3 pips above the last swing high made before that wick restores it. That
was **not** the route on 23 December: the recorded evidence has no sweep wording.

## 5. The rules for NEUTRAL and TRANSITIONAL

**NEUTRAL** (`planner/assess.py:152-153`) means the structure is "mixed". That happens when:

- there are fewer than two confirmed swing highs or two swing lows (`planner/structure.py:137-139`);
- the highs and lows do not both point the same way, for example lower highs with higher lows
  (`planner/structure.py:150`). **This was the case from 22 Dec 20:00 to 23 Dec 04:00;**
- a trend was upset only by a wick beyond the last swing, and no 4-hour close has settled it yet
  (`planner/structure.py:178-182`).

**TRANSITIONAL** (`planner/assess.py:154-158`) means the last two highs and lows still make a trend, but one 4-hour candle
has closed at least 3 pips beyond the swing that protects it (`planner/structure.py:118-130`, `:145`, `:148`; numbers in
`config/settings.toml:813` and `:834`):

- in an up structure, a close at least 3 pips below the last swing low;
- in a down structure, a close at least 3 pips above the last swing high.

Once that close exists, the reading stays TRANSITIONAL until a new confirmed swing changes the last two highs or lows.

There is no rule for a sideways market as such. Price holding between about 12740 and 12800 is not tested; only the order
of the last two highs and lows is.

## 6. Do the weekly or daily readings have any say?

**In the 4-hour direction: no.** It is worked out from 4-hour candles alone (`planner/assess.py:426` and `:428`). The
planner's own description says so (`planner/assess.py:15`): "Daily and weekly are context (shown, never deciding)."

- **Daily:** the planner reads the daily structure. When it disagrees with the 4-hour, it only adds a warning line
  (`planner/assess.py:741-742`). That warning is in the 04:00 record.
- **Weekly:** the planner works out no weekly direction at all. It uses weekly candles for price levels, such as the
  weekly pivot and past weekly highs and lows.

**In the "countertrend reversal" label: the weekly has none; the daily has one narrow, indirect say.**

```python
480:         with_h4 = (dirn == BEARISH and bear) or (dirn == BULLISH and not bear)
481:         plan.relation_to_h4 = ("with" if with_h4 else "against") if dirn in (BEARISH, BULLISH) else f"none ({dirn})"
482:         plan.opportunity = (opportunity_of(cond) if with_h4 and cond in OPPORTUNITY_CLASSES
483:                             else "countertrend reversal" if dirn in (BEARISH, BULLISH) else None)
```

- **A plan against the 4-hour direction** is always "countertrend reversal". The daily is not consulted. This is why the
  sells got that label once the 4-hour read BULLISH.
- **A plan with the 4-hour direction** normally gets "corrective reversal" or "healthy-trend pullback", from the 4-hour
  condition. It becomes "countertrend reversal" only if the condition is REVERSAL_RISK or INDETERMINATE.
- **The daily's one route in** is REVERSAL_RISK (`planner/assess.py:237` and `:264-271`). With the 4-hour BULLISH, it needs a
  daily structure that was **up** and has been broken by a daily close below its last swing low. A daily structure already
  making lower highs and lower lows does not trigger it. So on 23 December the daily downtrend could not change the label.
- **When the 4-hour is NEUTRAL or TRANSITIONAL,** no label is given.

## Two points to add to the brief

- **BULLISH gave the buys their label, but a BULLISH reading is not needed for a buy plan.** The planner proposes both
  directions whatever the 4-hour says (`STP_BIDIRECTIONAL` is on). It created buy plans at 00:05, 00:15 and 02:00 on 23
  December while the direction was NEUTRAL (`issued.jsonl` lines 236-238). The 08:00:14 buy used plan
  STP-GBPUSD-20261223-0715-244, created at 07:15 under BULLISH. Whether that trade would also have happened under NEUTRAL
  is not in the records, and I have not tested it.
- **A plan keeps the direction it was created with in one field.** The re-check updates the label and the evidence but not
  the plan's stored `dominant_direction` (`planner/keeper.py:293-296`). A plan created under NEUTRAL can therefore show
  NEUTRAL beside newer evidence. The direction in the re-check lines of `recommendations.jsonl` is the current one.

## Questions for you

1. **Should a high count as a "higher high" when it is above only the previous swing high?** 12813.1 beat 12802.6 but not
   12817.7, and no 4-hour candle closed above 12802.6. The code accepts it. The approved rule that ignores wick-only moves
   covers only a wick that upsets an existing trend, not one that completes a new trend.
2. **What should the planner call a 4-hour chart going sideways, as you read it since 17 December?** No sideways rule is
   stated. How would you define it?
3. **Should the daily or weekly have a say in the 4-hour direction or in the "countertrend reversal" label?** The code
   follows the approved wording, "context (shown, never deciding)". Your reading of these charts suggests you may want
   something different.
4. **Do you want the evidence stored each time the direction changes?** Today it is stored only when a plan is created, which
   is why the 22 December 20:00 evidence is missing.
