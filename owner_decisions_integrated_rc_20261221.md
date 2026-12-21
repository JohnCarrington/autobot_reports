# Owner decisions for the integrated release candidate (21 Dec 2026)

Release candidate: branch `rc/movement-led-20261220`. With every new switch off, it trades exactly as production does today. Everything below is your choice. Nothing here is activated without your answer.

## A. Deployment

1. **Deploy the integrated release candidate to IG DEMO today?** This follows the full regression suite, the decisions-unchanged replay and the reviewing session's final check. Options: yes, at a time you set (with your restart) / not today.
2. **USD "Interest Rate" news row** (the Fed decision gets its big-news window). It is built and tested, and deploys with the release candidate. Options: include / leave out.

## B. Switches to turn on at deployment (each is off if left out)

3. **Recording** `PROSPECTIVE_RECORD_<strategy>`, one switch per strategy (approved as context only). Recording now runs after every order in the same tick or candle. Options: all eight strategies / a subset / none.
4. **PMA validation step** `PMA_VALIDATION_<strategy>`:
   - Slow Grind and Range Trade: it replaces the Market Analyser state table.
   - Breakout and Level Reversal: it adds a check inside their new hourly branches.

   It judges the STP movement when one matches the opportunity, and otherwise the strategy's own intended movement. A missing STP recommendation never refuses. Contradicted is refused. Options, per strategy: on / off. The 14–18 Dec validation table is still being produced.
   **Cost of 3 or 4.** Either one runs the shared structure observer and the PMA in the bot. This was measured on the shared server under load:
   - about 10 s of start-up, before trading starts;
   - then about 80 ms after each 5-minute candle's orders;
   - up to about 0.5 s at a 4-hour close.

   On the next ticks after a candle close, a tick strategy's order can wait that long. Most of the cost is the existing hourly feature computation, which the published Market Context and Breakout's hourly layer already do. Reducing it means changing that shared analyser code. Options: accept / reduce first (a further build, not today).
5. **When the PMA verdict is "unresolved"** (`pma_validation.unresolved`). Options: refuse / admit. The table in 4 will show both.
6. **Breakout hourly-range setup** `BREAKOUT_HOURLY_RANGE_SETUP`, persistence 2 as approved. It replaces the Market Analyser transition. Options: on / off.
7. **Level Reversal recovery**, four switches:
   - L1 removes the Market Analyser table;
   - L2 has rule 3 read the hourly direction;
   - the side check;
   - its own levels in a range.

   Options: all on / a subset / off.
8. **Level Reversal RT-3 parity.** Options: keep RT-3 for Level Reversal as now / apply it as in the other strategies. The table of what RT-3 let through is with you from 20 Dec.
9. **Range Trade R2** `RANGE_TRADE_NO_ANALYSER_LEVEL_CLOSE`: stop closing a range trade on the Market Analyser watcher's level rejection. Options: on / off.
10. **Range Trade R3** `RANGE_TRADE_NO_EMERGING_LADDER`: no emerging-trend ladder on range trades. Options: on / off.
11. **Dashboard market-assessment file** `MARKET_ASSESSMENT_PUBLISH`, if the dashboard session's patch is merged in time. It is written after orders, at most every 5 s. Options: on / off.

## C. Strategy rules still open

12. **Range Trade close at the opposite band.** Options: keep 100% (since 11 Nov) / restore 50%, with the rest managed like other trades.
13. **Range Trade stop.** Options: confirm 12 pips (since 10 Nov) as the baseline / set another value. If another, the earlier designs used 6–15 pips.
14. **Range Trade touch or pierce.** The code check shows pierce, reject, trigger is in force (the 15 Nov reversion). Options: confirm and close the question.
15. **Momentum: late signals.** 2 of 8 entries since 14 Dec came late in a long leg, and 2 came inside a range after a failed breakout (report caf6031). Options:
    - no change;
    - record only (already approved);
    - a Momentum-only rule on how far the leg has already run, as a multiple of the average daily range: 1×, 1.5×, 2× or no limit.
16. **LSR: entries at the end of a long leg.** 3 of 12 came after a 94–131 pip leg. Options: the same three as 15, for LSR only.

## D. Remaining architecture

17. **Other strategies' own hourly structure readers.** These decision paths still read their own hourly structure, not the shared module:
    - Level Reversal rule 3 and the regime admission (a separate hourly-context instance);
    - the entry filters' hourly swings;
    - EMA Pullback's hourly trend reader. That reader is preserved under your instruction, so EMA Pullback stays as it is unless you say otherwise.

    Moving them onto the shared module changes trading decisions. Options: move them in the next build / leave them for now.
18. **Weekly and daily recognition.** No reader passed the pre-registered test. Options:
    - stop the work and keep weekly/daily as labelled context only (my recommendation);
    - or one of the six options in the v2 results report.

## Not decisions (for information)

- Same-tick orders: no record is built before any order in the same tick or candle.
- After a restart, a trade opened before the restart has no record on its close.
- STP, EMA Pullback, Momentum, LSR, stake, safety controls and O-1 are unchanged.
