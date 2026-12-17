# A tick-level directional assessment beside STP: findings and proposal (17 Dec 2026)

**Owner, 17 Dec:** "Investigate whether a tick-level directional assessment, potentially a version of NMS, could complement STP… STP remains responsible for structural planning. The proposed NMS capability would provide continuous directional assessment. Investigate and propose an approach only."

This is read-only. Nothing was built or changed.

## 1. What "SELL before the hour, BUY after" actually was
- **The planner's 4-hour direction was BEARISH all day.** Every hour it works out **both** a SELL plan (with the 4h direction) and a BUY plan (against it) (`data/planner/GBPUSD/recommendations.jsonl`, paired `analysis` events).
- **Which plan becomes the new recommendation depends on duplicate suppression and zone breaks, not on a new view of direction.**
  - **17:00:**
    - The 16:00 hour closed at 12775.7, 25.4 pips above SELL 187's zone, so 187 went BROKEN (l.2271).
    - The SELL plan for the new zone 12775.7–12782.4 was **not issued**: "the same identity and primary destination 12750.3 as …0200-177, which already reached it".
    - Only BUY 188 was issued (l.2272–2274).
  - **13:00:** the SELL plan was again a duplicate of 177, so only BUY 183 was issued.
- **So the dashboard's "flip" is real, but it is a publication artefact.** The planner never changed its view of the market at the hour turn.

## 2. NMS as it was (audits of the previous bot; its code is not on this server)
**None of NMS was tick-level:** "No tick data, no 1-minute data, no H4 data, no weekly, no daily" (`nms_audit_for_new_bot_20261106.md:85`). All five pieces ran on finished 5-minute candles.

| Capability | What NMS did | Fastest decision |
|---|---|---|
| Directional pressure and momentum | No pressure measure. Session-trend v3 scores (M5 MACD; EMA 7>13>21 stack; momentum capped at 1 point) plus the companion "demonstrated direction" (M5 confirmed swings; change of character on 3 M5 closes beyond a swing + 2 pips) | about 15 min (3 closes) |
| Trend exhaustion | Six families on M5 (rejection, MACD, structure, failed extension, compression; level reaction never active). CONFIRMED with 2 families incl. 1 independent; no debounce | 1 M5 close; flaps |
| Watch & Wait | Sticky state after exhaustion against a trend; out by a close past the stored extreme (continuation) or a fresh reversal signal at a level defended once (reversal); no maximum duration | M5 closes |
| Pullback vs reversal | No classifier of its own; only Watch & Wait's two ways out | — |
| Emerging direction | v3 score ≥ 3 with a structural anchor, then 2-candle persistence | ≥ 2 M5 closes after the anchor |

**Recorded weaknesses:**
- Lag by design: median 15 minutes and 8.4 pips, p90 120 minutes (`trend_v3_vs_nms_direction_disagreement_20260925.md:383-384`).
- Components disagreed with each other.
- Exhaustion and the companion regime flap; Watch & Wait sticks.
- Indicators vetoed clear structure (16 Sep: 51 down-structure bars, 0 read as trend down).

## 3. What AutoBot already has, and what has been measured
- **Market Analyser:** a 5-minute state machine that carries NMS's values (marked "161" in `config/settings.toml`). Consolidation plays the part of Watch & Wait.
- **Market Context:** hourly and 4-hour.
- **The only true tick-level direction logic is the two tick strategies:**
  - Momentum: 30 pips beyond the last 60 minutes' extreme.
  - LSR: a narrow 30-minute range with a 4-pip retreat from its extreme.
  - Both are independent of the analyser and the planner.
- **Measured before:**
  - **Exhaustion / end of trend:** 47% of end calls were followed by a reversal; random moments at the same pullback depth, 45–46%. Calls came a median 18.4 pips and 50 minutes after the extreme. "The only thing that separates a pullback from a reversal is how far price has already come back. That is the outcome itself" (trend exhaustion research, 4 Dec).
  - **TD Sequential / DeMark:** no advance warning and no pullback-vs-reversal separation (4–5 Dec). Your decision P6-D3: no predictive exhaustion.
  - **Emerging direction:** price after "emerging trend" behaves like price at any random moment over 1–3 hours. Only 9% became a trend. "Trend" itself did separate: a 10-pip move within 2 hours 36.6% vs 17.7% at random (`m5_state_machine_simplification_assessment_20261209.md:26, 117-119`).
  - **Tick momentum:** a small positive average per trade when *following* moves (+1.8 pips over 103 trades), but it "cannot distinguish new move vs exhausted move at structure, by construction" (15 Dec).
  - **STP's own direction:** 51.6% over 4,254 four-hourly decisions; no directional edge against a matched baseline (20 Nov, 14 Dec).

## 4. Today's STP entries against the tick information at entry
- **Method:** the measures were fixed before any outcome was looked at: net change over 60 s, 5, 15 and 60 min; up-tick share; position in the 30-minute range; time since the 30-minute high and low; 5- and 20-minute average slopes; a 7-sign vote.
- **Scale:** 10 STP trades, 9 distinct entry moments. One day, descriptive only.

| Entry | Rec | Tick vote at entry | Outcome |
|---|---|---|---|
| 08:03 | 176 BUY | down (−7) | **+20.35** (up) |
| 08:35 | 177 SELL | up (+6) | −8.0 (up) |
| 10:52 | 177 SELL | down (−3) | −1.7 (news close) |
| 12:30 | 173 BUY | mixed | 0.0 (up) |
| 14:01 | 173 BUY | down (−6) | −8.9 (down) |
| 14:05 | 184 BUY | down (−6) | −11.1 (down) |
| 15:01 | 186 BUY / 185 SELL | **down (−4), identical for both** | **BUY +30.45 / SELL −16.7** (up) |
| 16:00 | 187 SELL | up (+5) | −10.1 (up) |
| 17:00 | 188 BUY | up (+3) | −11.6 |

**What the ticks showed:**
- Simple tick flow often turned **before** the hourly planner:
  - up at 15:46, 14 minutes before the 16:00 SELL 187 and 74 minutes before the 17:00 BUY 188, by which time most of the move (about +49 pips) had happened;
  - down from 13:37, 23 minutes before the 14:00 BUY 184.
- At 14:00 and 16:00 the tick flow pointed against an STP trade that then lost. Overall the vote matched the eventual move in 5 of 7 decided cases.

**What the ticks did not show:**
- **185 vs 186:** at 15:01 every tick measure was the same for both (one second apart), and the vote pointed **down**, to the losing SELL. The lasting up turn came at 15:46, about 4 minutes before the outcome was settled at 15:50.
- **As a veto:** "do not enter against the tick flow" would have removed today's **two best** STP trades (176 +20.35 and 186 +30.45). With the four losses it would have avoided (−38.1), it nets −12.7 pips.
- **False turns:** with a fixed rule (15-minute net change crossing ±5 pips) there were 30 turns between 07:00 and 17:36. Only 10 lasted 30 minutes; 20 were false. They cluster exactly where STP works: in the 15:00 zone test (6 turns between 15:03 and 15:41), around the 12:00 news (7) and after 17:00 (3).

## 5. Assessment
1. **The weakness you describe is real.**
   - STP decides direction once an hour on structure, and in a zone that contains price it can hold both directions at once (OD-33).
   - Its direction has measured at chance, and so have the candle-based exhaustion, emerging and pullback-vs-reversal readings that NMS used.
2. **Rebuilding NMS as it was would not address it.**
   - NMS was candle-based and lagging by design.
   - Its exhaustion, Watch & Wait and emerging parts are the same ideas AutoBot has already measured at chance.
   - A tick-priced version of candle indicators reintroduces intrabar repainting.
3. **The tick-native parts are pressure and displacement.** Price against rolling extremes, run speed, retreat from the extreme, and whether price is beyond STP's own levels. These can run continuously, as Momentum and LSR already do, without the analyser.
   - Today they turned earlier than the planner at several hours.
   - At the moment of an STP zone entry they flap: the zone is where price is contested, so a tick reading is least reliable exactly where STP needs it.
4. **Today's evidence does not support any role that changes STP's trades yet.** It contradicts using the tick reading as an entry veto (it would have removed both winners) and as a tie-breaker at entry (it picked the loser at 15:01). It is one day with 10 trades.
5. **Where a continuous reading looks most plausible** (inference, untested): *after* entry and *between* hourly analyses.
   - It would recognise, faster than the next hourly close, that price has left the zone in one direction. At 15:46, for example, it would have read the zone as resolved upward, against the open SELL.
   - That is a trade-management or invalidation question, not an admission rule.

## 6. Proposed approach (for approval; nothing built)
**Stage 0: an observe-only "tick direction reading" beside STP**
- It computes continuously from the broker ticks the bot already logs, with a small, fixed, pre-declared set of measures:
  - net change over 5/15/60 minutes;
  - position in the 30-minute range and time since its extremes;
  - an up/down/mixed state with a fixed persistence rule;
  - whether price is beyond the active STP zone edges.
- **It records only.** For every STP recommendation, zone entry and open STP trade it would log the reading at entry and each time its state changes.
- **What it would not do:** affect any order, change any rule, read the analyser, or replace bounce confirmation. STP keeps its entry zones.
- **Your rule "the live demo is the judge":** it is judged on live records only, over an agreed period (suggested: 4 weeks), against a **matched baseline**: the same reading at random moments inside STP zones. The tests would be fixed in advance:
  1. Does the reading at entry separate STP winners from losers better than the baseline?
  2. When BUY and SELL share a zone, how often does the reading pick the side that reaches its primary first?
  3. After entry, does the reading's first lasting turn against the trade come **before** STP's own hourly invalidation, and how many pips would that have saved or cost?
  4. How often does it turn falsely inside STP zones?
- **Only if one of these passes** would a role be proposed, and then as its own decision: trade management after entry, the choice between opposing plans, or none.

**Separately, a transparency point (no behaviour change):** the planner works out both directions every hour, but publishes only one when the other is a duplicate. Showing both plans, and why one was not issued, on the STP tab would make clear when a "flip" is a publication artefact rather than a new view. That would be a dashboard change and needs your approval.

## Decisions requested
1. Approve Stage 0 (observe-only tick direction reading, recorded only) for build after the EMA Pullback work; or reject it.
2. If approved: the evaluation period, and tests 1–4 as the pre-declared criteria.
3. Optionally: show both hourly STP plans and their not-issued reasons on the STP tab.
4. Still open from earlier today: may both sides of one zone open (defect register Q3)? And the false-alert correction, (a), (b) or (c).
