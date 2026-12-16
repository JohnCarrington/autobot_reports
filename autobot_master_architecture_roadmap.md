# AutoBot: master architecture and implementation roadmap

**Maintained file.** It maps what AutoBot already has, what the owner has approved, what is built, what is still being
researched, and what is missing, against one architecture. It is updated as each scheduled investigation reports
(section 9).

- **Created:** Tuesday 15 December 2026, about 17:05 UTC. **Revised 17:30 UTC: research priority (section 8.2).**
- **Production at creation:** `5b5019e`, PID 2229529 (owner's restart 08:54:37 UTC 15 Dec). Configuration as in the
  functional matrix, section 2.
- **Nature:** an architecture and planning document. It changes no code, setting or service. It approves nothing itself; the owner's decisions on it are recorded in section 10 (O-1, O-2 approved 15 Dec).
  Every item it lists keeps the status its own decision record gives it. Where this file and a decision record
  disagree, the decision record wins.
- **Companion files:**
  - `autobot_functional_configuration_matrix.md`: the definitive record of approved, implemented, deployed, enabled
    and operational status (GOV-01). The status codes A/I/D/E/O below are the matrix's.
  - `market_intelligence_decision_register.md`: the decisions.
  - `market_intelligence_roadmap.md`: the Phase 1–6 programme (complete and live). This file is the level above it.
- **Terminology:** "the broker", "external analyst", "reference forecast" (governance rule 7).

---

## 1. Objective and the five questions

**Owner's objective (15 Dec 2026):** AutoBot must identify and exploit the **next** market opportunity, rather than
continue trading the previous one.

At any moment of the trading day, AutoBot should be able to answer five questions:

| # | Question | Short name |
|---|---|---|
| Q1 | Where is price most likely to travel next? | Direction and destination |
| Q2 | How much of that movement remains? | Remaining travel |
| Q3 | Where is the best entry location? | Entry location |
| Q4 | Which existing strategy is best suited to exploit it? | Strategy selection |
| Q5 | What would invalidate the opportunity? | Invalidation |

Section 4 shows, for each question, which existing component answers it today, how strong the evidence is, and what
is missing.

## 2. Ground rules carried into this roadmap

These are existing owner decisions. The roadmap is built inside them. It does not reopen any of them.

| Rule | Source | Effect on the roadmap |
|---|---|---|
| Keep the existing machinery; no new governing component; no wholesale redesign | MI programme rules (8 Dec); owner brief 15 Dec | Every research result is mapped to an **existing** component. No new decision-maker is proposed |
| Every capability must be used in a named trading decision; no permanent observe-only or shadow stage | PD-08 (8 Dec) | Each roadmap item names the decision that would use it |
| The live demo is the judge; replays only check that code does what was said, on named trades | CF-05 (16 Nov); HT-12 | No item is justified by replay totals unless the owner asked for them |
| No predictive exhaustion rule; exhaustion is used only through confirmed structure | P6-D3 (8 Dec); Research 6 (4 Dec) | Exhaustion may inform admission only through confirmed events, unless new evidence leads the owner to amend P6-D3 |
| Continuation strategies stay independent of Market Intelligence | C-1 / P-TREND-IND (9 Dec); D-A (i) re-confirmed 15 Dec | Exhaustion reaches continuation strategies through the 5-minute analyser, not through the regime |
| STP structural is an independent strategy; STP has no authority over other strategies; C2 stays off | P-STP-IND (8 Dec); PD-03 (8 Dec) | STP's view of the next opportunity is used by STP structural only |
| Architecture coherence (STP phase, turning areas, phase admission) preserved, not activated | PD-1..PD-5 (5 Dec) | Revisited only when the trend-termination investigation has a credible method |
| STP historical-performance research is closed; STP stays | Owner, 14 Dec | No further STP accuracy studies. STP work is functional only (Bi, zone entry) |
| A rollback is not a withdrawal; approved decisions are not reopened without new evidence and the owner's approval | Governance rules 5 and 6 | Approved-but-off controls stay listed as such |
| Retain every approved safety control | Owner brief 15 Dec; matrix 3.2 | Rule 12, the safety rules, hours, news, ladder, rule 3, MN-1 and D-MI-1 are untouched by every item here |
| No lengthy replays in trading hours; heavy runs only when the market is closed | 1 Dec stall (HT-02); owner, 15 Dec | The schedule in section 8 respects it |

## 3. The architecture: six components and what each owns

The six components already exist. This section fixes **who owns which answer**, so that a research result has exactly
one place to go.

| # | Component | Owns (answers) | Does not own | Code (production) | Consumers today |
|---|---|---|---|---|---|
| C1 | **Market Intelligence** (Market Context, Phases 1–3) | The wider structural context: timeframe hierarchy, the 4-hour and hourly price journey (origin, destination, remaining travel, arrival, rejection, invalidation), the structural regime (TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, RANGING, UNKNOWN), range boundaries | Entry timing; per-trade exits; strategy choice | `analyser/context.py`, `analyser/journey.py`, `analyser/regime.py` (MI-01..03) | Phase 4 admission and Phase 5/6 management of the rejection strategies (range trade, level reversal) |
| C2 | **Market Analyser** (5-minute states) | The current market state and direction on the trading timescale: trend, emerging trend, consolidation, ranging, possible reversal; trend proof (maturity); slow trend (ST-1/ST-2); failed extension; post-exhaustion consolidation (when approved) | Structural destinations; strategy permissions beyond the state table | `analyser/states.py`, `analyser/features.py` (MI-00, MI-12) | The state table for every candle strategy; rule 3, rule 9, the emerging ladder |
| C3 | **Structural Trade Planner** (STP) | Anticipated turning locations, corrective opportunities, entry zones, destinations and invalidation, per recommendation, hourly | Permission for any other strategy (PD-03) | `planner/*`, `stp/*` (STP-01..14) | STP structural (zone entry) only |
| C4 | **Strategy admission** | Which strategy may trade the opportunity now: state table, direction rule, regime admission for the rejection group, RT-1/RT-3 in ranging, entry filters, rule 3 | Reading the market (it reads C1–C3) | `strategies/common.py`, `strategies/entry_filters.py` (MI-04, MI-07, MI-09, ENT rows) | Every candle strategy; tick strategies bypass it by design |
| C5 | **Strategy execution** | Precise entry timing and price: 8 EMA touch, breakout close, range edge (RT-2), level rejection, STP zone entry, tick signals | Whether the strategy is allowed | `strategies/*`, `trading/stp_zone_entry.py`, `trading/tick_strategies.py` | The broker orders, through the safety rules |
| C6 | **Trade management** | Risk and profit retention per strategy: fixed stops/TPs, locks, emerging ladder, structural management (Phase 5/6), STP's own exits, tick trails, daily and news closes | Opening trades | `trade_manager/*`, `trade_premise`, strategy exit code (MG rows) | Open positions |

**Account-wide safety** (`safety/rules.decide`, rules 1–12, size, risk, funds) sits outside the six and applies to
every order. It is not touched by this roadmap.

### 3.1 Information flow (as approved today)

```
              C1 Market Intelligence ───────────────► C4 admission (rejection group only) ──► C6 Phase 5/6 (rejection group)
                     │ (regime is timing-free)
C2 Market Analyser ──┼──────────────────────────────► C4 state table (all candle strategies) ──► C5 entries ──► C6
                     │
C3 STP planner ──────┴─► STP structural only (P-STP-IND; PD-03: no authority) ────────────────► C5 zone entry ──► C6 own exits
Tick strategies (LSR, Momentum): no C1–C4 input by design (owner, 11 Dec); safety rules and C6 own exits only
```

Two consequences matter for the objective:
- **Three readers of the market exist** (C1 regime, C2 states, C3 planner condition recipes). They are not
  duplicates by accident: each was approved for a different consumer. The roadmap does **not** add a fourth. Research
  results feed one of these three (section 6).
- **The "next opportunity" is expressed in three places** (the C1 journey destination and range edges, the C3
  recommendations, and the C2 state change itself, for example a breakout out of consolidation). No single
  component states it for all strategies, by design (PD-03, C-1). Section 7, gap G-2.

### 3.2 Market conditions the owner requires AutoBot to distinguish

| Condition | C2 Market Analyser (5 min) | C1 regime (hourly/4-hour) | C3 STP | Status of the distinction |
|---|---|---|---|---|
| **Healthy trend** | "trend" (trend proof passed; ST-1 slow trend, live since 14 Dec) | TREND | condition recipes; STP phase HEALTHY exists only in ND-04 (not active) | **Partly.** Real one-way trends often stay "emerging" (AN-RC6; 10 Dec read "trend" 13% of the time). One-way proof built (ND-01), being assessed tonight (AN-5) |
| **Pullback within a trend** | ST-2: the trend is held while the pullback holds | CORRECTION (with the journey intact) | corrective-opportunity scenarios | **Exists.** P-2 (built, off) restricts ST-2 to proved trends so it no longer hides a consolidation after a failed extension |
| **Exhaustion** | Failed extension (ST-2 pullback that did not pass the trend proof; P-2's evidence); PEC (built, off). 5-minute exhaustion calls are deliberately not wired (MG-17) | AT BARRIER; X-1 at the 4-hour destination (MI-06) | STP's EXHAUSTION recipe (zone-entry Bollinger exception, STP-13) | **Event-based only** (P6-D3). No predictive method has survived testing (Research 6; DeMark 5 Dec; termination 5–6 Dec). The projection programme tests it again, by condition |
| **Correction** | opposite "emerging trend" or "possible reversal" | CORRECTION, REVERSAL RISK | conditional corrective scenarios (6181055) | **Exists**, three readings, no conflict found in the 15 Dec investigations |
| **Consolidation / range** | consolidation, ranging | RANGING with range edges (RB-1..RB-6) | STP keeps consolidation (STP-05, inert while STP-04 off) | **Weak on the 5-minute side:** range days are read "emerging trend" 59% of the time (RC-7, AN summary). The regime handles ranges for the rejection group (RT-1) |
| **Confirmed reversal** | possible reversal → confirmed (30-pip move plus a confirmed level rejection) | transition with cause; X-2 break-even on a developing reversal | structure break; invalidation (fixed once published under Bi) | **Exists**, confirmation-based. Not a predictive signal by design |

**Prevailing trend versus next opportunity.** Today the prevailing trend is the C2 state (timing for the continuation
strategies) and the C1 regime (admission for the rejection strategies). The next opportunity is the C1 journey
(destination, rejection or continuation there), the C3 recommendation (zone, destination, invalidation) and the
range edges. They are distinct objects already. What is missing is not a component but **evidence** that any of them
predicts the next move better than chance (section 7, G-1 and G-2).

## 4. The five questions: current answer, evidence, gap

| Q | Answered today by | Evidence on quality | Gap | Roadmap items |
|---|---|---|---|---|
| Q1 Direction and destination | C1 journey destination (planner rule + 4-hour limit); C3 recommendation destinations; C2 state direction | STP direction shows **no edge** over a matched baseline; its stops and targets are no better than random distances (`stp_predictive_accuracy_20261214.md`). Projected-level families tested null unconditionally (5 Dec) | **G-1** no validated destination source | Projection programme (W-7, W-8, W-9); Bi (W-2) fixes recommendation generation, not accuracy |
| Q2 Remaining travel | C1 journey remaining travel (used in the Phase 4 destination rule) | Research 3 (4 Dec): no relationship between travel/risk at entry and outcome; no cut-off helps (closed). Termination model (6 Dec): the reversal-extent model passed at the 1-hour and 4-hour swing scales; the prospective recorder runs hourly (OB-02) | **G-3** no remaining-travel reading used by any continuation decision | Read the recorder's prospective record (no new research); projection programme stage 5 (destinations) |
| Q3 Entry location | C5: STP zone entry (STP-10); RT-2 edge entry (MI-08); Phase 4 band rule (no chasing); 8 EMA touch; breakout close | STP zone entry and RT-2 edge entry are deployed but UNVERIFIED live | **G-6** range trade location and timing not yet measured | LSR and range trade history (W-5, W-6), 16 Dec |
| Q4 Strategy selection | C4: state table, groups (continuation, rejection, independent), Phase 4, RT-1/RT-3 | Phase 4 refusals live (range trade 27); continuation group exempt (C-1); tick strategies admitted unconditionally | **G-4** LSR/Momentum use no market reading; **G-5** exhaustion reaches continuation admission only through the 5-minute state | P-2 + PEC (W-1); LSR conditional admission (W-5) |
| Q5 Invalidation | C3 published invalidation (fixed under Bi); C1 premise invalidation (Phase 5 M-rules); strategy stops | Phase 5/6 actions disconnected until D-MI-1 (live 15 Dec 08:05); first live structural action UNVERIFIED | **G-7** verification debt | Live verification stage (section 8, stage 4) |

## 5. Existing functionality mapped to the architecture

Only the rows that bear on the objective are listed. The matrix holds every row.

| Component | Live and enabled | Approved, off (by decision or by restoration) | Built, not deployed | Notes |
|---|---|---|---|---|
| C1 Market Intelligence | MI-01..03 context, journey, regime; MI-06 X-1/X-2 (D-MI-1 fixed 15 Dec) | – | ND-05 Phase 3 structural coherence (approved 28 Nov, partly superseded) | Start-up cost OI-START |
| C2 Market Analyser | MI-00 states; MI-12 ST-1/ST-2 (14 Dec) | MI-13 TEIC, MI-14 CF, MI-16 H100 (DX-04, undecided); MI-15 P2 (off by decision); MI-17 P-1 (failed acceptance, retained off) | MI-18 P-2 and MI-19 PEC (ND-10/11); ND-01 pivot trend + one-way proof | AN-1: no analyser change stacked before P-2/PEC is decided and observed |
| C3 STP | STP-01..03, STP-06..08, STP-10..13 (zone entry 14 Dec) | STP-04 authority/C2 (PD-03); STP-14 3-pip minimum width (owner, off) | STP-15 Bi (ND-12); ND-04 architecture coherence (preserved, PD-1..5); ND-03 publication entry (failed validation) | No predictive edge (14 Dec); research closed |
| C4 Admission | state table; direction rule; MI-04 Phase 4; MI-07 RT-1; MI-09 RT-3; MI-11 C-1; ENT-06 rule 3 | ENT-03/04 RSI stretch (E-5); ENT-08 EMA trend-only (E-2); ENT-09 R3/S3 (E-3); SF-08 rule 11 | – | ENT-01, ENT-10 withdrawn |
| C5 Execution | all enabled strategies (ST-01..05, 11..13); MI-08 RT-2 edge entry | ST-06..10 strategies off since R or by the LSR deployment | – | RT-2, zone entry UNVERIFIED live |
| C6 Management | MG-01/02 locks; MG-03 chronology fix; MG-07 ladder (RST-01); MG-08 Phase 5/6; MG-09 STP exits; MG-10 tick exits; MG-11..15 | – | ND-13 PR-2 (EMA pullback out of the ladder) | MG-17 (5-minute exhaustion → exit) not approved, recorded so it is not mistaken for a gap |
| Safety | SF-01..10, rule 12 (RST-01), MN-1 | SF-08 rule 11 | – | Untouched |

## 6. The workstreams mapped to one owner each

Each workstream has exactly one owning component. A successful result goes there and nowhere else.

| ID | Workstream | Owning component | Decision it would serve | A / I / D / E | Evidence so far | Tonight / next | Owner decision needed | Depends on |
|---|---|---|---|---|---|---|---|---|
| **W-1** | **P-2 and PEC** (ST-2 holds only a proved trend; after a failed extension, a rejection in the exhausted direction restarts only with its close beyond the failed extreme) | C2 Market Analyser | C4 state table: no new continuation entries in a post-exhaustion consolidation (14 Dec 19:38 EMA sell refused) | A Y / I Y (branch `analyser-exhaustion-p1-p2-20261215`) / D N / E N | P-2 passes acceptance; alone it re-admits two losing breakouts (10 Nov 09:10, 10 Dec 11:25) and refuses nothing; PEC refuses 14 Dec 19:38 and nothing else in 7 weeks | **IDEA-1** (idea-level comparison, after 20:35 UTC 15 Dec); **integrated suite** to 04:15 UTC 16 Dec | Combined P-2 + PEC deployment (AN-1; DX-17 item 3) | Integrated suite; IDEA-1 |
| **W-2** | **STP Bi** (observed-extreme reference beyond the last confirmed 4-hour swing; published invalidation fixed) | C3 STP | STP structural: recommendations issued in the hours previously refused (129 BUY + 20 SELL hours since 25 Nov) | A Y / I Y (`3480bdb`) / D N / E N | Switch off = production 160/160; on = investigation 157/160 (3 explained differences) | **Integrated suite**, then the **wired-path replays** on the integration code to 05:55 UTC 16 Dec | Deployment and activation | Integrated suite; wired-path replay with the switch on |
| **W-3** | **PR-2** (EMA pullback out of the emerging ladder, through the existing per-strategy opt-out) | C6 Trade management | Profit retention per strategy: the ladder keeps protecting breakouts and level reversals (11 protected, 2 cut) but stops cutting EMA pullback trend winners (2 protected, 6 cut) | A Y / I Y (uncommitted, frozen in the integration snapshot) / D N / E N | Named-trade check: 23 Nov 14:39, 14 Dec 11:21, 14 Dec 14:30 reach TP with the switch on | **Integrated suite**; then commit on its branch (hook = full suite, outside trading hours) | Deployment | Integrated suite |
| **W-4** | **One-way trend recognition** (ND-01: `ANALYSER_TREND_PROOF_ONE_WAY`; with `ANALYSER_PIVOT_TREND`) | C2 Market Analyser | State table: real one-way trends read "trend" sooner (10 Dec read "trend" 13% live), which also decides the ladder and rule 3 | A pivot rule questions Q1–Q4 open; one-way proof built / I Y (`5677682`, on `810ce30`) / D N / E N | Only a one-week trading comparison (`8fe8066`) | **AN-5** state-level comparison, 7 weeks, off/on, 20:31 UTC 15 Dec | Whether to proceed; Q1–Q4 of `pivot_trend_rule_prebuild_20261211.md` | **AN-1** (not stacked before P-2/PEC is decided and observed); **P-2 uses the trend proof's failure as its failed extension, so a one-way proof changes what P-2 treats as exhausted: W-4 must be tested together with W-1**; rebase from `810ce30` onto the production line |
| **W-5** | **LSR conditional admission** | C4 Strategy admission (a condition in the existing admission path, for LSR only) | Whether LSR should be refused in named market conditions (hourly regime, REVERSAL RISK, 5-minute trend, levels) | Investigation only (owner brief 15 Dec, about 16:00 UTC) | LSR is state-free by design; the 15 Dec 12:57 LSR sell opened against a 5-minute emerging trend up during REVERSAL RISK down | **LSR and range trade history run, 20:45 UTC 16 Dec** (unit `lsr-range-hist-20261215`); report to this repository | Any admission condition would amend the owner's 11 Dec decision that LSR bypasses market readings | The run; the tick-clock question D-00 (`lsr_momentum_integration_review_20261211.md` F-2) bears on 24 of the 50 research dates |
| **W-6** | **Range trade entry location and timing** | C5 Strategy execution (range trade, RT-2 edge entry) with C4 (Phase 4 band rule) | Where in the range and when the range trade enters; whether confirmation makes entries late | Investigation only (same brief) | RT-2 edge entry deployed, no live edge entry yet (MI-08 UNVERIFIED); RT-D6 opposite-band exit vs destination is design-only (MI-10) | **Same run, 16 Dec 20:45 UTC** | Any change to RT-2 or the band rule; RT-D6 | The run |
| **W-7** | **DeMark exhaustion** (setup 9, countdown 13, TDST) **by market condition** | Research. Survivors go to **C2** (exhaustion as a confirmed event) or **C1** (X-1 at a destination); never a new component | C4: exhaustion informing admission, only if evidence supports it | Programme methodology published (`ad636a8`); nothing run | Unconditional tests null (4–5 Dec; frozen `1dc1fb0`); 15 Dec reference fit reproduced 0 of 9 earlier levels | Stage 1 (method validation) light, daytime 16–18 Dec; heavy precompute weekend 18 Dec 22:15 – 20 Dec | Five decisions before stage 2 (`projection_techniques_research_methodology_20261215.md` §11) | Owner decisions; a predictive survivor would need P6-D3 to be amended |
| **W-8** | **AB=CD and Fibonacci structural projections** | Research. Survivors go to **C3** (destinations, turning locations) or **C1** (journey destination) | Q1/Q2: destinations and remaining travel | as W-7 | Unconditional: zone hit 16.4% vs 17.8% shuffled (5 Dec); the reversal-extent model beat fixed Fibonacci retracements (6 Dec) | as W-7, stage 5 | as W-7 | as W-7 |
| **W-9** | **TDST structural levels and destinations** | Research. Survivors go to **C3** (planner level source) or the **C2** strong-level list | Q1/Q3: levels to enter at and travel to | as W-7 | Not tested on its own before (new in the programme) | as W-7 | as W-7 | as W-7 |

### 6.1 Related items carried forward (not new work)

| Item | Component | Status | Note |
|---|---|---|---|
| P-1 structural restart | C2 | Retained off; failed acceptance (owner, 15 Dec) | PEC is the narrower alternative. Not revisited |
| P-3 (b)/(c)/(d) state-triggered protection | C6 | Rejected (15 Dec) | P-3 (a) "watch only" optional, undecided |
| PR-2b | C6 | Deferred (15 Dec) | – |
| AN-2 fade from the last new extreme | C2 | Deferred until W-1 is observed live | – |
| AN-3 variants D and A | C2 | Rejected | – |
| DX-04 TEIC, CF, H100 | C2 | Approved, not enabled, disposition undecided | Not exhaustion controls (f7889b8 §12) |
| P-4 / E-3 R3/S3 | C4 | Retained off | – |
| ND-04 architecture coherence | C3 → C4 | Preserved, not activated (PD-1..PD-5) | Revisit condition: a credible termination method (W-7/W-8 outcome) |
| Termination recorder (OB-02) | Research outside the bot | Running hourly, every methodology kept (owner, 6 Dec) | Its prospective record is evidence for Q2 without new research |
| Momentum entry methodology | C5 | Read-only finding (15 Dec): entries cannot be distinguished by construction; MN-1 live | No item |

## 7. Gaps, duplications and contradictions

### 7.1 Remaining gaps

| ID | Gap | Classification | Covered by | If nothing is found |
|---|---|---|---|---|
| G-1 | No validated source for where price goes next (Q1) | Evidence gap | W-7, W-8, W-9 (conditional, by market state) | Accept: AutoBot keeps trading confirmed structure, not forecasts (P6-D3) |
| G-2 | The next opportunity is stated in three places, and STP's view reaches no other strategy | Architectural, **by approved design** (PD-03, C-1, P-STP-IND) | ND-04 revisit condition | Accept. No authority is proposed. Reconsidered only with evidence for G-1 |
| G-3 | No remaining-travel reading used by continuation decisions (Q2; RC-6 "young vs extended trend") | Evidence gap; Research 3 closed | Recorder's prospective record; W-8 stage 5 | Accept as a design limitation |
| G-4 | Tick strategies use no market reading | By owner decision (11 Dec) | W-5 | Keep LSR independent |
| G-5 | Exhaustion reaches continuation admission only through the 5-minute state | By decision (C-1, D-A (i)) | W-1 (PEC) is the approved route | – |
| G-6 | Range trade location and timing unmeasured; RT-D6 open | Evidence gap | W-6 | Keep RT-1..RT-3 as approved |
| G-7 | Live operation UNVERIFIED for many enabled controls: Phase 5/6 after D-MI-1, X-1, RT-1, RT-2, ladder, rule 12, rule 3, ST-1/ST-2, STP zone entry and its D1–D12, MN-1 | Verification debt (live demo is the judge) | Stage 4 | – |
| G-8 | Range days read "emerging trend" (RC-7) | Approved design; partly addressed | W-1 (P-2: 59 → 55%); AN-2 later | Accept |
| G-9 | EMA pullbacks opened in "trend" with TP 30 have no profit protection | Accepted design limitation (PR-RC4) | None (owner accepted 15 Dec) | – |
| G-10 | No reading records the five answers together at the moment of a decision, so "next-opportunity" quality cannot be judged on the live demo | Observation gap | Option O-1 (section 10), owner's choice | Judge trades individually, as now |

### 7.2 Duplicated analytical machinery (review)

| Area | Readings that exist | Assessment | Rule for future work |
|---|---|---|---|
| Market state | C2 states; C1 regime; C3 condition recipes; OB-01 structure recorder (observe only) | Approved for different consumers; the 15 Dec investigations found no contradiction that causes trades | No new classifier. Research survivors refine one of C1, C2, C3 |
| Exhaustion | X-1 (C1); failed extension and PEC (C2); STP EXHAUSTION recipe (C3); 5-minute exhaustion calls (not wired) | Three timescales, each used by one consumer | One definition per timescale. A projection-programme survivor must say which of the three it refines |
| Levels | strong-level list (settings, 7 Nov); planner zones; daily pivots; P-1 level list (off); TDST candidates (W-9) | P-1 showed the level list is not the underlying problem | New level types are added to an existing list, not as a new list |
| Destinations | C1 journey (uses the planner's rule plus the 4-hour limit); C3 recommendations; X-1 at the 4-hour destination | C1 already reuses the planner's rule, so one rule, two consumers | W-8/W-9 survivors change the planner's destination rule, and C1 inherits it |

### 7.3 Contradictory permissions (review)

| Case | Today | Assessment |
|---|---|---|
| STP recommends one direction while continuation strategies trade the other | Allowed: PD-03, C-1 | Owner's decision (coherence review 25 Nov; PD-03). Not reopened |
| STP structural exempt from rule 12 both ways (D-10) | Live | Approved |
| ST-2 keeps "trend" while the regime or price action shows consolidation | Live (RC-2) | Addressed by W-1 (P-2) |
| Rule 3, rule 9 and the ladder all key off "emerging trend" | Live | Any W-1 or W-4 change moves all three. Acceptance must check them together |
| LSR independent of market reading but under rule 12 | Live (D-22) | Approved |

No permission was found that contradicts an approved decision.

### 7.4 Unnecessary restrictions (review)

The 14 Dec reconciliation (E-1..E-6) and the 15 Dec investigations already disposed of the entry restrictions:
withdrawn where superseded, retained off where live evidence was against them. No further restriction is proposed
here. Every W-item is required to show, on named trades, that it does not refuse the acceptance winners in
`exhaustion_continuation_reversal_investigation_20261215.md` §11.

## 8. Implementation roadmap (stages)

Each stage needs the evidence named, and the owner's approval for any build, deployment or activation. The matrix is
updated in the same piece of work as every change, as GOV-01 requires.

| Stage | When | Content | Exit condition | Owner action |
|---|---|---|---|---|
| **0. Tonight's testing programme** (**brought forward: started 17:15 UTC 15 Dec**, section 8.2) | ~~15 Dec 20:31 UTC – 16 Dec 05:55 UTC~~ now from 17:15 UTC | AN-5 → IDEA-1 → integrated suite of P-2/PEC + PR-2 + Bi on the integration snapshot (to 04:15) → per-file targeted results → STP wired-path replays (to 05:55). No other research load | Results written to the paths in section 9 | None tonight |
| **1. Consolidated decision on W-1, W-2, W-3** | 16 Dec, after the results | One deployment request covering the three built items (all on `5b5019e`, tested together), each behind its own switch; matrix section 3 reconciliation; every approved control listed; undo tag | Integrated suite passes; IDEA-1 shows no unexpected admission change; Bi wired-path replay as specified; `test_pec_real_candles` reported separately | Approve or decline each switch separately; restart |
| **2. LSR and range trade evidence** (W-5, W-6) | Run 16 Dec 20:45 UTC; report 17 Dec | Per-condition tables, with the trades each restriction would lose or avoid | Report published | Decide whether any condition is wanted. Any proposal goes into the existing admission path (C4) or the range trade's entry (C5) |
| **3. One-way trend proof** (W-4) | After AN-5, and **after W-1 has been live long enough to judge** (AN-1) | Rebase ND-01 onto the production line, tested combined with P-2/PEC on the acceptance days | AN-5 shows more "trend" on one-way days without new refusals; combined acceptance passes | Pivot-rule Q1–Q4; build and deployment approval |
| **4. Live verification** | From 16 Dec, continuous | Clear the UNVERIFIED rows (G-7) from live records: first Phase 5/6 structural action, ladder stop move, rule 12 refusal, STP zone entry, ST-1/ST-2 decisions, MN-1 refusal; PR-5 ladder review | Each row moves to Y or gets a finding | – |
| **5. Projection programme** (W-7, W-8, W-9) | Stage 1 daytime 16–18 Dec; heavy weekend 18 Dec 22:15 – 20 Dec | As the methodology, with matched controls and frozen hypotheses | Survivors identified, each with the condition in which it holds | Five decisions before stage 2 |
| **6. Integrate survivors** | Only if stage 5 has survivors | Each survivor proposed as a change to its one owning component (section 6, 7.2), behind a switch, off if left out, with the trading decision that uses it (PD-08) | Owner approval of each design | Approve design, then build, then deployment |
| **7. Conditional revisit of architecture coherence** | Only if stage 5 yields a credible termination method | Reassess ND-04 (PD-1..PD-5) against the current architecture | Owner's explicit decision | – |
| **Housekeeping** | At the next code change | DX-06 dead `.env` lines (AN-4: production `.env` only), DX-07/DX-08 documentation | – | Approve |

### 8.2 Revised delivery schedule: research priority (owner, 15 Dec 2026, about 17:13 UTC)

**Owner's instruction:** research, development and validation take priority over uninterrupted DEMO trading. Start
everything at the earliest technically possible time; keep the technical safeguards, test integrity and methodology;
do not reduce scope or quality; implementation and production activation of findings still need approval.

**Trading.** The rule 1 pause switch has been on since **17:14:06 UTC** (file `data/control/pause_new_trades`; the
engine recorded it). No strategy sends a new trade. Open trades are still managed by their own exits, the 20:30 close
and the safety rules (two open at the time: STP structural sell, LSR sell). `TRADING=on` and `.env` are unchanged,
with no restart. Undo: delete the file. Matrix SF-01 and section 2 are updated.

**Scheduling delays removed.** The time-of-day gates (20:31, 20:35, 16 Dec 20:45, 18 Dec 22:15) and the "never
beside another chain" wait.

**Safeguards kept.**
- `nice 19` on every research process.
- The LSR run is capped at MemoryMax 600M and CPUQuota 90%. Projection heavy runs are capped at MemoryMax 1200M, ionice
  idle, one at a time.
- A watchdog, `accel-watchdog-20261215`, suspends every research unit while production's status is more than 180 s
  stale, and resumes them when it is fresh again.
- The test order inside lane A is unchanged: the integrated suite never runs beside another pytest.
- The integration snapshot is frozen.
- The frozen-before-run rule of the projection programme still applies.

**Host:** 2 CPUs, 3.9 GB RAM, shared with the live service. That allows two lanes.

| Lane | Work | Status | Started (UTC) | Estimated completion (UTC) | Genuine dependency |
|---|---|---|---|---|---|
| A1 | AN-5: one-way proof, state level (W-4) | **done** 17:17:40 (results in section 9) | 15 Dec 17:15:37 | done | none |
| A2 | IDEA-1: production / P-2 / P-2 + PEC idea comparison (W-1) | **done** 20:13:22, exit 0, 21 week files (results with its own session) | 15 Dec 17:17:40 | done | none (serial with the suite only for CPU and test integrity) |
| A3 | Integrated full suite, P-2/PEC + PR-2 + Bi, then targeted results (W-1..W-3) | **done**; results in `09582ab` (committed 21:58–22:02 UTC 15 Dec by lane A) | 15 Dec 20:13:22 | done about 21:58, 15 Dec | needs a single pytest on the host: no other suite may run beside it |
| A4 | STP wired-path replays, 3 reference weeks, baseline and Bi (W-2) | **done**; all three reference weeks ran; results in `e62e9b4` (lane A) | after A3 (about 22:00) | done 01:53:39 UTC 16 Dec (integration.sh exit 0; lane A done) | the integrated code must pass A3 first |
| B1 | LSR and range trade history, context run (W-5, W-6) | **done** 19:28:57; report published by the LSR/range session (`4982fa4`) | 15 Dec 17:15 | done | none. The D-00 tick clock limits how far the historical LSR sample can be trusted (a caveat, not a blocker) |
| B2 | O-1 opportunity recording: build on its own branch with targeted tests (`nice 19`) | **built** 251fd22 (pushed), targeted tests passed; **full suite finished** 01:09:23 UTC 16 Dec (started 21:58:26 at 251fd22, clean; log line: rc=0, 3 failed, 3893 passed, 6 skipped, 3 h 11 min; `~/research/accelerated_20261215/o1_suite.log`); the failures are for the O-1 owner to classify | 15 Dec 17:20 | suite done 01:09, 16 Dec; ready for the owner's decision once the 3 failures are classified | full suite only after A3 (one pytest at a time) |
| B3 | Projection programme stage 1: method validation, reference cases (W-7..W-9) | **done 15 Dec** (`projection_techniques_stage1_validation_20261215.md`, `668a4c8`) | 15 Dec | done | none. Precompute scripts are being written next |
| B4 | Projection heavy precompute (DeMark events on 5 timeframes, swings, flags; D, V, H stored, only D read) | **done** 21:14 UTC 15 Dec, exit 0, about 2 minutes (unit `accel-proj-precompute-20261215`; marker `pre/precompute_done` present), as reported by the projection session | **moved from 18 Dec 22:15**; heavy slot free from 19:29, 15 Dec (B1 done; this session's lane-B runs ended 20:41) | done (the 1-day estimate was far too high) | needs B3's validated scripts; one heavy job at a time; no pytest beside A3 |
| B5 | Projection C1 analyser-state history and C6 planner-zone history | queued | now: §11 and A1–A3 approved; starts in the first free slot (after W-4, about 09:00 UTC 16 Dec) | about 25 min (C1) and several hours (C6) | §11 and A1–A3 approved (A1–A3 evening 15 Dec) |
| B6 | Projection stages 2–6 on D, then frozen hypotheses; V then H runs; stage 7 | queued | after B5 | development about 2 days after B5; V/H runs about 1 day after the frozen list | §11 and A1–A3 approved (A1–A3 evening 15 Dec); the owner's review of the frozen list before V |
| C | Stage 1 consolidated deployment request (W-1..W-3, + O-1 if its suite passes) | queued | after A3, A4 and IDEA-1 | 16 Dec morning | results; owner approval |
| C | One-way proof combined with P-2/PEC (W-4) | **combined tests done** 15 Dec (owner-requested: state level, min 3, option B, idea level, ladder/rule 3/rule 9; section 9) | 15 Dec 17:30 | done | AN-1 and the owner's W-4 decision; nothing built |
| B7 | **W-4 four-configuration trading replay** (owner, about 21:20 UTC 15 Dec): PROD, P-2/PEC, one-way min 3 + B, one-way min 3 + B + P-2/PEC; full engine with paper orders and the trade manager (the lane A STP harness, sandboxed and guarded) on the local combined tree; 7 weeks 2 Nov – 15 Dec | **running** (worker 1 from 21:23:22; worker 2 from 01:54:25 after lane A and the O-1 suite finished; units `accel-w4-replay-w1/-w2-20261215`, covered by the watchdog). At 01:56 UTC 16 Dec: 5 of 28 runs done (week 2 Nov all four, PROD week 9 Nov), 2 running, 0 keeper errors | 15 Dec 21:23 | **about 11:00–13:00 UTC, 16 Dec** (refined: runs took 30–57 min each, not 35–40; two workers from 01:54) | none; it shares the CPUs with lane A until about 01:00 |

**Dependencies that are genuine, not scheduling:**
1. One full test suite at a time on this host. Two at once clashed before (memory note; HT rule).
2. The integrated code passes its suite before its replays are trusted.
3. The projection programme's frozen-before-run rule and the five owner decisions (§11 of its methodology).
4. AN-1's "observe P-2/PEC live before stacking analyser changes". While DEMO entries are paused, live observation is
   not possible. This is an owner decision, not a computing limit.
5. Production must not be starved while it manages open trades (the watchdog).

**Check 01:56 UTC, 16 Dec:** lane A finished: A3 results `09582ab`, A4 (integration.sh) exit 0 at 01:53:39 with results `e62e9b4`; the lane A session reports nothing of its running. The O-1 full suite finished at 01:09:23 (3 failed / 3893 passed / 6 skipped; classification is the O-1 owner's). W-4: worker 2 started at 01:54:25, so both CPUs now carry W-4 only (no pytest running); 5 of 28 runs done, ETA about 11:00–13:00 UTC. Nothing deployed; the pause file remains.

**Check 21:13 UTC, 15 Dec:** the watchdog has suspended nothing since 17:16 (no watchdog.log was written; journal clean). Lane A: AN-5 done at 17:17:40, IDEA-1 done at 20:13:22 (exit 0), integrated suite running since 20:13:22. Lane B: the LSR/range run is done (19:28:57), this session's research runs ended 20:41 (idea level) and about 21:30 (rules check), and the projection session was told the heavy slot is free (it ran B4 at once: done 21:14, about 2 minutes; lane B is free again). O-1: built at 251fd22; its full suite waits for A3.



1. Nothing is added to tonight's load (stage 0).
2. W-1 is decided before W-4 or AN-2 (AN-1). W-4 is always tested with W-1 because P-2 depends on the trend proof.
3. W-2 and W-3 are independent of the analyser (W-2 by P-STP-IND, W-3 is management only); they need not wait for W-1,
   but sharing one tested release avoids a second restart and a second suite.
4. W-5 cannot change LSR without the owner amending the 11 Dec independence decision; the D-00 clock question limits
   how far the historical LSR sample can be trusted.
5. W-7..W-9 survivors that are predictive would need P6-D3 amended by the owner. Event-based survivors fit P6-D3 as is.
6. No heavy replay during trading hours.

## 9. Results log (progressive completion)

This table is updated as each scheduled investigation reports. "Pending" means not yet available at the time of the
last update.

| Investigation | Scheduled | Runs in / owned by | Result location | Feeds | Result | Roadmap effect |
|---|---|---|---|---|---|---|
| AN-5: one-way proof, state level, 7 weeks | **done 17:17:40 UTC 15 Dec** (lane A, `accel-laneA-20261215`; timer stopped) | analyser simplification session | `~/research/analyser_simplification_20261215/an5/out_oneway_*.json` | W-4, stage 3 | **Done 17:17 UTC 15 Dec** (`an5/cmp_an5.txt`). Off = production exactly (parity). On, trading hours 2 Nov–15 Dec: emerging 50→37%, trend 29→42%; proofs 49→78; flips 115→77. Trend days trend 41→56% (10 Dec 27→47%); range days trend 16→27% (26 Nov 0→17%, 11 Dec 10→32%). Entry-state check on existing trades: 1 newly refused (30 Nov 12:59 slow grind sell), 6 newly admitted (9 Nov 05:25, 11 Nov 17:37, 11 Nov 18:48, 23 Nov 16:15, 27 Nov 15:47, 1 Dec 09:03). State level only: new ideas not seen; not tested with P-2/PEC | Interpretation with the AN-5 owner session. W-4 still needs the combined test with W-1 (sequencing constraint 2) |
| IDEA-1: idea-level comparison production / P-2 / P-2 + PEC | **done 20:13:22 UTC 15 Dec**, exit 0 (lane A, 17:17:40–20:13:22; results with the exhaustion session) | exhaustion session | `/home/autobot/research/integration_20261215/` and the PEC implementation report | W-1, stage 1 | Pending | – |
| Integrated suite (P-2/PEC + PR-2 + Bi) | **running since 20:13:22 UTC 15 Dec** (lane A; worktree 874f8d4; expected about 21:30–22:30) | STP Bi coordinator | `~/research/stp_observed_extreme_20261215/integrated_suite.txt`, `integrated_targeted.txt` | W-1, W-2, W-3, stage 1 | Pending | – |
| STP wired-path replays on the integration code | lane A after the suite (expected about 22:00 to 01:00, 16 Dec) | STP Bi coordinator | `~/research/stp_observed_extreme_20261215/` | W-2, stage 1 | Pending | – |
| LSR and range trade history | **run done 19:28:57 UTC 15 Dec** (`accel-lsr-range-20261215`, started 17:15) | LSR/range session | `/home/autobot/research/lsr_range_hist_20261215/`; report `4982fa4` | W-5, W-6, stage 2 | Reported: see the row "LSR / range trade historical investigation" | – |
| **Combined one-way proof + P-2/PEC (W-4 with W-1)**, state level, 7 weeks, 4 variants (owner, 15 Dec) | done 17:45 UTC 15 Dec | this session; code `/home/autobot/dev/combined-oneway-p2pec` (5b5019e + P-2/PEC patch aad098d8 + ND-01 810ce30..5677682; 107 targeted tests pass) | `/home/autobot/research/combined_oneway_p2pec_20261215/cmp.txt` | W-1, W-4, stage 3 | Parity: production and one-way-only reproduce AN-5 exactly. Combined: emerging 50→36%, trend 29→42%, consolidation 18→19%; range days trend 16→25%; trend days as one-way alone. **The combination removes PEC's purpose case:** 14 Dec 19:38 EMA pullback sell is refused by P-2/PEC alone but admitted when combined, because the one-way proof turns the 17:05 breakout into "trend down" at 17:10, one candle later, and P-2 keeps holding a proved trend. **34 of 46 one-way proofs in trading hours came one candle after the emerging trend began** (45 within 3 candles): with no minimum length, "every candle the trend's colour" is trivially met. Entry-state check: 1 refused (30 Nov 12:59 slow grind), 7 admitted (one-way's 6 + 10 Dec 11:25 breakout) | W-4 not ready to combine as built; finding for the owner (the one-way rule as approved has no minimum run). Idea-level check queued after IDEA-1 |
| **One-way proof with a minimum of 3 candles** (owner, 15 Dec; research-only counter in the local combined tree, min 1 = ND-01 exactly, parity verified) | done about 18:10 UTC 15 Dec | this session | `/home/autobot/research/combined_oneway_p2pec_20261215/cmp_min3.txt` | W-4 | One-way alone: emerging 50→41%, trend 29→39% (as built: 37/42); range days trend 16→24% (as built 27), trend days 41→52% (as built 56); 10 Dec trend 27→47% kept. Entry-state: **0 refused** (the 30 Nov 12:59 slow grind is kept), 4 admitted (9 Nov 05:25, 23 Nov 16:15, 27 Nov 15:47, 1 Dec 09:03); 11 Nov 17:37/18:48 no longer admitted. Combined with P-2/PEC: **14 Dec 19:38 still admitted** (proof at 17:15 after exactly three red candles 17:05–17:15; production cancelled at 17:15); admits 6 (one-way's 4 + breakouts 10 Nov 09:10, 10 Dec 11:25). 22 of 29 one-way proofs land at exactly the minimum (3 candles) | A three-candle minimum improves one-way alone but does not reconcile it with PEC |
| **Ladder, rule 3 and rule 9 check: one-way min 3 + option B + P-2/PEC** (owner, 15 Dec) | done about 21:30 UTC 15 Dec | this session | `/home/autobot/research/combined_oneway_p2pec_20261215/idea/` (`rules_check.py`, `rules_check.json`, `rules_check.txt`) | W-1, W-4 | Production's own functions (entry_filters and safety/rules.py identical to 5b5019e) applied to every allowed idea of the three idea runs, 2 Nov–18 Dec. **Ladder:** 24 ideas lose it (emerging → trend), 1 gains it; 9 of them were real bot trades, and none would have changed: the 5 losers never reached +10 (best 0.6–5.5), the 4 winners reached their take profit. **Rule 3:** newly refuses the 4 Nov 13:25 level reversal sell (emerging down → trend up; not a bot trade) and all 3 new 4 Nov 17:10–17:25 level-reversal buys against the one-way trend down. **Rule 9:** no change (1 refusal in every variant). Ideas passing rules 3 and 9: production 600, P-2/PEC 605, variant 633 | The downstream rules absorb the change. The 4 Nov counter-trend buys are stopped by rule 3. The ladder is lost on emerging-trend entries that become trend; no live trade was affected. Ready for the owner's W-4 decision |
| **Idea-level check: one-way min 3 + option B + P-2/PEC** (owner, 15 Dec; research code, local only) | done 20:41 UTC 15 Dec | this session | `/home/autobot/research/combined_oneway_p2pec_20261215/idea/` (`cmp_vs_off.txt`, `cmp_vs_p2pec.txt`) | W-1, W-4 | Parity: a production week in the combined tree byte-identical to IDEA-1's. 7 weeks (2 Nov–18 Dec), allowed ideas vs production 616 → 653: 42 new (slow grind 28, breakout 11, level reversal 3), 5 lost (14 Dec 19:35 EMA pullback = PEC's case, 2 breakouts, 1 range trade, 1 level reversal). Vs P-2/PEC alone: 33 new (slow grind 27, all in one-way-proved trend states), 1 lost (5 Nov 10:00 breakout). New slow grind ideas cluster on 4 Nov (8 + 3 level reversals), 9 Nov (5), 23 Nov (4). Ideas only, not trades (one-at-a-time and limits not applied) | Combination behaves as designed at idea level: P-2/PEC's refusal preserved, the extra admissions are slow grind in trend. Still needed before a build: a ladder / rule 3 / rule 9 check; owner W-4 decision |
| **LSR / range trade historical investigation** (brought forward 15 Dec) | done 19:29 UTC 15 Dec | LSR/range session | autobot_reports 4982fa4 (`lsr_range_trade_historical_investigation_20261215.md`, `_tables.md`, `_per_trade.csv`) | W-5, W-6 | All 231 trades reconstructed. LSR independence from the Market Intelligence admission held up in every condition and sample, live included (MI would have refused 71 of 155). One stable weak cell: LSR against an EMERGING hourly regime (9 trades, 1 win), which MI admits anyway; against TREND 5 of 5 won. REVERSAL RISK cells unstable across samples: no restriction supported. Range trade: entries not late; weak cells agreeing across replay and live: established 5m trend against (14), under 20 pips to the opposite edge (21), exhaustion-formed range (32). Observation only | W-5: keep LSR independent; the emerging-against cell is a candidate question for the owner. W-6: three candidate observations, nothing built |
| **Option B: one-way trend provisional under the emerging cancel rule, with P-2/PEC** (owner, 15 Dec; research-only, off by default, parity verified; targeted tests 82 passed) | done about 18:40 UTC 15 Dec | this session | `/home/autobot/research/combined_oneway_p2pec_20261215/cmp_B_full.txt` | W-1, W-4 | **14 Dec 19:38 refusal restored** at both minimums (14 Dec states identical to P-2/PEC alone: the 17:15 cancel wins). Best variant **min 3 + B + P-2/PEC**: emerging 50→41%, trend 29→35%, consolidation 18→21%; range days trend 16→20%, trend days 41→47%; 10 Dec trend 27→37%, 23 Nov 58→82%. Entry-state: 1 refused (14 Dec 19:38), 6 admitted (9 Nov 05:25, 23 Nov 16:15, 27 Nov 15:47, 1 Dec 09:03, and P-2's known 10 Nov 09:10 and 10 Dec 11:25 breakouts); 30 Nov 12:59 kept. Min 1 + B also refuses the 30 Nov 12:59 slow grind and admits 30 Nov 14:56 | B reconciles W-4 with W-1 at a smaller trend-day gain. Candidate for a design decision; idea-level check needed before any build |
| Projection heavy precompute (B4) | **done 21:14 UTC 15 Dec**, exit 0, about 2 minutes (`accel-proj-precompute-20261215`) | projection session | `~/research/projection_techniques_20261215/pre/` (marker `precompute_done`) | W-7..W-9 | Done (results with the projection session) | Stage 2 waits for the owner's §11 and A1–A3 decisions; the projection session runs nothing until then |
| Projection programme stage 1 | 15 Dec | projection session | `projection_techniques_stage1_validation_20261215.md` (`668a4c8`) | W-7..W-9, stage 5 | **Done.** An independent implementation agrees on 21,239 events (1 rule ambiguity); causality 0 mismatches; reference cases pass. Countdown 13s are fragile to the price basis (bid/mid) and the H4 grid (UTC vs 22:00). 2026 data has large holes (including 28 Feb – 22 Mar) | Amendments A1–A3 added to the owner's decisions (section 10, item 6). Heavy precompute next, in the first free heavy slot |
| Projection techniques → STP incorporation plan (W-7..W-9) | 16 Dec | STP planner session | `stp_projection_techniques_incorporation_plan_20261216.md` (`44cd2d4`, timetable fix `ccff487`) | W-7, W-8, W-9 | **Plan only; nothing built** (as reported by that session). P1 record-only projection evidence on STP recommendations (needs owner approval); P2 prospective scoring of STP destinations (research); P3 DeMark evidence for STP design Q2-B; P4 TDST and stops; P5 = this programme's V run and stages 4–6; P6–P8 predictive uses need P6-D3 amended plus V or live evidence | Owner's decisions on P1 and on P6–P8 later |
| Projection programme stage 2 (D only) | 16 Dec, from about 10:30 UTC | this session (agent) | `~/research/projection_techniques_20261215/stage2/` (STATUS.md, REPORT.md; draft list `results/noC6/HYPOTHESES_DRAFT_stage2.md`) | W-7..W-9 | Stage 2/3 without C6 done; C6 building (ETA about 14:30 UTC); stages 4–6 in progress; V/H not read | Owner reviews the consolidated frozen list before any V run (B6); open points OP-1..OP-20 in STATUS.md |
| Projection programme heavy precompute | first free heavy slot (expected 16 Dec) | projection session | as above | W-7..W-9 | Pending; stage 2+ needs owner decisions | – |
| O-1 build, targeted tests, then full suite after the integrated suite | started 17:20 UTC 15 Dec | this session (background) | branch `opportunity-recording-20261215` `251fd22` | O-1, stage 1 | **Built.** Field `opportunity_context` on idea and trade-open records (regime, journey, live STP recommendations with invalidation). Targeted tests 1,063 passed; real-engine replays 8 Dec and 14 Dec: every record and trade identical with the switch on and off apart from the field; failure gives null, never blocks. Full suite queued after the integrated suite (unit `accel-o1-suite-20261215`; expected about 22:00–23:30 UTC 15 Dec) | Ready for the stage 1 release request once its full suite passes |
| Termination recorder (prospective) | hourly, ongoing | crontab, outside the bot | `~/research/termination_observation/review/latest.md` | G-3 (Q2) | Running since 6 Dec | – |

## 10. Decisions for the owner

Decisions already pending elsewhere are listed so that they are seen together. This file adds only O-1 and O-2.

| # | Decision | Where it is set out | Recommended |
|---|---|---|---|
| 1 | Combined P-2 + PEC deployment (W-1) | `exhaustion_post_exhaustion_consolidation_design_20261215.md` §7; DX-17 | **Option (a) approved (owner, 16 Dec):** P-1 separated onto its own branch, retained OFF (not a withdrawal), committed `c2e051d` with the owner-approved one-time hook exception (16 Dec); P-2 + PEC proceed in the stage 1 deployable commit with the one-way proof |
| 2 | Bi deployment and activation (W-2) | `stp_observed_extreme_implementation_20261215.md` §6 | **Bi retained (owner, 16 Dec):** "Historical replay performance is not grounds for abandoning an approved feature that addresses a genuine functional deficiency." Deployment and activation still need the owner's approval, after the targeted investigation of three STP findings (16 Dec) and the all-switches-on integrated test |
| 3 | PR-2 deployment (W-3) | `profit_retention_investigation_20261215.md` §8 | Decide after the suite |
| 4 | Release W-1..W-3 as one tested deployment, each switch decided separately | this file, stage 1 | Yes: one restart, one suite, one reconciliation |
| 5 | Pivot rule Q1–Q4 and whether to proceed with the one-way proof (W-4) | `pivot_trend_rule_prebuild_20261211.md`; AN-5 | **One-way proof (3-candle minimum + option B) with P-2/PEC: progress to deployment readiness (owner, 16 Dec)**; replay results encouraging but not the basis of the decision. `ANALYSER_PIVOT_TREND` stays off; pivot Q1–Q4 unchanged |
| 6 | Projection programme decisions before stage 2: the five of methodology §11, plus stage 1 amendments **A1** (count a deferred perfection only while its setup is still the latest same-side setup 9), **A2** (exclude events and outcome horizons that span a weekday data hole longer than one bar), **A3** (a countdown-13 finding counts as robust only with the same sign on mid and, for H4, on the 22:00-UTC grid) | `projection_techniques_research_methodology_20261215.md` §11; `projection_techniques_stage1_validation_20261215.md` | **All approved; not to be reopened (owner, 16 Dec).** §11 decisions 1–5 approved on 15 Dec; **A1–A3 approved explicitly by the owner on the evening of 15 Dec** (recorded 16 Dec; the earlier note here that they awaited a decision was this log's omission). Recorded in the methodology (§11 decision record) and the stage 1 report (§6–7). Stage 2 resumes at the earliest available slot |
| 7 | DX-04 disposition (TEIC, CF, H100) | `analyser_completion_dx04_dx12_20261214.md` items 2–4 | Record as retained off by decision (as recommended there) |
| 8 | LSR/Momentum open integration decisions D-00..D-31 (ND-08), D-00 first | `lsr_momentum_integration_review_20261211.md` | D-00 before relying on the historical LSR sample |
| **O-1** (**approved 15 Dec 2026, as recording only**) | Add the five answers (regime, 5-minute state, the live STP recommendation and its invalidation, journey destination and remaining travel) to the **existing** idea and trade records, so the live demo can judge next-opportunity quality (G-10). Recording only; no trading effect, no new component | this file | **Approved by the owner, 15 Dec 2026, as recording only.** Specification in section 10.1; not built |
| **O-2** (**approved 15 Dec 2026**) | Adopt section 3 (component ownership) and section 7.2 (one definition per timescale; no new classifier) as the rule every future research result must follow | this file | **Approved by the owner, 15 Dec 2026.** In force for all future research results |

### 10.1 O-1 specification: recording only (approved 15 Dec 2026, not built)

**Purpose.** Let the live demo judge next-opportunity quality (G-10) from records, trade by trade, without any
change to trading.

**What is recorded.** One structured field, `opportunity`, added to records that already exist:
- every `idea` decision record (the candle engine, the tick strategies and the STP zone entry all write one today);
- the trade record at open.

It holds the five answers as they stood at that moment, read from what is already published:

| Answer | Source (existing, read only) | Content |
|---|---|---|
| Market regime (C1) | the Market Context's latest published value at the finished candle's end (the D-MI-1 lookup) | regime, range boundaries if RANGING, 4-hour journey relation |
| 5-minute state (C2) | already recorded as `state` | unchanged; not duplicated |
| Journey (Q1, Q2) | the Market Context journey | direction, origin, destination, remaining travel in pips, arrival/rejection flags |
| STP view (Q1, Q3, Q5) | the planner's live published recommendations | for each live recommendation: id, direction, entry zone, destination(s), invalidation, status |
| Invalidation (Q5) | as above, plus the trade's own stop | – |

**Rules (these define "recording only").**
1. Nothing in admission, execution, management or safety reads the field. A test proves this: decisions and orders
   are identical with the recording on and off on the named acceptance days.
2. No new calculation. Values are copied from what C1 and C3 already publish. A value that cannot be read is written as
   null; it never delays or blocks an idea or an order.
3. Its own switch, **off if left out** (proposed name `OPPORTUNITY_RECORDING`). With the switch off, records are
   byte-identical to today's (the 8 Dec rule for excluded components).
4. Recording covers every strategy, STP structural and the tick strategies included. It gives STP no authority
   (PD-03) and puts no market reading into the tick strategies' decisions (owner, 11 Dec): it is written, not read.
5. Within PD-08: it is used by the owner's live review of named trades (stage 4); it is not a shadow trading path.

**Build plan.**
- Not stacked onto tonight's integration snapshot (stage 0 is preserved).
- Built on its own branch from the production line after the stage 1 results, with targeted tests, the full suite
  outside trading hours, and the switch off.
- Deployment and activation are the owner's decision, either with the stage 1 release or at the next restart.
- The matrix gets a row (ND-14) now as approved, not built, and is updated at each step.

## 11. What this roadmap does not do

- It does not approve, build, merge, deploy or activate anything.
- It does not restart completed research. The closed lines (STP accuracy, Research 3 remaining travel, Research 6,
  continuation re-entry, missed opportunities, P-1) stay closed.
- It does not touch tonight's testing programme, production, the shared reports clone's uncommitted work, or the
  matrix (no functional or configuration change was made, so GOV-01 does not require a matrix update).

## 12. Change log

| Date | Change | By |
|---|---|---|
| 16 Dec 2026 | **Stage 1 DEPLOYED** (owner's approval): `a81e9ce` live 20:33:25 UTC (PID 17812), P-2, PEC, one-way (min 3 + B), PR-2, Bi and O-1 enabled; P-1 retained off; health checks passed; **new DEMO entries resumed 20:42:18 UTC**. Matrix (MI-20, MG-18, OB-04 new) and register updated. Projection V run done (7 of 70 lines pass, all TDST; H untouched) | Claude (owner's decisions) |
| 16 Dec 2026 | **Owner approvals:** P6-D3 replacement wording (STP exception) in force; STP projection design `082760d` approved with A thirds, B R2-b + C1–C3, C C4-b constant money risk, D R3-1 + R3-4 (R3-2/3 off pending Q2), E F7-c0, F shared ranking, G R4 folded into R6, H three numbers for DEMO. Implementation instructed immediately; deployment/DEMO separate | Claude (owner's decisions) |
| 16 Dec 2026 | **Owner decisions (16 Dec, evening):** P6-D3 amendment approved in principle (final wording proposed, earliest route §9); R1–R6 all in the first build with their own switches; recorder swing basis (STP swings recorded beside it); reversal-extent model as plain code with an equivalence test, q50; R1/R2/R3/R5/R6 mechanics and credibility methods to be presented before implementation (4636e0f session); B6: frozen 70-line list (`frozen_20261216`, 588dca2) to V after independent stage 4–6 verification, H untouched. Register rows added | Claude (owner's decisions) |
| 16 Dec 2026 | **Droplet resized by the owner and restarted (~18:13 UTC):** 8 vCPU (DO-Regular), 16 GB, 320 GB disk. Recovery audit: price service, trading engine (paused, 0 open trades, no broker alert), dashboard, nginx, Tailscale, fail2ban, termination recorder all operational; 5-minute gap 18:05–18:15 recorded. Interrupted: 2 parity replays (rerun from start, sandboxes rebuilt), projection stage 4–6 job (had not started work; restarted). Stage 1 commit `a81e9ce` and all completed results intact | Claude |
| 16 Dec 2026 | **Stage 1 deployable committed `a81e9ce`** (branch `stage1-deploy-20261216`, local): full suite in the hook 4,015 passed, 6 skipped, 0 failed (18:05:51 UTC). Consolidated recommendation `deployment_recommendation_stage1_20261216.md`; trade parity (all off vs production, O-1 on vs off) pending tonight. P-1 retained `c2e051d`. STP projection earliest route `stp_projection_techniques_earliest_route_20261216.md` (awaits owner step 0). Not deployed; entries paused | Claude |
| 15 Dec 2026 | Projection stage 1 done (`668a4c8`); amendments A1–A3 added to decision 6; lane B3 updated | Claude |
| 15 Dec 2026 | **Research priority (owner, about 17:13 UTC):** pause switch on 17:14:06 (new entries suspended, open trades managed); AN-5, IDEA-1, the integrated suite, the STP replays, the LSR/range run, O-1 and the projection programme brought forward; section 8.2 schedule; stage 0 and results log updated | Claude (owner's instruction) |
| 15 Dec 2026 | **Owner decisions:** O-2 approved (component ownership and one definition per timescale, in force); O-1 approved as recording only (specification section 10.1; not built; matrix ND-14). Production unchanged | Claude (owner's decision) |
| 15 Dec 2026 | Created: architecture (six components and ownership), the five questions, workstream map W-1..W-9, gaps G-1..G-10, stages 0–7, results log, decisions O-1/O-2. Production unchanged (`5b5019e`, PID 2229529) | Claude (owner's brief, 15 Dec) |
