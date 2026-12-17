# STP Q1 and Q2: the Q1 functional design and the Q2 options with the projection capabilities (17 December 2026)

**Status:** design only, for the owner's decision. Nothing was built, configured, deployed or run, except a count read
from existing `issued.jsonl` records (§1.8). No replay or profitability argument is used.

**The owner's requests (17 Dec).**
- Q1: "Option D preferred in principle. Present the detailed functional design without artificially relocating
  structural invalidation levels."
- Q2: "Present the complete options and recommendations in the context of the new DeMark, TDST, Fibonacci and AB=CD
  capabilities. No activation of the dormant entry options yet."

**Not reopened.**
- Q3 is closed: it is addressed by R1 when R1 is on, and existing behaviour is kept when R1 is off.
- Q4-B is approved: the reclaim is tested against the edge frozen at the breakout.
- The projection design `082760d` (A–I), the R6 clarification, S1 option A, and production-only candle history.
- STP-Bi and STP-Bi-fixed.

**Code read.**
- Production `a81e9ce` in `/opt/autobot`. Line numbers below are from this commit unless marked "branch".
- The projection build in `/home/autobot/dev/stp-projection-20261216` ("branch"). It is staged, not committed, on
  `a81e9ce`.

**Terms.** These are as in `stp_four_design_questions_options_20261216.md`.
- **Reference (R):** the confirmed 4-hour swing, or under Bi the observed extreme.
- **Structure break (S):** R ∓ 3 pips, tested on a 4-hour close.
- **Far edge (F):** the zone's edge on the invalidation side.
- **Zone break (ZB):** F ∓ 3 pips, tested on an hourly close.
- **Band:** the part of a zone beyond S.
- Prices are in broker points (1 pip = 1 point).

---

## Summary

### Q1: the structure break never lies inside the entry zone, and no invalidation level is moved

- **What stays fixed.** The reference and the structure break are never changed. They are computed exactly as today,
  and STP-Bi-fixed still holds them after publication.
- **What changes instead.** The entry zone conforms to the structure break:
  - **D1, recommended:** a level beyond S cannot be a member of the plan's entry zone. The zone is re-formed from
    its remaining levels. Its class, far edge and zone break follow from those levels by the existing rules.
  - **D2, alternative:** the zone is published as built, with its class and zone break unchanged. Only the part
    before S authorises entries.
- **This departs from the original Q1-D text.**
  - Q1-D moved the reference out to the far edge. This design moves no level.
  - Q1-D changed no publication. Under D1 a zone may lose class, or stop qualifying, so a different zone or none is
    published.
  - Details are in §1.2.
- **One reading needs the owner's confirmation (decision Q1-1).**
  - Under D1 the hourly zone break is still "3 pips beyond the zone's far edge" (D-20). But the far edge is now the
    outermost level that lies before S.
  - In the band cases this puts the zone break, and so the broker stop, nearer than today. Example: 1 Dec
    1600-83, where the zone break moves from 13000.9 to 13010.9.
  - If the owner counts the zone break as a level that must stay as built, D2 is the design that moves nothing at
    all.
- **Supporting rules.**
  - The same membership rule applies to R5 projection zones.
  - An in-place update may not bring the band back (rule U).
  - The executor refuses any tick at or beyond the structure break, as a guard (rule E).
- **Switch:** `STP_ZONE_BEFORE_STRUCTURE_BREAK`, off if left out. Off is byte-identical to today.
- **Frequency, from records only.**
  - Bi replay weeks: 17 of 172 issued recommendations had a member level at or beyond S. Re-forming would leave 8
    with the same class, 5 with a lower class that still qualifies, and 4 with a Minor zone.
  - Production since November: 9 of 175, of which 8 keep their class.

### Q2: what the projection capabilities can and cannot say about "a turn is under way"

- **What the capabilities describe.**
  - **TDST:** a place where price swings widen, in both directions. It is the only family that passed V: 7 lines,
    M5 and M15.
  - **TD risk level:** where a count stops applying.
  - **1-hour Fibonacci extension:** a prospective lead on where a swing ends (13 swing ends).
  - **Equal leg (AB=CD):** computation only.
  - **Reversal extent q50/q90:** how far a correction goes, once there is one. It passed a frozen out-of-sample
    error test.
- **The only directional signal:** the perfected 9 + emerging-trend-against marker. Its three V lines did not pass.
  This states the evidence; it is not a rejection. Live DEMO is the judge.
- **Recommended now: Q2-B, record only.**
  - Every recommendation carries a turning-location / corrective-opportunity class and the projection evidence.
  - It also carries a flag for each gate saying whether that gate *would* have authorised the recommendation: Q2-C,
    Q2-C + R3-2, Q2-D and Q2-D + R3-3.
  - Trading is unchanged. R3-2 and R3-3 stay off.
  - DEMO can then judge each gate from records alone.
- **If a gate is later wanted:** prefer **Q2-D with R3-3** (structural turn confirmation, with the DeMark 9 as the
  earlier alternative) over Q2-C with R3-2. Q2-C reverses explicit owner decisions (OD-06, OD-16, STRAT D-2).
- **A defect for the build session before R3-3 could ever be activated.**
  - R3-3's record-only "9 at or inside the zone" test is one-sided (branch `planner/projection/stp.py:296-299`).
  - For a BUY, a risk level anywhere below the zone top counts, including one beyond the far edge.

### Decisions requested

| # | Decision | Recommendation |
|---|---|---|
| Q1-1 | Reading: the zone conforms to S. **D1:** levels beyond S leave the entry zone; class and zone break follow the remaining levels. **D2:** the zone, class and zone break stay as built; only the part before S authorises | **D1** |
| Q1-2 | Threshold for "beyond": the structure-break price S, or the reference R itself (stricter) | **S** |
| Q1-3 | Approve the build: rules P1–P5, U and E, the switch, records and tests (§1.3–§1.11). Build with Q4-B on top of the projection branch, because both touch `planner/assess.py` and `planner/opportunities.py` | Approve |
| Q2-1 | Approve Q2-B (record only) with the projection evidence and the would-authorise flags, behind `STP_TURNING_LOCATION_RECORD`, off if left out | Approve |
| Q2-2 | Confirm that R3-2 and R3-3 stay off. Have the build session pin R3-3's location test now (record-only; no activation) | Confirm |
| Q2-3 | Not now: if a gate is wanted after DEMO records exist, the preferred path is Q2-D + R3-3 | For later |

---

## Part 1. Q1: functional design

### 1.1 What the owner's wording rules out

**The arrangement today (`a81e9ce`).**
- The reference is chosen at `planner/assess.py:449-452`. The structure break is
  `struct_break = last_opp.price ∓ beyond`, at `:541`.
- A zone is UNLIKELY only when it lies wholly beyond R (`:294-295`). So a zone may straddle R and contain S.
- Zones are groups of map levels (`planner/zones.py:382-413`). The far edge is the outermost member level. Moving
  levels, such as "New York session low (so far)", join the nearest group (`:392-399`). The class comes from the
  members' families (`classify`, `:280-286`).
- The zone break is the far edge ∓ 3 pips (`assess.py:540`). The broker stop is the zone break plus STP's buffer
  (`strategies/stp_structural/strategy.py:137-151`).

**Original Q1-D** removed the band by taking the far edge as the reference. That moves S outwards, which the owner now
rules out. Q1-C (clipping the zone at the S price) is also ruled out: it invents an edge that is no level, and moves the
zone break to a price derived from S.

### 1.2 Where this design departs from the original Q1-D text

| Original Q1-D text | This design (D1) | Why |
|---|---|---|
| "the structure-break reference is taken as the zone's far edge" | The reference and S are never changed. The **entry zone is formed only from levels before S** | The owner: no relocation of structural invalidation levels |
| "The 4-hour level then coincides with the hourly zone-break price" | They coincide only when the outermost remaining level is the reference level itself (1 Dec 1600-83, 14 Dec 0200-158, 14 Dec 1200-10). Otherwise S lies either side of ZB, never inside the zone | Follows from the levels; nothing is forced |
| "Publication is unchanged" | Publication can change: a re-formed zone may drop a class, or fall below `min_entry_class`. D-16 then picks the next qualifying zone, or there is no recommendation | The zone's class must not count levels beyond the plan's own invalidation |
| "It refuses no entry" | Entries in the former band are no longer inside the zone. The executor also refuses any tick at or beyond S (rule E) | The band no longer exists. E is a guard for zones published before activation |
| "Amends STP-Bi's reference definition and SR D-20's reference" | Amends **neither**. It amends zone membership for entry candidates, a member-level reading of ARCH §9.3 / D-14 "lies beyond the … invalidation point" | Q1-D's own principle, *"the zone itself is the structure the plan defends"*, applied to the zone instead of to the reference |
| Keeper unchanged | Rule U: an in-place update cannot bring the band back | STP-Bi-fixed keeps S while moving levels can widen the zone (the 1600-12 18:00:03 update) |

D1 sits between the old Q1-B and Q1-C, but is neither:
- Unlike Q1-B, the zone is re-formed, not discarded. For example, 9 Dec 1200-34 stays Major.
- Unlike Q1-C, every edge is a real level, and the zone break comes from that level by the unchanged D-20 rule.

### 1.3 The rules (switch on)

All of these apply to one-direction plans (STP_BIDIRECTIONAL) and to the 4-hour-direction plan alike.

**P1. Membership.**
- For the plan's direction, compute S first (the existing formula, using the reference from `:449-452`).
- A member level lies **beyond S** when:
  - BUY: its price is at or below S;
  - SELL: its price is at or above S.
- A level exactly at S counts as beyond: an entry there would sit on the invalidation level.
- Levels beyond S are removed from each candidate entry zone. This covers structural zones from `zones()` and, with
  R5 on, projection zones (see P1-R5).

**P2. Re-formed zone.**
- The remaining members form the zone. Its edges are their lowest and highest prices.
- These follow from the remaining members by the existing functions, unchanged:
  - the families and the daily-or-weekly flag;
  - the class (`classify`, `zones.py:280`);
  - the reference entry (`reference_level`, `zones.py:289`, D-17);
  - the tests (`count_tests`, `zones.py:356`, from the remaining fixed levels' origins).
- No price is invented, and no number is new.
- The removed levels are not offered as a separate candidate. They lie beyond S, so wholly beyond R, and would be
  UNLIKELY by D-14 anyway. They are recorded on the candidate (§1.5).

**P1-R5. Projection zones.**
- The same removal applies to a projection zone's sources (branch `planner/projection/stp.py:96-128`).
- The re-formed candidate is classed by the F7 rule (`classify_projection`, branch `credibility.py:177-184`): families
  plus a T1 source for Major. It is not classed by `classify()`.
- A candidate left Minor is a marking only, as R5 already provides.
- Projection marks on structural zones (`projected_turn`, `mark_confluence`) are made after re-forming. So a
  candidate beyond S never decorates a zone.

**P3. Zone choice.**
- `choose_zone` (`assess.py:281-316`) runs unchanged on the re-formed candidates. That covers D-14 reachability
  against R, D-16 (strongest class, then nearer) and the R5 single shared ranking (owner decision F).
- Destinations are taken from the **unaltered** zone list, as today (`assess.py:503-507`). Re-forming removes only
  far-side levels, so the near edge, the intermediate, the primary and the extended are unchanged for the same
  chosen zone.

**P4. Publication status.**
- No new status.
- A zone that no longer qualifies appears in `candidates` with its reason in words: "levels beyond the structure break
  {S} removed ({names}); the rest is {class}, below the minimum class".
- If no zone qualifies, the existing "no defensible entry zone" result applies, with the same words added.

**P5. Minimum width (OD-Z3, `STP_MINIMUM_ZONE_WIDTH`).**
- With both switches on, widening may not reach S. S is added to the conflicts list (`assess.py:592-596`). The zone is
  then "kept as built and recorded", as OD-Z3 already does for the zone break.
- OD-Z3 is **off** in production (`.env`). Re-formed zones are narrower; for example, 1600-12 becomes 1.5 pips wide.
  The executability limit is recorded in OD-Z3's own report §3. This design does not propose turning OD-Z3 on.

**U. In-place updates (keeper).**
- After a same-identity re-plan, `keep_published_structure_break` (`planner/keeper.py:112-143`, called at `:295`) may
  keep the published S while the re-plan used a further S'.
- If the updated entry zone would then contain the kept S, the **zone part of the update is not applied**:
  - `entry_zone`, `reference_entry`, `far_edge`, `zone_break_close` and its condition text stay as published;
  - the re-plan's zone is recorded in `observations.zone_replan` with the reason;
  - destinations, condition and the other fields update as today.
- Fixed levels never move, and a same identity means the same fixed levels. So only a moving level that has drifted
  beyond the kept S can trigger U.
- This mirrors STP-Bi-fixed's own "keep the published value, record the re-plan's" pattern. The executor's authorised
  version does not change because of the zone.

**E. Executor guard (FC-07 extended).**
- The executor refuses a tick at or beyond the recommendation's structure break, in the same form as the zone-break
  refusal at `trading/stp_zone_entry.py:509-511`:
  - BUY: price ≤ S;
  - SELL: price ≥ S.
- It is a temporary refusal, and the visit is not used.
- With P1 and U, no in-zone tick can trigger it. It exists for recommendations published before activation (they
  still carry a band) and as an invariant. It is recorded as "at or beyond the structure break {S} (FC-07, Q1-D)".

### 1.4 Switch

- `STP_ZONE_BEFORE_STRUCTURE_BREAK`. It goes in `config/switches.py`, `.env.example`, `docs/SETTINGS.md` and a matrix
  row. It is off if left out.
- Off: plans, recommendations, executor decisions and trades are byte-identical to `a81e9ce` (and to the projection
  branch with its switches as set).
- It needs no other switch. With Bi off it still applies to the confirmed-swing cases (§1.7, cases 6–7).

### 1.5 Record fields

**On the plan, and so on the recommendation, `issued.jsonl` and `recommendations.jsonl`:**
`observations.zone_order`, with these fields:
- `structure_break`: S;
- `reference_basis`: confirmed swing or observed extreme;
- `as_built`: `{low, high, class, families}`;
- `removed`: `[{name, price, family, fixed}]`;
- `published`: `{low, high, class, families}`, or null;
- `outcome`: "unchanged", "re-formed", or "no longer qualifies";
- `zone_break_as_built`;
- `zone_break`;
- `order`: one of
  - "zone break before structure break";
  - "coincide";
  - "structure break before zone break".

**On each entry in `candidates`:** `beyond_structure_break` (the removed levels) and `as_built` edges and class.

**On an update:** `observations.zone_replan`, `{zone, kept_structure_break, why}` (rule U).

**On executor decisions:** the refusal text in rule E.

**On the trade:** `frozen_plan` (`strategy.py:137`) copies `zone_order.order`, `as_built` and `removed`. Each trade
record then shows what the switch changed (the counterfactual), as the projection block does.

### 1.6 Interactions

| With | Effect |
|---|---|
| **STP-Bi / STP-Bi-fixed** | Unchanged. S comes from the same reference and stays fixed after publication. Rule U keeps the zone consistent with the kept S |
| **D-4 B (stop) / D-20** | Unchanged as rules: the stop is ZB plus the buffer; the hourly test is ZB; the 4-hour test is S. Under D1, ZB follows the re-formed far edge |
| **R2-b, C1** (branch `stp.py:242-283`) | C1 needs an active TDST strictly between ZB and S. After re-forming, the order is one of three. **ZB before S** (far edge more than 3 pips before S): the span exists, so R2-b can apply as built. **Coincide**, or **S before ZB**: there is no span, so C1 refuses and records the reason. In every band case of §1.7, S is at or before ZB, so R2-b does not apply to them. Today, with the band, S already lies before ZB in those cases, so availability does not change. Suggested record addition: `r2.c1_span_pips` (the ZB→S distance; 0 or negative = no span), so the refusal reads plainly |
| **R5** (projection zones) | P1-R5 above. D-14 still makes any projection zone wholly beyond R UNLIKELY, so R5 cannot place an entry zone beyond the current observed extreme (unchanged by Q1) |
| **R6** (destinations) | No effect. Destinations lie on the other side of the entry zone. The near edge is unchanged by re-forming (`stp.py:190` reads `entry.low/high` on the destination side only) |
| **R1** (closes Q3) | No rule change. PI is measured from the fill. A nearer ZB under D1 only shortens the stop distance |
| **Q4-B** (approved) | The edge frozen at the break is the published far edge (re-formed under D1; as built under D2). Rule U may keep the zone during BROKEN; Q4-B tests the frozen edge regardless. No conflict. Both touch `planner/opportunities.py`, so build and test them together |
| **Identity (FC-05) and D-8 keys** | Identity is computed on the published, re-formed zone. With the switch on, a re-formed zone has a different identity from the switch-off zone. This is expected, and recorded through `as_built` |
| **Q2** | After D1, an observed-extreme zone contains only levels before S, at or within 3 pips of the extreme. These are exactly Q2's "turning locations" (§2.6) |

### 1.7 Worked examples (the Q1 cases, from the records)

**Sources.** Bi weeks: `~/research/stp_observed_extreme_20261215/replay/wk/on/*/data/planner/GBPUSD/issued.jsonl`.
Production: `/opt/autobot/data/planner/GBPUSD/issued.jsonl`. "D/W" means a daily or weekly level.

| # | Case | As built today | S | Removed (beyond S) | Re-formed zone (D1) | ZB today → D1 | Result |
|---|---|---|---|---|---|---|---|
| 1 | 14 Dec **1600-12** BUY, observed low 12854 | 12850–12854 Major: round 12850, weekly S1 12852.5 (D/W), NY low so far 12854 | 12851 | round 12850 | **12852.5–12854 Moderate** (pivot, session) | 12847 → 12849.5 | Published as Moderate. Every other BUY candidate was UNLIKELY or Minor. Order: zone, S 12851, ZB 12849.5. The fills at 12851.2–12851.6 lie outside the zone, so no entry is possible there. R2-b: no span |
| 2 | 19 Nov **1700-55** BUY, observed low 13104.4 | 13100–13104.4 Moderate: round 13100, NY low so far 13104.4 | 13101.4 | round 13100 | NY low so far alone: **Minor** | – | **No recommendation**: every other candidate was UNLIKELY. The reason is given in words |
| 3 | 10 Dec **1900-55** BUY, observed low 12925 | 12917.3–12925 Major: previous week low, daily, 4-hour and hourly swing lows all at 12917.3, plus NY low so far 12925 | 12922 | the 12917.3 cluster | NY low so far alone: **Minor** | – | **No recommendation now.** The 12917.3 Major support stays in the map. Once price trades within 3 pips of it, its levels lie before the new S and it qualifies |
| 4 | 9 Dec **1200-34** SELL, observed high 13036.1 | 13035.6–13044.4 Major (6 levels) | 13039.1 | daily R2 13044.2, hourly swing low 13044.4 | **13035.6–13037.3 Major** (structure, session, higher-timeframe structure; D/W) | 13047.4 → 13040.3 | Published, still Major, narrower. Order: zone, S, ZB |
| 5 | 14 Dec **1200-10** BUY, observed low 12869.1 | 12861.2–12869.9 Moderate | 12866.1 | historical daily swing low 12861.2 | **12869.1–12869.9 Moderate** | 12858.2 → **12866.1 = S** | Coincide |
| 6 | 1 Dec **1600-83** BUY, production, confirmed swing 13013.9 (no Bi) | 13003.9–13014.2 Major (12 levels) | 13010.9 | daily S1 13003.9; 13009.7; the 13010.1 cluster; NY low so far 13010.2 | **13013.9–13014.2 Major** (session, structure, higher-timeframe structure; D/W) | 13000.9 → **13010.9 = S** | Coincide. The broker stop is 10 pips nearer than today: this is the reading in **Q1-1** |
| 7 | 14 Dec **0200-158** BUY, production, confirmed swing 12897.3 | 12891.3–12900 Major | 12894.3 | daily S3 12891.3 | **12897.3–12900 Major** | 12888.3 → **12894.3 = S** | Coincide |
| 8 | **Unchanged cases** | 14 Dec 2100-13 (12839.6–12850; R = the bottom 12839.6; S = ZB = 12836.6: the 15 Dec 06:00/06:12 entries); 15 Dec 0800-15 (12813.6–12817.6; S = ZB = 12810.6); 19 Nov 1500-53 and 1600-54 (zones above R); 9 Dec 1100-33 (daily R1 13030.0 is 0.2 pips beyond the observed high 13029.8 but before S 13032.8, so it is kept) | – | none | as built | unchanged | Identical to switch-off |

**Case 1 after publication** (a fixture for the build, not a P&L claim).
- At 18:00:03 the re-plan's zone was 12841.8–12852.5: the new NY low so far joined the round number 12850 and the
  weekly S1.
- Under D1 the published zone's fixed identity is {weekly S1}. The re-plan's is {round 12850, weekly S1}. This is a
  different identity, so the 18:00 plan is a **new** recommendation with its own S of 12838.8. It is not an in-place
  update.
- The published 1600-12 meanwhile is judged on its own zone break (12849.5), and on S 12851 at the 20:00 4-hour close.
- The fixture asserts each of these records in order.

### 1.8 How often it applies (records count only)

The count reads issued lines, one per recommendation: members at or beyond S, re-formed by P1–P2. It does not count
later re-plans or any zone choice beyond the issued candidates list.

| Records | Issued | With a member at or beyond S | Class unchanged | Lower class, still qualifies | Becomes Minor |
|---|---|---|---|---|---|
| Bi replay, 3 weeks, Bi on | 172 | 17 | 8 | 5 | 4 |
| The same weeks, Bi off | 106 | 7 | 5 | 2 | 0 |
| Production, all issued to 17 Dec | 175 | 9 | 8 | 1 | 0 |

**Notes.**
- The four that become Minor are 19 Nov 1700-55, 19 Nov 1900-57, 10 Dec 1900-55 and 10 Dec 2000-57.
- In the two checked against their candidate lists (cases 2 and 3), no other zone qualified.
- The count was made with a scratch script that is not kept. The build's test 2 (§1.11) recomputes it from the same records.

### 1.9 Alternatives considered

| Alternative | What it does | Why not recommended |
|---|---|---|
| **D2: authorise only the part before S** | The zone is published as built: class, members and ZB unchanged. The authorised entry area runs from the near edge to the outermost member before S. The executor refuses ticks beyond that point. With no member before S, the zone authorises nothing and is not published | It moves nothing at all, which is its strength if the owner reads ZB as fixed (Q1-1). But the class still counts levels beyond the plan's own invalidation (1600-12 stays "Major" because of 12850). The hourly invalidation stays beyond the 4-hour one. The dashboard shows a zone containing S |
| **Threshold at R** (nested order: zone, ZB, S) | Removes levels beyond R, not beyond S. Then ZB is always at or before S, so the C1 span always exists | Stricter than the principle needs. 9 Dec 1100-33 would lose daily R1, 0.2 pips beyond the observed high, and fall to Moderate. 1200-34 would fall to Moderate |
| **Executor only** (old Q1-E) | Rule E alone | It leaves the published zone containing S and the class built on beyond-S levels. Kept here only as the guard |
| **Original Q1-D / Q1-C** | Move S / clip at S | Ruled out by the owner's wording |

### 1.10 Code footprint (D1)

- `planner/assess.py`:
  - compute S right after the reference (`:449-452`; today at `:541`);
  - a new function applying P1–P2 to the candidates before `choose_zone` (`:485`; branch: on `pool`, `:500-504`);
  - P4 reason text (`:486-491`, and the candidate notes);
  - P5 conflict (`:592-596`).
- Branch `planner/projection/stp.py`: P1-R5 in `projection_zones` (`:96-128`); `mark_confluence` (`:79-88`) runs after
  re-forming. Optional: `r2.c1_span_pips` (`:264-271`).
- `planner/keeper.py`: rule U in `_update_from` (`:269-299`), after `:295`.
- `trading/stp_zone_entry.py`: rule E beside `:509-511`.
- `strategies/stp_structural/strategy.py`: `frozen_plan` copies (`:137-151`).
- Switch, settings documentation, matrix row, dashboard text (removed levels shown on the zone card).

### 1.11 Functional tests

1. **Switch-off identity.** Byte-identical plans, recommendations, executor decisions and trades against `a81e9ce`,
   using the Stage 1 state-level parity method. Also identical against the projection branch with all its switches
   off.
2. **Cases 1–7 of §1.7 as fixtures.** Assert the removed levels, re-formed edges, class, ZB, S unchanged, `order`, and
   the published, or "no recommendation", result with its words.
3. **Case 8.** Each is identical to switch-off.
4. **Boundary cases.**
   - A level exactly at S is removed.
   - A level 0.1 pips before S is kept.
   - SELL mirrors of each.
5. **OD-Z3 on.** Widening that would reach S is not applied, and is recorded.
6. **Rule U.**
   - A same-identity update where a moving level drifts beyond the kept S: the zone is kept, `zone_replan` is recorded,
     and the authorised version is unchanged.
   - An update with no such drift: applied as today.
7. **Rule E.**
   - A tick at S, and one beyond it: refused, temporarily, with the visit not used.
   - A tick 0.1 pips inside the near side: entered.
   - A recommendation published before activation and carrying a band: its band ticks are refused.
8. **R5.**
   - A projection zone straddling S is re-formed by F7, and one dropping to Minor is a marking only.
   - A projection candidate beyond S does not mark a structural zone.
9. **R2-b.**
   - Case 1 with a TDST present: C1 refuses with `c1_span_pips` ≤ 0.
   - A zone wholly before S with a span: R2-b applies as built.
10. **Q4-B together with U.** The case 1 sequence: a BROKEN reclaim is tested against the frozen published far edge.
11. **R6.** Destinations of a re-formed zone are identical to switch-off.
12. **Restart.** `zone_order` and `zone_replan` survive in `current.json`.
13. **Settings, switch, documentation, matrix and boundary tests.**

### 1.12 What D1 amends (switch on only)

**It amends:**
- the zone-construction rule for **entry candidates**: levels beyond the plan's structure break are not members. This
  is a member-level reading of ARCH §9.3 / SR D-14 "lies beyond the dominant structure's invalidation point";
- FC-07's scope (rule E);
- OD-Z3's conflict list (P5).

**It does not amend:**
- STP-Bi or STP-Bi-fixed;
- SR D-20's reference;
- STRAT D-4 B;
- D-16 (applied unchanged);
- the zone map, `classify()` or the level families (the 60788ec §3 exclusion is kept).

---

## Part 2. Q2: options in the light of the projection capabilities

### 2.1 The question (unchanged)

- Every reachable zone is actionable at the first eligible tick (OD-06, OD-16, the 14 Dec direct-entry intent).
- Should a zone where price **might** turn be told apart from one where a corrective move is **under way**? A typical
  case is a Bi support at a still-falling observed low. Q2 asks this, and what evidence would tell them apart.
- **The owner's limit:** no activation of the dormant entry options yet. These are R3-2 and R3-3, and the gates they
  would feed.

### 2.2 What the projection build now provides, and the evidence for each

| Capability | Where (branch) | What it can say for Q2 | Evidence basis (stated, not used to reject) | Status |
|---|---|---|---|---|
| TD setup 9 / countdown 13 | `planner/projection/td.py` | A count has run its course on M5–H1. 13s are recorded only (A3); H4 13s are excluded (not reproducible) | Unconditionally nothing. 21,239 events agree with the reference implementation, so the computation is correct | Built |
| **DeMark marker**: perfected 9 + analyser emerging trend against the prior move | `credibility.py:98-134` | The only **directional** "turn starting" signal among the capabilities | Development period only. The three V lines of this cell (S2-5 M15 buy, S2-9 M30 buy, S2-11 M5 sell) did **not** pass V | Built: R3-1 (location, T3) approved; R3-2/R3-3 off, record-only |
| TDST, M15/H1 | `td.py`, `credibility.py:155-162` | A level where swings widen **in both directions**. Not a direction | **7 of 70 V lines pass, all TDST** (M5/M15 tests and holds: S2-23, 25, 28, 29, 31, 32, 33). H1 has too few events. Verification of the V scoring script is under way; the holdout runs only after it passes | Built: R2-b, F7 T2 |
| TD risk level | `credibility.py:163-169` | Where a count stops applying: the turn thesis's own invalidation | Definitional (15 Dec cases) | Built: R3-4, F7 T2 |
| 1-hour Fibonacci extension (S1, corrected per option A) | `swings.py`, `engine.py` | Where the current 1-hour swing may end: a **location** | Prospective live lead: median 5.8 pips on 13 swing ends; 57 of 72 forecasts beat "ends here". The H1 Fibonacci line S5-10 did not pass V | Built: F7 T1, R1, R5, R6 |
| Equal leg / AB=CD | same anchor as F1.000 | A location (it is the same family as F1.000, never counted twice) | Computation only; 5 live swing ends. S5-1 and S5-2 did not pass V | Built: F7 T3 |
| Reversal extent q50/q90 | `extent.py` | **How far** a correction goes once it exists. It says nothing on whether one has started | A frozen out-of-sample error test beat fixed retracements (0.614 vs 0.708–0.768 ATR) | Built: R6 (q90 precedence, corrective plans) |
| F7 credibility tiers | `credibility.py:177-201` | Confluence class on STP's scale (Major/Moderate/Minor) | Uses the approved family numbers. Numeric weighting is flagged RESEARCH-NEEDED and not proposed | Built: R5, R6 |
| R3-2 (`STP_DEMARK_CORRECTIVE_AUTHORISATION`) | `stp.py:292-293` | Records `{counter_h4, demark_marker}` | – | Built, **off**, record-only |
| R3-3 (`STP_DEMARK_TURN_CONFIRMATION`) | `stp.py:294-300` | Records `{demark_9_at_or_inside_zone}` | – | Built, **off**, record-only. Location test one-sided (§2.5) |

**Plain reading.**
- Three capabilities give **location**: Fibonacci, equal leg and TDST.
- Two give **invalidation**: the TD risk level, and TDST under R2-b.
- One gives **size**: the reversal extent.
- Only the DeMark marker speaks to a turn **under way**, and it has the thinnest evidence.
- Live DEMO is the judge, so none of this rejects any capability. It does decide what each Q2 option would rest on.

### 2.3 The options restated

Every gate option (C to G) keeps publication as it is. It changes only whether a published recommendation authorises.

**Q2-A. Keep as approved.**
- **Trading:** every reachable zone authorises at the first eligible tick.
- **With the projection build:** DeMark is already actionable through **location** (R3-1 in F7, approved D). Projection
  zones (R5) are actionable like any zone.
- **Evidence:** not applicable.
- **R5 effect:** projection zones trade as structural zones do.
- **Amends:** nothing.

**Q2-B. Record the distinction (D-24 A precedent), with no effect on trading.**
- **Trading:** unchanged.
- **Records:** each recommendation carries `actionability`:
  - **"turning location":** counter-H4 with a condition not in {EXHAUSTION, CORRECTION_LIKELY, CORRECTION_ACTIVE}, or
    a reference that is an observed extreme;
  - **"corrective opportunity":** otherwise.
- **New with the build:** the class is recorded together with the evidence (§2.4), and a flag for each gate saying
  whether it **would** have authorised.
- **Evidence:** none needed; this is information only.
- **R5 effect:** projection-zone recommendations get the same fields.
- **Amends:** nothing.

**Q2-C. Restore ARCH §9.3's evidence clause for counter-H4 plans; R3-2 widens it.**
- **Trading:** a counter-H4 plan authorises only when STP's 4-hour condition is EXHAUSTION, CORRECTION_LIKELY or
  CORRECTION_ACTIVE. **With R3-2:** the condition qualifies **or** the DeMark marker is present.
- **Evidence:** the condition classes are STP's own descriptions. STP's predictive accuracy study (14 Dec) found no
  directional edge. The marker's V lines did not pass.
- **R5 effect:**
  - Counter-H4 projection-zone plans are published but non-actionable until there is evidence.
  - Under R3-1 the marker's risk level can also help **form** the projection zone. The same event then counts twice,
    as location and as authorisation. The owner should accept that, or exclude it.
- **Amends:** it **reverses explicit owner decisions**: the D-10 → "no gate" amendment (OD-06, OD-16) for
  authorisation, and STRAT D-2 "no extra filter".

**Q2-D. Structural turn confirmation for observed-extreme recommendations; R3-3 adds the earlier alternative.**
- **Trading:** while the reference is an observed extreme (Bi), the recommendation authorises only after a confirmed
  hourly swing low (BUY; high for SELL) at or inside the zone. This uses the approved swing rule: 3 candles each side,
  20 pips within 6. **With R3-3:** a perfected M15 or M30 9 of the marker cell at the zone also counts, and the earlier
  of the two authorises.
- **Evidence:** the swing rule is approved structure, not a prediction, and is consistent with P6-D3 for C1/C2. The 9
  alternative rests on the marker cell (failed V).
- **The practical point:** a confirmed hourly swing takes 3 hours or more, and may come after price has left the zone.
  R3-3 exists to shorten this.
- **R5 effect:** it applies by the recommendation's reference basis, whatever the zone's source. A projection zone at an
  observed extreme waits like a structural one.
- **Amends:** the 14 Dec direct-entry intent for this case, and STP-Bi in that publication does not authorise at once.

**Q2-E. Mirror OD-Z4 at the opposite 5-minute band.**
- **Trading:** a BUY at the lower band (mirror for SELL) is temporarily refused unless STP's exhaustion recipe reads
  the fall as exhausted.
- **Evidence:** OD-Z4's recipe is Bollinger-based. It is **not** among the techniques listed in the amended P6-D3, and
  the OD-Z4 report calls it *"the owner's assessment … not a finding"*. The projection build adds nothing to it.
- **R5 effect:** it applies to any zone source.
- **Amends:** OD-Z4's scope and the direct-entry intent. It needs owner wording, or it is a filter.

**Q2-F (new). Projection confluence as turning evidence.**
- **Trading:** a "turning location" (as defined in Q2-B) authorises only when an F7 candidate of Moderate or above
  marks the zone (`projected_turn`, `stp.py:106-111`).
- **Evidence:** the T1 locations (Fibonacci; reversal extent q50 for corrective plans) and TDST. None of them is
  directional.
- **R5 effect:** a projection zone is projection-sourced by definition. So it would always satisfy its own gate, which
  is circular, and F would favour R5 zones over structural ones at turning locations. That conflicts with decision F
  (one shared ranking, no source preference).
- **Amends:** OD-06/OD-16 for authorisation, as C does.

**Q2-G (new). Reversal-extent reach as actionability, for corrective plans.**
- **Trading:** a corrective plan authorises only when its primary destination lies inside the q90 range.
- **Evidence:** the model's OOS error test, which measures size, not start.
- **R5 effect:** none of its own.
- **Amends:** OD-06/OD-16. It also sits against the spirit of the owner's R6 clarification ("more distant destinations
  remain published … rather than being discarded"). With R6 on, corrective primaries already prefer q90, so G would
  bite only when no Major lies within q90.

### 2.4 The Q2-B record (if approved)

**Switch:** `STP_TURNING_LOCATION_RECORD`, off if left out.

**Field:** `observations.actionability` on the plan and recommendation. It is updated in place on each re-plan,
`observations` already is (`keeper.py:291-294`), and it is copied into `frozen_plan` for trades. It holds:

- `class`: "turning location" or "corrective opportunity", with `why`: the relation to H4, the condition, and the
  reference basis.
- `evidence`:
  - `condition_corrective`: bool;
  - `demark_marker`: `{timeframe, completed_utc, risk, risk_intact}` or null;
  - `hourly_turn_confirmed`: `{price, known_utc}` or null. This is the last confirmed hourly swing on the plan's side,
    at or inside the zone, after the reference's candle. It is computed from `h1_found`, as `assess.py` already has
    them;
  - `demark_9_in_zone`: the two-sided test of §2.5;
  - `tdst_in_zone`: `[{timeframe, price, active}]`;
  - `projected_turn`: the F7 class of a marking candidate, or null;
  - `primary_within_q90`: for corrective plans, a bool or null.
- `would_authorise`: `{Q2-C, Q2-C+R3-2, Q2-D, Q2-D+R3-3, Q2-F, Q2-G}`, each a bool.

**When the DeMark fields fill.**
- The marker is computed today only when a DeMark switch is on (`stp.py:63-66`). Q2-B adds its own switch to that
  condition. It is record-only, and turns on no R3 switch.
- With every projection switch off, the engine does not run (`assess.py` branch, `any_on`). The DeMark and TDST fields
  are then recorded as "not computed", and the structural fields still fill.

**What this gives DEMO.** Each weekly review can compare each gate with what actually happened, from the records
alone, with no replay. This is the same counterfactual approach as the projection block's `uses.*.counterfactual`.

### 2.5 What activating R3-2 or R3-3 would later require

Both are built **off** and record only. Turning a switch on today changes no trading, because no gate consumes
them. Activation means building and approving the gate they feed.

**R3-2 (`STP_DEMARK_CORRECTIVE_AUTHORISATION`) needs:**
1. The owner's approval of **Q2-C** in words. It reverses OD-06/OD-16 for authorisation, and STRAT D-2.
2. The gate itself, which is not built:
   - an `actionable` flag in the plan, carried on in-place update;
   - executor eligibility (`trading/stp_zone_entry.py`);
   - the dashboard.
3. A stated rule for **when** the marker counts. It is computed at the hourly plan, with recency of 9 candles of its
   timeframe: 45 minutes on M5, 2 h 15 on M15, 4 h 30 on M30. Is it checked at the tick, or held until the next re-plan?
4. A stated answer to whether R3-1 and R3-2 may use the same marker, as location and as authorisation (§2.3 C).
5. Re-checking after a Q4-B restoration.
6. Functional tests:
   - counter-H4 + CONTINUATION, no marker: published, refused, with the reason;
   - with the marker: enters;
   - marker expiry;
   - switch-off identity.
7. Deployment and activation approval, as for any switch.

**R3-3 (`STP_DEMARK_TURN_CONFIRMATION`) needs:**
1. The owner's approval of **Q2-D**. It partly reverses the 14 Dec direct-entry intent, and Bi publications would not
   authorise at once.
2. The Q2-D gate, which is not built:
   - hourly swing confirmation at or inside the zone, re-evaluated hourly (`planner/opportunities.py`);
   - executor eligibility;
   - the dashboard.
3. **The location test pinned and corrected.**
   - Today `stp.py:296-299` reads "9 at or inside the zone" as `risk ≤ zone top` (BUY) / `risk ≥ zone bottom` (SELL).
     That is one-sided: a risk level beyond the far edge, or beyond the zone break, also counts.
   - 082760d says *"completed at or inside the zone"*.
   - Proposed: the 9's completion-bar extreme lies inside the zone, and its risk level is not beyond the zone break.
   - This should be fixed now, while it is record-only. It is a functional correction, not an activation.
4. A stated timeframe set. R3-3 uses M15 and M30 (`stp.py:297`), while the marker set is M5, M15 and M30
   (`[stp_projection] demark_timeframes`). Confirm that M5 is excluded for R3-3, as 082760d says.
5. Functional tests:
   - the 19 Nov 1600-54 / 1700-55 and 14 Dec 1600-12 sequences: published, not eligible until the swing or the 9;
   - confirmed-swing references unchanged;
   - switch-off identity.
6. Deployment and activation approval.

### 2.6 Recommendation and reasons

1. **Approve Q2-B now (Q2-1).**
   - It amends nothing and changes no trading.
   - It meets "no activation".
   - It turns each candidate gate into a recorded counterfactual, which is how the owner has asked DEMO to judge.
   - It uses fields the build already computes.
2. **Keep A's trading behaviour, with R3-2 and R3-3 off (Q2-2).** DeMark already contributes to actionable
   recommendations through R3-1 (location), as the owner required in step 0 item 7.
3. **If a gate is later wanted (Q2-3), prefer Q2-D with R3-3.**
   - It aims at exactly the Bi observed-extreme population.
   - It uses the same swing machinery that defines the reference.
   - It reverses no explicit owner decision beyond the direct-entry intent for this case.
   - R3-3 answers its main practical weakness, the 3-hour confirmation delay.
   - Q2-C reverses OD-06, OD-16 and D-2.
   - Q2-E rests on a recipe outside the amended P6-D3.
   - Q2-F is circular for R5 zones and conflicts with decision F.
   - Q2-G conflicts with the spirit of the R6 clarification.
4. **With Q1-D1.** The Bi zones at an observed extreme become zones of levels price has actually reached, within
   3 pips. They are Q2's "turning location" class by definition, so the Q2-B records will show this population
   cleanly.

---

## Sources

**Owner and design documents** (`/home/autobot/dev/reports-master-roadmap`):
- `stp_four_design_questions_options_20261216.md` (Q1–Q4 options);
- `stp_projection_functional_design_step1_20261216.md` (082760d);
- `stp_projection_techniques_earliest_route_20261216.md` §8–§9;
- `market_intelligence_decision_register.md` (rows of 16–17 Dec);
- `projection_techniques_v_results_20261216.md` (V: 7 of 70, all TDST);
- `stp_three_findings_design_or_defect_20261216.md` (`findings_three.md`).

**Code, production `a81e9ce`:**
- `planner/assess.py`: 281-316, 294-295, 343-363, 449-452, 480-491, 503-507, 540-563, 575-608;
- `planner/zones.py`: 243-271, 280-291, 356-365, 382-413;
- `planner/keeper.py`: 101-105, 112-143, 269-299;
- `planner/opportunities.py`: 181-238, 249-260, 293-345;
- `trading/stp_zone_entry.py`: 492-511;
- `strategies/stp_structural/strategy.py`: 119-151, 236-255.

**Code, branch `stp-projection-20261216`:**
- `planner/assess.py`: 493-504, 616-626;
- `planner/projection/stp.py`: 59-72, 79-128, 173-218, 242-301;
- `planner/projection/credibility.py`: 98-201;
- `config/settings.toml` `[stp_projection]`.

**Records:**
- `~/research/stp_observed_extreme_20261215/replay/wk/{on,off}/*/data/planner/GBPUSD/issued.jsonl`;
- `/opt/autobot/data/planner/GBPUSD/issued.jsonl`.
