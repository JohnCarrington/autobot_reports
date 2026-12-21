# Deployment request: integrated movement-led release candidate, IG DEMO, 21 December 2026

**Status: ready.**
- The full suite on `120e3cd` is clean: 4,586 passed, 0 failed.
- The assurance check is passed.
- It awaits the owner's final approval and restart. Not deployed.

## 1. What is deployed

- **Commit: `120e3cd`**, on branch `rc/movement-led-20261220` (pushed).
  - Product code is the same as `526047e`. `120e3cd` adds test fixes only (section 4).
  - Production today: `/opt/autobot`, detached at `e6e8fad` (A–C, live since 19 Dec).
- **Contents on top of `e6e8fad`:**
  - the recording timing fix: decision records are written after all of a tick's or candle's orders;
  - prospective recording;
  - integration with the shared market-structure module;
  - PMA validation;
  - Range Trade R2/R3;
  - the breakout hourly-range setup and the Level Reversal recovery;
  - the dashboard market assessment publisher and tab;
  - the Fed rate-decision news row (`config/news_table.toml`);
  - the six STP sequential-movement switches' code (Build 2).
- **Undo tag:** `pre-deploy-movement-led-20261221` (= `e6e8fad`, pushed).

## 2. The .env change

**Keep every existing line.** Then make these changes:

**1. Change one line (owner, 21 Dec):**
- `SLOW_GRIND_RANGING_REFUSAL=off`

**2. Append these lines.** Use exactly this form: the loader rejects an inline comment such as `X=on  # note` as an invalid switch.

```
PROSPECTIVE_RECORD_EMA_PULLBACK=on
PROSPECTIVE_RECORD_BREAKOUT=on
PROSPECTIVE_RECORD_SLOW_GRIND=on
PROSPECTIVE_RECORD_LEVEL_REVERSAL=on
PROSPECTIVE_RECORD_RANGE_TRADE=on
PROSPECTIVE_RECORD_MOMENTUM=on
PROSPECTIVE_RECORD_LSR=on
PROSPECTIVE_RECORD_STP_STRUCTURAL=on
BREAKOUT_HOURLY_RANGE_SETUP=on
LEVEL_REVERSAL_HOURLY_STRUCTURE=on
LEVEL_REVERSAL_SIDE_CHECK=on
LEVEL_REVERSAL_OWN_LEVEL_IN_RANGE=on
LEVEL_REVERSAL_OWN_LEVEL_REACH=off
RANGE_TRADE_NO_ANALYSER_LEVEL_CLOSE=on
RANGE_TRADE_NO_EMERGING_LADDER=on
MARKET_ASSESSMENT_PUBLISH=on
STP_SEQUENTIAL_MOVEMENT=on
STP_SEQUENTIAL_FAILED_PASSAGE=on
STP_INTRA_HOUR_PLANNING=on
STP_NO_REISSUE_AFTER_DESTINATION=on
STP_ONE_ENTRY_PER_PHYSICAL_VISIT=on
STP_ROLLOVER_AFTER_DAILY_CANDLE=on
PMA_VALIDATION_SLOW_GRIND=on
PMA_VALIDATION_RANGE_TRADE=on
```

**Unchanged and still on:**
- `BREAKOUT_AT_BARRIER_REFUSAL`
- `REJECTION_ARRIVED_REFUSAL`
- `LEVEL_REVERSAL_CHASE_LIMIT_KEPT`

**Left out, so off:**
- `PMA_VALIDATION_BREAKOUT`
- `PMA_VALIDATION_LEVEL_REVERSAL`

**In code, no switch:**
- An unresolved PMA verdict admits the idea (`config/settings.toml [pma_validation] unresolved = "admit"`, RC-5).
- The Fed news row.

**Unchanged:** stake (100%), stops (12 pips), take profit, and all existing safety controls.

The complete validated switch set is `deploy_switches_20261221.env` in this repository. It is the production switch set plus the lines above.

## 3. Steps (owner)

1. Back up the .env: `cp /opt/autobot/.env ~/backups-env-pre-movement-led-20261221.env`
2. Check out the candidate: `cd /opt/autobot && git fetch && git checkout --detach 120e3cd`
3. Make the .env changes in section 2.
4. Restart `autobot-prices`.
5. Restart the dashboard, which shows the new market assessment tab. This is optional and display only.

**Undo:**
1. `git checkout --detach pre-deploy-movement-led-20261221`
2. Restore the .env backup.
3. Restart.

## 4. Validation

**Full regression suite on `526047e`:** 4,550 passed, 7 skipped, 36 failed.
- All 36 failures were in tests, not in product code:
  - 35 STP executor tests: their stand-in engine lacked the record queue, which the real engine's trade-open code now uses;
  - 1 news-reader list: the dashboard tab was missing;
  - 1 guard that was too broad.
- Fixed in `120e3cd` (tests only). The 8 affected files: **151 passed**.

**Full regression suite on `120e3cd`, the commit to deploy:** **4,586 passed, 7 skipped, 0 failed.**
- Run 10:53–12:08 UTC, at the reviewing session's request.
- It ran as 4 shards over clean archives of `120e3cd`, at nice 19 / ionice idle. Every shard gave rc=0.

**Assurance check:** the reviewing session ("AutoBot unified architecture roadmap") checked `120e3cd` and found no deployment-blocking defect and no unauthorised change. Its one condition was the clean full suite on `120e3cd`, which is now met.

**Final-configuration replay**, 14–18 Dec, real engine, candle-only, with the switch file above (`final_config_validation_20261221.md`):
- **Recording changes no decision.** Recording on versus off: 1,989 rows and 21,874 fields compared, 0 differ.
- **No errors or warnings.** 51 trades opened in both runs.
- **PMA outcomes:**
  - Slow Grind: 54 supported, 49 unresolved, 2 contradicted.
  - Range Trade: 32 supported, 6 unresolved, 1 contradicted. The other 74 Range Trade ideas fell in a ranging hour, where the existing rule RT-1 decides (see below).
  - Refused: 3 ideas.
- **With `SLOW_GRIND_RANGING_REFUSAL=off`:** 63 Slow Grind ideas fell in RANGING. The PMA admitted 62 and refused 1 (contradicted).
- **Range Trade in RANGING:** the existing approved rule RT-1 decides first, so the PMA validation applies to Range Trade only outside RANGING, for example a local range inside an hourly trend.

**Earlier on this candidate's components:**
- The decisions-unchanged replay on `ac9fac0`: 0 differences.
- The scoped pre-commit suites on each branch.
- The PMA validation table of 14–18 Dec.

## 5. What the replay does not cover

These paths act only on live ticks, so no candle replay runs them:
- **Momentum and LSR.** They are recording only (RC-15, RC-16).
- **EMA Pullback intrabar entries.**
- **STP zone entry and sequential movement.** The peer's Build 2 replays ran the STP executor on recorded broker ticks, with all six STP switches on, and had 0 errors. The executor code in the candidate is the same, except one branch that never fired in those weeks.

The first live hours are the check for these paths (section 6).

## 6. Health checks after the restart

- **Service:** `autobot-prices` is active with one new PID, and the log shows Trading ON. There is no traceback and no "PROSPECTIVE_RECORD … failed" warning.
- **Expected start-up delay:** the recorder primes the market-structure reader at start, which takes about 11 s.
- **Records:** "prospective" rows appear in today's decision records for new ideas. Opened trades carry `prospective.pma_validation` when they are Slow Grind or Range Trade.
- **Assessment files:**
  - `data/market_assessment/GBPUSD/pma.json` updates every status interval;
  - `current.json` updates after each 5-minute candle.
- **STP:** the planner keeps publishing, and the zone entry shows no "stopped after a problem" log line.
- **Positions:** open positions are taken over with no orphan alert.

## 7. Known costs and limits

- **The structure step takes time on each finished 5-minute candle:** about 83 ms on average, and up to about 0.45 s at a 4-hour close. It runs after that candle's orders. The rest of the cost is in shared analyser code, which is not changed.
  - The reviewer's note: the recording runs inside the engine lock, so the next price event waits that long: about 83 ms on average, 99 ms at the 95th percentile, 455 ms at worst.
  - That is well under the 3 s intrabar quote-age limit, and it never affects the event's own orders.
- **Trades opened before the restart have no prospective field on their close.** The recorder starts at the restart.
- **The existing news time-direction code can log a release it cannot match.** This is a log note only.
- **The own-movement check filters little.** For ideas outside an STP movement, the Slow Grind or Range Trade check judges the strategy's own movement on finished 5-minute candles only. In the 14–18 Dec table it gave no "contradicted" verdicts on that basis.

Co-ordinating session: movement-led recovery programme. Reviewing session: "AutoBot unified architecture roadmap" (final assurance check before the restart).
