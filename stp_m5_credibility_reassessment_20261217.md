# Could STP reassess its own hourly plans on every completed M5 candle? (17 Dec 2026, research and design only)

**Owner, 17 Dec:** "Investigate whether STP itself could reassess the directional credibility of its existing hourly structural plans on every completed M5 candle, without recalculating their entry zones, destinations or structural invalidation levels… Use existing live records… This is research and design only."

**Scope:** read-only. No pytest, replay, profit calculation, configuration or stake change.

**Data:**
- 28 recommendations (161–188) and 11 STP trades since zone entry went live on 14 Dec.
- 87 recommendations from 24 Nov–17 Dec as a wider descriptive set.

**Files:** `/tmp/claude-1000/s/536116664223/scratchpad/stp_m5_credibility/`. Key claims were checked against the code and the records:
- `AUTHORISING` (`trading/stp_zone_entry.py:76`);
- the 5-minute checks (`planner/opportunities.py:163-179`);
- design H09;
- the 185/186 lifecycle (`recommendations.jsonl` lines 2250–2283).

## 1. How STP makes a plan actionable today
- **Hourly.** A plan is issued when a qualifying zone is near or plausible, a destination exists and its primary is not already reached (D-1). It starts as WAITING, becomes ACTIVE on zone contact, and turns BROKEN on an hourly close at least 3 pips beyond the far edge. It is restored on a failed breakout (OD-07/OD-31), then COMPLETED, INVALIDATED or SUPERSEDED.
- **Only WAITING and ACTIVE authorise** (`stp_zone_entry.py:76`).
- **What STP checks on each completed M5 candle today:** only zone activation and the destination (COMPLETED, or INVALIDATED "destination reached before entry"), plus "ambiguous" and "in zone at creation" records.
- **Every edge reading is hourly:** test counts (D-25), wick sweep, close beyond the far edge by less than 3 pips, reclaim, break, failed breakout. Only the break and its restoration change whether a plan authorises.
  - Sweeps, closes beyond and reclaims are "recorded only" by your decisions: SR D-24 A ("Record wick sweeps, completed breaks and reclaims. Not mandatory filters yet.") and integration design H09.
  - The rev 3 design removed a phase model (approaching, in zone, overshoot, rejection attempt, reclaim) as "analysis, not coordination".
- **At the tick, an entry needs all of these:** the status authorises; the executable price is inside the zone; the visit key is unused; strategic validity passes (the tracker's rules caught up, FC-07, the OD-Z4 band exception); and no opposite plan is eligible on the same tick (OD-Z5).
- **The bounce confirmation removed on 14 Dec** was the other strategies' rejection watcher, which STP ran a copy of (`strategies/stp_structural/strategy.py:5-10`). Defect D2: "85 of 130 live ideas were refused 'at the trigger'… In 83 of them price was already beyond the zone." That fits your reading: the aim was to remove the borrowed strategy condition, not STP's reading of its own levels.

**So STP already interprets price at its own levels, but on the hour and mostly as records.**

## 2. What STP already has for an M5 reassessment (nothing recomputed)
Every number an M5 reading needs already exists on the plan:
- far and near edges;
- the zone-break price (far edge ± 3 pips);
- the 3-pip touch/clear tolerance;
- the visit (the executor's M5 departure rule);
- the primary and intermediate destinations.

The logic exists too, mostly hourly today: sweep, close beyond, reclaim, break, failed breakout, restoration, D-25 tests.

Projection (TD/TDST, DeMark, reversal extent) is computed only at the hourly plan. Using it per M5 candle would need recomputation, so it is left out.

## 3. What the live records show

### 185 SELL and 186 BUY
STP's own lifecycle records were identical, mirror for mirror, until 15:55: created, in zone at creation 15:00:07, ambiguous 15:05, active 15:10, 186 completed 15:55, 185 broken 16:00.

Readings from the plans' own levels on M5 (times are candle closes; prices 127xx.x; zone 12726.7–12734.8, SELL zone break 12737.8, BUY zone break 12723.7):

| Close | Toward 185 SELL | Toward 186 BUY | Executable price inside? |
|---|---|---|---|
| 14:25–14:35 | top edge swept, closed back inside ×3 (against the SELL) | – | both |
| 14:45–14:50 | – | bottom edge swept to a new visit low 12720.2, closed back inside (against the BUY) | both |
| **15:00/15:01 entries** | | | |
| 15:05 | – | close 1.3 below the bottom edge; visit low re-tested and held | buy only |
| 15:15 | **close 38.9, beyond its zone break** | – | neither |
| 15:20 | back inside | – | both |
| 15:25–15:30 | – | closes below the bottom edge | buy only at 15:30 |
| 15:35, 15:45 | – | visit low re-tested and held | 15:45 buy only |
| 15:55 | beyond its zone break; new visit high | – | neither |

- **A credibility reading built only from STP's own levels** (sketch in §4; rules written after seeing 17 Dec, so post hoc):
  - at the 15:00 entries it read **186 (the winner) as DETERIORATING** and **185 as UNRESOLVED**, the wrong way round;
  - it first separated them correctly at 15:15, with neither executable price inside the zone, then reverted at 15:20;
  - the separation became lasting only at 15:50–15:55, when price was leaving the zone.
- Mirror events favoured opposite plans within 5–10 minutes: a contested zone, as the M5 and tick reports also found.

### All 11 STP trades since 14 Dec
- **The reading at entry:** UNRESOLVED 7, DETERIORATING 3 (including the winner 186), CONTRADICTED 1 (177 at 10:52; that plan later completed). It did not separate the two winners from the losers.
- **After entry:** CONTRADICTED came at or just after the broker stop in four losers (177, 184, 187, 188). Only 185 had a useful lead, 35 minutes. The broker stop sits at the zone break plus a buffer, so an M5 warning rarely comes before it.

### Counts, 24 Nov–17 Dec
Each event is counted at its first occurrence per recommendation after publication. The columns show which came first: the primary destination, or an hourly close beyond the zone break. Descriptive only.

**Base rate:** of resolved, visited plans, **28% reached the destination first** (17 destination, 43 break).

| M5 event at the plan's own levels | n | Destination / break / neither | Destination share | Executable price inside at that close |
|---|---|---|---|---|
| Far edge swept, closed back inside | 62 | 9 / 29 / 24 | 24% | 55 |
| Close beyond the far edge (under 3 pips) | 60 | 5 / 37 / 18 | 12% | 12 |
| M5 close at or beyond the zone break | 58 | 3 / 41 / 14 | 7% | 1 |
| New visit extreme beyond the far edge | 56 | 5 / 37 / 14 | 12% | 24 |
| **Visit extreme re-tested and held** | 63 | 5 / 29 / 29 | **15%** | 34 |
| Close beyond the near edge, the plan's way | 86 | 15 / 15 / 56 | 50% | **0** |

- **Against-plan events go with the later hourly break.** This is partly mechanical, because price is already nearer the zone break. A first M5 close beyond the zone break was followed by an hourly break in the same hour in 37 of 57 cases, a median 25 minutes earlier.
- **The natural "credible" event, the visit extreme re-tested and held, did not come before the destination more often than the base rate.**
- **The only favourable event above the base rate,** a close beyond the near edge, **never occurred with the executable price inside the zone.** It means price has already left.
- **The sketch reading changed state 730 times over 87 plans,** about 1.1 changes per live hour, half of them within 10 minutes of the previous change.

## 4. Design sketch (research only; not proposed for build)
- **What it is:** a `credibility` attribute on each live recommendation, written by the tracker in its existing M5 step beside activation. It reads only the plan's fixed numbers and never recomputes the zone, destinations or invalidation.
- **Scope:** one zone visit, resetting on each new visit. Opposing plans on one zone read one shared visit record as mirror images.
- **Values:**
  - UNRESOLVED: in the zone, no event.
  - HELD: the visit extreme beyond the far edge re-tested and held, or the far edge swept and closed back inside.
  - PROGRESSING: after HELD, a close beyond the near edge the plan's way.
  - DETERIORATING: a new visit extreme beyond the far edge, or a close beyond it by less than 3 pips.
  - CONTRADICTED: an M5 close at or beyond the plan's own zone-break price (the hourly break rule read on M5).
- **Hysteresis:** a value changes only on an opposing event. CONTRADICTED clears only on a close back inside, the M5 mirror of OD-31. On these records that is not enough: a minimum dwell time or an hourly-only effect would also be needed.
- **No new authority:** it uses only STP's own levels and rules. There are no indicators, no voting, and no Market Analyser.

**How it could be used:**

| Use | What it is | Effect on entry rules | On these records |
|---|---|---|---|
| Record and display only | the D-24 A pattern (like Q2-B) | none | harmless; adds explanation |
| Manage open STP trades on CONTRADICTED | management | none | mostly coincides with the broker stop; 185 would have been 35 minutes earlier |
| Withhold new entries while CONTRADICTED or DETERIORATING | deterioration control, BROKEN's logic on M5 | changes entry rules and amends D-24 A / H09 | would also have withheld returns that later held (177 at 10:52) |
| Wait for HELD or PROGRESSING before entering | **a confirmation step** | changes entry rules | PROGRESSING occurs only outside the zone, so it would mean chasing |
| Choose between opposing plans at the same tick | STP's own replacement for OD-33's missing confirmation | changes entry rules (defect register Q3) | at 15:00 it would have chosen wrongly, or nothing |

**Against NMS's weaknesses:**
- one ladder of STP's own level events, so no conflicting components;
- one-candle latency, still up to 5 minutes behind ticks; turns inside a candle are missed (08:11);
- oscillation is measurable and needs dwell or hourly-only effect;
- the visit scope prevents sticky waiting.

## 5. Conclusions
1. **Architecturally it fits.** STP could keep an M5 credibility reading of its own plans from its own fixed levels, with no recalculation, no second directional authority, and no dependence on other strategies or the Market Analyser.
2. **It does not settle 15:00.** On STP's own levels the market was contested at entry. The reading at entry would have favoured the wrong plan, and it did not separate winners from losers across the 11 trades.
3. **Its evidence is about deterioration.** Against-plan events go with later breaks, and the "held" event has no measured advantage. The favourable event appears only once price has left the zone.
4. **The defensible uses are recording and management.** Any use for entry is either deterioration control (a change to STP entry rules and to the "recorded only" decisions) or a confirmation step.

## 6. Decisions for the owner
1. **Purpose:** record and display only, management of open STP trades, deterioration control of new entries, or choosing between opposing plans? Only the first two leave entry rules untouched.
2. If entry use is wanted: is "CONTRADICTED stops authorising until the next hourly decision" acceptable as STP's own status logic? It would amend D-24 A and H09.
3. Should HELD or PROGRESSING ever authorise? In substance that is a confirmation step.
4. One shared visit record for opposing plans: is this the answer to defect register Q3, or separate from it?
5. Relation to the pending Q2 (Q2-B, Q2-D + R3-3): combine or keep separate?
6. Narrow zones (0.5–2 pips) cannot be assessed: exempt them?

## Limits
- 28 recommendations and 11 trades since zone entry; 185/186 is one contested visit.
- The sketch rules were written after seeing 17 Dec.
- Events are first occurrences per plan and not independent.
- "Which came first" does not control for the distance to the destination versus the zone break.
- No profit or replay figures; trade results are from the trade records.
