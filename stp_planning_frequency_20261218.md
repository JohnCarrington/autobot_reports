# Is STP planning too infrequently? Architectural investigation (18 Dec 2026)

**Owner, 18 Dec:** "Investigate whether STP would benefit from reassessing its structural trade plans every 5 or 15 minutes rather than hourly… The fundamental question is whether STP is planning too infrequently, rather than planning incorrectly."

**Scope:** read-only. No implementation, profit figures, replay or configuration change.

**Data:**
- 180 recommendations from 24 Nov to 18 Dec, 37 of them since zone entry went live (14 Dec 20:36).
- 16 zone entries since 14 Dec.
- The planner function itself, run offline at 24 intra-hour moments (15–17 Dec, both directions). It reproduced the live 15:00, 16:00 and 17:00 plans of 17 Dec exactly.
- Files are in `/tmp/claude-1000/s/536116664223/scratchpad/stp_frequency/`.
- Checked by hand: the D-36 text, the hourly gate in the code, the 14:25 plan for 185/186, and the midnight level families.

## Answer
1. **For timing, yes: STP plans too infrequently.**
   - 66% of recommendations since 24 Nov (54% since 14 Dec) were published while price was already in the zone, a median 55 minutes into the visit (40 since 14 Dec).
   - In 99 of those 119 cases, every fixed level defining the zone already existed before the previous hourly analysis. The hourly cycle alone caused the delay.
   - Example: the 185/186 zone, with the same SELL destination, was produced by the planner at 14:25, 14:30 and 14:45, 35 minutes before publication. The visit began with the 14:20 candle.
2. **For invalidation, no.**
   - Every invalidation rule already runs on its own timeframe:
     - destinations on every 5-minute candle and tick;
     - zone breaks on the hourly close;
     - structure breaks on the 4-hour close.
   - The re-plan never ends a plan, by design (OD-02).
   - Running the hourly-close break rule more often changes nothing, because it waits for the close.
   - Applying it to 5-minute closes would be a different rule. In 34% of the hours where a 5-minute close went 3 or more pips beyond the edge, the hour closed back inside.
3. **Planning more often would not stop publication inside a visit.**
   - 107 of those 119 recommendations were chosen as NEAR, meaning price was in the zone or within 3 pips. That is the selection rule.
   - A faster cadence would publish at the start of a visit (within one cadence step), not before it.
4. **It would add churn.** The existing safeguards only partly absorb it (section 5).

## 1. Where the hourly cadence comes from
- **D-36 A, approved 17 Nov:** "Re-plan on completed hourly candles; watch zone interactions on the 5-minute chart."
  - Its reason was the 12 Nov principle: "Structure only changes on hourly-or-higher evidence."
  - Option B (every 5 minutes) was rejected: "Zones flicker; more records."
  - The integration design kept this cadence.
- **D-21, as amended by the owner**, is event-based. A recommendation is "reassessed when: new completed H1 or H4 evidence arrives; relevant structural levels change; the daily pivots roll over; … the destination is reached before entry".
- **Today the planner already runs after every 5-minute candle.** Only the full re-plan waits for a new hourly candle (`planner/opportunities.py:374`).
- **The planning function reads only finished candles.** Run mid-hour it means "the last finished hourly structure plus the latest 5-minute price".

## 2. Which calculations need finished hourly or higher candles
| Calculation | Needs a finished 1h/4h/1d candle? | If evaluated every 5 or 15 minutes |
|---|---|---|
| 4h direction and structure, swings; condition (4h/1h indicators) | **Yes** | unchanged if they stay on finished candles |
| Hourly, 4h and daily swing levels; level roles | **Yes** (swing confirmation) | unchanged on finished candles; would flicker on the forming hour |
| Pivots, previous day/week, average daily range, zone width | **Yes** (daily/weekly) | unchanged |
| Round numbers, session high/low "so far" | No | move within the hour; session levels become fixed at session closes |
| Zone choice and reachability (NEAR/PLAUSIBLE) | No (relative to price, by design) | **the main source of churn**: the chosen zone follows price |
| D-1 "destination already reached" | No (latest 5-minute candle) | switches on and off between candles (15:15, 15:30, 15:45, 15:50 on 17 Dec) |
| Projection: TD on 5m/15m/30m; 1h/4h parts | 1h/4h parts yes, TD no | destinations can change within the hour (BUY primary 12775.7 at 14:25 vs 12740.7 at 15:00 on 17 Dec) |
| Zone break, failed breakout, test counts (hourly closes); 4h structure break | **Yes, by definition** | must stay on their closes |
| Activation, completion, destination before entry | No | already every 5 minutes and every tick |

### The three cadences today
| Cadence | Today |
|---|---|
| (a) Structure derived from | 4h, 1d and 1w structure; 1h swings and breaks; 5m price |
| (b) How often it is evaluated | 5-minute lifecycle checks; tick checks by the executor; full planning hourly |
| (c) Issue and revise | hourly |
| (c) Invalidate | each rule on its own timeframe |

**What could change:** (b) and the issue/revise part of (c) could move to 15 or 5 minutes, with (a) and every hourly-close or 4h-close rule left exactly as they are. Invalidation is already separate.

## 3. Publication against zone visits (live records)
| | Since 24 Nov (N=180) | Since 14 Dec (N=37) |
|---|---|---|
| Published with a visit under way | 119 (66%) | 20 (54%) |
| Minutes into the visit, median (IQR) | 55 (25–90) | 40 (20–85) |
| Published while price was away from the zone | 47 (touched later, median 114 min) | 13 |

**Could they have been earlier?**
- **No, for 20 of the 119.** They needed an input that appeared only in that hour: a session closing, a new hourly swing, the daily rollover, or a 4h swing.
- **Yes, offline, for these:** 185/186 35 minutes earlier, 179 20 minutes, 175/176 30 minutes, 189 20 minutes.
  - 188 BUY was produced 15 minutes earlier, but it qualified only once price was above it.
- **Not for 187:** price passed through its zone at about 16:00.

**Entries come seconds after publication.** 7 of the 16 zone entries since 14 Dec came within 12 minutes of publication, into a visit already under way: 185/186 at 15:01, 187 at 16:00:18, 188 at 17:00:15, 189/190 at 20:11.

**So more frequent planning mainly moves STP's entry earlier within the same visit.** It does not move it before the visit.

## 4. Plans that stay live after their premise has gone
- **Zone break.**
  - All 55 hourly breaks were preceded by a 5-minute close at least 3 pips beyond the edge, a median 30 minutes earlier.
  - But 34% of such hours closed back inside, so a 5-minute version would break zones the approved rule keeps.
  - The executor already refuses any entry at or beyond the zone-break price on every tick (FC-07).
- **Broken to invalidated:** exactly 3 hours in all 21 cases, by design. 25 failed breakouts were restored.
- **4h structure break:** the first 5-minute close beyond it came up to 3h55m before the 4h close, by design.
- **Destinations:** 69 completions and 50 "destination reached before entry" endings were already caught on 5-minute candles or ticks.
- **Side finding (separate from cadence):** the 00:00 re-plan runs without the new day's daily pivot and previous-day levels. The records for 16 and 18 Dec show these appearing only from the 01:00 plan. So the first hour of each day is planned on an incomplete level map. An evaluation at 00:05 or 00:15 would pick them up.

## 5. Churn and conflicts
**Today, hourly, since 24 Nov:**
- **Plan to plan:** between one hourly plan and the next for the same direction, the zone stayed the same or overlapped in 154 of 417 SELL pairs and 115 of 393 BUY pairs. A different zone, appearing or disappearing accounts for most of the rest.
- **Events:** 180 created, 116 supported, 89 changed, 5 superseded, 25 duplicates withheld.
- **Lifetimes:** median 120 minutes; 61 of 177 ended within an hour.
- **Re-issue loop:** after "destination reached before entry", 34 of 50 were re-issued in the same direction on an overlapping zone within 6 hours (median 58 minutes). Examples: 180→181→182, 161→162→163.
- **Parallel plans:** 50 were created while an overlapping same-direction plan with a different identity was still live (for example 191 over 189).
- **Both directions on one zone** were created in the same analysis 20 times (5 since 14 Dec).

**17 Dec 14:00–17:00 every 5 minutes (offline):** the SELL plan went 12775.7 → 12726.7 → none (D-1) → 12726.7 → none → 12740.7 → 12775.7. The BUY plan changed in a similar way.

**What would drive extra churn at 5 or 15 minutes:**
1. Zone choice follows price, so every zone price crosses becomes NEAR and is added. A re-plan never removes what it added.
2. D-1 switches on and off from one 5-minute candle to the next. After "destination reached before entry" the plan is INVALIDATED, so the duplicate rule does not apply and it is re-issued.
3. TD projection and session-so-far levels change destinations, producing "changed" events and new executor versions.
4. A zone containing price qualifies for both BUY and SELL.

**Safeguards that would hold:**
- identity on fixed levels, with overlap leading to an in-place update;
- the fixed published structure break;
- hourly test keys.

**Gaps that already exist hourly and would become more frequent:**
- nothing stops a re-issue after "destination reached before entry";
- visit keys belong to each plan's lineage, so a re-issued or parallel plan gets a fresh first trade in the same physical visit. Only the account-wide one-each-way rule would then stop a second trade (inference).

## 6. Options (design only)
- **A. Keep hourly.** No extra churn. Publication stays a median 40–55 minutes into visits.
- **B. Same hourly structure, planning on each finished 15- or 5-minute candle; all hourly-close and 4h rules unchanged.**
  - Change: the gate at `opportunities.py:374`. The rest already exists.
  - Publication: within one step of the visit start.
  - Invalidation: unchanged. Churn: higher.
  - 15 minutes has a third of 5 minutes' exposure to D-1 switching, and matches the 15-minute TD bars.
  - Needs planning rules from you, not gates. For example: intra-hour runs only add plans not already live, with updates and supersessions kept on the hour; and treat "destination reached before entry" like a duplicate.
- **C. Structure from the forming hour.** Changes the meaning of D-05, D-20, D-25 and D-36, and swings would flicker. **Not supported.**
- **D. Re-plan on events**, the closest to D-21's wording:
  - a finished 5-minute candle first touches a zone in the last hourly level map;
  - a plan ends between hours;
  - the daily candle is stored after midnight.

  It publishes at the start of the visit with fewer runs than B at 5 minutes. Churn at those moments is as in B.

**None of B, C or D adds a directional authority, a confirmation, a credibility attribute or an execution gate.** They reuse the same planning function. Their real effect is an earlier entry within the same visit, because the executor enters on the next tick.

## 7. Decisions for the owner
1. Amend D-36 A? If so, choose 15-minute (B15), 5-minute (B5) or event-based (D).
2. Intra-hour runs: add only, or also update and supersede?
3. Withhold re-issue after "destination reached before entry"?
4. One STP trade per physical visit across lineages? This relates to defect register Q3.
5. Confirm that the hourly-close and 4h-close rules stay unchanged.
6. Separately: re-plan after the day's candle and levels are available at midnight.

## Limits
- 24 Nov–18 Dec. Visits measured to 5-minute precision.
- Times when session levels and hourly swings became available are approximate.
- The offline planner spot checks cover 7 recommendations on 15–17 Dec.
- Descriptive only; no profit figures.
