# R4: STP opposing recommendations and positions in the same structural zone (18 Dec 2026)

**Scope:** read-only.
- Production records and code at `efc7754` were read. Nothing was changed, replayed or tested.
- No approved rule is amended here. Every option in §5 that changes a rule needs the owner's agreement.

**Owner, 18 Dec:** "Reopen the investigation into opposing recommendations and positions within the same structural zone. Examine today's actual examples. Do not amend the approved rules without my agreement."

**Sources:**
- `data/planner/GBPUSD/issued.jsonl` and `recommendations.jsonl`;
- `data/records/GBPUSD/decisions.jsonl` (kind "STP zone entry");
- `trades.jsonl`;
- the broker reconciliation in `day_investigation_20261218.md`;
- earlier reports: `stp_185_186_opposite_entries_20261217.md`, `stp_zone_entry_implementation_20261214.md`, and decision register line 330.

## In short

- **Both directions on one zone are approved and are working as built.** This is not a defect. But the approved design assumed a selector that no longer exists.
  - OD-33 says the "existing strategy confirmation decides which materialises". STP structural has had no confirmation step since zone entry went live on 14 Dec.
- **Which side trades is decided by three mechanisms that were never designed to pick a direction:**
  - **(a) The bid/ask spread (OD-Z5).** While both sides are eligible on the same tick, both are suspended. So a BUY can only start when the bid has left the bottom of the zone, and a SELL only when the ask has left the top. In effect each side enters at its own edge.
  - **(b) An open STP position.** It removes its own side from the conflict check, so the other side then trades **anywhere** in the zone. 07:05 BUY 198 bought 0.9 pips under the zone top (−£168). On 17 Dec, 185 and 190 did the same.
  - **(c) One trade each way (D-10).** SELL 202 was held back for three hours only because SELL 197's half-closed rest was still open.
- **Since 14 Dec:** 13 opposing recommendation pairs with overlapping zones were alive at the same time; 10 had identical zones and 7 were published together. Four times STP held a BUY and a SELL on the same zone together:
  - 17 Dec 15:01;
  - 17 Dec 20:11;
  - 18 Dec 07:05;
  - 18 Dec 10:43–14:31.

  In all four, the side that entered away from its own edge is the one that lost or was the weaker.
- **A second gap:** STP also opens a plan **inside the path of its own open opposite trade's remaining target**:
  - 14:38 BUY 201 #t2 opened at SELL 202's destination zone while 202's rest still targeted 12750;
  - 15:36 BUY 205 opened the same way.
- **201 #t2 followed the approved visit rules**: it was D-25 test 2, after whole hourly candles clear of the zone.
- **Recommendation for the owner's decision:**
  - Answer the executor defect register's open Q3.
  - The option that fits the owner's constraints is **O2, own-edge entry when an opposite STP plan shares the zone.** It does not choose a direction, is not first-trade-wins, adds no directional authority, and uses an existing setting.
  - Separately, decide **O4**: may a new STP plan open in the path of an open opposite STP trade's target?

## 1. What the approved rules say and how the code implements them

| Rule | Approved text | Code |
|---|---|---|
| OD-33 (integration design rev 3.2) | "Simultaneous BUY and SELL opportunities at the same zone are permitted; the existing strategy confirmation decides which materialises; no additional directional filter." Confirmed at the 4 Dec closure (research 4) | the planner makes one plan per direction when `STP_BIDIRECTIONAL` is on (`planner/opportunities.py:282`). Candidate zones: above or **containing** price for a SELL, below or **containing** for a BUY (`planner/assess.py:503`). A zone containing price is therefore valid for both |
| OD-17 | one opportunity per direction per hour | `planner/opportunities.py:8` |
| OD-Z5 (14 Dec) | suspended "only when both are eligible at the tick … an ineligible recommendation never suppresses a valid opposite one". Non-overlapping alternatives trade "subject to the sender's one-each-way and opposite-position rules (unchanged)" | `trading/stp_zone_entry.py:322-331`. Open or pending visits are removed **before** the conflict check (`:293-298`) |
| D-8 / D-25 | one trade per visit. A new test needs a whole hourly candle more than 3 pips clear (`STP_ZONE_ENTRY_VISIT_DEPARTURE` on: sub-visits `.v<m>`) | `trading/stp_zone_entry.py:22-35, 353-369` |
| D-10 | "at most one open STP trade each way". STP is left out of the opposite-position rule both ways | `safety/rules.py:128-139, 258-260` |
| Owner, 17 Dec (register line 330) | "Leave opposing STP entry rules unchanged pending the directional investigation. Do not introduce a first-trade-wins restriction." (defect register Q3 stays open) | – |

**Today's 4-hour reading behind every plan:** BEARISH, CORRECTION_ACTIVE.
- Every SELL was labelled "corrective reversal" and every BUY "countertrend reversal".
- The direction and condition evidence in each same-run pair is identical.
- The planner knows which side is with the 4-hour trend, but it ranks neither (`selection_reason` is the same text for both).

## 2. Today's cases

### 2.1 SELL 195 / BUY 196, 01:00: identical zone 12792.2–12800.6
- **Published together**, "UP into resistance, then DOWN" against "DOWN into support, then UP".
- Each was suspended against the other on ticks inside the zone: 244 times for 195 and 127 for 196.
- Both were then refused overnight: "outside the trading hours 06:00–20:30 UK".
- 196 COMPLETED at 06:15, when the 12810.5 destination was reached. 195 went BROKEN at 07:00.
- **Nothing traded.**

### 2.2 SELL 197 / BUY 198, 06:00 and 07:05: overlapping, then identical
| Time | Event |
|---|---|
| 06:00:07 | SELL 197 published, zone 12810.5–12817.2 (Major, historical daily swing high) |
| 06:12:07 | SELL 197 entered at 12810.7, on the bid at the zone bottom |
| 07:05:04 | The 07:00 hourly analysis ran (5 minutes late). It **amended SELL 197's zone to 12804.9–12815.4** and **created BUY 198 on that same zone**, "in zone at creation", with ask 12814.5 inside |
| 07:05:12 | 197's visit was "position open", so it was not eligible. No suspension applied. **BUY 198 sent at once: 12814.5, 0.9 pips under the zone top, stop 16.8 pips** |
| 07:23 | Stopped. Meanwhile 197 half-closed at +8.7 at 07:22; its rest was stopped at break-even at 13:46 |

**What distinguished the two:** nothing recorded at 07:05.
- The same 4-hour evidence lay behind both.
- 198's only distinguishing fact was being NEAR the zone at creation.
- The UK retail-sales release had come out 5 minutes before.

**Result:** −£168 on the BUY against +£43.50 on the SELL.

### 2.3 SELL 202 / BUY 203, 10:00: identical zone 12792.0–12803.2 (5 families, weekly S2)
| Time | Event |
|---|---|
| 10:00:17 | Both published; price was inside the zone |
| 10:00:18–10:03 | **Both suspended (OD-Z5)** |
| 10:43:54 | Bid 12790.8 went below the zone bottom with the ask 12792.3 inside. **Only the BUY was eligible: BUY 203 opened at the bottom edge**, stop 12784.4 (7.9 pips) |
| 10:45–13:41 | **SELL 202 was refused 72 times: "STP structural already has 1 sell trade open (at most 1 each way)".** That open sell was the rest of 197, at break-even, on another zone |
| 13:46:09 | 197's rest was stopped at break-even |
| 13:48:55 | Bid 12803.2 at the zone top with the ask 12804.7 above it. **SELL 202 opened at the top edge**, while BUY 203 was still open on the same zone |

**Outcome:** 202 made a half close of +£129 and its rest is open at break-even (+£220.50 at 16:52). 203 peaked at +16.9 and was stopped at 14:31 for −£79.

**Note for R5:** 203's live plan amended its primary from 12810.5 to 12809.2 at 14:00. The high was 12809.2. The trade used the plan frozen at entry, 12810.5.

### 2.4 SELL 204 / BUY 205, 15:00: identical zone 12765.1–12776.2 (daily pivot)
| Time | Event |
|---|---|
| 15:00:15–15:27 | Both suspended against each other (16 times each) |
| 15:00:34 on | SELL 204 refused 85 times: one sell already open (202's rest) |
| 15:36:47 | Bid 12764.8 below the zone with the ask 12766.3 inside. **BUY 205 opened at the bottom edge** |

**Outcome:** +£169 open at 16:52.
- At the same second (15:36:42) the slow grind SOLD at 12766.0. Slow grind is outside STP, so no STP rule applies to it (see R2/R3).

### 2.5 BUY 201 #t2, 14:38: a re-entry of a 09:00 plan
- **Zone:** 12767.6–12778.7. Its first trade, #t1, opened at 09:01 and was stopped at break-even at 10:14.
- **Visit rule check: it conforms.**
  - The 11:00, 12:00 and 13:00 hourly candles all stayed more than 3 pips above the zone top 12778.7 (lows 12789.3, 12789.3, 12790.6). That ended D-25 test 1.
  - The 14:00 hour came back into the zone, starting test 2. Key `…201#t2`, the first visit of test 2.
  - The design has no expiry or age limit ("No cooldown, expiry or departure distance of the executor's own"), so a 5.5-hour-old plan was valid. Its zone break (hourly close at or below 12764.6) had not happened.
- **Context at entry:**
  - The 5-minute analyser read trend down (strong push from 14:40). The regime read REVERSAL RISK.
  - STP's own **SELL 202 was open and targeting this zone.** Its intermediate and primary were 12776.2; it half-closed there at 14:38:53, 30 seconds after the BUY opened. **Its rest still targeted 12750, through and beyond the BUY's zone.**
- **The two positions held opposite views of the same path.** The zones differ, so OD-Z5 does not see it.
- **Close:** 70 seconds later, on the broker's MOBILE channel at 12770.4 (−£85), not by the bot. Its stop, 12760.1, was never reached (day low 12763.9).

## 3. Classification

| Behaviour | Classification |
|---|---|
| Publishing a BUY and a SELL on a zone containing price | **Approved design** (OD-33), working as built |
| Suspension while both are eligible, which in practice gives own-edge entries (203, 205, 202; 17 Dec 186, 189) | **Approved** (OD-Z5). The edge effect is a side effect of the spread, never itself decided |
| The second side entering anywhere in the zone once the first side is open (198; 17 Dec 185 and 190) | **A gap the decisions never considered.** OD-Z5 answers only the same-tick case. Defect register Q3 ("is that intended?") is still open. No test covers it (`stp_185_186…` §4) |
| One-each-way (D-10) choosing which plan trades and when (202 delayed 3 h; 204 never) | **A gap.** D-10 was a risk limit, not meant to select between plans |
| An STP plan opening in the path of an open opposite STP trade's remaining target (201 #t2, 205 vs 202's rest) | **A gap the decisions never considered** |
| The 07:05 re-plan amending an open SELL's zone and creating an opposing BUY on it | Approved planner behaviour (re-check, OD-17). The executor treats the amended zone as live for the other side |
| Any code defect | **None found** |

## 4. Live evidence since zone entry went live (14 Dec 20:36)

**46 recommendations were issued.**
- **13 opposing pairs with overlapping zones were alive at the same time; 10 had identical zones; 7 were published in the same run.**
- All 13 come from 17–18 Dec:
  - 175/176;
  - 175/178;
  - 185/186;
  - 189/190;
  - 189/192;
  - 190/191;
  - 191/192;
  - 193/196;
  - 195/196;
  - 197/198;
  - 201/204;
  - 202/203;
  - 204/205.

**Opposing STP positions held at the same time on the same or overlapping zone: 4.** Live broker results:

| When | Pair | Entries (zone) | Edge position at entry | Result |
|---|---|---|---|---|
| 17 Dec 15:01:01–02 | BUY 186 / SELL 185 | 12727.8 / 12726.7 (12726.7–12734.8) | BUY at its edge (1.1); **SELL 8.1 from its edge** | +£304.50 / −£167.00 |
| 17 Dec 20:11:34–36 | SELL 189 / BUY 190 | 12800.3 bid / 12800.6 ask, filled 12802.1 (12792.2–12801.1) | SELL at its edge (0.8); **BUY 8.4 from its edge** | +£14.00 / −£59.00 |
| 18 Dec 07:05 | SELL 197 / BUY 198 | 12810.7 / 12814.5 (12804.9–12815.4 after amendment) | SELL at the original zone's edge; **BUY 9.6 from its edge** | +£43.50 / −£168.00 |
| 18 Dec 10:43 / 13:48 | BUY 203 / SELL 202 | 12792.3 / 12803.2 (12792.0–12803.2) | both at their edges (0.3 / 0.0) | −£79.00 / +£220.50 (rest open) |

**Opposing positions on different zones** happened 7 more times. The 18 Dec cases that matter are 202's rest against BUY 201 #t2 and against BUY 205, where the BUY zone was on the SELL's path.

**Edge position** means the executable price's distance from the zone edge it trades from: the bottom for a BUY, the top for a SELL.

**The sample is small:** four pairs over two days. The pattern is consistent: every side opened more than 8 pips from its own edge lost. It is not proof.

## 5. Options

Each option except O0 changes an approved rule and **needs the owner's agreement**.

| Option | What changes | Today's cases (qualitative) | Conflicts with |
|---|---|---|---|
| **O0 Keep as approved** | nothing | as happened | – |
| **O1 Hold the second side while the first is open** on an overlapping zone (extend OD-Z5 to open positions) | the second plan waits until the first trade closes | 198 never trades (197 open until 13:46, 198 ended 11:00). **202 also never trades at 13:48** (203 open until 14:31, when price was below the zone). The best trade of the day goes too | **the owner's 17 Dec "no first-trade-wins"**: this is first-trade-wins while open. Not recommended |
| **O2 Own-edge entry when an opposite STP plan shares or overlaps the zone** | each side may enter only within the existing `near_level_within_pips` (3) of its own edge (BUY: zone bottom on the ask; SELL: zone top on the bid). Both sides stay allowed; no side wins by being first. Without an opposite plan, nothing changes | 198 refused at 12814.5. It could only buy near 12804.9, which was touched about 07:15–07:20 before the drop, so a loss was still likely but with a shorter stop. 203, 202 and 205 are unchanged (already at their edges). On 17 Dec: 185 SELL and 190 BUY refused; 186 and 189 unchanged | none found. Uses an existing setting and makes the OD-Z5 side effect deliberate. Needs Q-a (§6) |
| **O3 Publish one direction per zone** (the planner picks, for example by the 4-hour relation) | the planner stops publishing alternatives | depends on the selector. Today the "with the 4-hour" side is the SELL every time: 198, 203 and 205 are never published, and so is the +£169 BUY 205 | **OD-33**, and R3's "do not introduce another directional authority". Not recommended |
| **O4 Path coherence between open and new STP trades** | (a) a new STP plan does not open while an open opposite STP trade's remaining target lies beyond the new zone; or (b) when it does, the open trade's rest is closed or protected at that zone (a management change) | (a) 201 #t2 and 205 refused while 202's rest targeted 12750. (b) 202's rest closed at about 12777 at 14:38; 201 #t2 and 205 still open | (a) an entry refusal, close to first-trade-wins; (b) D-5's extended target. Needs Q-b |

## 6. Recommendation and open questions

**1. Answer defect register Q3 explicitly.** It has been open since 14 Dec. Since then, four same-zone opposing position pairs have opened, and each side was picked by the spread, by an open position or by one-each-way, never by a rule decided for the purpose.

**2. Recommended for approval: O2.** It:
- keeps OD-33 (both directions allowed);
- keeps "no first-trade-wins";
- adds no directional authority;
- adds no new number.

It turns the edge behaviour that OD-Z5 already produces when neither side is open into the rule for both cases.

**3. Decide O4 separately**, after R3. It concerns STP's view of one price path across two plans, not the same zone.

**4. Not recommended:** O1, because it contradicts the 17 Dec decision and would have removed 202. O3, because it contradicts OD-33 and R3.

**Open questions for the owner:**
- **Q-a (O2):** should "own edge" be the existing 3 pips (`near_level_within_pips`), or the zone half nearer the edge?
- **Q-b:** while an STP trade's rest is open towards a target, may STP open the opposite direction at a zone on that path? If yes, should the rest be closed or protected there (O4b)?
- **Q-c:** the 07:05 re-plan amended an **open** SELL's zone and created an opposing BUY on it 5 minutes after a high-impact release. Should an amendment that makes two live opposite plans share a zone be recorded and alerted, to make it visible without changing trading?
- **Q-d:** should one-each-way (D-10) remain the thing that decides which of two same-direction plans trades (202 waited three hours for 197's break-even rest)? This interacts with the cadence build's physical-visit rule, which is same-direction only.

**Limits:** live records only. No replay was run. The qualitative effects in §5 come from the recorded prices and are not tested. Results for open trades are marks at 16:52 UTC.
