# STP planner → STP structural executor: consolidated defect register, correction architecture and owner decisions

14 December 2026. This is a software defect investigation. It contains no profitability research and no optimisation, and the planner's forecasting method is untouched. **No production change, no deployment, nothing built.**

**Build inspected:** f8760c0, the deployed build (`/opt/autobot` HEAD, no tracked modifications). Line numbers refer to it.

**Who did what.** Two sessions did the work in parallel and the owner asked for one register:
- D1–D5, D11, D12, the restart investigation and the 07:07 regression test come from the executor defect session (`~/research/stp_executor_defects_20261214`).
- D6–D10 come from the functional audit session (`~/research/stp_audit_20261214/wt`, branch `audit/stp-functional-20261214`; deterministic tests `tests/functional/test_stp_audit_20261214.py`, **7 passed**). Its commit is 65440e1, made with `--no-verify` (its own 7 tests run, not the whole suite); carried onto the redesign branch as d8a8950 (see `stp_zone_entry_implementation_20261214.md`).

## 0. Summary

**Overall verdict.** The executor does not faithfully execute the planner's instructions. The faults fall into three kinds, and they share one root cause: the executor identifies a recommendation by **zone geometry**, not by its **ID**, and it tracks a recommendation by **time-free state**.

| Kind | Defects | What happens |
|---|---|---|
| Identity | D1, D3, D5-b | The trade can bind to a recommendation the setup never formed at. Eligibility can come from another recommendation, from the opposite direction, or from before publication. |
| Mechanism | D2 | A multi-candle bounce (pierce → reversal candle → confirmation → trigger) is required. The owner never intended it. In zones it places the trigger beyond the zone, so 85 of 130 live ideas were refused "at the trigger". |
| State and timing | D4, D5-a, D5-c, D10, D12 | Failed attempts consume the opportunity. The live file is used as if it were history. Restart rebuilds from today's file. Live peeks use once-a-second samples. Some drops leave no record. |

On top of these:
- **D6:** the 3-pip touch allowance is applied to the primary destination. This ends opportunities and refuses entries 0.1–3 pips before the target is really reached.
- **D11:** for 10½ hours on 8 December the market analyser's regime admission blocked STP structural. It is corrected in the deployed build, but it left no live trace.

**The 9 December 07:07:43 BUY** (order AB261209070745-68dc2060) opened on a BUY setup that pierced **SELL** recommendation 133's zone at 06:40. It was credited to **BUY** recommendation 134, which was published 20 minutes later, at 07:00:07, with identical zone edges. It is now a mandatory regression test (§2).

**Evidence base:**
- **Deterministic tests on the deployed modules.** 8 defect tests plus 3 regression tests from this session, and 7 tests from the audit session. All are isolated: fake or stored data, no broker, no network, nothing written to production.
- **Live records.** `decisions.jsonl` from 7 Dec 22:36 to 14 Dec 09:00 UTC: 130 live STP structural ideas. Of these, 89 were refused by STP structural's own check (85 at the trigger), 32 by the safety rules, and 9 opened. Also the planner's `issued.jsonl` and `recommendations.jsonl`, and the price service log.
- **Live-path reproduction.**
  - `sweep.py` runs the production `StpStructural` class over the stored candles with STP's file rebuilt from the planner's journal at each candle's processing time.
  - It **reproduces every one of the 132 live idea candles**.
  - Its only 3 extras (9 Dec 11:55, 13:45, 14:20 BUYs) fall in 11:56–14:30 on 9 Dec, when live trading was stopped by the known half-close crash (StopIteration, engine.py:704).
  - Every live idea can therefore be matched to the candidates the strategy produced and the recommendation the check bound (`join.py`).

---

## 1. Defect register

Each entry gives the source location, expected behaviour, actual behaviour, reproducible evidence and the proposed correction. The **Disposition** line says whether the direct zone-entry executor (§3) removes the machinery, so the defect needs **no repair**, or whether it must be **corrected** in any case.

### D1: binding ignores the setup's own candidates; the oldest lineage wins

- **Source.**
  - `stp/authorise.py:192-226` (`opportunity_check`). `near` holds every live same-direction recommendation whose zone the rejection candle *interacts with* (3-pip allowance). It is sorted by oldest lineage, then class, then distance. `idea.context["stp_candidates"]` is never read.
  - The candidates are built at `strategies/stp_structural/strategy.py:103-115`.
  - `entry_check` (`strategy.py:196-233`) checks the zone of the **bound** recommendation.
- **Expected.** The trade binds to the recommendation the setup formed at, and opens on that recommendation's zone, stop, destinations and D-8 key.
- **Actual.** Any live same-direction recommendation near the rejection candle can bind. The zone and plan used are then the oldest lineage's.
- **Evidence.**
  - `test_d1_legitimate_entry_refused_against_another_recommendations_zone`: candidate B, A binds, and the entry is refused "outside the entry zone 13050.0-13060.0" while the bid 13046.0 is inside B.
  - `test_d1_wrong_plan_when_both_zones_contain_the_price`: A's stop and primary are used.
  - Live, 3 refusals bound to the older lineage 20261204-1400-100 while the executable price was inside the setup's own candidate:

    | Time (UTC) | Side | Executable price | Candidate whose zone contained it | Other rule that also refused it |
    |---|---|---|---|---|
    | 8 Dec 00:50:02 | SELL | bid 12989.4 | 114 | trading hours |
    | 8 Dec 02:00:02 | SELL | bid 12989.8 | 114 | trading hours |
    | 8 Dec 08:32:11 | SELL | bid 12988.5 | 119 | one-each-way |

    All three were also refused by other rules.
  - 21 live ideas had several candidates.
- **Correction.** Bind by recommendation ID (requirement R1).
- **Disposition.** Removed by the direct executor: an entry is created *for* one ID. `opportunity_check`'s geometric search must not be repaired.

### D2: unintended multi-candle rejection requirement (specification defect)

- **Source.**
  - `strategies/stp_structural/strategy.py:79-117` (its own `RejectionWatcher(design_only=True)`, bounce triggers only, line 100).
  - The "at the trigger" check, `strategy.py:216-223`.
  - `stp/authorise.py:183-196` (a rejection candle is required).
- **Origin.** The code implements the written design exactly; it is not a coding slip.
  - Design `stp_strategy_design_20261207` rev 2 (d74beb9) offered Decision D-3: (a) "the confirmed rejection" (marked Recommended), (b) "entry at the zone with no confirmation", and (c).
  - Rev 3 (08fdf2f) records "(a) was approved". §10.1(1) says "A confirmed rejection is still required."
  - It was built in cb29b47. The owner now states this was never the intention. The divergence is between the design record and the owner's intent.
- **Expected (owner).** Open in the recommendation's direction when the executable price is inside its zone.
- **Actual.**
  - 85 of 130 live ideas were refused "at the trigger: … outside the entry zone". In 83 of them price was already beyond the zone in the recommended direction.
  - The audit session (D8) finds 50 BUY trigger refusals, a median of 6.1 pips outside.
  - The production test `test_example_3_late_confirmation_outside_the_zone_is_not_sent_or_chased` asserts this behaviour.
- **Correction.** Replace it with the direct zone-entry executor (§3, R3).
- **Disposition.** Replaced.

### D3: a recommendation is identified by its exact zone edges

- **Source.**
  - `strategies/stp_structural/strategy.py:103-107`: a setup remembers only the (low, high) it pierced (`rejection/watch.py:248`), and matches live recommendations by equal edges.
  - `stp/levels.py:36-50 with_stp`: a price already taken by another zone is dropped, so shared edges vanish.
- **Expected.** A setup belongs to recommendation IDs. A revision (same ID) keeps it. Another recommendation with equal edges is not matched.
- **Actual.**
  - **D3-a.** After an edge revision a completed setup is dropped silently: `if not mine: continue`, with no record.
  - **D3-b.** A setup is credited to any recommendation with identical edges, including the opposite direction and one published later.
- **Evidence.**
  - `test_d3_a_zone_revision_silently_discards_a_complete_setup`: the live 9 Dec 02:00 amendment of 132, 13021.2 to 13021.1.
  - D3-a, live this week: 4 revisions, no complete setup lost.
  - D3-b, live: drove the 07:07 trade (D5-b, §2).
- **Correction.** Identity is the recommendation ID. An amendment updates that ID's eligibility immediately (R6).
- **Disposition.** Removed by the direct executor: no watcher levels, no tuple matching.

### D4: the per-candle "already fired" key is set before validation

- **Source.**
  - `trading/engine.py:961-977` (`_live_entries`): `self.fired.add(key)` (strategy, direction, candle start) runs before `_place`, and a refusal keeps the key.
  - `engine.py:346-372` (`_take_new_candles`): `already_sent_live`, so the idea is not sent at the close.
  - The main watcher's setup has already ended.
- **Expected.** A refusal for a transient reason (quote just outside the zone, quote not current, STP file not current, stale price) does not consume the opportunity.
- **Actual.** The first attempt in a 5-minute candle blocks every later tick and the close. The setup is then gone.
- **Evidence.**
  - `test_d4_fired_key_set_before_validation_blocks_later_valid_entries_in_the_candle`: three ticks, one `_place` call.
  - Live 8 Dec 02:00:04 SELL refused on the quote, 0.1 pip outside the zone, then `already_sent_live: true`. It was outside trading hours in any case.
  - No lost trade was demonstrated this week. Under direct entry it would bite on every transient refusal.
- **Correction (R7).** For STP structural, attempts are keyed by (recommendation ID, D-25 test). Only an accepted order, or a *final* refusal, consumes the key. Transient refusals allow a retry on a later tick.
- **Disposition.** The per-candle `fired` key is replaced for STP structural. It is unchanged for other strategies.

### D5-a: `FileSource.state_at(t)` ignores `t`

- **Source.** `stp/source.py:28-40`. It is used with past times by `StpStructural.on_candle` (`strategy.py:93-94`).
- **Expected.** The state as at `t`, or no caller asking the live source for the past.
- **Actual.** Today's file for any `t`.
- **Evidence.** `test_d5_filesource_state_at_ignores_its_time`.
- **Correction.** The live source answers "now" only (rename it `current()`). History comes from the planner's journal (R8).
- **Disposition.** Correct. It is small and needed by R8.

### D5-b: setups predating their recommendation, or started by another direction's zone, are authorised

- **Source.**
  - `strategy.py:65-68` `zone_levels` → `stp/levels.py with_stp`: zones of both directions become levels for both BUY and SELL setups.
  - D3-b edge matching.
  - `stp/authorise.py:183-226`: no check that the rejection candle began at or after `created_utc`. The planner's own lifecycle rejects exactly that ("began before the recommendation was created … not an activation").
- **Expected (R2).** No eligibility from before publication, or from another recommendation.
- **Actual and live evidence.**
  - **9 Dec 07:07:43 BUY opened** on a 06:40 pierce of SELL 133's zone, bound to BUY 134, which was published at 07:00:07 (§2).
  - **8 Dec 09:22:24 BUY opened** on 121, published at 09:00:0x. It possibly rested on the 09:00 candle, which began before publication: the setups' rejection candles were 09:00 and 09:05, and the live record does not keep which one fired.
  - 10 live ideas had a candidate created after a setup's rejection candle. 4 were opposite-direction starts.
- **Evidence.**
  - `test_d5_binding_accepts_a_rejection_candle_from_before_the_recommendation_existed`;
  - `test_d5_a_buy_setup_is_started_by_a_sell_recommendations_zone`;
  - the regression tests in §2.
- **Correction.** Eligibility exists only for (ID, direction) from the moment the executor has seen that ID published, and only on ticks at or after then.
- **Disposition.** Removed by the direct executor. The regression test stays.

### D5-c: restart reconstruction uses today's file for every past candle

- **Source.** `trading/engine.py:222-223` (`tracker.replay(now); runner.step()`) → `strategies/replay.py:268` `stp_structural.on_candle(c)` → `state_at(c.start)`, which returns today's file (D5-a).
- **Expected (R8).** After a restart, only state that was historically valid.
- **Actual.** The week's candles are replayed against the zones live at restart. Zones published later can start setups on earlier candles, and D5-b then authorises them. Zones since ended or revised are missing.
- **Evidence.**
  - `test_d5_restart_rebuilds_setups_from_before_publication_and_they_trade_live`: restart 09:22, BUY published 09:20, a candidate from the 09:00 candle, authorised.
  - Live: 10 service starts in the period (7 Dec 22:36; 8 Dec 11:23, 11:24, 14:36, 22:02; 9 Dec 09:35, 14:30, 21:18; 10 Dec 10:29; 14 Dec 08:39). The 11:23 start was replaced 1 minute later, so 9 were simulated. `restarts.py` replays the live process with each restart's rebuild done the deployed way: it reproduces all 132 live idea candles, the same as without the restarts. None of the simulated restarts created or lost a live idea, so the defect is confirmed in code and by test but had **no live effect this week**. (The same 3 extras fall in the 9 Dec crash window.)
- **Correction.** Under direct entry there is no multi-candle setup to rebuild. Restart recovery keeps only:
  - the open trades and orders, and the used D-8 keys, from the order journal (as today);
  - per-ID attempt state, persisted (§3.6).
  Eligibility is evaluated afresh on live ticks.
- **Disposition.** Removed with the watcher. D5-a is still corrected so nothing can repeat it.

### D6 (audit session): the 3-pip allowance is applied to the primary destination

- **Source.**
  - `planner/zones.py:291 interacts` (near = `[rejection] near_level_within_pips` = 3), reused for destinations at:
    - `planner/keeper.py:284` (COMPLETED, and "destination reached before entry");
    - `planner/zones.py:310 reached` → `planner/assess.py:465` (issuing, D-1) → `planner/opportunities.py:304`;
    - `stp/authorise.py:96-125 _catch_up`, called by `entry_check`, which runs on the finished candles, the forming candle and the live tick.
- **Expected.** "Destination reached" means price reached the primary, consistent with the executor's own exits (STP_SPREAD_AWARE_EXITS, `strategy.py:267-291`: the SELL closes on the bid at the target exactly). FC-01 approved the allowance for **entry-zone** touches only.
- **Actual.** A candle 0.1–3.0 pips short counts as reached, on the bid, in all three places.
- **Root cause.** The zone-touch helper is reused for destinations.
- **Evidence.**
  - Audit tests `test_A3_01` to `test_A3_04`. In A3_04 the catch-up refuses on a live bid 3.0 pips from the primary and allows at 3.1.
  - Live:
    - 51 of 58 COMPLETED were short by bid;
    - 32 of 39 "destination reached before entry" were short by 0.1–3. In 11 of those the executable price then entered the original zone before the primary was really reached. Examples: 20261208-0700-118 (1.2 short), 20261201-1000-78, 20261123-0900-11;
    - executor refusal 9 Dec 06:41:09, SELL 129, "primary destination 13000.5 was reached by the forming 5-minute candle": that candle's bid low was 13002.4, 1.9 short.
- **Correction.** Add `zones.touches_price` with no allowance (SELL: bid low ≤ primary; BUY: bid high ≥ primary). Use it in keeper.py:284, opportunities.py:304 and `_catch_up`, behind `STP_EXACT_DESTINATION` (off = today). Whether `assess.py:465` (issuing) changes too is an owner decision (§5, Q8).
- **Defect or design.** Defect: planner and executor are inconsistent, and FC-01 covers zones only.
- **Disposition.** Correct. Not redundant: completion and catch-up still decide when an ID stops authorising.

### D7 (audit session, design): zone activation within 3 pips on the bid

- **Source.** `planner/keeper.py:285` (WAITING→ACTIVE via `interacts`), and the D-25 test count.
- **Status.** As approved (FC-01, acceptance test T-16): 3.0 activates, 3.1 does not.
- **Live.** 24 of 102 activations were within 3 pips only; in 28 of 102 the executable side was outside the zone in the activating candle.
- **Effect on execution.** None: WAITING and ACTIVE both authorise.
- **Correction.** None. Under direct entry, record the executor's own "executable entry" time separately from ACTIVE.
- **Disposition.** No change.

### D8 (audit session, design): the planner and Stage B judge a BUY zone on the bid

- **Source.** `[chart] price = "sell"`; `planner/measure.py:36 side_of`; `stp/authorise.py:195`; `keeper.py:285`.
- **Status.** As specified: every level uses the chart price.
- **Effect.** Authorisation on the bid is followed by an ask refusal. This is part of D2's refusals: 50 BUY trigger refusals, median 6.1 pips outside, 5 within 1.5.
- **Evidence.** `test_A4_01_…` (ask low 13160.5 against a zone top of 13160).
- **Correction for direct entry.** The executor recognises entry on the **executable** side only (SELL bid, BUY ask, inside [low, high], no allowance). The planner's chart-price lifecycle is unchanged.
- **Disposition.** Handled by the executor design. The planner is unchanged.

### D9 (both sessions): executor bid/ask, no defect

- **Checks.** The trigger check (SELL bid; BUY trigger + tick spread), `entry_check`'s quote (SELL bid / BUY ask) and the sender's `_stp_boundary` re-check on a fresh quote. Exits are consistent since 10 Dec (STP_SPREAD_AWARE_EXITS), apart from D6.
- **Evidence.**
  - `test_A4_02_…`;
  - the 7 Dec tests `test_a_buy_is_checked_on_the_ask_not_the_bid` and `test_the_zone_is_never_extended`.
- **Disposition.** Keep the sender's boundary check unchanged.

### D10 (audit session, latent design limitation): live recognition from once-a-second samples

- **Source.**
  - `prices/service.py:155-171`: `every_second` → `engine.on_price(feed.last_tick)`, once a second, latest tick only.
  - `trading/engine.py:937-976` (`_forming`, `_live_entries` → `runner.peek`).
  - Only LSR/Momentum get every tick (`service.py:248-262` `_tick_hook` → `engine.on_tick`, `engine.py:883`).
- **Expected.** Design 3: "a trade opens as soon as the live price reaches its trigger".
- **Actual.** A pierce, trigger or entry made only by a tick between two samples is not seen live.
- **Evidence.**
  - Test `test_A8_01_…`.
  - Tick log 14 Dec 08:40–09:32: in 6 of 9 candles the samples missed part of the range (up to 1.5 pips).
  - All 130 STP ideas of 8–14 Dec were found live, so no confirmed loss.
- **Correction (mandatory for R4).** Drive the STP zone-entry check from **every tick** through the existing tick hook, on `tick.sell` / `tick.buy`, with no candle building. Other strategies stay on the 1 s peek.
- **Disposition.** Correct, as part of the new executor.

### D11: the market analyser's regime admission was applied to STP structural (8 Dec 11:24–22:02 UTC, since corrected)

- **Source.** d210374 (Phase 4, "every strategy's idea, STP structural included, is also checked against the regime"), live 8 Dec 11:24:45. 48dbe83 (P-STP-IND, `strategies/common.py:126 INDEPENDENT_OF_MARKET_INTELLIGENCE`) removed it, live 22:02:49 in f01367a.
- **Expected (R9).** STP structural is independent of analyser admission.
- **Actual in that window.** 6 STP structural ideas were refused "regime RANGING …":

  | Time (UTC) | Side | Trigger price | Inside a live SELL zone? |
  |---|---|---|---|
  | 8 Dec 12:30 | SELL | 12979.1 | no |
  | 8 Dec 13:30 | SELL | 12986 | no |
  | 8 Dec 14:45 | SELL | 12992.5 | yes: 124 and 100 |
  | 8 Dec 14:50 | SELL | 12991.3 | yes: 124 and 100 |
  | 8 Dec 15:00 | SELL | 12988.9 | yes: 124 only; D1 would have bound 100 and refused |
  | 8 Dec 17:45 | SELL | 13007 | yes: 125 |

  The refusals were silent on the live path: `engine.py:963` `if not idea.allowed … continue` writes no record. They appear only as the close's `allowed: false` idea rows.
- **Status in f8760c0.**
  - `regime_admission`, `range_admission`, `range_regime_decides` and `trade_premise` all exempt `INDEPENDENT_OF_MARKET_INTELLIGENCE`.
  - `ALLOWED_IN[STP_STRUCTURAL]` is every state, either way, and STP structural is in `NO_DIRECTION_RULE`.
  - So no analyser admission rule can refuse it today. It still passes *through* `allowed()` (`strategies/replay.py` → `strategies/common.py:530`), so the next programme change could reach it again.
- **Correction (R9).** The direct executor does not call `allowed()` at all: it is structurally outside analyser admission. A test asserts that STP structural decisions are identical with every analyser and regime switch on and off. The 48dbe83 test style extends to the new path.
- **Disposition.** Already corrected. Made structural by the new path.

### D12: silent suppression leaves no record

- **Source.**
  - `strategy.py:107` (`if not mine: continue`: a completed trigger with no candidate);
  - `engine.py:963` (a live idea not allowed: skipped with no live record);
  - `engine.py:963` again (`key in self.fired`: later ticks skipped with no record).
- **Expected.** Every decision not to execute an authorised instruction is recorded with its reason.
- **Actual.** On the live path, 209 completed bounce triggers this week had no candidate and left no record. Most were opposite-direction-zone setups (176) or recommendations no longer live (23); 10 had both reasons. The D11 refusals and D4 suppressions were also unrecorded live.
- **Correction.** The direct executor records every (ID, test) state transition: eligible, attempted, refused (final or transient, with reason), opened, ended.
- **Disposition.** Part of the new executor.

### Defects not found (traced end to end, D5 chain)

- **The planner writes `current.json` atomically** (`housekeeping/files.py safe_write`). `FileSource` re-reads on an mtime_ns or size change. File age, the `current` flag and price freshness are checked (`stp/authorise.py:166-189`).
- **Candle-close race at hh:00.** The close step runs before the planner's write (3–10 s after), so it uses the previous file. A zone published at hh:00:07 enters the live levels from the next sample (`engine.py:953-958`).
- **Broker idempotency is sound.** The sender is single-flight under its lock, the D-8 `used_stp_keys` cover open, closed, unresolved and not-placed orders, and broker confirmation and reconciliation work. All 9 opened trades have broker references.
- **Data limit.** Tick files are kept for the current day only, so tick-by-tick checks of earlier days are not possible.

---

## 2. Mandatory regression test: 9 December 2026 07:07:43 BUY

**File.** `test_regression_20261209_0707.py`. It is to be carried into the AutoBot test suite with the correction.

**Inputs.** The real stored candles of 9 Dec 04:00–07:30, plus SELL 133 and BUY 134 exactly as the planner published and amended them (`issued.jsonl` and `recommendations.jsonl`, read as at each moment). The checks are on the executor's observable output (recommendation ID, direction, time of the evidence), so they apply unchanged to the new executor; only `executor_outputs()` is adapted.

| Test | On f8760c0 | After correction |
|---|---|---|
| `test_current_f8760c0_reproduces_the_live_0707_buy` | **passes**: trigger 07:05, 13006.7, rejection candle 06:40, candidates [134], bound 134, exactly as live | deleted |
| `test_expected_no_eligibility_for_134_from_before_its_publication` (R2) | **xfail (strict)**: the defect is present | must pass |
| `test_expected_a_sell_recommendation_never_makes_a_buy_eligible` (R1/R2) | **xfail (strict)** | must pass |

Under the direct executor, one more case belongs in the test once Q1 (§5) is decided: at 07:00:07 the ask was already inside 134's zone. Whether 134 may then open at once, and at what time, is that decision. The planner itself records "in zone at creation: not an activation".

---

## 3. Proposed architecture: the direct zone-entry executor

It sits behind a new switch `STP_STRUCTURAL_ZONE_ENTRY`. Off means f8760c0 behaviour exactly. Everything is inside STP structural's own path. No other strategy, the planner's forecasting, the analyser and the trade manager's exits are unchanged.

### 3.1 Components

| Component | Where | Role | Requirements |
|---|---|---|---|
| **RecommendationBook** | new, `strategies/stp_structural/book.py` | Per **recommendation ID**: direction, status, current zone edges with their amendment history, `created_utc`, lineage, D-25 test number, and `first_seen` (when the executor first read it). Fed from `current.json` on version change (now) and from `issued.jsonl` + `recommendations.jsonl` (history, restart). An amendment changes the zone of the **same ID** at the amendment's own time. | R1, R2, R6, R8 |
| **ZoneEntryExecutor** | new, `strategies/stp_structural/zone_entry.py` | Called on **every tick** (bid, ask) from the existing tick hook (`prices/service.py _tick_hook` → `engine.on_tick`). Evaluates each live ID. | R3, R4 |
| **Attempt ledger** | the same module, persisted with the order journal | Per (ID, test): `idle → attempting → opened` or `refused_final`; `refused_transient` returns to `idle`. | R7, R8, R10 |
| **Recommendation check** | replaces `opportunity_check` for this path | Checks for **one given ID**: the file fresh and current; catch-up (destination with the D6 correction, zone break, structure break); FC-07. **No geometric search, no rejection candle.** | R1, R2 |
| **Plan, sender, trade manager** | unchanged: `frozen_plan`, `orders/sender.py` (`_stp_boundary`, D-8 keys, safety rules, single-flight), STP exits C1–C3, half close, break-even | Execution and management as today. | R10 |
| **Bollinger extreme exception hook** | a named, empty rule slot in the eligibility test, default "no exception" | Reserved for the owner's specification (Q4). | R5 |

**The entry rule, on each tick, for each ID in the book.** An ID is eligible when all of the following hold. Then one attempt is made through the recommendation check → plan → sender.
1. The status is WAITING or ACTIVE.
2. `tick.time ≥ first_seen ≥ created_utc` (R2).
3. The executable price is inside the ID's **current** zone, both edges included, with no allowance: **bid** for a SELL ID, **ask** for a BUY ID (R3, R4, D8).
4. The (ID, test) ledger entry is `idle`.
5. The Bollinger exception hook does not exclude it (R5).
6. Plus Q1's "already inside at publication" rule.

**Identity is carried end to end (R1).**
- The idea's context holds `stp_opportunity: <ID>`, `direction`, `stp_key: <lineage>#t<n>` and `eligible_at` (the tick time).
- The frozen plan, the order's `recovery` record, the trade journal, the decisions and the dashboard all carry the ID and direction.
- The plan already records `opportunity` and `key`. They become the *input*, not something derived after the fact.

**Transient against final refusals (R7).**
- **Transient** (return to `idle`, next eligible tick tries again, at most one attempt per second per ID): quote outside the zone at the sender; no current quote; STP file not current or stale; stale price; trading hours not yet open (Q5); one-each-way occupied (Q6).
- **Final** (`refused_final`): ID ended (catch-up), FC-07, D-8 key used.
- `opened` consumes the key.
- The sender's D-8 check and lock remain the last guard against duplicates (R10).

**Restart (R8).**
- The book is rebuilt from the planner's journal: each ID's state as published and amended, with timestamps.
- The ledger comes from the persisted attempts and the order journal (open, unresolved and not-placed orders, used D-8 keys).
- Nothing multi-candle exists to rebuild, and eligibility is decided only on live ticks after the restart.
- A restart can never create eligibility that did not exist at the time.

**Independence (R9).**
- The path never calls `allowed()`, the regime, premise or range rules, Stage B, alignment, the entry filters or the pace-and-target rule. This follows the precedent of `engine._tick_trade` for LSR/Momentum (`engine.py:892`).
- It keeps the account-wide safety rules, as P-STP-IND specified: trading hours, news, risk.

### 3.2 Requirement traceability

| Requirement | Met by | Verified by |
|---|---|---|
| R1 permanent ID and direction association | the book, the idea context, plan, order, journal | 07:07 regression; new tests: two overlapping same-direction IDs open on the ID whose zone holds the price |
| R2 nothing predates, nothing inherited | `first_seen ≥ created_utc`; eligibility per ID only | 07:07 regression; publication-race test |
| R3 direct zone entry | ZoneEntryExecutor | the D2 example-3 case now opens inside the zone |
| R4 continuous bid/ask ticks | tick hook | `test_A8_01` inverted: the between-sample tick is seen |
| R5 Bollinger extreme exception | hook slot | placeholder test that the hook is consulted |
| R6 amendments keep identity, update eligibility at once | book keyed by ID | `test_d3_a` inverted: revised edges, same ID, eligibility from the amendment time |
| R7 failure does not consume | attempt ledger | `test_d4` inverted: tick 1 refused (quote), tick 2 opens |
| R8 restart reconstructs only valid state | journal-built book, persisted ledger | `test_d5_restart` inverted; a restart inside a zone |
| R9 independence from analyser admission | no `allowed()` | decisions identical across every analyser and regime switch |
| R10 idempotency, trade management, safety | sender, D-8, manager unchanged | existing STP sender, exit and safety tests unchanged and passing |

---

## 4. What becomes redundant: do not repair

**Redundant under direct execution: remove from the STP structural path, do not fix.**

| Component | Location | Defects it carries |
|---|---|---|
| STP structural's own `RejectionWatcher`, its fork in `runner.peek`, its feed in `runner.step` and `_new_week` | `strategies/stp_structural/strategy.py:79-117`; `strategies/replay.py:150-152, 200-209, 268` | D2, D3, D5-b, D5-c, D10 (for STP) |
| `zone_levels` / `stp/levels.py with_stp` as STP structural's levels (with_stp remains for Stage B while that exists) | `strategy.py:65-68` | D3 shared-edge loss, D5-b |
| Exact zone-tuple matching and `stp_candidates` | `strategy.py:103-115` | D3, D12 |
| `opportunity_check`'s geometric search and oldest-lineage ordering, the rejection-candle lookup and its 3-pip `interacts` for STP structural | `stp/authorise.py:183-212` | D1, D5-b |
| The "at the trigger" zone check | `strategy.py:216-223` | D2 |
| The per-candle `fired` and `tried` keys for STP structural | `engine.py:961-977, 344-372` | D4 |
| The candle-close resend path for STP structural ideas | `engine.py:346-372` | D4 |
| `which_test`'s dependence on the rejection candle; the test number comes from the tick time instead (same D-25 rule) | `stp/authorise.py:66-93` | none |

**Not redundant: correct regardless.**
- **D6** destination allowance: the lifecycle, issuing (owner's choice, Q8) and catch-up.
- **D5-a** `FileSource.state_at` contract.
- Freshness and `current` checks; zone-break, structure-break and FC-07 checks.
- `frozen_plan`, the stop buffer, STP exits C1–C3, half close and break-even.
- The order sender's `_stp_boundary` (quote inside the zone) and D-8 keys; the safety rules.
- The decision records (D12, extended).

**Untouched.** `rejection/watch.py` and every other strategy's use of it; Stage B's `authorise()` for gated strategies (`STP_AUTHORISES_ENTRIES`, off today); the planner's forecasting and lifecycle except D6.

---

## 5. Owner decisions needed before implementation

1. **Already inside at publication.** If the executable price is inside the zone when the recommendation is first seen, does it open at once? Or only after price has been outside and re-enters? The planner records "in zone at creation: not an activation". At 07:00:07 on 9 Dec, 134 was in exactly this case.
2. **Several eligible IDs at once.** Two same-direction IDs both contain the price (D1's overlaps; 21 live ideas had several candidates). Which binds: the newest, the oldest, the narrower zone, or the stronger class? Or may each open its own trade (one per ID and test), subject to the one-each-way rule?
3. **Opposite directions at once.** A live BUY ID and a live SELL ID with overlapping zones (as 129 and 130 on 9 Dec, both 13007–13018). Under the one-each-way rule both could open. Is that intended?
4. **The Bollinger extreme exception (R5).** The owner's exact rule is required. Which band (5-minute 20/2 on the chart price?), at what moment (the eligible tick, or the last finished candle), and with what effect (skip, wait, or something else)? The hook is reserved with "no exception" until it is specified.
5. **Trading hours.** If price sits in a zone when trading hours open, does it enter at the open? This is "transient" in the design above.
6. **One trade each way.** Is a refusal because the other trade is still open transient (enter when that trade closes, if still in the zone) or final for that test?
7. **Re-entry within a test.** After a trade on (ID, test n) closes, the D-8 rule allows no second trade until the planner counts test n+1. Is that kept?
8. **D6 scope.** Make the destination exact in the lifecycle and catch-up only, or in issuing (`assess.py:465`, D-1) as well? The audit session recommends both.
9. **Retry pacing.** At most one attempt per second per ID on transient refusals is proposed. Accept, or set another limit?
10. **Switch and transition.** Is `STP_STRUCTURAL_ZONE_ENTRY` off by default (f8760c0 behaviour), with the bounce path removed only after the owner approves the new one on demo?

---

## 6. Files

**This session:** `~/research/stp_executor_defects_20261214` (local git).
- `test_executor_defects.py`: the 8 defect reproductions (8 passed).
- `test_regression_20261209_0707.py`: the mandatory regression test (1 passed, 2 xfailed strict).
- `journal_source.py`: STP's file as at any moment, from the planner's journal.
- `sweep.py`, `out_sweep.json`: live-path reproduction (132 of 132 live idea candles).
- `join.py`, `out_join.json`: each live idea with its candidates and binding.
- `restarts.py`, `out_restarts.txt`, `out_restarts.json`: the live process with its restarts.
- `live_refusals.py`, `early.py`, `repro_0707.py`, `restart_1436.py`.

**Audit session:** `~/research/stp_audit_20261214/wt`, branch `audit/stp-functional-20261214`.
- `tests/functional/test_stp_audit_20261214.py` (7 passed).
- `three_pip.py`, `tick_sampling.py`.

Nothing in `/opt/autobot` was changed.
