# Weekly and daily recognition: why the pre-registered validation failed (diagnosis)

20 December 2026. Research only, on stored candles. Nothing was changed on the live bot.

## Status and limits

The owner's instruction (20 Dec 2026): "Investigate why weekly and daily recognition failed, specifically distinguishing dominant trend reversals from minor swings and corrections. Refer back to the independent higher-timeframe research. Do not introduce arbitrary thresholds or reinstate the superseded Slow Grind hourly admission gate."

- **This is a diagnosis.** The pre-registered result (`PREREGISTRATION_HTF_VALIDATION.md`, sha 02cac122…) still stands: weekly and daily are not validated. Nothing was re-tuned.
- **Every count on a subset of legs is post hoc.** The pre-registration did not plan these subsets.
- **No new threshold, parameter or rank cut-off.** Legs are classified using existing definitions only:
  - the planner P-B12 sequence and the P-B10/P-B11 close rule (1 close at least 3 pips beyond);
  - the approved daily swing rule (3/110/6);
  - Williams W1/W2/W3 ranks from `SwingLedger`;
  - the native C1 F1/F2 events and campaign origins.
- **The reversal-extent model from the termination study is not used.** It exists only at 1h/4h. It has no daily or weekly implementation.
- **The Slow Grind hourly admission gate is not involved.** No admission use is proposed.

## Answer in brief

1. **Most of the "failure" is the reference, not the reader.**
   - The reference scores every swing leg as a trend change:
     - daily, every 110-pip planner swing (alternated);
     - weekly, every W1 pivot (alternated).
   - Of the 30 legs the shared reading missed in the four blocks, between 5 and 8 are dominant reversals, depending on the lens.
   - The rest are:
     - corrections and minor swings that a dominant-trend reader should not flag (15 under the planner lens);
     - trend legs inside a two-sided structure;
     - 4 weekly legs before the history allows any reading;
     - 1 leg still open at the end of the data.
2. **No structural rule can recognise a reversal leg inside the scoring window.**
   - The window closes at the leg's end.
   - The opposite structure (P-B12, or C1's F2) is confirmed by a swing that comes after the reversal leg's own extreme. That means it is confirmed after the window has closed.
   - The shared reading recognised 0 of 8 reversal legs inside the leg. B1 also recognised 0.
   - C1 recognised 1 of 8 inside the leg: a 54-day leg, at day 41. The validation also counts one weekly carry-in for C1 (3 Apr 2026), but that is a stale 2024 campaign, not a recognition.
   - The shared reading reached every daily reversal **10 days after the leg ended** (26–27 days from the turn), except 21 Aug 2026.
3. **There are three genuine causes of late or missing recognition:**
   - **Long unresolved periods after a protection break.** These last a median of 18 days daily and 35 days weekly.
   - **The re-protection rule.** Protection advances only while the observed sequence equals the held direction. It therefore stays far away in some cases (weekly Jul–Sep 2023). In other cases it sits on a minor swing and breaks on a correction (daily 23 Jul 2026).
   - **A mismatch between the reader's swing list and the reference's.** The reader uses the planner's non-alternated swings. The reference alternates them, which drops 9 swings in the daily blocks. These include the 13474.5 low of 13 Aug 2026 that the reader was protecting.
4. **26–30 Oct is not a disagreement of rules.** The planner's "down; broken up" and "mixed" are exactly the two states in which the shared module's existing rule cannot establish a direction. See section 4.
5. **The weekly reference is the weakest part.**
   - W1 weekly legs (13 in eight months of 2026) are daily-scale swings, not weekly trends.
   - Weekly C1 has a single campaign in four years.
   - No independent weekly label exists in the repositories.

## 1. Inputs and the two lenses

**Inputs (unchanged):**
- the module on branch `research/htf-integration-20261220` (b329841): `htf_context.py`, `protected_context.py`, `htf_validation.py`;
- the stored result `out/htf_validation/htf_validation.json`;
- the server's broker candle store, read only: 214 weekly and 659 daily candles.

The diagnosis re-runs the validation's own `readings()` with instrumentation only. Its shared timelines are identical to the stored ones: 33 daily and 30 weekly changes. The diagnosis code checks this.

The four blocks contain 15 + 8 daily and 12 + 13 weekly legs. Each leg is classified twice, under two existing definitions. Both are hindsight.

- **Planner lens.** P-B12 is applied to the reference's own alternated swings.
  - The dominant direction is carried through mixed, as the provider does.
  - It changes only at a **dominant reversal**: the leg closes beyond the latest opposite swing (the planner's protection) by the P-B10/11 rule, **and** the next swing confirms the opposite P-B12 sequence.
  - A counter-trend leg that does not reverse is a **correction**. If both its pivots are W1-only, it is a **minor swing**.
  - A leg in the dominant direction is a **trend leg**.
- **C1 lens.** A leg is a dominant reversal if its origin pivot is a native C1 campaign origin on that scale. These are this run's engines, on the same candles.
  - For daily, I also checked the independent research's H4 C1 campaign origins from its later block, Mar–Oct 2026. These come from `movement_delivery_htf_build/validation/historical_recognition.json`.
  - All four H4 origins fall in the same daily candles as the daily C1 origins: 31 Mar, 1 May, 24 Jun and 21 Aug 2026.
  - The daily W3 zigzag has exactly the same four pivots in Mar–Oct 2026.
  - Weekly C1 has one campaign only (origin 6 Oct 2023, confirmed 8 Mar 2024). The C1 lens is therefore not informative at weekly scale.

The full per-leg table, every change of the shared reading in the blocks, and every unresolved interval are in the worktree at `research/movement_recovery/out/htf_diagnosis/tables.md`. The data is in `htf_diagnosis.json` in the same folder.

## 2. The reference labels: what was missed (Q1)

These are the shared reading's (S) outcomes in the pre-registered scoring, labelled post hoc.

**Planner lens**

| Block | Legs | Missed: reversal | Missed: correction | Missed: minor | Missed: trend leg | Missed: other | Recognised (all kinds) |
|---|---:|---:|---:|---:|---:|---:|---|
| D-A daily | 15 | 2 | 6 | 0 | 0 | 0 | 7 = 6 trend + 1 correction (stale "up" carried in, 4 Mar) |
| D-B daily | 8 | 0 | 2 | 0 | 3 (two-sided structure) | 0 | 3 = 1 trend + 2 corrections |
| W-A weekly | 12 | 2 | 2 | 1 | 0 | 4 no history | 3 trend |
| W-B weekly | 13 | 2 | 3 | 1 | 1 | 1 open at data end | 5 = 4 trend + 1 minor |
| **Total** | **48** | **6** | **13** | **2** | **4** | **5** | **18** (0 reversals) |

**C1 lens, daily**
- D-A missed: 3 reversals (31 Mar, 1 May, 24 Jun) and 5 corrections.
- D-B missed: 1 reversal (21 Aug), 2 corrections and 2 trend legs.
- Recognised: no reversals.

**C1 lens, weekly (not informative, single campaign)**
- W-A missed: 5 legs before any campaign, 1 reversal (6 Oct 2023), 1 trend, 1 minor and 1 correction.
- W-B missed: 4 corrections and 4 trend legs, all judged against the 2023 campaign.

So the reference does score corrections as trend changes. Under the planner lens, at least 15 of the 30 misses are corrections or minor swings. A dominant-trend reader that flags them would be wrong by its own definition.

The lenses disagree in D-B daily:
- The planner lens finds no reversal. The Jul–Aug rise broke the protecting high, but the next swing made a lower low (13135.6 < 13272.9). The structure was therefore expanding.
- The C1 lens, the daily W3 pivots and the independent H4 labels all place dominant turns at 24 Jun (up) and 21 Aug (down).

In D-A the two lenses agree except for 24 Jun, where the leg stopped 8.9 pips short of the protecting high.

## 3. Genuine dominant reversals: mechanism per case (Q2)

All times are availability times in UTC. Pips run from the leg origin to the close at the time shown.

| # | Leg (lens) | Shared reading during and after the leg | Mechanism |
|---|---|---|---|
| 1 | Daily 31 Mar 2026 up, 13158.5 → 13598.3, end 17 Apr (both; W3 origin) | Down at start, protection 13479.0. On 6 Apr protection advanced to the 1 Apr high 13344.8. Broke on the 7 Apr 23:00 close of 13372.5. That is earlier than the reference's own break of 13479.0 on the 13 Apr close. Unresolved 7–27 Apr: observed "down" with the planner's `broken` flag (11 decisions), then "mixed" (5). Up on 27 Apr 23:00, when the 23 Apr higher low 13447.8 was confirmed. **27.0 d, +376.5 p, 10 d after the leg end.** | The opposite sequence needs the pullback swing after the leg (F2-equivalent). The leg is unrecognisable inside its own window. C1: F1 7 Apr, F2 30 Apr (30.0 d, +445.3 p). |
| 2 | Daily 1 May 2026 down, 13657.2 → 13302.0, end 18 May (both; W3) | Up at start, protection 13447.8, advanced on 4 May to 13453.3. Broke on 14 May 23:00. Unresolved to 28 May: observed "up" with `broken` (5 decisions), then "mixed" (6). Down on 28 May 23:00 (lower high 13509.0 of 25 May). **27.1 d, +215.7 p, 10 d after the leg end.** | Same as case 1. C1: F1 14 May, F2 17 Jun (47.1 d, +361.3 p). |
| 3 | Daily 24 Jun 2026 up, 13139.9 → 13451.8, end 10 Jul (C1 lens only; W3; independent H4 origin) | Down, protection 13460.7. The leg's top stopped 8.9 pips below it. Broke on 15 Jul 23:00, in the next leg. Up on 20 Jul 23:00 (26.0 d, +286.2 p). Then the new protection 13340.1, a higher low of 13 Jul, broke on 23 Jul 23:00 inside a C1-lens correction. Unresolved 27 d, then up again on 19 Aug. | Protection not breached inside the leg. Afterwards, protection on the latest minor swing broke on a correction. C1: 56.0 d, +462.9 p. |
| 4 | Daily 21 Aug 2026 down, 13675.5 → 13135.6, end 14 Oct (C1 lens only; W3; independent H4 origin) | Up, protecting 13474.5, a swing low of 13 Aug (known 19 Aug). The reference's alternation drops that low: the planner had two swing lows in a row, 13272.9 and 13474.5. Broke on 16 Sep 23:00 (close 13379.6), 26 d after the top. Unresolved 16 Sep → 2 Nov (46 d). Then up again on 2 Nov ("prior direction re-established"). **Down only on 2 Dec: 102.1 d, +663.0 p.** | Reader and reference swing lists differ. After the break, the new down sequence was already broken when it first appeared (section 4). C1: F1 26 Aug, F2 1 Oct (41.1 d, +480.2 p). This is the only reversal C1 recognised inside its leg. |
| 5 | Weekly 14 Jul 2023 down, 13141.8 → 12036.8, end 6 Oct (planner lens; W3) | Up since 2 Jun, protection 12307.7 (26 May low). No higher weekly W1 low formed during the rise, so protection never advanced. Broke on 22 Sep 2023, 70 days after the top. Unresolved 3 weeks ("mixed"). Down on 13 Oct, when the 6 Oct low was confirmed by the following week. **91.0 d, +1003.8 p.** | No prior swing at that rank, so the protection was distant. Weekly C1 had no campaign. W2 on the 14 Jul high was known after 56 d, W3 after 189 d. |
| 6 | Weekly 27 Oct 2023 up, 12068.9 → 12732.7, end 1 Dec (planner lens). The C1 lens places this turn at 6 Oct 2023 (12036.8), the only weekly C1 origin. | Down since 13 Oct, protection advanced to the 13 Oct high 12337.1. Broke on 3 Nov. Unresolved 5 weeks ("mixed": lower highs with higher lows). Up on 8 Dec, when the 1 Dec high was confirmed. **42.0 d, +473.7 p** (63.0 d, +505.8 p from 6 Oct). | F2-equivalent arrives after the leg. Weekly C1 confirmed on 8 Mar 2024 (154 d from 6 Oct). |
| 7 | Weekly 3 Apr 2026 up, 13158.5 → 13657.2, end 1 May (planner lens) | Down, protection 13479.0. Broke on 17 Apr. Unresolved 6 weeks: observed "down" with `broken` (3 weeks), then "mixed" (2). Up on 29 May, when the 22 May higher low 13302.0 was confirmed. By then the next weekly leg (1–22 May down) had also ended. **56.0 d, +290.8 p.** | F2-equivalent arrives after the leg, plus a weekly W1 needs the next non-inside week. |
| 8 | Weekly 11 Sep 2026 down, 13567.9 → 13135.6, end 16 Oct (planner lens) | Up, protection advanced on 11 Sep to 13471.4. Broke on 18 Sep. Unresolved 5 weeks ("mixed"). Down on 23 Oct (16 Oct low confirmed). **42.0 d, +198.5 p.** The weekly W2 and daily W3 turn was earlier, on 21 Aug at 13675.5. The weekly W1 reference counts 21 Aug–4 Sep as a correction and 4–11 Sep as a trend leg. | F2-equivalent arrives after the leg. The W1 reference splits the dominant turn. |

**Mechanism tally (8 cases)**

| Mechanism | Cases |
|---|---|
| Opposite structure confirmable only by a swing after the leg's extreme | 8 of 8 |
| Unresolved period after the break | 8 of 8 |
| Protection not breached inside the leg | 1 (case 3) |
| Re-protection rule: distant protection | 1 (case 5) |
| Re-protection rule: protection on a minor or reference-dropped swing (early break on a correction, or reader/reference mismatch) | cases 3 and 4 |
| No prior swing at that rank | 1 (case 5) |

**History and warm-up**
- The weekly store begins 13 Nov 2022, so the first weekly P-B12 reading is 17 Mar 2023. The 4 W-A legs from Jan–May 2023 cannot be read.
- Weekly C1 needs W2 anchors for F1 and W2 reactions for F2. Its first campaign is confirmed on 8 Mar 2024, which is why it recognised 0 of 12 legs in W-A.

**Calendar and aggregation: no miss was attributable.**
- Daily bars are UK midnight: 23:00 UTC in summer time, 00:00 UTC in winter.
- 108 of the 659 daily bars (16 per daily block) are Sunday-session bars. Their median range is 24 pips, against 78 pips for other bars. The swing rule counts them as full candles. They completed two confirmations one bar early: the 13135.6 low on 18 Oct 2026 and the 13272.5 low on 2 Nov 2026.
- Weekly bars are broker weeks (Sat 23:00 or Sun 00:00 UTC to Fri 21:00 or 22:00 UTC). The earlier independent work used UTC aggregates of H4.
- 206 of the 214 weekly bars and 611 of the 659 daily bars were imported whole. They are taken at the candle end, which is optimistic for timing and does not cause misses. Partial candles appear only from 1 Nov 2026.

## 4. The 26–30 October disagreement, rule by rule (Q4)

Daily, from the module's own decisions:

1. **16 Sep 23:00.** The shared reading held up, protected by the 13 Aug low 13474.5 (known 19 Aug). The close of 13379.6 broke it by the P-B10/11 rule ("confirmed_protection_break"), and the reading became **unresolved**.
2. **4 Oct.** The swing high 13311.1 of 30 Sep was confirmed. Highs went 13567.9 → 13311.1 (lower), but lows were 13272.9 → 13474.5 (higher), so the observed sequence was mixed.
3. **16 Oct 21:00.** The Friday close of 13315.5 was at least 3 pips above 13311.1. This is a confirmed break up of the latest swing high, recorded before the down sequence even existed.
4. **18 Oct 23:00.** The 14 Oct low 13135.6 was confirmed (by the Sunday-session bar).
   - The observed P-B12 became **down**: highs 13567.9 → 13311.1, lows 13474.5 → 13135.6.
   - But `planner.structure` reports `broken = (up, 16 Oct, 13311.1)`. That is the planner's **"down; broken up"**.
   - `ProtectedSequence.update` establishes a direction only when `st.broken is None`. The reading therefore stays **unresolved**.
   - This covers the 26 Oct and 27 Oct 00:00 decisions: the 48 hourly rows in the 26–30 Oct table.
5. **28 Oct 00:00.** The 22 Oct high 13418.6 was confirmed. Highs went 13311.1 → 13418.6 (higher) and lows 13474.5 → 13135.6 (lower), so the planner says **"mixed"**. A mixed sequence cannot establish a direction, so the reading stays unresolved (70 hourly rows).
6. **2 Nov 00:05.** The 28 Oct low 13272.5 was confirmed, giving **up** ("prior_direction_reestablished").

So the planner and the shared module read the same swings with the same break rule. The planner shows the observed sequence and its break flag. The shared module calls both of those states unresolved, and has done since its own 16 Sep break.

At the same time:
- weekly S was down (from 23 Oct);
- daily C1 was down (from 1 Oct, origin 21 Aug);
- the independent H4 C1 was down (from 15 Sep).

Under the C1/W3 lens, the daily down trend from 21 Aug was never read as down by the daily planner rule until 2 Dec.

## 5. The unresolved periods (Q3)

**The rule.** After `confirmed_protection_break`, the held direction is cleared. `ProtectedSequence.update` re-establishes a direction only when all three of these hold:
- (a) the observed P-B12 sequence is up or down;
- (b) the planner structure's own `broken` is None;
- (c) one of the four swings became known after the break, or the opposite sequence is already present on the breaking candle.

**What blocked re-establishment.** In all 28 intervals the blocker was (a) or (b); (c) never was.
- **(a): observed mixed.** The reading waits for the next swing of the other kind. A daily swing needs 3 candles after it and 110 pips within 6. A weekly W1 swing needs the next non-inside week.
- **(b): observed still in the old direction.** Its latest swing has been broken by close, so the planner's `broken` flag is set.

| Scale | Intervals (all stored history) | Days: min / median / max | Ended by the prior direction re-establishing (the break was on a correction) | Share of block time unresolved (stored result) |
|---|---:|---|---:|---|
| Daily | 15 | 3.0 / 17.9 / 46.1 | 5 (7 Apr, 17 Jun, 15 Sep 2025; 23 Jul, 16 Sep 2026) | D-A 28.3%, D-B 60.0% |
| Weekly | 13 | 7 / 35 / 63 | 1 (8 Mar 2024) | W-A 53.9%, W-B 45.7% |

Each interval, with its broken level and its count of decisions by observed sequence, is in `tables.md`.

The long D-B share comes mostly from the 16 Sep – 2 Nov interval (46 days, case 4), plus 23 Jul – 19 Aug (27 days).

## 6. Delay on the dominant-reversal subset and on corrections (Q5, post hoc)

Measured from the leg origin (turn) to the first time each reading shows the leg's direction. The search runs up to the next dominant reversal, not the leg end.

**Daily dominant reversals (C1 lens: 31 Mar, 1 May, 24 Jun, 21 Aug 2026; the planner lens has the first two)**

| Method | Per leg (days, pips) | Median |
|---|---|---|
| Shared S (= B1 on these legs) | 27.0/+376, 27.1/+216, 26.0/+286, 102.1/+663 | 27.0 d, +331 p (planner pair: 27.0 d, +296 p) |
| C1 (daily, same candles) | 30.0/+445, 47.1/+361, 56.0/+463, 41.1/+480 | 44.1 d, +454 p |
| W1 promotion of the turn pivot | 1.0/+147, 3.1/+129, 1.0/+53, 2.1/+33 | 1.5 d, +91 p |
| W2 promotion | 7.0/+214, 6.1/+110, 15.0/+272, 5.1/+81 | 6.5 d, +162 p |
| W3 promotion | 30.9/+416, 25.1/+208, 43.9/+346, 32.1/+334 | 31.5 d, +340 p |

**Weekly dominant reversals (planner lens: 14 Jul 2023, 27 Oct 2023, 3 Apr 2026, 11 Sep 2026)**

| Method | Result |
|---|---|
| S = B1 | 91.0/+1004, 42.0/+474, 56.0/+291, 42.0/+198 d/p; median 49 d |
| Weekly C1 | none (2023); 133 d (27 Oct 2023); "carried" in 2026 only because its 2024 campaign was still in force |
| W1 | 7–21 d |
| W2 | 56 d on 2 of 4 |
| W3 | 189 d on 1 of 4 |

**Corrections (daily, C1 lens, 9 legs in D-A and D-B)**
- **The shared reading changed into a correction's direction inside the leg once.** On 2 Nov it went up, in the 29 Oct leg. One further "recognition" (4 Mar) is a stale "up" carried in, not a flag.
- **The C1 "recognitions" of corrections (4 in D-A) are carry-ins of its previous campaign.** C1 stayed down until 30 Apr and up until 17 Jun. These are lag, not correction recognition.
- **Ranks.** W2 was promoted on 6 of 9 correction origins (4–19 d) against 4 of 4 reversal origins, so W2 does not separate the two. W3 was promoted on 1 of 9 correction origins (13302.0 on 18 May) against 4 of 4 reversal origins. W3 separates them in hindsight, but it is known 25–44 days after the turn.

**For reference, from the independent research**
- C1's median dominant confirmation delay on H4 against its own labels: 14.7–18.3 days.
- Daily W2 medians: 8–11 days. Daily W3: 32–42 days.

These numbers agree with the pattern above: W1 and W2 come early but are not specific; W3 and C1 F2 are specific but late. The planner rule sits between them (26–27 days) when the structure is not expanding.

## 7. Independent weekly and daily references (Q6)

No label below was created here.

| Candidate | What it is | Where it lives | Independence and fit |
|---|---|---|---|
| A. Independent H4 dominant-turn labels | Frozen retrospective dominant movements: development Jan 2024 – Feb 2026, 13 turns; later Mar–Oct 2026, 4 turns. Per-bar expected direction. | External archive `GBPUSD_H4_C3_Combined_Trend_20261219.zip`: `input/{development,later}_reference.csv` and `*_expected_bars.csv`. **Not on this host.** Here, only the metrics and the C1 state and origin times are available (`autobot_reports/movement_delivery_htf_build/validation/historical_recognition.json`). | Written outside this project, on vendor H4 prices, and independent of the planner rule. Already used to evaluate C1, so not independent of C1. Multi-day dominant scale, so it fits **daily** dominant direction. The later block covers D-A, D-B and W-B. It is not a weekly label. |
| B. 19 retrospectively selected H4 extremes | The extremes used in the Williams comparison, Jan 2024 – Feb 2026. | Same external research archive (`h4_research_review/`). Not on this host. | Same as A. Turning points only, not directions. |
| C. Williams W3 (daily) and W2 (weekly) zigzags | Hindsight ranks from `SwingLedger` on the store. In 2026, the daily W3 pivots (31 Mar, 1 May, 24 Jun, 21 Aug) and the weekly W2 pivots (3 Apr, 1 May, 26 Jun, 21 Aug, 16 Oct) coincide with A's origins. | Computed in `htf_diagnosis.json` (`williams_W2_zigzag`, `williams_W3_zigzag`). | **Not independent**: same Williams family as S 1w and B1 1w. W2 vs W3 is an owner choice. |
| D. Vendor daily price archive | UTC-calendar vendor mid daily candles. | `autobot_reports` commit bfe8713, `host46_july_autobot_handoff_20261001/data/GBPUSD_D1_archive_ext_v2.csv`. | Independent **data**, not labels. Useful for checking calendar and aggregation sensitivity under the same rules. |
| E. The old system's contemporaneous HTF readings | Another method's real-time output, 21 Jul – 7 Oct 2026. | Described in `htf_alignment_review_v2_20261007.md` (`htf_authority.jsonl` on the old host). Not on this host. | Not ground truth. Short and partial. |

There is no independent **weekly** dominant-trend label in either repository.

## 8. Options for the owner (evidence side by side; no choice made here)

1. **What the reference measures.**
   - (a) Keep every alternated swing. This scores corrections as trend changes, and about half the legs are counter-trend by construction.
   - (b) Dominant turns from existing ranks: daily W3, weekly W2. These match C1 and A in 2026 but are same-family.
   - (c) External labels A, which fit daily only and need the archive files.
2. **Scoring window.**
   - (a) Recognition inside [leg start, leg end], the pre-registered window. No confirmation rule can pass it on reversal legs.
   - (b) Recognition before the next dominant turn. Under (b) the shared reading reached every daily reversal (median 27 days) and every weekly reversal (median 49 days).
   - Any change applies only to a **new** pre-registered test on unseen data. It does not apply to this result.
3. **Protection.**
   - (a) The planner's latest swing, advanced only while the observed sequence equals the held direction. This breaks earlier: 7 Apr against C1 F2 on 30 Apr. It also breaks on corrections: 5 of 15 daily breaks were followed by the same direction again.
   - (b) C1's campaign origin, restored on a failed turn. This rarely breaks on a correction, but its confirmation takes 30–56 days on daily.
4. **Swing list.**
   - (a) The reader uses the planner's non-alternated swings.
   - (b) The reference uses alternated swings (9 daily swings differ in the blocks).
   - One definition should serve both sides.
5. **Dominant rank (W2 or W3).**
   - Daily W2: promoted on 6 of 9 corrections; known in 5–15 days.
   - Daily W3: promoted on 1 of 9 corrections and 4 of 4 reversals; known in 25–44 days.
   - Weekly W2 on the block legs: known in 21–56 days. Weekly W3: almost never available (189 days).
6. **Weekly.**
   - The weekly history starts in Nov 2022, so W-A is partly unreadable.
   - Weekly C1 is not usable (one campaign).
   - A weekly reference needs either the owner's choice under option 1(b), or labels that do not exist yet.

## 9. Limitations

- The hindsight lenses apply existing rules to the reference's own swings. They are not ground truth.
- The two lenses disagree on 24 Jun and 21 Aug 2026 (daily) and on several weekly legs.
- Labels A and B could not be read on this host. Only their C1-matched origin times were used.
- The extended delays search up to the next dominant reversal of the same lens. They are post hoc and are not a validation score.

## Reproduce

Worktree `/home/autobot/worktrees/htf-recognition-diagnosis-20261220`, branch `research/htf-recognition-diagnosis-20261220`, commit c50a393. Run from `research/movement_recovery`:

```
nice -n 19 ionice -c3 ../../.venv/bin/python -I -B htf_diagnosis.py out/htf_diagnosis
../../.venv/bin/python -I -B htf_diagnosis_tables.py out/htf_diagnosis
```

The run reads the server's candle store read only and takes about 30 seconds.
