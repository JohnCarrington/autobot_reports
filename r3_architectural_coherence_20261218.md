# R3: Why the Market Analyser, the Market Regime and STP disagree (18 Dec 2026)

**Scope:** read-only and design-only.
- No code, setting, service or build-queue item was touched.
- No replay or test run.
- The production code read is `efc7754`. The coherence branch was read with `git show` only.

**Owner's brief:** establish each component's intended responsibility and authority; explain today's conflicts; say whether the existing architecture coherence work resolves them. Do not introduce another directional authority.

Terms follow the master architecture roadmap (`autobot_master_architecture_roadmap.md` §3):
- **C1** is Market Intelligence (Market Context and Regime).
- **C2** is the Market Analyser.
- **C3** is STP.
- **C4** is admission.

## 1. The three components: inputs, timeframe, question, approved authority

| | C1 Market Context / Regime | C2 Market Analyser | C3 STP (planner + STP structural) |
|---|---|---|---|
| **Code** | `analyser/context.py`, `context_hourly.py`, `journey.py`, `regime.py`; hourly classifier `structure_watch/classify.py` | `analyser/market_state.py`, `states.py`, `features.py` | `planner/*`, `trading/stp_zone_entry.py`, `strategies/stp_structural/` |
| **Inputs** | the 4-hour direction and condition **from STP's own code** (`planner/assess.py` via `context.py:384–398`, P1-D3: "context only"); the planner's zone map (`planner/zones.py`); hourly swings (`planner/structure.py swings`, `turning_candles_each_side = 3`); 5-minute closes for confirmation (2 in a row) | 5-minute candles, Bollinger bands, EMAs, levels. **No hourly input**: `ANALYSER_USES_HOURLY` is an inert line (P1-D7) | 4-hour and hourly structure, indicators and the zone map |
| **Re-evaluated** | every 5-minute close | every 5-minute close | hourly (the cadence build, approved, adds 15-minute add-only evaluation) |
| **Question it answers** | *Where are we in the hourly/4-hour journey?* Origin, destination, arrival, rejection, continuation; regime TREND / AT BARRIER / REVERSAL RISK / CORRECTION / RANGING | *What is the 5-minute market doing now?* Trend, emerging trend, consolidation, ranging, possible reversal, with direction and trend proof | *Which structural zone offers a trade, which way, to what destination, invalidated where?* |
| **Approved authority** | Admission of the **rejection group** (Phase 4, P4-D1..D7, 8 Dec) and their structural management (Phases 5–6). Not over continuation (C-1 / P-TREND-IND, 9 Dec; D-A (i) re-confirmed 15 Dec). Not over STP or the tick strategies (P-STP-IND, 8 Dec; 11 Dec) | The state table (DESIGN 2.2) for every candle strategy except STP and the session/bounce group. Independent of C1 by decision (P1-D4: "hourly corrections decided by hourly structure, independent of the analyser") | **Its own trades only.** No authority over others (CF-03, 7 Dec; PD-03, 8 Dec: STP authority and C2 alignment stay off). Exempt from rule 12 both ways (D-10) |
| **Roadmap ownership** (§3, O-1/O-2 approved 15 Dec) | owns the wider structure and the journey | owns the current state on the trading timescale | owns turning locations and zones, for STP structural only |

**Conclusion of §1:**
- The responsibilities are **already defined and approved**, by timeframe and by consumer.
- The roadmap's ground rule is "no new governing component" (§2).
- C1 and C3 are **not independent readers.** C1 takes its 4-hour direction, its condition and its zones from STP's own code. On the 4-hour, there is one source.

## 2. Which strategy obeys which component (production `efc7754`)

| Strategy | C2 state table | C1 regime admission | C3 | Opposite-position rule (safety) |
|---|---|---|---|---|
| Slow grind, breakout, EMA pullback (continuation) | **yes** (`strategies/common.py:92–99`, applied at `:566–573`) | **no**, exempt by TSI (`common.py:136–139`, `:152–153`; P-TREND-IND) | no | yes (`safety/rules.py:255–262`) |
| Level reversal, range trade (rejection group) | yes; in RANGING the regime replaces it (RT-1, `common.py:602–`) | **yes** (`common.py:142–158` → `analyser/regime.py:356–404`, A-1..A-4) | no | yes |
| LSR, Momentum (tick) | no ("not applied (tick strategy)", `trading/engine.py:1079`) | no (`INDEPENDENT_OF_MARKET_INTELLIGENCE`, `common.py:126`) | no | yes |
| STP structural | no (`common.py:112`: every state, either way) | no (`common.py:126`, P-STP-IND) | **itself** (`trading/stp_zone_entry.py`) | **exempt both ways** (`safety/rules.py:258–260`, D-10) |
| C2 alignment (STP over others) | – | – | `trading/engine.py:528`, only with `STP_AUTHORISES_ENTRIES` (**off**, PD-03) | – |

**The admission rule in TREND:**
- In TREND or CORRECTION the regime admits everything: A-4, `regime.py:404`, "nothing changes in a trend".
- So C1 constrains the rejection group only in RANGING, AT BARRIER and REVERSAL RISK.

## 3. Today's conflicts and their root causes

Some disagreement is **legitimate**: the components answer different questions on different timeframes, as designed. Some is a **design gap**: a design leaves a contradiction unresolved, or a component is inconsistent with itself. No **implementation defect** was found. Every reading below is what the code is designed to produce.

### 3.1 The 4-hour picture: all three agreed

- STP's recommendations 202 and 203 (10:00) both carry `dominant_direction BEARISH` and `condition CORRECTION_ACTIVE`. The evidence: 4-hour lower highs and lows 12863.3/12711.6, and the EMA stack down.
- C1 published the same reading: `h4_condition CORRECTION_ACTIVE`, the hourly up journey "against" the 4-hour.
- So the day was a 4-hour down trend in an up correction. Nobody disagreed about it.

### 3.2 C2 "trend down" 08:00–10:50 against C1 RANGING, then TREND up

| Cause | Classification | Evidence |
|---|---|---|
| C2 proved a trend from one news leg (provisional one-way proof). ST-2 held it after the consolidation reading passed at 09:30. P-2 (live) keeps ST-2 for proved trends, and this one counted as proved | **Design gap in C2** (known: `trade_authorisation_investigation_20261218.md` §2; roadmap G-8, RC-7) | `state_changes.jsonl` 08:00 "the rejection became a trend: a bounce failed under the 21 EMA" |
| A 5-minute down leg inside an hourly range | **Legitimate** (different timeframe) | C1 RANGING 07:55 with range top tests at 08:05, 08:35 and 09:35 |
| The continuation strategy (slow grind) saw only C2. C1's A-1 refusal ("moves within the range are not a trend") was bypassed by TSI | **Design gap in the gate map (§2)**. Corrected for RANGING by approved A (`SLOW_GRIND_RANGING_REFUSAL`) | 08:21 slow grind SELL; A-1 text `regime.py:368–370` |

In this window C1 and C2 did not cause **opposite** trades: both led to sells. The harm was that the continuation reading was trusted over the range reading.

### 3.3 C1 flipped RANGING → TREND up at 09:55: a contradiction inside C1

1. **Hourly swings need 3 finished hourly candles on each side.**
   - The 06:00 hourly high of 12817.7 became a confirmed swing high only when the 09:00 hourly candle finished.
   - At that point C1 read "higher highs and higher lows: swing highs 12803.2 then 12817.7, swing lows 12711.6 then 12759.8" and declared TREND up (`context_changes.jsonl` 09:55).
2. **C1's own journey layer had recorded that very high as a rejected destination** at 07:20 (REVERSAL RISK, "rejected at Major 12810.5–12817.2").
3. **The flip coincided with the 09:50–10:00 spike, but the spike did not cause it.**
   - Phase 5 then closed two sells at the spike top (10:00:07, "the range's top gave way (TREND up)").
   - Price was back at 12777 by 10:20.
4. **Classification: design gap in C1.**
   - The hourly structure classifier does not use the journey's rejection memory.
   - So a high rejected three hours earlier is promoted to "higher high" evidence.
   - The H-3 failed-extreme rule (`context_hourly.py:170–189`) covers failed range breakouts, not rejected destinations.
5. **C2 still said trend down until 10:50**, so C1 and C2 were in opposite directions for 55 minutes. That is legitimate by timeframe, but neither knows the other's reading (P1-D4).

### 3.4 C2 flipped emerging up/down four times, 13:10–14:00

- **Cause:** rejections at levels both ways in a two-way range. The state machine moves directly from one emerging direction to the other.
- **Classification:** known design limitation. Range days are read "emerging trend" 59 % of the time (RC-7; roadmap G-8, "accept").

### 3.5 C1 flipped six times between TREND up, REVERSAL RISK and CORRECTION, 15:15–16:30

1. **Two 5-minute closes in a row decide each move.**
   - The hourly up trend's protecting swing low is 12773.5.
   - It was broken by 2 completed 5-minute closes (15:25, 16:10) and "failed back" by 2 closes (15:15, 15:55, 16:25). This is `structure_watch/classify.py:9–10`, `:227`, `:259`.
2. **The 2-close rule is approved:** owner decision 1, 6 Dec, option A.
3. **The level sat inside a Major zone.** The swing low 12773.5 lies inside the down journey's own destination zone, daily pivot 12765.1–12776.2. Price dwelling inside that zone toggled the structure each time.
4. **Classification: design gap in C1.** There is no hysteresis when the deciding level lies inside a Major zone. Each flip also starts a new journey, so destinations and arrivals churn.
5. **C1 never called the 13:40–15:45 decline a down trend.** It read REVERSAL RISK, meaning the up journey had been rejected at its destination. That is its design: the hourly structure stays up until the protecting swing breaks. It is legitimate by timeframe.

### 3.6 STP BUY and SELL on the identical zone at 01:00, 10:00 and 15:00

1. **It is not a directional disagreement inside STP.**
   - Recommendations 202 and 203 have the same dominant direction, condition and evidence.
   - Their `selection_reason` is "Major zone … **containing price**".
   - Their `expected_movement` values are opposite conditional scenarios: "UP into resistance, then DOWN" (SELL, corrective reversal) and "DOWN into support, then UP" (BUY, countertrend reversal).
2. **The cause is a zone selected while price is inside it.** STP cannot tell resistance from support, so it publishes both. That is the approved alternatives / bidirectional design (OD-33, `STP_BIDIRECTIONAL`).
3. **The harm happens at execution.** The zone-entry executor trades whichever side's edge is touched, and both if both are touched: 10:43 BUY 203, then 13:48 SELL 202 while the BUY was still open.
4. **This is R4's subject.** It is noted here only to state that C3's **assessment** is coherent, while its **publication rule** creates the contradiction.

### 3.7 Cross-component: who had the information, and who used it

| Entry | C1 said | C3 said | C2 said | Strategy obeyed |
|---|---|---|---|---|
| 06:10 breakout BUY | AT BARRIER up, at Major 12810.5–12817.2 | SELL zone 197 at the same zone | emerging up | C2 (TSI exempted C1) |
| 08:21 slow grind SELL | RANGING | BUY zone 201 below (from 09:00) | trend down | C2 |
| 12:01 level reversal SELL | TREND up, 17 pips to destination | – | emerging down | C2 + C1, which admits in TREND (A-4) |
| 15:36 slow grind SELL | REVERSAL RISK; the down journey **ARRIVED** at the daily pivot | BUY zone 205 = the same pivot zone | trend down | C2 (TSI) |
| 15:36 STP BUY | (same) | (same) | (same) | C3 |

**Pattern:**
- C1 and C3 share the 4-hour reading and the zone map, and on **location** they agreed every time.
- The contradictions came from strategies that read **only C2**:
  - continuation strategies, through TSI;
  - the tick strategies, which read nothing;
  - plus C1's own rule that a regime in TREND or CORRECTION constrains nobody (A-4).
- The information to avoid the 06:10 and 15:36 contradictions was already computed (arrival at the destination) and recorded in each idea's `opportunity_context`. The gate map simply does not route it to the strategy that made the entry.

## 4. Does the existing architecture coherence work resolve these conflicts?

**What it is:** branch `impl/architecture-coherence`. Commit 3ea6416 is the code; a038d84 the report; db210c4 the owner's decisions. It is based on `6e50e66` (3 Dec).

**What it does:**
- It makes **STP's phase** (HEALTHY / APPROACHING / DESTINATION_REACHED / EXHAUSTED / CORRECTING) "one coherent STP market assessment for all strategies" (CL-2).
- It enforces that phase through **C2 alignment** (`stp/alignment.py`, C-5), which suspends with-trend entries by the phase and per-trade room.
- It ties the trend-day exemption to the phase (C-6).
- It is explicitly **out of scope**: analyser rule changes, strategy changes, exits.

| Today's conflict | Would it resolve it? | Why |
|---|---|---|
| §3.2 C2 one-leg trend in a range | **No** | Analyser rules are out of scope. Phase admission would act only through C2 alignment, which needs `STP_AUTHORISES_ENTRIES` (off, PD-03) |
| §3.3 C1 promotes a rejected high | **No** | C1 (Market Context, 8 Dec) did not exist on 6e50e66. Its DESTINATION_REACHED (CL-1) and held destination (D-2 B) are concepts C1 now **already implements** as AT BARRIER / REVERSAL RISK and the journey's held destination |
| §3.4, §3.5 flip-flops | **No** | Not addressed (C2 and the hourly classifier untouched) |
| §3.6 STP opposite scenarios on one zone | **No** | The phase is per market, not per zone. The alternatives design (OD-33) and zone entry (14 Dec) came later |
| §3.7 continuation into C1's arrived destination | **Only by making STP the authority over other strategies** | That is the directional authority PD-03 / P-STP-IND (8 Dec) declined and the owner's brief now excludes |

**Is its approval still current?**
- **D-1..D-7** were approved on 4 Dec.
- On 5 Dec the owner decided **not to activate** (PD-1..PD-5) and suspended the work. It is to be revisited when the trend-termination investigation has a credible method. The owner has not declared that condition met.
- Its architectural premise, STP as the global assessment enforced through C2, has since been **set aside by PD-03 and P-STP-IND** (8 Dec).
- The roadmap records it as ND-04, "preserved, not activated".
- It is built on a base that predates C1, Phases 4–6, TSI, the tick strategies and STP zone entry. It would need re-design, not re-activation.

**Verdict:** the coherence work does not resolve today's conflicts. Activating it would introduce the directional authority the owner has excluded. Its useful ideas are already live inside C1:
- a held destination per impulse;
- destination reached as distinct from exhaustion;
- every decision carrying the assessment it used, which C-7 proposed and `opportunity_context` now provides.

## 5. Recommended responsibility and authority model (options for approval; no new authority)

**Principle (already approved, restated):**
- C1 owns **location and structure**: where price is relative to the journey, barriers and range edges.
- C2 owns **5-minute timing and state**.
- C3 owns **STP's own trades**.

Coherence should come from **routing facts C1 already computes to the decisions that need them**, and from making each component **consistent with itself**. It should not come from a ranking of directional opinions.

| Option | What it means | Component | Reopens | Recommendation |
|---|---|---|---|---|
| **O-1 Location facts reach every opening decision** | C1's **arrival/rejection facts** (journey ARRIVED or REJECTED at a destination, range edges) are consulted by every strategy that opens a trade, not only the rejection group. Those facts are AT BARRIER / REVERSAL RISK, `arrived_before_entry`, travelled and remaining. C1 gives no direction, only location facts. Approved A and B already do this for breakout and with-journey rejections. The gaps today: slow grind outside RANGING (15:36), A-4 in TREND (12:01), the tick strategies | C4 | C-1 / P-TREND-IND for the remaining cases; the 11 Dec tick-strategy independence; A-4 | **Recommend, as a design study.** Today's §3.7 entries are the evidence |
| **O-2 C1 self-consistency** | (a) A swing extreme that the journey layer has recorded as a **rejected destination** is not counted as a higher high or lower low until price breaks it again: the H-3 principle extended. (b) Hysteresis when the deciding swing lies **inside a Major zone**: the break or failure counts at the zone's far edge, or after a dwell, not at the swing price | C1 | owner decision 1 (6 Dec, two closes) for (b) | **Recommend, as a design study** (§3.3, §3.5 are the evidence; no replay totals) |
| **O-3 C2 trend proof inside a C1 range** | C2 stays a 5-minute reader (P1-D4). It is not told the regime, but the trend proof's known weakness (one news leg; ST-2) is handled under the existing analyser route (W-1 / AN items) | C2 | none | Keep on the existing analyser route; no new coupling |
| **O-4 STP publication** | A zone selected because it **contains price** publishes both scenarios. Whether to publish only the side indicated by the 4-hour dominant direction, or to wait until price leaves the zone, is R4's decision | C3 | OD-33 | Defer to R4 |
| **O-5 Close ND-04** | Record the architecture coherence branch as **superseded**: by C1 (Phases 1–3) for the held destination and destination-reached concepts, and by PD-03 / P-STP-IND for the STP-authority route. It is kept on its branch for reference | governance | PD-1..PD-5 | **Recommend** (owner decision; register and roadmap entry) |
| O-6 (not recommended) | Rank C1 over C2 (or the reverse) for direction | – | – | **Not recommended**: it creates the directional authority the brief excludes |

## 6. Open questions for the owner

1. **O-1 scope:** should location facts reach the **tick strategies** (LSR, Momentum) too? Their independence was decided on 11 Dec.
2. **O-1, A-4:** should C1 in TREND or CORRECTION constrain a rejection trade **against** an under-way journey well short of its destination (the 12:01 case), or is that left to C2's state?
3. **O-2 (b):** is reopening decision 1 of 6 Dec (two closes) acceptable when the swing lies inside a Major zone only?
4. **O-5:** formally supersede ND-04, or keep it pending the termination investigation as now?
5. **Evidence standard:** is today's single day enough to start the O-1 and O-2 design studies, or should they wait for more live examples? Per CF-05 the live demo is the judge, so no replay totals would be offered.
