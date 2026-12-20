# Level Reversal recovery: trace and design for owner decision (20 Dec 2026)

Research only. Nothing was changed on the live bot, in `/opt/autobot` or in `.env`. No P&L figures; the only exit evidence is which of a trade's own stop or TP was touched first.

The evidence base is in three places:
- the dossier, `~/research/strategy_dossiers_20261220/dossier_level_reversal.md`;
- the functional trace, `~/research/level_reversal_trace_20261220/out/trace.md` and `trace.jsonl`;
- the live build e6e8fad, replayed with A–C on and TRADING off, over 26 Oct – 18 Dec (8 weeks).

## 1. Purpose and where it operates in the movement

Purpose: take the turn away from a strong fixed level (S2, R2 or a 00 round number) at the end of a leg into it.
- The level must be reached or slightly overshot: up to 12 pips at S2/R2, 5 at a 00.
- The turn must be confirmed: a reversal candle, then a confirmation candle, then a break of the confirmation candle.
- Owner, 8 Nov: "The reversals at 00, S2 and R2 have the most historical evidence."
- Any phase, either direction, except a 5-minute consolidation.

The setup, levels, allowance, stop (6 beyond the furthest point) and TP 20 are unchanged since 8 Nov. **The original setup does not need restoring.** What has changed is the layers around it (dossier §3).

How the movement-led pieces fit:
- **The price validates:** the strategy's own rejection watcher does this already (pierce → reversal → confirmation → trigger).
- **The higher timeframe informs:** the Market Intelligence hourly structure says which leg arrived at the level. Was it the hourly movement, a correction against it, or a move inside an hourly range?

## 2. What the trace shows

- **Setups:** 2218. **Ideas:** 454. **Entries:** 30.
- **Refused at admission:** 288 ideas. **Refused at the order stage:** 136.
- Pierce to idea: median 20 min (max 235). Level to entry: median 6.9 pips (max 26.2).

**The hourly structure at the idea, and what happened to the idea:**

| Hourly structure vs the trade | Ideas | Entered | Main refusals |
|---|---|---|---|
| Ranging | 254 | 2 | A-2 no edge event at its boundary 137, A-2 chasing 57, hours 25, RT-3 20, rule 3 6 |
| Moving with the trade | 102 | 16 | B 25, hours 21, one at a time 26, state table 6, rule 3 3 |
| Moving against the trade | 98 | 12 | A-3 chasing 25, hours 17, one at a time 11, state table 13, rule 3 10, rule 12 9 |

**Which of the trade's own stop or TP was touched first**, by the hourly structure at entry. These are thin, in-sample figures, given for description only:
- Moving with the trade: TP first 9, stop first 2, neither 5.
- Moving against the trade: TP first 1, stop first 3, neither 8.
- Ranging: stop first 2.

## 3. Market Analyser dependencies and the proposed replacement (each needs your decision)

Three things read the 5-minute Market Analyser state:
- **The state table.** It refuses a level reversal in a 5-minute consolidation. RT-1 already skips it when the hourly regime is ranging.
- **Rule 3, counter-trend tiring.** A level reversal against a 5-minute trend or emerging trend needs the hourly MACD histogram tiring. The level reversal is its only live user.
- **Rule 9, one view.** It refused 1 idea in 8 weeks.

The proposal is a switch, **LEVEL_REVERSAL_HOURLY_STRUCTURE**, off if left out. It covers L1 and L2 below; each has options for you to choose between.

- **L1: the state table's consolidation refusal (19 ideas; 13 against the hourly movement, 6 with it).** A 5-minute consolidation has no hourly equivalent outside a range, and inside an hourly range the level reversal already runs without the state table (RT-1).
  - (a) Remove the state table for the level reversal in every regime. Market Intelligence admission (A-2/A-3/B/C/X-1/RT-3) and the order-stage rules decide, as RT-1 already does in a range.
  - (b) As (a), but refuse when the hourly layer reads "not enough structure".
  - (c) Keep the 5-minute state table, and so keep the Market Analyser dependency.
- **L2: rule 3's counter-trend test.** "Against the trend" would read the hourly movement direction instead of the 5-minute TREND/EMERGING state:
  - established trend → its direction;
  - temporary correction → the trend it corrects;
  - emerging trend and developing reversal → their direction;
  - ranging or not enough structure → no direction, so rule 3 does not apply.

  This is the mapping already sent for Slow Grind. The MACD tiring test itself is unchanged.
  - Of the 19 rule 3 refusals, 9 would no longer meet the test: 6 in hourly ranging and 3 with the hourly movement.
  - Ideas against the hourly movement that rule 3 passes today would newly need the tiring test. The build's demonstration will count them.
  - (a) Switch rule 3's input to the hourly direction.
  - (b) Keep the 5-minute input.

Out of scope and unchanged, under "preserve existing safety rules and trade management":
- rule 9;
- rule 12;
- one at a time;
- the emerging ladder;
- Phase 5/6 structural management.

## 4. A material finding about Market Intelligence admission (no change proposed)

When the hourly regime is ranging, A-2 lets a level reversal through only at the range's edge: the regime's latest edge event must be at the trade's boundary (`analyser/regime.py` `_admission`, A-2).
- In the trace, 194 of the 254 ranging-regime ideas were refused this way. Only 2 entered.
- In these cases S2, R2 or the 00 sat a median 26 pips inside the trade's own edge of the hourly range (median range width 55 pips; "no edge event" refusals). The strategy's own level is overruled by the range edge.
- A-2 is owner-approved (P4, PD-09 "do not chase price after rejection") and belongs to the unified-architecture session. It is part of the Market Intelligence admission that the brief says must not become another admission mechanism.

**Decision needed:** inside an hourly range, should the level reversal's own level count, or only the range edge (today's rule)? Any change would be specified with the unified-architecture session first. No number is involved.

## 5. Other owner questions from the dossier

1. **Side check (16 Nov, 51e1960).** A sell only if the pierce candle opened at or below the level (and the mirror for a buy). It was approved, then lost in the 19 Nov rollback and never withdrawn on its own. Restore it behind a switch (off), or treat it as withdrawn?
2. **Untimed trigger.** C now stops a later, worse entry on the same rejection. A fresh pierce can still trigger late: 18 Dec 08:03 came 30 min after the pierce at 19.7 pips. Any limit needs a number from you.
   - Range seen in the trace (pierce to idea): Q1 15, median 20, Q3 25, max 235 min. For entries: max 35 min.
   - A range to choose from: no limit, 30, 35, 45 or 60 minutes. A distance alternative would be 10, 12, 15 or 20 pips from the level.
3. **Level set.** Confirm that the 15 Nov reversion (b5ca37a, "back to step 3") removed the pivot, 2-at-once and the pivot TP. The 8 Nov set (S2, R2, 00) would then be operative.

## 6. 18 December in this replay (A–C on)

- **06:10 BUY:** refused by B, the journey arriving at Major 12810.5. The 06:05 BUY was refused by the state table.
- **08:00 SELL:** refused by C, which kept the 07:40 A-3 limit of 12800.6.
- **12:00 SELL:** entered at 12792.6. The hourly structure was an established up trend (against the trade). Its stop was touched first, at 13:40.
- Three ideas that day were refused by the state table (06:05, 11:10, 12:55).

## 7. Next step

Once you have answered L1, L2 and the questions in sections 4–5, I'll build the chosen options:
- behind the switch, off;
- with acceptance tests and the scoped tests;
- with the same 8-week demonstration plus the independent weeks;
- then into the release candidate.

Range Trade recovery continues in the meantime. Its functional trace is running.

## 8. Check by the unified-architecture session (20 Dec): no objection, with conditions

**L1, said plainly.** For the level reversal, the state table refuses only a 5-minute consolidation; every other state is "any". So option (a) means the 5-minute state table no longer constrains the level reversal at all. The build would add a self-contained branch in the same chain as the Breakout and Slow Grind ones. Regime admission (A-2, A-3, B, X-1, RT-3) would still run after it, and so would C.

**L2.** In a temporary correction, "against the trend" uses the hourly layer's `trend` field, the trend being corrected, as for Slow Grind. B and C do not read rule 3.

**The A-2 question.** C keeps the limits that A-2's band and RT-3 set. A change to what counts inside an hourly range would move C's kept limits with it, so any such change will be specified with that session before it is built.

**Tests the build will carry, with the switch on:**
- 18 Dec 06:10 BUY is still refused by B.
- 18 Dec 08:00 SELL is still refused by C at 12800.6, on both the live and the finished-candle path.
- A synthetic case: a 5-minute consolidation in AT BARRIER, with the journey, is refused by B.
- Both admission-correction test files, with the switch on and off.
- On the release candidate: the Breakout, Slow Grind and Level Reversal switches all on together. Each change touches only its own strategy, and RT-1 keeps its place for the level reversal in RANGING.

## 9. Owner decisions (20 Dec 2026)

The owner's decisions, from two messages:
- **L1:** "Approve option (a). Remove the Market Analyser state-table restriction entirely for Level Reversal."
- **L2:** "Approve option (a). Use hourly structural direction for the counter-trend assessment. During a correction, reference the established trend being corrected."
- **Inside a range:** "Level Reversal must recognise valid rejections at its own significant levels inside an hourly range, rather than being restricted to the range boundary. Work with the unified-architecture session to preserve correction C and demonstrate the revised admission behaviour before activation." Also: "Do not introduce additional arbitrary admission restrictions."
- **Side check:** "Restore the previously approved approach-direction check from commit 51e1960."
- **Trigger timing:** "Do not introduce a new expiry or distance threshold."
- **Level set:** "Retain S2, R2 and round numbers ending in 00. Confirm the deliberately withdrawn pivot changes remain withdrawn."

The pivot changes remain withdrawn: b5ca37a reverted them on 15 Nov, and the level set at e6e8fad is S2, R2 and 00.

What will be built, each behind its own switch, off if left out:
- **LEVEL_REVERSAL_HOURLY_STRUCTURE:** L1(a) and L2(a).
- **LEVEL_REVERSAL_SIDE_CHECK:** the 51e1960 check, restored as it was. A level counts for a sell only if the piercing candle opened at or below it, and for a buy only if it opened at or above it. A candle opening exactly on the level counts both ways.
- **LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE:** inside an hourly range, a confirmed rejection of the strategy's own level can be admitted, with a chase band whose refusals carry a limit that C keeps. It is being designed with the unified-architecture session, and the design will be added here.

Unchanged:
- the level set;
- no expiry or distance limit;
- B, C, A-3, X-1 and RT-3;
- rules 9 and 12;
- one at a time;
- management.

## 10. RT-3 parity: on its own switch, not approved (owner, 20 Dec)

> "Not approving RT-3 parity yet. Put it on its own switch, separate from LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE, off unless set. In tonight's demonstration, show me each case it changes: date, time, level, the entry it lets through, and what price did next. I'll decide after that."

RT-3 parity is now a separate switch, **LEVEL_REVERSAL_OWN_LEVEL_REACH**, off if left out. It works only when LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE is also on.

The demonstration will list every case it changes with:
- the date, time and level;
- the entry it lets through, and the limit it would otherwise have been refused at;
- what happened next at the order stage;
- which of the stop or TP was touched first, and the price excursion.
