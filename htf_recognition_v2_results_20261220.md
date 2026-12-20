# Weekly and daily recognition test v2: results

20 December 2026. Research only. Nothing on the live bot was changed.

**Bottom line: no reader is validated on daily, and none is dominant on weekly.** Under the pre-registered pass rule, no reader passes over any other reader in any block.

## What was run

- **Pre-registration:**
  - `htf_recognition_prereg_v2_20261220.md`, frozen file sha256 **a72e197eabfdc1ae27e874d0cada970140c12484cecec31416ae2d58addcc755**, branch commit 25cd12a.
  - Addendum giving the archive's identity: sha256 51bec814…, commit ff4cd9d.
  - Both were pushed before any archive content was read.
- **Scorer:** `htf_prereg_v2.py`, sha256 ad7c1cc0…, unchanged.
- **Archive:** `GBPUSD_H4_C3_Combined_Trend_20261219.zip`, sha256 7bb4e2f6f359d1679ca0fa2dd7e35cc6df3c6a2684c16bc40f3015f3b4af1a90, 119 entries. Only the structural `input/` files were read.
- **Excluded:** no `results*/`, equity, monthly, summary, campaigns, guard-decision, accounting, trial or log file was opened. No figure from them is used.

## Verification: passed

1. **Archive hash lists.** The archive's own `SHA256SUMS` and `frozen_inputs.sha256` list all 9 files used, and every hash matches.
2. **Recorded results.** The files were checked against `movement_delivery_htf_build/validation/historical_recognition.json`.
   - The H4 input hashes match.
   - The bar counts match: 3472 development and 813 later.
   - The native C1 states match.
   - The C1 reference metrics match:
     - development: labelled 3380, agreement 60.09%, 12 of 13 exact, median 18.33 d;
     - later: labelled 768, agreement 68.1%, 3 of 4 exact, median 14.67 d.

## Scoring setup

- **Daily scoring period:** from the end of warm-up (4 Dec 2024) to 2 Mar 2026.
  - The primary block excludes 6 Jan – 1 Apr 2025, which was v1's harness debug period.
- **Daily reference:** label set A, the development turns.
- **Weekly reference:** the W2 zigzag. It is **not independent** of the P readers.
- **Readers:**
  - P-found: the planner's latest-swing protection, with the swing list as found.
  - P-alt: the same, with the swing list alternated.
  - C1: protection at the campaign origin.
- The scoring run took 31 seconds at nice 19 (19:37 UTC).

## Results

"Rec" counts turns recognised by a change in reading plus turns where the reading already pointed the new way (carried in). Delays are medians over turns recognised by a change. Time shares are with / against / unresolved.

| Block | Reader | Turns | Rec (carried in) | Missed (censored) | Median delay | False changes | Time with / against / unresolved |
|---|---|---:|---|---|---|---:|---|
| daily-primary | P-found | 5 | 3 (0) | 2 (1) | 27.5 d / +364 p | 1 | 0.50 / 0.32 / 0.18 |
| | P-alt | 5 | 3 (0) | 2 (1) | 27.5 d / +364 p | 2 | 0.46 / 0.24 / 0.30 |
| | C1 | 5 | 2 (2) | 3 (1) | none | 0 | 0.66 / 0.34 / 0.00 |
| daily-secondary (debug-exposed) | P-found | 6 | 4 (0) | 2 (1) | 25.9 d / +349 p | 2 | 0.40 / 0.29 / 0.31 |
| | P-alt | 6 | 4 (0) | 2 (1) | 29.4 d / +396 p | 4 | 0.35 / 0.26 / 0.39 |
| | C1 | 6 | 3 (2) | 3 (1) | 31.3 d / +465 p | 0 | 0.65 / 0.27 / 0.08 |
| weekly-primary (not independent) | P-found | 6 | 4 (1) | 2 (1) | 70.0 d / +514 p | 0 | 0.40 / 0.43 / 0.17 |
| | P-alt | 6 | 4 (1) | 2 (1) | 70.0 d / +514 p | 0 | 0.35 / 0.43 / 0.22 |
| | C1 | 6 | 3 (3) | 3 (1) | none | 0 | 0.74 / 0.26 / 0.00 |
| weekly-secondary (not independent, debug-exposed) | P-found | 9 | 7 (1) | 2 (1) | 59.5 d / +519 p | 0 | 0.44 / 0.31 / 0.25 |
| | P-alt | 9 | 6 (1) | 3 (1) | 70.0 d / +514 p | 1 | 0.38 / 0.29 / 0.33 |
| | C1 | 9 | 4 (4) | 5 (1) | none | 0 | 0.63 / 0.37 / 0.00 |

**Why no reader passes over another in daily-primary:**

| Comparison | Fails on |
|---|---|
| P-found over C1 | More false changes (1 against 0) and a larger unresolved share |
| C1 over P-found | More misses, no change-recognised delay, and a larger share against |
| P-found over P-alt | Equal delay, so not strictly lower, and a larger share against |
| P-alt over P-found | Equal delay, more false changes, and a larger unresolved share |

## Daily turns (label set A, primary block)

| Turn | Direction | P-found / P-alt | C1 | Evidence |
|---|---|---|---|---|
| 1 Jul 2025 | Down | Read down after 27.5 d (+429 p) | Missed: still in the up campaign started Feb 2025 | |
| 1 Aug 2025 | Up | **Missed**: read down from 28 Jul to 15 Sep; the window ended 17 Sep | Carried in, only because its Feb 2025 up campaign was still running | |
| 17 Sep 2025 | Down | Read down after 18.1 d (+292 p) | Missed | W3 on the turn's pivot known only on 1 Jan 2026 |
| 5 Nov 2025 | Up | Read up after 43.0 d (+364 p) | Carried in (same stale campaign) | |
| 27 Jan 2026 | Down | Missed; censored at the period end. P read down on 9 Mar. | Missed; censored. C1 read down on 2 Mar, just after the window. | |

**C1's daily record in this period is one up campaign**, from 14 Feb 2025 to 2 Mar 2026. Its carried-in "recognitions" are lag, not recognition. It missed every down turn inside the window.

**The P readers read every down turn that falls fully inside the window, but 18–43 days late.** They missed the August 2025 up turn.

## Weekly (W2 reference, not independent)

| Turn | P readers | C1 |
|---|---|---|
| 17 Jan 2025 | Read after 70 d (P-found) and 91 d (P-alt) | Carried in, single campaign |
| 4 Jul 2025 | Read after 28 d | Missed |
| 1 Aug 2025 | Missed | Carried in, single campaign |
| 19 Sep 2025 | Carried in | Missed |
| 7 Nov 2025 | Read after 70 d | Carried in, single campaign |
| 30 Jan 2026 | Missed; censored | Missed; censored |

## Owner options left open (not chosen here)

1. **An absolute bar.** The pre-registered rule only compares readers with each other. Whether a reader must also clear a fixed level is open: for example, recognising every turn, a maximum delay, or no carried-in credit when the campaign is older than the turn. No number is set.
2. **Censored turns.** Whether they count as misses (the scorer counts them as missed and flags them).
3. **Ties in median delay.** Under the current rule a tie fails: P-found and P-alt are equal on daily-primary.
4. **Carried-in credit for C1.** Whether to keep it, given that its single 2025 campaign earns recognitions without recognising anything.
5. **The weekly reference.** It remains not independent. It needs either an owner-chosen rank (W2 or W3) or labels that do not yet exist.
6. **The diagnosis options carried over unresolved:** the choices on protection (latest swing or campaign origin) and on the swing list (as found or alternating). Neither is settled by this test. P-found and P-alt differ mainly in false changes and in time unresolved.

## Files

- Branch `research/htf-recognition-diagnosis-20261220`, folder `research/movement_recovery/`:
  - `out/htf_prereg_v2/htf_prereg_v2_results.json`
  - `out/htf_prereg_v2/archive_verification.json`
  - `out/htf_prereg_v2/provenance.json`
- The extracted structural inputs are in `input_htf_v2/`. They are not committed, and neither is the archive.
