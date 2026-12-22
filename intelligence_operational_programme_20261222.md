# Making the existing intelligence operational: one implementation programme and the decisions for approval

22 December 2026. Production bd9e90e.

This programme uses existing components only: no new analyser, no new switch, no recording-only release. The decisions in section 3 are for approval; on approval the whole programme is built and tested as one release candidate.

## 1. What operates today, and what only records or displays

| Capability | Operational (decides entries or manages trades) | Record or display only |
|---|---|---|
| Market Intelligence: H4, hourly classifier, regime, journey, barriers | Regime admission for Range Trade and Level Reversal (Phase 4, RT-3); Breakout's hourly-range setup; Level Reversal's hourly structure; Breakout's at-barrier refusal | Context for Slow Grind, EMA pullback and Breakout. The trend-independent exemption (9 Dec) removes the regime from their admission **and** from their management |
| STP | Its own strategy end to end: zones, stop, targets, break-even stepping, risk exit. Its movement is a basis for the PMA validation | Its destinations are not used by the other strategies' management |
| PMA | Slow Grind and Range Trade validation (contradicted refuses); the opposite-position rule `pma` | Open-position reassessment; Breakout and Level Reversal validation are built but switched off; EMA pullback has none |
| Structural opportunity (room, available R:R) | – | Recorded only (O1) |
| Rotation destination (room to the range edge, edge reached) | – | Displayed only (built today, on branch) |
| Destination-based trade management (`REGIME_MANAGEMENT`; X-2 developing reversal, on) | M-2 arrival: half close and stop to break-even. M-3 rejection: close. M-4 invalidation, or a trend premise lost to a range: close. X-2: stop to break-even if in profit. **Only for trades with a premise: Range Trade and Level Reversal** | – |
| Market Analyser 5-minute state | EMA pullback admission (state table, direction rule); the emerging ladder (stop steps keyed on the analyser's "emerging" state) | – |

**Why the intelligence is not used through the trade lifecycle:**
1. **Slow Grind, EMA pullback and Breakout trades get no premise**, for two reasons:
   - the trend-independent exemption removes it;
   - inside a range, `premise()` gives one only to the reversal-type strategies.

   So no destination, arrival, rejection, consolidation or reversal ever manages these trades.
2. **Room and structural R:R are measured, but nothing decides on them.**
3. **The PMA judges direction only.** It does not judge whether the movement's destination is already reached.
4. **EMA pullback and the emerging ladder still run on the Market Analyser's 5-minute state.** That is the layer the architecture replaces.
5. **The PMA's open-position reassessment acts on nothing,** including failed extensions.

## 2. The programme (existing machinery throughout)

| Stage | What | Reuses |
|---|---|---|
| Admission | One validation step, the existing PMA validation, judges three things: (i) the movement materialising, (ii) its destination not already reached, (iii) the remaining room against the strategy's own stop | PMA validation, the rotation destination, O1's room and R:R |
| Management | Every directional trade gets the existing premise: a trend journey, or inside a range the rotation toward the far edge. The existing M-2/M-3/M-4/X-2 then manage arrival, rejection, invalidation, consolidation and developing reversal | `premise()`, `REGIME_MANAGEMENT`, `exhaustion_event` |
| Continuous reassessment | The PMA's open-position verdict uses X-2's existing action: a contradiction or failed extension against an open trade in profit moves its stop to break-even, and never widens it | X-2's action, the PMA verdict |
| Removal of a redundant layer | For trades with a premise, the analyser-keyed emerging ladder gives way to premise management. EMA pullback's analyser state table and direction rule give way to the PMA validation | – |

Unchanged:
- STP structural and the tick strategies (LSR, Momentum) keep their own management.
- Stake, stops (never widened), news, hours, account limits and every safety rule stay as they are.
- No switch is added or removed. The decisions below change behaviour under the existing `REGIME_MANAGEMENT`, `TREND_STRATEGIES_INDEPENDENT` and `PMA_VALIDATION_*` switches.

## 3. Decisions for approval (with recommendations)

| # | Decision | Recommendation | 21–22 Dec effect, on the recorded readings |
|---|---|---|---|
| D1 | **Destination management for Slow Grind, EMA pullback and Breakout.** `TREND_STRATEGIES_INDEPENDENT` keeps their admission exemption but no longer removes their premise. Inside a range, Slow Grind and EMA pullback get the rotation premise (the far edge as destination, the range breaking against them as invalidation). Breakout keeps no premise inside a range, because its destination lies beyond the range. In a trend, it gets the journey premise | **Yes** | The 02:35 Slow Grind sell: M-2 arrival at the floor test at 02:45 (half close, stop to break-even), then M-3 at the floor's rejection at 03:20 (close). The 02:48 EMA pullback sell: M-3 at 03:20 |
| D2 | **Rotation already at its destination = contradicted.** In the PMA verdict, an idea continuing into the edge Market Intelligence last recorded (testing or rejected) is contradicted. A breakout beyond the edge and a rotation away from it are not | **Yes** | Refuses 02:35 Slow Grind (floor on its 8th test). 02:48 EMA pullback also needs D4 |
| D3 | **Structural room at admission.** In the same validation step, an idea is contradicted when its available R:R is below your 0.5 reference. Room is measured to the first Major zone ahead, or to the range destination if that is nearer, against the strategy's own stop. STP keeps its own minimum of 1. Not applied to LSR and Momentum, which have no target and their own trail | **Yes, at 0.5** | Refuses 21 Dec 01:45 Slow Grind (0.1). The 02:48 EMA pullback (4.8/12 = 0.4) once D4 applies. Admits 14:55 EMA pullback (0.7) |
| D4 | **PMA validation for every directional strategy.** Switch on the existing `PMA_VALIDATION_BREAKOUT` and `PMA_VALIDATION_LEVEL_REVERSAL`. EMA pullback's analyser state table and direction rule are replaced by the same validation step, under the existing `PMA_DIRECTIONAL_VALIDATION`. Its own setup, hours and exits are unchanged | **Yes** | The 02:48 EMA pullback is refused by D2 and D3 |
| D5 | **Emerging ladder retired for trades with a premise.** Premise management replaces the analyser-keyed ladder, which stays for trades without a premise | **Yes** | – |
| D6 | **The PMA reassessment acts on open trades.** A contradicted reading or a failed extension against an open trade in profit moves its stop to break-even (X-2's existing action). It never closes, never widens and acts once per trade | **Yes** | – |
| D7 | **Overnight hours for Slow Grind and EMA pullback.** Keep their own hours, or apply the existing 06:00 UK start | **Keep for now**: D2 and D3 address the overnight range entries directly | – |

## 4. Delivery estimate

| Work | Time |
|---|---|
| D1 (premise for the trend strategies; rotation premise; exemption narrowed) | 3 h |
| D2 and D3 in the PMA validation step (destination reached; room and R:R, with stops set as prices taken from the idea) | 3 h |
| D4 (switch lines; EMA pullback's admission path) | 2 h |
| D5 and D6 (ladder key; reassessment action through the existing break-even path) | 2.5 h |
| Targeted tests during development; updating tests that assert the old behaviour, each checked before it is changed | 3 h |
| Acceptance on 21–22 Dec, using the same short trace as today's investigation (no replays) | 0.5 h |
| Integrated commit with the scoped hook | 1 h |
| Full suite once, on the release candidate: four parallel groups, detached, lowest priority | 1.25 h |
| Deployment report | 0.5 h |
| **Total** | **about 17 h; release candidate ready for deployment approval about 24 h after approval** |
