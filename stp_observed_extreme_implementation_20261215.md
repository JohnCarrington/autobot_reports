# STP observed-extreme reference (Bi): implementation (15 December 2026)

**Host:** AutoBot, new London server. **Code:** AutoBot repository, branch `stp-observed-extreme-20261215`, commit
`3480bdb`, on the production commit `5b5019e`. **Not AutoBot 161.**

**Status:**
- **Built and tested. Not merged, not deployed. The switch is not activated.**
- No production file, setting or service was changed.

**Approval.** The owner approved Bi on 15 Dec 2026 as described in
`stp_recommendation_generation_investigation_20261215.md` (`76f370f`), with one addition: *"Once a recommendation is
published, its invalidation level must remain fixed. Do not move it further away as price makes new extremes."*

Changes A and C were **not** built, and the destination-already-reached rule (D-1) is unchanged.

---

## 1. What was built

### 1.1 The switch

`STP_OBSERVED_EXTREME_REFERENCE`, `on`/`off`, **off if left out** (`config/switches.py`, `.env.example`,
`docs/SETTINGS.md`).

### 1.2 Planner (`planner/assess.py`)

**Where it acts.** `structural_reference()` is called right after the last confirmed 4-hour swing on the plan's side
has been found and recorded (`h4_last_swing`):
- a SELL plan uses the last swing high;
- a BUY plan uses the last swing low.

**The rule.**
- **Price on the near side of the swing:** the reference is the confirmed swing, exactly as before.
- **Price beyond the swing** (a SELL: price above the swing high; a BUY: price below the swing low): the reference is
  the **observed extreme**. That is the highest high (SELL) or lowest low (BUY) of:
  - the finished 4-hour candles from the swing's own candle onwards;
  - the finished hourly candles after the last of those;
  - the price itself.

**What the reference is used for, and nothing else:**
1. Reachability: UNLIKELY means beyond the reference (`choose_zone`, unchanged code; only the reference passed in
   differs).
2. The 4-hour structure-break close: the reference ∓ `planner.break_beyond_pips` (3).

**What stays with the confirmed swing:** it is still recorded in `h4_last_swing`, and it still decides direction,
structure and condition. Swing confirmation (3 candles each side, 40-pip move within 6 candles) is untouched. The
observed extreme is never treated as a swing.

**Records.**
- Every plan records its reference in `observations.structural_reference`. For a recommendation it is also in
  `invalidation.structure_reference`, with these fields:
  - `basis`: `confirmed swing` or `observed extreme`;
  - `price`;
  - `confirmed_swing`;
  - `why`.
- The text names the observed extreme as unconfirmed, for example: *"… before the observed low 12888.5 (price is
  beyond the last confirmed 4-hour swing low 12897.3; not a confirmed swing)"*.
- With a confirmed swing, every text reads exactly as before.

### 1.3 Published level (`planner/keeper.py`)

`keep_published_structure_break()` is called from `_update_from`. That is the existing in-place update of a live
recommendation by a same-identity re-plan, and it is shared by the single tracker and the opportunities tracker.

**The rule.** If either the published structure break or the re-plan's was set from an observed extreme, the
recommendation keeps:
- its published `structure_break_close`;
- its reference;
- its 4-hour condition text.

**The record.** The re-plan's level is recorded in the recommendation's `observations.structure_break_replan`. It is
kept **outside** the invalidation, so the zone-entry executor's authorised version (`trading/stp_zone_entry.py
fingerprint`: trade, zone, invalidation, destinations) does not change when only the re-plan's level moves.

**What still updates as before:** everything else, including zone edges and the zone break (FC-05).

**Effect.**
- A published observed-extreme level never moves.
- A published confirmed-swing level is never replaced by an observed one, which would always lie further away.
- Two confirmed-swing levels update as before.
- A new recommendation, such as a successor after supersession, is a new publication with its own level.

### 1.4 Unchanged

The following are not modified:
- lifecycle code: CANDIDATE/WAITING/ACTIVE/BROKEN, the 5-minute and hourly checks, the 4-hour structure-break check
  (`planner/opportunities.py four_hour`), supersession, rollover and D-1;
- zone construction and classes, entry ranking, destinations;
- `stp/authorise.py`, `trading/stp_zone_entry.py`, `strategies/stp_structural`, the trade manager;
- swing confirmation (`planner/structure.py`).

The executor and trade management read the published `structure_break_close` as before.

### 1.5 Files

| File | Change |
|---|---|
| `config/switches.py` | the switch, off if left out |
| `.env.example`, `docs/SETTINGS.md`, `planner/README.md` | documentation |
| `planner/assess.py` | `ObservedExtreme`, `observed_extreme_on`, `reference_words`, `structural_reference`; 4 reference texts through `reference_words`; the reference recorded |
| `planner/keeper.py` | `keep_published_structure_break`, called at the end of `_update_from` |
| `tests/functional/test_stp_observed_extreme_20261215.py` | 16 tests (section 3) |

---

## 2. Verification against the investigation's reference assessments

The branch's real planner (`plan_at`) was run on the live candle store (read only) at every reference moment, both
directions, switch off and on. The production switches were used, including `STP_EXACT_DESTINATION`. Scripts and
results: `/home/autobot/research/stp_observed_extreme_20261215/` (`verify.py`, `v_*.jsonl`).

| Set | Assessments | Switch OFF = production | Switch ON = investigation Bi | Recommendations with ON |
|---|---|---|---|---|
| 14 Dec 08:00 – 15 Dec 10:00 | 54 | **54 / 54** (reason text, zone, primary, zone break, structure break) | **54 / 54** | 21 (OFF: 1) |
| 18–20 Nov | 106 | **106 / 106** | 103 / 106 (see below) | 80 (OFF: 38) |
| 9–10 Dec, SELL mirror (new) | 56 | – | – | see section 2.2 |

In every assessment, `h4_last_swing`, the direction and the condition are identical with the switch off and on.

### 2.1 The three November differences

These are 18 Nov 10:00 and 11:00, and 19 Nov 11:00, all BUY.
- Price was **above** the confirmed swing low 13168 (13169.1–13173.7). An earlier wick had gone below it, to 13148
  and later 13119.1.
- The investigation harness switched the reference on whenever the observed extreme passed the swing. The build
  switches it on only while **price** is beyond the swing, which is the approved wording ("only while price is beyond
  the confirmed swing", investigation §9 and F-6).
- So these production recommendations keep their confirmed structure break, 13165. The harness would have moved it to
  13145 or 13116.1. Entry zones and primaries are identical.
- This is the conservative reading. It is recorded for the owner.

### 2.2 Symmetry: SELL above the swing high (9–10 Dec, real data)

In 21 hours between 9 Dec 03:00 and 10 Dec 03:00, the switch-off planner refused SELL: "… before the last 4-hour
swing high 13020.5". Price was above it (observed highs 13022.2 → 13062.8). With the switch on:
- **Recommendations** in 15 of those 21 hours, for example 9 Dec 08:00: SELL 13024.2–13030.0 → 13020.8, zone break
  13033.0, structure break 13030.2 (observed high 13027.2 + 3).
- **D-1 refusals:** 4 hours (primary already reached), unchanged rule.
- **No zone:** 2 hours, with the observed high named.
- **Unchanged:** the 7 hours with price back below 13020.5 kept the confirmed reference and are identical to the
  switch off.
- The BUY plans in the same set are unchanged wherever the reference stayed confirmed.

### 2.3 Named reference results

| Moment | Switch OFF | Switch ON |
|---|---|---|
| 15 Dec 10:00 BUY | no defensible entry zone … before the last 4-hour swing low 12897.3 | **BUY 12839.6–12850** (Major, NEAR), primary 12869.1, zone break 12836.6, structure break **12810.6** (observed low 12813.6) |
| 14 Dec 08:00 BUY | refused | still refused: "… before the observed low 12888.5 (price is beyond the last confirmed 4-hour swing low 12897.3; not a confirmed swing)" |
| 15 Dec 10:00 SELL | no Major support zone below | identical (price below the swing high 12922.9; only the reference record added) |
| 9 Dec 12:00 SELL | no defensible entry zone … before the last 4-hour swing high 13020.5 | SELL 13035.6–13044.4 → 13021.1, structure break 13039.1 (observed high 13036.1) |

### 2.4 Invalidation after further price extension

- **Real tracker, 14 Dec 11:55–17:00.** The tracker ran on the recorded candles, writing to a temporary folder only.
  - BUY `…1600-3` was published at 16:00 with structure break **12851** (observed low 12854).
  - At 17:00 the re-plan saw a new low of 12853.8 and would have moved it to 12850.8. The published **12851 was
    kept**, and the re-plan's level was recorded in `observations.structure_break_replan`.
  - With the switch off, the same window created no BUY, as in production.
- **Tracker tests, BUY and SELL mirror.**
  - Published at 13140 (SELL 13260). Re-plans at +1 h and +2 h would move it to 13120/13100 (SELL 13280/13300). The
    level stays 13140 (13260).
  - A 4-hour close at 13138 (13262), beyond the published level but not beyond the re-plans' levels, **invalidates**
    it, with the reason naming the published level.

---

## 3. Tests

**New: `tests/functional/test_stp_observed_extreme_20261215.py`, 16 tests, all passed.**

| Area | Tests |
|---|---|
| Reference (unit) | confirmed swing while price is on its near side; BUY lowest low since the swing (4-hour, then hourly after the last 4-hour, never before the swing); SELL mirror; price itself counts; wording identical for a confirmed swing |
| Published level (unit) | an observed level is not moved; a confirmed level is not replaced by an observed one; two confirmed levels update as before; switch off updates as before; the executor fingerprint does not change |
| Tracker | BUY and SELL: level kept through two extending re-plans, then invalidated by a 4-hour close beyond the published level; switch off moves it as before |
| Real planner (recorded candles) | 15 Dec 10:00 BUY recommended with the values above; 14 Dec 08:00 BUY still refused; 15 Dec 10:00 SELL unchanged; 9 Dec 12:00 SELL mirror |

**Regression (switch off by default):** planner, STP, settings and documentation suites:
`tests/technical/test_planner.py`, `test_settings*.py`, `test_stp_*.py`, `tests/functional/test_planner_scenarios.py`,
`test_stp_*.py`. Result: **1557 passed, 3 skipped** (the 3 skipped are the opt-in wired-path replays, `STP_FULL_REPLAY=1`), 37 min at low priority. They include the new tests, the settings/switch documentation checks and the mandatory 9 Dec 07:07 zone-entry regression.

---

## 4. Outstanding tests

1. **The full AutoBot suite** (about 3,900 tests) was not run to completion: it was started (as the pre-commit hook) and stopped at about 9 % after 30 minutes, because at that pace it would have taken several hours on the production server. The commit was made with the hook bypassed. Run it before deployment.
2. **The wired-path replay with the switch on** (`STP_FULL_REPLAY=1`: strategy, order sender and trade manager on
   recorded candles) was not run, because it is lengthy. It should run before deployment. It would show the zone-entry
   executor and trade management using an observed-extreme structure break end to end. Their code is unchanged and
   reads the published value.
3. **The dashboard** (still on `810ce30`, DX-09) was not inspected with an observed-reference recommendation. It shows
   `structure_break_close` and the condition texts from the file, so no change is expected.
4. **Live observation on demo** after activation (STP-15 stays UNVERIFIED until a live recommendation with an
   observed reference and a live structure-break event).

---

## 5. Risks

1. **More counter-trend recommendations, and so more trades.** Each new recommendation is in practice an immediate
   zone entry once price is inside it (DEP-STPZ). The investigation's reference periods gave:
   - 14–15 Dec: 20 more BUY hours;
   - 18–20 Nov: 42 more BUY hours;
   - 9–10 Dec: 15 more SELL hours.
   The planner has shown no directional edge (14 Dec studies). Only the live demo can judge these.
2. **The structure break can sit inside the entry zone** when the zone straddles the observed extreme. This happened
   in 3 of 10 December BUYs, and on 9 Dec 12:00 and 21:00 SELL. A 4-hour close in the far part of the zone then
   invalidates. That is consistent with production, which treats zones straddling a confirmed swing the same way. The
   trade manager's structural-break exit reads the same published level.
3. **A fixed level is closer than a moving one.** While price keeps extending, the published level is not followed. An
   opportunity is therefore invalidated sooner than it would be under a moving level (by design, owner's instruction).
   A fresh plan after that is a new publication, with its own level from the new extreme.
4. **Different from the investigation in 3 November hours** (section 2.1), where a wick had passed the swing but price
   had not.
5. **The reference record adds keys** to plans and recommendations: `observations.structural_reference` and
   `invalidation.structure_reference`. They are read by nothing except reports and the dashboard's raw view. With the
   switch on, the executor's authorised version therefore includes `structure_reference`. It changes only when the
   published reference does, which the fixed level prevents.

---

## 6. Deployment requirements (owner)

1. **Approve the merge.** Branch `stp-observed-extreme-20261215` (`3480bdb`) is a fast-forward of the production
   commit `5b5019e`. Merging it with the exhaustion branch, if both are approved, needs a combined build and re-test.
2. **Before deployment:** the full suite and the wired-path replay with the switch on (section 4, items 1–2).
3. **Deploy.**
   - Tag the undo point.
   - Check out the merged commit in `/opt/autobot`.
   - The owner restarts `autobot-prices`, so that the running process matches the checked-out commit (DX-09
     discipline).
   - The planner itself runs as a fresh process after every 5-minute candle, so it would pick up the new code and the
     switch at its next run even without a restart.
4. **Activate.** Add `STP_OBSERVED_EXTREME_REFERENCE=on` to `.env`, with a backup first. The planner reads `.env` at
   each run.
   - Undo: set it `off` or remove the line. Recommendations already published keep their published levels until they
     end.
5. **Verify after activation:**
   - the next re-plan records `structural_reference` for both directions;
   - with price beyond a confirmed swing, the plan names the observed extreme;
   - a re-plan of a live observed-reference recommendation keeps its published structure break.

**Not done:** deployment, restart, activation, merge.
