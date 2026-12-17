# STP 185 (SELL) and 186 (BUY) at 15:00, 17 Dec 2026: findings

**Owner, 17 Dec:** "investigate the 15:00 STP recommendations 185 and 186… Report findings only. Do not introduce another admission rule or change STP behaviour without approval." This is read-only.

**In short:**
- The planner makes a separate plan for each direction. A Major zone that contains the price counts as resistance for the SELL and as support for the BUY.
- The approved design (OD-33) allows both and relied on "the existing strategy confirmation" to pick one. STP structural has had no confirmation step since zone entry (14 Dec).
- The only selector left is the zone-entry suspension (OD-Z5), which holds only while both sides are eligible **on the same tick**.
  - It held for 47 seconds. Then the bid went 0.1 pip below the zone, so the BUY alone was eligible and was sent.
  - Once the BUY was open it was no longer eligible, so the next tick sent the SELL alone.
- Both entries follow the approved rules as written and as built. The information recorded at 15:01 was mixed and would not have picked the right side.

## 1. Why both directions were valid
- **One plan per direction:** with `STP_BIDIRECTIONAL` on, the planner plans each direction separately (`planner/opportunities.py:282`).
- **Which zones each side looks at:** for a SELL, zones above or containing price; for a BUY, zones below or containing price (`planner/assess.py:291-292`).
- **The zone:** price 12730.1 was inside 12726.7–12734.8, a Major zone with 3 families and 4 tests. Its levels: previous-day low, 4h and hourly swing lows 12726.7, hourly swing low 12734.8, New York session low, and daily swing high 12728.0. So it was NEAR for both sides.
- **The labels come only from the relation to the 4-hour direction, which was BEARISH, with condition EXHAUSTION (OD-06/OD-16):**
  - SELL, with the 4h direction: "corrective reversal".
  - BUY, against it: "countertrend reversal".
- **Evidence:** the direction and condition evidence in the two records is word for word the same (`data/planner/GBPUSD/issued.jsonl` lines 182–183).
- **Projection:** in both, every projection use shows `applied: false`. R2 was refused: for the SELL "C3: reward 15.1 is less than 1 x the risk 90.9", for the BUY "no active M15/H1 TDST beyond the zone break". The destinations were structural.

## 2. What separated the two scenarios
| | 185 SELL | 186 BUY |
|---|---|---|
| Expected | "UP into resistance, then DOWN" | "DOWN into support, then UP" |
| Hourly-close invalidation | at or above 12737.8 | at or below 12723.7 |
| Destinations (intermediate / primary / extended) | 12715.5 / 12711.6 / 12600 | 12740.7 / 12740.7 / 12775.7 |
| Broker stop / take-profit | 12743.4 / 12600 | 12718.1 / 12775.7 |

- Only the direction price left the zone separated them. Their invalidations sit 3 pips beyond opposite edges, 14.1 pips apart.
- The 15:00 hourly candle closed at 12748.2. That broke the SELL (BROKEN at 16:00) and took the BUY to its primary at 15:50 (`recommendations.jsonl` 2260, 2262).

## 3. Mechanisms meant to choose between them
| Mechanism | Did it choose? |
|---|---|
| Planner / tracker (OD-17: one opportunity per direction per hour) | No; neither ends the other |
| Lifecycle | Both WAITING 15:00:07, both ACTIVE 15:10 |
| **Zone-entry opposite-direction suspension (OD-Z5, `trading/stp_zone_entry.py:322-331`)** | **Yes, while both were eligible on the same tick.** 15:00:13: both suspended. 15:01:00: bid 12726.6, 0.1 below the zone, so the SELL was "awaiting zone entry" and the BUY (ask 12728.1) was sent, opening at 12727.8. 15:01:01: bid 12726.7 on the zone edge; the BUY's visit was now "position open", and open or pending visits are removed before the conflict check (`:293-298`), so the SELL was sent and opened at 12726.7 at 15:01:02 (`data/records/GBPUSD/decisions.jsonl` 12875–12884) |
| One trade per visit (D-8) | No: separate keys `…185#t1` and `…186#t1` |
| One each way (D-10, `safety/rules.py:128-133`) | Allows one BUY plus one SELL |
| Opposite-position rule 12 (`OPPOSITE_POSITION_RULE=all`) | STP structural is exempt both ways (`safety/rules.py:258-260`; design D-10/rule 12, kept by RST-01) |
| Market context / regime admission | Recorded only; STP is independent (P-STP-IND). Both ideas `allowed: true` |
| Observe-only forecaster | BUY "INSUFFICIENT_EVIDENCE"; it controls nothing |

## 4. Consistency with the approved design and the opposite-position rules
- **OD-33** (integration design rev 3.2, line 186): "Simultaneous BUY and SELL opportunities at the same zone are permitted; the existing strategy confirmation decides which materialises; no additional directional filter." Your 4 Dec closure confirmed it.
- **OD-Z5** (14 Dec): suspension "only when both are eligible at the same tick"; for identical zones "the spread decides". Alternatives trade "subject to the sender's one-each-way and opposite-position rules (unchanged)".
- **D-10:** "At most one open STP trade each way". STP trades are left out of rule 12 both ways.
- **Verdict:** opening both was **consistent** with the approved text and with the code.
- **The gap:**
  - OD-33 assumed a confirmation step would pick one side. Zone entry (14 Dec) removed confirmation for STP structural. OD-Z5 picks only on ticks where the spread lets just one side in, and stops holding the other back once that side is open.
  - The executor defect register asked this directly (Q3, line 368): "A live BUY ID and a live SELL ID with overlapping zones… Under the one-each-way rule both could open. Is that intended?" I found no recorded answer covering both being open together; OD-Z5 answers only the same-tick case.
  - No test covers a second side opening while the first is open. The identical-zones test closes between the two sides (`tests/functional/test_stp_zone_entry_20261214.py:561`).
  - So today's result, both opening a second apart and decided by a 0.1-pip bid move, follows from the approved rules but was never itself decided.

## 5. Could the information at 15:01 have picked the correct side?
**Pointing down:**
- 4h BEARISH: lower highs and lower lows, EMAs falling, below EMA100.
- Daily lower highs and lows; price below the daily and weekly pivots.
- 5m analyser "emerging trend down" since 13:45.
- Hourly context: emerging trend down from 14:25, regime "AT BARRIER down".
- The 1h reversal-extent median 12715.7 lay below.

**Pointing up:**
- Condition EXHAUSTION, with momentum not confirming the new low.
- The 4h journey "rejected at destination" at 14:15.
- The 14:00 hour swept below the previous-day low to 12720.2 and closed back inside; the 12:00 hour had wicked to 12711.6 and recovered.
- A 5m TD buy setup perfected at 14:15, its risk level 12725.8 intact.
- The 4h reversal-extent median 12798.9 lay above.
- The day's range was already 1.07 ADR.

**Neutral:** the observe-only forecaster read "no clear H1 trend". After entry the system's own readings kept flipping (5m up, down, consolidation, down, up between 15:10 and 15:50).

**Conclusion:** the records at entry were conflicting. No recorded field, and no mechanism meant to choose, pointed clearly one way. Only the price leaving the zone, confirmed by the 15:00 hourly close at 12748.2, separated them. This finding comes from the stored records only, with no new testing.

## For your decision (nothing built)
**Q3 of the executor defect register:** when a BUY and a SELL plan share or overlap a zone, may both open (as today, by OD-33 + OD-Z5 + D-10), or should one open side hold back the other?
