# Build 1 acceptance — pre-registration (written 19 Dec 2026 before any run on the test period)

Delivery roadmap 19 Dec 2026, Build 1 acceptance. Research only. No profit, no trades, no thresholds added.

## What is measured
The five-scale observer (`htf_context.py`): structure per frame from existing providers (1d planner daily structure,
4h dominant_structure, 1h Market Context hourly layer, 5m strict 3/3 shape, 1w Williams W1 + P-B12 research reading)
plus price evidence: breach EPISODES on each frame's protected reference (open at first observation beyond; resolved
at the completed M5 close: failed_breach_closed_inside or breach_held_at_m5_close; or superseded by the frame's own
structure).

## Periods
- **Independent test (new):** 2 Nov 2026 00:00 UTC to 14 Nov 2026 00:00 UTC; warm-up from 26 Oct 2026. Completed
  bars only: no ticks were recorded in this period (tick store starts 14 Dec 2026). Not used in the 18 Dec study
  (diagnosis 7–18 Dec, holdout 16–27 Nov) and not looked at for this build before this file was hashed.
- **Tick demonstration (NOT independent):** 14–18 Dec 2026 with actual stored ticks, and the same period with bars
  only, to show what ticks add at identical inputs. Part of the old diagnosis period: descriptive only.
- The old diagnosis/holdout numbers are not re-run or re-reported as anything other than unchanged.

## Reference movements (retrospective, never fed to the observer)
Unchanged from the 18 Dec PREREGISTRATION.md (study.reference_pivots): 1H planner.structure.swings 1h (3/20/6),
4H planner.structure.swings 4h (3/40/6), 5M zigzag (1.5 x ATR14). Daily reference: planner.structure.swings 1d
(3/110/6), reported descriptively (few turns in two weeks).

## Metrics per scale (1h, 4h, 5m)
1. Structural reading (frame leg direction): per-leg delay minutes/pips, misses, false changes, time against move —
   study.per_leg / classify_changes / summarise, unchanged code.
2. Episodes against the frame's current leg, each judged by the reference movement at its open time:
   "already turned" (reference opposite to the leg) or "continued" (reference still the leg's way); separately for
   episodes that ended failed (closed inside) and for those held at an M5 close. Lag minutes/pips from the reference
   turn for "already turned".
3. For each reference turn: time of first episode open, first held, and the frame's structural recognition.
4. Higher vs lower: count of 1d and 1w direction changes in the window vs daily reference turns.

## Decision rule (fixed now)
At a scale, price evidence is **demonstrated useful** only if BOTH:
 (a) the share of held episodes that were "already turned" is greater than the share of failed episodes that were
     "already turned" (the held/failed split carries information), and
 (b) on more than half of the reference turns that the frame structurally recognised, a held episode came first.
Otherwise: **not demonstrated** at that scale, reported with the numbers. A faster first breach alone is never a pass.
No change of code, references or rule after the first run on the test period; defects found are reported, and any
fix is re-run and reported as such alongside the original.
