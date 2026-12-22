# Three corrections to M1 entry + M5 context + M5 200 EMA exit (M1+M5 C1/X200, 1359a21). Declared before any run.

Diagnosis on 22 Dec (diag_morning.md): the M1 entry (FAST+MOM) was up at 07:07 (12750.8, 8 pips off the 12742.5 low)
and 07:57, but no BUY until 08:15 because (a) the overnight SELL stays open until an M5 close beyond the M5 200 EMA,
and (b) the context needs the M5 close beyond BOTH the M5 100 EMA (crossed 08:05) and the M5 200 EMA (crossed 08:15).

Base B: unchanged M1+M5 C1/X200.
Entry corrections (each removes one delaying condition):
  E1  context = M5 close beyond the M5 100 EMA only (the 200 requirement removed)
  E2  a qualifying opposite entry closes the open position and opens the new one (reversal on a qualifying entry)
  E3  no context (M1 FAST + MOM only)
Holding: unchanged (M5 200 EMA exit) in every variant.
Exit corrections, from existing research (structural rejection = the failed-breakout "reclaim" of a level; exhaustion
= the RSI3/Bollinger stretch then fast-EMA/MACD deterioration rule of a7b73a6, here on M5), each ADDED to the M5 200 EMA exit:
  R1  a level above a long's entry (below a short's) - daily R1 or S1 ((H+L+C)/3 pivots of the previous UTC day) -
      traded beyond by the latest or previous finished M5 candle, and the latest M5 close back inside it
  R2  as R1 with the levels R1, R2, S1, S2 and the previous UTC day's high and low
  X5  M5 exhaustion: armed once an M5 close is beyond the band with RSI3 beyond 70/30 in the trade's favour; then exit
      when M5 EMA7 crosses EMA13 against the trade and the M5 MACD histogram turns against it
Together: E1+E2 and E3+E2, each with R1, R2, X5.  15 configurations: B, E1, E2, E3, E1+E2, E3+E2, B+R1, B+R2, B+X5,
E1+E2+R1, E1+E2+R2, E1+E2+X5, E3+E2+R1, E3+E2+R2, E3+E2+X5.
Measures as 1359a21 (net marked daily, entry delay, premature exits, unnecessary trades) and increments against B.
Validation: configurations that beat B on 2024 AND are positive on 2024 are run once on 2025.
