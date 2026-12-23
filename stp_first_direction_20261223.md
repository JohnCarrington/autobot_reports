# STP structural: first direction only, reversal by the bounce or level reversal (23 December 2026)

**Built, switched off, not live.** Branch `stp-first-direction-20261223`, commit `0756653`, made from the live code
`f9ad055`. The live bot, its `.env` and its service were not touched. All times are UTC; prices are the sell (bid) price
unless stated.

## 1. The short answer

- With the new switches on, the replay of 23 December opens the 08:00 buy and does **not** open the 08:57 sell.
- **Nothing would have sold the turn near the pivot.** That is the main thing to know before you switch this on:
  - The **hourly Bollinger bounce** never had a setup there. The top hourly band was at 12806.2 and price only reached
    12786.2, 20 pips short.
  - The **level reversal**, given the planner's levels, found the turn, but existing rules stopped each attempt
    (section 5).
- The buy was no longer closed in full at 08:57. Its own management closed half at 12773.0 at 08:57:14 and moved the stop
  to the entry price. The rest closed there, 12763.9, at 10:37:31.

## 2. What was built

Three switches. Each is off if left out, and with it off nothing changes.

| Switch | With it on |
|---|---|
| `STP_FIRST_DIRECTION_ONLY` | STP structural never opens a plan that the planner labels "countertrend reversal". Price touching that plan's zone, or a failed passage at it, no longer closes the first trade. The first trade closes when a bounce or level reversal opens the other way at a live planner zone, or by its own stop, target or management. The movement ends when that trade closes. |
| `BOLLINGER_BOUNCE_PLANNER_ZONES` | The hourly bounce opens only if its pierce candle's furthest point is inside the zone (edges included, no tolerance) of a "countertrend reversal" plan in its direction. The plan must be live at the pierce and at the opening. If the planner's data is out of date, it does not trade. |
| `LEVEL_REVERSAL_PLANNER_ZONES` | The level reversal also gets each live planner zone's two edges and the fixed levels inside it. Price may go up to 3 pips past the far edge. Its own entry rules, stop and exits are unchanged. |

- The three switches do not depend on `STP_AUTHORISES_ENTRIES`, which stays off.
- One approved rule gets an exception: since 7 December (D-9), no other strategy may close an STP structural trade. With
  `STP_FIRST_DIRECTION_ONLY` on, a bounce or level reversal opening at the zone does.
- Main code: `stp/live_zones.py` (new), `trading/stp_zone_entry.py`, `strategies/replay.py`.

## 3. Your four questions

### Question 1. Are the two reversal strategies on?

Read from the running version (`f9ad055`) and its loaded switches on 23 December.

| Strategy | Switch | Now |
|---|---|---|
| Hourly Bollinger bounce | `STRATEGY_BOLLINGER_BOUNCE` | **Off** |
| 5-minute Bollinger bounce | `STRATEGY_BOLLINGER_BOUNCE_5M` | **Off** |
| Level reversal | `STRATEGY_LEVEL_REVERSAL` | **On** |

So today only the level reversal could have traded a reversal.

### Question 2. What stops them selling at a planner zone against the 4-hour direction?

- **Level reversal's levels.** They are S2, R2 and the round 100s only (`level_types = ["S2","R2","round_number"]`,
  every 100 pips). This morning's sell zone, 12772.8–12783.5, is built round the daily pivot, 12783.5, so none of its
  levels was one of them. Of 81 countertrend plans on record, roughly 20 had an S2, R2 or round 100 in or near the zone.
- **4-hour direction.** No rule refuses any of the three for going against the 4-hour direction itself.
- **Market state.** The hourly bounce is exempt from the state table. The 5-minute bounce trades only against a trend or
  in a possible reversal. In a "ranging" regime, a bounce sell needs the range's latest edge event to be at the top
  ("testing" or "rejected"). The level reversal uses its own level instead.
- **Range destination.** The level reversal is also refused when the movement's destination, the bottom of the range, has
  already been reached. That rule refused the range trade's sells from 09:20 today.
- **Counter-trend tiring (rule 3, MACD).** Applies to the bounces and the level reversal against the hourly direction.
- **An opposite position (rule 12).** STP structural trades do not count for it, either way. Other strategies' trades do:
  the liquidity sweep buy AB261223082852, open from 08:28, would have counted against a sell.
- **Limits.** One bounce each way; one level reversal in total. Trading hours (06:00–20:30 UTC) and the big-news windows
  also apply.

### Question 3. What happens to the first trade if the countertrend plan is no longer opened?

Until now the opposite plan's order did three things at once: it ended the movement, closed the first trade and started
the next movement. If that plan is simply not opened, none of the three happens. The first trade would stay open to its
own exit, and the movement would never end, so no later plan could open. That is why you were asked decisions 5 and 6.

### Question 4. Can the level reversal use the planner's zones?

The code exists, but it needs `STP_AUTHORISES_ENTRIES`, which is **off**. It also needs `ONE_SIGNAL_ONE_TRADE`, which is
**off**: without it every bounce and level reversal is refused. Turning `STP_AUTHORISES_ENTRIES` on would also:

- allow bounces and level reversals **only** at live planner zones, and none when the planner is out of date;
- let them skip five checks: market state, hourly context, RSI stretch, counter-trend tiring and one view;
- refuse other strategies' trades that run into a live opposite zone;
- add the planner's levels to the watcher that the range trade and 5-minute bounce share.

So you approved a separate switch (decision 7).

## 4. The hourly Bollinger bounce

1. **Why it is off.** It has been off since the "Restore Step 3" deployment, live 6 December 2026 at 12:13:20 UTC. The
   record is matrix row ST-06: "Off since the 6 Dec restoration (configuration R; R2 had it on; the owner chose R)". The
   restored version was from before the bounce was written. I found no record of a decision against the bounce itself. Its
   last live trade was on 24 November at 13:20.
2. **What the wording did not settle.** You settled it in decisions 1 to 4.
3. **Could the bounce and STP structural both open at one zone?** Yes. For a plan with the 4-hour direction nothing stops
   it today: the limits are per strategy, and the opposite-position rule ignores trades in the same direction. With
   decision 4 the bounce trades only "countertrend reversal" plans and STP structural never does, so with both new
   switches on they cannot open on the same plan.

## 5. Replay check, 23 December, 06:00–10:45

This checks that the code does what is written. It is not a profit test. The replay used every recorded price, the real
trading code with paper orders, and the planner run again candle by candle.

| | New switches off | All three on | All three on, hourly bounce also on |
|---|---|---|---|
| STP structural buy | 08:00:10 | 08:00:10 | 08:00:10 |
| STP structural sell | 08:57:14, which closes the buy at 12773.0 | **Not opened** | **Not opened** |
| The buy closes | All of it at 08:57:14, 12773.0 | Half at 08:57:14, 12773.0 (its own half-close target); the rest at 10:37:31, 12763.9 (its moved stop) | the same |
| Bounce or level reversal trades | none | none | none |

The record for the sell plan reads: "labelled 'countertrend reversal' … not opened by STP structural".

### Would the level reversal have sold the turn?

| Setup | What happened | The rule that stopped it |
|---|---|---|
| Pivot 12783.5, candle of 09:10 | Turned, confirmed, and triggered during the 09:25 candle at 12778.4 | `LEVEL_REVERSAL_SIDE_CHECK` (on): for a sell, the piercing candle must open at or below the level. It opened at 12784.9 |
| Pivot 12783.5, candle of 09:15 | Triggered during the 09:30 candle at 12777.1 | The same rule: it opened at 12784.3 |
| Zone levels 12779.5–12783.5, candle of 09:20 | A sell at **12771.9**, at 09:41:30 | PMA validation: "the movement's destination, the range bottom 12741.8, is already reached (… 08:20 UTC); continuing through it is a breakout, a different movement" |
| Zone levels, candle of 09:40 | A sell at 12767.9, at 09:57:24 | The same PMA validation rule |

Earlier level reversal ideas from the planner's levels (07:35 to 09:05) were refused too, by the range rule against
chasing, by too little room to the next zone, or by both.

With `LEVEL_REVERSAL_PLANNER_ZONES` off, the level reversal had no idea at all between 06:00 and 10:45.

### Would the hourly bounce have opened anywhere today?

No, even with its switch on.

| Time | Idea | Refused by |
|---|---|---|
| 05:05, 05:10 | Buys (pierce lows 12760.0, 12761.1) | Before trading hours (06:00). Neither low was inside a live buy zone either. Checked on stored candles, as the replay starts at 06:00 |
| 06:25 | Buy, pierce low 12755.4 | The new planner-zone rule: the only live buy zone was 12740.7–12750. Also the range rule: the range's latest edge event was at the top |
| 06:30 | Buy, pierce low 12756.5 | The same two rules |
| About 09:10–09:15 | None | No setup: a sell needs a high more than 3 pips above the top hourly band, 12806.2. The high was 12786.2 |

The 5-minute bounce did form sells at the turn (09:25 at 12778.4, 09:30 at 12777.1, 09:40 at 12771.9). Its switch is off,
and the range rule would also have refused them: the latest edge event was at the bottom (08:20).

### Where the replay differs from the live day

- The last column was replayed again on the exact committed code: same trades, times and closes. The first two columns were
  replayed just before some names inside the code were changed; no rule changed after that.
- It starts fresh at 06:00, without the live bot's saved STP state. It took one extra STP structural buy at 07:35, closed
  at 07:55 by its moved stop. Live did not.
- It opened no direct price movement trades. Because of that it took one liquidity sweep sell at 07:12, which live refused
  as opposite an open direct price movement buy.
- Live fills were about 0.3 pips different (the live buy filled at 12763.6, at 08:00:14).
- In both, the sell zone, its label, the 08:00 buy and the 08:57 sell are the same.

## 6. Questions for you

1. **The level reversal's range rule.** Today it refused the one reversal sell that passed the level reversal's own
   rules, because the range bottom had already been reached at 08:20. Do you want that rule to stay for a level reversal
   at a live "countertrend reversal" zone? I changed nothing. If it stays, days like today will have no reversal trade.
2. **The approach-side rule.** It refused the two setups at the pivot itself, because the candles opened just above it,
   though still at the top of the planner's zone. Should the side be judged from the level, as now, or from the zone's far
   edge?
3. **The hourly bounce in the middle of a range.** It needs price beyond the hourly band. A planner zone well inside the
   bands, like today's, cannot produce one. Is that what you want?

## 7. How I read the wording, please correct anything wrong

- A plan against the open trade that is **not** labelled "countertrend reversal" (another label or none) is handled as
  today: STP structural opens it and closes the first trade.
- "Live at the pierce" means the plan as it stood when the pierce candle finished.
- "At the zone", for a reversal that closes the first trade, means its turning point is inside a live plan's zone in its
  own direction, whatever that plan's label. For the hourly bounce that is the pierce candle's high or low. For the
  5-minute bounce it is the setup's high or low. For the level reversal it is its level.
- The planner's levels for the level reversal come from every live plan, whatever its label or direction.
- The bounce and the level reversal keep all their other existing rules, so those can still refuse a trade.

## 8. Switching it on

Nothing is on. When you decide, it needs the new code deployed, these lines in `.env`, and a restart:

- `STP_FIRST_DIRECTION_ONLY=on`
- `LEVEL_REVERSAL_PLANNER_ZONES=on`
- For the hourly bounce, both `BOLLINGER_BOUNCE_PLANNER_ZONES=on` and `STRATEGY_BOLLINGER_BOUNCE=on`. Never the second
  without the first, or the bounce trades everywhere.

With only `STP_FIRST_DIRECTION_ONLY` on, a day like today has the first trade and no reversal.

## 9. Tests

- **New tests:** 38, all pass. They cover each rule above with its switch on, and that nothing changes with it off.
- **Full suite on the final code:** 4,715 passed, 6 skipped, **37 failed**.
- **The same 37 fail on the live code `f9ad055`.** I compared them name by name. None comes from this build, and I changed
  no existing test.
- **34 of the 37 test the STP executor, the main file I changed**, so I looked further. Their shared test helper lacks two
  methods that the engine has needed since 22 December, so those tests stop early on both versions. With the two methods
  supplied from outside, all 107 tests in those five files pass, on the live code and on this branch.
- **The other 3** are one each in `test_range_rotation_destination_20261222.py`, `test_regime_admission.py` and
  `test_stp_review_20261125.py`.
- **The commit check** ran in its shorter form for development branches: the core safety tests and this build's own tests (1,815 passed).
  The full check blocks any commit while those 37 fail. It would block a commit on a release branch in the same way, so
  those tests need repairing first. I have not repaired them: it is outside this brief.
