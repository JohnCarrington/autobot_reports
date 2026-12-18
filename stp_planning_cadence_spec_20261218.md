# STP 15-minute planning and visit corrections: implementation specification (for approval before building)

**Owner decisions, 18 Dec 2026 (quoted):**
1. "Approve 15-minute planning evaluations using completed higher-timeframe structural data."
2. "Allow intra-hour evaluations to identify additional opportunities while retaining existing valid recommendations."
3. "Prevent re-issuing the same recommendation where its destination has already been reached before entry."
4. "Prevent duplicate same-direction entries during the same physical zone visit across re-issued recommendations. Retain existing opposing-entry rules."
5. "Keep hourly and 4-hour invalidation rules unchanged."
6. "Correct the midnight planning sequence so the new day's levels are available before planning."

"Retain all other STP planning principles and execution rules. No additional indicators, confirmation requirements or directional filters."

**Background:** report `stp_planning_frequency_20261218.md`.

**Base:** the live build `efc7754` plus the approved, committed but not yet deployed STP changes. The both-plans dashboard records each plan's outcome, and item 1 extends that.

**Every change has its own switch, off if left out.** With all four off, the bot behaves exactly as before.

## Switches and settings
| Switch (off if left out) | Items | Effect |
|---|---|---|
| `STP_INTRA_HOUR_PLANNING` | 1, 2 | planning evaluations at :15, :30 and :45, add only |
| `STP_NO_REISSUE_AFTER_DESTINATION` | 3 | withhold re-issue after "destination reached before entry" |
| `STP_ONE_ENTRY_PER_PHYSICAL_VISIT` | 4 | one same-direction STP entry per physical zone visit, across recommendations |
| `STP_ROLLOVER_AFTER_DAILY_CANDLE` | 6 | the 00:00 UK re-plan waits for the previous day's (and on Mondays the previous week's) candle |

| Setting | Value | Meaning |
|---|---|---|
| `planner.intra_hour_every_minutes` | 15 | evaluation step within the hour. Allowed: 15 only (the approved cadence). A different value needs a new approval |
| `planner.rollover_wait_minutes` | 30 | latest time after 00:00 UK at which the rollover re-plan goes ahead without the candle, with a warning (item 6) |

Item 5 needs no switch: nothing in the hourly or 4-hour rules changes, and tests pin that.

## Item 1 and 2: 15-minute planning evaluations (`STP_INTRA_HOUR_PLANNING`)

### Where
`planner/opportunities.py`, `OpportunityKeeper.run` and `replan`.

### When
- The planner already runs after every stored 5-minute candle (`planner/keeper.py`, PlannerUpdater).
- In `run()`, when the hourly re-plan is **not** due, an intra-hour evaluation runs once per 15-minute boundary (:15, :30, :45 UTC). It runs once the 5-minute candle ending at that boundary is stored.
- `state["intra_hour_done_utc"]` records the last boundary done. A planner run that was skipped or late evaluates only the latest boundary; there is no catch-up of older ones.
- The hourly re-plan at :00 is unchanged and stays the only full re-plan.

### Data
- The same planning function `plan_at` at the boundary time, for both directions while `STP_BIDIRECTIONAL` is on, exactly as at the hour.
- `plan_at` reads only finished candles. At 14:15 it therefore uses the 13:00–14:00 hourly candle and the finished 4h, daily and weekly candles, with the 5-minute close at 14:15 as the price.
- Projection reads only finished bars as today.
- No indicator, input or rule is added.

### What an intra-hour evaluation may do: add only
For each direction's proposal:
| Proposal | Hourly re-plan (unchanged) | Intra-hour evaluation |
|---|---|---|
| no recommendation | nothing ends | nothing ends |
| same identity live, zones overlap | updated in place ("supported"/"changed") | **left exactly as it is** (no update, no new executor version); recorded "kept" |
| same identity live, zone moved | old SUPERSEDED, successor created | **left as it is** until the next hour; recorded "kept until the hourly re-plan" |
| D-1 finds a live plan's primary reached | ends it (COMPLETED/INVALIDATED) | **ends nothing**. The 5-minute destination checks still end it within 5 minutes, as today |
| new identity, its zone overlaps a live same-direction opportunity | added as a parallel opportunity (as today) | **not added; recorded "overlaps live <id>"** (see decision C-1) |
| new identity, no overlap, not a duplicate (FC-05, and item 3 when on) | added | **added**: created, waiting, "in zone at creation" recorded as today |

- The rollover check (OD-13) and `hourly()`/`four_hour()` never run in an intra-hour evaluation.
- STP's "current" flag still means "re-checked at the latest finished hourly candle", unchanged.

### Records
- `recommendations.jsonl` "analysis" events gain `"cadence": "hourly"` or `"cadence": "15-minute"`. Every other event is as today.
- The both-plans outcome record (`last_plans[direction].outcome`) gains the intra-hour outcomes: "kept", "kept until the hourly re-plan", "overlaps live <id>", "issued".
- The dashboard's hourly-plans box shows the latest evaluation's time and cadence.
- Recommendation IDs already carry HHMM (for example `STP-GBPUSD-20261218-1415-201`).

### Execution
Unchanged. A recommendation added at 14:15 authorises from its publication like any other. The zone-entry executor, D-8/D-25 visit keys, OD-Z5, FC-07, the strategic validity checks and the opposing-entry rules are unchanged.

## Item 3: no re-issue after "destination reached before entry" (`STP_NO_REISSUE_AFTER_DESTINATION`)

### The gap
The existing duplicate rule (FC-05, `_duplicate_of`) applies only to COMPLETED plans with the **same identity**. In the live re-issue loop, identity changes when a session level joins the zone, while the zone and destination stay the same:
- 161 → 162 → 163 (15 Dec): zone 12839.6–12850, primary 12817.6;
- 180 → 181 → 182 (17 Dec): zone 12792.2–12800, primary 12776.2.

### Rule
- When an opportunity ends INVALIDATED "destination reached before entry" (it was never ACTIVE), the tracker records `{id, trade, zone low/high, primary, ended_utc}` in `state["reached_before_entry"]`.
  - That covers both paths: the 5-minute check (`keeper.py:345`) and the hourly D-1 check.
- At any re-plan (hourly or intra-hour), a proposal that would be **newly created** is **withheld** when a recorded entry has:
  - the same trade;
  - an overlapping zone (`overlaps`, edges included);
  - the same primary destination price.
- It is recorded as a "duplicate" event: "not issued: the same zone and primary destination <p> as <id>, whose destination was reached before entry", as the FC-05 duplicate is recorded today.
- **Not affected:** updates of live opportunities, and the existing FC-05 rule.

### How long it lasts (decision C-2)
**Recommended:** until the next 00:00 UK rollover, when the level map is rebuilt. After that a new day's plan with the same zone and primary may be issued.

Alternative: no time limit, ending only when the zone or primary changes, as FC-05 does today.

## Item 4: one same-direction STP entry per physical zone visit (`STP_ONE_ENTRY_PER_PHYSICAL_VISIT`)

### The gap
Visit keys are per recommendation lineage (`trading/stp_zone_entry.py` `_key`: `<lineage>#t<n>[.v<m>]`). A re-issued or parallel recommendation therefore starts at `#t1` inside the same physical visit.

### Rule
In `ZoneEntry._on_tick`, after a recommendation's own key checks and before its strategic validity checks:
- A same-direction recommendation whose zone overlaps the traded zone is not eligible while a **physical visit** of that traded zone is still under way.
  - The decision is recorded as CONSUMED: "same physical visit already traded by <trade/recommendation> (<key>)".
- **Physical visit:** it starts at the tick of an STP zone-entry trade (sent or opened) in direction d in zone Z. It ends at the first **finished** 5-minute candle after that tick lying wholly clear of Z, by the existing departure tolerance (`wholly_clear`, `near_level_within_pips` = 3, the same rule as `STP_ZONE_ENTRY_VISIT_DEPARTURE`).
- **What counts as traded:** exactly what consumes a visit key today: used, pending or open in the order sender's journal. A submission the broker refused does not count.
  - So it survives restarts, read from the sender's records. Nothing new is stored.
- **Opposite direction: untouched.** OD-Z5, the 185/186-type entries and every opposing-entry rule stay as they are.
- **Same lineage: unchanged.** Its own keys already govern it.

### Overlap (decision C-3)
- **Recommended:** zones overlap (`overlaps`, edges included). That covers 180/181/182, 161/162/163 and 189/191.
- Alternative: overlap or within 3 pips.

## Item 5: hourly and 4-hour rules unchanged
Kept as they are, with no switch:
- D-20 break on the hourly close;
- the failed-breakout restoration within 3 hourly closes (OD-07/OD-31);
- D-25 tests on hourly candles;
- the 4-hour structure break;
- the rollover level check (OD-13);
- destination checks on 5-minute candles and ticks.

New tests assert that with `STP_INTRA_HOUR_PLANNING` on:
- no BROKEN, restore, test or structure-break event is written at an intra-hour evaluation;
- their timing is identical to switch-off on the same candles.

## Item 6: midnight sequence (`STP_ROLLOVER_AFTER_DAILY_CANDLE`)

### The cause (verified)
- The previous day's daily candle is stored at **00:05:00** UTC (file times 16, 17 and 18 Dec).
- Its 5-minute set is incomplete (the 22:05–22:25 gaps), so the builder waits for the next 5-minute candle (`prices/builder.py`).
- The rollover re-plan runs at 00:00:07. `levels.current.build` then has "The previous day's daily candle … is not stored yet: no pivots and no previous day high or low".
- So the 00:00 plans, and the OD-13 rollover check, run without the new day's daily pivots and previous-day levels.

### Rule
- When the rollover re-plan is due, `run()` checks that the previous trading day's 1d candle (`levels.current.previous_trading_day`) is stored. On the week's first rollover it also checks the previous week's 1w candle.
- **If missing:** the whole hourly block (the hourly and 4h checks, the re-plan and the rollover check) is deferred, with `validated_h1_end` and `last_replan_uk_day` unchanged. The next planner run, 5 minutes later, tries again.
  - While deferred, STP reads "not current: waiting for the previous day's daily candle". The executor's existing freshness check then makes no new STP entry for those minutes.
  - The 5-minute destination and activation checks go on.
- **Then:** the deferred hourly checks run on the same candles, once (they start from `validated_h1_end`), followed by the rollover re-plan with the full level map.
- **Cap:** at `planner.rollover_wait_minutes` (30) after 00:00 UK it goes ahead as today, with a warning event "rollover re-plan without the previous day's candle".
- **Expected effect:** the 00:00 plans move to about 00:05, with daily pivots and previous-day levels.

## Tests (functional, made-up candles and the stored-record fixtures already used)
1. **Off is unchanged:** with each switch off the existing suites pass unchanged, and `replan`/`run` write identical records on the same candles.
2. **Intra-hour, add only:**
   - added at :15 for a new non-overlapping zone;
   - same identity overlapping: kept, no event besides the outcome, no new executor version;
   - moved zone: no supersede until :00;
   - D-1 ends nothing at :15; the 5-minute check still ends it;
   - overlapping new identity not added;
   - no hourly or 4h rule runs at :15/:30/:45;
   - one evaluation per boundary;
   - a late run evaluates the latest boundary only;
   - only finished hourly and higher candles are read (a forming hourly candle in the store changes nothing);
   - both directions, and both-plans outcomes recorded.
3. **No re-issue:**
   - the 161→162 and 180→181 shapes (same zone and primary, identity changed) are withheld, through both the 5-minute and the hourly D-1 path;
   - a different primary or a non-overlapping zone is issued;
   - the block clears at the rollover (or not, per C-2);
   - FC-05 is unchanged.
4. **Physical visit:**
   - a re-issued same-direction recommendation in the same visit is not entered;
   - it is entered after a finished 5-minute candle wholly clear of the zone;
   - the opposite direction is unaffected (OD-Z5 cases pass unchanged);
   - a refused submission does not consume;
   - it holds across a restart (read from the sender's journal);
   - same-lineage behaviour is unchanged.
5. **Midnight:**
   - the re-plan is deferred while the 1d candle is missing, then runs with pivots and previous-day levels;
   - the weekly case;
   - the hourly and 4h checks run once after deferral;
   - the cap at 30 minutes with a warning;
   - on a day whose candle is complete at 00:00, nothing changes.
6. **Settings and switches tests** (the settings-file test covers the two new values), `.env.example`, and `docs/SETTINGS.md`.

## Verification before asking to deploy (no profit figures)
- The targeted tests, then the full suite at commit. One full suite at a time, behind EMA Pullback work.
- **A records-only check** (owner approval requested here) on stored candles for 15–17 Dec, with the switches on and off:
  - the publication times, events and withheld or not-entered counts;
  - **no trades and no profit computed**.

  This is a code check, not an evaluation.

## Deployment
Only with your approval, by your restart, switches chosen by you. The stake is unchanged.

## Decisions for you
| | Question | Recommended |
|---|---|---|
| C-1 | Should an intra-hour evaluation add a new identity whose zone overlaps a live same-direction opportunity? | **No.** It is not an additional opportunity and adds parallel plans. The hourly behaviour is unchanged |
| C-2 | How long the no-re-issue block lasts | **until the next 00:00 UK rollover** |
| C-3 | Same physical visit means overlapping zones, or also within 3 pips? | **overlapping zones** |
| C-4 | Approve the records-only check (no trades or profit) on 15–17 Dec | **yes** |
| C-5 | Build order behind the EMA Pullback tick-routing commit | **yes** |
