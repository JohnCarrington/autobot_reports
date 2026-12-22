# Beginnings and endings of substantial movements: is there a measurable advantage at the decision point?
Declared before any run, 22 Dec 2026. Research only; no strategy is built here.

Reviewed first (not repeated): 1d9da7d (11 tick features at matched 10/15-pip counter-moves inside 20-pip zigzag legs:
2025 AUC 0.48-0.56; previous-day sweep 26% vs 27%); 5578b2a (swing-break SAR); a7b73a6/1359a21/b2e2c9e/bbc1c3b (EMA
mechanisms, stopped by the owner); movement recovery 18 Dec (C no better than A/B), earlier watcher 19 Dec and validation C
20 Dec (turn confirmation lags 10-25 min / 6-13 pips); trend-only 17 Dec; structural opportunity O1 (composition, no
predictive claim); failed breakout / exhaustion / termination research 4-6 Dec (as summarised in 1d9da7d section 2).
Not reachable: the Opportunity Bot research (this host's read-only key is refused).

DATA: archived broker ticks, frozen manifest 3e51faf, CLEAN 2024 (development) and 2025 (validation, once, frozen),
excluding 14 Dec 2025 - 9 Jan 2026; contiguous segments (Saturday-only gaps bridged). Mid = (bid+ask)/2. Per-second mid
high/low/close are used for event detection; raw ticks for features, fills and outcomes.

EVENTS (causal): a directional-change tracker with threshold X in {5, 10, 15} pips on per-second mid. In a down phase it
tracks the running low L (time tL); the first second whose high reaches L + X is an UP event (the first X pips of a possible
movement up), and the phase flips; mirror for DOWN. Decision at the end of that second; entry at the next tick
(buy at the offer, sell at the bid). Used only as sampling points, not as a trading rule.
OUTCOME (hindsight label, never an input): SUCCESS = mid reaches L + 30 (origin + 30 pips) before mid goes below L
(the origin breaks); FAIL = the origin breaks first; UNRESOLVED = segment ends first.
  Random-walk benchmark for SUCCESS: (mid at entry - L) / 30 (a martingale's hitting probability).
  Executable result of the bracket: exit at the bid (buy) / offer (sell) at the first tick that resolves it, or at the
  segment's last tick.
SUBSETS: BEGINNINGS = all events. ENDINGS = events whose prior phase (previous opposite extreme to L) was >= 30 pips:
a counter-move of X pips against a substantial movement; SUCCESS there = that movement ended (30 back from its extreme
before a new extreme); FAIL = it was a pullback (new extreme).

FEATURES at the decision point (from tL to the decision second unless stated; signs so that "up" = in event direction):
 New families:
  eff     persistence: X-move / path length of the per-second mid closes
  imb     pressure: (ticks with mid up - ticks with mid down) / (both), raw ticks
  dd      smoothness / failed continuation inside the move: largest retrace from a running high during it (pips)
  retest  failed continuation before the origin: separate visits within 2 pips of L in the 30 min before tL
  brk     structural break: pips beyond the last confirmed 1-minute swing (fractal 2 each side) on the opposite side,
          confirmed before tL (positive = broken)
  rej     rejection at the origin: (close - low) / (high - low) of the 1-minute mid candle containing tL
 Reference (already tested in other forms):
  secs    seconds from tL to decision; rate  tick rate during the move / tick rate in the 30 min before tL;
  prior   size of the prior phase (pips); spread at entry
ANALYSIS: 2024: per X and subset, AUC of SUCCESS vs FAIL per feature (direction set on 2024), quintile success rates
against the benchmark, and a logistic combination (standardised, L2, as 1d9da7d) with its top-quintile threshold.
All frozen to model_2024.json before 2025 is read.
PASS (2025, frozen): AUC >= 0.60 AND executable expectancy of the top 2024-quintile events > 0 with the day-bootstrap
95% lower bound > 0. Only a PASS justifies designing a strategy (to be proposed to the owner, not built here).
Also reported: base rates against the random-walk benchmark (is there any drift at all), and how many pips/day the top
bucket would give (the ~100 net/day objective).
