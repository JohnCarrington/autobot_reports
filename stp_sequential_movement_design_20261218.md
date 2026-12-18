# STP sequential structural movement methodology: design (from Reading B)

**Status:** design only, for the owner's decision. Nothing was implemented, configured or deployed. No new indicators, numerical parameters or execution filters are proposed. Every definition below uses levels, statuses and rules that STP already produces.

**Builds on:** `stp_sequential_methodology_20261218.md` (2799fea), Reading B.

**Evidence base:** 18 December 2026, from the broker's ticks and STP's own contemporaneous records:
- issued plans and lifecycle events;
- the technical forecaster's hourly structure;
- the zone-entry executor's decisions;
- the trade records.

**The owner's constraints for this design:**
- Do not treat arrival at every separate opposing zone as proof of reversal.
- Keep broker stop protection.
- Do not remove break-even or partial-close rules, and do not activate recorded-only rejection evidence, without separate approval.
- STP itself selects direction, completes the current movement and initiates the next.

---

## 1. Summary

1. **The 11:49 SELL was a misidentification.**
   - SELL 202's zone (12792.0–12803.2) lay *on the active BUY's own path*: between BUY 201's intermediate destination (12792.0) and its primary destination (12810.5).
   - STP's BUY plan expected price to travel through that zone. Arrival there is what the BUY predicts, not evidence against it.
   - At 11:49 price had not exceeded the zone's far edge (hourly high 12801.9 against an edge of 12803.2). The BUY movement's structure was intact, with higher lows at 12777.3, 12789.3 and 12790.6 to come.

2. **The 14:38 BUY was the right zone, entered early within it.**
   - BUY 201's zone (12767.6–12778.7) contains the active SELL 202's primary destination (12776.2). It is where STP said the SELL movement should end.
   - The executor entered at the zone's near edge on first arrival. The extreme came at and just beyond the far edge: a first test at 12765.1 at 14:44, then the low at 12763.9 at 15:39, 1.2 pips apart.
   - The 09:01 BUY was the same kind of entry, near edge on first arrival, and that time the extreme came 5.3 pips inside the zone.
   - The depth of the zone is carried by the existing broker stop. Today the margin was 3.8 pips.

3. **The 13:46 top was a different kind of turn: the movement failed to pass an obstacle.**
   - Price went beyond the obstacle's far edge (12803.2 to 12809.2), and the 13:00 hourly candle closed back inside at 12800.2. That is STP's own wick-sweep event, recorded at 14:00, recorded only.
   - The BUY never reached its primary destination. The high was 1.3 pips short of 12810.5 under the exact-destination rule (D6).
   - The only STP status that already acts and that marks the end of that BUY is the BROKEN status of BUY 203's zone, at 15:00 with price at 12770.5. By then the following SELL movement was already at its destination.

4. **The design that follows:**
   - One STP movement at a time.
   - Opposing plans are classified against the movement's own path as alternative, obstacle or terminal.
   - A movement is completed and its successor initiated only at a terminal zone, or at an obstacle the movement has failed to pass.
   - Applied to 18 December, with the failed-passage evidence approved: SELL from 06:12, BUY from 09:01, SELL from 14:00, BUY from 14:38. One position at a time, on the correct side of each movement.
   - Without that approval, the 13:46–15:39 SELL movement cannot be taken. The obstacle turn is invisible to the statuses that already act.

5. **Trade management fits with one addition.**
   - Break-even, the partial close and the broker stop all act on *positions*. The *movement* is STP's state and outlives them.
   - The only new event is the **completion close**: whatever remains of the movement's positions is closed when the successor is initiated.
   - Today 197's break-even remainder outlived its movement by 4¾ hours. It blocked SELLs 199 and 202 under D-10.

---

## 2. Why 11:49 and 14:38 were premature, and what distinguishes the real turns

### 2.1 What STP's own structure reading could see

STP's hourly structure reading (`technical.jsonl` `h1_structure`) confirms swings four hourly candles after they form:

| Turning extreme | Time | Registered as an hourly swing | Price when registered |
|---|---|---|---|
| High 12817.7 | 06:48 | 10:00 | 12794.5 |
| Low 12773.5 | 09:02 | 13:00 | 12792.2 |
| High 12809.2 | 13:46 | 17:00 | 12785.9 |
| Low 12763.9 | 15:39 | not yet at 18:00 | – |

It read "H1 structure up" from 02:00 to 16:00, through both SELL movements, and the 4-hour reading was BEARISH all day.

Today's movements of 35–54 pips over 1½–4½ hours are finer than STP's hourly swing structure can resolve in time. A design that waits for STP's swing confirmation would complete each movement after the next one had already ended. The design therefore uses STP's zones and destinations, which do resolve today's movements, and not its swing confirmation.

### 2.2 The four points compared

| | 09:01 BUY (turn) | 11:49 SELL (premature) | 13:46 top (turn) | 14:38 BUY (early) | 15:39 low (turn) |
|---|---|---|---|---|---|
| Active movement | SELL from 06:12 (197) | BUY from 09:01 (201) | BUY (201) | SELL (202) | SELL (202) |
| Movement's primary destination reached? | Yes, 12800.6 at 07:20 | No (12810.5) | No, 1.3 pips short | Yes, 12776.2 at 14:35 | Yes |
| Where the opposing zone lies on the movement's path | Beyond the primary | **Before the primary: an obstacle** | Before the primary: the same obstacle | **Contains the primary: terminal** | Same terminal zone |
| Opposing zone's far edge exceeded and hourly close back inside? | No (low 12773.5 inside the zone) | **No** (high 12801.9, edge 12803.2) | **Yes**: 12809.2, closed 12800.2 (wick sweep at 14:00) | Not yet | Yes: 14:00 candle to 12765.1, closed 12770.5 (sweep at 15:00); 15:00 candle to 12763.9, closed 12776.5 (sweep at 16:00) |
| Movement's own structure | SELL lower highs, not broken | BUY higher lows intact | BUY higher low 12790.6 broken at 14:05 | SELL making new lows | SELL lower high broken by 15:50 |
| Result | Extreme 5.3 pips into the zone | Price rose a further 7.3 pips, through the zone | Turn | Extreme 15 pips lower, in the same zone | Turn |

**The distinctions, in STP's own terms:**
- **Location relative to the active movement's path separates 11:49 from a real turn.** An opposing zone between the movement's origin and its primary destination is an obstacle the movement is expected to cross. An opposing zone containing or beyond the primary is terminal: STP's projection of where the movement ends.
- **At an obstacle, only failed passage marks a turn.** The far edge is exceeded and the hourly candle closes back inside. 11:49 had no such event. 13:46 did. This is STP's recorded-only wick sweep, applied to the zone of STP's current opposing plan.
- **14:38 against 15:39 is not a question of identification.** Both are the same terminal zone. What separates them is the depth of the zone, and that is the executor's near-edge entry, not STP's analysis. Requiring held-zone evidence at terminal zones would not fix it: the 09:02 low never exceeded its zone's far edge, so turn 1 would have been lost.

### 2.3 Superseded readings must not count

At 12:00 STP recorded a wick sweep on SELL plans 193/195 (zone 12792.2–12800.6, published at 00:00 and 01:00). These plans were still live after a failed breakout. The sweep came 1¾ hours before the real top.

Each plan is its own lineage, so these older plans are not linked to 202 even though 202's zone (12792.0–12803.2) contains theirs. STP's *current* SELL reading from 10:00 was 202, whose far edge 12803.2 was not exceeded at 12:00.

The design therefore uses only the planner's current plan in each direction (`current.json` `last_plans`). Older live plans on nested or overlapping zones are superseded readings: they neither trade nor provide evidence while a movement is active.

---

## 3. The methodology

### 3.1 The movement

STP holds at most one **active movement M**. M has:
- a direction, BUY or SELL;
- an **origin**: the STP plan whose zone entry initiated it, with its zone and the plan's destinations as frozen at initiation (intermediate, primary, extended);
- a **state**: ADVANCING (primary not yet reached), AT DESTINATION (the origin plan has COMPLETED: primary reached), or ended (CONCLUDED by a successor, or INVALIDATED);
- its **positions**: zero, one or more STP trades in M's direction, opened by the existing executor. D-10 already allows one at a time.

Reaching the primary moves M from ADVANCING to AT DESTINATION. It does not end M: a target is not a reversal. The extended destination does not end M either.

### 3.2 Classifying STP's plans while M is active

Every hour STP publishes its current BUY and SELL plans. Against M each plan falls into one of five classes:

| Class | Definition (existing levels only) | Today | What the class may do |
|---|---|---|---|
| **Aligned** | Same direction as M | 199 (in M1), 203 (in M2), 205 (in M4) | Existing zone entry, D-8 and D-10, as today: re-entry within M |
| **Alternative** | Opposite direction, zone identical to or overlapping the zone of M's origin or of M's current aligned plan (OD-33 pair) | 198 at 07:05, 204 at 15:00 | Nothing. Not a reversal (Reading B) |
| **Obstacle** | Opposite direction, separate zone, lying between M's origin and M's primary destination | 202 for M2 (09:01–14:00); 206 for M4 | Nothing on arrival. Becomes terminal only on failed passage (3.3 b) |
| **Terminal** | Opposite direction, separate zone, containing M's primary destination or lying beyond it in M's direction | 201 for M1 and M3 | May initiate the successor on the existing zone-entry trigger (3.3 a) |
| **Superseded** | Any live plan other than the planner's current plan in its direction | 193/195 after 10:00 | Nothing while M is active |

Overlap is a factual relation between two zones and needs no parameter. "Before", "containing" and "beyond" the primary use the origin plan's frozen primary destination.

### 3.3 Completing M and initiating the successor

**(a) At a terminal zone, using only rules that already act.** The first zone entry of the current opposing plan on a terminal zone, by the existing executor rules on its own executable price:
1. completes M: the completion close of M's remaining positions;
2. initiates the successor M′ with that plan as its origin.

Applies at 09:01:04 and at 14:38:23.

**(b) At an obstacle, after failed passage. This needs separate approval because it activates recorded-only evidence.**
- M has exceeded the obstacle's far edge and the hourly candle has closed back inside: STP's wick-sweep event on the current opposing plan's zone.
- That converts the obstacle into a terminal zone.
- The next zone entry of that plan completes M and initiates M′, as in (a).
- Applies at 14:00:08: 13:00 candle to 12809.2, closed 12800.2; SELL 202 entered at bid 12801.8.

**(c) Anything else never completes M:**
- arrival at an obstacle;
- an alternative;
- a superseded plan;
- M's primary or extended destination being reached;
- a break-even or stop-out of one of M's positions.

### 3.4 Invalidation, and periods with no movement

- **M is INVALIDATED when STP confirms a break of M's origin zone against M,** under its existing rule: an hourly close beyond the zone-break level, held over the 3-candle window (OD-31). No successor is initiated by the invalidation itself.
- **A broker stop-out ends only the position.** STP's hourly rules then decide M's state: either BROKEN, which invalidates M, or a failed breakout, which keeps M active.
- **With no active movement** (start of week, after an invalidation, after a restart without saved state), the executor behaves exactly as it does today, both sides and the pair suspension included. The first STP entry becomes M. No new rule is introduced for this vacuum; it is open decision SQ-5.

### 3.5 Who holds the authority

All of it stays inside STP. The planner provides plans, destinations and lifecycle events. The movement state and the classification sit with STP's executor, which already holds the book of live plans, visits and D-10 counts.

The analyser and the market regime are not consulted, which is unchanged: STP structural is already exempt from the regime and from the opposite-position rule. No second directional authority is introduced (R3). The movement state *replaces* today's accidental selector: the pair suspension that clears only when the spread straddles a zone edge.

The movement state has to be saved across restarts. Today's 06:15 restart fell inside M1.

---

## 4. 18 December under the methodology: the sequence, against the actual trades

Prices are recorded ticks: SELL entries on the bid, exits on the offer, and the reverse for BUYs. Existing break-even, half-close and broker-stop rules are kept. Pips are per leg. There is no total and no profitability verdict (the owner's rule of 16 November). Today is a sample of one; only the live demo can judge the method.

### 4.1 With failed-passage evidence approved (3.3 a + b)

| Time | Movement | Event | Price | Leg (pips) | Actual trades in the same window |
|---|---|---|---|---|---|
| 06:12:07 | **M1 SELL** (origin 197) | zone entry, position P1 | 12810.7 | | #3 same trade |
| 07:05 | M1 | BUY 198 = alternative, ignored | | | #4 BUY 198 taken, −16.8 |
| 07:20 | M1 → AT DESTINATION | P1 half closed at primary 12800.6 (existing D-5/D-6); remainder at break-even | | half +8.7 | #3 same |
| 08:00–09:00 | M1 | SELL 199 aligned; D-10 refuses it while P1's remainder is open | | | 199 refused, same reason |
| 09:01:04 | **M1 concluded → M2 BUY** (origin 201, terminal: beyond M1's primary) | completion close of P1's remainder; P2 opened | 12778.9 / 12778.8 | P1 rest +31.8 | #10 same entry; #3's remainder actually stayed open to 13:46 |
| 09:55 | M2 | P2 break-even set at intermediate 12792.0 (existing) | | | same |
| 10:00 | M2 | SELL 202 = obstacle; BUY 203 aligned; 193/195 superseded | | | |
| 10:14:11 | M2 continues | P2 stopped at break-even. M2 is not ended | 12778.8 | P2 0.0 | #10 same |
| 10:43:54 | M2 | BUY 203 aligned zone entry, P3 (existing executor; see SQ-4) | 12792.3 | | #12 same entry |
| 12:00 | M2 | sweep on superseded 193/195: ignored | | | |
| 13:46:09 | M2 | high 12809.2: 202's far edge exceeded; M2's primary missed by 1.3 | | | #3's remainder stopped at 12810.7 |
| **14:00:08** | **M2 concluded → M3 SELL** (origin 202, failed passage) | completion close of P3; P4 opened | 12801.8 | P3 +9.5 | #15 SELL 202 entered 13:48:55 at 12803.2; #12 stayed open until stopped 14:31, −7.9 |
| 14:05 | M3 | P4 break-even set at intermediate 12789.6 (existing) | | | |
| 14:35 | M3 → AT DESTINATION | P4 half closed at primary 12776.2 (offer 12777.4, as #15's actual fill) | | half +24.4 | #15 half +25.8 |
| **14:38:23** | **M3 concluded → M4 BUY** (origin 201 visit 2, terminal: contains M3's primary) | completion close of P4's remainder; P5 opened | 12778.7 / 12778.9 | P4 rest +23.1 | #17 same entry, closed by hand on the MOBILE channel 14:39; #15's remainder still open now |
| 15:00 | M4 | SELL 204 = alternative (overlaps 201); BUY 205 aligned, refused by D-10 | | | |
| 15:39:45 | M4 | low 12763.9; P5 stop 12760.1 holds by 3.8 | | | #19 BUY 205 entered 15:36 at 12766.5 |
| 16:00 | M4 | SELL 206 = obstacle, not reached by 17:45 (highest offer 12789.4) | | | |
| 17:00 | M4 | SELL 204 BROKEN upward: consistent with M4 | | | |
| 17:45 | M4 active | P5 open | bid 12778.1 | P5 −0.8 open | #15 remainder (SELL) and #19 (BUY) open together |

**Result:** four movements in sequence, one direction at a time.
- 198, 199, 193/195 and 204 were never traded.
- No SELL and BUY were held together.
- The two weak points remain visible:
  - P5 survived by 3.8 pips (near-edge entry into a terminal zone).
  - P3 was a BUY entered into the obstacle zone itself (SQ-4).

### 4.2 Without failed-passage evidence (3.3 a only)

| Time | Movement | Event | Price | Leg (pips) |
|---|---|---|---|---|
| 06:12–09:01 | M1 SELL | as in 4.1 | | half +8.7; rest +31.8 |
| 09:01:04 | M2 BUY | P2 opened | 12778.8 | |
| 10:14:11 | M2 | P2 at break-even | 12778.8 | 0.0 |
| 10:43:54 | M2 | P3 BUY 203 | 12792.3 | |
| 13:46 | M2 | obstacle exceeded, closed back: no event that acts | | |
| 14:31:39 | M2 | P3 stopped (M2 not ended) | 12784.4 | −7.9 |
| 14:38:23 | M2 | P4 BUY 201 visit 2, aligned re-entry | 12778.9 | |
| 15:00 | M2 | BUY 203 BROKEN (hourly close 12770.5). It is an aligned plan, not M2's origin, so M2 continues | | |
| 17:45 | M2 active | P4 open | bid 12778.1 | −0.8 open |

**Result:** the 13:46–15:39 SELL movement is not taken. The first status that already acts against the BUY was 203's BROKEN at 15:00. At that moment price was inside the terminal zone of the SELL movement that the method had not seen, 39 minutes before its low.

Without 3.3 (b), the methodology delivers turns at terminal zones only.

---

## 5. Trade management against holding a movement to its structural conclusion

| # | Existing rule (kept) | Interaction with the movement | Today | Design treatment |
|---|---|---|---|---|
| TM-1 | Broker stop: origin zone break + buffer, frozen at entry | Protects every position. Its intrabar hit does not prove a structural break | Margins of 3.8 pips (P5) and 0.3 pip (Reading B's 11:49 SELL) | Kept unchanged. A stop-out ends the position only; STP's hourly rules decide M (3.4) |
| TM-2 | Break-even at the intermediate destination when it lies ahead of the fill | Can end a position long before M ends | P2 at 0 at 10:14, 3½ hours before M2's end | Kept. M continues without a position; re-exposure only through aligned plans (D-8/D-10 as today) |
| TM-3 | Half close at the primary destination | Banks part of the move at the target and keeps the rest, which fits "a target is not a reversal" | P1 07:20, P4 14:35 | Kept. M moves to AT DESTINATION |
| TM-4 | Remainder runs to TP at the extended destination or break-even | Today the remainder outlives its movement and blocks the next plan via D-10 | 197 remainder 07:20–13:46 blocked 199 (08:29) and 202 (10:45–13:46); 202 remainder and 205 open together now | **The completion close** (3.3): the remainder is closed when the successor is initiated. This is the one new exit event; nothing is removed |
| TM-5 | TP at the extended destination | Ends the position, not M | – | Kept |
| TM-6 | D-10, one STP trade each way | One movement at a time means the opposite side is never open; within M, re-entries are serialised | 205 refused while P5 was open | Kept; no change |
| TM-7 | D-8, one trade per visit (5-minute departure) | Governs re-entry within M | 201 visit 2 at 14:38 | Kept |
| TM-8 | Frozen levels and the exact-destination rule (D6) | Classification uses the origin plan's frozen primary | 13:46 top 1.3 pips short of the primary: why it is an obstacle failure, not a terminal arrival | Kept. 3.3 (b) handles obstacle failures without loosening D6 |

The completion close is the single point where the methodology changes how a position exits. It is inherent in the brief ("complete the previous movement"). It does not change break-even, the partial close or the broker stop, but it is a new exit and needs the owner's approval in its own right.

---

## 6. Decisions for the owner

| # | Decision | Notes |
|---|---|---|
| SQ-1 | Approve the movement model (3.1–3.5) as the basis for an implementation design: one active movement; plans classed as aligned, alternative, obstacle, terminal or superseded against the origin plan's frozen path; successor only from a terminal zone | Uses existing levels and statuses only |
| SQ-2 | **Separate approval:** activate STP's recorded-only wick sweep for one purpose only: failed passage at the current opposing plan's obstacle zone (3.3 b) | Without it the obstacle turn at 13:46 cannot be taken (4.2). Today it fired once, at the top; the 12:00 sweep was on a superseded plan |
| SQ-3 | Approve the completion close of M's remaining positions when the successor is initiated | The only new exit event; break-even, half close and broker stop unchanged |
| SQ-4 | Should an aligned plan whose zone is the OD-33 partner of an obstacle (203: a BUY on the very zone the SELL obstacle occupies) be tradeable within M? | The existing executor takes it (#12). This relates to R4's own-edge question; no rule is proposed |
| SQ-5 | With no active movement, keep today's executor behaviour, both sides and pair suspension included, until the first entry establishes M? | No new rule. The alternative is for the owner to specify |
| SQ-6 | Accept near-edge entry at terminal zones as today, with the zone's depth carried by the existing broker stop? | Requiring held-zone evidence at terminal zones would have lost turn 1 |

If SQ-1, SQ-3 and SQ-5 are approved, with or without SQ-2, the next step is an implementation design: where the movement state lives, its records and dashboard, its persistence across restarts and the switch, off if left out. That follows the queued builds and stays on the live demo.
