# Momentum and LSR as a continuous directional assessment beside STP: research and design (17 Dec 2026)

**Owner, 17 Dec:** "Investigate the actual internal tick-level analytical machinery within Momentum and LSR… Establish whether these assessments could be made while price remains inside the STP entry zone… Do not simply reinstate NMS or translate its M5 indicators into tick-level equivalents… This remains research and design only."

**Scope:** read-only. Nothing was built or changed.

**Method:** the production Momentum and LSR detectors were re-run over the broker ticks logged from 16 Dec 21:00 to 17 Dec. They reproduce every logged signal at the same times: 213 Momentum and 12 LSR. Their internal state was recorded once a second. Scripts and outputs: `/tmp/claude-1000/s/536116664223/scratchpad/tick_machinery/` (`recon.py`, `state_1s.csv`, `events.txt`, `v15.txt`/`v16.txt`/`v17.txt`).

## 1. What the machinery actually recognises
**Momentum** (`strategies/tick/momentum.py`)
- **On every tick:** the 60-minute highest and lowest bid, held in two monotonic queues together with **the time each extreme was set**.
- **Signal:** when the bid is 30 pips beyond either extreme; 60-second cooldown; 05:30–18:00 UK.
- **Trade machinery:** peak or trough since entry, and the give-back from it (trail 30, then 10 from +20).

**LSR** (`strategies/tick/lsr.py`)
- **On every tick:** the 30-minute high and low, again with the time each was touched.
- **Recognitions:**
  - "compression": range of 15 pips or less, window at least 80% covered;
  - a one-sided "retreat": extreme touched within 15 minutes, bid at least 4 pips back from it.
- **Signal:** only when both hold; 30-minute cooldown.
- **Trade machinery:** 18-pip stop, +20 locks +10, 35-pip trail.

**Recognised every tick, but thrown away unless a trade results:**
1. **Momentum's repeated pressure readings.** It re-fires every 60 s while the condition holds (213 signals, 5 trades). The readings are logged, but nothing reads them.
2. **LSR's retreat flags whenever the range is over 15 pips.** Today that meant 15:00–15:01, 15:15–15:28 and 17:05–17:18.
3. **The age of each extreme.** It is held in the queues and never output.
4. **Signals refused for other reasons:** the safety rules, the news window, or warming up after the 14:20 restart (a 227 s gap in the tick log left Momentum warming up until 15:24).

## 2. Today, against the STP zone visits
| STP entry | Zone (width) | Momentum at entry | LSR at entry | Result |
|---|---|---|---|---|
| 08:03 176 BUY | 12749.5–12760.9 (11.4) | no pressure | compressed; low still being made | +20.35. **LSR BUY 08:11:52, bid inside the zone** |
| 08:35 177 SELL | 12774.2–12776.2 (2.0) | rising, 18.7 up | high 1 s old, no retreat | −8.0. The zone is narrower than LSR's 4-pip retreat |
| 10:52 177 SELL | 12775.7–12784.7 | none | sell retreat on, held back (range 16.2) | −1.7 (news close) |
| 14:01 / 14:05 173 / 184 BUY | 12740.7–12750.3 | **SELL pressure**, new lows every 2–47 s | uncompressed | −8.9 / −11.1 |
| 15:01 186 BUY / 185 SELL | 12726.7–12734.8 (8.1) | **pressure lapsed**: no signal since 14:52; low 14 minutes old | buy retreat on, held back (range 18.1) | +30.45 / −16.7 |
| 16:00 187 SELL | 12740.7–12750.3 | **BUY pressure** (fired 15:58) | high 6 minutes old, back 1.7 | −10.1 |
| 17:00 188 BUY | 12775.7–12782.4 (6.7) | BUY pressure fading: 56 up at 16:31, 30 at 17:00 | **LSR SELL fired inside this zone at 16:48:20** (not taken: busy) | −11.6 |

**The 15:00 visit (185/186), in sequence:**

| Time | What happened |
|---|---|
| 14:40:04 | Bid enters the zone |
| 14:46:53 | Low 12720.2 |
| 14:54 | Momentum's last SELL |
| 15:01 | **Both STP trades open. Neither tick strategy recognises a direction**; the honest reading is "unresolved" |
| 15:14 | High 12740.3, above the zone |
| 15:15–15:28 | LSR's sell retreat is on (held back, range 20) |
| 15:41:11 | The re-test reaches 12720.4 and **fails to make a new low** (failed extension) |
| 15:46:16 | **LSR BUY with the bid inside the zone (12729.9).** The first directional recognition of the visit |
| 15:48:56 | Bid leaves the zone upward |
| 15:50:15–17 | The BUY's primary and the SELL's stop are both reached |
| 15:53:56 | Momentum BUY, 16 pips above the zone |

**Zone visits often began before the plan existed:**
- 15:00 recommendations: price had been inside since 14:40;
- 16:00: since 15:50;
- 17:00: since 16:25.

Each STP entry at the hour came in the middle of a visit, before the visit had resolved. And the same structural zone was simply acted on in both directions.

## 3. The NMS principles against the existing machinery
| Principle | Existing primitive | Status |
|---|---|---|
| Sustained directional pressure | Momentum: distance from the 60-minute extreme, every tick | **Exists** |
| Deteriorating directional progress | Age of the extreme (in the queues); Momentum's distance shrinking as the extreme rolls off (17:00: 56→30) | **State exists, not output** |
| Failed extension | LSR's touch + 4-pip retreat. A failed **re-test** (15:41) needs the previous extreme kept as a reference | **Partial**: one extra memory |
| Exhaustion | Pressure lapsing with no opposing pressure, plus LSR compression; the exits' give-back from the peak | **Composite**: no single primitive |
| Resumption of the original move | A new extreme beyond the reference after a retreat | **Implicit**: needs that memory |
| Emergence of an opposing move | Only LSR's 4-pip retreat (weak, flips) or Momentum's opposite 30 pips (late). **Nothing confirms in between**, e.g. a break of the swing after the retreat | **Missing** |
| Unresolved consolidation vs resolution | LSR compression for "unresolved"; resolution only via Momentum's 30 pips. A break of the compressed range could be computed but is not | **Partial** |

## 4. Can each be recognised while price is still inside the zone?
- **Pressure into the zone: yes, at the entry tick.**
  - 14:01/14:05: down pressure inside the BUY zone. 16:00: up pressure inside the SELL zone. Both trades lost.
  - Pressure argues for continuation through the zone. As you noted, that is consistent with the plan's own path ("down into support, then up"), so it is not by itself a reason against the plan.
- **Deteriorating progress / pressure lapse: yes.** At 15:01: low 14 minutes old, no down pressure since 14:52. At 17:00: up pressure fading.
- **Failed extension and an emerging opposing move: yes, but only in zones of about 8 pips or more, and usually well after the hour's entry.**
  - 08:11, 8 minutes after 176's entry.
  - 15:41–15:46, 40–45 minutes after 185/186's entries, about 3 minutes before price left the zone.
  - In 0.8- and 2-pip zones nothing is assessable.
- **Momentum can never recognise a reversal inside a zone narrower than 30 pips.** It fires 30 pips from the extreme, and the reversal starts at the zone (15:53, 16 pips above it).
- **Raw retreat flags flip inside the zone.**
  - 15:00 visit: buy → sell → both → buy.
  - 14:00–14:47: the buy flag came on 5 times, each time followed by a new low.

## 5. Not reproducing NMS's weaknesses (design principles)
- **Candle latency:** update on every tick from the existing O(1) queues. Lag is then counted in pips, not in finished candles. NMS's median lag was 15 minutes and 8.4 pips.
- **Conflicting components:** one state machine owns the reading. Pressure, the age of the extreme and the retreat are its inputs, not separate voters. Today LSR SELL and Momentum BUY fired 8 seconds apart (16:48:20 / 16:48:28); as inputs to one machine that becomes "up, stalling at 12780.7".
- **Exhaustion oscillation:**
  - Transitions are event-based with hysteresis.
  - A state entered on a failed extension is left only by a new extreme beyond its reference (resumption) or by confirmation of the opposing move, never because a flag switched off.
  - Too many flips within a window makes the reading UNRESOLVED.
- **Persistent Watch & Wait:**
  - A hard maximum, after which the reading becomes UNRESOLVED.
  - A zone reading ends when price leaves the zone or a new hourly plan is published.
- **Indicators vetoing structure:** inputs are ticks plus STP's own zone, destinations and invalidation only. No Market Analyser and no candle indicators. It publishes; it does not gate. STP remains the planner.
- **Restarts:** an explicit UNKNOWN (warming up) state, so a gap in the tick log is never read as a market state.

## 6. Design sketch (research only; not proposed for build)
- **One "tick assessment" per instrument, on every bid.**
  - It reuses Momentum's 60-minute queues and LSR's 30-minute window, retreat and compression.
  - It adds the reference extreme and the post-retreat swing.
- **States:** PRESSURE up/down · STALLING (pressure lapsed, extreme ageing) · FAILED EXTENSION (a re-test short of the reference) · EMERGING (break of the post-retreat swing; the new primitive) · RESUMED (new extreme beyond the reference) · UNRESOLVED (compressed, too many flips, or timed out) · UNKNOWN (warming up).
- **Publishes:** the state, since when, its reference extreme and the reason. For each live STP zone, it also publishes which plan's path the price is currently following ("down into support, then up" or "up into resistance, then down").

## 7. What this establishes
1. **The machinery exists and is causal.** Momentum and LSR already compute, on every tick and independently of the analyser, most of what the NMS principles need: pressure, the age of extremes, compression, retreat, and give-back from a peak. Most of it is discarded unless a trade results. One genuinely new primitive is needed: confirmation of an emerging opposing move.
2. **At the moment STP entered 185/186 (15:01), the machinery could not have chosen between them.** Its correct reading was "unresolved": down pressure had lapsed, but there was no failed extension yet. The distinguishing evidence, a failed re-test at 15:41 and an LSR recognition inside the zone at 15:46, arrived about 45 minutes later, still inside the zone.
3. **So the useful question is not "which direction at the hour" but "when has the visit resolved".** In the cases with an assessable zone today (08:03, 15:00), resolution was recognisable inside the zone, minutes before price left it.
   - Acting on that would mean STP entering on the resolution rather than on arrival. That is close to a confirmation step, which you have said not to reintroduce, and it would change STP's entry behaviour. **That tension is yours to decide.** I have not designed around it.
4. **Zone width matters.** Below about 4–8 pips nothing tick-based is assessable inside the zone.
5. **Pressure into a zone is not evidence against the plan.**

## 8. Evidence and open questions
- **Evidence:**
  - Only 4 days of broker ticks exist (14–17 Dec). One day is descriptive only.
  - A vendor tick archive exists, but its 2024–25 clock offset is unresolved.
  - Under your rule that the live demo is the judge, any study would be observational: how often each state occurs at STP zones, how often it flips, and when resolution becomes recognisable relative to the entry and to leaving the zone. Not a profit replay.
- **Open design values:**
  - the threshold that confirms an emerging opposing move (between LSR's 4 and Momentum's 30 pips);
  - the flip limit and timeout;
  - whether zones narrower than the retreat read "not assessable".
- **Open question for you:** should a continuous assessment inform **when** STP acts within a visit (resolution), **which** of two opposing plans is followed, or **only the management** of open STP trades? Each has a different relationship to your instruction not to reintroduce bounce confirmation.

Nothing here proposes an admission rule.
