# PMA as the continuous directional assessment within Market Intelligence's structure: review and proposed resolution, 21 December 2026

**Status: proposal only.** Nothing is built and nothing has been replayed. Every finding below comes from today's live records and the code at 120e3cd.

## 1. Intended architecture (owner, 21 Dec)

| Component | Role |
|---|---|
| **Market Intelligence** | Establishes the dominant H4/H1 trend, the protected structural levels, corrections, ranges and destinations. Weekly and daily are unvalidated context only. |
| **PMA** | Interprets tick-level behaviour and M5 swing progression (HH/HL, LH/LL) *within* that context. It distinguishes: continuation, correction, resumption, consolidation, range rotation, exhaustion, failed extension, structural break, reversal, and a new trend developing. It determines which movement is materialising and how it relates to the prevailing trend. |
| **STP** | Anticipates potential movements within that structure: entry, destination, invalidation, news and risk/reward. |
| **Strategies** | Provide the entry mechanisms. |

Higher-timeframe direction is context, not a trading restriction.

## 2. What exists today

All of the structural vocabulary already exists, in one copy. The PMA does not yet compose it.

### Market Intelligence (H4/H1)

**4-hour** (`planner.structure.dominant_structure` plus the planner's confirmed break; `planner/assess.py`):
- dominant direction and protected swing;
- condition: CONTINUATION, CORRECTION_ACTIVE, CORRECTION_LIKELY, EXHAUSTION or REVERSAL_RISK;
- Phase 6 exhaustion events: confirmed structure only (P6-D3).

**1-hour** (`analyser.context` hourly classifier, published by the shared module):
- states: established trend, temporary correction, developing reversal (the hourly invalidation), ranging (with its box) and emerging from range (breakout, persistence 2);
- the journey (J-6 to J-9): destination, arrival, rejection, continuation, pause, invalidation;
- the regime (R-2/R-3) and the range edges (RB-1).

### Shared M5 structure (`market_structure/htf.py`, 5m frame)

- a strict 3/3 HH/HL or LH/LL leg, with origin, protected swing, observed extreme and retracement;
- phases: continuation, correction, failed-extension swing, breach episode (unconfirmed or held at the M5 close), reclaimed, invalidated, restored, opposite established and mixed;
- `relative_to_parents`, which gives each scale as aligned, opposed or unresolved against 1h and 4h.

### PMA (`pma/evidence.py`)

- one evidence ledger **per scenario** (each STP plan, each trade);
- status is that scenario's latest event;
- its own separate K-bar swing watcher on ticks.

### Category coverage

| Category | Existing source |
|---|---|
| Dominant trend continuation | H4 CONTINUATION, H1 established trend, M5 leg aligned in continuation |
| Temporary correction | H1 temporary correction, H4 CORRECTION_ACTIVE, M5 leg opposed to the dominant direction or aligned in its correction phase, with the dominant protected swing intact |
| Resumption | M5 structure re-established in the dominant direction after a correction (shared "restored" / "opposite established"; PMA "resumption") |
| Consolidation | M5 mixed with no leg; H1 compression (R-7). **There is no approved M5 consolidation rule** (the shared module says so). |
| Range rotation | H1 ranging box and its edge tests and rejections (RB-1); M5 legs between the edges |
| Exhaustion | H4 EXHAUSTION, Phase 6 exhaustion events, journey arrival at destination. **There is no M5 exhaustion rule.** |
| Failed extension | Shared failed-extension swing (M5, H1, H4) |
| Structural break | H1 hourly invalidation and H4 planner confirmed break. **There is no approved M5 break rule.** The shared M5 "breach held at M5 close" is evidence only. |
| Genuine trend reversal | H1 developing reversal confirmed into opposite structure; H4 confirmed break plus opposite structure |
| New trend developing | H1 emerging from range, or emerging after a reversal, with M5 structure aligned to it |

## 3. What is missing

- **G1. No composition.**
  - Nothing reads the M5 phase *against* the H1/H4 state to name the category and the movement that is materialising.
  - The PMA judges each STP plan or trade in isolation, from its latest single event.
  - This is today's contradiction: at 14:15, BUY 220 read "materialising" from a reclaim and SELL 221 read "materialising" from 1.5 pips of progress. Both came from the same 5-minute bar, inside a mixed M5 structure and an H1 range.
- **G2. No ticks to the shared module.**
  - Live, `ms.close(c)` is called without ticks, so the shared breach episodes on the protected swing see bars only.
  - The PMA's tick evidence uses a second swing reference, its own watcher.
- **G3. Unconfirmed evidence counts as much as confirmed structure.**
  - A tick "progress" or "reclaim" decides a status on its own.
  - "Materialising" and "continuing" both count as supported.
- **G4. Arrival is read as reversal.**
  - An STP approach-first plan becomes "materialising" from arrival plus one tick-derived event.
  - Arrival at a destination is a Market Intelligence fact (J-6). Reversal needs failed extension, then break, then opposite structure.
- **G5. Open positions are not read against current structure.**
  - A trade opened before a restart has no reading at all (today: the LSR sell).
- **G6. Rule 12 does not consult the PMA.**
  - The first open position's direction decides.
- **G7. Three rule gaps.**
  - No approved M5 break rule, no M5 consolidation rule and no M5 exhaustion rule.
  - The proposal does not invent them. Section 5 shows how each is covered by existing rules or left unresolved.

## 4. Proposed resolution

Every change sits behind its own switch, off if left out, and uses existing machinery only: no new analyser, no duplicate structure calculation, no indicator, no number, no gate.

**P1. The PMA structural reading.**
- At each tick and each M5 close, the PMA composes one reading from the shared module and Market Intelligence:
  - **Dominant context:** H4 direction and condition; H1 state, direction, protected swing, range box, and journey destination and arrival.
  - **M5 progression:** the shared leg, phase and protected swing, and the breach episodes from P2.
  - **Category:** the existing source rule that applies, from the section 2 table. Each reading carries its defining event and rule.
- When the rules do not decide, the category is "unresolved".
- The reading names the **movement materialising** (direction, and with or against the dominant trend) and its **confirmation**:
  - **confirmed:** a completed-candle structural event;
  - **developing:** a tick or single-bar event.
- The reading is published in pma.json and on the dashboard.
- Weekly and daily are shown as unvalidated context and never used.

**P2. Ticks to the shared module.**
- The recorder passes the ticks it already queues (`quote` before `close`).
- Breach episodes on the shared M5 and H1 protected swings then open on ticks and resolve at the completed M5 close.
- That gives "tick-level developments, completed-candle confirmation" from one swing reference.

**P3. STP plans, ideas and open trades read against P1.** Each anticipated or traded movement is read against the movement P1 says is materialising:
- **supported:** P1 confirms that movement. For example:
  - a BUY in an H1 up trend while M5 is in continuation;
  - a SELL at the range top during range rotation once M5 turns down;
  - a buy on resumption after a correction.
- **contradicted:** P1 confirms the opposite movement.
- **unresolved:** P1 is developing or unresolved. Unresolved still admits (RC-5).
- Strategies keep their own setups. Each one trades its own movement (continuation, rotation, reversal, breakout), and P3 checks whether *that* movement is the one materialising.
- Higher-timeframe direction never refuses on its own. A counter-trend idea is supported when its movement, a correction or rotation, is the one confirmed.
- Two opposed movements can then never both be supported at once.

**P4. Arrival is not reversal.**
- Arrival at an STP zone or a Market Intelligence destination is recorded as arrival.
- At that level, P1 reads exhaustion, failed extension or a structural break only from their existing rules.
- A reversal or new trend is confirmed only by opposite structure following a break.

**P5. Every open position read against P1**, including trades taken over at a restart (from their stored direction and entry). This is a reading only, with no new exit.

**P6. Rule 12 from the PMA, not from the first position.** For an entry opposite an open non-STP position:
- **No refusal** when P1 confirms the new entry's movement, so the open position's movement is contradicted.
- **Refused as today** when P1 confirms the open position's movement.
- **When P1 is unresolved or developing:** your decision (D1).
- STP stays out of rule 12 both ways. All other protections are unchanged.

## 5. Today under the proposal (expected from the records, not replayed)

**Context.**
- **H4:** down. Protected swing 12817.7, condition CORRECTION_ACTIVE.
- **H1:** developing reversal up in the morning, then ranging 12756.5–12793.1 from 12:50, then a breakout up at about 14:50 (emerging from range).
- **M5:** mixed by 14:25, with no up structure from 12:30. The up leg was established at 14:50, with protected swing low 12782.5.

**Reading by period.**
- **12:30–14:50:** an H4 correction, inside H1 range rotation, against the H4 down trend.
  - The 14:10 Range Trade sell and the 14:24 Level Reversal sell were range-top rotation trades.
  - M5 was mixed or developing, so under P3 they read "unresolved" and are still admitted.
- **14:50:** the H1 breakout plus the M5 up structure give a **new trend developing on H1 (up), as a correction of the H4 down trend**, confirmed.
  - BUY movements: supported.
  - SELL movements and open sells: contradicted.

| Acceptance case | P1 at the time | P3 | P6 (rule 12) | Expected |
|---|---|---|---|---|
| **14:20:11 Slow Grind BUY** | H1 range rotation; M5 developing (mixed by 14:25); no confirmed up structure | unresolved, so admits | the opposite sells' movement is not contradicted | **Depends on D1.** "Keep refusing" means refused. "Admit" means admitted. |
| **14:55:48 EMA Pullback BUY** | Confirmed: H1 emerging up from the range and M5 up structure established at 14:50 | supported | the LSR sell's movement (read under P5) is contradicted | **Admitted**, subject to the other existing rules |

**12:30 Range Trade sell and 13:15 Slow Grind sell.** These depend on the M5 reading at those times, which the records do not show. Establishing it needs a replay, which you have not authorised.
- If M5 was confirmed up inside the H1 developing reversal, P3 contradicts both sells.
- Otherwise they stay unresolved and admitted.
- Either way, arrival at 12800 no longer counts as their support (P4).

## 6. Decisions for you before building

- **D1. Rule 12 when P1 is unresolved or developing.**
  - (a) Keep refusing, which preserves the protection. **This is my recommendation**, based on the 3 Dec evidence that opposite entries lost 7 of 8.
  - (b) Admit.
- **D2. The M5 structural definition.** Do you approve the shared strict 3/3 M5 structure as the PMA's swing progression?
  - It is labelled "comparator" today.
  - Structural break, consolidation and exhaustion at M5 stay **unresolved** (not asserted) until you approve rules for them. H1 and H4 cover them now.
- **D3. P5 contradicted readings.** Reading only (my recommendation), or a separate exit decision later.
- **D4. Which strategies P3 applies to.**
  - Slow Grind and Range Trade, as now.
  - Or Breakout and Level Reversal as well, through their existing PMA_VALIDATION switches.
