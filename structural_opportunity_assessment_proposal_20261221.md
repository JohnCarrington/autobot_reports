# Structural opportunity assessment across the strategies: proposal (not built)

21 December 2026. The owner asked: "Retain counter-trend Slow Grind opportunities and the original pause-high entry mechanism. However, the opportunity must be assessed within Market Intelligence's structural context, including significant intervening support and resistance, protected levels, prospective destination and available risk/reward. Use the existing MI, STP and PMA machinery … Review how to make this existing structural opportunity assessment operational across the strategies."

Nothing has been built. The release candidate `rc/pma-directional-20261221` is unaffected (its full suite is still running).

## 1. What already exists, and what is missing

| Need | Existing machinery | Used at admission today? |
|---|---|---|
| Significant intervening S/R | Market Intelligence barrier map: Major/Moderate zones with their levels and families; `MarketContext.barriers_above/below`, `nearest_barrier`, `room` | **No.** No strategy reads it (ROOM_TO_LEVEL, approved 19 Nov for the two breakouts, was never merged) |
| Protected levels | Hourly protecting swing (the hourly classifier); 4-hour invalidation (H4 layer); 5-minute protected swing (the shared structure) | Only inside the analyser and planner |
| Prospective destination | MI journey (direction, primary/intermediate/extended destination, status); STP plan (entry zone, primary/extended destination, invalidation); range edges (hourly box, regime) | STP uses its own; strategies do not |
| Available risk/reward | The planner's formula (reward / risk, 0.1). The prospective record applies it to a strategy's own entry/stop/target, **only when the idea belongs to an STP plan, and for recording only**. The only approved minimum is STP's `tdst_min_reward_to_risk = 1` | **No** |
| Which movement it is | PMA directional assessment (release candidate): the confirmed 5-minute movement interpreted in the H4/H1 structure (continuation, correction, rotation, new trend …) | P3 (SG/RT) on its direction only |

**Missing:** one composition that puts an idea's own entry, stop and target against these existing facts. Every strategy would receive it, and it would be operational for the strategies the owner chooses.

## 2. Proposed functional changes

### O1. The structural opportunity assessment (composition, no new analyser)

For every idea (strategy, direction, entry, the strategy's **own** stop and target):

1. **The movement.** The PMA interpreted movement and its relations: e.g. "temporary correction, against the hourly and the 4-hour".
2. **Intervening structure.** Every structural level **between the entry and the strategy's own target**, nearest first, each with its source:
   - MI barrier zones strictly ahead of the entry;
   - the **opposing structure's protected level** (the hourly protecting swing and the 4-hour invalidation, when the trade runs against that trend);
   - the opposite range edge (in an hourly range);
   - the zone of an **active STP plan in the opposite direction**.
3. **Prospective destination**, by the movement's category, using the existing sources only:
   - rotation → the opposite range edge;
   - continuation, resumption or new trend → the MI journey destination when the journey runs the trade's way;
   - correction → the first opposing protected level or Major barrier;
   - when the idea belongs to an STP plan → STP's own destination.
4. **Available reward** = entry to the **first obstacle or the destination, whichever is nearer**.
   - **Risk** = the strategy's own stop.
   - **Available R:R** uses the existing planner formula.
   - It is also recorded whether the strategy's own target lies beyond an obstacle, e.g. "target beyond the hourly protecting swing".
5. **Recorded for all strategies** (as D4): on every prospective record and in `pma.json`. Open positions get the same reading, display only.

There is no counter-trend rule. A counter-trend trade with room passes, and a with-trend trade without room does not. The strategies' entries, stops and targets are unchanged, and there are no new exit rules.

### O2. Operational use (per-strategy switch, off if left out)

- **Refusal.** At the engine's existing post-idea stage, where the entry filters already apply to every strategy, an idea is refused when its available R:R is below the owner's minimum (D1).
  - The refusal names the obstacle, e.g. "Major 12791.6–12803.2 (weekly pivot) 0.9 pips ahead; R:R 0.06 with the 15-pip stop".
- **Unknown structure admits.** If there is no obstacle and no destination, the idea is admitted, as unresolved ordinary opportunities do now.
- **STP structural is left out.** It has its own entry zone, destination, invalidation and R:R.
- **Wiring.** It uses one narrow named callable from the recorder, the same pattern as P3 and P6. Safety and strategies import nothing new.

## 3. Today's entries under O1 (from the recorded MI barrier map; arithmetic, not a replay)

Obstacle = the nearest Major zone strictly ahead of the entry. Second R:R column = if a zone containing the entry counts, to its far edge (D2c).

| Entry | Interpreted movement | First obstacle | Reward / own stop | R:R | If the containing zone counts |
|---|---|---|---|---|---|
| **01:45 SG buy 12790.7** | correction, against H1 and H4 | Major 12791.6–12803.2 (weekly pivot); also STP BUY 212's destination 12791.6, then the active STP SELL 210 zone 12794.2 and the hourly protecting swing 12809.2 | 0.9 / 15 | **0.06** | — |
| 12:30 RT sell 12792.7 | (unconfirmed) | Major 12772.5–12783.5 top 12783.5 | 9.2 / 12 | 0.8 | — (entry inside the upper zone, which is behind it) |
| 13:15 SG sell 12783.1 | (unconfirmed) | Major 12755.5–12765.9 top 12765.9 | 17.2 / 15 | 1.1 | 0.7 (inside 12772.5–12783.5) |
| 14:10 RT sell 12790.2 | (developing) | 12783.5 | 6.7 / 12 | 0.6 | — |
| 14:20 SG buy ~12796.8 (offer) | (developing) | Major 12809.2–12817.7 | 12.4 / 15 | 0.8 | 0.4 (inside 12791.6–12803.2) |
| 14:24 LR sell 12786.7 | (developing) | 12783.5 | 3.2 / 18.1 | 0.2 | — |
| **14:55 EMA buy ~12800.4** (offer) | new trend, against H4 | Major 12809.2–12817.7 | 8.8 / 12 | 0.7 | 0.2 (inside 12791.6–12803.2) |

**What this shows:**

- The 01:45 buy had almost no room under any setting.
- Major zones today were 10–25 pips apart, and the stops are 12–18 pips. So a minimum of 1.0 would have refused nearly every entry today, including the 14:55 buy that P6 is built to admit. After 14:55, price did not get beyond about 12799 and reached that buy's stop level first, at 15:10.
- The minimum therefore decides almost everything. It is your choice.

## 4. Decisions needed

- **D1. Minimum available R:R.** Options:
  - **0.5:** refuses 01:45 and 14:24 today; admits the rest.
  - **0.8:** also refuses 14:10 RT and 14:55 EMA.
  - **1.0:** STP's existing minimum; refuses all of today's except 13:15 SG.
  - **1.5:** refuses all.
  - None is recommended without live evidence. 0.5 is the narrowest that removes today's "no room" entries.
- **D2. What counts as an obstacle:**
  - (a) Major zones only, or Major and Moderate;
  - (b) the opposing protected levels (hourly protecting swing, 4-hour invalidation): yes/no;
  - (c) a zone that **contains** the entry: ignored, or its far edge;
  - (d) the zone of an active opposite STP plan: yes/no.
- **D3. Which strategies it operates for.** It is recorded for all. Operational for which of: Slow Grind, EMA pullback, Bollinger bounce (hourly and 5m), Range Trade, Breakout, Level Reversal, Asian range breakout, Session sweep, LSR, Momentum? STP structural stays excluded.
- **D4. ROOM_TO_LEVEL.** This would supersede your 19 November room-to-level rule for the two breakouts, which was never merged. Retire that branch: yes/no.
- **D5. Order of deployment.** Build on a new branch after the current release candidate's deployment decision, with scoped tests and no replays. Recording first (O1 only) for live observation, then O2 per D1–D3, or both together?

No code has been written for this.
