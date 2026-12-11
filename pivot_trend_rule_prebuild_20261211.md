# Johnny's pivot rule: pre-build answers, stopped for a decision (Fri 11 Dec 2026)

Follow-on to `emerging_to_trend_proof_20261211.md`. **Nothing was built.** No branch, code, config, replay or restart. The brief said to stop if no strategy opens a trade immediately on "trend", and none does.

## Summary

The rule has two halves. **The first half can be built as written:** "emerging trend down + a 5-minute close below the daily pivot → trend" (and the mirror for up). The bot already calculates the daily pivot (H+L+C)/3 from the previous day's candle. **The second half, "and a SELL trade opens", has nothing to do it.** No strategy in AutoBot opens a trade at the moment the reading becomes "trend". The strategies allowed in "trend" (slow grind, EMA pullback, breakout, Bollinger bounce 5m against the trend, level reversal) each wait for their own entry pattern. Making a SELL open on the flip would need a new entry, with a stop and a target that don't exist anywhere today. So this stops here for Johnny to decide (questions below).

## 1. Which strategy opens a trade when the reading becomes "trend"? None.

The strategies the "trend" state allows (`analyser/states.py:95-96`):

```
    TREND: ("slow grind", "EMA pullback", "breakout", "Bollinger bounce 5m (against the trend's direction only)",
            "level reversal"),
```

What each one waits for (from its own README):

- **slow grind** (`strategies/slow_grind/README.md`): "Once 2 candles in a row (`slow_grind.min_pause_candles` …) have failed to make a new low (below the last low made) while closing below the 21 EMA, it is a pause; the idea comes as soon as price breaks below the lowest point of the pause. … only in a trend, in the trend's direction … stop 15, take profit 20 (100 on a big-news day)". Settings: `config/settings.toml:230-231` `stop_loss_pips = 15`, `take_profit_pips = 20`.
- **EMA pullback** (`strategies/ema_pullback/README.md`): "Every 5-minute candle whose low reaches the 8 EMA … and does not close below the 21 EMA starts a setup. The entry is 3 pips above the highest high of the 5 completed candles immediately before the touch candle … the idea comes when price reaches it, within 20 minutes of the touch." Settings: `config/settings.toml:246` `take_profit_pips = 30`. It has no stop of its own in `[ema_pullback]`; the `.env` default is `STOP_LOSS_PIPS=12`.
- **breakout** (`strategies/breakout/README.md`): "Only at the moment the analyser moves into an emerging trend because price broke out of a range, or because a candle closed outside the band out of a consolidation". Its trigger is the move into **emerging** trend (`strategies/breakout/strategy.py:128`, "the analyser moved from {left} to an emerging trend"), so a flip to "trend" never fires it. Settings: `config/settings.toml:286-287` `stop_loss_pips = 12`, `take_profit_pips = 50`.
- **Bollinger bounce 5m:** against the trend's direction only (a BUY in a down trend), on its band-pierce pattern.
- **level reversal:** rejections at 00 round numbers, S2 and R2, either way.

`grep` across the strategies for anything triggered by a change of state finds only the breakout's move into an emerging trend:

```
strategies/breakout/strategy.py:128:                w = Wait(d, c, [f"{uk_short(c.start)}: the analyser moved from {left} to an emerging trend "
strategies/breakout/strategy.py:137:                f"{uk_short(c.start)}: the analyser moved from {left} to an emerging trend {change.direction}: {change.reason}",
```

So with the first half built and nothing else, a flip to "trend down" would let slow grind and EMA pullback **look** for SELLs on their own patterns. It would not open a SELL by itself.

## 2. Does the bot already calculate the daily pivot? Yes.

`levels/rules.py:75-90`:

```python
def daily_pivots(day: Candle, side: str, decimals: int, source: str) -> list[Level]:
    """Classic floor pivots from one daily candle's high, low and close (on `side`):
         pivot P = (H + L + C) / 3
    ...
    h, l, c = high(day, side), low(day, side), close(day, side)
    p = (h + l + c) / 3
```

It is read elsewhere through the levels build, for example `strategies/entry_filters.py:174` `daily_pivot(settings, store, at)` and `strategies/replay.py:165` `pivot_at`. The analyser's per-candle step already builds the levels for each candle (`analyser/market_state.py:168` `levels = build(self.s, store, c.start)`), so the pivot is to hand where the new rule would go. Today's value (`data/levels/GBPUSD/current.json`):

```
{'price': '12951.1', 'type': 'pivot', 'source': 'daily candle Thu 10 Dec (sell H 13049.5 L 12897.8 C 12905.9)', 'candle_utc': '2026-12-10T00:00:00Z', 'important': True, 'group': 7}
```

That is the sell side, with the previous UK day as the daily candle, as on Johnny's IG chart (`config/settings.toml:156-160`).

## 3. Questions for Johnny before anything is built

1. **The trade on the flip.** Which of these should it be?
   - **(a)** No new trade on the flip itself: the flip to "trend" only lets slow grind / EMA pullback (and the rest) look for entries on their own patterns, with their own stops and targets.
   - **(b)** A SELL at market on the flip candle. If so, which stop and take profit? None exist for this. The nearest existing numbers are slow grind 15/20, breakout 12/50, EMA pullback 12 (default)/30, and the `.env` defaults `STOP_LOSS_PIPS=12` / `TAKE_PROFIT_PIPS=100`. Would it be a new strategy with its own switch, one at a time, the same trading hours and news rules as the others?
2. **Same candle or a later one?** If the candle that starts the emerging trend down already closes below the pivot, does that same candle flip it to "trend", or does it need the next close below the pivot? Today the 13:35 candle started "emerging trend down" with a close of 12945.2, already below the pivot of 12951.1.
3. **Emerging trends that start already beyond the pivot.** These would flip to "trend" at once, or a candle later. From today's journal and candles (arithmetic on the stored closes, not a test):

   | emerging trend start | its close | vs pivot 12951.1 |
   |---|---|---|
   | 07:05 up | 12915.2 | below, so no flip unless a later close goes above 12951.1. It was cancelled at 07:55, before any close above. |
   | 09:55 up | 12962.9 | above: would flip to trend up |
   | 12:45 up | 12959.3 | above: would flip to trend up |
   | 13:35 down | 12945.2 | below: would flip to trend down |

   Is that intended (three flips today, two of them up)?
4. **The buy mirror and keeping the existing test** were flagged as additions in the brief. Please confirm both.

Once these are answered, the build is small: one extra check in `analyser/states.py` (EMERGING branch), using the pivot from the levels the step already builds, behind its own switch, off if left out. If (b) is chosen, a new entry is added in `strategies/`.
