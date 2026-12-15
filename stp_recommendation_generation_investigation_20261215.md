# STP recommendation generation: investigation and proposals (15 December 2026)

**Host:** AutoBot, new London server. **Code:** `/opt/autobot`. **Not AutoBot 161.**
**Scope:** investigate and propose only. Nothing was built, changed, restarted or deployed. No historical profitability
replay was run. This work is separate from the Market Analyser exhaustion implementation.

**Method.** I re-ran the production planner's own `assess()` offline at every recorded hourly assessment time, for both
directions. It ran unchanged as BASE, and again under three narrowly patched variants (A, B, C) and their combinations.
- **Code:** a clean worktree at the production commit `5b5019e`, with the live `.env` switches.
- **Data:** the live candle store and level map as they stood at each moment. This is the same path as
  `python -m planner show --at`.
- **Harness:** `/home/autobot/research/stp_recgen_20261215/harness.py`. Each variant is a textual patch of the
  production source, asserted to match exactly once.
- **Raw results:** `dec.jsonl`, `nov.jsonl` and `dec_table.md` in the same folder.

Each plan uses only information available at its own time. No outcomes after an assessment are used or reported.
Under the standing rule, the live demo is the judge: there are no replay totals and no win or loss figures here.

---

## 1. Confirmed production baseline

| Item | Value | Evidence |
|---|---|---|
| Code | `/opt/autobot` detached at `5b5019e` (MN-1 on D-MI-1 on `6fb56da`); no planner/stp/config changes in the tree | `git log`, `git diff HEAD` |
| Process | `autobot-prices` PID 2229529, started 15 Dec 08:54:37 UTC, NRestarts 0 | `systemctl show` |
| STP switches | `PLANNER_OBSERVE`, `STP_OPPORTUNITIES`, `STP_BIDIRECTIONAL`, `STRATEGY_STP_STRUCTURAL`, `STP_STRUCTURAL_ZONE_ENTRY`, `STP_EXACT_DESTINATION` on; `STP_MINIMUM_ZONE_WIDTH` off | `.env` lines 44–126 |
| Relevant settings | Major ≥ 3 families incl. a daily/weekly level; Moderate ≥ 2 families; minimum entry class Moderate; 4-hour swings 3 candles each side, 40-pip move within 6 candles; breaks 3 pips | `config/settings.toml:789–791, 808–811, 825`; `planner/zones.py:280` |
| Planner state | Running after every 5-minute candle; hourly analyses complete and fresh; no live opportunity | `data/planner/GBPUSD/current.json` |
| Last recommendations | SELL `…20261214-0100-157` (created 14 Dec 01:00, COMPLETED 07:30); BUY `…20261214-0500-160` (created 05:00, INVALIDATED 08:00, structure break) | `recommendations.jsonl` |
| Offline reproduction | BASE equals the live decision in **52 of 54** assessments, 14 Dec 08:00 – 15 Dec 10:00. The two differences (14 Dec 16:00 and 17:00 SELL) are explained by `STP_EXACT_DESTINATION`, which was off live until 20:36:49 that day | `dec.jsonl` vs `recommendations.jsonl` |

---

## 2. The three restrictions: origin, purpose and approval

### 2.1 The primary destination must be a Major zone

- **Where it is.** `planner/assess.py:453–459`: `majors = [o for o in dests if o.klass == MAJOR]`. With none, the
  result is "no Major … zone … for the primary destination".
- **Origin.** D-18, Option A: the intermediate destination is the first zone; the primary is the first **Major** zone;
  the extended is the next Major zone. The owner approved this on 17 Nov 2026: *"The first Major structural
  destination is the primary target; intermediate and extended destinations are identified separately."*
- **Purpose.** The design (§10.1) keeps the first obstacle (intermediate) separate from the objective (primary), and
  says *"No destination is chosen to make the reward-to-risk look attractive."*
- **Acceptance.** Deployment readiness scenario 13 says *"no Major destination: no recommendation"*.
- **Re-approved for both directions.** OD-16 (A), integration design §11, 24 Nov: *"destinations (D-18, D-19: primary
  must be a Major zone)"*.
- **Class rules.** P-C7, Group C, approved 17 Nov:
  - **Major:** at least 3 families including a daily or weekly level.
  - **Moderate:** 2 families, or 3 or more with no daily or weekly level.
  - **Minor:** 1 family.

**Earlier encounters with the same limit:**
- 19–20 Nov: 16 hours of "no Major support zone below … within the 150-pip window". These were diagnosed on 20 Nov
  as a fresh low below everything in the 48-week daily look-back.
- The owner's responses: the 150-pip window was removed (`9210ca5`), and historical daily swings back to 156 weeks
  were added (20 Nov).
- At a fresh multi-year low, those historical swings are **single-family** (HTF structure) and therefore **Minor**.
  They cannot make a Major zone unless a pivot, session or round-number level lines up with them.

**Classification: APPROVED DESIGN LIMITATION.**

### 2.2 Reachability: zones beyond the last confirmed 4-hour swing are UNLIKELY

- **Where it is.** `planner/assess.py:294–295`: a BUY zone whose top is below the last confirmed 4-hour swing low, or
  a SELL zone whose bottom is above the last swing high, is UNLIKELY and never chosen. `last_opp` is
  `side_swings[-1]`, the last confirmed swing on the trade's side (`assess.py:397`).
- **Origin.** Design §9.2 item 7: *"Whether reaching it would itself break the dominant structure. A sell zone above
  the last H4 lower high is a contradiction and is marked UNLIKELY."*
- **D-14, approved with the owner's modification on 17 Nov:** *"EXTENDED now comes from obstacles; UNLIKELY comes
  from structure (a zone beyond the dominant structure's invalidation point)."*
- **Mirrored to the counter-trend direction** by OD-16 (A), 24 Nov, without discussion of the case where price is
  already beyond that swing.
- **Seen and accepted at approval.** The approved integration design (rev 3.2, §14.2) lists as expected behaviour on
  24 Nov 00:00–09:00: *"No BUY proposal: price was below the last 4-hour swing low 1.30715, so every support zone was
  beyond it (D-14 mirrored: UNLIKELY)."*
- **The same swing sets the invalidation.** The plan's 4-hour structure-break close is
  `last_opp.price ∓ 3 pips` (`assess.py:487`). The tracker invalidates at the first 4-hour close beyond it
  (`planner/opportunities.py:249–260`). So UNLIKELY means "beyond this plan's own invalidation point". The restriction
  is the guard that stops a plan being issued already invalidated.

**Classification: APPROVED DESIGN LIMITATION**, with a **GENUINE FUNCTIONAL GAP** in its rationale (section 3.2).

### 2.3 Only the top-ranked entry zone is assessed

- **Where it is.** `planner/assess.py:431–438`: `choose_zone` returns the ranked `good` list (NEAR or PLAUSIBLE, at
  least Moderate, strongest class then nearer; `assess.py:315`). The plan takes `good[0]` only. Destinations and the
  D-1 check are then applied to that zone alone (`assess.py:453–473`). If they fail, the direction is refused.
- **Origin.** D-16, Option A, approved 17 Nov with CONTINUATION included: *"Prefer the strongest reasonably reachable
  entry zone."*
- **Not specified.** Design §9.4 and §10.1 choose the zone first and then its destinations. Neither says what happens
  when the chosen zone has no valid destination.
- **The D-1 correction** (owner, 18 Nov) added a further refusal after the choice, also with no fallback:
  `docs/research/stp_improvements_20261118/CORRECTIONS.md` §1.

**Classification: GENUINE FUNCTIONAL GAP.** This is an implementation consequence of an unspecified case, not an
explicit decision.

---

## 3. Confirmed root causes

**No DEFECT was found.** The planner implements every approved rule as written.

### 3.1 SELL refusal: "no Major support zone below the entry zone"

**Classification: APPROVED DESIGN LIMITATION.**

- **Observed.** From 14 Dec 08:00 price was below every Major support zone in the level map. The SELL entry zone was
  valid in every hour, but nothing Major lay below it.
- **Example, 15 Dec 10:00.** Price 12842.1. The entry zone is the Major zone at 12839.6–12850, which contains price.
  The zones below it are:
  - 12813.6–12817.6 Moderate (pivot, session);
  - 12800–12810.5 Moderate (HTF structure, round number);
  - 12787–12792.2 Minor (daily S2 + weekly S2, one family);
  - 12749.5–12750 Moderate;
  - … down to Minor historical swings at 12099.
- **Frequency.** This refusal was the reason in **63 SELL hours** since the bidirectional plans began (25 Nov).
- **Upward trends.** The code is symmetrical: "no Major resistance zone above" (`assess.py:454–457`). It has never
  occurred (0 hours in all records), because GBPUSD has not made fresh highs since the planner started.

### 3.2 BUY refusal: "no defensible entry zone … before the last 4-hour swing low 12897.3"

**Classification: GENUINE FUNCTIONAL GAP inside an approved rule.**

- **Why it happens.**
  - Price broke the last confirmed 4-hour swing low (12897.3) at 07:00 on 14 Dec. It stayed 7–71 pips below it
    in every assessment since.
  - The new extreme (12813.6, 15 Dec 04:00 4-hour candle) is not yet a confirmed swing. It needs 3 higher-low 4-hour
    candles and a 40-pip move away within 6 candles (`planner/structure.py:87`).
  - Until then, every support zone below price has its top below 12897.3. All are UNLIKELY.
- **Scale.** Since 25 Nov, **129 BUY hours** were refused this way. In **every one of the 125 with a stored price**,
  price was already beyond the confirmed swing. The same applies to **20 of 23** SELL "no defensible entry zone" hours,
  in rallies above the last swing high. This is the largest single cause of no recommendation since bidirectional
  plans began.
- **Why the rationale breaks down.** The approved reason for UNLIKELY is *"reaching it would itself break the
  4-hour structure"*. When price is already beyond the confirmed swing:
  - the zones between that swing and price have already been reached;
  - reaching them breaks nothing that has not already broken.
- **Distinguishing the five concepts:**

| Concept | 15 Dec 10:00 | Used for |
|---|---|---|
| Confirmed 4-hour swing | low 12897.3 (11 Dec 04:00 candle; corrected 15 Dec, was given as 14 Dec 00:00) | direction, structure, condition, reachability, structure-break invalidation |
| Observed price extreme since that swing | 12813.6 (finished hourly candles) | nothing today |
| Unconfirmed developing swing | 12813.6, pending confirmation | recorded as "new low … beyond the previous swing low" (condition evidence) |
| Structurally defensible entry zone | e.g. 12839.6–12850 (Major, contains price) | zone class rules (unchanged) |
| Realistically reachable | NEAR: price is in it | reachability class |

The methodology uses the confirmed swing for a job, "has price passed here?", that the observed extreme answers
directly. The confirmed swing stays the right input for direction and structure.

### 3.3 Only the top-ranked zone assessed

**Classification: GENUINE FUNCTIONAL GAP, not a cause today.**

The brief's example is the 15 Dec 10:00 SELL from the second-ranked zone 12869.1–12870.3 (Major, PLAUSIBLE). Its
primary would be the Major zone 12839.6–12850, but price was **inside** that zone. The 09:55 candle reached 12837.8,
so the approved D-1 correction refuses it: *"No recommendation is issued with its primary destination already touched
by the latest finished candle."* (`CORRECTIONS.md` §1; `planner/zones.py` `reached`). In every other hour, the
lower-ranked zones have the same lack of Major support below them. Alternatives are **not** the reason for today's
silence.

*Observation, not a finding.* The lifecycle would not invalidate a destination that contains price ("on the way";
`destination_first_applies` is false). Admission refuses it. That difference is as approved on 18 Nov, so it is
recorded here only.

---

## 4. Reference-case findings

### 4.1 14 Dec 08:00 – 15 Dec 10:00 (27 hourly assessments, both directions)

| Variant | SELL hours with a recommendation | BUY hours with a recommendation |
|---|---|---|
| BASE (production) | 1 (14 Dec 16:00; live 0, see §1) | 0 |
| A (Moderate destination) | **24** | 0 |
| B (observed extreme for reachability only) | 1 | **20** (but see §5.2: invalid on issue) |
| Bi (observed extreme for reachability and structure invalidation) | 1 | **20** |
| C (ranked alternatives) | 1 | 0 |
| A + Bi | 24 | 20 |
| A + C | 25 | 0 |
| Bi + C | 1 | 20 |
| A + Bi + C | 25 | 20 |

The per-hour table is in the appendix (`stp_recommendation_generation_tables_20261215.md`, section A). For each
assessment it gives the price, the last confirmed swing, the observed extreme, and the decision under every variant:
the entry zone (class, reachability) and primary (class), or the exact refusal. The candidate zones, zones beyond
price, direction and condition for each hour are in `dec.jsonl` and `nov.jsonl` in the research folder.

**Where B still refuses.** Bi still gives no BUY in 7 of the 27 hours: 14 Dec 08:00–11:00 and 20:00, and 15 Dec 03:00
and 07:00. In each, no support zone of at least Moderate class lay between the observed low and price. The planner
still concludes that no opportunity exists.

### 4.2 18–20 Nov (comparable cases, current production code)

On 18–20 Nov the live planner ran earlier rules and recommended nothing in all 53 hours:
- 31 hours: the 4-hour direction was NEUTRAL;
- 16 hours: no Major support zone below within the 150-pip window;
- 3 hours: D-1;
- 3 hours: condition INDETERMINATE.

Re-assessed with **today's production code**, which includes candidate C (19 Nov), historical swings and the removal
of the window (20 Nov), and the bidirectional plans (24 Nov):

| Variant | SELL hours with a recommendation (of 53) | BUY hours with a recommendation (of 53) |
|---|---|---|
| BASE | 34 | 4 |
| A | 48 (+14, every one of BASE's 16 "no Major support" hours except 2 then refused by D-1) | 4 |
| Bi | 34 | **46** |
| C | 34 | 4 |
| A + C | 50 | 4 |
| A + Bi + C | 50 | 46 |

Findings:
- **Bi.** All 49 BUY refusals under BASE had price beyond the last confirmed 4-hour swing low. Bi changed 42 of them
  into recommendations (16 distinct zone/primary pairs). The other 7 hours stay refused: 6 had no support zone between
  the observed low and price, and 1 had its primary already reached.
- **A.** It adds 5 distinct SELLs. Here the Moderate primaries are farther away: reward-to-invalidation 2.2–34.3,
  median 8.9. The primary equals the intermediate obstacle in 8 of the 14 hours.
- **C.** Again no effect on its own. With A it adds 2 hours, a SELL from 13114.6–13119.1 with reward-to-invalidation
  2.7–3.4.
- **Where BASE already recommended, every variant gave the identical recommendation.** Bi's SELL plans equal BASE in
  all 53 hours.

Per-hour table: appendix section B. Distinct recommendations: appendix section D.

---

## 5. Recommendations that would become valid

Every table in this section lists each distinct (direction, entry zone, primary) that BASE did not issue, at its first
hour. Columns:
- **Hours:** how many hourly assessments re-issued it.
- **Zone break:** the hourly close that ends it (D-20).
- **Structure break:** the 4-hour close that ends it.
- **Reward/inval.:** the existing reward-against-invalidation reading (D-18, information only).

All other validity conditions are unchanged:
- CANDIDATE → WAITING after one re-plan;
- the zone break and the 4-hour structure break;
- the destination reached before entry;
- the pivot rollover;
- the executor's visit and opposite-direction rules.


**A: 5 distinct (direction, entry zone, primary) that BASE did not issue**

| First | Hours | Dir | Price | Entry zone (class, reach) | Ref | Interm. | Primary (class) | Extended | Zone break (1h) | Structure break (4h) | Reward/inval. | Zone levels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-14T08:00 | 4 | SELL | 12889.7 | 12891.3-12900 (Major, NEAR) | 12891.3 | 12888.5 | 12852.5 (Moderate) | – | 12903 | 12975.4 | 3.3 | daily S3 12891.3; previous week low 12897.3; 4-hour swing low 12897.3; hourly swing low 12897.3; hourly swing low 12897.8; daily S2 12898.2; hourly swing low 12898.6; New York session low 12898.6; round number 12900 |
| 12-14T13:00 | 7 | SELL | 12875.9 | 12891.3-12900 (Major, PLAUSIBLE) | 12891.3 | 12880.7 | 12869.9 (Moderate) | – | 12903 | 12975.4 | 1.8 | daily S3 12891.3; previous week low 12897.3; 4-hour swing low 12897.3; hourly swing low 12897.3; hourly swing low 12897.8; daily S2 12898.2; hourly swing low 12898.6; New York session low 12898.6; round number 12900 |
| 12-14T18:00 | 1 | SELL | 12844.1 | 12841.8-12852.5 (Major, NEAR) | 12852.5 | 12810.5 | 12800 (Moderate) | – | 12855.5 | 12975.4 | 17.5 | New York session low (so far) 12841.8; round number 12850; weekly S1 12852.5 |
| 12-15T00:00 | 9 | SELL | 12848.3 | 12869.1-12870.3 (Major, PLAUSIBLE) | 12870.3 | 12861.2 | 12861.2 (Moderate) | – | 12873.3 | 12925.9 | 3.0 | London session low 12869.1; historical daily swing low 12869.9; daily pivot 12870.3 |
| 12-15T09:05 | 2 | SELL | 12834.2 | 12839.6-12850 (Major, PLAUSIBLE) | 12839.6 | 12817.6 | 12817.6 (Moderate) | – | 12853 | 12925.9 | 1.6 | previous day low 12839.6; New York session low 12839.6; London session high (so far) 12847.8; hourly swing high 12849; round number 12850 |

**Bi: 10 distinct (direction, entry zone, primary) that BASE did not issue**

| First | Hours | Dir | Price | Entry zone (class, reach) | Ref | Interm. | Primary (class) | Extended | Zone break (1h) | Structure break (4h) | Reward/inval. | Zone levels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-14T12:00 | 3 | BUY | 12872.2 | 12861.2-12869.9 (Moderate, NEAR) | 12861.2 | 12891.3 | 12891.3 (Major) | 12917.3 | 12858.2 | 12866.1 | 10.0 | historical daily swing low 12861.2; London session low 12869.1; historical daily swing low 12869.9 |
| 12-14T15:00 | 1 | BUY | 12865.5 | 12860.9-12869.9 (Moderate, NEAR) | 12861.2 | 12891.3 | 12891.3 (Major) | 12917.3 | 12857.9 | 12857.9 | 9.1 | New York session low (so far) 12860.9; historical daily swing low 12861.2; London session low 12869.1; historical daily swing low 12869.9 |
| 12-14T16:00 | 1 | BUY | 12857.5 | 12850-12854 (Major, PLAUSIBLE) | 12852.5 | 12861.2 | 12891.3 (Major) | 12917.3 | 12847 | 12851 | 7.1 | round number 12850; weekly S1 12852.5; New York session low (so far) 12854 |
| 12-14T17:00 | 1 | BUY | 12853.9 | 12850-12853.8 (Major, NEAR) | 12852.5 | 12861.2 | 12891.3 (Major) | 12917.3 | 12847 | 12850.8 | 7.1 | round number 12850; weekly S1 12852.5; New York session low (so far) 12853.8 |
| 12-14T18:00 | 1 | BUY | 12844.1 | 12841.8-12852.5 (Major, NEAR) | 12852.5 | 12861.2 | 12891.3 (Major) | 12917.3 | 12838.8 | 12838.8 | 2.8 | New York session low (so far) 12841.8; round number 12850; weekly S1 12852.5 |
| 12-14T19:00 | 1 | BUY | 12849.8 | 12850-12852.5 (Moderate, NEAR) | 12852.5 | 12861.2 | 12891.3 (Major) | 12917.3 | 12847 | 12836.6 | 7.1 | round number 12850; weekly S1 12852.5 |
| 12-14T21:05 | 3 | BUY | 12842.7 | 12839.6-12850 (Moderate, NEAR) | 12850 | 12852.5 | 12891.3 (Major) | 12917.3 | 12836.6 | 12836.6 | 3.1 | New York session low 12839.6; round number 12850 |
| 12-15T00:00 | 7 | BUY | 12848.3 | 12839.6-12850 (Moderate, NEAR) | 12839.6 | 12852.5 | 12869.1 (Major) | 12891.3 | 12836.6 | 12836.6 | 9.8 | previous day low 12839.6; New York session low 12839.6; round number 12850 |
| 12-15T08:00 | 1 | BUY | 12826.7 | 12813.6-12817.6 (Moderate, PLAUSIBLE) | 12817.6 | 12834.2 | 12869.1 (Major) | 12891.3 | 12810.6 | 12810.6 | 7.4 | London session low (so far) 12813.6; daily S1 12817.6 |
| 12-15T09:05 | 1 | BUY | 12834.2 | 12813.6-12817.6 (Moderate, PLAUSIBLE) | 12817.6 | 12839.6 | 12839.6 (Major) | 12869.1 | 12810.6 | 12810.6 | 3.1 | London session low (so far) 12813.6; daily S1 12817.6 |

**A+C: 6 distinct (direction, entry zone, primary) that BASE did not issue**

| First | Hours | Dir | Price | Entry zone (class, reach) | Ref | Interm. | Primary (class) | Extended | Zone break (1h) | Structure break (4h) | Reward/inval. | Zone levels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-14T08:00 | 4 | SELL | 12889.7 | 12891.3-12900 (Major, NEAR) | 12891.3 | 12888.5 | 12852.5 (Moderate) | – | 12903 | 12975.4 | 3.3 | daily S3 12891.3; previous week low 12897.3; 4-hour swing low 12897.3; hourly swing low 12897.3; hourly swing low 12897.8; daily S2 12898.2; hourly swing low 12898.6; New York session low 12898.6; round number 12900 |
| 12-14T13:00 | 7 | SELL | 12875.9 | 12891.3-12900 (Major, PLAUSIBLE) | 12891.3 | 12880.7 | 12869.9 (Moderate) | – | 12903 | 12975.4 | 1.8 | daily S3 12891.3; previous week low 12897.3; 4-hour swing low 12897.3; hourly swing low 12897.3; hourly swing low 12897.8; daily S2 12898.2; hourly swing low 12898.6; New York session low 12898.6; round number 12900 |
| 12-14T15:00 | 1 | SELL | 12865.5 | 12860.9-12869.9 (Moderate, NEAR) | 12861.2 | 12852.5 | 12852.5 (Moderate) | – | 12872.9 | 12975.4 | 0.7 | New York session low (so far) 12860.9; historical daily swing low 12861.2; London session low 12869.1; historical daily swing low 12869.9 |
| 12-14T18:00 | 1 | SELL | 12844.1 | 12841.8-12852.5 (Major, NEAR) | 12852.5 | 12810.5 | 12800 (Moderate) | – | 12855.5 | 12975.4 | 17.5 | New York session low (so far) 12841.8; round number 12850; weekly S1 12852.5 |
| 12-15T00:00 | 9 | SELL | 12848.3 | 12869.1-12870.3 (Major, PLAUSIBLE) | 12870.3 | 12861.2 | 12861.2 (Moderate) | – | 12873.3 | 12925.9 | 3.0 | London session low 12869.1; historical daily swing low 12869.9; daily pivot 12870.3 |
| 12-15T09:05 | 2 | SELL | 12834.2 | 12839.6-12850 (Major, PLAUSIBLE) | 12839.6 | 12817.6 | 12817.6 (Moderate) | – | 12853 | 12925.9 | 1.6 | previous day low 12839.6; New York session low 12839.6; London session high (so far) 12847.8; hourly swing high 12849; round number 12850 |

The 18–20 Nov equivalents are in the appendix, section D.

### 5.1 Notes on A

- **The primary becomes the first obstacle.** In 4 of the 5 distinct A recommendations, the Moderate primary is the
  **same zone as the intermediate destination**, the very first obstacle. D-18 keeps these two apart on purpose.
- **Target length depends on the market.**
  - In December the added targets were short: for example, 15 Dec 00:00, SELL 12869.1–12870.3 → 12861.2 is 8–9 pips.
    Reward-to-invalidation was 1.6–3.3 for four of the five, and 17.5 for one. A+C on 14 Dec 15:00 was 0.7.
  - On 18–20 Nov they were wider: 2.2–34.3, median 8.9.
  - The primary equalled the intermediate obstacle in 8 of those 14 November hours.
- **Moving session levels.** Several Moderate zones owe their class to running session levels ("London session low
  (so far)"), which move. That is allowed today for entry zones; with A it also applies to destinations.

### 5.2 Notes on B

- **B on its own is incoherent.** Its BUYs keep the 4-hour structure break at 12894.3. Price is already 12–68 pips
  below that at issue, so in practice the first 4-hour close after creation would invalidate them. This contradicts the principle of
  FC-07 (no entry already beyond the invalidation price).
- **Bi is the coherent form.** It moves the structure-break reference to the observed extreme, but only while price is
  beyond the confirmed swing. The zone break (hourly close 3 pips below the zone) is unchanged.
  - In 7 of the 10 distinct Bi BUYs, the zone break is at or above the structure break, so it is the first
    protection.
  - In the other 3 (14 Dec 12:00, 16:00 and 17:00), the zone straddles the observed low, so the structure break
    lies inside the zone. Production treats zones that straddle a confirmed swing the same way.
- **Re-plans update the level.** They copy each new plan's invalidation into a live opportunity
  (`planner/keeper.py:231`, `_update_from`). So under Bi the structure-break level follows new lows between 4-hour
  closes. The 4-hour check runs **before** the re-plan in each tracker run (`planner/opportunities.py:384` then
  `:387`), so it still uses the previous hour's level.
- **What Bi does not change:** the confirmed swing record (`h4_last_swing`), direction, structure, condition, zone
  classes and destinations.

### 5.3 Notes on C

- **C on its own changed nothing** in any of the 27 hours. Its only effect was one extra A recommendation (A+C,
  14 Dec 15:00, reward-to-invalidation 0.7). The reason is in §3.3.
- **It does not add simultaneous recommendations.** It still produces at most one plan per direction per hour. It
  stops at the first fully valid zone, or concludes that none is valid.

---

## 6. Independent and combined effects

- **Separate problems.**
  - **A** acts only on SELL here: the destination side, in new territory.
  - **B (Bi)** acts only on BUY here: the reachability side, after a break of the swing on the trade's side.
  - Neither touches the other's decisions. A + Bi is exactly the union of A and Bi in every hour.
- **No one change solves both directions.** A gives no BUY; Bi gives no SELL.
- **C is largely redundant today.** It adds value only when a lower-ranked zone has a valid destination that the
  top-ranked one lacks. In new territory every zone shares the same empty space beyond it.
- **No effect where the rules already allow a recommendation.** In every hour where BASE recommended, every variant
  issued the same recommendation. Bi's SELL plans equal BASE in all 27 hours, because price was never above the last
  swing high.
- **Rejections still happen.** Bi still refused 7 of 27 BUY hours, and A still refused through D-1 when its Moderate
  primary was already touched.
- **Both directions at once.** A + Bi gives a SELL and a BUY together in 17 of 27 hours. They are on separate zones,
  19–52 pips apart, except **2 hours on the same zone** (14 Dec 18:00, 12841.8–12852.5; 15 Dec 10:00, 12839.6–12850). This matches the alternatives accepted under OD-33 (Research 4, 4 Dec). The zone-entry
  executor **suspends** both when both sides are eligible at the same tick (`trading/stp_zone_entry.py` docstring,
  "Opposite directions"). It would not open a hedge, but it would sit out those visits.

The 18–20 Nov re-assessment shows the same pattern (section 4.2): A acts only on SELL destinations, Bi only on
BUY reachability, C does nothing on its own, the combinations are exact unions, and no BASE recommendation changes.

---

## 7. Risks and possible adverse consequences

1. **Every extra recommendation is an immediate trade.** Since DEP-STPZ (14 Dec), STP enters as soon as the executable
   price is inside a live zone, with no confirmation candle. Most Bi BUYs are NEAR, with price already in the zone.
   Each would very likely trade at its first visit.
2. **More counter-trend buying in falling markets.** Bi produces BUY plans against the 4-hour direction in every leg
   to new lows. The 14 Dec studies found no directional edge in the planner's calls against matched baselines, and
   that zone levels behaved like random distances (`stp_predictive_accuracy_20261214.md`,
   `stp_independent_verification_20261214.md`). These changes add opportunities of **unproven** value. Only live
   demo operation can judge them.
3. **A can shrink targets.** The primary destination often becomes the nearest obstacle; December's rewards were
   small. The executor's half close and break-even work from the primary. Shorter primaries
   mean earlier half closes.
4. **Bi's level follows the price.** While price keeps making new lows, the structure break moves with the observed
   extreme. Protection then rests mainly on the hourly zone break, which is unchanged and is the nearer level in 7
   of the 10 cases.
5. **Same-zone BUY and SELL under A + Bi** (2 hours) would be suspended by the executor at ticks where both are
   eligible, rather than traded.
6. **C** adds complexity for almost no effect in the reference cases.

---

## 8. Existing approved decisions affected

| Change | Decisions it amends | Decisions it keeps |
|---|---|---|
| A | D-18 (primary = first **Major**); deployment readiness scenario 13; OD-16 / integration §11 "primary must be a Major zone" | P-C7 classes, D-19 near edges, D-1, intermediate and extended definitions |
| Bi | D-14 UNLIKELY boundary and design §9.2 item 7, **only while price is beyond the confirmed swing**; ARCH §10.2 structure-break reference in the same case; the §14.2 expected "no BUY proposal" result | D-05 / P-B swing confirmation (unchanged); direction, structure, condition; D-15, D-16, D-18, D-20, FC-07 |
| C | D-16 / §9.4 (adds a rule for an unspecified case) | ranking (strongest class, then nearer), FC-03 (EXTENDED never chosen), every later check |

None of the three affects STP's independence (P-STP-IND), the zone-entry executor, trade management, 4-hour swing
confirmation or the exhaustion work.

---

## 9. Recommended changes

1. **Bi: recommended for the owner's approval as the first change.**
   - **Why:** it targets the largest cause (129 BUY and 20 SELL hours since 25 Nov), and it fixes a rationale that no
     longer holds once price has passed the confirmed swing.
   - **Smallest coherent form:** in `assess()` only, when price is beyond the last confirmed 4-hour swing on the
     trade's side, use the observed extreme of the finished hourly candles since that swing as the structural
     reference for both:
     - the UNLIKELY boundary (`choose_zone`);
     - the 4-hour structure-break close (`assess.py:487`).
   - **What stays the same:** the confirmed swing is kept and recorded unchanged for direction, structure and
     condition. No new indicator and no new number.
   - **How it should ship:** behind its own switch, off if left out, with the acceptance tests in §10.
   - **B (reachability only) is not recommended.** Its plans would be invalid on issue.
2. **A: not recommended now. It is offered as an owner decision with the evidence above.**
   - It reverses an explicit, twice-approved owner decision (D-18 on 17 Nov; OD-16 on 24 Nov).
   - As tested, it often makes the first obstacle the objective: in 4 of 5 December cases and 8 of 14 November hours.
   - Its December targets were small.
   - Introduced together with Bi, the two effects could not be told apart on the demo.
   - If the owner still wants A, the tested methodology is: *"only when no Major zone lies beyond the entry zone, the
     first Moderate zone beyond it is the primary; Minor never; extended stays the next Major; every other check
     unchanged"*.
   - Any further suitability test, such as "not the same zone as the intermediate", would be a new rule. It needs the
     owner's wording.
3. **C: not recommended now.** It had no effect on its own in the reference period. Revisit it only if live records
   show a refusal that a lower-ranked zone would have satisfied.

If approved, Bi should be observed on the live demo before A is considered, so their effects can be told apart.

---

## 10. Functional acceptance criteria (for Bi, if approved)

| # | Criterion |
|---|---|
| F-1 | Switch off: every plan identical to production at all 54 December and 106 November reference assessments |
| F-2 | Switch on, price on the near side of the confirmed swing: plan identical to production (all 27 SELL hours of 14–15 Dec) |
| F-3 | 15 Dec 10:00 BUY: entry 12839.6–12850 (Major, NEAR), primary 12869.1 (Major), structure break 12810.6, zone break 12836.6 |
| F-4 | 14 Dec 08:00 BUY (observed low 12888.5, no Moderate support between it and price): still "no defensible entry zone", the reason naming the observed low as unconfirmed |
| F-5 | `h4_last_swing`, direction, condition and the 4-hour swing list identical with the switch on and off |
| F-6 | The structure-break close equals the observed extreme ∓ 3 pips only while price is beyond the confirmed swing; otherwise the confirmed swing ∓ 3 pips |
| F-7 | No plan is issued whose structure-break price is already beyond the price at issue |
| F-8 | The reason text and the dashboard say "observed low (unconfirmed)", never "swing low", for the new reference |
| F-9 | Tracker: an opportunity is invalidated by a 4-hour close 3 pips beyond the previous plan's observed extreme; the zone break works unchanged |
| F-10 | Executor unchanged: one trade per visit; opposite-direction suspension at the same tick |

---

## 11. Outstanding owner decisions

1. **Bi.** Approve the observed-extreme reference for reachability and the structure-break invalidation, only while
   price is beyond the last confirmed swing on the trade's side? (Recommended: yes, switched, observed on demo.)
2. **Bi, the moving level.** Should the structure-break level of a live opportunity follow new extremes at each
   re-plan (current tracker behaviour), or stay at its value on creation? Keeping it fixed would be a tracker change.
3. **A.** Allow a Moderate primary destination when no Major exists beyond the entry zone? (Recommended: not now.) If
   yes, is the first Moderate enough, or must it differ from the intermediate obstacle?
4. **C.** Assess lower-ranked zones after a destination failure? (Recommended: not now.)
5. **Observation only.** The D-1 admission check also refuses a primary destination that contains price, which the
   lifecycle would treat as "on the way". This is as approved on 18 Nov; no change is proposed.

---

*Evidence files: `/home/autobot/research/stp_recgen_20261215/` (`harness.py`, `summarise.py`, `dec.jsonl`,
`nov.jsonl`, tables). Production untouched; the research worktree is detached at `5b5019e`.*
