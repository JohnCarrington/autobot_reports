# Production recovery after the 11:56 trading stop, 9 December 2026

**Written:** about 14:30 UTC, by autobot-28; restart result added 14:35 UTC.

**Owner's instructions (9 Dec):**
1. confirm restart safety;
2. fix the StopIteration as a priority production correction, with functional regression tests;
3. reconcile the missing STP BUY close in the trade journal;
4. bring the fix into both pending release candidates;
5. deploy neither candidate until the fix is in and tested;
6. explain why strategies other than STP did not trade before 11:56.

Root cause and the strategy-by-strategy breakdown are in autobot-e7's `no_trades_investigation_20261209.md` (90a7ce0). This note covers what has been done since, and checks e7's findings against the records.

## 1. Production status

**Trading resumed at 14:34:07 UTC.** The owner restarted autobot-prices; the new PID is 1974146.
- The log reads "Trading ON: 0 open trade(s) taken over; the strategies are up to 2026-12-09 14:33 UTC".
- The price stream reconnected.
- The status file is live again: trading_on true, no open trades (the BUY no longer shows as open), and it tracks the live price.
- No error since the start.
- The BUY still has exactly one opened and one closed row in the trade journal: nothing was written twice.

Trading had been stopped from 11:56:25 to 14:34:07, about 2 h 38 min.

**Restart safety: confirmed.**
- Live tree: `/opt/autobot` is on 5f329da, with no tracked changes.
- Order journal (rebuilt read-only from a copy): 216 trades, none open, none unresolved; the BUY is closed.
- Saved state: `open_trades.json` is `{}`, so the restart cannot take over a half-closed trade and cannot hit the same fault.
- The "trading stopped" state exists only in memory: a restart clears it.
- Not checked: I cannot query the broker myself. The records show nothing open there.

**After the restart, check:**
- a new PID;
- "Trading ON: 0 open trade(s) taken over" in `logs/prices.log`;
- new decision records after the next 5-minute candle.

**Until the fix is deployed, the fault is still live.** Do not restart while a half-closed trade is open.

## 2. The correction (built and tested; not deployed)

**Branch** `engine-half-close-restart-fix`, built on 9826bb5 (the ST-1/ST-2 candidate). Files changed: `trading/engine.py` and `orders/sender.py`, plus one new test file.

**What it does:**
- **The order sender** keeps the broker-confirmed "half closed" record (time, level, sizes) when it reads its journal back at start-up.
- **At start-up, the engine** gives a half-closed trade back its half close as a decision, at the broker's level and time. If the journal has no level, it uses the saved half pips. The trade is then booked once: the half at its own level, the rest at its close.
- **When booking, the engine** never raises on a missing half close. If neither the journal nor the saved state has the half, the result is recorded as unknown.
- **A second defect is also fixed.** The old code, with no saved state, booked the whole trade at the rest's pips.

**Functional regression tests:** `tests/functional/test_half_close_restart_20261209.py`, 6 tests. Each runs the real engine, order sender and trade manager against a simulated broker, through these steps:
1. the trade opens;
2. it is half closed;
3. the service restarts and the rest is taken over;
4. the broker closes the rest at its take profit (through `on_price`, the path that failed at 11:56);
5. the trade is booked once, with half + rest = whole, and no second half close;
6. the next idea opens: trading carries on.

The variants cover no saved state, an older journal without the half's level, and neither. **Without the fix, all 6 fail:** 4 with the production StopIteration and 2 with the whole-trade accounting.

**Test results:**
- the 316 related engine, order, trade-manager, STP, records and recovery tests pass;
- the full suite, run by the pre-commit check: **3,569 passed, 3 skipped** (1 h 24 min). That is 9826bb5's 3,563 plus the 6 new tests. Commit **dabf194**, pushed.

**Release candidates:**
- **ST-1/ST-2:** autobot-c1 holds 9826bb5. It will take the fix commit as a fast-forward and ask the owner to confirm the new hash.
- **STP exit corrections:** the branch `stp-exit-corrections` will be rebuilt on top of the fix, and its full suite rerun.
- Neither candidate is deployed.

## 3. The missing STP BUY close: reconciled

AB261209070745-68dc2060 had an "opened" row in `data/records/GBPUSD/trades.jsonl` but no "closed" row. The crash came before it was booked.

**Backup:** `trades.jsonl.before-2026-12-09-correction`.

**Added:** one "closed" row, taken from the broker's confirmed records in the order journal. It has the same fields the engine writes, plus a `records_correction` note saying where it came from.

| | Broker record | Booked |
|---|---|---|
| Half | half closed 07:16:28, 5.0 at 13010.9 | +2.7 pips, £13.50 |
| Rest | closed at the broker's take profit 11:56:24, 5.0 at 13035.5 (close deal DIAAAAY2XSUDGAE) | +27.3 pips, £136.50 |
| Whole | | **+15.0 pips, +£150.00, win**, 288 minutes, 12 stop moves |

**No duplication.** The half close was never journalled on its own; it exists only inside this one closed row. The BUY now has exactly one opened row and one closed row.

**Checked with the bot's own reader** (`records.book.Book`). Today is 4 trades, 2 wins, 2 losses, **+£90.00**. Before the correction the reader gave +£60.00.

## 4. Why strategies other than STP did not trade before 11:56

**The premise is not quite right.** Two other strategies opened trades before the crash:
- EMA pullback buy at 03:05: −£120;
- level reversal buy at 07:07: **+£200**.

What needs explaining is that **no non-STP idea was admitted between 07:20 and 11:56.**

I checked e7's findings against `decisions.jsonl` myself: 140 distinct ideas today. They agree. Reasons, in order of weight:

**1. The 5-minute state table refused almost every idea. This rule predates the Market Intelligence programme.**
- The analyser read **emerging trend** from 05:05 to 10:10 without a break: down until 07:00, up until 08:45, down until 10:00, then up again.
- After that it moved between consolidation and emerging trend until 11:25.
- In those states the table does not allow:
  - **slow grind**: buys at 08:15, 08:30, 09:10 and 09:25 were all refused as "emerging trend";
  - **Bollinger bounce 5m**;
  - **range trade**.
- Under the owner's S-0 decision, C-1 deliberately kept this table. ST-1/ST-2, which is approved but not yet deployed, is the change aimed at it: slow trends that today read as "emerging trend" would read as "trend".

**2. The range rule (RT-1) refused the remaining rejection buys from 10:00.**
- These were range trade and bounce buys near or above the top of the 12998.5–13024.2 range, where the rule needs the latest edge event to be at the bottom.
- That is the rule working as designed. Price broke up out of the range at 11:50.

**3. EMA pullback and breakout produced no ideas after 03:05.**
- Their own setups did not form in the 07:20–11:56 market: a range with no trend.
- Nothing refused them; there was nothing to refuse.

**4. Account-wide rules stopped four admitted ideas after 03:05:**
- range trades at 03:55 and 04:15: outside the trading hours;
- level reversals at 07:15 and 07:20: one trade per strategy, while the 07:07 trade was open (it closed at 08:16).

**5. Switched off:**
- Asian range breakout: 14 buys, 07:55–10:00;
- session sweep: one sell at 09:05.

**The Market Intelligence programme was never the only reason a trend-strategy idea was refused.** C-1 (live since 09:38) has not yet been exercised: no slow grind, EMA pullback or breakout idea came between 09:38 and 11:56.

**Conclusion:** before 11:56 the market was a narrow range, which the 5-minute analyser kept reading as emerging trend. That state shuts out slow grind, the bounce and the range trade by the pre-programme state table; RT-1 then held back range-top buys. This is the same obstacle as in the morning review, not a fault. The crash cost the 11:56–now period, while price rose about 26 pips. e7 §5 finds that slow grind would still not have been admitted then under S-0.

## 5. Open for the owner

1. Done: restarted, and trading resumed at 14:34:07 (§1).
2. After the fix's full suite passes:
   - the ST-1/ST-2 candidate's new commit hash, for approval (via autobot-c1);
   - the exit-corrections deployment request, rebased on the fix.
