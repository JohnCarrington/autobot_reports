# Re-entry restriction + simple price/100 EMA crossover. Declared before any run (owner approval 22 Dec 2026).

A. Re-entry restriction on the base M1+M5 C1/X200 with each added exit (R1, R2, X5 as PREREG.md):
   after a trade is closed by the added (rejection or exhaustion) exit, no new entry in the same direction until an
   M5 close beyond the M5 200 EMA against that direction (long: M5 close < M5 EMA200; short: >). Everything else as before.
   Configurations: B+R1+block, B+R2+block, B+X5+block (compared with B and B+R1/R2/X5).
   Shadow accounting while a block is active (no effect on the real trades):
   - each same-direction entry the block refuses (when flat, entry rule met, no shadow already open) is simulated with the
     same exits; losing shadows = profit retained, winning shadows = continuation profit missed;
   - opposite-direction: the rule never refuses them. Opposite entries actually taken during a block, and opposite M1
     signals (FAST+MOM) refused by the existing M5 context during a block (simulated the same way, first per M5 candle
     while no opposite shadow is open), are reported.
B. Price/100 EMA crossover, no other conditions, always in the market: on each finished candle of TF in {M1, M5, H1},
   bid close > its EMA100 -> long, < -> short; reverse at the next 1m open (offer/bid). Same warm-up, flattening, marking.
Validation: as before - a configuration must beat its comparator (A: the same added exit without the block; B: zero)
and be positive on 2024 to be run on 2025.
