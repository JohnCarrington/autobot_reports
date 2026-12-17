# The 08:35 STP SELL while the 08:03 STP BUY was open (17 December 2026)

Read-only investigation, findings only. No rule change is proposed. Production (`/opt/autobot`, detached at `a81e9ce`,
process 17812) was not changed: no file was written under `/opt/autobot`, nothing was restarted, and the live switches
were read only through `config.switches.read_switches` (via `load_settings(switches_from=env_path())`).

Times are UTC. Prices are in points (12774.2 = 1.27742).

## Summary

1. **The SELL was STP's own published plan, built by the approved rules.** From 02:00 the 4-hour direction was BEARISH
   and the condition was CORRECTION_ACTIVE: an hourly close above the hourly Bollinger middle after the 16 Dec low
   12726.7. STP plans both directions every hour (OD-16, OD-17), so it published two plans:
   - a "corrective reversal" SELL, with the 4-hour direction, at the nearest reachable Major resistance: 12775.7–12776.2
     (daily pivot, hourly swing high, New York session high);
   - a "countertrend reversal" BUY, against it, at the Major support below.

   SELL 177 kept the same ID through three authorised versions. Version 2 (03:00) changed only a label on a
   destination. Version 3 (08:00) moved the zone's lower edge down to the London session high so far, 12774.2. The
   08:35:11 bid of exactly 12774.2 entered at that new edge.
2. **The BUY and the SELL coexisted by design.** BUY 176 was issued at 01:00. Its primary destination, 12775.7, is the
   first Major zone above its entry zone. That is the same zone the SELL used as its entry (D-18 and D-16 applied to
   one level map in both directions). At 02:00 the BUY plan's fixed levels changed, so the planner opened a new BUY
   (178) and kept 176 unchanged. Because of that, 176's destinations were never re-planned after 01:00 (OD-02, OD-17:
   "existing valid opportunities are retained").

   The two opposite trades were a range-bottom BUY targeting the range top and a range-top SELL targeting the range
   bottom. The market-context range at the time was 12726.7–12776.2. The BUY took its half profit at 12776.1 at
   08:35:18, six seconds after the SELL opened at 12774.2.
3. **No admission or safety rule stood in the way, and none was meant to:**
   - The executor suspends opposite STP recommendations only when both are eligible on the same tick (OD-Z5). The
     BUY's visit was already traded and open, and its ask was outside its zone.
   - STP's "one open each way" limit (D-10) counts same-direction STP trades only.
   - Rule 12 (opposite position, `OPPOSITE_POSITION_RULE=all`, Option A) exempts STP structural in both directions. This
     was approved on 7 Dec (D-10, isolation) and confirmed in RST-01 on 14 Dec.
   - STP is independent of the market analyser's regime (P-STP-IND). The RANGING regime and its range-top rejections
     did not gate it.
4. **The new projection capabilities would not have changed the 08:35 recommendation.**
   - The SELL's zone, destinations, invalidation and stop would have been identical.
   - BUY 176's zone and destinations would also have been identical.
   - R5 would have published a projection zone of 12777.5–12780.5 just above the SELL zone (Major at 03:00–05:00 with a
     DeMark turn, Moderate from 06:00). It was ruled out as an entry zone because the structural Major zone lies in
     between.
   - R6 left every destination in place.
   - R2's TDST stop failed control C3 for the SELL, so the stop stayed at 12782.2 and the stake at £10 a pip.
   - R1 had no projected-intermediate candidate for the SELL.
   - R3-4 had no live DeMark marker at 08:00 or 08:35.

   The projection would have changed BUY 176's trade management, not its plan:
   - R2 would have applied, putting the trade's invalidation beyond the 15-minute TDST 12740.7.
   - C4-b would then have cut the stake to keep the money at risk the same.
   - R1 would have offered a projected intermediate at 12767.5.

   It also recorded context that did not admit or refuse anything: the up-leg's reversal-extent median was 12777.2 and
   its q75 was 12794.5. Price peaked at 12784.7, between those two.

## Timeline

| Time (UTC) | Event | Source |
|---|---|---|
| 16 Dec 19:55 | Market context: regime RANGING (range later 12726.7–12776.2) | `data/market_context/GBPUSD/context_changes.jsonl:1270` |
| 01:00:08 | Re-plan: SELL plan CONTINUATION "healthy-trend pullback" and BUY plan "countertrend reversal", **the same zone** 12749.5–12760.9. SELL 175 and BUY 176 created. BUY 176: primary 12775.7 (also the intermediate), extended 12810.5 | `data/planner/GBPUSD/recommendations.jsonl:2148-2155`; `issued.jsonl:173` |
| 01:00:14–01:11 | Executor: BUY 176 `#t1` **suspended** each time the ask entered the zone, because SELL 175 was eligible on the same tick (both inside on their own executable prices) | `data/records/GBPUSD/decisions.jsonl:11901-11934` |
| 02:00:07 | Re-plan: condition now CORRECTION_ACTIVE ("an hourly close above the hourly Bollinger middle (Thu 17 Dec 01:00 GMT)"). **SELL 177 created**: corrective reversal, Major 12775.7–12776.2 (daily pivot 12775.7, hourly swing high 12776.2, New York session high 12776.2), PLAUSIBLE, 12.5 pips away; destinations 12760.9 / 12750.3 / 12734.8; zone break 12779.2; structure break 12866.3. The BUY plan's identity changed (hourly swing low 12740.7 in, hourly swing high 12760.9 out), so a new BUY 178 was created and 176 was kept as issued | `recommendations.jsonl:2161-2166`; `issued.jsonl:174` |
| 02:10–02:50 | Range top tested twice and rejected (tests 1 and 2; rejection 2 at 02:50) | `context_changes.jsonl:1293-1298` |
| 03:00 | 175 BROKEN (the 02:00 hourly candle closed 12767) | `recommendations.jsonl:2168` |
| 03:00:14 | Executor: 177 **version 2**, zone unchanged | `decisions.jsonl:12024`; `data/trade_manager/GBPUSD/stp_zone_entry.json` (amendments) |
| 06:00 | 175 INVALIDATED (break held) | `recommendations.jsonl:2181` |
| 07:20–07:25 | Range top test 3 (high 12774.2), rejected | `context_changes.jsonl:1318-1319` |
| 08:00:06 | Re-plan: 177 "changed: zone edges 12775.7-12776.2 to 12774.2-12776.2; intermediate destination 12760.9 to 12761.6" | `recommendations.jsonl:2190-2193` |
| 08:00:18 | Executor: 177 **version 3**, zone 12774.2–12776.2 | `decisions.jsonl:12087` |
| 08:03:47–49 | **BUY 176** zone entry, version 1, visit `#t2`: ask 12760.9 inside 12749.5–12760.9; filled 12760.3; stop 12742.9; take profit 12809.9 | `decisions.jsonl:12093-12096`; `data/orders/GBPUSD/orders.jsonl:2810-2811`; `data/records/GBPUSD/trades.jsonl:545` |
| 08:30 | Range top test 4 (high 12771.5) | `context_changes.jsonl:1324` |
| 08:35:11.671 | **SELL 177** zone entry, version 3, visit `#t1.v2`: bid 12774.2 inside 12774.2–12776.2 (ask 12775.1) | `decisions.jsonl:12108-12111` |
| 08:35:12 | SELL opened at 12774.2; stop 12782.2 (zone break 12779.2 + 3.0); take profit 12734.8 (the extended destination, D-5) | `orders.jsonl:2813-2814`; `trades.jsonl:546` |
| 08:35:17–18 | BUY 176 half closed at 12776.1 (its primary 12775.7) | `orders.jsonl:2816-2818` |
| 08:35:19–20 | BUY 176 stop to break-even 12760.3 | `orders.jsonl:2820-2821` |
| 08:37:55 | SELL stopped by the broker at 12782.2: **−8.0 pips** | `orders.jsonl:2822`; `trades.jsonl:547` |
| 08:40 | 176 COMPLETED; 178 INVALIDATED (its primary 12774.2 was reached first). Market context: breakout above 12776.2 (2 closes, last 12781.3), regime EMERGING up | `recommendations.jsonl:2194-2195`; `context_changes.jsonl:1326,1330` |

The ticks show the bid rising through the zone: 12772.8 at 08:35:08, 12774.2 at 08:35:11, then 12775.8 at 08:35:17 and
12776.6 at 08:35:20. It reached 12779.0 at 08:36:35, and the ask passed the stop at 08:37:55–56. Source:
`data/ticks/GBPUSD/2026-12-17.csv`.

Without version 3, the zone would still have been 12775.7–12776.2. The bid first reached it at 08:35:17 (12775.8),
about six seconds later and 1.6 pips higher. That entry would have had the same stop.

## 1. Why the planner published SELL 177

**Both directions every hour.**
- With `STP_BIDIRECTIONAL` on, the hourly re-plan makes one plan per direction
  (`planner/opportunities.py:281-291`).
- For each plan, the 4-hour direction and the condition are context, not a gate (`planner/assess.py:403-407`, `453-459`).
- A plan in the 4-hour direction takes the condition's label. A plan against it is a "countertrend reversal"
  (`assess.py:471-474`).

The governing approved text is quoted in `reports-master-roadmap/stp_four_design_questions_options_20261216.md:230-237`:
- OD-06: *"H4 direction is context, not a restriction"*;
- OD-16: *"apply the existing structural credibility criteria (D-14, D-16, D-18, D-1) independently in both directions"*;
- OD-17: *"one new opportunity per direction per hourly forecast; existing valid opportunities are retained."*

**The 4-hour condition.**
- Direction BEARISH: swing highs 12922.9 then 12863.3, swing lows 12897.3 then 12812; EMA stack down; close below the
  EMA100 (`issued.jsonl:174`, `direction_evidence`).
- At 01:00 the condition was CONTINUATION: new low 12726.7, MACD moving away from zero. The SELL plan was therefore a
  "healthy-trend pullback" at the zone that contained price (`recommendations.jsonl:2148`).
- At 02:00 the condition was CORRECTION_ACTIVE (`assess.py:267-270`). The evidence was "correction under way: an hourly
  close above the hourly Bollinger middle (Thu 17 Dec 01:00 GMT) after the impulse low, 4-hour structure intact"
  (`issued.jsonl:174`, `condition_evidence`).
- With the 4-hour direction, CORRECTION_ACTIVE gives the label "corrective reversal" (`assess.py:366-372`). The label
  changes nothing in how the plan is built (`assess.py:39-42`).

**The zone and its source levels.**
- The SELL candidates are the zones above price or containing it (`assess.py:281-316`, `choose_zone`).
- At 02:00 (price 12764.6), the nearest was Major 12775.7–12776.2, PLAUSIBLE. It is Major because the daily pivot is a
  daily level and the zone has three families. Its levels are the daily pivot 12775.7 (from the 16 Dec daily candle:
  H 12841.9, L 12726.7, C 12758.4), the hourly swing high 12776.2 (16 Dec 14:00) and the New York session high 12776.2
  (`issued.jsonl:174`, `entry_zone`).
- Every zone further up was EXTENDED, because a Major zone lies in between. Production's own planner reproduces this at
  03:00 (`replan_output.json`, `base_SELL` candidates).
- At 08:00 the "London session high (so far) 12774.2" joined the zone and widened it down to 12774.2. That was the high
  of the 07:20 range-top test (`recommendations.jsonl:2190`).

**Destinations (D-18, D-19).**
- These are the support zones below the entry zone: the intermediate is the first, the primary the first Major, the
  extended the next Major (`assess.py:504-539`).
- Intermediate: 12760.9, the hourly swing high (12761.6 from 08:00, when the London session low so far joined it and
  it became Moderate).
- Primary: 12750.3, Major 12740.7–12750.3 (hourly swing low, historical daily swing high 12749.5, round number 12750,
  London session low).
- Extended: 12734.8, Major 12726.7–12734.8 (previous day low and others).

**Invalidation (D-20).**
- Zone break: an hourly close at or above 12779.2 (zone top + 3).
- Structure break: a 4-hour close at or above 12866.3 (the last 4-hour swing high 12863.3 + 3).
- The destination-first rule applies at 12750.3 (`assess.py:540-560`).

**The three versions.** The executor counts a new "authorised version" whenever the zone, the invalidation or the
destinations change in any way (`trading/stp_zone_entry.py:114-118`, `219-229`). Production's own planner code, run on
the stored candles (`version_diff_prod.py`, output in `version_diff_prod_output.txt`), shows exactly what changed:

| Version | Seen | What changed in the authorising content |
|---|---|---|
| 1 | 02:00:13 | as issued: zone 12775.7–12776.2 |
| 2 | 03:00:14 | only the intermediate destination's level label: "hourly swing high 12760.9" became "hourly swing high 12760.9 (former resistance, now support)". This happened after the 02:00 hourly close at 12767 above it. The planner's text says "re-checked: the structural basis still holds" (`recommendations.jsonl:2171`) |
| 3 | 08:00:18 | zone lower edge 12775.7 → 12774.2 (London session high so far); intermediate 12760.9 → 12761.6 (Minor → Moderate); "4-hour swing low 12726.7" added to the extended zone |

**The visit key `#t1.v2`.**
- 177's first D-25 test is the 07:00 hourly candle. The 02:00 candle began before 177 was created, so it does not
  count (`planner/opportunities.py:231-247`; `current.json` tests `[["2026-12-17T07:00:00Z","test"]]`).
- With `STP_ZONE_ENTRY_VISIT_DEPARTURE` on, the 07:20 approach was visit 1 of that test (`stp_zone_entry.py:371-396`).
  The bid never entered the zone then (high 12774.2, zone then from 12775.7). A finished 5-minute candle wholly clear
  ended visit 1, and the 08:35 return was visit 2.

**How a SELL and a BUY coexisted with overlapping prices.**
- BUY 176 (01:00) got its destinations from the same level map. The first zone above its entry zone was the Major
  12775.7–12776.2, so that was both its intermediate and its primary (`issued.jsonl:173`, `destinations`).
- At 02:00 the BUY plan chose 12740.7–12750.3, with different fixed levels and therefore a different identity (FC-05,
  `planner/keeper.py:101-105`). The planner added it as 178 and did not touch 176 (`planner/opportunities.py:318-345`).
- A new forecast never ends an opportunity (OD-02, `planner/opportunities.py:11`). So 176 stayed live with its 01:00
  destinations, and there is no "supported/changed" event for 176 after 01:00.
- The zones themselves do not overlap: BUY 12749.5–12760.9 and SELL 12774.2–12776.2. They are the approved simultaneous
  alternatives (OD-33; `stp_zone_entry_implementation_20261214.md:133`).
- What overlaps is the BUY's target and the SELL's entry. The two plans express one reading of the range: buy the
  bottom for the top, sell the top for the bottom. The BUY completed its primary in the same 5-minute candle in which
  the SELL entered.

## 2. The admission and safety rules the SELL passed at 08:35:11

The executor's order of checks on each tick (`trading/stp_zone_entry.py:260-349`):

| Check | Code | At 08:35:11 for 177 |
|---|---|---|
| Recommendation live and authorising (WAITING/ACTIVE) | `:265`, `:76` | ACTIVE since 02:15 (`recommendations.jsonl:2167`) |
| Tick not before publication | `:289-292` | published 02:00:07 |
| Visit key not open, pending or used (D-8) | `:293-306` | `#t1.v2` unused (the first visit made no trade) |
| Executable price inside the zone, edges included | `:283-285`, `:307-309` | bid 12774.2 = zone low 12774.2 |
| STP's own validity: file fresh and current; catch-up (destination, zone break, structure break); FC-07 entry not at or beyond the zone break | `:492-513` | STP file written 08:35:03, `current: true` (O-1 context, `trades.jsonl:546`); 12774.2 < 12779.2 |
| Bollinger extreme exception (OD-Z4) | `:487-489`; `strategies/stp_structural/extremes.py:2-3`, `:20-24` | A SELL is checked only at the **lower** band. A SELL at the upper band is not this exception, so nothing was refused |
| Opposite-direction conflict (OD-Z5): suspended only if an opposite recommendation is eligible **on the same tick** | `:322-332`; docstring `:47-50` | No. BUY 176's visit `#t2` had an open trade (state "position open", `:293-295`), and its ask 12775.1 was outside 12749.5–12760.9. BUY 178's ask was also outside its zone |
| Account-wide safety rules, `decide` (`orders/sender.py:1059-1074`, again in `place` `:1087-1094`) | `safety/rules.py:268-293` | passed: see below |
| Entry zone rechecked on a fresh quote; key unused | `orders/sender.py:872-892`, `:1100-1103` | bid 12774.2 inside (`orders.jsonl:2813`, `checked_quote`) |

**Inside `safety/rules.py` `decide`:**
- Pause off; strategy switch on (`:276-281`).
- Hours and news (`may_open`, `:282`; `strategies/common.py:243`): 08:35 UTC, no refusal recorded.
- **Limits (`:126-131`).** STP structural may have at most `max_open_trades_per_strategy` (1) open **in each
  direction**, counting only trades in the same direction. Open STP sells: none, so allowed. The open STP **buy** does
  not count against a sell. STP is not counted towards "most at once" (5) (`:145`).
- Risk and funds (`:157-173`): within limits.
- Rule 9 (one view, `:207-220`) and rule 11 (`:233-245`) do not apply to STP structural (`:39-41`). Rule 11 is off
  anyway (`ONE_SIGNAL_ONE_TRADE` off).
- **Rule 12, opposite position (`:251-265`).** The live value is `OPPOSITE_POSITION_RULE=all`, read with
  `read_switches`. The code returns at once for STP structural:
  `if idea.strategy == STP_STRUCTURAL: return []  # STP structural is left out both ways (D-10, 7 December 2026)`
  (`:256-257`). It is also never counted as the open position that blocks others (`:258`). So a SELL against the open
  STP BUY is allowed by design.

The order is sent with `forceOpen: true` (`orders/sender.py:1124`). The BUY and the SELL were two separate positions at
the broker, not a netting of one against the other (`stp_strategy_design_20261207.md:281`).

The live switches relevant here, read with `read_switches` (`.env` modified 16 Dec 20:18:33, before the 20:33:24 start
of process 17812):

| Switch | Value |
|---|---|
| `OPPOSITE_POSITION_RULE` | all |
| `STRATEGY_STP_STRUCTURAL` | on |
| `STP_STRUCTURAL_ZONE_ENTRY` | on |
| `STP_ZONE_ENTRY_VISIT_DEPARTURE` | on |
| `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` | on |
| `STP_OPPORTUNITIES` | on |
| `STP_BIDIRECTIONAL` | on |
| `STP_OBSERVED_EXTREME_REFERENCE` | on |
| `STP_EXACT_DESTINATION` | on |
| `STP_AUTHORISES_ENTRIES` | off |
| `ONE_SIGNAL_ONE_TRADE` | off |
| `STP_MINIMUM_ZONE_WIDTH` | off |

**Approved owner decisions that govern this:**

| Decision | Text / effect | Reference |
|---|---|---|
| D-10 (7 Dec) | STP structural limits and isolation: *"At most one open STP trade each way. Not counted in the total of 5. Not governed by the analyser state"*; rule 12: *"STP trades are left out of rule 12 both ways: they do not block others, and others do not block STP"*; owner answer "Approve" | `reports-master-roadmap/stp_strategy_design_20261207.md:274-276`, `:325`, `:342` |
| Rule 12 Option A (3 Dec) and RST-01 (14 Dec) | `OPPOSITE_POSITION_RULE=all` restored, *"STP structural's exemption kept in both directions (D-10)"* | `market_intelligence_decision_register.md:221`; matrix SF-09 `autobot_functional_configuration_matrix.md:253` ("STP structural both ways (D-10): its entries are never refused, and its positions never refuse others"), and `:444` (STP column "E (D-10)") |
| D-22 (14 Dec) | rule 12 applies to LSR and Momentum, *"except STP structural's"* | `market_intelligence_decision_register.md:222` |
| P-STP-IND (8 Dec) | STP structural independent of Market Intelligence: no regime-based admission, no range-boundary restriction | `market_intelligence_decision_register.md:162`; matrix ST-11 `:237` ("Not in rule 12 or rules 9/11 ... 1 open each way") |
| OD-06, OD-16, OD-17 (24 Nov) | both directions planned independently each hour; existing opportunities retained | quoted in `stp_four_design_questions_options_20261216.md:230-237`; `planner/opportunities.py:7-12` |
| D-2 (7 Dec) | all three opportunity types trade, *"no extra filter"* | `stp_four_design_questions_options_20261216.md:240` |
| D-8 | one trade per test (visit) | `stp_strategy_design_20261207.md:324`; `stp_zone_entry.py:23-35` |
| DEP-STPZ / OD-Z1, OD-Z5 (14 Dec) | direct zone entry, visit departure, conflict only when both eligible on the same tick | `market_intelligence_decision_register.md:229`; `stp_zone_entry_implementation_20261214.md:116-133`, `:482` |
| D-5 | take profit at the extended destination, half at the primary | `strategies/stp_structural/strategy.py:166-169` |

**Not a defect.** This is the same pattern as earlier cases already classified as intended design behaviour
(`stp_three_findings_design_or_defect_20261216.md:100-135`: both directions planned every hour, one new opportunity per
direction per hour). Q2 of `stp_four_design_questions_options_20261216.md:202-229` records that no approved rule
separates "a zone where price may turn" from "a corrective move under way". That question is still with the owner.

## 3. With projection capabilities

**Method.**
- `replan_with_projection.py` runs the projection build's own planner (worktree
  `/home/autobot/dev/stp-projection-20261216`, as staged on 17 Dec) at every production re-plan time from 01:00 to
  08:00, and at 08:35:03 (hypothetical: the planner only re-plans on the hour).
- It runs both directions.
- The candles are a copy of production's own store (approved option A: no validation history), with the corrected S1
  swings (the engine default; swing correction option A).
- It runs two switch sets:
  - BASE: the live switches, every projection switch off;
  - PROJ: BASE plus R1, R2 (with C1–C3), R3-1, R3-4, R5 and R6. R3-2 and R3-3 stay off (not authorised through Q2).

Output is in `replan_output.json`. Each run took 2–3 s at nice 19, in a single process. No pytest was run.

**Equivalence check.** BASE reproduces production exactly at every hour, for both 176 and 177:
- zone, class, families and reachability;
- the three destinations;
- the zone and structure breaks;
- 177's 08:00 change to 12774.2–12776.2 / 12761.6.

### SELL 177 with projection on

| Capability | Result | Change to 177? |
|---|---|---|
| Projection state | S1 move_1h **up** from 12726.7 (16 Dec 16:00), extreme 12774.0–12774.2. 1-hour reversal-extent of that up leg: q10 12761.5, q25 12766.1, **q50 12777.2, q75 12794.5, q90 12818.8**. Fibonacci ahead: 1.272 at 12779.4, 1.618 at 12793.7. 15-minute TDST (buy side) 12814.6. DeMark: a 15-minute sell setup 9 completed 02:45 (risk 12778.6) was live at 03:00–05:00; **none at 08:00 or 08:35** | – |
| F7 candidates around the zone | Moderate 12772.8–12777.2 (reversal-extent q50 + TD risk) **overlaps** the SELL zone, so it marks it as a projected turning location (the zone keeps its class). Moderate 12778.6–12779.4 (Fib 1.272 + TD risk; Major at 03:00 with the DeMark turn) just above | recorded only |
| R5 projection zones | 12777.5–12780.5 published: Major at 03:00–05:00, Moderate from 06:00 (the candidate above, widened to OD-Z3's 3 pips). In the shared ranking it is **EXTENDED**, "a Major zone lies in between", so it is not eligible. The structural 12774.2–12776.2 is still chosen | **No** |
| R6 destinations | Primary 12750.3, extended 12734.8, both structural Major. Unchanged | **No** |
| R2-b TDST stop | Nearest adverse active TDST 12814.6 (15-minute). It lies inside the structure break, but **C3 fails**: "reward 25.4 is less than 1 x the risk 41.9". Not applied, so the trade's zone break stays 12779.2, the stop 12782.2 and the stake £10/pip (C4-b not engaged) | **No** |
| R1 projected intermediate | No candidate between the zone and the primary qualifies (only a Minor single-T2 TDST at 12755.7) | **No** |
| R3-4 DeMark risk exit | No live marker at 08:00 or 08:35, so nothing is frozen with the trade | **No** |

Result: the same SELL, from the same zone, with the same stop. The broker stop at 12782.2 was hit at 08:37:55 before any
hourly-close test, so the outcome would have been the same −8.0 pips. (The hypothetical 08:35:03 re-plan gives the
same zone, destinations and breaks; only reachability becomes NEAR.)

**One finding on R6 in this case.**
- For a corrective plan, R6 ranks destinations inside the reversal-extent q90 first (`planner/projection/stp.py:161-171`,
  `:207-211`).
- Here the engine's current move was the **up** leg (the correction itself). Its q90 is 12818.8, above price.
- For the SELL, every destination below price is therefore marked `beyond_reversal_q90: true`
  (`stp.py:209: d.edge(bear) < q90`), so the within-q90 preference cannot tell them apart. The order falls back to rank,
  then distance, which is D-18's order.
- This had no effect on 177. Whether that is the intended reading of the owner's R6 clarification for a SELL against
  an up-leg is for the build session to confirm. It is recorded here as a finding only.

### BUY 176 with projection on (its plan as issued at 01:00)

| Capability | Result | Change |
|---|---|---|
| R5 | Projection zones 12766.3–12769.3 and 12776.8–12779.8 (Moderate). The entry zone is unchanged (structural Major 12749.5–12760.9 contains price) | No |
| R6 | Primary 12775.7, now ranked "confluent Major" (Fib 1.272 12779.4 + reversal-extent q50 12777.2 within the line-up distance); extended 12810.5 | **Same prices**: the BUY's target stays inside the SELL zone |
| R2-b | **Applied**: 15-minute TDST 12740.7 (sell setup), trade zone break 12737.7 instead of 12746.5, reward to risk 2.09 | Trade management: the stop would have been about 12734.7 (12737.7 − 3.0 buffer) instead of 12743.5 at the plan. C4-b would have scaled the stake to keep the money at risk unchanged: £10 × 17.4 / 26.2 ≈ £6.64 a pip, from the 08:03:47 quote (`orders/sender.py:921-960`) |
| R1 | Projected-intermediate candidate 12767.5 (Moderate: M15 TD risk + 1-hour Fib 1.000) | Trade management: a third could close at 12767.5, subject to the fill and stop-buffer test in `trade_exits` |

So the projection would not have prevented the coexistence. Both plans would have been published exactly as they were.
The BUY's primary would still be the SELL's entry zone, and the executor and safety rules would treat the SELL the same
way.

The projection's main contribution was context that nothing acts on:
- **The up-leg's median extent (12777.2) sat inside the SELL zone, and q75 was 12794.5.** By the model, the leg had
  roughly an even chance of carrying beyond the zone. Price peaked at 12784.7.
- **R5 marked the zone itself as a projected turn, with a second projection zone just above it.**

No approved rule uses either reading to admit or refuse an entry. Q2-C/Q2-D are not approved. P6-D3 states: "no
predictive exhaustion rule (… projection threshold)".

## Files

- `/home/autobot/research/stp_sell_0835_20261217/FINDINGS.md`: this report.
- `/home/autobot/research/stp_sell_0835_20261217/replan_with_projection.py` and `replan_output.json` (with
  `replan_stderr.txt`): BASE against PROJ re-plans with the projection build.
- `/home/autobot/research/stp_sell_0835_20261217/version_diff_prod.py` and `version_diff_prod_output.txt`:
  production's own planner (`/opt/autobot`, run with `python -B`, so no bytecode was written), diffing 177's
  authorising content between re-plans.
- Candle copy used by both scripts: `/tmp/claude-1000/s/536116664223/scratchpad/candles/GBPUSD`, copied from
  `/opt/autobot/data/candles/GBPUSD` on 17 Dec at about 08:45. Only candles finished before each `as_of` are read.
  Re-running needs a fresh copy, because the scratch folder may be cleared.
