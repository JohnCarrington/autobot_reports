# Mixed-timeframe configurations (declared before any run, 22 Dec 2026)

Same indicators, formulas, execution and archive as chart_indicators_20261222 (a7b73a6): bid candles built from broker
ticks; AutoBot's formulas; decide at a finished candle; fill at the first tick after it (offer to buy, bid to sell).

Families (entry timeframe E / context and exit timeframe H):
  M1all  E=1m H=1m (the a7b73a6 mechanism, re-run under the same warm-up gate, as the reference)
  M5all  E=5m H=5m
  H1all  E=1h H=1h
  M1+M5  E=1m H=5m
  M1+H1  E=1m H=1h
Entry (long; mirror short), on each finished E candle, when flat: FAST on E (EMA7>EMA13>EMA21, close>EMA7) and MOM on E
(MACD 35/45/30 histogram > 0) and the context on H, read from H's latest FINISHED candle:
  C1 H close above H's EMA100 and EMA200 | C2 H's EMA100 rising | C3 H's EMA100 > EMA200
Exit, on each finished H candle: X100 H close beyond H's EMA100 | X200 H close beyond H's EMA200.
Fast EMAs crossing against a position never close it. 5 families x 3 contexts x 2 exits = 30 configurations.

Warm-up gate (common to all, for comparability): no trading until every indicator on 1m, 5m and 1h is ready.
Indicators continue across weekends (candles skip non-trading time, as charts do). Positions are flattened at the last
tick before any missing day (a gap that is not only Saturday/Sunday, or a missing Sunday open).

Measures per configuration: net pips, trades/day, losing days, max drawdown; and against the hindsight sustained legs
(zigzag 20, >= 30 pips, >= 30 min): entry delay (pips from a leg's origin to the first entry in its direction inside
it), premature exits (an in-direction trade closed before the leg's extreme, with the leg then running >= 20 pips
beyond the exit), unnecessary trades (opened against the sustained leg it is in, or outside every sustained leg).
Selection: configurations with positive net on 2024 are run once on 2025 (frozen). All 30 reported on 22 Dec.
