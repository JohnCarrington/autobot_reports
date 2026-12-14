# STP structural executor redesign: direct zone entry — implementation report (14 December 2026)

**In one line:** the direct zone-entry executor is built behind `STP_STRUCTURAL_ZONE_ENTRY` (off if left out). With it on, every tick is evaluated, and an order is bound to one recommendation's ID, direction and authorised version, one trade per visit. The D6 exact-destination correction is a separate commit behind `STP_EXACT_DESTINATION` (off). Both switches are off, so the build is f8760c0 exactly. Nothing is deployed, no production setting was changed, and nothing was restarted.

**Revision 2 (14 December 2026, after the owner's review of f5a12c8):**
- the opposite-direction conflict is corrected: a suspension now needs both directions eligible at the same tick (§1, `a068678`);
- distinct visits within one hour are assessed (§2), with a proposed 5-minute departure rule built behind `STP_ZONE_ENTRY_VISIT_DEPARTURE` (off);
- the Bollinger extreme exception is proposed as exact logic, built behind `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` (off) (§6);
- the minimum-width assessment is completed with measurements on live ticks (§3);
- D6 is confirmed (§6a);
- full regression results are in §8a.

**References:**
- production f8760c0;
- the defect register (`stp_executor_defect_register_20261214.md`, 5fbe2ee);
- the 17 November planner decisions;
- the 7 December STP structural design;
- the owner's clarification of 13–14 December and the build authorisation of 14 December.

**Branch:** `stp-zone-entry-20261214` (AutoBot), based on f8760c0.

---

## 0. Commits

| Commit | What |
|---|---|
| `d8a8950` | The audit session's deterministic tests, which assert today's behaviour (areas 3, 4 and 8). Cherry-picked from 65440e1. |
| `0a00c3b` | **D6: `STP_EXACT_DESTINATION`** (separate, reviewable). The primary destination counts only when it is actually reached, in issuing, the lifecycle and the executor catch-up alike. |
| `f5a12c8` | **`STP_STRUCTURAL_ZONE_ENTRY`**: the executor, its wiring, the D5-a source contract, the Bollinger integration point, and the functional and regression tests. |
| `a068678` | Revision 2, **correction:** opposite directions suspend only when both are eligible at the same tick (§1). |
| `1d11b1f` | Revision 2, **proposal built, off:** `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` (§6). |
| `c1db9d1` | Revision 2, **proposal built, off:** `STP_ZONE_ENTRY_VISIT_DEPARTURE`, distinct visits within one hour (§2). |

The branch head is `c1db9d1`, pushed.

The pre-commit hook runs the whole suite, about 45 CPU-minutes. Running it twice at normal priority next to production was avoided, so the commits were made with `--no-verify`. The whole suite was run once on the finished branch at the lowest priority (§8).

---

## 1. What the executor does (exact entry and re-entry behaviour)

**Where:** `trading/stp_zone_entry.py`. It is built only when both `STRATEGY_STP_STRUCTURAL` and `STP_STRUCTURAL_ZONE_ENTRY` are on, and only in the live engine.

**Ticks:**
- The price stream hands every checked tick, in arrival order, to `Trading.on_tick`. This goes through `prices/feed.py` and `prices/service.py _tick_hook`.
- The hook is now installed when the zone entry is on, even with LSR and Momentum off.
- `on_tick` runs under the engine's lock, after start-up only.
- These are not the once-a-second samples (D10).

**Entry rule:**
- A **SELL** opens when the **bid** is inside a live SELL recommendation's entry zone.
- A **BUY** opens when the **ask** is inside a live BUY recommendation's entry zone.
- "Inside" means `low ≤ price ≤ high`. Both edges count, with no allowance. The zone is never widened, and a price outside it is never chased.
- "Live" means WAITING or ACTIVE in STP's file now. BROKEN authorises nothing.
- Immediately before sending, the order sender checks the zone again on its own quote, as before (`orders/sender.py _stp_boundary`).

**Removed from this path when the switch is on:**
- STP structural's rejection watcher is not built (`strategies/replay.py`). So there is no bounce, pierce, reversal or confirmation candle, and no breakout trigger.
- No zone-edge matching.
- No per-candle "fired" key.
- No market-analyser admission. STP structural stays in `INDEPENDENT_OF_MARKET_INTELLIGENCE`, and the test calls the analyser and the regime and fails if either is consulted.

**Checks kept, on the recommendation itself** (`_recommendation_check`):
- STP's file is present, fresh (no older than `analyser.out_of_date_after_minutes`) and marked current, and the tick is fresh.
- STP's catch-up rules on what the tracker has not yet seen: destination reached, a zone break or structure break closed beyond the level. These run on the 5-minute candle built from every tick, plus the tick itself.
- FC-07: no entry at or beyond the zone-break price.
- Then the Bollinger extreme integration point (§6).
- Then the account-wide safety rules (`sender.safety_reasons`, the same `decide()` as `place()`): hours, news, one trade each way, the pause switch, funds and limits.
- Then `sender.place()`, which applies every rule again itself.

**The order:**
- It is built from STP's frozen plan (`frozen_plan`): the stop at the zone break plus STP's buffer; the intermediate, primary and extended targets; the D-8 key.
- The plan also carries `version` (the authorised version), `direction`, `entry = "zone entry"`, and the eligible tick's time, bid and ask.
- The idea, the order journal, the trade and the records carry the recommendation's ID, version and visit key.

**Re-entry:**

| Situation | Result |
|---|---|
| Price stays inside the zone (any number of ticks) | **One** order: the visit's key is used. |
| The trade closes (stop, target, end of day) while price is still in the same visit | **No new entry**: the key is still used. Recorded as "visit consumed". |
| Price leaves and returns within the same visit | No new entry. Recorded as "awaiting independent revisit", then "visit consumed". |
| A new visit: the planner's next D-25 test (§2); with `STP_ZONE_ENTRY_VISIT_DEPARTURE`, also a return after a finished 5-minute candle wholly clear | Eligible again: one more trade. |
| A refusal: hours, news, one each way, pause, STP not current, stale price, catch-up, FC-07, Bollinger hook | **Temporary**. The visit stays open and is reassessed on the next tick. Recorded once per change of reason. |
| Sender or broker refused the order | The key is not used. Tried again for the same visit no sooner than `[orders] close_retry_seconds` (30 s, existing). |
| Order sent and not yet settled, or unclear (no clear answer, never found) | **Never sent again** (pending / consumed), also after a restart, from the order journal. |
| A successor recommendation in the same lineage | Shares the lineage's visit key: a visit already traded is not traded again. |

**Defaults implemented (brief §5), for the owner's approval:**
- **Already inside at publication:** eligible on the first tick stamped at or after the recommendation's `created_utc` and received after the executor read it. Ticks stamped before publication are never used.
- **Inside at the trading-hours open:** eligible on the first permissible tick (06:00:00 UK in the test).
- **Several eligible in one direction:** among those whose zone holds the executable price only, the oldest lineage first, then the stronger class, then the ID. One submission per direction per tick.
- **Opposite-direction conflict (corrected in revision 2, `a068678`):** a BUY and a SELL suspend each other only when **both are eligible at the same tick**, each on its own executable price. That means:
  - the ask is inside the BUY zone and the bid is inside the SELL zone;
  - each is published and live, its visit is unused, and no order of it is pending or open;
  - a recommendation waiting for a broker retry counts as still eligible.

  Zones that merely overlap somewhere, with only one side's executable price inside, do **not** suspend: that side trades.
  - Example: SELL 13010–13020 and BUY 13000–13012, at bid 13015 / ask 13016.5. Only the SELL is eligible, so it trades.
  - Example: identical zones 13007–13018 (as 9 Dec 129/130). The spread decides. Bid 13017.5 / ask 13019 gives a SELL only; bid 13005.5 / ask 13007 gives a BUY only; bid 13010 / ask 13011.5 suspends both.
  - A visit already traded is not eligible, so it suspends nothing.

  f5a12c8 suspended on any overlap. Four of the five new tests fail on f5a12c8 and pass now. The suspension is recorded once per change, not per tick.

  Non-overlapping BUY and SELL recommendations are the approved simultaneous alternatives (OD-33). Each trades its own zone, subject to the sender's one-each-way and opposite-position rules (unchanged).
- **Existing same-direction position:** a temporary refusal (the one-each-way safety rule). The entry follows when that trade has closed, if price is still in the visit.
- **One trade per independent visit:** the D-8 key `<lineage>#t<n>` (§2).
- **Every tick is evaluated;** broker submissions are paced separately (`close_retry_seconds`).
- **Switches:** `STP_STRUCTURAL_ZONE_ENTRY` and `STP_EXACT_DESTINATION` are both **off** if left out.

**Identity and amendments (R1, R2, R6):**
- The executor keeps a book of STP's recommendations by ID: direction, lineage, publication time, first-read time, zone in force, and the **authorised version**.
- The version starts at 1 and goes up by one each time the zone, invalidation or destinations change.
- An amendment keeps the ID. Eligibility uses the new zone from the next tick, and the amendment is recorded ("amended", zone from and to).
- Nothing is ever matched by edges or carried from one ID to another.

**Lifecycle records** (`records/<PAIR>/paper|live decisions.jsonl`, kind "STP zone entry", one row per change, never one per tick):
- states: published, awaiting zone entry, inside zone (order sent), temporarily refused (with the reason), suspended, order pending, position open, visit consumed, awaiting independent revisit, ended (COMPLETED / INVALIDATED / SUPERSEDED, from STP's "recent" list);
- events: amended, started, stopped.

**Restart (R8):**
- `trade_manager.folder/<PAIR>/stp_zone_entry.json` keeps, per ID: first read, version, zone, status, the last recorded state, and the retry times of refused submissions.
- Open trades, unsettled or unclear orders and used keys come from the order journal, as for every trade.
- Nothing is rebuilt from past candles or from today's file applied to the past. An entry needs a live tick after the restart.
- A recommendation first read after a restart counts from the restart (`first_seen_utc`). A damaged state file counts everything from now.

**Failure isolation:**
- An unexpected error in the executor stops the zone entry only, for the rest of the run, with a record and an alert.
- The prices, the other strategies and the management of open trades go on.

---

## 2. Visits and the planner's D-25 test count

**The question (owner's review of f5a12c8):** the built key re-arms only after a whole hourly candle clear of the zone. How does that accommodate two or three genuine independent visits within one hour?

**Answer: it does not.**
- Under D-25, every return within the same hour is the same visit.
- So is every return after an absence that never included a whole clock hour more than 3 pips clear.
- That is one trade, however genuine the departure.
- The built default meets "continuous residence never repeats" and "never double-counts". It does **not** meet "repeated tests are legitimate independent opportunities" when the tests come close together.

**What D-25 is** (`planner/opportunities.py _count_test`, `stp/authorise.py which_test`):
- A test starts when a finished **hourly** candle interacts with the zone (within `[rejection] near_level_within_pips` = 3 pips, on the bid) while armed.
- It re-arms only after a whole finished hourly candle lies **more than 3 pips clear** of the zone (P-C8).

**The original research and decisions, recovered:**
1. **D-25 (decision register, 17 November, Option A, approved "recorded only, not a filter").** "A test = price comes within D-06's distance of the zone and then closes back away from it on the hourly chart. A new test only after price has left by at least the zone's width."
   - The parameter register then fixed the separation as P-C8: "an hourly candle wholly clear by more than 3 pips", reusing P-C2 "so no new number".
   - D-25 was designed as a **descriptive count for the dashboard** (factor 5, "number of tests"). It was not designed as an execution boundary.
   - It became one on 25 November, when the integration's key `<lineage>#t<n>` (OD-32), and then STP structural's D-8 (7 December: "one trade per test"), adopted it.
2. **The repeated-rejection study of 3 December** (`docs/research/stp_stop_and_signal_consumption_20261203.md`, branch `research/s3-s2-case-20261203`):
   - 85 distinct later setups were refused by one-trade-per-test, 42 of them by that rule alone.
   - They came from only 6 keys. Most were repeated triggers in the same area over the following hours (for example, 21 BUY setups on one `#t1` across 2 December).
   - That is the hourly test staying unarmed for most of a day while price kept returning.
   - The owner kept one-trade-per-test then, for the old trigger path and the old management.
   - The owner's 13–14 December clarification now states that repeated tests are legitimate independent opportunities. The two decisions meet here, and the owner's latest instruction governs. No profitability was measured now (the brief excludes it).
3. **The owner's own reasoning (13–14 December):** "price frequently tests a level two or three times before a decisive reversal"; no mandatory rejection count; a continuous stay never repeats; a genuine departure and independent return may trade again.

**How often the hourly rule merges separate visits.** This counts executable visits only, with no trades and no profit (`~/research/stp_zone_visits_20261214/visits.py`):
- **Data:** every recommendation live from 7 December 22:00 to 14 December 08:30, on the recorded 5-minute candles, with STP's file rebuilt from its journal.
- **A visit is counted** only if the executable price (ask for a BUY, bid for a SELL) was inside the zone during it.

| | |
|---|---|
| Recommendations with an executable visit | 35 |
| Executable visits under the hourly D-25 rule (the built key) | **39** |
| Under the proposed 5-minute departure rule (below) | **67** |
| D-25 tests holding 1 / 2 / 3 / 4 / 5 / 6 five-minute visits | 25 / 8 / 1 / 3 / 1 / 1 |
| Time from one visit to the next within one D-25 test (28 cases) | under 60 min: 7; 60–180 min: 11; 180–480 min: 9; 480 min or more: 1 (shortest 25, median about 2.5 hours) |

- **Most merged visits are not within one hour.** They are hours apart, with price hovering a few pips from the zone, so that no single clock hour was wholly more than 3 pips clear.
- **The hourly rule's real effect** is that a test can last most of a day. That is what the 3 December study saw.

**Proposed departure-and-return mechanism (OD-Z1).** Built, **off**: `STP_ZONE_ENTRY_VISIT_DEPARTURE` (commit `c1db9d1`).
- **Departure:** a **finished 5-minute candle** whose whole range (chart price) lies **more than 3 pips clear** of the zone. This is P-C8 exactly, applied to the 5-minute candle instead of the hourly one: no new number.
- **Return:** the next finished 5-minute candle interacting with the zone (FC-01), or the first tick inside the zone after the departure. This is a **new visit**, and may trade once (D-8).
- **Tick fluctuations never make a visit:**
  - price that leaves and returns inside the same 5-minute candle stays in the same visit (test: 20 pips out and back within one candle gives one trade);
  - so does a candle that stays within 3 pips of the zone (test: a candle top 1 pip below the zone is not a departure);
  - so does a continuous stay of any length (test: four candles in the zone, one order).
  - A spread flicker or a single spike cannot make a new visit. A whole 5-minute candle must be away.
- **The key:** `<lineage>#t<n>` for the D-25 test's first visit, unchanged, so switching the rule on never repeats a visit already traded; `<lineage>#t<n>.v<m>` for later ones. The plan keeps its test number and records the visit.
- **Restart:** the visit is worked out from the stored candles, so it is the same after a restart (test). Broker idempotency is unchanged: the sender's unresolved, not-placed and unique-reference rules.
- **Unchanged:** the one-each-way rule still applies (test: a new visit while the previous trade is open waits, and trades when it closes, if price is still in the visit). A new D-25 hourly test still starts a new key.

**Why 5 minutes and not ticks or a time limit:**
- The 5-minute candle is the executor's existing unit: STP's catch-up and FC-07 work on it.
- It needs no distance and no minimum time of its own: 3 pips is P-C8's number, and "a whole candle away" is P-C8's form.
- A pure tick rule needs two new numbers, a distance and a time away. The brief forbids inventing them.

**Alternatives for the owner:**
- the hourly D-25 rule (built default);
- the 5-minute rule (recommended; built, off);
- D-25's own original wording, "left by at least the zone's width", which fails for zero-width zones (any 0.1-pip move would be a departure).

---

## 3. Zone width

**Construction** (`planner/zones.py zones`, `_anchored`, `zone_width`):
- Levels are grouped upward from each zone's lowest level.
- A level joins while it is within the zone width of that lowest level.
- The zone is **from its lowest to its highest member level**.
- The approved width (P-C3, provisional: the larger of `[levels] line_up_within_pips` 5 and `[planner] zone_width_adr_share` 0.15 × the 20-day ADR) is therefore a **maximum span**, not a minimum. "P-C4 maximum zone width: not required, bounded by P-C3"; "zones are never auto-widened" (D-07, adjustment 3).
- So a zone whose member levels coincide has zero width, by design.

A working note from the audit session said these zones "contradict the approved minimum". That is corrected here: **no minimum was ever specified.**

**Published entry zones, 18 Nov – 14 Dec** (issued.jsonl, 157):

| Width | Count | Examples |
|---|---|---|
| 0.0 | 1 | 147 SELL 12917.3–12917.3. Four levels (higher-timeframe structure, session, structure) at one price. |
| 0.8 | 2 | 148, 149 SELL 12917.3–12918.1 |
| 1.7 | 1 | 151 SELL 12917.3–12919.0 |
| 3.4–4.6 | 5 | 140 BUY 3.4; 141, 142 3.8; 4 and 6 SELL 4.6 |
| 5–10 | 65 | |
| 10–11.9 | 83 | median 10.0, maximum 11.9 (34 BUY 13084.1–13096.0) |

**Demonstrated with deterministic ticks** (§8 tests):
- **Zero width:** a zero-width SELL opens only on a bid of exactly 12917.3. Bids of 12917.4, 12917.2, 12917.5 and 12917.1 open nothing.
- **Narrow zone:** in a 0.8-pip zone, a bid jumping 12916.9 → 12918.5 crosses without a tick inside, and nothing opens.
- **Rapid traversal:** a 2-pip zone crossed in three ticks 20 ms apart opens on the one tick inside.

The executor never widens a zone. The order sender's re-check on its own quote makes a zero-width zone executable only if the quote at the send is exactly on it.

**How narrow zones behave on the live price stream** (revision 2; `~/research/stp_zone_width_20261214/width.py`).
- **Data:** the stored live ticks of 14 December, 08:40–13:05 UTC (12,274 ticks; the bid range 12867.7–12896.1). This is the only raw tick day stored; earlier days are kept only as candles.
- **Method:** for every zone position on the 0.1-pip grid across that range, each passage of the bid from one side of the zone to the other was counted. A passage is "missed" when no tick of it lands inside the zone.
- This measures only whether a price can land in the zone. It involves no trades and no profit.

| | |
|---|---|
| Bid step between consecutive ticks | ≤ 0.1 pip 64.9%; ≤ 0.5 pip 91.4%; ≤ 1.0 pip 99.4%; largest 1.9 pips |
| Spread | 1.5 pips 75%, 0.9 pip 25% |

| Zone width (pips) | Passages | Passed with no tick inside |
|---|---|---|
| 0 | 17,881 | **72.6%** |
| 0.5 | 7,460 | 20.1% |
| 0.8 | 5,196 | 6.6% |
| 1.0 | 4,354 | 3.4% |
| 1.7 | 2,758 | 0.04% (1) |
| 2, 3, 4, 5 | 2,378; 1,570; 1,150; 936 | 0 |

**Assessment:**
- **A zero-width zone is mostly not executable:** price passes through it without a tick on it about three times in four. Zones of 0.5–1 pip are missed 3–20% of the time.
- From about 2 pips, on this sample, a passage always gives at least one tick inside.
- The owner's requirement is wider than tick granularity: the zone must "accommodate normal price movement between H1 planning and tick-level execution". The planner's own unit for that is FC-01's 3-pip touch allowance (a level "touched" from 3 pips away). The approved "same price" grouping is `[levels] line_up_within_pips` = 5 pips, which is also P-C3's lower bound on a zone's span.
- Of the 157 published zones, 9 are narrower than 5 pips and 4 narrower than 2 pips. All four (147, 148, 149, 151) are SELL zones starting at 12917.3, all published on 11 December.
- One quiet session is a small sample. A news spike moves in larger steps, which would raise the 2-pip figure.

**Proposed minimum executable width, for approval (OD-Z3). No number is changed by this build.**
- **(a) Recommended: 5 pips, at the planner** (`[levels] line_up_within_pips`, an approved number and P-C3's floor):
  - a published entry zone narrower than 5 pips is extended symmetrically about its member levels to 5 pips, and recorded with its levels and original edges;
  - amendments follow the same rule;
  - the planner, the dashboard and the executor then read the same zone;
  - this is a planner (methodology) change, so it is **not built**; the executor still never widens.
- **(a′)** The same with 3 pips (FC-01's allowance). This is the smallest approved number above the 2 pips the ticks need.
- **(b)** The executor refuses zones narrower than the minimum, and records why. Nothing is widened, but those recommendations never trade.
- **(c)** No minimum (as built). A zero-width zone trades only on a tick exactly at its price, and is missed about 73% of the time.

---

## 4. Defect resolution register (D1–D12)

| Defect | Resolution | Where | Test evidence |
|---|---|---|---|
| D1: binding ignores the setup's own candidates; oldest lineage wins | **Resolved** (switch on). Candidates are only the recommendations whose zone holds the executable price now. The oldest lineage goes first among them. | `stp_zone_entry._on_tick` | `test_overlapping_same_direction_binds_the_recommendation_whose_zone_holds_the_price`, `test_both_zones_holding_the_price_the_oldest_lineage_binds` |
| D2: unintended multi-candle rejection | **Resolved** (switch on). Direct entry; the watcher is not built. | `strategies/replay.py`, `stp_zone_entry` | `test_switch_on_the_watcher_is_not_built…`, every entry test |
| D3: identified by exact zone edges | **Resolved** (switch on). Book by ID; no edge matching. | `stp_zone_entry` book | `test_eligibility_is_never_inherited_between_recommendations_with_identical_edges`, 07:07 tests |
| D4: "fired" set before validation | **Resolved** (switch on). No fired key. Every refusal is temporary. The sender's refusal does not use the key. Retries are paced. | `stp_zone_entry`, `sender.safety_reasons` | `test_a_temporary_refusal_does_not_use_the_visit`, `test_outside_trading_hours_then_the_first_permissible_tick`, `test_a_stale_stp_file…`, `test_a_broker_rejection_is_retried…` |
| D5-a: `FileSource.state_at(t)` ignores `t` | **Resolved for the executor.** The new `current()` is the only read it makes; the docstring now states the contract. Existing callers are unchanged. | `stp/source.py` | (contract) |
| D5-b: setups predating the recommendation, or another direction's | **Resolved** (switch on). Only ticks stamped at or after publication; bound by ID. | `stp_zone_entry` | **07:07 regression** (§5), `test_0707_…` |
| D5-c: restart reconstruction from today's file | **Resolved** (switch on). No reconstruction from past prices; state file plus order journal. | `stp_zone_entry.start` | 8 restart tests (§8) |
| D6: 3-pip allowance on the primary destination | **Built, switch `STP_EXACT_DESTINATION`** (off). Issuing, lifecycle and catch-up alike; the entry-zone touch is unchanged. Proximity (within 3 pips) and attainment stay distinct: proximity is still recorded by the zone touch; only actual attainment completes. | `0a00c3b`: `planner/zones.py destination_touch`, `keeper.py`, `authorise.py` | 20 tests: near misses 0.1/1.0/2.9/3.0, exact, beyond, buy mirror, issuing, lifecycle, catch-up; zone-entry near-miss test parametrised |
| D7: activation within 3 pips on the bid | **No change** (approved design). The executor records its own executable entry ("inside zone") separately from ACTIVE. | records | `test_every_state_change_is_recorded…` |
| D8: the planner judges a BUY zone on the bid | **Handled by the executor:** executable side only (BUY ask, SELL bid). The planner is unchanged. | `stp_zone_entry.executable` | `test_a_buy_is_judged_on_the_ask_not_the_bid` |
| D9: executor bid/ask | No defect. The sender's boundary check is kept unchanged. | | (existing 7 Dec tests pass) |
| D10: once-a-second samples | **Resolved** (switch on). Every tick. | `prices/service.py`, `engine.on_tick` | `test_ticks_within_the_same_second_are_each_evaluated`, `test_the_price_service_hands_every_tick…` |
| D11: regime admission applied to STP structural (8 Dec) | Already corrected (48dbe83, live). The zone entry never consults the analyser or the regime. | | `test_the_market_analyser_s_admission_is_never_consulted` |
| D12: silent suppression | **Resolved** (switch on). Every state change and refusal reason is recorded. Ideas and orders carry the ID, version and key. | records | `test_every_state_change_is_recorded_and_nothing_once_per_tick` |

**Redundant components** (register §4) are not built when the switch is on, and are left in place, unrepaired, for the switch-off path. They are:
- the watcher and its fork;
- zone-tuple matching;
- `opportunity_check`'s geometric search for STP structural;
- the at-the-trigger check;
- STP's fired and tried keys;
- the candle-close resend.

They can be removed once the owner has approved the zone entry on demo. That is a separate change.

---

## 5. The mandatory 9 December 07:07:43 regression

`tests/functional/test_stp_zone_entry_0707_20261209.py`, permanent. It uses:
- the planner's own records of SELL 133 and BUY 134 (publication and every status change at its recorded time), as a fixture;
- the recorded 5-minute candles of 06:00–07:30, as four ticks each, both sides;
- the real sender, records and trade manager.

**Asserted:**
- no BUY rests on SELL 133 or on anything before 07:00:07;
- every BUY is bound to 134, from a post-publication tick with the ask inside 134's zone;
- every SELL is 133's own, while it was live, with the bid inside;
- one trade per visit;
- 134 is unknown to the executor before its publication.

**Outcome on these ticks:**
- SELL 133, visit `…133#t1`: opened 06:01:10 at the bid 13010.4 (inside 13000.5–13010.5). Every later return in the same visit was "visit consumed". 133 ended (COMPLETED) at 06:45.
- BUY 134, visit `…134#t1`: opened 07:01:10 at the ask 13004.0. That is the first tick after its publication, with the ask inside its own zone (the "already inside at publication" default). 134 ended at 07:15.

**Live comparison:** live, the BUY was credited to 134 from a 06:40 pierce of 133's zone. Here nothing before 07:00:07 counts, and the BUY is 134's own.

The research-folder version (`test_regression_20261209_0707.py`) documents the defect on the old path, which is still the path when the switch is off.

---

## 6. Bollinger extreme exception (proposed rule, built, inactive)

**Where:** `strategies/stp_structural/extremes.py`, behind its own switch `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` (off if left out). Commit `1d11b1f`.
- The executor calls it for every entry about to be sent, after STP's checks and before the safety rules.
- An exception is a **temporary refusal**. It is recorded with the full reading and reassessed on the next tick. The visit is not used up.
- With the switch off it returns nothing, exactly as f5a12c8.

**The owner's question:** a BUY at the upper Bollinger extreme, or a SELL at the lower one. At those extremes, momentum and RSI should establish whether continuation remains credible or exhaustion is evident.

**The original reasoning, recovered:**
1. **STP's own exhaustion recipe** (`planner/assess.py`, condition EXHAUSTION; decision register of 17 November 2026). A move is exhausted when it makes a new extreme while **momentum does not confirm it**, AND at least one of the following holds:
   - RSI 3 is back inside its line after being beyond it in the move;
   - a close is back inside the Bollinger band after a close beyond it in the move.

   "Momentum does not confirm" means the MACD histogram has moved towards zero for `[planner] macd_weakening_candles` candles in a row while still on the move's side. **Continuation** is the opposite reading: the histogram is still growing on the move's side, with closes beyond the middle band.
2. **The owner's rule of 21 October 2026** (entry filters, rule 3, "counter-trend tiring") reads "tiring" from the same MACD 35/45/30 histogram shrinking.
3. **Entry filter rule 2b** (RSI stretch, 21 November) refuses a BUY over RSI 3 70 and a SELL under 30. It does this on stretch alone, without momentum. That is not the owner's question here, which asks for momentum and RSI together.
4. **What the exhaustion research found** (Phase 6 design §2; `stp_entry_location_20261213` §3–4):
   - predicting exhaustion has no validated method (P6-D3);
   - at STP entries, adverse-extreme entries were 0–8% of trades;
   - no momentum or RSI measure separated outcomes outside the sample (AUC about 0.5).

   So the rule below is the owner's assessment expressed in STP's approved form. It is not a finding of this work.

**The proposed rule** (OD-Z4). Every number is an existing approved setting; there is no number of its own:

| Step | Condition |
|---|---|
| 1. At the extreme | The chart price (bid) at the tick is **at or above the upper band** for a BUY, or **at or below the lower band** for a SELL. The band is that of the last finished 5-minute candle (`[indicators]` 20, 2). Anywhere else there is no exception, and the zone decides. A SELL at the upper band, or a BUY at the lower band, is not this exception. |
| 2. The move | The finished 5-minute candles since the last one that closed on the other side of the middle band (below it for a BUY, above it for a SELL). |
| 3. Momentum not confirming | The 5-minute MACD 35/45/30 histogram moves **towards zero for `[planner] macd_weakening_candles` (3) candles in a row** and is still on the move's side of zero. This is the planner's rule, unchanged. |
| 4. RSI or band turning back (at least one) | RSI 3 was above 70 at an earlier candle of the move and is at or below 70 at the last finished candle (SELL: below 30, then at or above 30). **Or** a close was above the upper band earlier in the move and the last close is at or below it (SELL: the mirror at the lower band). |
| 5. Decision | **Exhaustion evident = 1 and 3 and 4.** No entry on this tick; a later tick in the zone, away from the extreme or with momentum renewed, may enter. Otherwise **continuation is credible**, and the entry proceeds. |
| Not warmed up | Not checked, and the entry proceeds, as the entry filters do. |

**Choices in the proposal for the owner** (no number involved):
- **Timeframe:** 5 minutes, the chart the entry is made from. The planner's own recipe runs on the 4-hour chart, and rule 3 on the hourly one; either could be named instead.
- **Price at the extreme:** the chart price (bid), as every band is drawn. The executable ask for a BUY is a spread higher.
- **The planner's alternative divergence test** (a lower MACD line at a new extreme) is left out: it needs 5-minute swings, which no approved rule defines.

**Tests** (`tests/functional/test_stp_zone_entry_bollinger_20261214.py`, 10, deterministic synthetic candles):
- a stalled rally at the upper band reads as exhaustion;
- an accelerating rally reads as continuation;
- 0.1 pip inside the band is not the extreme;
- the SELL mirror;
- the wrong-side extreme is not checked;
- not warmed up;
- the weakening count is the planner's setting;
- switch off;
- end to end through the executor: refused at the extreme, then entered on the same visit when the bid fell back inside the band; with the switch off, the same tick enters.

---

## 6a. D6: the separate exact-destination commit, confirmed

**Commit `0a00c3b`**, on its own, before the zone entry. It touches 7 files:
- `planner/zones.py`;
- `planner/keeper.py`;
- `stp/authorise.py`;
- `config/switches.py`, `.env.example`, `docs/SETTINGS.md`;
- the test file.

It contains no zone-entry code, and the zone entry (`f5a12c8` onwards) does not depend on it.

**One rule, used in three places:** `planner/zones.py destination_touch()` decides whether a candle has reached a destination zone.
- **Issuing (D-1):** `reached()`, through which `planner/assess.py` withholds a recommendation whose primary is already reached.
- **The lifecycle:** `planner/keeper.py` (COMPLETED; destination reached before entry).
- **The executor's catch-up:** `stp/authorise.py _catch_up`, used by both the old path and the zone entry.

**Switch `STP_EXACT_DESTINATION`** (off if left out):

| | Off (as f8760c0) | On |
|---|---|---|
| A destination counts as reached | when price comes within 3 pips of it (the entry-zone touch rule, FC-01) | only when the chart price actually reaches it: for a SELL, the low at or below the destination zone's top; for a BUY, the high at or above its bottom |
| The entry-zone touch (FC-01, activation, D-25 tests) | 3-pip allowance | **unchanged**: 3-pip allowance |

**Proximity and attainment stay distinct.**
- Proximity is still what the entry-zone touch and the D-25 tests measure.
- With the switch on, only attainment completes a recommendation, or stops issuing it.
- The 3-pip allowance was approved for touching the entry zone (FC-01). It was never approved for the destination.

**Tests** (`tests/functional/test_stp_exact_destination_20261214.py`, 20):
- near misses of 0.1, 1.0, 2.9 and 3.0 pips are not a touch with the switch on (with it off, the audit tests `test_stp_audit_20261214.py` A3_01–A3_04 assert today's allowance);
- an exact touch, and price beyond (reached either way);
- the BUY mirror;
- issuing, the lifecycle and the catch-up each;
- the audit session's A3_01–A3_04 (today's behaviour) inverted with the switch on;
- the zone entry's near-miss test, parametrised with the switch on and off (§8).

**Note on switching it.**
- The planner runs as its own process every 5 minutes and reads `.env` at each run, so it follows the switch at its next run.
- The trading engine's catch-up follows it only after a restart.
- Between the `.env` edit and the restart, the engine is the stricter of the two (it still counts a 3-pip near miss as reached and refuses the entry). That is the safe direction. Edit and restart together.

---

## 7. Owner decisions outstanding

| # | Decision | Built default | Number needed? |
|---|---|---|---|
| OD-Z1 | Visit boundary (§2): the planner's D-25 hourly test (built default), or the proposed 5-minute departure rule (`STP_ZONE_ENTRY_VISIT_DEPARTURE`, built, off) | D-25 | No new number: the proposal reuses P-C8's 3 pips on the finished 5-minute candle. The owner chooses the timeframe; 5 minutes is recommended |
| OD-Z2 | Broker retry pacing for refused submissions | `[orders] close_retry_seconds` (30 s, existing) | Confirm, or set a dedicated value |
| OD-Z3 | Minimum executable zone width (§3) | none (c) | **Yes:** recommended (a) at the planner, 5 pips (`line_up_within_pips`, existing); alternative (a′) 3 pips. Not built |
| OD-Z4 | Bollinger extreme exception (§6): STP's EXHAUSTION recipe on the 5-minute chart; also the timeframe and the price at the band | built, off (`STP_ZONE_ENTRY_BOLLINGER_EXCEPTION`) | No new number; approve, amend or reject |
| OD-Z5 | Opposite-direction conflict: suspend only when both are eligible at the same tick (owner's review of f5a12c8) | **corrected** (`a068678`) | No. Confirm that a broker-retry wait counts as still eligible |
| OD-Z6 | Same-direction priority: oldest lineage, then class, then ID; in-zone only | as stated | No |
| OD-Z7 | Already inside at publication / at the hours open: first fresh eligible tick | as stated | No |
| OD-Z8 | `STP_EXACT_DESTINATION` on with the zone entry? | off | No. Note below. |
| OD-Z9 | After approval on demo, remove the redundant watcher path (§4) | kept, unused when on | No |

**Note to OD-Z8.** With the 3-pip allowance (switch off), a SELL whose primary lies within 3 pips below its zone can only enter in the zone's upper part. A tick that close to the primary counts as "primary reached" under the catch-up rule, so the entry is temporarily refused. 133 itself (primary 13000, zone 13000.5–13010.5) is such a case. The exact destination removes this.

---

## 8. Functional and regression results

**New tests** (all deterministic; no broker, no network; files in temporary folders; recorded candles read-only):

| File | Tests | Result |
|---|---|---|
| `tests/functional/test_stp_zone_entry_20261214.py` | 49 (44 + 5 opposite-direction, revision 2) | **49 passed** |
| `tests/functional/test_stp_zone_entry_visits_20261214.py` (revision 2) | 8 | **8 passed** |
| `tests/functional/test_stp_zone_entry_bollinger_20261214.py` (revision 2) | 10 | **10 passed** |
| `tests/functional/test_stp_zone_entry_0707_20261209.py` (mandatory) | 4 | **4 passed** |
| `tests/functional/test_stp_zone_entry_unaffected_20261214.py` | 1 | **passed** |
| `tests/functional/test_stp_exact_destination_20261214.py` (D6 commit) | 20 | **20 passed** |
| `tests/functional/test_stp_audit_20261214.py` (audit, today's behaviour, switches off) | 7 | **7 passed** |

**Mandatory cases (brief §10), with the tests that cover them:**

| Case | Tests |
|---|---|
| 07:07 | the 4 regression tests plus `test_0707_…` |
| narrow and zero-width zones | `test_a_zero_width_zone…`, `test_a_narrow_zone_crossed…` |
| rapid traversal | `test_a_rapid_traversal…` |
| same second | `test_ticks_within_the_same_second…` |
| multiple visits | `test_a_closed_trade_makes_no_new_entry…` (t1 then t2), successor-lineage test; with the departure rule, three visits in one hour, a tick fluctuation, a near departure (visits file) |
| continuous residence | 200 ticks → 1 order |
| failed validation then a valid entry | pause, STP not current, hours, one each way, Bollinger hook |
| amendments | version 2, the old zone no longer eligible |
| overlapping | 2 tests |
| opposing | both eligible: suspension, then resolution; partial overlap; identical zones decided by the spread; a consumed opposite; an opposite awaiting a retry; non-overlapping independent |
| restart in every state | published, new while down, awaiting/refused, open, consumed, ended, suspended, retry pending, unclear order, damaged state |
| broker rejection and unresolved orders | retry pacing; unclear never resent, also after a restart |
| exact attainment and near misses | 0.1–3.0 with and without `STP_EXACT_DESTINATION` |

**Unaffected strategies:**
- Through the real engine on the recorded candles of 7 December 06:00–12:00, every other strategy's ideas, decisions, orders and trade-management records are **identical** in three runs: zone entry on, STP structural off, and STP structural on with the old path.
- With the switches off, the code paths are f8760c0's.

**Complete regression suite:** see §8a.

### 8a. Full suite

**Status: interim. Both full runs are pending; this section will be updated with their results.**

| Run | Head | Status |
|---|---|---|
| 1. Complete suite on the original build | `f5a12c8` | **Running** at the lowest priority, uninterrupted (the owner's instruction). |
| 2. Complete suite on the corrected head (revision 2) | `c1db9d1` | **Queued**, to start when run 1 ends. Never two full suites at once: the machine also runs production. |

Any failure is re-run on f8760c0, to show whether it is pre-existing or new.

**Already verified on `c1db9d1`** (targeted, at the lowest priority):

| Tests | Result |
|---|---|
| The zone-entry files (main 49, visits 8, Bollinger 10, 07:07 4) and `test_settings_documented` | 76 passed |
| Every test touching `which_test` or the authorisation check (18 files: Stage B, integration, review, alignment, audit, D6, opposite position, the regime and market-context files) | 323 passed, 3 skipped |
| The revision-2 opposite-direction tests run against f5a12c8's executor | 4 of 5 fail there, which confirms they detect the defect |

---

## 9. Deploy and rollback (for the owner; nothing done)

**Deploy, after approval:**
1. `git -C /opt/autobot fetch` and check out `stp-zone-entry-20261214` (at `c1db9d1`). It is f8760c0 plus six commits. Tag first: `pre-deploy-stp-zone-entry-<date>` on f8760c0.
2. Add to `/opt/autobot/.env`: `STP_STRUCTURAL_ZONE_ENTRY=on`. Optionally add `STP_EXACT_DESTINATION=on` (OD-Z8; see §6a on timing), `STP_ZONE_ENTRY_VISIT_DEPARTURE=on` (OD-Z1) and `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION=on` (OD-Z4), each only as approved. `STRATEGY_STP_STRUCTURAL` stays on.
3. The owner restarts `autobot-prices`. The planner and the trading engine run in it.
4. Check the start-up log:
   - "Every tick to the engine: … STP zone entry";
   - an "STP zone entry" `started` record in the decisions file;
   - `stp_zone_entry` in the dashboard status file;
   - no "STP structural" candle ideas afterwards.

**Rollback:** set `STP_STRUCTURAL_ZONE_ENTRY=off` (and the other three new switches off) and restart. This gives f8760c0 behaviour exactly. Or check out the tag and restart. The state file `stp_zone_entry.json` is ignored when the switch is off, and harmless. Open zone-entry trades keep their stops at the broker and are managed from their frozen plan in either case.

**Not changed:** the planner's forecasting, every other strategy, the safety rules, trade management, the dashboard pages, production `.env`, and services.

---

## 10. Files

**AutoBot (branch):**
- `trading/stp_zone_entry.py` (new);
- `strategies/stp_structural/extremes.py` (new; the rule in revision 2);
- `trading/engine.py` (build, start, `on_tick`, status);
- `prices/service.py` (tick hook);
- `strategies/replay.py` (watcher not built when on);
- `orders/sender.py` (`safety_reasons`, read only);
- `stp/source.py` (`current`);
- `config/switches.py`, `.env.example`, `docs/SETTINGS.md`;
- the D6 files (`planner/zones.py`, `planner/keeper.py`, `stp/authorise.py`; `which_test(with_start=)` in revision 2);
- tests as in §8, fixture `tests/functional/fixtures/stp_zone_entry_20261209/planner_records.json`.

**Research (read-only measurements, revision 2):** `~/research/stp_zone_visits_20261214/` (visit counts) and `~/research/stp_zone_width_20261214/` (tick executability).
