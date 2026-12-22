# Why AutoBot trades moves inside an established range as trends: investigation, 22 December 2026

Read-only investigation. Production code bd9e90e. Stored candles and the entry and decision records for 21 Dec 00:00 to 22 Dec 07:30 UTC.

Method: Market Intelligence, the shared market structure and the PMA were stepped over every 5-minute close. This used the existing code, with no change. It is not a P&L replay. Outcomes are given only per entry, as the first touch of stop or target.

## 1. Answer in brief

**Recognition of the range works. The misuse is downstream, in two places:**
- the strategies do not anticipate the rotation's destination;
- trade management does not follow the rotation.

**Recognition:**
- From 12:55 UTC on 21 Dec, Market Intelligence's hourly classifier and regime both read **RANGING**:
  - 12756.5–12793.1, widening to 12748.7–12802.6;
  - this held through the night, apart from three brief "emerging trend" flickers.
- The PMA, since yesterday's release, interprets the 5-minute legs inside that range as **range rotations**, not trends.

**Where the trend reading comes from:**
- The Market Analyser's 5-minute state calls each leg inside the range a trend: "trend up, slow grind", then "emerging trend down", then "trend down, slow grind", all within a 54-pip box.
- **EMA pullback** still admits on that 5-minute state and on the direction rule.
- **Slow Grind**, since 21 Dec, admits on the PMA validation. That validation was supported both times it sold toward the range floor.
- The PMA verdict asks only **whether price is moving in the trade's direction**. It does not ask **how much of the rotation is left**. So a sell 5–8 pips above a floor that was already being tested still reads "rotation down, confirmed: supported".

**The result:** an entry can be correct about direction, yet arrive after the rotation is spent. Its fixed target (Slow Grind 20, EMA pullback 30) then needs a range **break**, not a rotation.

**Management:** reassessment of open positions is display only. Nothing manages a trade against the rotation's destination edge. The structural management that exists (premise management) is switched off for the trend strategies by the trend-independent exemption (owner, 9 Dec).

## 2. The evidence: every entry while the range was recognised

The range is Market Intelligence's regime box. The destination edge is the opposite edge in the trade's direction. The edge event is Market Intelligence's latest edge event (`regime.last_edge`).

| Entry (UTC) | Strategy | Side, price | Market Analyser 5m | Room to destination edge | Last edge event | PMA reading | First touch |
|---|---|---|---|---|---|---|---|
| 21 Dec 13:15 | Slow Grind | sell 12783.4 | trend up | 26.9 to 12756.5 | top rejected 13:05 | rotation, unresolved | stop |
| 14:10 | Range Trade | sell 12790.5 | emerging up | 34.0 | top testing (2) | break developing | closed by own rule |
| 14:24 | Level Reversal | sell 12786.7 | emerging down | 30.2 | top testing (2) | break developing | closed by own rule |
| 15:20 | Level Reversal / Range Trade | sell 12784.9 / 12784.4 | trend up | 28.4 | top rejected 15:15 | rotation up, confirmed | closed by own rule |
| 15:48 | Momentum | sell 12772.5 | emerging down | 16.0 | top rejected 15:15 | break developing | forced close |
| 16:31 | LSR | sell 12778.8 | consolidation | 22.3 | top rejected 15:15 | break developing | forced close |
| 17:19 | Slow Grind | sell 12769.5 | emerging down | **13.0** (target 20) | top rejected 15:15 | rotation down, confirmed | forced close |
| 22 Dec 02:35 | Slow Grind | sell 12756.5 | **trend down** | **7.8** (target 20) | **bottom testing, 8th test since 01:15** | rotation down, confirmed | open at 07:30 |
| 02:48 | EMA pullback | sell 12753.5 | **trend down** | **4.8** (target 30) | bottom testing (8) | rotation down, confirmed | stop |
| 06:38 | STP structural | buy 12750.0 | ranging | 52.6 to 12802.6 | bottom rejected 03:35 (2) | rotation, unresolved | stop (break-even) |

What the table shows:
1. **The sells after the top rejection at 15:15 traded the right rotation.** Range Trade and Level Reversal sold close to the top, where the room to the floor was 28–34 pips.
2. **The late sells traded the same rotation once it was nearly over.**
   - 17:19 had 13 pips of room against a 20-pip target.
   - 02:35 and 02:48 had 8 and 5 pips, with the floor already under its eighth test.
   - Here the Market Analyser said "trend down", and the PMA said "rotation down, confirmed".
   - Both statements were right about direction. Neither said the rotation had reached its destination.
3. **02:35 Slow Grind:** the directional assessment was not yet live; it went live at 03:53. The sell was validated on the STP sell plan's movement, "continuing". That plan's destination zone (12740.2–12750) lies at and beyond the range floor. So the STP's anticipation was that the range would break; it was not a rotation inside the range.
4. **06:38 STP buy:** bought at the floor after its rejection. This is a rotation entry at the right edge, with 52.6 pips of room to the top.

## 3. Why, component by component

| Component | What it does with the range | Gap |
|---|---|---|
| Market Intelligence: hourly classifier, regime | Recognises RANGING, the box, and edge tests and rejections (`last_edge`) | None for recognition. Its edge events are not used to say a rotation is **complete** |
| Market Analyser 5-minute state | Classifies each leg on its own scale. A 25–40-pip leg in a 54-pip box reads "trend" | Not scale-aware. Still the admission basis for **EMA pullback** (state table, direction rule) |
| Trend-independent exemption (9 Dec) | Takes the trend strategies out of the regime's admission and premise management | Also takes them out of range awareness in management |
| `SLOW_GRIND_RANGING_REFUSAL` | Owner set it off on 21 Dec, consistent with Slow Grind's purpose | Correct. A blanket refusal is not the answer, and none is proposed |
| PMA, read within the H4/H1 structure (live since 03:53 today) | Names the leg a "range rotation" toward the opposite edge | The verdict is direction only. It does not ask whether the destination edge has already been reached or tested |
| Structural opportunity record (O1, live 07:15) | Records room to the first **Major** zone ahead | A range edge is not necessarily a Major zone, so the rotation's destination is not in it |
| Open-position reassessment (P5) | Display only | No management follows the rotation's destination or a rejection there |

The three stages:
- **Recognising** the opportunity: Market Intelligence and the PMA do this.
- **Anticipating** its destination: the range's opposite edge is known, but nothing uses it.
- **Managing** the trade: there is nothing for rotations.

## 4. Proposed functional changes (for approval; nothing is built or changed)

All of these use existing Market Intelligence, shared-structure and PMA outputs. None introduces a new analyser, indicator or number.

**R1. The PMA states a rotation's destination and whether it has been reached** (information; changes no verdict).

Within a range Market Intelligence recognises:
- the destination of a rotation is the regime box's opposite edge;
- the rotation is **at its destination** when Market Intelligence's own edge event for that edge is "testing" or "rejected" after the leg began;
- the reading publishes the destination, the room to it, and "at destination".

**R2. The structural opportunity record adds the range destination** (record only, as with O1). When the regime is RANGING, record the edge ahead and the room and ratio to it beside the Major-zone figures. O1's reward stays Major-zone only, as you decided.

**R3. A decision for you: what "rotation at its destination" means for admission.** Today it would read "supported" (the move continues in the idea's direction). Options:
- (a) **Record only.** Admission is unchanged, and the evidence from R1 and R2 builds up.
- (b) **Unresolved.** It admits, under the existing "unresolved admits" choice, so in practice the same as (a) for ordinary ideas. It would refuse an idea opposite an open position under the `pma` rule.
- (c) **Contradicted** for an idea continuing into the reached edge. That would have refused 02:35 and 02:48. It would not refuse a breakout beyond the edge, which is Breakout's own setup, or a rotation away from the edge.

Option (c) is an admission change. It applies only to strategies whose PMA validation is on (Slow Grind, Range Trade), so EMA pullback would still need R4.

**R4. A decision for you: EMA pullback's premise.** It is the only active strategy still admitting on the Market Analyser's 5-minute state. Options:
- keep it, as the rebuilt methodology you preserved;
- or give it the PMA validation step, as Slow Grind and Range Trade have, with no change to its own setup.

**M1. Management, display first.** For an open trade whose movement is a rotation:
- display its destination edge, the room left, and Market Intelligence's events at that edge (reached, testing, rejected);
- mark where the existing premise management (REGIME_MANAGEMENT M-3, rejection at the destination, already live for Range Trade and Level Reversal) would act.

Any actual action for Slow Grind or EMA pullback is a separate decision for you, because the trend-independent exemption removes premise management from them.

**H1. Trading hours, for your decision.**
- The three overnight entries (01:45 on 21 Dec, and 02:35 and 02:48 today) were all inside a quiet Asian-session range or correction.
- Slow Grind and EMA pullback have their own hours, which allow overnight entries. The other strategies use the existing 06:00–20:30 UK window.
- No new hours are proposed. Options:
  - keep their own hours;
  - or apply the existing 06:00 UK start (`NEW_TRADES_FROM`) to one or both.

**Recommendation:**
- Build R1, R2 and M1 now, as one display-and-record release. They make the destination and the room visible for every entry and open trade, with no change to trading.
- Decide R3, R4 and H1 on the evidence they produce, or now if you prefer.
