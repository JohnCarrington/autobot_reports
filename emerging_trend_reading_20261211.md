# "Emerging trend" all day? Fri 11 Dec 2026, GBPUSD

Follow-on to `no_trades_after_positions_alert_20261211.md`. Investigate-only. Nothing was restarted, and no code, config or order was changed. No IG call was made. All times are UTC, which is UK time today. Prices are the sell (bid) side, the side the analyser and the owner's IG chart use (`config/settings.toml:160 price = "sell"`).

## Answer

**No. GBPUSD has not been in an emerging trend all day, and the analyser is not stuck.** It changed state 20 times between 00:05 and 13:35. From 07:00 to 14:20 it read "emerging trend" for 260 minutes (59%) and "consolidation" for 180 minutes (41%), in four separate spells (07:05–07:55 up, 09:55–11:50 up, 12:45–13:35 up, then 13:35–now down). A fresh offline replay of the week from the stored candles gives exactly the same 189 state changes as the live journal. So every input is being recalculated each candle and nothing is left over from yesterday or the 10 Dec restart.

The problem is what "emerging trend" means in the code. It is not a measure of a trend. It starts whenever a rejection is confirmed at a "strong" level (a round number, pivot or S/R, `analyser/states.py:453-455`) or a close goes beyond a Bollinger band (`:456-462`). Today price kept turning around 12950 (round number 12950.0, daily pivot 12951.1, turning low 12951.5), so those starts kept firing. Once started, an emerging trend ends only when one of these happens:
- it is cancelled by 2 closes in a row beyond the exact level it started from;
- 24 candles (2 hours) pass with no new extreme and no with-trend rejection;
- the narrow-band consolidation reading holds for 2 candles;
- a rejection the other way, which only turns it into an emerging trend in the other direction.

The ranging reading never ends an emerging trend (`:415-421`). In today's 12949–12972 chop with ~20-pip bands, none of those exits fired quickly. 09:55–11:50 was a sideways market (high 12972.4, then closes between 12950.6 and 12962) labelled "emerging trend up" for almost two hours. In the other direction, the real rise from 07:00 to 09:00 (12907 → 12968.8) was cut short at 07:55: the breakout version is cancelled by "2 closes back inside the Bollinger bands", and in a steady trend price closes inside the bands most of the time. So the analyser called the trending part "consolidation" and the sideways part "emerging trend". The same pattern runs back to the start: since 2 Nov the analyser has spent 16–83% of each trading day (07:00–20:30) in emerging trend. Most of the long spells flip between up and down several times, which is what a range looks like to this machine.

The second reading Johnny saw, "regime RANGING", is a different one (Q2). It comes from the hourly structure and turned RANGING at 12:05. In that regime the Bollinger bounce 5m and the range trade are judged by the regime's edge rule instead of the 5-minute state (RT-1).

One point for perspective: a different 5-minute reading would not automatically have let these strategies trade. Slow grind is allowed only in "trend". Bollinger bounce 5m is allowed only in "trend" (against it) or "possible reversal". Range trade is allowed only in "ranging". "Consolidation" allows nothing (`analyser/states.py:93-99`). Today 15 refusals of these three strategies came from "consolidation" and 24 from "emerging trend".

## 1. Every analyser state change today (00:00 to now)

From `data/analyser/GBPUSD/state_changes.jsonl`. `time_utc` is the start of the 5-minute candle that caused the change, `rec` is when it was recorded, and all rows are `LIVE_DECISION`. The state at 00:00 was emerging trend up, from Thu 21:05.

```
12-10T21:05 | emerging trend down -> emerging trend up None | rejected at a level against the emerging down trend: closed 12904.3 above the reversal high 12904.1; trigger at above 12904.8 | rec 21:10:01 LIVE_DECISION
12-11T00:05 | emerging trend up -> consolidation none None | the emerging up trend settled into consolidation: bands 16.6 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.0 pips/candle, no close outside the bands for 6 candles, average body 2.3 pips, green/red 1.2 | rec 00:10:00 LIVE_DECISION
12-11T00:55 | consolidation none -> emerging trend up None | broke out of the consolidation: close 12916.0 above the upper band 12915.3 | rec 01:00:01 LIVE_DECISION
12-11T01:05 | emerging trend up -> consolidation none None | the emerging up trend was cancelled: 2 closes in a row back inside the Bollinger bands after the breakout (last 12912.6) | rec 01:10:00 LIVE_DECISION
12-11T02:15 | consolidation none -> ranging none None | bands 10.9 pips wide (close together: 6 to 18) and flat (upper 0.1, lower 0.2 pips/candle), both bands reached, EMAs weaving, 100 EMA moved 2.2 pips | rec 02:20:01 LIVE_DECISION
12-11T03:55 | ranging none -> consolidation none None | bands 9.0 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.5 pips/candle, no close outside the bands for 6 candles, average body 1.5 pips, green/red 1.0 | rec 04:00:01 LIVE_DECISION
12-11T04:05 | consolidation none -> emerging trend down None | broke out of the consolidation: close 12899.3 below the lower band 12900.1 | rec 04:10:00 LIVE_DECISION
12-11T04:20 | emerging trend down -> emerging trend up None | rejected at a level against the emerging down trend: closed 12902.3 above the reversal high 12900.9; trigger at above 12902.3 | rec 04:25:00 LIVE_DECISION
12-11T04:45 | emerging trend up -> consolidation none None | the emerging up trend settled into consolidation: bands 7.7 pips wide (narrow: <= 14, or narrowing for 6 candles: 1), middle band -0.3 pips/candle, no close outside the bands for 6 candles, average body 1.3 pips, green/red 1.4 | rec 04:50:00 LIVE_DECISION
12-11T05:00 | consolidation none -> emerging trend up None | rejected at a level: closed 12907.6 above the reversal high 12904.8; trigger at above 12907.7 | rec 05:05:01 LIVE_DECISION
12-11T05:35 | emerging trend up -> consolidation none None | the emerging up trend settled into consolidation: bands 12.6 pips wide (narrow: <= 14, or narrowing for 6 candles: 0), middle band 0.1 pips/candle, no close outside the bands for 6 candles, average body 1.4 pips, green/red 1.5 | rec 05:40:01 LIVE_DECISION
12-11T05:50 | consolidation none -> emerging trend up None | broke out of the consolidation: close 12911.0 above the upper band 12911.0 | rec 05:55:01 LIVE_DECISION
12-11T06:00 | emerging trend up -> consolidation none None | the emerging up trend was cancelled: 2 closes in a row back inside the Bollinger bands after the breakout (last 12906.7) | rec 06:05:01 LIVE_DECISION
12-11T06:15 | consolidation none -> emerging trend up None | broke out of the consolidation: close 12912.0 above the upper band 12911.8 | rec 06:20:01 LIVE_DECISION
12-11T06:25 | emerging trend up -> consolidation none None | the emerging up trend was cancelled: 2 closes in a row back inside the Bollinger bands after the breakout (last 12910.6) | rec 06:30:01 LIVE_DECISION
12-11T07:05 | consolidation none -> emerging trend up None | broke out of the consolidation: close 12915.2 above the upper band 12914.6 | rec 07:10:01 LIVE_DECISION
12-11T07:55 | emerging trend up -> consolidation none None | the emerging up trend was cancelled: 2 closes in a row back inside the Bollinger bands after the breakout (last 12942.8) | rec 08:00:02 LIVE_DECISION
12-11T09:55 | consolidation none -> emerging trend up None | rejected at a level: closed 12962.9 above the reversal high 12956.5; trigger at above 12963.6 | rec 10:00:01 LIVE_DECISION
12-11T11:50 | emerging trend up -> consolidation none None | the emerging up trend settled into consolidation: bands 14.4 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.3 pips/candle, no close outside the bands for 6 candles, average body 1.4 pips, green/red 1.0 | rec 11:55:01 LIVE_DECISION
12-11T12:45 | consolidation none -> emerging trend up None | rejected at a level: closed 12959.3 above the reversal high 12956; trigger at above 12960.1 | rec 12:50:00 LIVE_DECISION
12-11T13:35 | emerging trend up -> emerging trend down None | rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9 | rec 13:40:01 LIVE_DECISION
```

Current reading (`data/analyser/GBPUSD/current.json`, live through 14:20):

```
 "state": "emerging trend",
 "direction": "down",
 "since_utc": "2026-12-11T13:35:00Z",
 "evidence": [
  "rejected at a level against the emerging up trend: closed 12945.2 below the reversal low 12947.4; trigger at below 12943.9",
  "started at 12945.2",
  "rejected at the turning_low 12951.5: cancelled only by 2 closes in a row back above it",
  "Fri 11 Dec 14:10 GMT level rejection with the trend: closed 12939.7 below the reversal low 12940.5; trigger at below 12939.1"
 ],
```

Time in each state (computed from the journal up to 14:20):

```
00:00 -> 14:20 {'emerging trend': '370 min (43%)', 'consolidation': '390 min (45%)', 'ranging': '100 min (12%)'}
07:00 -> 14:20 {'consolidation': '180 min (41%)', 'emerging trend': '260 min (59%)'}
```

**When did "emerging trend" start, and has it ended?** It has not been one continuous reading. Today's spells from 07:00: 07:05–07:55 up (breakout, then cancelled), 09:55–11:50 up (rejection at round number 12950.0, ended by the consolidation reading), 12:45–13:35 up (rejection at turning low 12951.5), and 13:35 to now down (rejection the other way). The current spell started at 13:35 and had not ended at 14:20.

## 2. "Emerging trend" and "RANGING" are two different readings

- **"emerging trend"** is the analyser's 5-minute state (`analyser/states.py`), built from 5-minute Bollinger bands, EMAs and level rejections. The refusal text is `the analyser's state is emerging trend, which does not allow …` (`strategies/common.py:498`).
- **"regime RANGING"** is the Market Context regime (`analyser/regime.py`, Market Intelligence Phase 3). It is decided by the hourly structure and the journey, and "a 5-minute reading never changes it" (`analyser/regime.py:7`). The refusal text is `regime RANGING …: a buy needs the range's latest edge event at the bottom …` (`analyser/regime.py:375`).

Under RT-1 (`RANGE_REGIME_TIMING=on`, `REGIME_ADMISSION=on` in `.env`), the regime takes over from the 5-minute state for rejection strategies, but only while the regime is RANGING (`strategies/common.py:494-496`, `:529-538`):

```python
    elif range_regime_decides(settings, strategy, context):
        pass                                            # RT-1: in a confirmed range the regime's A-2 permits it instead
    elif state.state not in ok_in:
        reasons.append(f"the analyser's state is {state.state}, which does not allow {strategy}"
```

```python
    return (switch_on(settings, "range_regime_timing") and switch_on(settings, "regime_admission")
            and strategy in REJECTION_STRATEGIES and _regime_name(context) == RANGING_REGIME)
```

`REJECTION_STRATEGIES` includes range trade and Bollinger bounce 5m. Slow grind is a `CONTINUATION_STRATEGIES` member (`strategies/common.py:106-108`), so it stays gated by the 5-minute state. That is why slow grind was still refused by "emerging trend" at 13:55.

Today's regime changes (`data/market_context/GBPUSD/context_changes.jsonl`, layers `hourly` and `regime`):

```
12-11T00:55 | hourly | state change | developing reversal (down) -> ranging (none) | the developing reversal down stalled: no new low beyond 12897.8 for 24 candles; ...
12-11T00:55 | regime | regime change | REVERSAL RISK up -> RANGING | from REVERSAL RISK up: stall: ...
12-11T04:55 | hourly | state change | ranging (none) -> established down trend (down) | the hourly structure is no longer mixed: hourly lower highs and lower lows: swing highs 13044.6 then 12918.1, swing lows 13005.7 then 12897.8; protected by the swing high 12918.1
12-11T04:55 | regime | regime change | RANGING -> TREND down | ...
12-11T05:25 | regime | regime change | TREND down -> AT BARRIER down | ... arrived at its destination Major 12897.8-12901.8 (weekly S1 12899.5) (test 11) ...
12-11T05:30 | regime | regime change | AT BARRIER down -> REVERSAL RISK down | ... rejected at Major 12897.8-12901.8 (weekly S1 12899.5) (test 11) ...
   (AT BARRIER / REVERSAL RISK down alternate at 05:40, 05:45, 06:05, 06:10, 06:20, 06:25)
12-11T07:15 | hourly | state change | established down trend (down) -> developing reversal (up) | 2 closes above the down trend's protecting swing high 12918.1 (last 12921.1): a developing reversal up
12-11T12:05 | hourly | state change | developing reversal (up) -> ranging (none) | the developing reversal up stalled: no new high beyond 12972.4 for 24 candles; a range between its extreme and the broken level: 12918.1 - 12972.4
12-11T12:05 | regime | regime change | REVERSAL RISK down -> RANGING | from REVERSAL RISK down: stall: the developing reversal up stalled: ...
12-11T13:55 | hourly | range boundaries | 12918.1 - 12972.4 -> 12897.3 - 12972.4
```

(From 07:15 the hourly layer read "developing reversal up", which the regime maps to "REVERSAL RISK down", the direction at risk: `analyser/regime.py:65-66`.)

The regime was never "EMERGING" today. The "emerging trend" reading came only from the 5-minute analyser.

**Side by side, 07:00 to 14:20:**

| UTC | 5-minute analyser state | hourly layer | regime | what refused Bollinger bounce 5m / range trade |
|---|---|---|---|---|
| 07:00–07:05 | consolidation | established down trend | REVERSAL RISK down | 5-minute state |
| 07:05–07:55 | **emerging trend up** (breakout) | → developing reversal up at 07:15 | REVERSAL RISK down | 5-minute state |
| 07:55–09:55 | consolidation | developing reversal up | REVERSAL RISK down | 5-minute state ("consolidation") |
| 09:55–11:50 | **emerging trend up** (rejection at 12950.0) | developing reversal up | REVERSAL RISK down | 5-minute state ("emerging trend") |
| 11:50–12:05 | consolidation | developing reversal up | REVERSAL RISK down | 5-minute state |
| 12:05–12:45 | consolidation | **ranging** 12918.1–12972.4 | **RANGING** | regime edge rule (RT-1), first such idea 12:15 |
| 12:45–13:35 | **emerging trend up** (rejection at 12951.5) | ranging | RANGING | regime edge rule; slow grind: 5-minute state |
| 13:35–now | **emerging trend down** (rejection the other way) | ranging (12897.3–12972.4 from 13:55) | RANGING | regime edge rule; slow grind: 5-minute state |

Today's refusals since 07:00, counted from `data/records/GBPUSD/decisions.jsonl` (`kind: idea`):

```
19 ('Bollinger bounce 5m', 'regime RANGING edge rule')
11 ('Bollinger bounce 5m', 'state: consolidation')
20 ('Bollinger bounce 5m', 'state: emerging trend')
3 ('range trade', 'regime RANGING edge rule')
1 ('range trade', 'state: consolidation')
2 ('range trade', 'state: emerging trend')
3 ('slow grind', 'state: consolidation')
2 ('slow grind', 'state: emerging trend')
```

## 3. The code that decides "emerging trend"

All in `analyser/states.py` (`StateMachine.step`, one 5-minute candle at a time, on the sell price). Settings are from `config/settings.toml`. Analyser switches in `.env`: `TREND_ENDS_IN_CONSOLIDATION=off`, `ANALYSER_TREND_HOLDS_TO_100EMA=off`, `ANALYSER_CONSOLIDATION_FIRST=off`, `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT=off`, and `ANALYSER_SLOW_TREND` is absent, so off.

### Inputs

- **Features** (`analyser/features.py:30-71`), recomputed for every candle from the stored 5-minute candles:
  - Bollinger upper, middle and lower band, and width;
  - `narrowing_for`, `mid_slope`, `upper_slope`, `lower_slope`;
  - `no_close_outside` (no close beyond a band for 6 candles), `avg_body`, `colour_ratio`;
  - EMA 7/13/21/100, `weave`, `ema100_move`, `both_bands_recently`.
- **Rejection events** from the shared rejection watcher (`rejection/watch.py`): pierce, confirmation, trigger, cancelled, expired, each against the levels built for that candle.
- **Machine memory, by design:**
  - `extreme`: the trend's furthest price since it started;
  - `start_price`;
  - `origin`: the level it was rejected at, or "breakout";
  - `last_news`: the candle of the last new extreme or with-trend rejection;
  - `back_count` (cancel counter);
  - `_pending` / `_pending_count` (persistence counter).
- **Settings:** `persistence_candles = 2` (`:509`), `evidence_fades_after_candles = 24` (`:512`), `narrow_band_max_pips = 14`, `narrowing_candles = 6`, `flat_max_pips_per_candle = 0.5`, `consolidation_quiet_candles = 6`, `consolidation_max_body_pips = 3`, `consolidation_colour_max_ratio = 2`, `ranging_min_band_pips = 6`, `ranging_max_band_pips = 18`, `ranging_band_flat_max_pips_per_candle = 0.2`, `min_trend_move_pips = 30` (`:277`), and `strong_level_types = ["pivot", "R1", "R2", "R3", "S1", "S2", "S3", "round_number", "previous_day_high", "previous_day_low"]` (`:540`).

### Entering it (from consolidation or ranging), `analyser/states.py:453-462`

```python
        if not (st == CONSOLIDATION and self._on("analyser_consolidation_ends_on_breakout")):
            for e, stp in important_rejection(CONFIRMATION):
                return self._start_emerging(f, _move(e.direction), f"rejected at a level: {e.note}", stp)
        if st == CONSOLIDATION and f.upper is not None:
            if f.c > f.upper:
                return self._start_emerging(f, UP, f"broke out of the consolidation: close {self._p(f.c)} above the "
                                                   f"upper band {self._p(f.upper)}", None)
            if f.c < f.lower:
                return self._start_emerging(f, DOWN, f"broke out of the consolidation: close {self._p(f.c)} below "
                                                     f"the lower band {self._p(f.lower)}", None)
```

From ranging, a breakout needs 2 closes beyond the same band (`:463-472`). `important_rejection` lets through only confirmations at a "strong" level, or a turning level lined up with one (`strong_levels`, `:507-521`). **Neither way in needs any distance travelled.** One confirmed bounce off 12950, or one close a hair beyond a band, is enough.

### Leaving it, `analyser/states.py:377-421`

```python
            if st == EMERGING:
                for e, stp in important_rejection(CONFIRMATION):
                    if _move(e.direction) == _opposite(d):
                        return self._start_emerging(f, _move(e.direction),
                                                    f"rejected at a level against the emerging {d} trend: {e.note}",
                                                    stp)
            for e in bounce:
                if e.kind == CONFIRMATION and _move(e.direction) == _opposite(d) and not stay:
                    ...
                    if moved >= self.s.possible_reversal.min_trend_move_pips and at:
                        ... return self._change(f, POSSIBLE_REVERSAL, ...)
            for e, stp in important_rejection(CONFIRMATION):
                if _move(e.direction) == d:
                    self.last_news = self.n
                    self.now.evidence.append(f"{uk_short(f.candle.start)} level rejection with the trend: {e.note}")
            if new_extreme:
                ok, why = self.proof(f, d, True, bounce_failed_before) if st == EMERGING else (False, "")
                self._after_extreme(f, d)
                if ok:
                    return self._change(f, TREND, d, ...)
            if st == EMERGING and self.origin is not None:
                ch = self._cancel_check(f, d)
                if ch is not None:
                    return ch
            if self.n - self.last_news >= self.m.evidence_fades_after_candles:
                state, why = self.base(f)
                ...
                return self._change(f, state, NONE, None, f"the {st} faded: no new ... for "
                                    f"{self.m.evidence_fades_after_candles} candles; {why}", [why])
            if st == EMERGING:
                # besides its cancel rule, the proof, a replacing rejection or fading, an emerging trend
                # ends only in consolidation (owner's rule, 7 November 2026), held for persistence_candles
                c_ok, c_why = self.consolidation(f)
                c_ok = c_ok and not self._pullback_holds(f, d, "consolidation")
                return self._persist(f, (CONSOLIDATION, NONE, f"the emerging {d} trend settled into "
                                                              f"consolidation: {c_why}") if c_ok else None)
```

In plain terms, an emerging trend ends only when one of these happens:

1. **A strong-level rejection the other way** (`:377-382`). It becomes an emerging trend the other way. The state name does not change.
2. **A possible reversal**, after a move of at least 30 pips (`:383-393`).
3. **The trend proof**, which turns it into a trend (`:398-403`).
4. **The cancel rule** (`_cancel_check`, `:532-557`). If it started at a level, it needs **2 closes in a row beyond that exact level**. If it started from a breakout (with `ANALYSER_TREND_HOLDS_TO_100EMA` off), it needs **2 closes in a row back inside the Bollinger bands**:

   ```python
           if kind == "level":
               back = f.c > level if d == DOWN else f.c < level
               ...
               need = self.m.persistence_candles
           elif switch_on(self.s, "analyser_trend_holds_to_100ema"):
               ...
           else:
               back = f.lower is not None and f.lower < f.c < f.upper
               how = "back inside the Bollinger bands after the breakout"
               need = self.m.persistence_candles
   ```

5. **Fading**: 24 candles (2 hours) with no new extreme and no with-trend strong-level rejection (`:408-414`). The clock is reset by `_after_extreme` (`:497-500`, `self.last_news = self.n`) and by every with-trend rejection (`:394-397`).
6. **The consolidation reading** for 2 candles in a row (`:415-421`, `consolidation()` at `:201-212`). This needs bands ≤ 14 pips wide (or narrowing for 6 candles), a middle band slope under 0.5 pips a candle, no close outside the bands for 6 candles, an average body ≤ 3 pips, and green/red ≤ 2.

**The ranging reading (`:214-230`) is not an exit from an emerging trend.** It is checked only for a "trend" (`:422-442`) and for consolidation and ranging (`:472-479`). The emerging-trend branch returns at `:420` before reaching them.

## 4. The inputs, hour by hour today: are they live?

**Are they updating?** Yes. The replay below was run offline (`StateTracker(record=False)`, which writes nothing and contacts nobody), at nice 19 with a 1.5 GB memory cap and a 5-minute timeout. It ran from the week's open on the stored candles up to 14:25 and reproduced the live journal exactly:

```
1348 candles; 189 changes; week open 2026-12-06 21:00:00+00:00
live 189 replay 189
in live not replay: []
in replay not live: []
```

So the live analyser's state is exactly what a fresh run gives today. No value carried over from yesterday or from the 10 Dec 10:29 restart differs from a clean recomputation. The machine starts fresh at each weekly open (`analyser/market_state.py:119-128`). The candles behind it are complete:

```
5m candles today: 172 ; parts != expected: 0
gaps: []
```

The live journal shows a "Stored 5m" and a "Levels updated" line every 5 minutes (see the first report, Q4).

Values at the last candle of each hour (sell price; "-" means not in an emerging trend). The last two columns show how many of that hour's candles passed the consolidation and ranging readings:

| hour (last candle) | state after it | close | upper | lower | width | narrowing | mid slope | no close outside 6 | avg body | g/r | upper slope | lower slope | both bands | weave | 100EMA move | 100 EMA | trend extreme | start price | candles since news (fade at 24) | cancel count | origin | consolidation reading passed | ranging reading passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 00:55 | emerging trend up | 12916.0 | 12915.3 | 12905.8 | 9.5 | 0 | 0.3 | False | 2.0 | 6.6 | -0.1 | 0.7 | True | True | 3.3 | 12923.4 | 12916.4 | 12916.0 | 0 | 0 | breakout | 6/12 | 0/12 |
| 01:55 | consolidation none | 12916.2 | 12918.0 | 12905.6 | 12.3 | 0 | 0.2 | True | 2.0 | 1.8 | 0.3 | 0.1 | False | True | 2.3 | 12921.1 | - | - | - | - | - | 3/12 | 0/12 |
| 02:55 | ranging none | 12903.7 | 12917.6 | 12902.9 | 14.7 | 0 | -0.3 | False | 1.7 | 4.3 | -0.0 | -0.6 | True | True | 2.8 | 12918.4 | - | - | - | - | - | 2/12 | 5/12 |
| 03:55 | consolidation none | 12902.2 | 12909.6 | 12900.6 | 9.0 | 8 | -0.5 | True | 1.5 | 1.0 | -1.0 | 0.1 | False | False | 3.1 | 12915.3 | - | - | - | - | - | 2/12 | 0/12 |
| 04:55 | consolidation none | 12904.6 | 12905.7 | 12898.1 | 7.6 | 0 | -0.2 | True | 1.2 | 2.7 | -0.3 | -0.1 | True | True | 3.1 | 12912.2 | - | - | - | - | - | 4/12 | 0/12 |
| 05:55 | emerging trend up | 12908.3 | 12911.2 | 12898.4 | 12.9 | 1 | 0.3 | False | 1.6 | 1.2 | 0.4 | 0.3 | True | True | 1.1 | 12911.1 | 12911.0 | 12911.0 | 1 | 1 | breakout | 4/12 | 3/12 |
| 06:55 | consolidation none | 12908.3 | 12913.5 | 12903.3 | 10.1 | 1 | 0.2 | True | 1.6 | 1.6 | 0.4 | 0.1 | False | False | 0.4 | 12910.8 | - | - | - | - | - | 2/12 | 0/12 |
| 07:55 | consolidation none | 12942.8 | 12950.4 | 12894.6 | 55.8 | 0 | 1.7 | False | 4.2 | 4.0 | 4.3 | -0.9 | False | False | 4.4 | 12915.2 | - | - | - | - | - | 1/12 | 0/12 |
| 08:55 | consolidation none | 12967.1 | 12970.3 | 12924.1 | 46.2 | 5 | 2.3 | True | 3.5 | 3.4 | 1.5 | 3.2 | False | False | 8.3 | 12923.5 | - | - | - | - | - | 0/12 | 0/12 |
| 09:55 | emerging trend up | 12962.9 | 12970.3 | 12949.2 | 21.1 | 6 | 0.7 | True | 4.7 | 1.2 | -0.7 | 2.1 | False | True | 7.8 | 12931.3 | 12963.6 | 12962.9 | 0 | 0 | round_number 12950.0 | 0/12 | 0/12 |
| 10:55 | emerging trend up | 12956.1 | 12970.6 | 12950.5 | 20.1 | 0 | -0.2 | True | 3.0 | 2.1 | -0.2 | -0.2 | False | True | 6.5 | 12937.8 | 12972.4 | 12962.9 | 10 | 0 | round_number 12950.0 | 0/12 | 0/12 |
| 11:55 | consolidation none | 12955.9 | 12964.8 | 12950.6 | 14.2 | 9 | -0.3 | True | 1.6 | 2.2 | -0.8 | 0.1 | True | True | 3.9 | 12941.7 | - | - | - | - | - | 2/12 | 0/12 |
| 12:55 | emerging trend up | 12964.2 | 12963.0 | 12952.9 | 10.1 | 0 | 0.2 | False | 1.6 | 45.5 | 0.2 | 0.1 | True | True | 3.6 | 12945.3 | 12965.3 | 12959.3 | 0 | 0 | turning_low 12951.5 | 8/12 | 0/12 |
| 13:55 | emerging trend down | 12944.6 | 12964.8 | 12941.8 | 22.9 | 0 | -0.6 | False | 1.9 | 7.3 | 0.1 | -1.3 | True | True | 0.9 | 12946.3 | 12943.6 | 12945.2 | 0 | 0 | turning_low 12951.5 | 0/12 | 0/12 |
| 14:15 | emerging trend down | 12945.0 | 12964.5 | 12936.2 | 28.3 | 0 | -0.7 | True | 2.3 | 1.6 | -0.2 | -1.3 | True | False | 0.2 | 12945.9 | 12939.1 | 12945.2 | 1 | 0 | turning_low 12951.5 | 0/4 | 0/4 |

Every feature changes from hour to hour. The values that stay fixed within a spell are the ones held on purpose: `extreme`, `start price` and `origin`. For example, the 09:55 spell kept origin round number 12950.0 and extreme 12972.4 (set at 10:05) until it ended at 11:50.

Per-candle values from 07:00 (abbreviations: `ext` = trend extreme; `news` = candles since the last new extreme or with-trend rejection, which fades at 24; `back` = cancel counter, which cancels at 2; `cons` / `rng` = consolidation / ranging reading passed (1 = yes); `pend` = pending change and count; `noOut` = no close outside the bands for 6; `w` = band width in pips; `sl` = middle band slope; `body` = average body; `gr` = green/red ratio; after `|`, the rejection events on that candle):

```
07:00 conso none C 12909.8 H 12913.6 L 12907.1 ext 12912.9 news 7 back 2 cons 1 rng 0 pend None 0 noOut 1 w 9.7 sl 0.2 body 2.0 gr 1.0 | range:trigger:sell,range:ignored:sell
07:05 emerg up C 12915.2 H 12916.6 L 12907.6 ext 12916.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 11.2 sl 0.2 body 2.8 gr 2.3 | bounce:cancelled:sell,bounce:pierce:sell,bounce:pierce:buy,range:pierce:sell
07:10 emerg up C 12920.7 H 12923.7 L 12915.2 ext 12923.7 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 14.7 sl 0.3 body 3.5 gr 3.2 | bounce:pierce:sell,bounce:reversal:buy,range:expired:sell,range:pierce:sell
07:15 emerg up C 12921.1 H 12922.8 L 12919.6 ext 12923.7 news 1 back 0 cons 0 rng 0 pend None 0 noOut 0 w 17.3 sl 0.4 body 3.4 gr 3.1 | bounce:pierce:sell,range:expired:sell,range:pierce:sell
07:20 emerg up C 12924.2 H 12924.6 L 12920.6 ext 12924.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 20.5 sl 0.5 body 3.7 gr 3.5 | bounce:pierce:sell,bounce:confirmation:buy,range:expired:sell,range:pierce:sell
07:25 emerg up C 12927.8 H 12928.3 L 12924.3 ext 12928.3 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 24.5 sl 0.7 body 3.5 gr - | bounce:pierce:sell,bounce:trigger:buy,range:expired:sell,range:pierce:sell
07:30 emerg up C 12933.4 H 12933.6 L 12927.8 ext 12933.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 30.4 sl 0.8 body 4.0 gr - | bounce:pierce:sell,range:expired:sell,range:pierce:sell
07:35 emerg up C 12937.3 H 12939.0 L 12932.9 ext 12939.0 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 36.3 sl 1.0 body 3.7 gr - | bounce:pierce:sell,range:expired:sell,range:pierce:sell
07:40 emerg up C 12944.0 H 12946.9 L 12937.6 ext 12946.9 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 43.3 sl 1.2 body 3.8 gr - | bounce:pierce:sell,range:expired:sell,range:pierce:sell
07:45 emerg up C 12948.8 H 12950.6 L 12943.3 ext 12950.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 50.1 sl 1.4 body 4.5 gr - | bounce:pierce:sell,range:expired:sell,range:pierce:sell
07:50 emerg up C 12944.4 H 12951.0 L 12939.7 ext 12951.0 news 0 back 1 cons 0 rng 0 pend None 0 noOut 0 w 53.3 sl 1.6 body 4.7 gr 5.6 | bounce:reversal:sell,range:reversal:sell
07:55 conso none C 12942.8 H 12944.2 L 12939.3 ext 12951.0 news 0 back 2 cons 0 rng 0 pend None 0 noOut 0 w 55.8 sl 1.7 body 4.2 gr 4.0 | range:trigger:sell
08:00 conso none C 12940.5 H 12946.9 L 12939.6 ext 12951.0 news 1 back 2 cons 0 rng 0 pend None 0 noOut 0 w 55.7 sl 1.8 body 3.7 gr 2.0 | 
08:05 conso none C 12941.3 H 12942.3 L 12936.5 ext 12951.0 news 2 back 2 cons 0 rng 0 pend None 0 noOut 0 w 56.1 sl 1.8 body 3.2 gr 1.6 | bounce:expired:sell
08:10 conso none C 12943.6 H 12945.1 L 12940.4 ext 12951.0 news 3 back 2 cons 0 rng 0 pend None 0 noOut 0 w 56.4 sl 1.8 body 2.5 gr 1.1 | 
08:15 conso none C 12944.7 H 12945.4 L 12940.3 ext 12951.0 news 4 back 2 cons 0 rng 0 pend None 0 noOut 1 w 55.8 sl 1.7 body 1.9 gr 2.0 | 
08:20 conso none C 12947.7 H 12948.4 L 12944.6 ext 12951.0 news 5 back 2 cons 0 rng 0 pend None 0 noOut 1 w 55.3 sl 1.7 body 1.6 gr 2.0 | bounce:pierce:sell
08:25 conso none C 12956.3 H 12962.6 L 12946.8 ext 12951.0 news 6 back 2 cons 0 rng 0 pend None 0 noOut 1 w 56.6 sl 1.8 body 3.0 gr 6.4 | bounce:pierce:sell,range:pierce:sell
08:30 conso none C 12961.1 H 12962.5 L 12954.6 ext 12951.0 news 7 back 2 cons 0 rng 0 pend None 0 noOut 1 w 58.4 sl 1.9 body 3.4 gr - | bounce:pierce:sell,range:expired:sell
08:35 conso none C 12959.8 H 12964.7 L 12959.0 ext 12951.0 news 8 back 2 cons 0 rng 0 pend None 0 noOut 1 w 56.3 sl 2.1 body 3.5 gr 16.3 | bounce:reversal:sell,bounce:pierce:buy
08:40 conso none C 12956.1 H 12960.1 L 12954.7 ext 12951.0 news 9 back 2 cons 0 rng 0 pend None 0 noOut 1 w 51.9 sl 2.2 body 3.7 gr 3.7 | bounce:confirmation:sell,bounce:pierce:buy
08:45 conso none C 12960.5 H 12961.3 L 12954.2 ext 12951.0 news 10 back 2 cons 0 rng 0 pend None 0 noOut 1 w 49.2 sl 2.3 body 4.3 gr 4.5 | bounce:trigger:sell,bounce:reversal:buy,bounce:pierce:sell
08:50 conso none C 12962.8 H 12963.6 L 12960.1 ext 12951.0 news 11 back 2 cons 0 rng 0 pend None 0 noOut 1 w 47.7 sl 2.3 body 4.3 gr 4.5 | bounce:confirmation:buy,bounce:pierce:sell
08:55 conso none C 12967.1 H 12968.7 L 12961.8 ext 12951.0 news 12 back 2 cons 0 rng 0 pend None 0 noOut 1 w 46.2 sl 2.3 body 3.5 gr 3.4 | bounce:trigger:buy,bounce:pierce:sell,bounce:pierce:buy
09:00 conso none C 12965.5 H 12968.8 L 12963.2 ext 12951.0 news 13 back 2 cons 0 rng 0 pend None 0 noOut 1 w 43.7 sl 2.3 body 2.9 gr 1.8 | bounce:reversal:sell,bounce:pierce:buy
09:05 conso none C 12965.8 H 12966.5 L 12962.1 ext 12951.0 news 14 back 2 cons 0 rng 0 pend None 0 noOut 1 w 41.2 sl 2.2 body 2.7 gr 2.3 | bounce:reversal:buy
09:10 conso none C 12959.9 H 12967.1 L 12959.6 ext 12951.0 news 15 back 2 cons 0 rng 0 pend None 0 noOut 1 w 38.4 sl 2.0 body 3.1 gr 1.6 | bounce:confirmation:sell,bounce:cancelled:buy,bounce:pierce:buy
09:15 conso none C 12964.3 H 12966.5 L 12959.8 ext 12951.0 news 16 back 2 cons 0 rng 0 pend None 0 noOut 1 w 37.1 sl 1.8 body 3.0 gr 1.5 | bounce:reversal:buy
09:20 conso none C 12965.8 H 12967.6 L 12962.8 ext 12951.0 news 17 back 2 cons 0 rng 0 pend None 0 noOut 1 w 37.3 sl 1.7 body 2.9 gr 1.4 | 
09:25 conso none C 12965.7 H 12968.2 L 12964.5 ext 12951.0 news 18 back 2 cons 0 rng 0 pend None 0 noOut 1 w 38.0 sl 1.4 body 2.2 gr 1.2 | 
09:30 conso none C 12956.9 H 12967.5 L 12955.5 ext 12951.0 news 19 back 2 cons 0 rng 0 pend None 0 noOut 1 w 36.5 sl 1.2 body 3.5 gr 2.3 | bounce:trigger:sell,bounce:cancelled:buy,bounce:pierce:sell,bounce:pierce:buy
09:35 conso none C 12950.2 H 12958.1 L 12947.6 ext 12951.0 news 20 back 2 cons 0 rng 0 pend None 0 noOut 1 w 34.9 sl 0.9 body 4.5 gr 3.7 | bounce:reversal:sell,bounce:pierce:buy
09:40 conso none C 12955.9 H 12956.5 L 12948.4 ext 12951.0 news 21 back 2 cons 0 rng 0 pend None 0 noOut 1 w 31.5 sl 0.8 body 4.5 gr 1.3 | bounce:reversal:buy
09:45 conso none C 12955.7 H 12959.4 L 12954.8 ext 12951.0 news 22 back 2 cons 0 rng 0 pend None 0 noOut 1 w 27.9 sl 0.7 body 3.8 gr 2.1 | bounce:cancelled:sell,bounce:pierce:sell
09:50 conso none C 12955.7 H 12958.2 L 12954.6 ext 12951.0 news 23 back 2 cons 0 rng 0 pend None 0 noOut 1 w 24.6 sl 0.7 body 3.6 gr 2.6 | bounce:pierce:sell
09:55 emerg up C 12962.9 H 12963.6 L 12954.2 ext 12963.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 1 w 21.1 sl 0.7 body 4.7 gr 1.2 | bounce:confirmation:buy,bounce:pierce:sell
10:00 emerg up C 12967.6 H 12970.4 L 12960.9 ext 12970.4 news 0 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.0 sl 0.7 body 4.0 gr 2.6 | bounce:trigger:buy,bounce:pierce:sell,bounce:pierce:buy,range:pierce:sell
10:05 emerg up C 12968.9 H 12972.4 L 12967.4 ext 12972.4 news 0 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.8 sl 0.8 body 3.1 gr - | bounce:pierce:sell,bounce:reversal:buy,range:expired:sell,range:pierce:sell
10:10 emerg up C 12964.5 H 12969.9 L 12963.9 ext 12972.4 news 1 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl 0.7 body 2.9 gr 2.9 | bounce:reversal:sell,bounce:cancelled:buy,range:reversal:sell
10:15 emerg up C 12961.4 H 12965.7 L 12961.4 ext 12972.4 news 2 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl 0.6 body 3.4 gr 1.9 | bounce:confirmation:sell,range:trigger:sell,bounce:pierce:buy
10:20 emerg up C 12957.1 H 12961.8 L 12955.1 ext 12972.4 news 3 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.7 sl 0.5 body 4.1 gr 1.1 | bounce:trigger:sell,bounce:pierce:buy
10:25 emerg up C 12961.4 H 12963.5 L 12956.3 ext 12972.4 news 4 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.6 sl 0.3 body 3.7 gr 1.1 | bounce:reversal:buy,bounce:pierce:sell
10:30 emerg up C 12965.2 H 12967.2 L 12961.6 ext 12972.4 news 5 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl 0.2 body 3.5 gr 1.2 | bounce:confirmation:buy
10:35 emerg up C 12965.2 H 12968.7 L 12963.4 ext 12972.4 news 6 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.5 sl 0.1 body 3.2 gr 1.5 | bounce:trigger:buy,bounce:reversal:sell
10:40 emerg up C 12962.5 H 12965.5 L 12962.2 ext 12972.4 news 7 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.2 sl 0.0 body 2.9 gr 1.2 | bounce:confirmation:sell,bounce:pierce:buy
10:45 emerg up C 12954.9 H 12963.9 L 12954.4 ext 12972.4 news 8 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.7 sl -0.1 body 3.8 gr 1.9 | bounce:trigger:sell,bounce:pierce:buy
10:50 emerg up C 12957.5 H 12957.7 L 12953.7 ext 12972.4 news 9 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl -0.1 body 3.4 gr 1.0 | bounce:reversal:buy,bounce:pierce:sell
10:55 emerg up C 12956.1 H 12961.8 L 12955.3 ext 12972.4 news 10 back 0 cons 0 rng 0 pend None 0 noOut 1 w 20.1 sl -0.2 body 3.0 gr 2.1 | bounce:reversal:sell
11:00 emerg up C 12957.6 H 12957.8 L 12955.2 ext 12972.4 news 11 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.7 sl -0.3 body 2.6 gr 3.4 | 
11:05 emerg up C 12952.4 H 12958.5 L 12949.4 ext 12972.4 news 12 back 0 cons 0 rng 0 pend None 0 noOut 1 w 20.1 sl -0.4 body 3.5 gr 4.9 | bounce:cancelled:buy,bounce:confirmation:sell,bounce:pierce:buy,range:pierce:buy
11:10 emerg up C 12950.6 H 12952.5 L 12949.9 ext 12972.4 news 13 back 0 cons 0 rng 0 pend None 0 noOut 1 w 21.4 sl -0.4 body 3.3 gr 4.7 | bounce:pierce:buy,range:expired:buy
11:15 emerg up C 12957.5 H 12957.6 L 12950.5 ext 12972.4 news 14 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl -0.3 body 3.2 gr 1.2 | bounce:reversal:buy
11:20 emerg up C 12956.0 H 12958.5 L 12955.8 ext 12972.4 news 15 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.9 sl -0.2 body 3.1 gr 1.3 | 
11:25 emerg up C 12957.3 H 12959.9 L 12956.1 ext 12972.4 news 16 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.7 sl -0.2 body 3.0 gr 1.1 | 
11:30 emerg up C 12956.2 H 12959.1 L 12955.4 ext 12972.4 news 17 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.6 sl -0.1 body 3.1 gr 1.3 | bounce:expired:buy,bounce:pierce:buy
11:35 emerg up C 12957.7 H 12957.7 L 12954.9 ext 12972.4 news 18 back 0 cons 0 rng 0 pend None 0 noOut 1 w 19.4 sl -0.0 body 2.4 gr 2.0 | bounce:reversal:buy
11:40 emerg up C 12958.9 H 12959.6 L 12956.2 ext 12972.4 news 19 back 0 cons 0 rng 0 pend None 0 noOut 1 w 17.9 sl -0.0 body 2.2 gr 3.4 | bounce:confirmation:buy
11:45 emerg up C 12956.2 H 12961.5 L 12955.6 ext 12972.4 news 20 back 0 cons 1 rng 0 pend ['consolidation', 'none'] 1 noOut 1 w 15.5 sl -0.2 body 1.5 gr 1.8 | bounce:trigger:buy,bounce:pierce:buy
11:50 conso none C 12957.9 H 12960.9 L 12956.1 ext 12972.4 news 0 back 0 cons 1 rng 0 pend None 0 noOut 1 w 14.4 sl -0.3 body 1.4 gr 1.0 | bounce:reversal:buy
11:55 conso none C 12955.9 H 12959.7 L 12955.8 ext 12972.4 news 1 back 0 cons 0 rng 0 pend None 0 noOut 1 w 14.2 sl -0.3 body 1.6 gr 2.2 | bounce:cancelled:buy,bounce:pierce:buy
12:00 conso none C 12956.3 H 12957.6 L 12952.8 ext 12972.4 news 2 back 0 cons 0 rng 0 pend None 0 noOut 1 w 14.2 sl -0.3 body 1.4 gr 1.5 | bounce:reversal:buy
12:05 conso none C 12959.5 H 12961.4 L 12954.9 ext 12972.4 news 3 back 0 cons 1 rng 0 pend None 0 noOut 1 w 13.9 sl -0.3 body 1.7 gr 1.0 | bounce:confirmation:buy
12:10 conso none C 12958.0 H 12961.0 L 12957.9 ext 12972.4 news 4 back 0 cons 1 rng 0 pend None 0 noOut 1 w 12.0 sl -0.3 body 1.8 gr 1.5 | 
12:15 conso none C 12962.4 H 12962.4 L 12956.0 ext 12972.4 news 5 back 0 cons 0 rng 0 pend None 0 noOut 1 w 10.7 sl -0.2 body 2.0 gr 2.4 | bounce:cancelled:sell,bounce:trigger:buy,bounce:pierce:sell,bounce:pierce:buy
12:20 conso none C 12958.9 H 12962.9 L 12957.8 ext 12972.4 news 6 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.7 sl -0.2 body 2.5 gr 1.1 | bounce:reversal:sell,bounce:pierce:buy,range:pierce:sell
12:25 conso none C 12955.7 H 12959.4 L 12955.5 ext 12972.4 news 7 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.6 sl -0.1 body 2.7 gr 1.1 | bounce:confirmation:sell,bounce:pierce:buy,range:reversal:sell
12:30 conso none C 12955.7 H 12958.6 L 12955.3 ext 12972.4 news 8 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.6 sl -0.1 body 2.6 gr 1.1 | bounce:trigger:sell,bounce:reversal:buy,range:trigger:sell,bounce:pierce:sell
12:35 conso none C 12955.0 H 12955.5 L 12952.2 ext 12972.4 news 9 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.7 sl -0.1 body 2.1 gr 1.9 | bounce:cancelled:buy,bounce:reversal:sell,bounce:pierce:buy
12:40 conso none C 12955.2 H 12956.0 L 12954.0 ext 12972.4 news 10 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.8 sl -0.1 body 1.9 gr 1.6 | bounce:cancelled:sell,bounce:reversal:buy,bounce:pierce:sell
12:45 emerg up C 12959.3 H 12960.1 L 12955.2 ext 12960.1 news 0 back 0 cons 1 rng 0 pend None 0 noOut 1 w 9.2 sl -0.0 body 1.9 gr 1.7 | bounce:confirmation:buy,bounce:pierce:sell
12:50 emerg up C 12962.2 H 12963.1 L 12959.2 ext 12963.1 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 8.3 sl 0.1 body 1.8 gr 2.0 | bounce:trigger:buy,bounce:pierce:sell,bounce:pierce:buy,range:pierce:sell
12:55 emerg up C 12964.2 H 12965.3 L 12960.7 ext 12965.3 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 10.1 sl 0.2 body 1.6 gr 45.5 | bounce:pierce:sell,bounce:reversal:buy,range:expired:sell,range:pierce:sell
13:00 emerg up C 12960.0 H 12964.4 L 12958.7 ext 12965.3 news 1 back 0 cons 0 rng 0 pend None 0 noOut 0 w 10.1 sl 0.2 body 2.2 gr 2.1 | bounce:reversal:sell,bounce:cancelled:buy,range:reversal:sell,bounce:pierce:buy
13:05 emerg up C 12955.7 H 12961.2 L 12955.6 ext 12965.3 news 2 back 0 cons 0 rng 0 pend None 0 noOut 0 w 10.3 sl 0.2 body 2.9 gr 1.1 | bounce:confirmation:sell,range:trigger:sell,bounce:pierce:buy
13:10 emerg up C 12952.5 H 12956.5 L 12952.1 ext 12965.3 news 3 back 0 cons 0 rng 0 pend None 0 noOut 0 w 11.3 sl 0.2 body 3.4 gr 1.3 | bounce:trigger:sell,bounce:pierce:buy,bounce:pierce:sell,range:pierce:buy
13:15 emerg up C 12952.1 H 12953.3 L 12950.1 ext 12965.3 news 4 back 0 cons 0 rng 0 pend None 0 noOut 0 w 12.3 sl 0.1 body 2.8 gr 2.4 | bounce:pierce:buy,bounce:reversal:sell,range:expired:buy,range:pierce:buy
13:20 emerg up C 12949.5 H 12953.7 L 12948.8 ext 12965.3 news 5 back 1 cons 0 rng 0 pend None 0 noOut 0 w 14.1 sl -0.1 body 2.7 gr 6.8 | bounce:pierce:buy,bounce:cancelled:sell,range:expired:buy,bounce:pierce:sell,range:pierce:buy
13:25 emerg up C 12952.3 H 12953.1 L 12949.2 ext 12965.3 news 6 back 0 cons 0 rng 0 pend None 0 noOut 0 w 14.7 sl -0.2 body 2.9 gr 4.9 | bounce:reversal:buy,bounce:pierce:sell,range:reversal:buy
13:30 emerg up C 12948.3 H 12953.2 L 12947.4 ext 12965.3 news 7 back 1 cons 0 rng 0 pend None 0 noOut 0 w 16.5 sl -0.3 body 2.9 gr 5.0 | bounce:cancelled:buy,bounce:reversal:sell,range:cancelled:buy,bounce:pierce:buy,range:pierce:buy
13:35 emerg down C 12945.2 H 12948.8 L 12943.9 ext 12943.9 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 19.2 sl -0.4 body 2.6 gr 4.4 | bounce:confirmation:sell,bounce:pierce:buy,range:expired:buy,range:pierce:buy
13:40 emerg down C 12946.1 H 12947.8 L 12944.8 ext 12943.9 news 1 back 0 cons 0 rng 0 pend None 0 noOut 0 w 21.0 sl -0.4 body 2.2 gr 3.5 | bounce:pierce:buy,range:expired:buy,range:pierce:buy
13:45 emerg down C 12947.4 H 12949.7 L 12944.4 ext 12943.9 news 2 back 0 cons 0 rng 0 pend None 0 noOut 0 w 21.7 sl -0.5 body 2.4 gr 2.3 | bounce:reversal:buy,range:reversal:buy
13:50 emerg down C 12946.1 H 12948.6 L 12944.8 ext 12943.9 news 3 back 0 cons 0 rng 0 pend None 0 noOut 0 w 22.8 sl -0.5 body 2.1 gr 2.0 | range:expired:buy
13:55 emerg down C 12944.6 H 12948.3 L 12943.6 ext 12943.6 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 22.9 sl -0.6 body 1.9 gr 7.3 | bounce:trigger:sell,bounce:cancelled:buy,bounce:pierce:sell,bounce:pierce:buy
14:00 emerg down C 12941.1 H 12945.2 L 12940.5 ext 12940.5 news 0 back 0 cons 0 rng 0 pend None 0 noOut 0 w 24.6 sl -0.7 body 1.9 gr 7.1 | bounce:reversal:sell,bounce:pierce:buy
14:05 emerg down C 12940.7 H 12943.8 L 12939.9 ext 12939.9 news 0 back 0 cons 0 rng 0 pend None 0 noOut 1 w 26.4 sl -0.7 body 1.6 gr 5.6 | bounce:pierce:buy
14:10 emerg down C 12939.7 H 12945.0 L 12939.1 ext 12939.1 news 0 back 0 cons 0 rng 0 pend None 0 noOut 1 w 28.1 sl -0.8 body 1.6 gr 6.1 | bounce:confirmation:sell,bounce:pierce:buy
14:15 emerg down C 12945.0 H 12947.4 L 12939.6 ext 12939.1 news 1 back 0 cons 0 rng 0 pend None 0 noOut 1 w 28.3 sl -0.7 body 2.3 gr 1.6 | bounce:cancelled:sell,bounce:reversal:buy,bounce:pierce:sell
```

What this shows for each spell:

- **07:05–07:55 up (breakout).** Price rose 12915 → 12951 with new highs on every candle to 07:50. At 07:50 and 07:55 it closed inside the bands (12944.4, 12942.8; band width 53.3 and 55.8 pips), so `back` reached 2 and the trend was cancelled at 07:55 into "consolidation". Price then went on to 12968.7 by 08:55. From 07:55 to 09:50 the consolidation reading failed on every candle (width 24.6–58.4 pips, middle-band slope 0.7–2.3). "Consolidation" here is the fallback name for "no direction any more: watch and wait" (`base()`, `:232-244`), not a narrow-band consolidation.
- **09:55–11:50 up (rejection at round number 12950.0).** The last new high was 12972.4 at 10:05. After that, closes ran from 12950.6 to 12968.9. The cancel needs 2 closes below 12950.0: the lowest were 12952.4 (11:05) and 12950.6 (11:10), so `back` stayed 0. The fade clock reached 20 of 24 by 11:45. The consolidation reading failed from 09:55 to 11:40: the bands were 17.9–21.4 pips wide (limit 14) and not narrowing for 6 candles. It passed at 11:45 (15.5 pips wide, so through the narrowing rule) and 11:50, ending the spell at 11:50. The ranging reading passed on no candle in this spell.
- **12:45–13:35 up (rejection at turning low 12951.5).** The new high was 12965.3 at 12:55, 6 pips above the start. Closes below 12951.5 came at 13:20 (12949.5) and 13:30 (12948.3), but not 2 in a row. A strong-level SELL confirmation at 13:35 then turned it straight into an emerging trend **down** (`:377-382`), not consolidation.
- **13:35–now down.** New lows at 13:55 (12943.6), 14:00 (12940.5), 14:05 (12939.9) and 14:10 (12939.1), plus a with-trend rejection at 14:10, keep it fresh (`news` 0–1).

## 5. What price did today (stored 5-minute candles, sell price)

From `data/candles/GBPUSD/5m/2026-12-11.csv`. The buy (offer) side is about 1.5 pips higher.

5m candles today: 172 ; parts != expected: 0
gaps: []
| hour (UTC = UK) | open | high (5m candle) | low (5m candle) | close | change | range |
|---|---|---|---|---|---|---|
| 00:00 | 12905.8 | 12916.4 (00:55) | 12905.8 (00:00) | 12916.0 | +10.2 | 10.6 |
| 01:00 | 12915.5 | 12918.1 (01:00) | 12906.6 (01:20) | 12916.2 | +0.7 | 11.5 |
| 02:00 | 12916.0 | 12916.8 (02:00) | 12903.4 (02:55) | 12903.7 | -12.3 | 13.4 |
| 03:00 | 12903.9 | 12908.2 (03:05) | 12899.5 (03:45) | 12902.2 | -1.7 | 8.7 |
| 04:00 | 12902.3 | 12904.8 (04:55) | 12897.3 (04:10) | 12904.6 | +2.3 | 7.5 |
| 05:00 | 12904.5 | 12911.0 (05:50) | 12904.0 (05:00) | 12908.3 | +3.8 | 7.0 |
| 06:00 | 12908.4 | 12914.7 (06:50) | 12904.1 (06:20) | 12908.3 | -0.1 | 10.6 |
| 07:00 | 12907.1 | 12951.0 (07:50) | 12907.1 (07:00) | 12942.8 | +35.7 | 43.9 |
| 08:00 | 12942.9 | 12968.7 (08:55) | 12936.5 (08:05) | 12967.1 | +24.2 | 32.2 |
| 09:00 | 12966.9 | 12968.8 (09:00) | 12947.6 (09:35) | 12962.9 | -4.0 | 21.2 |
| 10:00 | 12962.8 | 12972.4 (10:05) | 12953.7 (10:50) | 12956.1 | -6.7 | 18.7 |
| 11:00 | 12956.4 | 12961.5 (11:45) | 12949.4 (11:05) | 12955.9 | -0.5 | 12.1 |
| 12:00 | 12956.0 | 12965.3 (12:55) | 12952.2 (12:35) | 12964.2 | +8.2 | 13.1 |
| 13:00 | 12964.1 | 12964.4 (13:00) | 12943.6 (13:55) | 12944.6 | -19.5 | 20.8 |
| 14:00 (part) | 12945.0 | 12947.4 (14:15) | 12939.1 (14:10) | 12945.0 | +0.0 | 8.3 |

07:00 open 12907.1 -> last close 12945.0 (candle ending 2026-12-11T14:20:00Z): net +37.9 pips; high 12972.4 (10:05 candle), low 12907.1 (07:00 candle)

In plain English:

- **00:00–07:00, Asia and early London.** Price held a narrow band between 12897.3 and 12918.1. Each hour's range was 7.0 to 13.4 pips. It dipped to the low of the day, 12897.3, at 04:10, and was at 12908 at 07:00.
- **07:00–09:00.** A steady climb: +35.7 pips in the 07:00 hour (to 12951.0 at 07:50), a dip to 12936.5 at 08:05, then +24.2 in the 08:00 hour to 12968.7 at 08:55. That is about 60 pips from the 07:00 open.
- **09:00–12:45.** Sideways under the top. There were dips to 12947.6 (09:35) and 12949.4 (11:05), and the day's high of 12972.4 came at 10:05. Hourly closes were 12962.9, 12956.1 and 12955.9. Roughly a 12947–12972 box for almost four hours, with hourly ranges shrinking from 21.2 to 12.1 pips.
- **12:45–14:20.** A small push to 12965.3 at 12:55, then a fall of 19.5 pips in the 13:00 hour to 12943.6, and a new low for the afternoon of 12939.1 at 14:10. The last close was 12945.0 (candle ending 14:20).
- **Net from 07:00:** open 12907.1 → 12945.0, **+37.9 pips**. The high was 12972.4 (10:05). Since 08:55, price has stayed within 12939–12973.

## 6. Earlier days: how long have "emerging trend" spells lasted?

From the live state-change journal: 1,195 rows from 1 Nov 21:00 to now. There is no provenance tag from 1 to 19 Nov and `LIVE_DECISION` after that, with no duplicate times. A spell is a stretch of uninterrupted "emerging trend" in either direction, so a flip from up to down counts as the same spell. Spells are cut off at the Friday 22:00 close. These are the readings as the bot made them live, under whichever analyser rules were deployed on each day.

```
emerging-trend spells (any direction, flips included): 399
median 25 min, mean 51, 90th pct 120, max 845
```

| start (UTC) | end (UTC) | length | directions (flips) | crosses a restart |
|---|---|---|---|---|
| Mon 02 Nov 09:25 | Mon 02 Nov 13:10 | 3.8 h | down > up | no |
| Mon 02 Nov 14:25 | Mon 02 Nov 17:10 | 2.8 h | up | no |
| Mon 02 Nov 21:50 | Tue 03 Nov 02:00 | 4.2 h | down > up > down > up | no |
| Tue 03 Nov 10:30 | Tue 03 Nov 12:30 | 2.0 h | up > down > up | no |
| Fri 06 Nov 10:35 | Fri 06 Nov 12:45 | 2.2 h | up > down > up | no |
| Fri 06 Nov 14:35 | Fri 06 Nov 17:25 | 2.8 h | up | no |
| Fri 06 Nov 18:15 | Fri 06 Nov 20:25 | 2.2 h | down > up > down > up | no |
| Mon 09 Nov 01:05 | Mon 09 Nov 03:25 | 2.3 h | up > down > up > down > up > down | no |
| Tue 10 Nov 04:35 | Tue 10 Nov 06:35 | 2.0 h | up > down > up > down > up > down | no |
| Wed 11 Nov 15:10 | Wed 11 Nov 17:20 | 2.2 h | up > down | no |
| Fri 13 Nov 12:45 | Fri 13 Nov 17:25 | 4.7 h | down > up > down | no |
| Mon 16 Nov 09:30 | Mon 16 Nov 13:50 | 4.3 h | down > up > down > up | no |
| Mon 16 Nov 17:25 | Mon 16 Nov 20:25 | 3.0 h | down | no |
| Tue 17 Nov 08:55 | Tue 17 Nov 11:35 | 2.7 h | down > up > down | no |
| Tue 17 Nov 13:10 | Tue 17 Nov 16:10 | 3.0 h | down > up > down > up | no |
| Wed 18 Nov 09:35 | Wed 18 Nov 14:50 | 5.2 h | up > down > up > down > up > down | no |
| Thu 19 Nov 03:10 | Thu 19 Nov 05:35 | 2.4 h | down > up > down | no |
| Thu 19 Nov 11:55 | Thu 19 Nov 15:35 | 3.7 h | down > up > down > up > down > up > down | no |
| Thu 19 Nov 15:40 | Thu 19 Nov 18:10 | 2.5 h | up > down > up | no |
| Fri 20 Nov 02:10 | Fri 20 Nov 06:30 | 4.3 h | down > up | no |
| Fri 20 Nov 08:40 | Fri 20 Nov 12:40 | 4.0 h | down > up > down | no |
| Mon 23 Nov 02:25 | Mon 23 Nov 04:30 | 2.1 h | up > down > up > down > up | no |
| Mon 23 Nov 05:05 | Mon 23 Nov 07:40 | 2.6 h | up > down | no |
| Tue 24 Nov 14:10 | Tue 24 Nov 17:50 | 3.7 h | down > up > down > up > down > up | no |
| Thu 26 Nov 23:55 | Fri 27 Nov 05:25 | 5.5 h | up > down > up > down | no |
| Sun 29 Nov 21:55 | Mon 30 Nov 12:00 | 14.1 h | down | no |
| Wed 02 Dec 13:55 | Wed 02 Dec 17:00 | 3.1 h | down > up | no |
| Wed 02 Dec 17:05 | Wed 02 Dec 19:10 | 2.1 h | up > down > up | no |
| Wed 02 Dec 23:30 | Thu 03 Dec 03:20 | 3.8 h | up > down > up | no |
| Thu 03 Dec 14:40 | Thu 03 Dec 17:25 | 2.8 h | down > up > down > up | no |
| Thu 03 Dec 18:55 | Thu 03 Dec 21:35 | 2.7 h | up | no |
| Fri 04 Dec 11:40 | Fri 04 Dec 19:25 | 7.8 h | up > down > up > down | no |
| Mon 07 Dec 00:15 | Mon 07 Dec 05:15 | 5.0 h | up > down > up > down > up > down > up > down > up > down > up | no |
| Mon 07 Dec 13:55 | Mon 07 Dec 16:55 | 3.0 h | down > up > down > up | no |
| Tue 08 Dec 05:20 | Tue 08 Dec 07:55 | 2.6 h | up > down | no |
| Wed 09 Dec 05:05 | Wed 09 Dec 10:10 | 5.1 h | down > up > down > up | yes |
| Wed 09 Dec 13:25 | Wed 09 Dec 17:55 | 4.5 h | down > up > down > up > down | yes |
| Wed 09 Dec 19:00 | Thu 10 Dec 00:20 | 5.3 h | down > up > down > up > down > up | yes |
| Thu 10 Dec 11:50 | Thu 10 Dec 14:00 | 2.2 h | down | no |
| Thu 10 Dec 16:15 | Thu 10 Dec 19:55 | 3.7 h | up > down > up > down | no |
| Thu 10 Dec 20:05 | Fri 11 Dec 00:05 | 4.0 h | down > up | no |

| day | emerging trend, 07:00-20:30 UTC (or to now) | share | longest spell that day |
|---|---|---|---|
| Mon 02 Nov | 7.3 h | 54% | 4.2 h |
| Tue 03 Nov | 7.0 h | 52% | 2.0 h |
| Wed 04 Nov | 3.4 h | 25% | 1.9 h |
| Thu 05 Nov | 4.2 h | 31% | 1.2 h |
| Fri 06 Nov | 7.7 h | 57% | 2.8 h |
| Mon 09 Nov | 2.3 h | 17% | 2.3 h |
| Tue 10 Nov | 2.9 h | 22% | 2.0 h |
| Wed 11 Nov | 3.5 h | 26% | 2.2 h |
| Thu 12 Nov | 5.5 h | 41% | 1.2 h |
| Fri 13 Nov | 9.8 h | 73% | 4.7 h |
| Mon 16 Nov | 9.2 h | 68% | 4.3 h |
| Tue 17 Nov | 7.4 h | 55% | 3.0 h |
| Wed 18 Nov | 7.2 h | 54% | 5.2 h |
| Thu 19 Nov | 7.2 h | 54% | 3.7 h |
| Fri 20 Nov | 7.1 h | 52% | 4.3 h |
| Mon 23 Nov | 4.2 h | 31% | 2.6 h |
| Tue 24 Nov | 5.8 h | 43% | 3.7 h |
| Wed 25 Nov | 2.4 h | 18% | 1.8 h |
| Thu 26 Nov | 6.0 h | 44% | 5.5 h |
| Fri 27 Nov | 6.3 h | 47% | 1.7 h |
| Mon 30 Nov | 6.5 h | 48% | 1.1 h |
| Tue 01 Dec | 2.2 h | 16% | 0.8 h |
| Wed 02 Dec | 6.6 h | 49% | 3.8 h |
| Thu 03 Dec | 7.9 h | 59% | 2.8 h |
| Fri 04 Dec | 7.9 h | 59% | 7.8 h |
| Mon 07 Dec | 8.2 h | 61% | 5.0 h |
| Tue 08 Dec | 8.5 h | 63% | 2.6 h |
| Wed 09 Dec | 11.2 h | 83% | 5.3 h |
| Thu 10 Dec | 10.1 h | 75% | 4.0 h |
| Fri 11 Dec | 4.4 h | 60% | 1.9 h |

Notes:
- The 14.1 h spell from Sun 29 Nov 21:55 to Mon 30 Nov 12:00 falls in the 30 Nov period when IG's price stream went silent (investigated separately at the time), so it is not a normal market reading.
- "Longest spell that day" is listed under the day the spell started.
- 35 of the 41 spells of 2 hours or more flip direction at least once, and many flip 3–10 times (for example Mon 7 Dec 00:15–05:15: up, down, up, down, up, down, up, down, up, down, up). That is the signature of a range being read as alternating emerging trends.
- The share of the trading day spent in emerging trend has risen recently: 61% (Mon 7 Dec), 63%, 83% (Wed 9 Dec), 75%, and 60% today so far.

## 7. Why the reading has stayed where it is, and how it could be fixed (no change made)

**Nothing is stuck.** The inputs are live, the replay matches, and the state moves. The reading is the code doing what it says, but what it says differs from what "emerging trend" means to a trader.

1. **Starting it needs no move.** Any confirmed rejection at a round number, pivot or S/R starts one (`:453-455`). So does one close beyond a band (`:456-462`). Today price kept turning at 12950–12951.5 (round number 12950.0, daily pivot 12951.1, turning low 12951.5), which started the 09:55 and 12:45 spells, and turned the 12:45 spell into a down one at 13:35.
2. **Ending it is slow in a choppy range:**
   - The ranging reading does not end it at all (`:415-421`).
   - The consolidation reading needs bands of 14 pips or less, but today's 09:00–12:00 chop ran with bands of 19–21 pips.
   - The level cancel needs 2 closes beyond the exact level; today's closes stopped 0.6–2.4 pips short.
   - The fade takes 24 candles (2 hours), and with-trend rejections at the same level reset it.
3. **A rejection the other way keeps the name.** In a range, the bounce off the other side flips "emerging trend up" into "emerging trend down" (13:35). The state stays "emerging trend", so the strategies that need "ranging" or "possible reversal" stay refused.
4. **The breakout version gives up on real trends too early.** "2 closes back inside the Bollinger bands" ends it, and inside the bands is where price closes most of the time in a steady trend. At 07:55 this cancelled the only real move of the day, in the middle of the 60-pip climb. The bot then read "consolidation" while price rose another 25 pips.

Taken together, today the analyser called the trending part (07:55–09:55) "consolidation" and the sideways part (09:55–11:50, 12:45–14:20) "emerging trend".

**Possible fixes, for the owner to decide. None has been made, and none has been tested.**

- **A. Let the ranging reading, or the hourly RANGING regime, end an emerging trend.** For example, the ranging reading held for 2 candles → ranging. Or, while the regime is RANGING, use the regime instead of the 5-minute state for every strategy, as RT-1 already does for the rejection strategies.
- **B. Require progress to keep it.** End an emerging trend that has made no new extreme for N candles (shorter than 24, for example 6–12) while the close is back within a few pips of where it started. Alternatively, require a minimum move from the start (for example a fraction of `min_trend_move_pips`) within the first N candles.
- **C. A small tolerance on the level cancel** (for example within 2–3 pips of the level counts as back), so 12950.6 against 12950.0 counts.
- **D. A rejection the other way should end it, not flip it**, when the emerging trend has moved less than some minimum. For example, go to ranging or consolidation instead of an emerging trend the other way (12:45–13:35 moved only 6 pips).
- **E. Replace the breakout cancel.** The existing `ANALYSER_TREND_HOLDS_TO_100EMA` switch (owner, 25 Nov; off in `.env`) already cancels a breakout trend only on a close back past the 5-minute 100 EMA. It targets exactly the 07:55 case. `ANALYSER_SLOW_TREND` (ST-1/ST-2, off) is also relevant to holding real slow trends.
- **F. Wider consolidation, or a separate "chop" reading.** For example, bands up to ~22 pips with a flat middle band and no new extreme, so a 20-pip box is not left as "emerging trend".

Each of these would change which strategies are allowed and when. They would need the owner's decision and the usual build, review and live-demo observation before going live.

## Evidence files

The read-only scripts used here (replay with per-candle capture, hourly table, spells, OHLC) were kept on the host in this session's scratch folder. They read `data/` and the stored candles only, and wrote nothing under `/opt/autobot`.
