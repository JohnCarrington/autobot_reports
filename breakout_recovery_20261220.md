# Breakout recovery: setup from the hourly range breakout (build and demonstration)

20 Dec 2026. The build is isolated and its switch is off if left out. Nothing is deployed; production, .env and stakes
are unchanged. No profit figures (owner's rule): per-entry "stop or TP touched first" is shown for function only, with
no sums.

**Your decisions are in section 6.** The build contains three material rule changes, which need your approval before
the switch could be turned on.

## 1. Purpose and where it operates

- **Your words** (7 Nov):
  - "it is a breakout of a range strategy";
  - then "breakout should watch both" (range and consolidation);
  - only in the day's direction.
- **The design** (f366916): the origin of a move out of a base.
- **How it works today.** The setup is the Market Analyser's 5-minute change from consolidation/ranging to emerging
  trend: one close outside the Bollinger band for a consolidation, two for a range.

**What the trace showed** (26 Oct – 18 Dec, 211 setups; `~/research/breakout_trace_20261219`):
- 134 of the analyser's "breakouts" sat inside a range box of the hourly classifier. The breakout close was beyond that
  box in only 12.
- In 95 of 211 the 1-hour leg pointed against the trade.
- So the analyser's base is mostly a 5-minute squeeze inside a larger range, not the base of a movement.

## 2. What was built

**Branch** `breakout-hourly-range-20261220`, on e6e8fad. Switch **BREAKOUT_HOURLY_RANGE_SETUP**, off if left out.

**The setup.** It is Market Intelligence's existing hourly-layer change from "ranging" to "emerging trend", with
"breakout confirmed: 2 closes beyond the range". This uses `structure_watch/classify.py` and the existing
`market_states.persistence_candles` = 2, so no new number is introduced.
- The confirming candle is the breakout candle.
- The direction is the hourly direction.
- The base recorded is the hourly range box.

**The analyser's change no longer creates setups.** The trigger is replaced, not supplemented.

**Unchanged:**
- entry on a break of the breakout candle's high/low within 3 candles;
- the day's 00:00 UK open rule;
- stop 12 / TP 50 and the Friday close;
- safety rules and the emerging ladder;
- PULLBACK_ENTRY behaviour;
- admission corrections A, B and C. The unified-architecture session checked these and found no conflict.

**Admission.** For Breakout only, the analyser state-table branch is bypassed, the way RT-1 already does it. Everything
after it still runs, including A's AT BARRIER / REVERSAL RISK refusal.

**Live timing.** The strategies step the Market Context's own engine on the stored candles, one candle at a time. Live,
a restart and a replay therefore agree.
- Reading the published contexts instead would miss changes when several candles are published together, at start-up
  or catch-up.
- Over 14–18 Dec the source matched the full engine 16 of 16, and it reproduced all 105 setups of the 8 weeks.

**Tests** (scoped):
- new acceptance file, 18 tests;
- with the breakout, strategy, admission, market-context, settings, planner-boundary and range-correction files:
  **1511 passed**;
- admission corrections A–C files, switch off and on: **33 passed each**.

The 18 Dec 06:10 BUY is still refused by A, with the A-3 text, in both switch states.

**Boundary allow-lists.** Two were extended to let the new file read the hourly layer:
- `test_market_context.py`;
- `test_regime_admission.py`.

Market Intelligence is read here as a **setup source** (structure and location), not as a new admission authority.

## 3. Demonstration on actual records, 26 Oct – 18 Dec (switch on, live switches + A–C)

Output: `~/research/breakout_hourly_20261220/out/trace.md`.

**Setups: 105** (63 sell, 42 buy), against 211 before. There were 57 distinct hourly boxes. 71 setups are repeat
confirmations on a box the layer had already called a false breakout.

| what happened next | setups |
|---|---|
| expired (not broken within 3 candles) | 35 |
| refused by A (AT BARRIER / REVERSAL RISK, with the journey) | 34 |
| entered | 16 |
| safety rules (hours 11, one breakout at a time 3) | 14 |
| day's open rule | 6 |

- **Regime when the trigger was reached** (70 of 105): AT BARRIER 37, EMERGING 33, **RANGING 0**. The hourly layer is
  always "emerging trend" at these setups, so A's RANGING case never arises for Breakout. A does not cover a ranging
  breakout here, because there isn't one.
- **Five-scale position:** the 1-hour leg points the trade's way in 71 of 105, against 116 of 211 before. Pips from the
  1-hour origin, where the leg is with the trade: median 113.
- **Side by side:**
  - 78 of the 105 new setups had no analyser setup within an hour;
  - 176 of the 211 old setups have no new setup;
  - entries: 16 against 37.
- **First touch per entry:** stop 13, TP 1, neither 2.

**Independent examples** (vendor prices; weeks of 3 Mar 2025, 7 Jul 2025, 3 Nov 2025, 4 May 2026; no five-scale
reading because the reader's store does not cover them):
- 31 setups: expired 11, entered 10, refused by A 8, day's open 1, safety 1;
- RANGING at the trigger: 0 of 20;
- first touch: stop 8, TP 1, neither 1.

**18 Dec 06:05/06:10 BUY:** with the switch on, no setup arises on 18 Dec.
- The 17 Dec 20:05 hourly break up was refused by A at 20:10 (AT BARRIER).
- At 21:00 the layer called it a false breakout.
- At 05:50 on 18 Dec it left the range because the hourly swing sequence turned up. That is "established up trend", not
  "breakout confirmed", so nothing was set up.

## 4. Recognition delay (your requirement of 20 Dec)

*"Ensure that using hourly structural range boundaries does not introduce unnecessary delay in recognising the actual
breakout."* Output: `out/delay/delay.md`. This is measurement only; no rule changed.

| measure | median | quartiles |
|---|---|---|
| first close beyond the hourly edge → confirmation (2 closes) | **5 min, 0.9 pips** | 5–5 min; −0.2 to 2.3 pips |
| confirming close beyond the edge | 2.8 pips | 1.3–5.1 |
| entry trigger beyond the edge | 4.5 pips | 2.4–6.5 |
| new breakout candle vs the analyser's setup on the same move (27 cases) | 60 min later, 7.8 pips further | 7.5–92.5 min; 2.8–11.3 pips |

- **Against its own boundary**, the hourly rule costs one 5-minute candle: the confirming close. 82 of 105 had no earlier
  failed attempt in the same range.
- **Against the analyser**, the new setup comes about an hour later. Where both saw the same move, the analyser's setup
  was usually an earlier squeeze *inside* the hourly range, not the range's own edge being broken.

**Persistence 1 instead of 2** (measured, not built). The values already in the code are 1 (the analyser's
consolidation) and 2 (range).

| | persistence 2 (built) | persistence 1 |
|---|---|---|
| breaks | 105 | 184 |
| false breakouts the layer called | 75 | 155 |
| trigger reached within 3 candles | 70 | 145 |
| earlier than persistence 2 | — | median 5 min, 1.7 pips |

Persistence 1 roughly doubles both the setups and the false breakouts for a 5-minute, 1.7-pip gain.

**Ranges that end without a breakout.** The layer also leaves a range when the hourly swing sequence turns: 21 times,
against 105 confirmed breakouts. In only 3 was the close beyond the edge: 5 Nov 22:20, 16 Dec 17:55 and 18 Dec 05:50.
The built rule takes none of them.

## 5. Remaining deficiencies

- 71 of 105 setups are repeated confirmations of a box already called a false breakout. The built rule does not
  distinguish them, because no rule was added.
- A refuses a third of the setups. A hourly breakout starts a Market Intelligence journey whose destination is often a
  nearby barrier. This is A working as approved.
- The emerging ladder still keys on the analyser's state at open; trade management is unchanged, as instructed.
- The five-scale reading of the vendor weeks needs the reader pointed at the vendor store, which is not done.

## 6. Decisions for you (material rule changes)

1. **Approve the Breakout setup from the hourly range breakout** (BREAKOUT_HOURLY_RANGE_SETUP), replacing the analyser's
   5-minute change.
2. **Approve not applying the analyser state table to Breakout** (emerging/trend only, in the trend's direction). This
   also drops its trend-direction check. The day's open rule, A and the safety rules remain.
3. **Persistence 2 (built) or 1** for the hourly breakout. This number is shared by the hourly classifier for every
   Market Intelligence user, so changing it for Breakout alone would need a separate count.
4. **Whether a range that ends by the hourly sequence turning**, with the close beyond the edge, should also be a
   Breakout setup. There are 3 cases in 8 weeks, including 18 Dec 05:50.

**Next step:** commit the build (scoped tests). It goes into the integrated release candidate with STP Build 2 and the
other recovery builds; the full regression suite runs there before any deployment request.

## 7. Owner decision (20 Dec 2026)

> "Approve Breakout with persistence 2, and carry on"

- Decisions 1 and 2 are approved as built:
  - the setup comes from the hourly range breakout;
  - the analyser state table, and its trend-direction check, is not applied to Breakout.
- Decision 3: persistence 2.
- Decision 4 was not taken up. A range that ends by the hourly sequence turning gives no Breakout setup, as built.
- Deployment follows the release process: the integrated release candidate passes the full regression suite, then the
  owner approves the deployment and restarts the service.
