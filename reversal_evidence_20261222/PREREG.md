# Pre-registration: pullback vs reversal at matched depth (written before any result, 22 Dec 2026)

Not repeated (already done, no separation found): analyser end calls, 100 EMA, RSI3, MACD tiring, time, trend size
(trend_exhaustion 4 Dec, candles); TD Sequential/Combo (4 Dec); failed breakout / reclaim (4 Dec, candles, except
the PDHL "weak lead", post-hoc only, tested here properly out of sample); termination model families (6 Dec; owner:
no further historical runs of that model, so it is NOT re-run here). Swing-break stop-and-reverse (22 Dec, 5578b2a) and
the six stop-and-reverse mechanisms of the peer session are not repeated.

New here: features only ticks can show, measured at a MATCHED retracement depth, on the archived broker ticks.

Events (causal): a running zigzag on mid ticks with the existing 20-pip reversal (trend_only_results section 2). While a
leg is in progress with extreme E, the first moment price is D pips back from E is an event (re-armed at each new
extreme). D = 10 (primary; the 10-15 pip window named as the open problem in 5578b2a) and D = 15 (robustness).
Label (hindsight, never an input): REVERSAL = price reaches 20 back from E before exceeding E, and the opposite leg
that follows is sustained (>= 30 pips, >= 30 min); PULLBACK = price exceeds E before 20 back; OTHER = turn confirmed
but the opposite leg is not sustained.

Features at the event (causal only): leg length; leg duration; seconds from E to the event; counter-move speed relative
to the leg's average speed; tick rate in the counter-move relative to the last 30 min of the leg; approach speed in
the 15 min into E relative to the leg's average; spread at the event relative to the day's median so far; E beyond the
previous UTC day's high/low (overshoot, pips) and whether price is back inside; distance of E to the nearest classic
daily pivot level (P, R1, S1, R2, S2 from the previous UTC day); hour of day; day range so far relative to the
previous 10 days' average range.

Development: 2024 CLEAN days. Validation: 2025 CLEAN days (excluding 14 Dec 2025 - 9 Jan 2026), run once, frozen.
A feature (or the 2024-fitted logistic combination of all of them) is USEFUL only if, on 2025, REVERSAL vs PULLBACK
AUC >= 0.60 in the same direction as 2024. Only then is a trading mechanism built; its entry rule and threshold are
taken from 2024 only, and it is replayed on 22 Dec ticks and on 2025 ticks once.
