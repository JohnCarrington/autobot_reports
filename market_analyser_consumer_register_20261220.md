# Market Analyser (MA) consumer register — 20 December 2026

Roadmap Build 4 and the owner's instruction of 20 Dec ("Identify all remaining Market Analyser dependencies, including trade management, and provide their appropriate replacement or removal within the integrated architecture"; "Do not create additional independent copies of market structure or directional assessment").

Read-only. No code changed, no replay run, nothing committed.

**Code read:**
- **live:** `e6e8fad`, extracted to `./e6e8fad/`;
- **release candidate:** `rc/movement-led-20261220` worktree `/home/autobot/dev/rc-movement-led-20261220` at `e3c62aa`, plus the staged Level Reversal recovery changes (index, not yet committed).
- Line numbers are given as `e:` (e6e8fad) and `rc:` (rc). Where only one is given, both are the same.

**Live switch states** come from the functional matrix (§3, §4, §5) and the strategy dossiers of 20 Dec. `.env` was not read.
- **Live strategies:** slow grind, EMA pullback, breakout, range trade, level reversal (LR), STP structural, LSR, Momentum.
- **Off:** the hourly bounce, Bollinger bounce 5m (BB5m), Asian range breakout (ARB), session sweep and New York open reversal (NYOR).
- **rc switches are all off:**
  - BREAKOUT_HOURLY_RANGE_SETUP;
  - SLOW_GRIND_HOURLY_STRUCTURE;
  - LEVEL_REVERSAL_HOURLY_STRUCTURE, _SIDE_CHECK, _OWN_LEVEL_IN_RANGE and _OWN_LEVEL_REACH.

**MA** means:
- `analyser/states.py`: the state, direction, trend_type and since;
- `analyser/market_state.py`: StateTracker and its features band;
- the MA's rejection watcher (`tracker.watcher`), from which `analyser_rejections` and `analyser_watching` are derived;
- `analyser/trend_day.py` and `analyser/day_direction.py`.

**MI** means `analyser/context*.py`, `regime.py` and `journey.py`.

**Replacement codes:**
- **(a)** the shared HTF structural module, used as context;
- **(b)** the PMA verdict on the trade's own scenario;
- **(c)** the strategy's own original method;
- **(d)** removal;
- **(e)** kept as a deliberate dependency.

Imports of `switch_on` from `analyser.states` are only a switch reader. They are not MA consumers. They are found in safety/rules, orders/sender, ema_pullback, range_trade, level_reversal/chase and trade_manager.

## A. MA consumers

| ID | Consumer (file:line) | Reads (MA) | Decides | Strategies affected (live switch) | rc switch replaces it? | Replacement within the integrated architecture | Functional test | Owner decision needed |
|---|---|---|---|---|---|---|---|---|
| A-01a | `strategies/common.py` ALLOWED_IN e:92-104 / rc:92-104; `allowed()` e:576-608 / rc:588-631 | state, direction | admission | Slow grind: TREND, with the trend (STRATEGY_SLOW_GRIND on) | SLOW_GRIND_HOURLY_STRUCTURE (rc:676-711, 617-620). It is **superseded** (roadmap §6.3): it is an hourly gate | (b) PMA "sustained orderly progress at its own scale" + (a) as context only; the 8 Nov detector (dc84a68) is unchanged (c) | An SG idea with MA ≠ TREND and PMA supporting is admitted; with PMA contradicting it is refused; with PMA unresolved, as decided | Approve SG's PMA validation step to replace the table; revert c74204f from the rc |
| A-01b | same table, EMA_PULLBACK `{EMERGING, TREND}` e:94 | state, direction | admission | EMA pullback (on; EMA_PULLBACK_TREND_ONLY off) | none | **(e) keep, deliberately** (owner: EMA rules unchanged) until a PMA validation step is demonstrated, then (b) | An EMA idea in RANGING/CONSOLIDATION is refused; in EMERGING/TREND against the trend it is refused (existing tests) | None now; later, approve EMA's PMA step |
| A-01c | same table, BREAKOUT `{EMERGING, TREND}` e:98 | state, direction | admission | Breakout (on) | BREAKOUT_HOURLY_RANGE_SETUP skips the table (rc:612-614) | (a) hourly range boundary from the **shared** module (not its own engine, C-01), persistence 2 kept, + (b) PMA expansion vs failed breakout | Breakout setup from the shared hourly layer equals its own-engine output on the same candles; PMA contradicting means refused | Approve activation once it reads the shared module; approve the PMA step |
| A-01d | same table, RANGE_TRADE `{RANGING}` e:97 (applies only outside the MI RANGING regime: RT-1) | state | admission | Range trade (on) | none | (c) own Bollinger setup + (b) PMA rotation at the range's own scale + (a) range box as context (design 8fcac09 revised) | A range-trade idea outside the MI RANGING regime, with no 5m RANGING but PMA rotation, is admitted | Range trade R2/R3 questions; approve removal of the table after the PMA demo |
| A-01e | same table, LEVEL_REVERSAL (all but CONSOLIDATION) e:100 | state | admission | LR (on) | LEVEL_REVERSAL_HOURLY_STRUCTURE (L1(a), rc:722-724, 621-624) | (d) removal (L1(a) approved) + (b) PMA rejection and movement away from the level | An LR in MA CONSOLIDATION is no longer refused by the table; the regime (B, X-1, RT-3) and C still decide | Activation of the switch; LR's PMA step |
| A-01f | same table: BB5m `{TREND against, POSSIBLE_REVERSAL}`; hourly bounce, ARB, sweep and NYOR exempt; STP structural and tick strategies exempt (D-10, 11 Dec) | state, direction | admission | BB5m (off) | none | (d) at any re-enable decision | n/a while off | Only if BB5m is re-enabled |
| A-02 | `analyser/states.py` ALLOWED e:132-139 (a **second copy** of the table) → `trading/engine.py` status e:1156-1180 | state | dashboard ("strategies allowed") | All (display). It disagrees with ALLOWED_IN, RT-1 and the rc switches | none | (d) remove; the dashboard shows each strategy's admission from the integrated path | The status chips equal the admission decision for the same moment | Dashboard content (the restart is the owner's) |
| A-03 | EMA_PULLBACK_TREND_ONLY_IN `strategies/common.py` e:107, 588-589 | state | admission | EMA (switch off, E-2) | none | (e) kept off as decided | existing | None |
| A-04 | RT-1 `range_regime_decides` e:631-640 / rc:656-665; called at e:597 / rc:610 | bypasses the MA table when the MI regime is RANGING (5m state is "timing only", step text e:722-724) | admission | Range trade, LR (RANGE_REGIME_TIMING on) | LR: the rc switch makes it moot | (d) retire together with A-01d/A-01e | It is not consulted once the table is removed for that strategy | Retire RT-1 together with the table removal |
| A-05 | STP Stage B `_stp_bypassed(...,"analyser_state")` + STP_KEEPS_CONSOLIDATION e:590-596, 667-671 | state (CONSOLIDATION) | admission | Gated strategies; inert because STP_AUTHORISES_ENTRIES is off (PD-03) | none | (d) | n/a (inert) | None now (PD-03 stands) |
| A-06 | Breakout rule 1 setup: MA change into EMERGING from RANGING/CONSOLIDATION, `strategies/breakout/strategy.py` e:118-137 / rc:148-161 (`_from_analyser`); runner `strategies/replay.py` e:372-374 / rc:378-383 | change.previous_state, state, direction, reason, since | **setup generation** | Breakout (on) | BREAKOUT_HOURLY_RANGE_SETUP (rc `_from_hourly` 163-175) | (a) shared hourly range breakout (2 closes) + (b) PMA | As A-01c | As A-01c |
| A-07 | Rule 3, counter-trend tiring: `strategies/entry_filters.py` e:337-390 / rc:346-420; COUNTER_TREND_STRATEGIES e:102 / rc:111 | state (TREND, plus EMERGING with COUNTER_TREND_EMERGING), direction, trend_type, state_since (COUNTER_TREND_HOURLY_CONFIRMED) | order-stage | LR (the only live user; all 3 switches on since RST-02); hourly bounce, BB5m, sweep and NYOR are off | LR only: LEVEL_REVERSAL_HOURLY_STRUCTURE (L2(a)) reads `idea.context["hourly_movement"]` (rc:854) | LR: (a) the shared module's hourly direction (approved L2(a)), **not** the common.py mapping (C-02); the MACD tiring test is kept (c). The others: (a) at re-enable | An LR against an established hourly trend with the MACD not tiring is refused; with no hourly direction it is not applied | Activation (L2(a) approved); move it onto the shared module |
| A-08 | Rule 9, one view (a) strong push + `is_reversal` / `trend_direction`: `safety/rules.py` e:178-221 (called e:302) | state, direction, trend_type = STRONG_PUSH | safety (order-stage) | LR (always on, no switch); BB5m always (off); sweep and NYOR with rule 11 (off) | **none.** On the rc, LR still reads the MA here while rule 3 reads hourly | Strong push → (b) PMA "strong progress against the trade" or (a) the shared HTF impulse; reversal definition → (a) the shared direction. Preserve until demonstrated (safety rule) | An LR against a strong push is refused; an LR with the trend is not a "reversal" | **Choose the replacement source for rule 9's (a) and for the reversal definition** |
| A-09 | Rule 9 (b), day directions: `analyser/day_direction.py` (whole), `trend_day.py` → `trading/engine.py` e:558 | trend day (monthly R2/S2 + daily RSI), news direction, Monday reclaim | safety | LR (on), via A-08's `is_reversal` (fires only when LR is against the MA trend) | none | Trend-day part → (a) shared daily/weekly module; news and Monday facts → (a) as facts; the rule is kept (e) until replaced | An LR against the trend-day direction on a trend day is refused | Approve moving the trend-day direction into the shared module |
| A-10 | Trend-day take profit `strategies/common.py take_profit_pips` e:499-523 / rc:511-535 (e:519 / rc:531); from `orders/sender.py` e:1197 and `trade_manager/manager.py plan` e:297; `engine._trend_day` e:345 | `trend_day_at().direction` | exit (TP at order) | EMA pullback and slow grind trades in the trend day's direction → TP 100 (no switch, live) | none | EMA: (e) keep (EMA rules unchanged). SG: (c), its 8 Nov method includes it; the trend-day detection → (a) | On a trend-day-down UK day an SG/EMA sell gets TP 100, a buy gets 20/30 | Approve the trend-day detection's source (shared module) |
| A-11 | **EMERGING_LADDER** `trade_manager/manager.py ladder_applies` e:366-369, plan e:287-318, `want_why` e:788; key recorded `trading/engine.py` e:774-776, 791; restored e:215-218, 713, 814 | `market_state` string at entry (startswith "emerging trend") | management (stop moves +5/+10) | Live: **breakout** (opens in EMERGING), **LR** (EMERGING either way), **range trade** (only via RT-1 in the MI RANGING regime, 4 trades seen). Not: slow grind (TREND only), EMA (EMERGING_LADDER_EXCLUDES_EMA_PULLBACK on), STP structural (`ladder: False`, stp_structural/strategy.py:325), LSR/Momentum (tick). Off but eligible: hourly bounce, ARB, sweep, NYOR | **none.** With the rc switches on, the MA state no longer bounds entries, so ladder applicability changes silently (SG could get it) | (b) PMA scenario state at entry ("emerging, unproven move") as the key, or (c) each strategy's own exits (d for some) | A trade opened with PMA "emerging" gets +5 at +10 and +10 at +15; MA state is irrelevant | **Choose the ladder key per strategy (PMA state / own exits / removal)** |
| A-12 | Close on a level rejection: `trade_manager/manager.py` e:510-516; `trading/engine.py analyser_rejections` e:109-118, on_bar e:390-393; NO_LEVEL_CLOSE `common.py` e:84 | the MA watcher's confirmed bounce triggers at counting levels | exit | Range trade (on); BB5m (off) | none | (c) the range trade's own exit (design 4) from the strategy's own watcher, or (b) PMA "rejection against the trade" | A range trade buy closes at the trigger of a confirmed sell rejection at a counting level, not on a news day in its direction | Choose the source (strategy watcher vs PMA); overlaps M-3 (E-05) |
| A-13 | "Watching a level" `trade_manager/manager.py` e:734-738; `engine.analyser_watching` e:121-125 | the MA watcher's running setups | record / dashboard | Range trade | none | follows A-12 | as A-12 | as A-12 |
| A-14 | Tracker Bollinger band (MA features): the strategies' watcher `strategies/replay.py` e:370-371 / rc:376-377, live partial e:304-305 / rc:309-310; manager band close `trade_manager/manager.py` e:452-466 via `engine` e:390 | upper, middle, lower (an indicator, not direction) | setup generation + exit | Range trade (setup; full close at the opposite band), LR (watcher pierces), BB5m (half close, off) | none | (c) the strategy's own Bollinger calculation (same numbers, moved out of the MA) | Band values identical before/after on a stored week; range trade entries and closes unchanged | None (code move, no behaviour change) |
| A-15 | Records: idea `market_state` `trading/engine.py` e:89; "analyser state change" decisions e:360; trade record e:791; dashboard trades column `dashboard/server.py` e:131; trade alerts `alerts/trades.py` e:34, e:134 | state, direction, trend_type | record / dashboard | All | none | (a) HTF context + (b) PMA verdict at entry recorded; MA field (d) at removal | Records carry the HTF/PMA fields | None |
| A-16 | Dashboard analyser panel `dashboard/static/index.html` e:478-489; status `trading/engine.py` e:1156-1210 | state, direction, trend_type, since, ALLOWED | dashboard | All (display) | none | (a) + (b) panel | Panel shows HTF context and PMA per open idea or trade | Dashboard content |
| A-17 | **STP:** R3 DeMark marker `planner/projection/credibility.py` e:98-133 (e:121), journal reader `planner/projection/analyser_state.py`, `planner/assess.py` e:799-801 | MA journal state "emerging trend" against the prior move | STP plan evidence (projection source) | STP structural (STP_DEMARK_EVIDENCE on). STP has no other MA reads: ALLOWED_IN all, ladder off, no level close | none | (b) PMA "emerging opposite move" or (a); otherwise (e) (owner-approved R3-1/O-1) | Marker present iff the replacement reading says emerging against the prior move on the same bars | **Keep (e) or replace with PMA/HTF** |
| A-18 | MA instances: `prices/service.py` StatesUpdater e:313 (writes `state_changes.jsonl`, read by A-17); `trading/engine.py` own StateTracker e:140 | everything | infrastructure | All of the above | none | (d) once A-01..A-17 are resolved; journal (e) while A-17 is kept | n/a | Follows the others |
| A-19 | MI hourly layer reads the MA consolidation reading: `analyser/context.py` e:484, 521 (`cons_machine = StateMachine`) → `structure_watch/classify.py` e:203-209 | `StateMachine.consolidation(features)` | record (hourly events "consolidation began/ended", regime compression, five_state); no admission effect found | Indirect: every MI reader | none | (b) compression belongs to the PMA's M5 structure; (d) from the MA | Hourly layer states unchanged when the reading's source moves | None (move before MA removal) |
| A-20 | MI M5Layer + regime timing_state/disagreement: `analyser/context.py` e:591; `analyser/regime.py` e:287-293 | MA state, direction | record only | none (no decision reads it) | none | (d) | n/a | None |
| A-21 | MI daily layer `directions`: `analyser/context.py` e:422 (day_directions) | day directions | record only | none | none | (a) | n/a | None |
| A-22 | `structure_watch/recorder.py` e:102 (StateMachine consolidation) | consolidation reading | observe-only record | none | none | (d) / (a) | n/a | None |
| A-23 | `trade_manager/replay_check.py` e:70 (StateTracker + trend_day_at) | state, trend day | research check | none | none | (d) or follows A-10 | n/a | None |
| A-24 | Direction rule `analyser/direction.py decide` e:50, `common.py allowed` e:584-586 (also `planner/assess.py` e:780 record; `alerts/ready.py` e:126 readiness) | pivot + 5m EMA100 (analyser package, not the state machine) | admission | EMA pullback only (others are in NO_DIRECTION_RULE) | none | (e) keep (EMA rules unchanged) | existing | None |
| A-25 | Tests (rc): ~50 files read MA. The heaviest: `tests/technical/test_market_states.py`, `test_strategies.py`, `test_regime_corrections.py`, `test_pivot_trend.py`, `test_trend_ends_in_consolidation.py`, `test_slow_trend.py`, `test_pec_20261215.py`, `test_one_way_min_provisional_20261216.py`, `test_safety.py`, `test_trade_manager.py`; functional `test_emerging_ladder*.py`, `test_ema_pullback_trend_rules.py`, `test_exhaustion_p2_real_candles_20261215.py`, `test_rsi_stretch_trend_day.py`, `test_slow_trend_real_candles.py`, `test_market_states_real_candles.py`, `test_trend_day_real_candles.py`, `test_breakout_hourly_range_setup_20261220.py`, `test_slow_grind_hourly_structure_20261220.py`, `test_level_reversal_recovery_20261220.py` | | test | | | Each consumer's replacement brings its functional test; MA tests stay until (d) | | None |

## B. MI consumers that act as admission (or management)

| ID | Consumer (file:line) | Reads (MI) | Decides | Strategies (live switch) | rc change | Replacement within the integrated architecture | Owner decision needed |
|---|---|---|---|---|---|---|---|
| B-01 | REGIME_ADMISSION A-2/A-3: `strategies/common.py regime_admission` e:178-197 / rc:178-208 → `analyser/regime.py admission` e:364 | regime, edge events, journey, barriers | admission | Range trade, LR (on). Continuation strategies exempt (TREND_STRATEGIES_INDEPENDENT on). Hourly bounce, BB5m, sweep, NYOR off | LR: own level in range (B-10) | (a) context + (b) PMA, per strategy; A-2 stays until replaced (roadmap) | Per strategy, when its PMA step is shown |
| B-02 | REJECTION_ARRIVED_REFUSAL (B, 18 Dec) in `admission` | journey ARRIVED, AT BARRIER | admission | Range trade, LR (on since 19 Dec) | none | (e) until replaced, then (b) | None now |
| B-03 | SLOW_GRIND_RANGING_REFUSAL (A-1 kept) `common.py` KEPT_REFUSALS e:152-176 | regime RANGING | admission | Slow grind (on) | SLOW_GRIND_HOURLY_STRUCTURE adds a second hourly gate (superseded) | (e) until (b) is shown for SG | With A-01a |
| B-04 | BREAKOUT_AT_BARRIER_REFUSAL (A-3 kept) e:152-176 | regime AT BARRIER / REVERSAL RISK, journey direction | admission | Breakout (on) | none | (e) until (b) | With A-01c |
| B-05 | REGIME_EXHAUSTION X-1 `regime.py exhaustion_admission` e:697 / rc:790 | 4-hour journey | admission | Range trade, LR | none | (a) destination as context + (b) | Per strategy |
| B-06 | RT-3 EDGE_REACH `reach_override` e:447 / rc:506; `common.py range_admission` e:643-664 / rc:754-781 | edge reach | admission | Range trade, LR (on) | LEVEL_REVERSAL_OWN_LEVEL_REACH (not approved) | (e) until replaced | RT-3 parity for LR (pending) |
| B-07 | RT-2 EDGE_ENTRY `strategies/replay.py _edge_entries` e:329-335 | MI edge rejection | **setup generation** | Range trade (on) | none | (c)/(a) in the range trade redesign | Range trade design |
| B-08 | LEVEL_REVERSAL_CHASE_LIMIT_KEPT (C) `strategies/level_reversal/chase.py` e:50 | regime refusal limit | admission | LR (on) | passes the own level (rc chase.py:70) | (e) | None |
| B-09 | LEVEL_REVERSAL_HOURLY_STRUCTURE rule 3 (rc only), mapping `common.py` rc:717-765 | hourly layer state, trend, direction, since | order-stage | LR (rc, off) | new | (a) the shared module (replace the local mapping) | Activation |
| B-10 | LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE / _REACH (rc) `regime.py own_level_band` rc:481 | A-2 band at the own level | admission | LR (rc, off) | new | (e)/(a) | Activation; REACH not approved |
| B-11 | SLOW_GRIND_HOURLY_STRUCTURE (rc) `common.py` rc:669-711 | hourly layer movement | admission | SG (rc, off) | new | **(d) revert** (superseded) | Confirm the revert |
| B-12 | BREAKOUT_HOURLY_RANGE_SETUP (rc) `strategies/breakout/hourly_range.py` rc:1-114 | its own hourly-layer engine | setup generation | Breakout (rc, off) | new | (a) the shared module (C-01) | Activation after the move |
| B-13 | REGIME_MANAGEMENT premise M-2..M-5 + X-2: `trade_manager/manager.py on_structure` e:1180; `common.py trade_premise` e:199-232 / rc:211-244; `engine._structure` e:645 | premise vs context | **management** (half close, BE, closes) | Range trade, LR (on; acting since D-MI-1 15 Dec). Continuation exempt (TSI); STP and tick exempt | none | (b) PMA scenario progress/deterioration as the successor; (e) until shown. Note: a Level Reversal own-level trade (LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE) records premise EDGE with from_zone = the range edge, not its level; the PMA successor must use the level | Per strategy, with its PMA step |
| B-14 | Stage B STP authorise/alignment `trading/engine.py` e:504-540 | STP opportunities | admission | Off (PD-03) | none | (d) | None |

## C. Independent copies of structure or direction assessment

| ID | Copy (file:line) | What it assesses | Live? | Replacement |
|---|---|---|---|---|
| C-01 | Breakout `strategies/breakout/hourly_range.py` rc:49-66 `HourlyLayerOnly(ContextEngine)`, a second engine instance; the published one is `prices/service.py` e:316 ContextUpdater | the hourly layer (range, breakout confirmed) | rc, off | (a): read the published or shared hourly layer; keep persistence 2 |
| C-02 | `strategies/common.py` rc:669-711 `hourly_movement` (SG) and rc:717-765 `level_reversal_hourly_movement` (LR), identical logic and duplicated constants | hourly movement direction | rc, off | (a): one function in the shared module; the SG one is (d) |
| C-03 | Rule 1 HOURLY_CONTEXT `strategies/entry_filters.py` swings e:129 / rc:138, `hourly_context` e:141-172 / rc:150-181 | hourly swings + EMA50 direction | off (withdrawn, E-6) | (d) |
| C-04 | `analyser/trend_day.py` | trend-day direction (monthly R2/S2, daily RSI) | on (A-09, A-10) | (a) |
| C-05 | `analyser/day_direction.py` | day's news, trend-day and Monday directions | on (A-09); copied into the MI daily layer (A-21) | (a) |
| C-06 | Slow-grind trend day `TrendDayWatch` `strategies/entry_filters.py` e:420 / rc:448; `engine` e:171, 544 | day direction from SG profit 06:00-09:00 | off (TREND_DAY_RSI_OFF, E-5) | (d) |
| C-07 | MA `analyser/states.py`, two instances (`engine` e:140; price service e:313); its consolidation reading has 2 more instances (MI `context.py` e:484; `structure_watch/recorder.py` e:102) | 5m state and direction | on | (d) after Table A; consolidation → (b) |
| C-08 | `structure_watch/recorder.py` + `classify.py`: the observe-only hourly classifier, separate from the MI hourly layer | hourly structure | on (observe) | (a) or (d) |
| C-09 | Direction rule `analyser/direction.py` e:50 (EMA admission; STP `planner/assess.py` e:780 record; `alerts/ready.py` e:126) | pivot + 5m EMA100 side | on | (e) for EMA; (d) elsewhere |
| C-10 | EMA pullback step 0 `HourlyTrendReader` `strategies/ema_pullback/strategy.py` e:84; `replay.py` e:366 | hourly 8/13/20 EMA trend | on | (c) the strategy's own method, keep |
| C-11 | STP planner structure (`planner/structure.py`, `planner/assess.py direction`), also feeding the MI higher layers (`context.py` e:375-420) | 4h/daily structure and direction | on | candidate core of (a), not a copy to remove; Build 1 `htf_context.py` (research) to be reconciled with it (roadmap §6.2) |
| C-12 | Two state tables: `analyser/states.py ALLOWED` e:132 vs `strategies/common.py ALLOWED_IN` e:92 | admission by state | on | (d) ALLOWED (A-02) |

## D. Conflicting directional authorities (two readings of one direction on one idea)

| ID | Idea | Authority 1 | Authority 2 (and more) | Where it bites |
|---|---|---|---|---|
| D-01 | LR "against the trend" | rule 3: MA 5m (e6e8fad) / hourly layer (rc L2(a)) | rule 9: MA `trend_direction` + strong push (unchanged on rc); rule 1 own swings/EMA50 (off live: HOURLY_CONTEXT=off, so not a second authority); MI journey direction (A-3) | rc: the same LR can count as "with" for rule 3 (hourly) and "against" for rule 9 (5m) |
| D-02 | Breakout direction/setup | rc own engine `hourly_range.py` (C-01) | published `context.hourly` (same code, separate instance: anchor/restart can differ); MA change (switch-off path); BREAKOUT_AT_BARRIER_REFUSAL journey direction | breakout setup vs its A-3 refusal |
| D-03 | Slow grind direction | MA TREND direction (ALLOWED_IN) | rc hourly movement (C-02); MI RANGING refusal (B-03); trend-day TP direction (C-04); SG trend day (C-06, off) | SG admission |
| D-04 | EMA pullback direction | MA EMERGING/TREND direction | own hourly EMA step 0 (C-10); direction rule (C-09); trend-day TP direction (C-04) | deliberate: all kept (EMA unchanged) |
| D-05 | "Trend day" | `analyser/trend_day.py` (monthly pivots + RSI) | `TrendDayWatch` (SG profit, off) | two concepts with one name |
| D-06 | STP plan evidence | STP's own 4h direction | MA "emerging" in the DeMark marker (A-17) | STP projection |
| D-07 | Regime vs 5m state | MI regime direction | MA state (recorded as "disagreement", A-20); RT-1 switches between them by regime | range trade/LR admission source flips with the regime |
| D-08 | Ladder vs entry authority | entry admitted by hourly/MI (rc switches) | ladder keyed on MA "emerging" (A-11) | management follows a reading that no longer admitted the trade |

## E. Duplicated confirmations

| ID | Confirmation | Copy 1 | Copy 2 | Note |
|---|---|---|---|---|
| E-01 | Rejection at a level | MA watcher `tracker.watcher` (full rules, side check `rejection/watch.py` e:223), used for MA state changes, the level close (A-12) and watching (A-13) | the strategies' watcher `RejectionWatcher(design_only=True)` `strategies/replay.py` e:150, used for range trade, LR and BB5m entries | the same rejection is confirmed under two rule sets |
| E-02 | LR approach side | `rejection/watch.py` e:223 (MA watcher only) | rc LEVEL_REVERSAL_SIDE_CHECK in `strategies/level_reversal/strategy.py` (reimplemented) | the rc docstring says this is deliberate, to leave the range trade unchanged |
| E-03 | Breakout confirmation | MA breakout (closes beyond the 5m band, persistence) | hourly layer "breakout confirmed" (2 closes, C-01) | rc selects one by switch |
| E-04 | Range edge rejection | MI edge event (A-2 / RT-2) | the strategy watcher's rejection (E-01 copy 2) | range trade and LR need both |
| E-05 | Rejection exit | level-rejection close (A-12, MA watcher) | REGIME_MANAGEMENT M-3 rejection at the destination (B-13) | range trade |
| E-06 | Consolidation reading | MA machine | MI `cons_machine` (A-19); structure_watch recorder (A-22) | the same computation 3 times |
| E-07 | Hourly layer | published ContextUpdater | Breakout's HourlyLayerOnly (C-01); structure_watch classifier (C-08); `context_at` in replays | |

## F. Owner decisions needed

| # | Decision | Rows |
|---|---|---|
| F-1 | Rule 9: the replacement source for "against a strong push" and the reversal definition (PMA or shared HTF); kept until demonstrated | A-08 |
| F-2 | Day and trend-day direction: move into the shared HTF module (rule 9 (b) and the SG/EMA trend-day TP) | A-09, A-10, C-04, C-05 |
| F-3 | EMERGING_LADDER key per strategy: PMA state at entry, the strategy's own exits, or removal | A-11, D-08 |
| F-4 | Level-rejection close for the range trade: the strategy's own watcher or the PMA; relation to M-3 | A-12, A-13, E-05 |
| F-5 | STP DeMark marker: keep its MA journal dependency (e) or replace it | A-17 |
| F-6 | Per-strategy PMA validation step replacing the state table: SG, breakout, range trade, LR; EMA kept until its own step | A-01a-e, A-06 |
| F-7 | Activation of the LR rc switches (L1/L2 approved) once rule 3 reads the shared module; RT-3 own-level reach (not approved). Tied to F-1: on e6e8fad rules 3 and 9 both read the analyser and agree; the D-01 conflict appears only when L2(a) is activated. In the same release, either move rule 9's against-trend reading to the same shared hourly direction, or show the owner the D-01 cases from the 8 weeks first | A-01e, A-07, B-09, B-10 |
| F-8 | Activation of BREAKOUT_HOURLY_RANGE_SETUP once it reads the shared hourly layer (persistence 2) | A-01c, A-06, B-12, C-01 |
| F-9 | Confirm the revert of SLOW_GRIND_HOURLY_STRUCTURE (c74204f) from the rc | A-01a, B-11, C-02 |
| F-10 | Retire RT-1 with the table removal; MI admission rows (A-2, B, A-1/A-3 kept, X-1, RT-2/3, premise management) are replaced per strategy only when its PMA step is shown | A-04, B-01..B-08, B-13 |
| F-11 | Dashboard: replace the analyser panel and the "strategies allowed" chips (ALLOWED copy) | A-02, A-15, A-16 |
| F-12 | Remove the disabled copies: rule 1 (E-6) and the SG trend day (E-5) | C-03, C-06 |
| F-13 | Owner-approved rules inside the Market Analyser retire with it (A-18 resolved with (d)): ANALYSER_POST_EXHAUSTION_CONSOLIDATION (P-2/PEC), ANALYSER_TREND_PROOF_ONE_WAY and _PROVISIONAL, ANALYSER_SLOW_TREND, TREND_ENDS_IN_CONSOLIDATION, TREND_DAY_RSI_OFF. Their removal is stated, not implied: say whether any purpose must be carried into PMA (e.g. P-2/PEC's end-of-exhaustion reading) | A-18 |

Assurance check by the unified-architecture session (20 Dec): rows spot-checked accurate; its earlier finding that rule 1 gives LR/SG a second hourly direction is retracted (rule 1 is off live); gaps added above (F-13, F-7 sequencing, A-15 alerts, B-13 note).
