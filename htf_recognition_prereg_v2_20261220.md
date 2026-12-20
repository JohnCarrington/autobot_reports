# Weekly and daily recognition test v2: pre-registration (copy)

This is a copy of `research/movement_recovery/PREREGISTRATION_HTF_VALIDATION_V2.md` on the branch `research/htf-recognition-diagnosis-20261220` (AutoBot repository). The frozen file's sha256 is **a72e197eabfdc1ae27e874d0cada970140c12484cecec31416ae2d58addcc755**, and the scorer `htf_prereg_v2.py` has sha256 ad7c1cc0d2e9e04678ec318d7275eaf684a3edd0fdcf42e5a0cda9f0b0e6ff8d. The frozen text follows unchanged.

---

# Weekly and daily recognition test v2: pre-registration

Written on Sunday 20 December 2026, about 19:00 UTC, by Claude, before the archive was opened. The archive was not on the server when this was written.

The owner approved this test on 20 Dec 2026, saying: "Use the structural recognition research only, not the rejected profitability or trade-management research."

The test follows the diagnosis `htf_recognition_diagnosis_20261220.md`, section 8. That report presents options; this file does not choose between them. Where the owner's options differ, each option is run as a separate, labelled reader or block.

## Rules

- No new threshold, parameter or rank cut-off is used. Every rule and setting comes from existing code or from v1 (`PREREGISTRATION_HTF_VALIDATION.md`).
- This is not a re-run of v1. The v1 result still stands: not validated.
- Nothing will be scored until the archive is present at `/home/autobot/research/inbox/GBPUSD_H4_C3_Combined_Trend_20261219.zip` and has passed the verification in section 2.
- Research only. Nothing about STP, trading rules, admission or production changes. The superseded Slow Grind hourly admission gate is not involved.

## 1. Readers

All readers see the same broker weekly and daily candles at the same availability times as v1. They are scored side by side. None of them is the primary reader.

- **P-found.** Latest-swing protection from the planner.
  - Uses `protected_context.ProtectedSequence` unchanged, with the swing list as found: planner swings, 3/110/6 on daily; Williams W1 on weekly.
  - Uses P-B12 and P-B10/P-B11.
  - This is v1's S. Its timelines reproduce v1's stored timelines exactly (`selfcheck`, done before any reference existed).
- **P-alt.** The same provider, with the swing list alternated before P-B12.
  - When two swings of the same kind come in a row, the more extreme one is kept; on a tie, the earlier one.
  - This is v1's existing reference alternation rule.
  - It exists because the evidence cannot decide whether the swing list should be "as found" or "alternating" (diagnosis option 4). Both are run and labelled.
- **C1.** The native C1 campaign direction from the engine on the same candles.
  - Protection is the campaign origin, with the prior campaign restored on a failed turn.
  - C1 has no swing-list variant: it uses its own W1 ladder.
- **Evidence only, never a reader:** the W1, W2 and W3 promotions of the turn's own pivot on that scale.

## 2. Archive: structural files only, verified before scoring

Only members under `input/` whose base name matches the pattern below are read. They are read into memory. Nothing is extracted and nothing is executed.

```
^(development|later|november_mid)(_h4|_reference|_expected_bars|_expected_events)?\.csv$
```

Every other member is listed by name and never opened. That covers any profitability, trade-management, trade-replay, strategy or results file.

Verification compares the archive against `autobot_reports/movement_delivery_htf_build/validation/historical_recognition.json`, for both the development and the later block. All four checks must hold:

1. The sha256 of `<block>_h4.csv` equals the recorded `input_sha256`.
2. The number of bars equals the recorded `archive_bars` (3472 for development, 813 for later).
3. Native C1 (c1.py sha 3e7aafc4…) replayed on those bars gives the recorded C1 states: time, direction, reason, origin time and origin value.
4. The C1 reference metrics, computed with an exact copy of the build's `validate_history.metrics`, equal the recorded values:
   - development: labelled 3380, agreement 60.09%, exact matches 12 of 13, median 18.33 d;
   - later: labelled 768, agreement 68.1%, exact matches 3 of 4, median 14.67 d.

If any check fails, nothing is scored and the failure is reported.

## 3. References (retrospective; never an input to any reader)

**Daily: label set A.** These are the rows of `development_reference.csv`.
- A **turn** is `start_h4_end_utc`, with direction `direction`.
- The **origin price** is the low (UP) or high (DOWN) of the archive's H4 bar ending at the turn.
  - These are vendor prices, the label's own.
  - The reading's price is the broker close, so the difference between vendor and broker prices is included in the pip figures. This is disclosed, not repaired.
- These labels were made outside this project and are independent of the planner rule.
- They are **not independent of C1**: they were C1's development labels.
- They were also used on 19 Dec to score the weekly and daily candidates on vendor-mid UTC aggregates (8/13 and 9/13). This is a **re-use of labels**, now on broker candles with a new scoring window. It is not a fresh holdout.
- The later block (Mar–Oct 2026) is **not used**: it overlaps D-A and D-B.

**Weekly: NOT INDEPENDENT.** No independent weekly label exists.
- The reference is the Williams W2 zigzag: `SwingLedger` rank ≥ 2, alternated, built in hindsight on all stored broker weekly candles.
- A **turn** is the pivot candle's end. A low gives up; a high gives down. The origin is the pivot price.
- It comes from the same Williams family as P-found's and P-alt's weekly W1 swings. Every weekly result is labelled "not independent".

## 4. Periods and exclusions

**Excluded because they were already scored for the shared reader in v1:**
- D-A: 2 Mar – 29 Jun 2026.
- D-B: 29 Jun – 30 Oct 2026, 22:00.
- W-A: 2023.
- W-B: 1 Mar – 30 Oct 2026, 22:00.

**Daily**
- The scoring period runs from the end of warm-up to 2 Mar 2026, 00:00 UTC (exclusive).
- Warm-up ends at the first availability time at which both P readers' observed sequence is not "unknown". This rule uses the data, not a number. The store begins on 7 Nov 2024.
- **Primary block:** excludes turns, changes and time inside 6 Jan – 1 Apr 2025. That was v1's daily harness debug period, in which S output was viewed.
- **Secondary block:** includes that period, labelled "debug-exposed".

**Weekly**
- **Primary block:** 1 Jan 2025 – 1 Mar 2026. 2024 is excluded because it was v1's weekly harness debug period.
- **Secondary block:** 1 Jan 2024 – 1 Mar 2026, labelled "debug-exposed".

**Disclosed exposure, not excluded**
- The diagnosis of 20 Dec printed P-found decisions for this period: all of its unresolved intervals, and the daily decisions from 10 Dec 2025 to 20 Mar 2026.
- No reader is changed because of this, and no parameter exists to change.
- Label set A has not been seen.

## 5. Scoring window and measures, per reader and per block

**Recognition**
- **Window:** from a turn to the next turn of the same reference. It is truncated at the end of the period, and truncated turns are flagged "censored". For the final reference row, the window ends at the row's `end_h4_end_utc`, or at the period end if that is earlier.
- A turn is **recognised** if the reading equals its direction at the turn (carried in), or changes into that direction inside the window. Otherwise it is **missed**.

**Delay** (for recognitions by a change)
- Calendar days and pips from the turn to the availability time of the change. Pips = broker close of the triggering candle − origin, signed in the turn's direction.
- Market minutes are also reported, as in v1.
- The median is taken over the turns recognised by a change.

**Direction changes** (as in v1)
- Changes into up or down inside the scored span are counted as **with**, **early** or **false**:
  - with: the change matches the turn in force;
  - early: the change is held until a turn of that direction starts;
  - false: anything else.
- Changes into unresolved are counted separately.

**Time**
- Shares of market minutes in the scored span (from the first scored turn to the period end, minus any excluded interval) spent with, against, and unresolved relative to the turn in force.

**Evidence**
- The W1, W2 and W3 promotion times of each turn's pivot on that scale.

## 6. Pass rule (no numeric bar)

In one block, reader X **passes over** reader Y only if all of the following hold:
- **misses:** X has no more misses than Y;
- **delay:** X's median delay is strictly lower in days **and** in pips;
- **false changes:** X has no more false changes than Y;
- **time against:** X's share is not larger than Y's;
- **time unresolved:** X's share is not larger than Y's.

As in v1, a missing median cannot be lower unless the comparator also has none.

The outcome is reported for every block:
- **Daily:** a reader is **validated** if it passes over both other readers in the **daily-primary** block. The daily-secondary result is reported alongside.
- **Weekly:** the corresponding outcome is reported only as "dominant against a not-independent reference". It is never "validated".

**Options left to the owner, not chosen here:**
- whether a reader must also clear an absolute level, for example recognising every turn, or a maximum delay;
- whether censored turns count as missed (they are reported both in the count and as "censored");
- whether ties in median delay should pass.

No number is set for any of these.

## 7. Code (sha256 at freeze)

The scorer is `htf_prereg_v2.py`, at the sha below; its synthetic tests are in `test_htf_prereg_v2.py`. Everything else is unchanged from v1: `htf_validation.py`, `protected_context.py`, `recognition_context.py`, `swing_ledger.py`, `c1.py`, `movement.py`, `broker_feed.py`, `planner/structure.py` and `levels/rules.py` all match v1's sha.

| File | sha256 |
|---|---|
| htf_prereg_v2.py | ad7c1cc0d2e9e04678ec318d7275eaf684a3edd0fdcf42e5a0cda9f0b0e6ff8d |
| test_htf_prereg_v2.py | 4116cfce774d681aead18ca1c5a06c81eaed82c8a8d87d2485fbb1f3265ffa3d |
| htf_context.py | 1908d4cb2a3316b9a1cd3eaa805f37cc99412b973d29d0c7cb5b93e1ae9574ac |
| adapters.py | 709b71603e0121d52fbad6dac2553082b620c4a3283b89b6be598ddf100bfb96 |

Two files have hashes that differ from v1's pre-registration list:
- `adapters.py` changed between v1's hashing and v1's results commit (1eb0f30), and is unchanged since then.
- `htf_context.py` was changed later, in b329841, for the hourly Breakout parity only.

The readers are nonetheless unchanged: `selfcheck` (`out/htf_prereg_v2/selfcheck.json`) shows that P-found and C1 reproduce v1's stored weekly and daily timelines exactly.

**Commands** (run in `research/movement_recovery`, at nice 19 and ionice idle, one process; this is a light job of about one minute):

```
python -I -B htf_prereg_v2.py verify ZIP out/htf_prereg_v2
python -I -B htf_prereg_v2.py score  ZIP out/htf_prereg_v2
```

The commit and this file's sha256 are recorded in `out/htf_prereg_v2/PREREG_SHA256` and in the reports copy.

---

## Addendum (frozen before any archive file content was read)

This is a copy of `PREREGISTRATION_HTF_VALIDATION_V2_ADDENDUM.md`, sha256 51bec81491425bf1693378c14c3cf60f0f4e5c90a2a6f3049079490e2c452d5d. The pre-registration is at commit 25cd12a.


Written 20 Dec 2026 at about 19:05 UTC.

When this addendum was written, the only thing read from the archive was the list of member names. No label, price or provenance file had been opened. The frozen pre-registration (sha256 a72e197eabfdc1ae27e874d0cada970140c12484cecec31416ae2d58addcc755) and the scorer `htf_prereg_v2.py` (ad7c1cc0…) are unchanged.

## The archive

- Path: `/home/autobot/research/inbox/GBPUSD_H4_C3_Combined_Trend_20261219.zip`.
- sha256: **7bb4e2f6f359d1679ca0fa2dd7e35cc6df3c6a2684c16bc40f3015f3b4af1a90**, with 119 entries.
- It was retrieved by the coordinator from AutoBot branch `transfer-htf-c3-20261220`. That branch has not been merged.

## Members the frozen scorer reads

These are the `input/` names that match the frozen pattern. They are read into memory only.

- **Labels:**
  - `development_reference.csv` and `later_reference.csv`;
  - `development_expected_bars.csv` and `later_expected_bars.csv`;
  - `development_expected_events.csv` and `later_expected_events.csv`.
- **Price bars, structural input:** `development_h4.csv`, `later_h4.csv` and `november_mid.csv`.
  - The `*_h4.csv` files are needed for the hash, bar-count and C1 replay checks, and for origin prices.
  - `november_mid.csv` matches the pattern but is not used by any measure.

Every other member is never opened by the scorer. Among them:
- the excluded profitability and trade-management material (equity, monthly, summary, campaigns, guard_decisions, accounting, trial, `*.log`, and every `results*/` folder);
- `reference_labels.json`, `*_opening_times.csv`, `ig_h4.json`, and the `november_buy` and `november_sell` files.

## Added provenance step (the coordinator's order, 20 Dec)

This step runs before verification and scoring, using `htf_prereg_v2_provenance.py`.

1. **Hash check.** For each member the scorer uses, its sha256 is compared with its entry in the archive's `c3_combination/SHA256SUMS` and `c3_combination/frozen_inputs.sha256`, where it is listed there. Entries for any other member are not checked: those members are not used.
2. **Extraction.** The used members are extracted, untracked, to `research/movement_recovery/input_htf_v2/`. The archive and the extracted files are not committed.

If a listed hash does not match, nothing is scored.

The verification in section 2 of the pre-registration and the scoring then run exactly as frozen.
