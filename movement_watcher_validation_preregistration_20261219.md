# Price-watcher references: pre-registration of the independent validation

Frozen on 19 Dec 2026 before any run on the periods below. Owner, 19 Dec 2026: *"Complete the independent validation of
the earlier price-watcher references. Do not optimise thresholds retrospectively or treat every local reversal as a
higher-timeframe trend change."*

## What is being validated

The finding in `movement_earlier_watcher_20261219.md` (14–18 Dec ticks, not independent): on the 5-minute frame,
watching the latest swing point on the frame's own bars, instead of the leg's protected (last confirmed) swing, gave
earlier signals without more false ones. Five variants beat today's reference on all three measures at once:
- latest swing point, K = 1, 2 or 3, held for 60 seconds;
- latest swing point, K = 1 or 2, at the 5-minute close.

Since then, one candidate family has been added. It needs no number:
- **Williams W1 / W2**: the latest swing of the leg's opposing side, known at rank ≥ 1 or ≥ 2 on the frame's own
  bars after the leg's origin. It comes from the supplied research ledger (`h4_research_review/comparison/
  swing_ledger.py`, strict mother-bar W1 with W2 promotions), unchanged. The two ranks are the ledger's own, not tuned
  numbers.
- This family was added after the 14–18 Dec run. Apart from a 5-hour smoke check (14 Dec 08:40–14:00), it has **not**
  been scored on 14–18 Dec.

## Frozen

- **Code** (sha256):
  - `earlier_watch.py` 8b7f9292eeae4457…
  - `htf_context.py` d5b1ce7f28e4b232… (Build 1, unchanged)
  - `study.py` 4877bab77b74f896… (reference movements and scorer, unchanged)
  - `swing_ledger.py` 11ce946d1a8168ef…
- **Candidates:** every candidate in the code, with no selection:
  - protected;
  - latest swing point, K = 1, 2, 3;
  - pull-back share, F = 0.236, 0.382, 0.5, 0.618, 0.786;
  - Williams, rank 1, 2;
  - each counted at the 5-minute close or held for T = 0, 60, 300 s;
  - the lower-frame flip.
- **Reference movements and measures:** unchanged from Build 1. Turns are the 5-minute zigzag, the 1-hour 3/20/6 and
  the 4-hour 3/40/6. The measures are signals, after a real turn versus false, turns caught, and median delay from the
  turn in minutes and pips.
- **Pass test (no new number):** a candidate *holds up* on a frame if, in the unseen period, it beats today's watcher
  (protected, 5-minute close) on all three measures at once:
  - turns caught ≥ today's;
  - median delay in minutes ≤ today's, and in pips ≤ today's;
  - share of signals after a real turn ≥ today's.
  - Every candidate is reported, passing or not. Nothing is selected; the owner chooses.
- **Not a trend call:** a 5-minute signal is scored only against 5-minute turns, and a 1-hour signal against 1-hour
  turns. No signal is read as a higher-timeframe change.

## Periods

**A. Bars: 26 Oct 00:00 – 30 Oct 22:00 UTC 2026.**
- This is the only stored 5-minute week that no movement-recognition study has used. The others are taken:
  - the 18 Dec study: 7–18 Dec and 16–27 Nov;
  - Build 1: 2–13 Nov, 30 Nov–4 Dec and 14–18 Dec.
- The 5-minute store begins on 25 Oct, so warm-up is whatever stored history precedes 26 Oct. Warm-up is short, and
  the report will show each frame's first established leg.
- No ticks exist for this week. Price is the 5-minute close only, so the hold-time variants (T) cannot be judged here.
  They are reported, but marked as not evaluable on bars. Only the 5-minute-close variants are judged in A.

**B. Ticks: the first five complete trading days recorded after this file is committed**, 20 Dec 22:00 onwards (the
live service records broker ticks as it always does; nothing is added to it).
- This is the only genuinely unseen tick period that can exist. Every candidate, including the hold times, is judged
  here.
- Run after the fifth day closes, outside market hours, detached at lowest priority.

Nothing here reaches the live bot.
