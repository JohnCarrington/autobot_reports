# STP sequential structural movement: implementation design

**Status:** implementation design for the owner's approval. Nothing is built, configured or deployed. The approved build queue is not touched. No new indicators, numerical parameters or execution filters are introduced: every rule below uses a level, status, event or tolerance that STP already has.

**Basis**

The owner's decisions of 18 December 2026 on `stp_sequential_movement_design_20261218.md` (a30379a):

| Decision | Owner's ruling |
|---|---|
| SQ-1 | Approved: one active structural movement; opposing opportunities evaluated against its planned path |
| SQ-2 | Failed passage to be specified precisely, for approval |
| SQ-3 | Approved: close any remaining position of the previous movement before entering the opposing one |
| SQ-4 | Intermediate structural zones are not independent opportunities within an active movement |
| SQ-5 | The first direction is selected on structural evidence, never by the spread or the order in which ticks or orders arrive |
| SQ-6 | Direct zone entry retained; no bounce confirmation |

Preserved:
- the structural analysis;
- broker protection;
- break-even and partial closes;
- the stake;
- the account-wide safety rules.

Section 10 lists every point where the design meets an existing rule. No incompatibility requiring a rule to be removed was found. Four points are raised for the owner's confirmation.

**Acceptance criterion (the owner's):** a coherent sequence of directional movements and reversals, not fewer trades or fewer opposing positions. The checks that test it are in section 12.

---

## 1. Definitions

All prices are on STP's chart price (the bid), as the planner uses today, unless a rule names the executable price.

| Term | Definition | Source in today's code |
|---|---|---|
| **Movement M** | STP's single active directional movement: direction (BUY/SELL), origin, path, state, positions | new state, held by the zone-entry executor |
| **Origin O** | The STP recommendation whose entry initiated M, or whose failed-passage evidence initiated it (section 5) | the recommendation |
| **Origin zone Z_O = [oL, oH]** | O's entry zone, frozen at M's initiation | `entry_zone` |
| **Path** | O's intermediate, primary (P) and extended destinations, and O's zone-break level, all frozen at initiation (exactly what a trade's frozen plan holds) | `destinations`, `invalidation.zone_break_close`; `frozen_plan` |
| **Current plan in a direction** | The recommendation that STP's latest planning evaluation chose for that direction: issued, re-checked ("supported"/"changed"), "kept", or the live one it "overlaps". None if the evaluation made no recommendation in that direction | `last_plans[direction]` and its `outcome` (the queued cadence build) |
| **Superseded plan** | Any live recommendation that is not the current plan in its direction | e.g. 193/195 after 01:00; 201 after 10:00 |
| **Far edge** | A SELL zone's top, a BUY zone's bottom | `far_edge` |
| **Authorising** | Status WAITING or ACTIVE | `AUTHORISING` |
| **Wholly clear** | A finished 5-minute candle lying wholly more than `rejection.near_level_within_pips` from a zone | `stp.authorise.wholly_clear` (P-C8) |
| **Expected movement** | The plan's own statement: SELL "UP into resistance, then DOWN"; BUY "DOWN into support, then UP" | `expected_movement` |

---

## 2. Movement states

| State | Meaning |
|---|---|
| NONE | No movement: at the first activation, after an invalidation, or if saved state is lost |
| ACTIVE · ADVANCING | M initiated; P not yet reached |
| ACTIVE · AT DESTINATION | O has COMPLETED (P reached). **Not a reversal:** M continues |
| ACTIVE · BREAK PENDING | An hourly close at or beyond O's frozen zone-break level, against M; within the existing 3-candle window (OD-31) |
| CONCLUDED | Ended by its successor (terminal arrival or failed passage). The successor is ACTIVE from the same moment |
| INVALIDATED | The break held for the window (OD-31). State becomes NONE |

**Transitions**

| From | Event | To | Rule |
|---|---|---|---|
| NONE | Initial-direction rule selects a plan and its entry is permitted | ACTIVE (M) | §7 |
| ACTIVE | O COMPLETED | AT DESTINATION | record only |
| ACTIVE | Extended destination reached, take profit, break-even exit, broker stop-out | unchanged | positions end; M does not (§9) |
| ACTIVE | Terminal arrival | CONCLUDED; successor ACTIVE | §4 |
| ACTIVE | Failed passage | CONCLUDED; successor ACTIVE | §5 (separate switch) |
| ACTIVE | Hourly close at or beyond O's zone-break level | BREAK PENDING | §8 |
| BREAK PENDING | Hourly close back inside O's far edge within the window | ACTIVE | §8 (existing "failed breakout" rule) |
| BREAK PENDING | No close back within the window | INVALIDATED, then NONE | §8 |

Today's 06:15 restart fell inside the first movement, so the movement state must be saved across restarts (§11).

---

## 3. Classifying STP's current plans against M (SQ-1)

Each time STP's planner file changes, and on each tick for eligibility, the executor classifies the **current** plan in each direction against M.

**Same direction as M**
- **Origin:** the current plan in M's direction *is* O. It may enter (§6).
- **Aligned, intermediate:** the current plan in M's direction is not O. It is not an independent opportunity (SQ-4) and is never entered.

**Opposite direction, opposing zone [L, H]**

| Class | M is BUY (rising from Z_O towards P) | M is SELL (falling from Z_O towards P) | Effect |
|---|---|---|---|
| **Alternative** | [L, H] overlaps Z_O (edges included) | same | Nothing: OD-33 alternative, not a reversal |
| **Behind** | H < oL | L > oH | Nothing: M would be invalidated before reaching it |
| **Obstacle** | L > oH and H < P | H < oL and L > P | Nothing on arrival. May become the successor only by failed passage (§5) |
| **Terminal** | L > oH and H ≥ P (contains P, or lies beyond it) | H < oL and L ≤ P | May become the successor on arrival (§4) |

**Superseded plans** of either direction are never entered and never provide evidence while M is active.

Boundaries:
- P is the frozen primary destination. "Contains" includes the edges.
- The exact-destination rule (D6) is unchanged, so P is used to the tenth of a pip.

Every class is recorded each time it changes (§11).

---

## 4. Terminal arrival: completion and reversal at a terminal zone

On a tick, M concludes and the successor M′ is initiated when **all** of the following hold:

- **T1.** X is the current opposing plan, classed **terminal** for M, and authorising.
- **T2.** X's executable price is inside X's zone in force now. This is direct zone entry (SQ-6): the offer for a BUY, the bid for a SELL. There is no confirmation candle.
- **T3.** X passes STP's existing strategic checks on this tick: file fresh and current, catch-up (destination, zone break, structure break), FC-07, and the Bollinger extreme exception (STP-13). It also passes the existing visit rules: D-8, D-25 and visit departure.
- **T4.** The entry would pass every account-wide safety rule (`sender.safety_reasons`) on this tick. If it would not, nothing happens on this tick; M stays active and the next tick is evaluated.

**Then, in this order:**
1. The completion close of M's open STP positions (§9.1).
2. Once the sender reports every one of them closed, M′ is initiated with origin X and its path frozen. X's order is sent on the first tick at which T2 to T4 still hold.

If price has left X's zone by then, M′ is ACTIVE without a position. X's next qualifying tick in the same visit enters.

---

## 5. Failed passage: completion and reversal at an obstacle (SQ-2, for approval)

### 5.1 Exactly when the existing wick-sweep evidence terminates M

Failed passage occurs on the hourly candle C (start s, end e) when **all** of the following hold:

- **F1.** M is ACTIVE (any sub-state) and was initiated at or before s. The whole candle belongs to M, so an extreme that may predate M never counts.
- **F2.** X was the **current** opposing plan when C finished: the latest planning evaluation before e had chosen it.
- **F3.** X was classed **obstacle** for M, using X's zone in force during C. A plan that is terminal needs no failed passage, and an alternative or a plan behind M can never qualify.
- **F4.** STP's planner recorded a **"wick sweep" for X on C** under its existing hourly rule (`planner/opportunities.py` `hourly`), unchanged:
  - X authorising, and no "closed beyond" pending for X;
  - C's close not beyond X's far edge;
  - C's extreme beyond that edge: for a SELL obstacle, C's high above the zone's top; for a BUY obstacle, C's low below the zone's bottom.
- **F5.** X is still authorising when the executor reads the event.

### 5.2 What it does, and when

The planner writes the event at the hourly check, with C's end time. The executor acts on the first tick after it reads the planner file containing the event (on 18 December: written by 14:00:08, read by the executor at 14:00:10–14:00:15). At that moment:

1. M → CONCLUDED (failed passage at X, candle C).
2. Completion close of M's open STP positions (§9.1). Exits are never blocked by entry safety rules, which is the existing behaviour for closes.
3. M′ = ACTIVE in X's direction, origin X, path frozen from X's version in force at that read. The 14:00 re-plan had already re-checked 202; if it had changed X's zone, the version in force at the read is used, exactly as the executor already does ("eligibility uses the zone in force now").
4. X's entry is a direct zone entry (SQ-6) on the first tick at which T2 to T4 of §4 hold for X. If X ends before any entry (COMPLETED, INVALIDATED, BROKEN or superseded), M′ remains ACTIVE without a position. Its successor rules (§4, §5) apply as to any movement.

### 5.3 What does not count

- "closed beyond", "reclaim", "failed breakout", BROKEN of any plan;
- a wick sweep on a superseded plan (the 12:00 sweep on 193/195), on an aligned plan (the 11:00–14:00 sweeps on 203), on an alternative, or on M's own origin;
- the forecaster's scenarios, the DeMark setups and the reversal-extent quantiles.

These remain recorded only.

A BROKEN of an obstacle **in M's direction** (an hourly close beyond its far edge by the break rule) means M has passed it. The obstacle drops out once it ends, by STP's existing lifecycle.

### 5.4 Switch

Failed passage has its own switch, so it can be approved and deployed separately from the rest:
- `STP_SEQUENTIAL_FAILED_PASSAGE`, off if left out, and effective only with `STP_SEQUENTIAL_MOVEMENT` on;
- with it off, M concludes only by terminal arrival.

---

## 6. Entries within an active movement (SQ-4)

- **E1.** The only recommendation that may open a position in M's direction is **O itself**, while O is authorising and is still the current plan in M's direction. Its re-entries (after a break-even or stop-out) follow the existing D-8/D-25 visit rules, visit departure, D-10 and the queued one-entry-per-physical-visit rule, all unchanged.
- **E2.** An aligned intermediate plan (a different current plan in M's direction) never opens a position. It is recorded as "aligned with movement M: not an independent opportunity (SQ-4)".
- **E3.** An opposing plan opens a position only as a successor's origin (§4, §5).
- **E4.** Once O is superseded or has ended, M has no entry zone of its own. M continues, with or without a position, until its successor or its invalidation.

---

## 7. The first direction (SQ-5)

This applies only in state NONE: first activation, after an invalidation, or if the saved state is unreadable. It is never used while a movement exists.

- **I1. Candidates.** The current plan in each direction that is authorising, has its own executable price inside its zone, and passes T3 and T4.
- **I2. Approach.** For each candidate, the most recent **finished** 5-minute candle before the tick that lies **wholly clear** of the candidate's zone (the existing P-C8 rule and tolerance). If that candle lies below the zone, price arrived **rising**. If above, price arrived **falling**. If there is none since the plan's lineage was created, the approach is undetermined.
- **I3. Structural consistency.** A candidate qualifies only if the approach matches its own expected movement. A SELL ("UP into resistance, then DOWN") qualifies when price arrived rising. A BUY ("DOWN into support, then UP") qualifies when price arrived falling.
- **I4. Selection.**
  - Exactly one direction qualifies: that plan initiates M. It is entered directly, with no completion close because there is no movement to complete.
  - Both qualify (possible only for nested zones entered from opposite sides): no initiation; recorded; re-evaluated when the next 5-minute candle finishes.
  - Neither qualifies: no initiation.

**Why this answers SQ-5**
- The direction is decided by finished candles and the planner's own statement of each plan, so it is identical for every tick within a 5-minute candle.
- The bid/ask spread decides only whether the *qualifying* side's own price is inside its zone, as it does for every STP entry today.
- The order in which ticks or orders arrive plays no part.
- Today's pair suspension is not used while a movement exists. In NONE it is replaced by I4.

**At deployment:**
- If STP structural trades are open in **one** direction only, M is initiated from the most recent one: origin = its recommendation, path = its frozen plan.
- If trades are open in **both** directions (as at 18:00 on 18 December: the remaining half of SELL 202 and BUY 205), M is NONE until I1–I4 select. The open trades keep their own management, and no completion close is made until a movement exists.

---

## 8. Invalidation (no new rule)

- **V1.** M's invalidation uses O's frozen zone-break level and the planner's existing hourly break rule and window (FC-02, OD-31), the same code path as `planner/opportunities.py` `hourly`.
  - An hourly close at or beyond the zone-break level against M → BREAK PENDING.
  - A close back inside O's far edge within `planner.failed_breakout_within_candles` → ACTIVE.
  - Otherwise → INVALIDATED, then NONE.
- **V2.** M is tracked on its frozen zone even after O itself has COMPLETED and left the planner's file. That is why the rule is applied to M's frozen zone rather than read from O's lifecycle.
- **V3.** During BREAK PENDING, O authorises nothing (existing). Successor rules still apply.
- **V4.** At INVALIDATED, any remaining positions keep their existing management (broker stop, break-even, take profit). No new exit is added. *Confirmation point P-4 (§10).*
- **V5.** A change of the 4-hour direction ends O as a recommendation (FC-10, existing). It does not end M. *Confirmation point P-3.*

---

## 9. Trade management

### 9.1 Completion close (SQ-3)

- **C1.** Trigger: §4 (before the successor's entry) or §5 (at the read of the failed-passage event).
- **C2.** Scope: every open **STP structural** trade in M's direction, including a remainder after a partial close. Other strategies' trades are never touched (D-9).
- **C3.** Method: the trade manager's existing market close (`manager.close_now`, through `sender.close`). This cancels the broker stop and limit as today. Reason recorded: "completion of movement M: terminal arrival at X" or "failed passage at X (candle C)".
- **C4.** Order: the successor's entry is sent only after the sender reports every scoped trade closed or already gone at the broker. If a close is refused or unclear, the existing close retry applies, the entry is withheld, and the existing alert is raised if the retry fails.
- **C5.** Closing is never subject to entry safety rules: trading hours, news, pause or the open-trades limit. This is existing behaviour for closes.

### 9.2 Existing management, kept unchanged

| Rule | Effect on positions (unchanged) | Effect on M |
|---|---|---|
| Broker stop: zone break + buffer, frozen | Ends the position | None. M's state is decided by §8 |
| Break-even at the intermediate destination, or at the half close (D-5/D-6) | Ends or protects the position | None. M continues, without a position if it was closed |
| Half close at the primary destination | Banks half | M → AT DESTINATION (a target, not a reversal) |
| Take profit at the extended destination (queued build c31d3b9: sent as the broker's limit level) | Ends the position | None |
| D-10, one STP trade each way | Serialises entries | Never binds across directions: M has one direction |
| D-8/D-25, visit departure, one entry per physical visit (queued) | Govern re-entry | Apply to O's re-entries only (E1) |
| Stake (£10 per pip) and every account-wide safety rule | Unchanged | Unchanged |

---

## 10. Points needing the owner's confirmation

None of these removes or changes an existing protection. Each is either a consequence the owner should know of, or a choice inside the approved model.

| # | Point | Proposed treatment |
|---|---|---|
| P-1 | With M active, today's pair suspension and the trading of superseded and aligned-intermediate plans no longer apply. They are replaced by §3, §6 and §7. This is the approved model (SQ-1, SQ-4, SQ-5), listed because it changes executor behaviour | Confirm |
| P-2 | Break-even can leave M without a position for hours: M2 from 10:14 to 14:00 on 18 December. Once O is superseded there is no re-entry (E4). Consistent with SQ-4 and break-even | Confirm; no change proposed |
| P-3 | A change of the 4-hour direction ends O as a recommendation but not M (V5) | Confirm, or end M too |
| P-4 | At INVALIDATED, any remaining position keeps its existing management, with no completion close (V4). Closing it would be a new exit | Confirm |

---

## 11. Implementation

### 11.1 Switches

Each is off if left out. With both off the bot behaves exactly as the build beneath it.

- `STP_SEQUENTIAL_MOVEMENT`: §2–§4 and §6–§9. Needs `STRATEGY_STP_STRUCTURAL` and `STP_STRUCTURAL_ZONE_ENTRY`.
- `STP_SEQUENTIAL_FAILED_PASSAGE`: §5. Needs `STP_SEQUENTIAL_MOVEMENT`.

No new numerical setting. The tolerances used already exist: `rejection.near_level_within_pips`, `planner.break_beyond_pips`, `planner.failed_breakout_within_candles`.

### 11.2 Code (on top of the queued builds; nothing else touched)

| File | Change |
|---|---|
| `planner/opportunities.py` | Additive records only, with analysis unchanged: (a) each evaluation writes `current_ids` = {direction: recommendation ID} from the outcome it already decides; (b) the "wick sweep" event gains structured fields: candle start and end, extreme, close, far edge, zone in force. A parity test proves every other output is byte-identical |
| `stp/` (new small module `movement.py`) | Pure functions: classification (§3), the failed-passage test (§5.1) on the structured event, approach and selection (§7), and M's hourly break evaluation (§8), sharing the planner's rule through one extracted helper with a parity test |
| `trading/stp_zone_entry.py` | Movement state (load and save in its existing state file, restored at start); in `_on_tick`, with the switch on: classification before eligibility, §4 and §7 in place of the pair suspension, E1–E4 filtering, completion close before entry; reading the failed-passage event on each new planner file |
| `trading/trade_manager.py` (existing `close_now`) | No change; called with the completion reason |
| `config/switches.py`, `.env.example`, `docs/SETTINGS.md` | The two switches, documented, off |
| Records | New decision kind **"STP movement"**: initiated (cause: initial / terminal / failed passage, with evidence), class changes, refused entries (aligned / superseded / alternative / obstacle / behind), failed passage (candle, extreme, close, edge), completion close (trade, price), break pending / restored / invalidated, restored after restart, selection undetermined |
| `status()` | Exposes the movement for the dashboard. A dashboard panel is a later, separate item, not part of this design |

### 11.3 Order of work

1. Wait for the approved queue to finish (broker close, cadence, A–C) and for the A–C deployment.
2. Build on the resulting commit, in a separate worktree.
3. Full suite pre-commit, the same way as the queued units.
4. Deployment is a separate approval: matrix §0.3 request, owner restart, live demo as the judge.

No replay runs while the market is open.

---

## 12. Acceptance tests (fixtures from 18 December's recorded files; no profitability replay)

1. **One movement:** at every tick at most one movement exists. No STP structural trade is ever open against M's direction once M exists.
2. **Every transition explained:** each initiation records its cause and the plan; each conclusion records terminal arrival (X, tick) or failed passage (X, candle C, extreme, close, edge).
3. **Order:** in every transition the completion close precedes the successor's order, and the successor's order is never sent while a scoped trade is still open.
4. **SQ-4:** no position is ever opened from an aligned intermediate, superseded, alternative, behind or (unswept) obstacle plan.
5. **SQ-5:** the initial selection is identical for every tick inside one 5-minute candle, and independent of tick order (permutation test). Spread affects only whether the selected side's own price is inside.
6. **SQ-2 precision:** for 18 December the failed-passage test is true only for 202 on the 13:00 candle. It is false for 193/195 at 12:00 (superseded), for 203 at 11:00–14:00 (aligned) and for 201 at 15:00–17:00 (superseded / origin).
7. **Preservation:** break-even, half close, take profit, broker stop and D-10 produce exactly today's orders for an unchanged trade.
8. **Off parity:** with both switches off, today's full suite and the 18 December executor records are reproduced exactly.
9. **18 December sequence:** fed the recorded planner files and ticks, the executor produces the transitions in §13.1 at the stated ticks.

---

## 13. 18 December under the design, using only what was known at each moment

### 13.1 What the records support

Sources:
- STP's planner records as written at each evaluation: issued plans, lifecycle events, and the "analysis" re-checks that identify the current plan in each direction;
- the broker's ticks;
- the executor's and trade manager's records.

The cadence build was not live on 18 December. Its 15-minute evaluations might have issued or re-pointed plans between the hours. That cannot be shown from the records without running the planner (13.4).

Prices are executable ticks. Pips are per leg. There is no total (the owner's rule of 16 November).

| Time (UTC) | What STP knew then | Classification and decision | Price | Leg (pips) | Actual trade at that time |
|---|---|---|---|---|---|
| 06:00:07 | Current SELL 197 (12810.5–12817.2, P 12800.6, extended 12750); current BUY 196 (12792.2–12800.6) | – | | | |
| 06:12:07 | No movement (deployment case). 197: bid 12810.8 inside; last wholly-clear finished 5-minute candle (06:00, high 12804.1) below the zone, so price arrived rising, which matches "UP into resistance, then DOWN". 196: price not in its zone | **I4 → M1 SELL**, origin 197, Z_O 12810.5–12817.2, P 12800.6 | 12810.7 | | #3 same |
| 06:15:51 | Price service restart | M1 restored from saved state | | | |
| 07:05:04 | Current BUY 198 (12804.9–12815.4); 197 changed to 12804.9–12815.4 | 198 overlaps Z_O → **alternative**: not entered | | | #4 BUY 198 entered 12814.5, stopped −16.8 |
| 07:20 | 197 primary 12800.6 reached | Half close (kept); M1 → AT DESTINATION (not a reversal) | | half +8.7 | #3 same |
| 08:00:08 | Current SELL 199; current BUY 200 (12740.7–12750); 198 BROKEN | 199 aligned intermediate: not entered (SQ-4). 200 terminal (L ≤ P), not reached | | | |
| 09:00:07 | Current BUY **201** (12767.6–12778.7, published 09:00:07) | 201: H 12778.7 < oL, L ≤ P → **terminal** | | | |
| 09:01:04 | Offer 12778.7 inside 201; checks pass | **§4: completion close of M1's remainder**, then **M2 BUY**, origin 201, Z_O 12767.6–12778.7, P 12810.5 | close ≈12778.7–12778.9; entry 12778.8 | rest ≈ +31.8 | #10 same entry; #3's remainder actually stayed open until 13:46 and blocked SELLs 199 and 202 |
| 09:55 | Intermediate 12792.0 reached | Break-even set (kept) | | | same |
| 10:00:10 | Current SELL 202 (12792.0–12803.2); current BUY 203 (same zone); 201 superseded | 202: L > oH, H 12803.2 < P 12810.5 → **obstacle**. 203 aligned intermediate: not entered (SQ-4) | | | |
| 10:14:11 | Break-even stop | Position ends; **M2 continues** (P-2) | 12778.8 | 0.0 | #10 same |
| 10:43:54 | Offer inside 203 | Not entered (SQ-4) | | | #12 BUY 203 entered 12792.3, later −7.9 |
| 11:49:25 | Bid 12801.9 inside 202 | Obstacle: **arrival does nothing** (the premature SELL of Reading B is gone) | | | |
| 12:00:00 | Wick sweep on 193/195 (11:00 candle 12801.9, closed 12793.4) | Superseded plans: **does not count** | | | #13 level reversal SELL 12:01 |
| 13:46:09 | High 12809.2: beyond 202's far edge 12803.2; M2's P missed by 1.3 | (nothing until the hourly close) | | | #3 remainder stopped 12810.7 at 13:46:09; #15 SELL 202 entered 13:48:55 at 12803.2 |
| 14:00:00 | Wick sweep on **202**, current SELL, obstacle for M2: 13:00 candle went to 12809.2, beyond the zone edge 12803.2, closed back at 12800.2; 202 authorising | **§5: F1–F5 hold → failed passage.** M2 concluded; no open position to close; **M3 SELL**, origin 202 (re-checked 14:00:08: zone 12792.2–12803.2, zone break 12806.2, intermediate 12789.6, P 12776.2, extended 12750) | | | |
| 14:00:14 | Bid 12801.2 inside 202 (version 5, zone unchanged); checks pass | Direct zone entry; stop ≈12810.8 (zone break + 4.6) | 12801.2 | | |
| 14:05 | Intermediate 12789.6 reached | Break-even set at 12801.2; highest offer afterwards 12799.9 | | | |
| 14:35 | 202 primary 12776.2 reached (COMPLETED 14:40) | Half close (kept), at #15's actual offer 12777.4; M3 → AT DESTINATION | | half +23.8 | #15 half +25.8 |
| 14:38:23 | Offer 12778.7 inside 201, but 201 is superseded (current BUY is 203, which overlaps Z_O) | **Not a transition**: the early BUY of Reading B is gone | | | #17 BUY 201#t2 entered 12778.9, −8.5 (MOBILE) |
| 15:00:00 | 203 BROKEN; wick sweep on 201 (superseded, does not count) | | | | |
| 15:00:08 | Current BUY **205** (12765.1–12776.2), current SELL 204 (same zone) | 205: H 12776.2 < oL 12792.2, L ≤ P 12776.2 → **terminal**. 204 aligned intermediate | | | |
| 15:00:14 | Offer 12774.8 inside 205 (first read of the 15:00 file by the executor at 15:00:15); checks pass, as the executor's own 15:00:15 record shows | **§4: completion close of M3's remainder**, then **M4 BUY**, origin 205, Z_O 12765.1–12776.2, P 12809.2; stop ≈12757.0 (zone break 12762.1 − buffer) | close ≈12774.8; entry ≈12774.8 | rest ≈ +26.4 | 205 suspended by the pair rule until 15:36:48 (#19 at 12766.5) |
| 15:39:45 | Low bid 12763.9 | Stop holds (≈6.9 pips) | | | |
| 16:00 | Current SELL 206 (12792.2–12803.2); 205 changed | 206: H 12803.2 < P 12809.2 → **obstacle**; not reached (highest offer 12789.4) | | | |
| 17:00 | 204 BROKEN upward | No effect (alternative / aligned) | | | |
| 17:45 | M4 active | Position open | bid 12778.1 | ≈ +3.3 open | #15 remainder (SELL) and #19 (BUY) open together |

### 13.2 The four principal movements

| Movement | Extreme | Recognised by | When | Entry | Distance from the extreme |
|---|---|---|---|---|---|
| SELL | 12817.7 at 06:48:47 | Initial selection (approach rising into SELL 197) | 06:12:07 | 12810.7 | 7.0 below, 36 minutes before the high |
| BUY | 12773.5 at 09:02:50 | Terminal arrival at 201 (beyond M1's primary) | 09:01:04 | 12778.8 | 5.3 above, 1¾ minutes before the low |
| SELL | 12809.2 at 13:46:09 | Failed passage at obstacle 202 (13:00 candle) | 14:00:14 | 12801.2 | 8.0 below, 14 minutes after the high |
| BUY | 12763.9 at 15:39:45 | Terminal arrival at 205 (contains M3's primary) | 15:00:14 | ≈12774.8 (offer) | 10.9 above on the offer (bid 12771.5, 7.6 above), 39 minutes before the low |

**Result:**
- Four movements, each reversed once, in the correct order, with one direction held at a time.
- No STP position was open against the active movement at any moment.
- Plans 198, 199, 203, 204, 193/195 and 201 after 10:00 were never traded.
- Both premature points of Reading B (11:49 and 14:38) disappear:
  - the first through the obstacle class;
  - the second because 201 was no longer STP's current BUY reading.

### 13.3 Without failed passage (STP_SEQUENTIAL_FAILED_PASSAGE off)

- M2 continues past 13:46.
- No current SELL plan is ever terminal for M2, and M2 is not invalidated: no hourly close at or below 201's zone break 12764.6. BUY 205 at 15:00 is aligned intermediate and is not entered (SQ-4).
- From 15:00 the current SELL 204 overlaps M2's origin zone, so it is an alternative; from 16:00 the current SELL 206 is an obstacle (its top 12803.2 is below M2's P 12810.5).
- M2 remains the active BUY movement, positionless from 10:14, until 18:00.
- The 13:46–15:39 SELL movement is not recognised. Section 5 is what delivers obstacle turns.

### 13.4 Limits of this walkthrough

- 18 December is one day. It shows the sequence is coherent, not that it is profitable; the live demo is the judge.
- The cadence build's 15-minute evaluations were not live. With them on, a plan may become current between the hours. For example, a 15-minute evaluation between 14:15 and 14:45 could have made a BUY plan on 201's area current, and with it a terminal arrival earlier than 15:00. Only running the planner on that day would show it, and that is not done while the market is open.
- Stop margins on the day were ≈6.9 pips (M4) and ample elsewhere. The 0.3-pip case of Reading B no longer arises.

---

## 14. Decisions requested

| # | Decision |
|---|---|
| ID-1 | Approve this implementation design (sections 1–12) for building after the approved queue and the A–C deployment |
| ID-2 | Approve the failed-passage rule exactly as specified in §5.1–5.3 (F1–F5; only the existing wick sweep, only on the current opposing obstacle plan), under its own switch |
| ID-3 | Confirm the definition of the **current plan** (§1). It is what makes 201 ineligible after 10:00 and excludes the 12:00 sweep on 193/195 |
| ID-4 | Confirm the initial-direction rule (§7: approach on finished 5-minute candles matched to the plan's own expected movement) and the deployment rule for open trades |
| ID-5 | Confirm P-1 to P-4 (§10) |
