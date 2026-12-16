# STP with Bi retained: four design questions, the approved decisions and the available options (16 December 2026)

Read-only review. Nothing was changed, built, tested or run. No replay or profitability argument is used: the STP
historical-performance research is closed, Bi is retained, and no option below is recommended on performance grounds.
Where this note says which option is **most consistent with the approved design**, that is a reading of the approved
texts only, labelled as such. It is not a recommendation to change anything.

**Sources.**
- Code: Bi branch `/home/autobot/dev/stp-observed-extreme` (`3480bdb`, on production `5b5019e`).
- Findings: `findings_three.md` (this folder).
- STP architecture `~/research/structural_trade_planner_v1/ARCHITECTURE_AND_DESIGN.md` (ARCH) and `DECISION_REGISTER.md`
  (D-xx of 17 Nov, "SR D-xx" below).
- Integration design rev 3.2 (`docs/design/STP_STRATEGY_INTEGRATION_20261124.md` at `dbcffef`, "INT", OD-xx).
- In `/home/autobot/dev/reports-master-roadmap`:
  - `stp_strategy_design_20261207.md` ("STRAT", D-1..D-13, §12 Bi);
  - `stp_structural_exit_corrections_design_20261209.md` ("EC", its own D-1..D-8; written EC D-n here to avoid
    clashing with STRAT D-n);
  - `stp_zone_entry_implementation_20261214.md` (OD-Z1..Z9);
  - `stp_executor_defect_register_20261214.md`;
  - `stp_recommendation_generation_investigation_20261215.md`;
  - `stp_observed_extreme_verification_20261215.md` ("VER");
  - `profit_retention_investigation_20261215.md`;
  - `market_intelligence_decision_register.md` ("MIDR");
  - `autobot_functional_configuration_matrix.md`.

**Terms.**
- *Zone break*: an hourly close at least 3 pips beyond the zone's far edge.
- *Structure break*: a 4-hour close at or beyond the reference ∓ 3 pips. The reference is the confirmed 4-hour swing,
  or under Bi the observed extreme.
- *Band*: the part of a zone that lies beyond the structure break.
- Prices are in broker points (1 pip = 1 point).

---

## Q1. The structural relationship between the entry zone and the invalidation level

### 1.1 The question

**Question.** Must the 4-hour structure-break level (the premise's invalidation) have a defined position relative to the
entry zone and the zone break? Today it may fall inside the zone, a fraction of a pip from where entries are allowed,
while the broker stop sits about 9–12 pips further away.

**Mechanism (file:line, Bi branch).**
- `planner/assess.py:343-363` (`structural_reference`): while price is beyond the confirmed swing, the reference is
  the observed extreme. It includes the current price (line 359).
- `assess.py:541`: `struct_break = last_opp.price ∓ beyond`, where `beyond` is 3 pips.
- `assess.py:294-295`: a zone is UNLIKELY only when it lies **wholly** beyond the reference. A straddling zone stays
  NEAR or PLAUSIBLE.
- The level map's non-fixed "New York session low (so far)" is often the observed extreme itself. The zone is then
  built around the reference.
- Entry is anywhere inside the zone (`trading/stp_zone_entry.py`). FC-07 is checked against the **zone break only**
  (`stp_zone_entry.py:509-511`).
- After entry, the trade's frozen structure break closes it on a 4-hour close
  (`strategies/stp_structural/strategy.py:236-255`). The broker stop is at the zone break plus the buffer
  (`strategy.py:137-145`).
- STP-Bi-fixed keeps the published structure break (`planner/keeper.py:112-145`, called at `:295`). The zone edges
  and the zone break still follow the re-plan (keeper docstring, FC-05).

**Examples (findings §1).**
- 14 Dec, STP-GBPUSD-20261214-1600-12 BUY.
  - Zone 12850–12854; reference = observed low 12854 (NY session low so far).
  - Structure break 12851, inside the zone; zone break 12847; broker stop 12842.0.
  - Fills 12851.2–12851.6 were 0.2–0.6 pips from the structure break.
  - Three trades went to the broker stop (−9.3 to −9.6). The 19:57 trade was closed by the structural exit at 20:00
    (−1.4).
- 15 Dec 06:00/06:12: the observed low equals the zone bottom 12839.6, so the structure break (12836.6) equals the
  zone break (12836.6).

### 1.2 Approved decisions that govern it

| ID / source | Quoted text | What it leaves unspecified |
|---|---|---|
| ARCH §9.3 (17 Nov) | UNLIKELY: *"It lies beyond the dominant structure's invalidation point (reaching it would itself break the 4-hour structure)"* | Whether "lies beyond" means wholly or partly beyond. The code reads it as wholly (VER §1.2) |
| SR D-14 (approved, modified, 17 Nov) | *"UNLIKELY comes from structure (a zone beyond the dominant structure's invalidation point)"* | Same as above |
| SR D-20 (approved D+A, 17 Nov) | *"one 4-hour close beyond the last swing for structure"*; *"The 4-hour structural break uses the same 'close at least 3 pips beyond' form against the last confirmed 4-hour swing (P-B10)"* | Any ordering against the zone or the zone break |
| ARCH §10.2 | Lists the zone break and *"Failure of a significant level between entry and destination"* as separate triggers | The levels' order |
| STP-Bi (MIDR, 15 Dec) | *"the observed extreme since that swing is the reference for reachability (UNLIKELY …) and for the 4-hour structure-break invalidation"* | Whether the reference may lie inside the zone |
| STP-Bi-fixed (MIDR, 15 Dec) | *"Once a recommendation is published, its structure-break level stays fixed: it is not moved further away as price makes new extremes"* | – |
| STRAT D-4 (B, 7 Dec) | *"bot closes on STP's hourly close, broker stop at the zone-break price plus STP's stop buffer"*. §7: closed on *"a confirmed zone break (D-4), a 4-hour structure break"* | Which level governs when the structure break lies nearer than the zone break |
| FC-07 (IMPLEMENTATION_READINESS) | *"Yes, refuse an entry whose price is already beyond the invalidation price (for a sell, at least 3 pips above the zone top)"* | It names the zone break only. The structure break is not covered |
| STRAT D-3 (a), amended §10 / owner 14 Dec | Entry when the executable price is inside the zone. Both edges count | Entries inside the band |

**Already considered and not chosen.**
- VER §1.3 classified the arrangement as an **"APPROVED DESIGN LIMITATION (it exists without Bi; Bi makes it more
  frequent)"**. It offered *"(a) refuse a zone whose structure break lies inside it; (b) move the zone's far edge to
  the structure break; (c) accept as is"* with *"None is required for Bi as approved"*. No decision was taken.
- STRAT D-4 (C), *"the hourly close only, with a far protective stop at the 4-hour structure-break price"*, was
  **rejected**: *"the loss within the hour is too large"*.
- Recommendation-generation investigation, option B (reachability only, keeping the confirmed-swing structure break):
  **not recommended, because "Its plans would be invalid on issue"** (FC-07 principle). Bi was adopted instead.

**Not specified anywhere:** an order between the structure break, the zone, and the zone break (VER §1.2 point 3).

### 1.3 Options

**Q1-A. Keep as approved (no change).**
- *Change:* none.
- *Amends:* nothing.
- *Structural or filter:* –
- *Effect on Bi:* none. It keeps the arrangement in about 12 % of distinct Bi recommendations (6 % live, without Bi).
- *Interactions:* Q4 is unaffected. Q3: the structure-break exit can close a trade near its entry, before break-even
  logic is relevant.
- *Footprint:* none.
- *Validation:* none new. Record the limitation in the matrix (STP-15 note), as VER §1 already does.

**Q1-B. A zone that contains its own structure break is UNLIKELY ("partly beyond" reading of ARCH §9.3).**
- *Change:* `choose_zone` would treat a zone as UNLIKELY when any part of it lies beyond the structure break, not
  only when the whole zone does. That zone is then not recommended. A lower-ranked or no zone results (D-16 is
  unchanged, so no alternative is assessed: STP-C was not approved).
- *Amends:* the implementation reading of SR D-14 / ARCH §9.3 (owner wording needed: "beyond" = partly beyond). It
  also touches STP-Bi in the straddling case.
- *Structural or filter:* **structural**, if justified by §9.3's own clause *"reaching it would itself break the
  4-hour structure"*. It would be a filter if justified by outcomes.
- *Effect on Bi:* Bi keeps publishing beyond the confirmed swing, but not zones built around the observed extreme
  itself. That is the common Bi pattern (the NY-session-low zone): 1600-12 would not be published, and 15 Dec
  06:00 would be (its structure break equals the zone break, so it is not inside). **This option removes a material
  part of Bi's new publications.**
- *Interactions:* it removes the Q4 trigger in cases like 1600-12, where the extreme is in the zone. It interacts with
  Q2, because fewer countertrend recommendations are published at the extreme.
- *Footprint:* `planner/assess.py:294-295` (the comparison uses the structure break, so the structure break must be
  computed before `choose_zone`, about lines 451/541); reason text; tests.
- *Validation:*
  - Switch-off identity (Bi F-1).
  - Bi F-3 (15 Dec 10:00) unchanged.
  - Reference cases: VER §1.1 rows (19 Nov 17:00/19:05/20:00, 9 Dec 12:00/21:00, 14 Dec 12:00/16:00) and production
    9 cases (e.g. 20261201-1600-83, 20261214-0200-158), each now UNLIKELY with the reason in words.
  - A zone whose structure break equals its zone break: still published.

**Q1-C. Clip the zone at the structure break (VER option (b)).**
- *Change:*
  - The far edge becomes the structure-break price. The published zone ends where the premise ends.
  - The zone break (far edge ∓ 3) and so the broker stop move inward by the band width.
  - The structure break then lies at the far edge, and the zone break 3 pips beyond it.
- *Amends:* zone construction (ARCH zone rules / SR D-07 edges as built). It amends nothing in D-14 or D-20. FC-05
  identity is unaffected (fixed levels unchanged), but the edges no longer come only from levels.
- *Structural or filter:* **structural** (the zone is bounded by the plan's own invalidation). It refuses nothing; it
  narrows where entry is permitted.
- *Effect on Bi:* publication is unchanged; the authorised area shrinks. 1600-12 would become 12851–12854 (3.0 pips);
  some zones would become very narrow or zero-width.
- *Interactions:*
  - OD-Z3 (3-pip minimum width, built, off). A clipped zone under 3 pips is hard to execute (implementation report §3).
  - **Q4**: a further source of moving edges, because the clip moves with each re-plan's zone while the structure
    break is fixed (STP-Bi-fixed).
  - Q3: the stop moves closer, so the break-even/intermediate geometry changes.
- *Footprint:* `planner/assess.py` (after line 541, before `plan.invalidation`); `planner/keeper.py` (a fixed
  structure break versus moving edges: re-clip on update); reason text; dashboard. The executor is unchanged (it
  reads the published zone).
- *Validation:*
  - Published edge = structure break whenever it was inside.
  - Zone break and stop recomputed.
  - Zone-width cases against OD-Z3 on and off.
  - Same-identity update keeps the clip at the fixed level.
  - The 1600-12 sequence (16:00–20:00) replayed as a functional test of records, not P&L.

**Q1-D. Order the levels: the structure break never lies inside the zone (reference = the further of the observed
extreme and the zone's far edge).**
- *Change:*
  - When the observed extreme (or a confirmed swing) lies inside the chosen zone, the structure-break reference is
    taken as the zone's far edge.
  - The 4-hour level then coincides with the hourly zone-break price (as on 15 Dec 06:00).
  - Elsewhere it is unchanged.
- *Amends:* STP-Bi's reference definition and ARCH §10.2 / SR D-20's reference, in the straddling case only. It
  applies with or without Bi, because production has the same 6 % of cases.
- *Structural or filter:* **structural** (the zone itself is the structure the plan defends). It refuses no entry.
- *Effect on Bi:*
  - Publication is unchanged.
  - The structure break moves further away in the straddling case, at publication only. This is not a post-publication
    move, so STP-Bi-fixed is not breached, but the owner should confirm it is compatible with the spirit of "not
    moved further away".
  - The hourly zone break becomes the operative invalidation, consistent with STRAT D-4 (B).
- *Interactions:* Q4 (the reference is then tied to the far edge, which can move during BROKEN: the edge must be the
  one at publication, under STP-Bi-fixed). Q3 is unaffected.
- *Footprint:* `planner/assess.py` around 541 (needs the chosen zone `z`, which is available there); keeper unchanged
  (the published level stays fixed); reason text "beyond the zone's far edge".
- *Validation:*
  - Every VER §1.1 case: structure break = zone break.
  - Non-straddling Bi plans identical (F-6 adapted).
  - F-7 (no plan issued already invalidated) holds.

**Q1-E. Extend FC-07 at the executor to the structure break (no entry in the band).**
- *Change:* the executor refuses a tick at or beyond the structure break, as it already does for the zone break. The
  planner is unchanged.
- *Amends:* FC-07's scope, which names only the zone break.
- *Structural or filter:* **structural** under FC-07's own rationale (*"Such an entry would sit on the wrong side of a
  break"*).
- *Effect on Bi:* none on publication.
- *Interactions:* it does **not** address the 1600-12 fills, which were 0.2–0.6 pips on the near side of 12851. It
  only stops entries inside the band. It is the narrowest option, and it leaves the "invalidation a fraction of a pip
  from entry" arrangement in place.
- *Footprint:* `trading/stp_zone_entry.py:509-511`; `orders/sender.py _stp_boundary` (the boundary check at send).
- *Validation:* an executor test with a tick in the band (refused, temporary refusal, visit not used) and a tick just
  inside the near side (entered).

**Most consistent with the approved design (reading only).**
- **Q1-A**: no approved text orders the levels, and VER classified the arrangement as approved behaviour.
- If the owner wants an ordering, **Q1-D** changes only the reference in the case that no decision anticipated. It
  follows D-4 (B)'s choice of the hourly zone break as the operative invalidation, and refuses nothing.
- Q1-B and Q1-C each reinterpret a different approved rule (D-14 reachability; zone construction).

---

## Q2. Distinguishing a potential turning location from an actionable corrective opportunity

### 2.1 The question

**Question.** STP publishes a recommendation at any reachable zone in either direction. Under direct zone entry, every
published zone is immediately tradeable. Should a zone at which price **might** turn (a support below a still-falling
market, often at the observed extreme) be distinguished from one where the market evidence says a corrective move is
**under way**? And if so, by what approved structural evidence?

**Mechanism.**
- Both directions are planned every hour (`assess.py:438`). For a one-direction plan the condition is **context
  only** (`assess.py:453-457`).
- A plan against the 4-hour direction is labelled "countertrend reversal" whatever the condition, including
  CONTINUATION (`assess.py:471-474`).
- Reachability NEAR/PLAUSIBLE uses geometry only (`assess.py:294-302`): no condition or momentum evidence is read.
- Bi makes support below the confirmed swing low reachable (`structural_reference`) without touching direction or
  condition. Each new low can give a new identity, one per direction per hour (OD-17).
- Zone entry trades on the first eligible tick inside the zone, at publication if price is already there (OD-Z7). No
  rejection candle is required (`trading/stp_zone_entry.py`; implementation report §1: *"no bounce, pierce, reversal
  or confirmation candle"*).
- The only momentum check at entry, the OD-Z4 Bollinger exception, applies to a BUY at the **upper** band. *"A SELL at
  the upper band, or a BUY at the lower band, is not this exception."*

**Examples (findings §2).**
- 19 Nov: 1500-53 (CORRECTION_ACTIVE), 1600-54 and 1700-55 (**CONTINUATION**). All are countertrend-reversal BUYs,
  each zone below the last one as the fall continued (references 13119.1 → 13107.2 → 13104.4).
- 14 Dec 1600-12: BEARISH, CONTINUATION, countertrend reversal; four entries on visits `#t1`, `.v2`, `.v4`, `.v5`.

### 2.2 Approved decisions that govern it

| ID / source | Quoted text | Note |
|---|---|---|
| ARCH §9.3 PLAUSIBLE | *"No Major zone lies in between, and the opportunity evidence supports a move towards the zone (a corrective reversal: EXHAUSTION, CORRECTION_LIKELY or CORRECTION_ACTIVE; a healthy-trend pullback: CONTINUATION)"* | The original design tied actionability to the condition, through the one-direction gate (SR D-10) |
| INT §16.1 (OD-06, OD-16) | D-10 *"Condition classes gate a recommendation"* → amended: *"They describe with-H4 proposals; no gate"* | The gate was removed deliberately |
| OD-06 | *"H4 direction is context, not a restriction"* | – |
| OD-16 | *"apply the existing structural credibility criteria (D-14, D-16, D-18, D-1) independently in both directions; H4 recorded as context."* | – |
| OD-17 | *"one new opportunity per direction per hourly forecast; existing valid opportunities are retained."* | – |
| INT §11 | *"remove the H4-direction and condition gates … behind STP_BIDIRECTIONAL; record the H4 direction, condition and six factors as context"* | – |
| STRAT §1 / D-2 (7 Dec) | Countertrend reversal = *"Any other plan while the 4-hour direction is BEARISH or BULLISH"*; D-2 *"All three, no extra filter"* | The owner was offered *"treat the countertrend reversal differently"* and did not take it |
| STRAT D-3 (a), 7 Dec → owner 14 Dec | D-3 (a) "the confirmed rejection" was approved. On 14 Dec the owner stated this *"was never the intention"*. Expected: *"Open in the recommendation's direction when the executable price is inside its zone"* (defect register, D2). Built as the zone-entry executor (OD-Z1..Z9, DEP-STPZ) | Entry confirmation was removed on the owner's instruction |
| OD-Z4 (14 Dec) | Exhaustion exception at the with-move band only (above) | Mirror case not specified |
| STP-Bi (15 Dec) | *"Swing confirmation, direction, structure and condition unchanged … Supersedes … the expected 'no BUY proposal' result of the integration design §14.2"* | Bi deliberately allows BUYs below a confirmed low |
| SR D-24 (A, 17 Nov) | *"Record wick sweeps, completed breaks and reclaims. Not mandatory filters yet."* Option C, *"Make 'sweep then reclaim' a required filter"*, was **not chosen** | Precedent for record-only evidence |
| P6-D3 (8 Dec) | *"No predictive exhaustion rule (travel, ADR, count, divergence or projection threshold)"* | Limits any option that predicts a turn |

**Unspecified.**
- No approved text separates "a zone where price may turn" from "a corrective move under way" once the condition gate
  is removed. The opportunity label is descriptive only (STRAT §1: *"The label does not change how a plan is built"*).
- Nothing restricts a same-direction successor after a predecessor breaks (findings §2).

**Considered and not chosen.**
- D-2's alternative (treating countertrend reversals differently).
- D-3 (b)/(c) in their original form.
- SR D-24 C.
- STP-C (assessing lower-ranked zones).

### 2.3 Options

**Q2-A. Keep as approved (no change).**
- *Change:* none. Every reachable zone is actionable at the first eligible tick.
- *Amends:* nothing.
- *Structural or filter:* –
- *Effect on Bi:* none.
- *Interactions:* Q4 restorations re-enable entries on the same recommendation; OD-Z1 visits allow repeats.
- *Footprint:* none.
- *Validation:* none new.

**Q2-B. Record the distinction, with no effect on trading (D-24 A precedent).**
- *Change:* each published recommendation carries an explicit classification, e.g.
  - "turning location": counter-H4, condition not in {EXHAUSTION, CORRECTION_LIKELY, CORRECTION_ACTIVE}, or the
    reference is an observed extreme;
  - "corrective opportunity": otherwise.
  It is shown on the dashboard and in the trade journal. Authorisation is unchanged.
- *Amends:* nothing (an observation field).
- *Structural or filter:* neither; information only.
- *Effect on Bi:* none.
- *Interactions:* it supplies the evidence base the owner would need before Q2-C, Q2-D or Q2-E, without judging by
  replay.
- *Footprint:* `planner/assess.py` (observations), `planner/keeper.py` (carried on update), dashboard rendering, and
  `strategies/stp_structural/strategy.py frozen_plan` (copied to the trade record).
- *Validation:* field values on the reference cases (19 Nov 1500-53 / 1600-54 / 1700-55; 14 Dec 1600-12; Bi F-3
  15 Dec 10:00), and switch-off identity.

**Q2-C. Restore the ARCH §9.3 evidence clause for counter-H4 plans (publish, but authorise only with corrective
evidence).**
- *Change:*
  - A plan against the 4-hour direction is published as now. It authorises zone entry only when STP's own 4-hour
    condition reads EXHAUSTION, CORRECTION_LIKELY or CORRECTION_ACTIVE.
  - Otherwise it stays published as a "turning location" (WAITING, not authorising). It becomes actionable if a later
    re-plan's condition qualifies (updated in place).
- *Amends:* the D-10 → "no gate" amendment (OD-06/OD-16) for authorisation, and STRAT D-2 *"no extra filter"*.
- *Structural or filter:* it uses the STP model's own condition classes, and ARCH's original rule. It **reverses an
  explicit owner decision**, so it needs explicit approval and must not be justified by outcomes.
- *Effect on Bi:* Bi keeps publishing beyond the confirmed swing; fewer of its BUYs authorise while the condition is
  CONTINUATION (19 Nov 1600-54 / 1700-55 and 14 Dec 1600-12 would be published, not actionable).
- *Interactions:* Q1 is unaffected. Q4: a reclaim restores ACTIVE but still not actionable under this rule.
- *Footprint:*
  - planner: an `actionable` flag in the plan and on update;
  - `trading/stp_zone_entry.py` (eligibility reads the flag);
  - `stp/authorise` for gated use (Stage B is off: PD-03);
  - the dashboard.
- *Validation:*
  - Counter-H4 + CONTINUATION → published, refused with the reason in words.
  - Counter-H4 + CORRECTION_ACTIVE → enters.
  - A condition change on re-plan → becomes eligible on the next tick.
  - With-H4 plans unchanged; switch-off identity.

**Q2-D. Turning evidence at the zone from approved structure: an observed-extreme recommendation becomes actionable
once a confirmed hourly swing forms at or beyond it.**
- *Change:*
  - While a recommendation's reference is an **observed** extreme (Bi case), it is published but authorises only
    after an hourly swing low (BUY; high for SELL) is confirmed at or inside the zone.
  - The confirmation uses the approved hourly swing rule (`[levels] turning_candles_each_side` 3,
    `turning_min_move_pips` 20, `turning_move_within_candles` 6), as OD-Z4 already does. No new number.
- *Amends:* the 14 Dec direct-entry intent for this case (entry on the first tick inside), and STP-Bi only in that the
  Bi publication would not authorise at once.
- *Structural or filter:* **structural**. "The extreme has turned" is defined by the same swing machinery that defines
  the reference. It is not a momentum or exhaustion prediction (consistent with P6-D3).
- *Effect on Bi:* Bi keeps publishing beyond the confirmed swing. The authorisation waits for a confirmed hourly turn.
  Under the 3-candle rule that is three hours or more, and the 20-pip move rule may mean price has left the zone (no
  chasing: STRAT §10.1(5)). **This option may make many Bi recommendations non-executable in practice**
  (UNVERIFIED; it would need counting on reference cases, not P&L).
- *Interactions:*
  - Q1: once a turn is confirmed, the extreme is fixed. A structure break inside the zone becomes a confirmed-swing
    break, as in production.
  - Q4: a BROKEN-then-reclaimed recommendation must still meet the turn requirement.
- *Footprint:*
  - planner (a reference-confirmed flag, re-evaluated hourly in `planner/opportunities.py`);
  - executor eligibility;
  - `stp.authorise.new_extreme` / the hourly swings helper (reuse);
  - the dashboard.
- *Validation:*
  - 19 Nov and 14 Dec sequences: published, not eligible, until a confirmed hourly swing low.
  - Recommendations with a confirmed-swing reference: unchanged.
  - Switch-off identity.

**Q2-E. Mirror the OD-Z4 recipe at the opposite band (a BUY at the lower band enters only when STP's exhaustion
recipe reads the fall as exhausted).**
- *Change:* at the lower 5-minute band, a counter-move BUY (mirror for SELL) is temporarily refused unless OD-Z4 steps
  1b, 3 and 4 read exhaustion. That is the inverse of OD-Z4's refusal.
- *Amends:* OD-Z4's scope (it explicitly excludes this case), and the direct-entry intent.
- *Structural or filter:* uses only approved definitions (STP's EXHAUSTION recipe). However, P6-D3 records that no
  predictive exhaustion rule is approved, and the OD-Z4 report states that the rule is *"the owner's assessment …
  not a finding"*. **Owner wording required. Without it, this is a filter.**
- *Effect on Bi:* publication unchanged; entries at a falling extreme deferred.
- *Interactions:* Q1 (fewer band entries); Q4 (restorations are subject to it).
- *Footprint:* `strategies/stp_structural/extremes.py` (a mirror branch), its switch, and executor tests.
- *Validation:* the mirror of the 13 OD-Z4 tests; the 1600-12 visits as functional records.

**Most consistent with the approved design (reading only).**
- **Q2-A.** OD-06/OD-16, the D-10 amendment, D-2 and the owner's 14 Dec direct-entry instruction each chose explicitly
  not to make this distinction for trading.
- **Q2-B** is the only change that amends no approved decision. It follows the D-24 A "record, not filter"
  precedent.
- Q2-D is the trading option most grounded in the model's own structure, but it partly reverses the 14 Dec entry
  intent.

---

## Q3. Profit retention after reaching the first structural destination

### 3.1 The question

**Question.** After a trade reaches the **intermediate** destination (the first structural destination), the design
moves the stop to break-even. Nothing else is retained until the primary. Should anything between the intermediate and
the primary retain part of the open profit, and if so, by which structural rule?

**Mechanism.**
- `strategies/stp_structural/strategy.py:258-296` (`trade_exits`):
  - TP at the extended destination when there is one, else at the primary (`:279`);
  - half close at the primary only when an extended destination exists;
  - break-even at the intermediate when it lies ahead of the fill and before the primary (`:281-282`), else with the
    half (`:283-284`);
  - C2 half-way break-even only when the plan gives none (`:292-294`);
  - `ladder: False`.
- `trade_manager/manager.py:703-718` (`_break_even`) and `:425-432` (half close).

**Examples (findings §3).**
- 20 Nov 11:57 BUY 13094.5: intermediate 17.1, primary 41.0, best +34.1 (6.9 short of the primary); break-even at
  13:00; stopped at entry 18:35, 0.0.
- 10 Dec 16:01 BUY: intermediate 18.5, best +23.4; 0.0.
- In all nine trades listed, break-even moved exactly at the designed trigger and the trade returned to the entry.

### 3.2 Approved decisions that govern it

| ID / source | Quoted text |
|---|---|
| STRAT D-5 (7 Dec, clarified rev 3.1) | *"Half and rest; all at the primary when there is no extended destination … the broker take profit is at the extended destination, and AutoBot manages the 50% close at the primary"* |
| STRAT D-6 | *"Break-even at the intermediate destination — Approve"*; §7: *"Moved to the entry price when price reaches the intermediate destination. If the entry is already past it, or it equals the primary, break-even comes with the half close"* |
| EC D-3 A / EC D-4 (9 Dec) | *"once the trade has gone half the distance from its fill to the primary … the stop moves to the open price"*; *"The structural objective is untouched … no part is closed early"*; applies *"Only when the plan has no break-even today"* |
| EC D-3 C (9 Dec), **not chosen** | *"close half at the half-way point, then break-even … This banks profit, but takes half the position off before the structural objective. It changes the objective rather than protecting it."* |
| EC D-3 B, **not chosen** | *"break-even once price leaves the entry zone on the destination side"*. The distance depends on the fill's place in the zone |
| STRAT D-5/D-6 review (cb29b47), matrix MG-07 / profit-retention §3 | STP structural is exempt from the emerging-trend ladder (`ladder: False`). The profit-retention investigation keeps *"the exemptions for STP structural and the tick strategies"* (PR-2) |
| PR-2b (15 Dec) | Break-even at +15 (for EMA pullback): **Deferred** |
| PR-3 (15 Dec) | Protection triggered by a change of market state (P-3 (b)/(c)/(d)): **rejected** |

**Unspecified.** No approved design defines any stop movement or partial close **between** the intermediate and the
primary (findings §3: *"No approved design specifies a partial close or a trail at the intermediate destination"*).
The intermediate's role is defined only as the break-even trigger.

### 3.3 Options

**Q3-A. Keep as approved (no change).**
- *Change:* none. Break-even protects capital, not profit. The only profit taking before the extended destination is
  the half at the primary.
- *Amends:* nothing.
- *Structural or filter:* –
- *Effect on Bi:* none.
- *Interactions:* none.
- *Footprint:* none.
- *Validation:* none.

**Q3-B. Half close at the intermediate destination (then break-even).**
- *Change:*
  - D-5's half close moves from the primary to the intermediate (or adds one there).
  - The rest runs to the primary / extended destination at break-even.
- *Amends:* STRAT D-5 and D-6. It is the same principle as **EC D-3 C, which the owner did not choose** (*"changes the
  objective rather than protecting it"*).
- *Structural or filter:* structural trigger (a published destination). It is not an entry filter, but it changes the
  approved objective.
- *Effect on Bi:* none (exits only).
- *Interactions:* Q1-C (a closer stop) changes the intermediate's distance relative to risk.
- *Footprint:* `strategies/stp_structural/strategy.py trade_exits` (the `half` source); the manager is unchanged (it
  already executes `half_at_pips`); C1 spread-aware variant (`targets_on_chart`).
- *Validation:*
  - The nine findings-§3 trades as functional fixtures: half recorded at the intermediate, break-even after.
  - Half done once (restart safety, D-5 clarification).
  - C1 on SELL: bid-based.

**Q3-C. Structural stop step: once price is beyond the intermediate destination, the stop moves behind that
destination zone (a passed obstacle).**
- *Change:*
  - After an hourly **close** beyond the intermediate destination zone (for a BUY, a close above its top, using the
    D-20 form of 3 pips beyond), the stop moves from break-even to the intermediate zone's near-side edge less STP's
    stop buffer.
  - No part is closed, and the objective is untouched.
- *Amends:* it adds a rule after D-6. D-5/D-6 and EC D-3 A are kept. It must be checked against EC D-3 C's reasoning;
  it protects and does not bank, so it is consistent with *"the structural objective is untouched"*.
- *Structural or filter:* **structural**. It uses the plan's own published zone, the D-20 close test and the approved
  buffer, with no new number. The rationale (an obstacle passed on a close no longer stands in the way) is new and
  needs the owner's wording.
- *Effect on Bi:* none.
- *Interactions:*
  - It overlaps the D-4 B close-based exits.
  - It needs C3 stepping (minimum stop distance) for the move.
  - Note: of the nine findings trades, most never closed an hour beyond the intermediate. Whether any would qualify is
    **UNVERIFIED**, and that is not a basis for choosing.
- *Footprint:*
  - `trade_exits` (publishes the intermediate zone's edge in the exits);
  - `trade_manager/manager.py` (a new hourly-close step through `_move_stop`);
  - the frozen plan must carry the intermediate zone's edges (today only the price: `strategy.py frozen_plan`).
- *Validation:*
  - Fixtures: hourly close beyond the intermediate → stop at the edge minus buffer.
  - A wick only → no move.
  - Never backwards (the `_closer` rule).
  - Restart restores the stop.

**Q3-D. Extend C2's half-way break-even principle as a second step: at half-way from the intermediate to the primary,
the stop moves to the intermediate price.**
- *Change:* a geometric step that scales with each plan's own destinations, as EC D-3 A did. No part is closed.
- *Amends:* it extends EC D-3 A/D-4 beyond the single-target case. EC D-4 explicitly limited correction 2 to plans
  with no break-even.
- *Structural or filter:* geometric, from structural destinations (EC D-3 A's own justification: *"a structural
  midpoint, not a pip amount"*). EC D-3 A records that *"One half is the design choice … not optimised"*.
- *Effect on Bi:* none.
- *Interactions:* Q3-C (alternative, not complementary).
- *Footprint:* `trade_exits` (a second-step field); manager (a step after `_break_even`).
- *Validation:* as Q3-C, using the price-based trigger (on the bid for SELL under C1).

**Not offered:**
- Applying the emerging-trend ladder or a pip-based break-even (PR-2b style) to STP. These are not structural to STP's
  model, and STP's exemption was kept on 15 Dec.
- State-triggered protection (rejected, PR-3).

**Most consistent with the approved design (reading only).**
- **Q3-A.** D-5/D-6/EC D-3 were decided with this trade-off visible, and the partial-close alternative (EC D-3 C) was
  declined in terms.
- If the owner wants retention, **Q3-C** keeps the objective whole and uses only the plan's own zones and the D-20
  close test, which matches EC D-3 A's stated principle.

---

## Q4. Restoration after a failed breakout when the zone boundary has since moved

### 4.1 The question

**Question.** A recommendation is BROKEN at an hourly close beyond its far edge. During BROKEN, a same-identity
re-plan moves that far edge (a non-fixed level joins the zone). Against which edge is the OD-31 reclaim tested: the
edge that was broken, or the edge as it stands after the update?

**Mechanism.**
- `planner/opportunities.py:185-200` (`hourly`): `low, high` are read from `rec["entry_zone"]` at each hourly check,
  and `edge = high if bear else low`. While BROKEN, `back = close > edge` (BUY) restores ACTIVE. The `broken` record
  stores only `broken_utc` and `candles` (`:212`); the edge at the break is not kept.
- `replan` (`:315-327`): a same-identity, overlapping plan updates **any** tracked record in place, BROKEN included
  (`Keeper._update_from`, `planner/keeper.py:269-299`). That moves `entry_zone`, `far_edge` and `zone_break_close`.
- STP-Bi-fixed keeps only the structure break (`keeper.py:112-145`).
- The executor then trades on the restored record (`trading/stp_zone_entry.py`: WAITING/ACTIVE authorise), with the
  stop at the then-current zone break (`strategy.py:137-145`).

**Example (findings §2, side observation C, 1600-12 `recommendations.jsonl`).**
- 18:00:00 BROKEN: the 17:00 close 12844.1 was 5.9 pips below the bottom 12850.
- 18:00:03 re-plan: *"changed: zone edges 12850-12853.8 to 12841.8-12852.5"* (the new NY session low so far joined).
- 19:00:00: *"failed breakout … closed back above 12841.8"* → ACTIVE. The 18:00 close was 12849.8, still below the
  12850 that was broken.
- 19:00:03: edges back to 12850-12852.5. BUYs followed at 19:00 and 19:57.

### 4.2 Approved decisions that govern it

| ID / source | Quoted text |
|---|---|
| OD-31 (INT rev 3.2, 24 Nov) | *"The existing 3-hourly-candle failed-breakout window (P-F7 = 3) is retained; the opportunity returns to Watch & Wait immediately at the qualifying reclaim close. (INV-2)"* |
| OD-07 | *"A failed breakout returns the opportunity to Watch & Wait"* (A, with P-F7 = 3) |
| INT §6.2 | BROKEN → ACTIVE on *"an hourly close back inside the far edge within P-F7 (3) closes (the qualifying reclaim)"*; *"live | the same identity, edges moved by non-fixed levels | hourly re-plan | updated in place ('changed')"* |
| INT §6.3 | *"The first hourly close back inside the far edge within P-F7 = 3 closes restores Watch & Wait at that close: its id, test count and duplicate keys are kept."* |
| SR D-24 (A, 17 Nov) | *"reclaim, a later close back on the original side; … failed breakout, a confirmed close beyond and then a close back within N candles"* |
| SR D-20 (D for zones) | Zone invalidated by an hourly close at least 3 pips beyond the far edge |
| SR D-22 A / OD-02 / FC-05 | Supersede only for the same identity with changed structure. Non-fixed edge moves update in place |
| INT tests T-08, T-10..T-12, FT-A4b | They cover the in-place update and the reclaim **separately**. No test combines them |

**Unspecified.**
- Whether "the far edge" in §6.2/§6.3 is the edge at the break, or the edge after an in-place update during BROKEN.
- Whether a BROKEN record counts as "live" for in-place updates. INT §6.1 lists BROKEN as tracked, not authorising,
  and the §6.2 "live" rows do not define the term.
- SR D-24's "the original side" points to the side of the level that was crossed, but D-24 was written for
  recorded-only events (UNVERIFIED that this reading was intended for OD-31). The findings classified this as a
  **design gap (C)**, not a defect.

### 4.3 Options

**Q4-A. Keep as implemented (current edge).**
- *Change:* none. The reclaim is tested against the far edge after any in-place update.
- *Amends:* nothing. It is one reading of a silent text, and the owner would confirm it as the meaning.
- *Structural or filter:* –
- *Effect on Bi:* none.
- *Interactions:* with Bi, the observed extreme / session low that moves the edge is the same price that sets the
  reference (Q1). Restorations can re-enable entries on the same recommendation (Q2).
- *Footprint:* none. Add a T-08 + T-11 combined test to pin the behaviour.
- *Validation:* the 1600-12 sequence as a fixture asserting ACTIVE at 19:00.

**Q4-B. Reclaim against the edge that was broken (freeze it at the break).**
- *Change:*
  - On entering BROKEN, record the far edge (`broken.edge`). The OD-31 reclaim tests that value.
  - In-place updates during BROKEN still update the record (zone, destinations), unchanged.
- *Amends:* nothing approved. It is a clarification of §6.2/§6.3's "the far edge" in D-24's sense (*"back on the
  original side"*). It needs the owner's wording as the meaning of OD-31.
- *Structural or filter:* **structural** (a failed breakout is defined relative to the level that was broken). It is
  not a filter: it is the definition of the restore event.
- *Effect on Bi:* none on publication. In the 1600-12 case, the 19:00 restoration would not occur (12849.8 < 12850).
  The 20:00 hourly close would be the third and final candle.
- *Interactions:*
  - Q1-C/Q1-D: if the edges are later clipped or tied to the reference, the frozen value is unaffected.
  - A remaining sub-question: after the reclaim, which zone (current or at break) does the executor use? Under Q4-B,
    the current published zone, unchanged.
- *Footprint:* `planner/opportunities.py:209-216` (store the edge), `:191-200` (use it), the event text; restart
  persistence (in `opportunities` state, already JSON).
- *Validation:*
  - T-11 variants: the edge moved outward during BROKEN, and a close between the old and new edges → stays BROKEN.
  - A close back above the old edge → ACTIVE.
  - The edge moved inward → reclaim at the old edge (decide: see Q4-D).
  - FT-A4b and FT-A4c unchanged.

**Q4-C. No in-place updates while BROKEN (the record is frozen until the reclaim or the end).**
- *Change:* a same-identity re-plan during BROKEN is recorded ("supported/changed while broken") but not applied. It
  is applied at the reclaim close, or dropped if the break holds.
- *Amends:* it narrows INT §6.2's in-place update row to WAITING/ACTIVE ("live" read as authorising).
- *Structural or filter:* structural (a broken zone is not re-drawn while the break is being judged).
- *Effect on Bi:* none on publication. STP-Bi-fixed is still applied when the deferred update lands.
- *Interactions:*
  - It also freezes `zone_break_close` and the destinations during BROKEN.
  - The 5-minute destination check while BROKEN (`opportunities.py:172-179`) then uses the published destination.
- *Footprint:* `planner/opportunities.py replan` (skip, or queue for BROKEN); the event text; tests.
- *Validation:*
  - Same as Q4-B.
  - A destination moved during BROKEN is not applied.
  - The queued update is applied at the reclaim.
  - Restart while queued.

**Q4-D. Reclaim must close back inside both the edge at the break and the current edge.**
- *Change:* the stricter of Q4-A and Q4-B when the edge moved inward (a narrower zone after the update).
- *Amends:* as Q4-B (a clarification).
- *Structural or filter:* structural in reading, but it adds a second condition. Owner wording is needed to avoid it
  being read as a filter.
- *Effect on Bi:* none on publication.
- *Interactions:* as Q4-B.
- *Footprint:* as Q4-B.
- *Validation:* as Q4-B, plus the inward-move case.

**Most consistent with the approved design (reading only).**
- **Q4-B.** It reads §6.3's "the first hourly close back inside the far edge" together with SR D-24's definition of
  a reclaim as a return to *"the original side"* of the broken level. It changes no other rule, and has the smallest
  footprint.
- Q4-A is also a permissible reading, but it lets a re-plan's new level, set after the break, decide whether that
  break failed.

---

## Dependencies between the four questions

1. **Q1 and Q4: zone edges versus the observed extreme.**
   - In the Bi cases, the non-fixed "NY session low (so far)" is both the reference (Q1) and the level that moves the
     far edge during BROKEN (Q4, 1600-12 at 18:00:03).
   - STP-Bi-fixed freezes the structure break but not the edges or the zone break (`keeper.py` docstring). The two
     invalidations are therefore governed asymmetrically after publication.
   - Q1-C (clip) and Q1-D (tie the reference to the far edge) both make the structure break depend on edges. They
     need Q4's answer about which edge counts (at publication or at the break).
   - Settling Q4 first (a clarification) removes one moving part before Q1 is decided.
2. **Q1 and Q2: the same arrangement seen from two sides.**
   - Bi recommendations at the extreme are both the straddling zones (Q1) and the "turning locations" (Q2).
   - Q1-B would remove many of them from publication, which reduces the Q2 population. Q2-D would fix the reference
     to a confirmed hourly swing before authorising, which changes the Q1 geometry.
   - The owner may want to decide Q2 (what a Bi zone is for) before Q1 (how its invalidation sits).
3. **Q2 and Q4: re-entries on one recommendation.**
   - Q4 restorations and OD-Z1 visits together produced the 19:00 and 19:57 entries on 1600-12.
   - Any Q2 authorisation condition must say whether it is re-checked after a restoration.
4. **Q1 and Q3: the frozen plan.**
   - Q1-C moves the stop, and Q1-D moves the structure-break exit.
   - Both change the geometry from which Q3's break-even and steps are measured (`frozen_plan`, `trade_exits`).
   - Q3 is otherwise independent of the planner and can be decided separately.
5. **All four are subject to the same constraints:**
   - Bi keeps publishing beyond the last confirmed swing (STP-Bi);
   - P-STP-IND independence;
   - no option justified by historical replay or by performance;
   - each change behind its own switch, off if left out, as every STP change so far.
   Validation for any option is functional: reference-case records (`issued.jsonl`, `recommendations.jsonl`), the
   Bi acceptance criteria F-1..F-10, and INT T-08..T-13 / FT-A4b/c. It is not P&L.

**UNVERIFIED items in this note:**
- Whether SR D-24's "original side" wording was intended to govern OD-31.
- How many Bi recommendations Q2-D would leave executable.
- Whether any findings-§3 trade had an hourly close beyond its intermediate (Q3-C).
- Live broker behaviour at stops (findings §3).
