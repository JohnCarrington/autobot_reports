# Projection techniques programme, stage 1: DeMark calculation methodology validated

**Date:** 15 December 2026, from about 17:15 UTC. Started early at the owner's request, relayed by the roadmap session; stage 1 needs no owner decision (methodology §11).

**Methodology:** `projection_techniques_research_methodology_20261215.md` (autobot_reports ad636a8).

**Scope:** stage 1 only. No market outcome was measured; no stage 2 table exists yet. Read-only; no AutoBot change.

**Data:** 5-minute GBPUSD, 1 Jan 2024 – 11 Dec 2026, 213,266 candles, bid (primary) and mid.

**Compute:** every run went through a `systemd-run` unit named `accel-proj-*`, with MemoryMax 600–1,200 MB, nice 19 and ionice idle, one at a time. The longest run was 8 minutes. These ran alongside lane A and the LSR/range run; at least 1.85 GB stayed available throughout.

**Files:** `~/research/projection_techniques_20261215/stage1/`:
- `data.py`: loader
- `td_indep.py`: the independent implementation
- `crosscheck.py`, `refcases.py`, `causality.py`, `sensitivity.py`
- the matching `*_output.*` files

The reference implementation is `td.py` (5 Dec DeMark study, frozen 1dc1fb0), unchanged.

## Result

The reference implementation **passes all four checks**. It is accepted as the stage 2 calculation engine.

Stage 1 found three things that stage 2 must handle. Each is proposed as a protocol amendment in section 6, fixed before any outcome is looked at:
1. **One rule ambiguity:** deferred perfection of a setup that a newer one has already superseded.
2. **Countdown 13s are very sensitive to price basis and to the H4 grid.** Setup 9s are much less so.
3. **Large data holes in 2026,** the holdout period.

## 1. Independent second implementation (check 1)

**How it was built:**
- A separate agent wrote `td_indep.py` from the rule text only: setup, flip, perfection, deferred perfection, TDST, setup and countdown risk levels, countdown, bar-13 deferral, both cancellations, ratio and 18-bar recycle.
- It was instructed not to read `td.py` or any other DeMark code on the machine.
- It has its own synthetic tests: a 9 and a 13, a mirror test, a deferred 13, deferred perfection, a pending perfection ended by an opposite flip, and both cancellations.

**Comparison:** event for event (kind, side, bar, start, perfection flag, risk and TDST to 0.01, deferral count, the reference setup, and the cancel or recycle reason), on all 5 timeframes.

| Data | Events compared (5 timeframes) | Disagreements |
|---|---|---|
| Bid 2024 | 5,814 | 0 |
| Bid 2025 | 5,775 | **1** (M15, see below) |
| Bid 2026 | 4,851 | 0 |
| Mid 2026 | 4,799 | 0 |
| **Total** | **21,239** | **1** |

**The first comparison run also showed one M5 "disagreement" that was a fault in my comparison script.** It read the "18" in the reason text "size ratio 1.18" as an 18-bar recycle. Both implementations had recorded a ratio recycle. The comparison script was fixed and every row re-run.

### The one real disagreement: deferred perfection of a superseded setup

- **Bars:** M15 bid, 26 Nov 2025, bar starts.
- **What happened:**
  - A sell setup 9 completed at 16:30, unperfected; it needed a high of 13238.1 or more.
  - A **new** sell setup 9 completed at 19:45, perfected at once.
  - At 20:15 the high reached 13241.4.
- **How the two implementations differ:**
  - `td.py` still reports the **old** 16:30 setup as perfected later.
  - `td_indep.py` lets the newer setup supersede the pending one, so it reports nothing.
- **The source rules are silent** on this case. It occurred once in 3 years × 5 timeframes.
- **Treatment:** see amendment A1.

## 2. Hand-worked reference cases (check 2)

- **How the cases were chosen:** each is the **first** 2025 occurrence of its event type on H1 bid, found by automatic search. No case was chosen for its result.
- **How they were checked:** rule by rule, directly from the raw bars, using no `td.py` state. The full bar tables are in `stage1/refcases_output.md`.

| Case (H1 bid, bar start UTC) | Checked | Result |
|---|---|---|
| Sell setup 9, perfected: 2 Jan 20:00 → 3 Jan 04:00 | flip, nine closes vs four earlier, perfection (bars 8/9 vs 6/7), TDST 12368.5, risk 12400.8 | ✓ |
| Buy setup 9, unperfected (7 Jan 11:00 → 19:00), perfected later at 20:00 | as above; first later low ≤ 12483.1 = 20:00 | ✓ |
| Sell countdown 13 with one deferral, 21 Jan 16:00 | the 13 qualifying bars listed; bar 13 high 12331.6 ≥ CD8 close 12327.6; no TDST cancel or opposite 9 in between; risk 12442.0 | ✓ |
| TDST cancellation, sell countdown, 7 Jan 16:00 | true high 12504.3 < TDST 12505.9 | ✓ |
| Ratio recycle, buy, 10 Jan 21:00 | size 130.2 / 127.0 = 1.025, inside [1.0, 1.618) | ✓ |
| 15 Dec 2026 H4 buy setup 9 (mid, from the reference-forecast study) | the bar-by-bar table in that report | ✓ |

## 3. Causality (check 3)

**Test:** the state and the events at bar *i* must be identical whether the series ends at *i* or continues. Run on Q1 2026, bid, full state including running risk levels.

| TF | Bars | Cut points | Mismatches |
|---|---|---|---|
| M5 | 13,671 | 1,000 | 0 |
| M15 | 4,558 | 1,000 | 0 |
| M30 | 2,279 | 1,000 | 0 |
| H1 | 1,140 | 1,000 | 0 |
| H4 | 295 | 274 (every eligible bar) | 0 |

**Result:** no look-ahead.

## 4. Price-basis and H4-grid sensitivity (check 4)

### Bid vs mid, 2024 – 11 Dec 2026

**Measure:** the share of bid events that have a mid event of the same kind and side.

| TF | Setup 9: same bar / within 1 bar | Countdown 13: same bar / within 1 bar |
|---|---|---|
| M5 | 93% / 94% | 75% / 81% |
| M15 | 89% / 91% | **53% / 66%** |
| M30 | 84% / 87% | **40% / 55%** |
| H1 | 84% / 89% | **46% / 62%** |
| H4 | 99% / 99% | 74% / 89% |

### H4 grid: UTC (00/04/…) vs 22:00-UTC (02/06/…), bid

| Event | UTC grid | 22:00 grid | Matched within 4 h | Matched within 8 h |
|---|---|---|---|---|
| Setup 9 | 124 | 111 | 51% | 61% |
| Countdown 13 | 38 | 36 | **8%** | **18%** |

**What this means:**
- **Setup 9s are robust to the price basis.** On H4 they are only moderately robust to the bar grid.
- **The exact countdown 13 is not robust.**
  - A half-spread difference in prices (bid vs mid) moves about half of all M15–H1 13s to another bar, or removes them.
  - A two-hour shift in the H4 grid gives almost entirely different 13s.
  - This is expected from the mechanics: a 13 depends on 13 separate close-vs-low comparisons and on the bar-8 close.
  - Two charting platforms (different feed or server time) will therefore often disagree on where a 13 is. That is consistent with the 15 Dec finding that the external analyst's H4 9 appears only on the UTC grid.
- **Consequence for stage 2:** a finding about 13s that holds on bid but not on mid would describe our feed, not the technique. See amendment A3.

## 5. Data holes

**Weekday gaps in the 5-minute data, weekends excluded:**
- 2024: 27 gaps, 579 candles missing.
- 2025: 25 gaps, 513 candles missing.
- **2026: 135 gaps, 14,266 candles missing.**

**The large 2026 holes:**
- **28 Feb – 22 Mar 2026** (about 3 weeks). This falls between the end of the vendor archive and the start of the broker's own data. No store on this host covers it.
- 10–14 Jul, 14–18 May, 22–25 May, 5–8 Jun, 18–21 Sep, 27–30 Mar and 9–12 Oct 2026, each of 2½–4 days.

**Small gaps:** 139 of the 187 gaps are 15 minutes or shorter.

**Why it matters:** concatenating bars across a hole would compare closes days or weeks apart. That creates artificial setups and countdowns, and outcomes measured across the hole.

## 6. Proposed protocol amendments (before stage 2; no outcome has been examined)

**A1. Superseded deferred perfection.** In stage 2, a deferred perfection counts only if its setup is still the latest same-side setup 9. This is the `td_indep.py` reading. `td.py` itself stays unchanged and frozen; the filter is applied in the analysis. It affects 1 event in the history.

**A2. Data holes.**
- On each timeframe, an event is **excluded** if the bars it depends on span a weekday data hole longer than one bar of that timeframe. That covers the setup bars, or the countdown from bar 1 to 13.
- The same applies to an event whose outcome horizon (12 bars) crosses such a hole.
- Weekend closures are not holes.
- The number of events excluded is reported per period.
- The one-bar limit follows from the timeframe itself; it is not tuned.

**A3. Robustness for countdown-13 results.** A stage 2 finding involving a countdown 13 is reported as robust only if its effect has the **same sign on mid prices**, and, for H4, **on the 22:00-UTC grid**. Otherwise it is reported as feed-specific.
- Setup 9 findings get the same check reported, but it is not a pass condition, because setup 9 timing is largely shared across bases.
- This makes the criterion stricter. It does not select a basis.

A1 to A3 are added to the decisions in methodology §11 for the owner's approval. **Approved explicitly by the owner on the evening of 15 Dec 2026** (recorded 16 Dec; not to be reopened).

## 7. Next

- **Stage 2 and later** wait for the owner's decisions (§11 plus A1–A3). *16 Dec: all approved (§11 on 15 Dec, A1–A3 on the evening of 15 Dec); stage 2 resumes at the earliest available slot.*
- **The heavy precompute** (DeMark events on all timeframes, analyser states, planner zones, swings, MACD/BB/failed-breakout flags) is ready to write. It starts when a heavy slot is free under the accelerated plan, under the same guards.
- **Only development-period outcomes** will be read before the frozen hypothesis list is committed.
