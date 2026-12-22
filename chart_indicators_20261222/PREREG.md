# Pre-declared configurations (written before any run, 22 Dec 2026)

Indicators exactly as on the owner's 1-minute chart, on 1-minute BID candles built from broker ticks (the chart side):
EMA 7/13/21/100/200, MACD 35/45/30, Bollinger 20/2, RSI 3 (70/30), daily pivot (H+L+C)/3 of the previous UTC day.
Formulas are AutoBot's own (prices/indicators.py: SMA-seeded EMA, MACD line from the slow EMA, Wilder RSI, population SD).

Decisions only at a finished 1-minute close; fill at the first broker tick after that close (buy at the offer, sell at
the bid). No stop distance, target or hours (none was given). Positions carry across days; a data gap flattens.

Long (mirror for short):
  FAST  EMA7 > EMA13 > EMA21 and close > EMA7          (fast alignment + price action)
  MOM   MACD histogram > 0                               (momentum)
  context: C0 none | C1 close above EMA100 and EMA200 | C2 EMA100 rising (vs the previous candle) | C3 EMA100 > EMA200 (the crossover state)
Entry: FAST and MOM and context, when flat. The opposite entry conditions do NOT close a position (fast EMAs crossing
against it never exit on their own).
Exits (long): X100 close < EMA100 | X200 close < EMA200 | XS close < EMA100 and EMA100 falling |
  XE exhaustion then deterioration: armed once RSI3 > 70 and close > upper band during the trade; exits when, armed,
     EMA7 < EMA13 and the MACD histogram falls; X100 remains as the backstop.
After an exit, entries in either direction are allowed from the next candle.

Grid: 4 contexts x 4 exits = 16. Ablations of the base (C1, X100): A1 without FAST, A2 without MOM,
A3 + close above the daily pivot, A4 + no entry when RSI3 > 70 (long) / < 30 (short),
A5 + no entry when the close is outside the band (long above upper / short below lower). 21 configurations in all.

Process: all 21 reported on 22 Dec (no selection there). Selection on 2024 only: configurations with positive net
pips on 2024 are "promising"; they are run once on 2025 (frozen). Same archive, manifest and day set as 5578b2a.
