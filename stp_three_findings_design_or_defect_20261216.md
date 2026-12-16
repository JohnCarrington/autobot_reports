# STP: three specific findings, design behaviour or defect (16 December 2026)

Read-only. Code read: Bi branch worktree `/home/autobot/dev/stp-observed-extreme` (`3480bdb`, on production `5b5019e`).
Evidence: replay outputs `~/research/stp_observed_extreme_20261215/replay/out/{off,on}_<week>.json`, sandbox records
`replay/wk/on/<week>/data/` (planner `issued.jsonl`, `recommendations.jsonl`; `trade_manager/GBPUSD/decisions.jsonl`),
recorded candles `/opt/autobot/data/candles/GBPUSD` (bid = sell side, ask = buy side). Nothing was changed, no test or
long job was run. Prices are in broker points (1 pip = 1 point).

Approved texts quoted from: `~/research/structural_trade_planner_v1/ARCHITECTURE_AND_DESIGN.md` (ARCH) and
`DECISION_REGISTER.md` (D-xx, 17 Nov); the integration design rev 3.2 (`docs/design/STP_STRATEGY_INTEGRATION_20261124.md`
at `dbcffef`, OD-xx); `reports-master-roadmap/stp_strategy_design_20261207.md` (strategy D-1..D-12, §12 Bi amendment);
`stp_structural_exit_corrections_design_20261209.md` (C1-C3); `stp_zone_entry_implementation_20261214.md` (OD-Z1);
`market_intelligence_decision_register.md` (STP-Bi, STP-Bi-fixed).

| Finding | Verdict |
|---|---|
| 1. Invalidation 0.2-0.6 pips from the entry | **(A) intended design behaviour** (the approved-design limitation already recorded in verification §1); STP-Bi-fixed implemented correctly |
| 2. Successive BUYs while the fall continued | **(A) intended design behaviour**; Bi does not touch direction. Side observation (C) on the failed-breakout reclaim edge |
| 3. Trades at the first destination gave back all profit | **(A) intended design behaviour**; code matches D-5/D-6 and C2 exactly; not a harness artefact |

No implementation defect (B) was found in any of the three.

---

## 1. Invalidation levels 0.2-0.6 pips from the entry

### Mechanism

1. **The reference is the observed extreme, which includes price itself.** `planner/assess.py:343-363`
   (`structural_reference`): while price is below the last confirmed 4-hour swing low (BUY), the reference is the lowest
   low of the 4-hour candles since the swing, the hourly candles after them, **and the current price** (line 359).
   When price is at a fresh low, the reference is that low.
2. **The structure break is the reference minus 3 pips.** `assess.py:541`:
   `struct_break = last_opp.price - beyond` (`[planner] break_beyond_pips = 3`).
3. **A zone may contain the reference.** `assess.py:294-295`: a BUY zone is UNLIKELY only if its **top** is below the
   reference (`z.high < last_opp.price`). A zone that straddles it stays NEAR/PLAUSIBLE.
4. **The zone is often built around the same extreme.** The level map contains "New York session low (so far)", which
   is that same low. Example STP-GBPUSD-20261214-1600-12 (`issued.jsonl`): zone 12850-12854 = round number 12850,
   weekly S1 12852.5, **NY session low (so far) 12854**; reference "observed extreme" 12854; structure break
   **12851, inside the zone**; zone break 12847.
5. **Entry is anywhere in the zone** (zone entry, D-3 amended), so a fill at 12851.2-12851.6 sits 0.2-0.6 pips from the
   structure-break level.
6. **The level is a 4-hour CLOSE test, not a stop.** Tracker: `planner/opportunities.py:250-260` (4-hour close at or
   beyond `structure_break_close`). Open trade: `strategies/stp_structural/strategy.py:236-255` (`structural_break`,
   4-hour close). The broker stop is the zone break plus STP's buffer (`strategy.py:137-145`, `frozen_plan`:
   `stop = zb - buffer`; here 12842.0, 9.3-9.6 pips from the fill).

### What happened on 14 Dec (BUY 1600-12, four trades)

| Trade | Fill | Distance to structure break | Exit |
|---|---|---|---|
| 17:04:55 `#t1` | 12851.4 | 0.4 | broker stop 12842.0, −9.4 |
| 17:37:30 `#t1.v2` | 12851.6 | 0.6 | broker stop, −9.6 |
| 19:00:00 `#t1.v4` | 12851.2 | 0.2 | broker stop, −9.3 |
| 19:57:30 `#t1.v5` | 12850.7 | 0.3 | **structure-break exit at 20:00** (4-hour 16:00 candle closed 12849.3 ≤ 12851), −1.4 |

So the 0.2-0.6 pip level did not set the risk: three trades lost the full stop distance (zone break + buffer), and the
one closed by the structure break lost less than its stop. The same pattern: 19 Nov 17:09 BUY (structure break 13101.4
inside zone 13100-13104.4, closed by the structural exit at −4.4, stop was 11.6), 10 Dec 19:02 BUY (12922 inside
12917.3-12925), 9 Dec 12:22 SELL (13039.1 inside 13035.6-13044.4). On 15 Dec 06:00/06:12 the observed low was the zone
**bottom** (12839.6), so the structure break (12836.6) **equals** the zone break (12836.6): the two invalidations coincide.

### Fixed or moved? (STP-Bi-fixed)

- `planner/keeper.py:112-145` (`keep_published_structure_break`, called at `keeper.py:295`): a same-identity re-plan
  keeps the published level when either level comes from an observed extreme; the re-plan's level goes to
  `observations.structure_break_replan`.
- Checked: for all **92** STP trades in the three Bi weeks, the trade's frozen `structure_break` equals the level
  published in `issued.jsonl` for its recommendation (0 differences). 1600-12: re-plan at 17:00 wanted 12850.8, kept 12851
  (verification §1.1).
- Lower levels on later recommendations (e.g. 2100-13: 12836.6; 0800-15: 12810.6) are **new identities** (different
  zone), each published with its own level. STP-Bi-fixed covers a published recommendation, not its successors.

### Governing approved text

- STP-Bi: *"the observed extreme since that swing is the reference for reachability (UNLIKELY ...) and for the 4-hour
  structure-break invalidation"*; strategy design §12.3: *"the 4-hour structure-break close (the extreme ∓ 3 pips)"*.
- ARCH §9.3: UNLIKELY = *"It lies beyond the dominant structure's invalidation point"*; D-14 (modified): *"UNLIKELY comes
  from structure (a zone beyond the dominant structure's invalidation point)"*; implemented as wholly beyond.
- D-20 (approved A for structure): *"one 4-hour close beyond the last swing for structure"*; *"The 4-hour structural break
  uses the same 'close at least 3 pips beyond' form against the last confirmed 4-hour swing (P-B10)"*.
- Strategy design D-4 (B): *"bot closes on STP's hourly close, broker stop at the zone-break price plus STP's stop
  buffer"*; §7 After entry: *"Closed by the bot on: a confirmed zone break (D-4), a 4-hour structure break ..."*.
- STP-Bi-fixed: *"Once a recommendation is published, its structure-break level stays fixed: it is not moved further away
  as price makes new extremes."*
- No approved text orders the structure break relative to the zone or the zone break (verification §1.2 point 3).

### Verdict: (A) intended design behaviour

The code does exactly what the approved texts say. Bi makes the arrangement more frequent (about 12 % of distinct Bi
recommendations vs 6 % live), because the reference is price's own extreme and the zone often contains it. This is the
"APPROVED DESIGN LIMITATION" already classified in `stp_observed_extreme_verification_20261215.md` §1, now with one
replay instance where it acted (14 Dec 19:57, structural exit above the stop).

Measurement caveat (not a production issue): `trades.csv` column `rec_outcome = "invalidated first"` is an **intrabar touch**
of the structure-break price (`attrib.py`, `hit_s = lo <= sb`), not the approved 4-hour close. For 14 Dec 17:04 it
reads "invalidated first 17:00" although the recommendation was invalidated only at 20:00.

---

## 2. Successive BUY recommendations while the fall continued

### Mechanism

1. **Both directions are planned every hour.** `STP_BIDIRECTIONAL` on: `assess.py:438`
   `bear = ... trade == "SELL"`; the 4-hour direction and condition are context only for a one-direction plan
   (`assess.py:453-457`, `471-474`). A plan against the 4-hour direction is labelled **"countertrend reversal"**
   (`assess.py:473-474`). Example 19 Nov: 1500-53 (BEARISH, CORRECTION_ACTIVE), 1600-54 and 1700-55 (BEARISH,
   **CONTINUATION**), all "countertrend reversal" BUYs; 14 Dec 1600-12: BEARISH, CONTINUATION, countertrend reversal.
2. **Bi makes BUY zones below the confirmed swing low reachable.** Without Bi the confirmed swing low (13168 on 19 Nov;
   12897.3 on 14 Dec) made every lower support zone UNLIKELY, so no BUY (baseline: 1 BUY on 19 Nov, none after 06:00
   on 14 Dec). With Bi the reference follows the new low, so each hourly re-plan finds a support zone just below price.
3. **Bi does not change direction.** The direction (`dirn`), `bear` (line 438) and the condition (line 454, computed
   from the confirmed structure `st`) are all decided before or independently of `structural_reference` (line 451);
   only `last_opp` (reachability, structure break) is replaced. `h4_last_swing` keeps the confirmed swing.
4. **Each new low gives a new identity.** 19 Nov: 1500-53 zone 13135.5-13139.9 (ref 13119.1), 1600-54 13114.6-13119.1
   (ref 13107.2), 1700-55 13100-13104.4 (ref 13104.4). OD-17 allows one new opportunity per direction per hour; a BROKEN
   predecessor blocks only itself.
5. **Repeated entries on one recommendation** come from the zone-entry visit rule: `#t1.v2`, `.v4`, `.v5` keys
   (OD-Z1, `STP_ZONE_ENTRY_VISIT_DEPARTURE`): a finished 5-minute candle wholly more than 3 pips clear, then a return,
   is a new visit and may trade once.

### Governing approved text

- OD-06: *"H4 direction is context, not a restriction"*. OD-16: *"apply the existing structural credibility criteria
  (D-14, D-16, D-18, D-1) independently in both directions; H4 recorded as context."* OD-17: *"one new opportunity per
  direction per hourly forecast; existing valid opportunities are retained."*
- Strategy design (7 Dec): countertrend reversal = *"Any other plan while the 4-hour direction is BEARISH or BULLISH.
  This is mainly a trade against the 4-hour direction"*; D-2: *"Which types trade ... All three, no extra filter"*.
- STP-Bi: *"Swing confirmation, direction, structure and condition unchanged ... Supersedes, while the switch is on, the
  expected 'no BUY proposal' result of the integration design §14.2"*.
- OD-Z1: *"A finished 5-minute candle wholly more than 3 pips clear of the zone is the independent visit boundary"*.

### Verdict: (A) intended design behaviour

A BUY while the 4-hour structure is down is produced by OD-06/OD-16/OD-17 and D-2 (the countertrend reversal type),
not by Bi; Bi removes the swing-low barrier that previously suppressed them, which is precisely what STP-Bi approved
(superseding §14.2). No approved text restricts a same-direction successor after a predecessor is broken or
invalidated, and the owner asked for no new filters.

### Side observation (C, design gap; contributed to two of the four 14 Dec BUYs)

The failed-breakout reclaim (OD-31) is tested against the recommendation's **current** zone edge
(`planner/opportunities.py:185-200`, `edge = low` read from `rec["entry_zone"]` each hour). 1600-12 (`recommendations.jsonl`):
- 18:00:00 BROKEN: 17:00 hourly close 12844.1, 5.9 pips below the bottom 12850;
- 18:00:03 same-identity re-plan "changed: zone edges 12850-12853.8 to **12841.8**-12852.5" (the new NY session low so
  far joined the zone);
- 19:00:00 "failed breakout ... closed back above **12841.8**": ACTIVE again, although the close 12849.8 was still
  below the bottom at the time of the break (12850);
- 19:00:03 edges back to 12850-12852.5; BUYs at 19:00 and 19:57 followed.

Integration design §6.2 says the reclaim is *"an hourly close back inside the far edge within P-F7 (3) closes"* and that
a same-identity re-plan with *"edges moved by non-fixed levels"* is *"updated in place"*. It does not say which far edge
(at the break, or after an in-place update during BROKEN) the reclaim uses. The code is consistent with one reading;
the design is silent. Recorded for the owner only; no change proposed.

---

## 3. Trades reaching the first destination gave back all profit

### Mechanism

`strategies/stp_structural/strategy.py:258-296` (`trade_exits`):
- broker take profit at the **extended** destination when there is one, else at the primary (line 279);
- half close at the **primary** only when an extended destination exists (line 279, `half`);
- break-even after the **intermediate** when it lies ahead of the fill and before the primary (line 281-282), else with
  the half (283-284);
- C2 (`STP_SINGLE_TARGET_PROTECTION`): only when the plan gives no break-even, break-even half way to the primary on the
  bid (lines 292-294);
- `ladder: False`; no trail, no partial close at the intermediate.

`trade_manager/manager.py:703-718` (`_break_even`): stop to the open price once the best excursion reaches
`break_even_after`; half close at `manager.py:425-432`.

| Trade | Interm. / primary / extended (pips from fill) | Best | Break-even | Closed |
|---|---|---|---|---|
| 20 Nov 11:57 BUY 13094.5 | 17.1 / 41.0 / 53.5 | 34.1 | 13:00 "17.5 pips up (break-even from 17.1)" | 18:35 stop 13094.5, 0.0 |
| 20 Nov 08:52 BUY | 11.7 / 35.6 / 48.1 | 16.5 | 09:45 | 09:55, 0.0 |
| 20 Nov 10:16 BUY | 12.2 / 36.1 / 48.6 | 13.7 | 11:25 | 11:50, 0.0 |
| 20 Nov 19:30 BUY | 5.3 / 24.7 / 41.7 | 6.9 | 19:45 | 19:50, 0.0 |
| 10 Dec 15:04 BUY | 8.3 / 38.5 / 50.5 | 13.8 | 15:10 | 15:30, 0.0 |
| 10 Dec 16:01 BUY | 18.5 / 59.0 / 71.0 | 23.4 | 16:15 | 17:40, 0.0 |
| 11 Dec 09:32 BUY | 11.7 / 33.5 / 47.3 | 15.4 | 10:05 | 10:20, 0.0 |
| 20 Nov 08:11 SELL | 12.4 / 28.3 / none | 12.5 | 08:55 (intermediate) | 09:40, 0.0 |
| 19 Nov 08:04 SELL | 8.5 = primary / none | 4.6 | 09:30 "on the chart (break-even from 4.25)" = C2 half-way | 09:35, 0.0 |

None reached the primary, so no half close was due. Each reached the intermediate (or C2's half-way), moved to
break-even exactly at the designed trigger, and returned to the entry.

### Governing approved text

- Strategy design D-5: *"Half and rest; all at the primary when there is no extended destination ... the broker take
  profit is at the extended destination, and AutoBot manages the 50% close at the primary"*; D-6: *"Break-even at the
  intermediate destination — Approve"*; §7: *"Break-even: Moved to the entry price when price reaches the intermediate
  destination. If the entry is already past it, or it equals the primary, break-even comes with the half close"*.
- Exit corrections C2 (D-3 A, D-4): *"once the trade has gone half the distance from its fill to the primary ... the stop
  moves to the open price"*; *"no part is closed early"*. The alternative **D-3 C, "close half at the half-way point,
  then break-even", was considered and not chosen** (*"It changes the objective rather than protecting it"*).
- No approved design specifies a partial close or a trail at the intermediate destination.

### Harness check

The replay feeds four synthetic ticks per 5-minute candle (`replay/run.py:105-109`: open, low/high, high/low, close).
In all nine trades the break-even move and the stop-out fall in **different** 5-minute candles, and the recorded candles
show the real price crossing the break-even level (BUY: bid low; SELL: ask high), e.g. 20 Nov 18:35 bid low 13093.6 <
13094.5; 19 Nov 09:35 ask high 13149.8 > 13148.4; 10 Dec 17:40 bid low 12931.0 < 12931.5. The 20 Nov 11:57 trade's best
bid was 13128.6 (13:00 hour), 6.9 pips short of the primary 13135.5. Tick granularity can only shift the break-even by up
to one 5-minute candle (live ticks would trigger it earlier, not later); it cannot create these outcomes. Broker minimum
stop distance and slippage at the stop are not modelled (UNVERIFIED for live).

### Verdict: (A) intended design behaviour

The code implements D-5, D-6 and C2 as approved. Giving back the open profit between the intermediate and the primary is
the approved design: break-even protects capital, not profit, and the only profit-taking before the extended target is
the half at the primary.
