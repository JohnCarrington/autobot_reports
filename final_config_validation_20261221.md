# Final deployment configuration: validation through the real engine, 14–18 Dec 2026

21 Dec 2026. Research only. Nothing under /opt/autobot was written: every settings folder was in a sandbox, and the runs had a write guard and no network.

## What was run

- **Code:** a clean archive of the release candidate **526047e** (rc/movement-led-20261220, PMA validation merged), plus research/movement_recovery and the data/news calendar copy from research/pma-20261220.
- **Switches:** `deploy_switches_20261221.env`, which is in this repository and in research/pma-20261220 at 6e82a1a. It is built as follows:
  - the production switch set of 19 Dec 10:57;
  - A–C, with SLOW_GRIND_RANGING_REFUSAL **off** (owner, 21 Dec);
  - RC-3 to RC-11 and RC-19 (the six STP switches);
  - PMA_VALIDATION_SLOW_GRIND and PMA_VALIDATION_RANGE_TRADE **on** (owner, 21 Dec);
  - PMA_VALIDATION_BREAKOUT and PMA_VALIDATION_LEVEL_REVERSAL left out, so they are off;
  - `pma_validation.unresolved = "admit"` (settings.toml).

  Every name is in the RC's config/switches.py, and none is unknown. The file loads through the production loader (`load_settings`). Left out, and so at their defaults: ANALYSER_PIVOT_TREND, STP_DEMARK_CORRECTIVE_AUTHORISATION, STP_DEMARK_TURN_CONFIRMATION and the two PMA switches above.
- **The loader takes no inline comments.** `SWITCH=on  # note` is rejected as an invalid switch. Each decision reference is therefore on the comment line above its switch. Keep it that way when the owner writes the .env.
- **Harness:** `research/movement_recovery/prospective_engine_week.py --switches <file>` (6e82a1a). It runs the real engine in paper mode over the stored 5-minute candles, Sun 13 Dec 21:00 to Fri 18 Dec 22:00 UTC.
  - **"on":** the file as given.
  - **"off":** the same file with every PROSPECTIVE_RECORD_* and MARKET_ASSESSMENT_PUBLISH off. The PMA_VALIDATION switches stay on in both runs.
  - The two runs ran in parallel at nice 19 / ionice idle.
- **STP planner input to the recorder:** the snapshots in ~/research/stp_seq_build2_20261219/amend/out/FP_w14..FP_w18.
  - **These were produced with all six STP switches on.** The variant was FP, so STP_SEQUENTIAL_FAILED_PASSAGE was on, along with SEQUENTIAL_MOVEMENT, INTRA_HOUR_PLANNING, NO_REISSUE_AFTER_DESTINATION, ONE_ENTRY_PER_PHYSICAL_VISIT and ROLLOVER_AFTER_DAILY_CANDLE.
  - They came from the production executor on the Build 2 snapshot. Its planner/ and trading/stp_zone_entry.py are identical to the RC.
  - stp/movement.py differs in one place: the RC makes a withheld duplicate of a plan that still authorises current. That branch never fires in w14–w18, because every withheld duplicate there was "gone".
  - Caveat: the planner was replayed day by day (fresh state at each 22:00).

## What this validation cannot cover

`Trading(...)` builds the tick strategies (Momentum, LSR), the EMA_PULLBACK_INTRABAR tick source and STP zone entry only when live (`replay_end is None`, trading/engine.py). A candle replay therefore does not exercise:
- **Momentum and LSR.** They are recording-only by RC-15 and RC-16, but they are not run here.
- **EMA pullback intrabar entries.** EMA pullback is covered only through its candle path.
- **STP structural zone entry and the sequential movement / failed-passage executor.**

The STP executor path with the six switches on was exercised by the peer's Build 2 replays (FP_w14..18): production ZoneEntry built by hand, recorded broker ticks, 0 keeper errors. I tried a full-week replay with recorded broker ticks and the planner run inline. Daytime replay ran at about 10 min per replayed hour, about 12 h for the week, so it was stopped and the runs went candle-only (coordinator agreed).

## 1. Decision identity: recording on vs off

| | |
|---|---|
| Record files compared | 5 |
| Rows | 1,989 |
| Fields compared | 21,874 |
| Fields differing | **0** |
| Rows differing in count | 0 |
| Files differing | none |
| Trades opened, on / off | 51 / 51 |

With the "prospective" rows left out and the `prospective` field stripped, the switch-on records equal the switch-off ones field by field. The PMA validation was on in both runs. Recording "on" wrote 370 prospective rows:

| Kind | EMA pullback | Breakout | Level reversal | Range trade | Slow grind |
|---|---|---|---|---|---|
| idea | 17 | 9 | 24 | 113 | 105 |
| opened | 5 | 3 | 4 | 15 | 24 |
| closed | 5 | 3 | 4 | 15 | 24 |

MARKET_ASSESSMENT_PUBLISH: the replay writes nothing for it.

## 2. Errors and warnings

- Both runs exited 0.
- No exception, and no WARNING or ERROR was logged in either run. A root-logger handler kept every WARNING and above.
- **No "PROSPECTIVE_RECORD … failed" warning.**
- The write guard refused nothing.
- An earlier attempt hit a segmentation fault. The cause was my own diagnostic, `faulthandler.dump_traceback_later` on Python 3.12.3: both crashes came exactly at a dump tick, and the last dump was cut off mid-frame. It is not in the RC, and the final runs did not use it.

## 3. Entries under the deployment configuration

- Times are the bar start of the opening candle, UTC. Stop and TP are the trade's initial broker levels.
- First touch is on the stored 5-minute candles from the next bar to the Fri 18 Dec close: a buy is tested on the bid, a sell on the offer.
- The strategies' own exits are not applied here: Range Trade's 100% close at the opposite band, half closes, trails, the 20:30 forced close.
- No P&L.


| Opened (UTC, bar start) | Strategy | Dir | Fill | Initial stop | Initial TP | First touch |
|---|---|---|---|---|---|---|
| Mon 14 01:25 | slow grind | sell | 12913.9 | 12928.9 | 12893.9 | TP Mon 14 07:50 |
| Mon 14 08:45 | slow grind | sell | 12889.6 | 12904.6 | 12869.6 | TP Mon 14 12:15 |
| Mon 14 08:50 | level reversal | sell | 12888.4 | 12908.3 | 12868.4 | TP Mon 14 14:35 |
| Mon 14 10:55 | range trade | sell | 12891.6 | 12903.6 | 12791.6 | TP Wed 16 07:00 |
| Mon 14 11:45 | EMA pullback | sell | 12874.1 | 12886.1 | 12844.1 | stop Mon 14 13:50 |
| Mon 14 12:15 | slow grind | sell | 12869.2 | 12884.2 | 12849.2 | stop Mon 14 13:50 |
| Mon 14 13:35 | range trade | sell | 12873.2 | 12885.2 | 12773.2 | stop Mon 14 13:50 |
| Mon 14 14:55 | breakout | sell | 12861.3 | 12873.3 | 12811.3 | stop Mon 14 16:10 |
| Mon 14 15:15 | slow grind | sell | 12864.4 | 12879.4 | 12844.4 | TP Mon 14 17:25 |
| Mon 14 15:25 | EMA pullback | sell | 12857.9 | 12869.9 | 12827.9 | stop Mon 14 16:10 |
| Mon 14 16:30 | breakout | sell | 12863.9 | 12875.9 | 12813.9 | TP Tue 15 12:05 |
| Mon 14 17:55 | slow grind | sell | 12842.7 | 12857.7 | 12822.7 | stop Mon 14 21:55 |
| Tue 15 00:25 | slow grind | sell | 12842.9 | 12857.9 | 12742.9 | stop Tue 15 17:50 |
| Tue 15 08:40 | slow grind | buy | 12845.3 | 12830.3 | 12945.3 | stop Tue 15 09:15 |
| Tue 15 09:50 | range trade | buy | 12832.6 | 12820.6 | 12932.6 | stop Tue 15 11:40 |
| Tue 15 10:20 | slow grind | buy | 12844.2 | 12829.2 | 12944.2 | stop Tue 15 11:00 |
| Tue 15 11:50 | range trade | buy | 12822.6 | 12810.6 | 12922.6 | stop Wed 16 06:45 |
| Tue 15 14:25 | range trade | buy | 12828.1 | 12816.1 | 12928.1 | stop Wed 16 04:40 |
| Tue 15 14:50 | slow grind | buy | 12833.6 | 12818.6 | 12933.6 | stop Wed 16 04:20 |
| Tue 15 16:45 | slow grind | buy | 12844.2 | 12829.2 | 12944.2 | stop Wed 16 02:00 |
| Wed 16 00:00 | slow grind | sell | 12839.2 | 12854.2 | 12739.2 | TP Wed 16 12:15 |
| Wed 16 03:30 | EMA pullback | sell | 12821.2 | 12833.2 | 12721.2 | TP Thu 17 12:00 |
| Wed 16 07:45 | level reversal | sell | 12785.8 | 12807.6 | 12765.8 | TP Wed 16 10:35 |
| Wed 16 11:50 | EMA pullback | sell | 12757.7 | 12769.7 | 12657.7 | stop Wed 16 13:45 |
| Wed 16 15:35 | slow grind | sell | 12759.4 | 12774.4 | 12659.4 | stop Thu 17 02:10 |
| Wed 16 17:45 | slow grind | sell | 12741.5 | 12756.5 | 12641.5 | stop Wed 16 20:25 |
| Wed 16 17:50 | EMA pullback | sell | 12735.7 | 12747.7 | 12635.7 | stop Wed 16 18:50 |
| Wed 16 19:15 | range trade | sell | 12747.2 | 12759.2 | 12647.2 | stop Wed 16 20:35 |
| Thu 17 00:00 | slow grind | buy | 12760.7 | 12745.7 | 12860.7 | stop Thu 17 12:00 |
| Thu 17 03:30 | slow grind | buy | 12770.9 | 12755.9 | 12870.9 | stop Thu 17 08:10 |
| Thu 17 08:45 | breakout | buy | 12783.7 | 12771.7 | 12833.7 | stop Thu 17 12:00 |
| Thu 17 09:20 | slow grind | buy | 12785.7 | 12770.7 | 12885.7 | stop Thu 17 12:00 |
| Thu 17 15:00 | slow grind | sell | 12727.1 | 12742.1 | 12627.1 | stop Thu 17 15:50 |
| Thu 17 17:00 | slow grind | buy | 12781.8 | 12766.8 | 12881.8 | stop Thu 17 17:20 |
| Thu 17 18:40 | slow grind | buy | 12773.9 | 12758.9 | 12873.9 | neither |
| Fri 18 01:15 | slow grind | buy | 12800.1 | 12785.1 | 12820.1 | stop Fri 18 07:40 |
| Fri 18 06:05 | level reversal | buy | 12805.6 | 12793.7 | 12825.6 | stop Fri 18 07:35 |
| Fri 18 06:35 | slow grind | buy | 12816.7 | 12801.7 | 12836.7 | stop Fri 18 07:20 |
| Fri 18 07:35 | slow grind | sell | 12796.5 | 12811.5 | 12776.5 | TP Fri 18 09:00 |
| Fri 18 08:10 | range trade | sell | 12787 | 12799 | 12687 | stop Fri 18 10:50 |
| Fri 18 08:20 | slow grind | sell | 12782.5 | 12797.5 | 12762.5 | stop Fri 18 10:00 |
| Fri 18 09:40 | range trade | sell | 12787.1 | 12799.1 | 12687.1 | stop Fri 18 10:50 |
| Fri 18 10:05 | range trade | sell | 12786.8 | 12798.8 | 12686.8 | stop Fri 18 10:50 |
| Fri 18 10:10 | range trade | sell | 12781.6 | 12793.6 | 12681.6 | stop Fri 18 10:45 |
| Fri 18 10:30 | range trade | buy | 12785.4 | 12773.4 | 12885.4 | stop Fri 18 14:35 |
| Fri 18 11:05 | range trade | sell | 12794 | 12806 | 12694 | stop Fri 18 13:15 |
| Fri 18 11:10 | level reversal | sell | 12791.2 | 12804.9 | 12771.2 | stop Fri 18 13:10 |
| Fri 18 13:25 | range trade | sell | 12801.9 | 12813.9 | 12701.9 | neither |
| Fri 18 14:20 | range trade | buy | 12795.1 | 12783.1 | 12895.1 | stop Fri 18 14:30 |
| Fri 18 15:35 | slow grind | sell | 12766 | 12781 | 12746 | stop Fri 18 15:50 |
| Fri 18 16:45 | range trade | sell | 12779.3 | 12791.3 | 12679.3 | neither |

## 4. Admission findings for the owner

- **Correction A's ranging refusal versus PMA (Slow Grind).**
  - In the code, `allowed()` (strategies/common.py) runs the PMA step first.
  - `range_admission` → `regime_admission` → `kept_regime_refusal` runs after it and independently.
  - So with SLOW_GRIND_RANGING_REFUSAL on, A-1 refused every Slow Grind idea in RANGING, even when the PMA admitted it. With the switch off, as now deployed, nothing refuses them in RANGING except the PMA itself and the existing checks.
- **Range Trade in RANGING gets no PMA verdict.**
  - In `allowed()`, `range_regime_decides` (RT-1, RANGE_REGIME_TIMING) comes before the PMA branch in the same `elif` chain.
  - So PMA_VALIDATION_RANGE_TRADE applies only outside RANGING. Every Range Trade idea refused by A-2 below shows no PMA verdict for this reason.
  - This is how the code is written. I have not changed it.

### Slow Grind ideas that correction A would have refused (Market Context regime RANGING at the idea)

- 63 of the week's 105 Slow Grind ideas had RANGING at the idea. The regime is `analyser.context.ContextBefore` at the idea's 5-minute candle start, as the engine reads it.
- With SLOW_GRIND_RANGING_REFUSAL off, 62 were admitted at admission. Whether an admitted idea opened then depends on the existing open-trade rules.
- One was refused by the PMA (contradicted).
- First touch is at the idea's entry price, with the Slow Grind's 15-pip stop and the 100-pip TP. The Slow Grind trades in this run opened with TP 100 (14) or TP 20 (10).

| Time (UTC) | Dir | Entry | Admission | PMA outcome | First touch |
|---|---|---|---|---|---|
| Mon 14 01:25 | sell | 12913.9 | admitted | supported | TP Tue 12:05 |
| Mon 14 02:05 | sell | 12904.6 | admitted | supported | stop Mon 04:15 |
| Mon 14 05:00 | buy | 12919.9 | admitted | supported | stop Mon 07:25 |
| Mon 14 05:25 | buy | 12921.4 | admitted | supported | stop Mon 06:20 |
| Mon 14 07:15 | buy | 12917.9 | admitted | unresolved | stop Mon 07:25 |
| Mon 14 07:45 | sell | 12900.9 | admitted | unresolved | TP Wed 07:00 |
| Mon 14 20:20 | buy | 12849.9 | admitted | unresolved | stop Tue 06:05 |
| Mon 14 22:55 | buy | 12845.6 | admitted | supported | stop Tue 07:00 |
| Mon 14 23:55 | buy | 12848.1 | admitted | supported | stop Tue 06:05 |
| Tue 15 00:25 | sell | 12842.9 | admitted | unresolved | stop Tue 17:50 |
| Tue 15 00:45 | sell | 12839.3 | admitted | unresolved | stop Tue 17:50 |
| Tue 15 01:00 | sell | 12841 | admitted | unresolved | stop Tue 17:50 |
| Tue 15 02:45 | sell | 12839.6 | admitted | supported | stop Tue 17:50 |
| Tue 15 08:40 | buy | 12843.9 | admitted | unresolved | stop Tue 09:20 |
| Tue 15 10:20 | buy | 12842.7 | admitted | unresolved | stop Tue 11:00 |
| Tue 15 14:50 | buy | 12832.1 | admitted | supported | stop Wed 04:35 |
| Tue 15 15:50 | buy | 12837.2 | admitted | unresolved | stop Wed 02:20 |
| Tue 15 16:45 | buy | 12842.7 | admitted | supported | stop Wed 02:05 |
| Tue 15 17:00 | buy | 12842.8 | admitted | unresolved | stop Wed 02:05 |
| Tue 15 17:35 | buy | 12850.5 | admitted | supported | stop Wed 00:15 |
| Tue 15 17:50 | buy | 12850.4 | admitted | supported | stop Wed 00:15 |
| Tue 15 20:45 | sell | 12848 | admitted | unresolved | TP Wed 12:10 |
| Tue 15 21:30 | sell | 12845.9 | admitted | supported | stop Tue 22:05 |
| Tue 15 21:55 | sell | 12842.1 | admitted | unresolved | stop Tue 22:00 |
| Tue 15 22:15 | sell | 12843.4 | admitted | unresolved | stop Tue 22:20 |
| Tue 15 23:00 | sell | 12842.6 | refused: PMA_VALIDATION: the STP movement is contradicted by price (STP movement STP-GBPUSD-2026121 | contradicted | TP Wed 12:15 |
| Wed 16 00:00 | sell | 12839.2 | admitted | unresolved | TP Wed 12:15 |
| Wed 16 01:55 | sell | 12832.4 | admitted | supported | TP Wed 16:20 |
| Wed 16 03:30 | sell | 12821 | admitted | supported | TP Thu 12:00 |
| Wed 16 04:00 | sell | 12820.9 | admitted | supported | TP Thu 12:00 |
| Wed 16 04:15 | sell | 12821.5 | admitted | supported | TP Thu 12:00 |
| Wed 16 04:35 | sell | 12817.5 | admitted | supported | TP Thu 12:00 |
| Wed 16 05:00 | sell | 12814.9 | admitted | supported | neither by Fri close |
| Wed 16 05:55 | sell | 12813.4 | admitted | supported | neither by Fri close |
| Wed 16 06:30 | sell | 12812 | admitted | supported | neither by Fri close |
| Wed 16 06:45 | sell | 12812.3 | admitted | unresolved | neither by Fri close |
| Wed 16 15:35 | sell | 12759.4 | admitted | unresolved | stop Thu 02:10 |
| Wed 16 16:15 | sell | 12739.7 | admitted | unresolved | stop Wed 20:05 |
| Wed 16 17:45 | sell | 12741.5 | admitted | unresolved | stop Wed 20:25 |
| Wed 16 20:00 | buy | 12748.8 | admitted | supported | stop Thu 12:00 |
| Wed 16 20:20 | buy | 12752 | admitted | unresolved | stop Thu 12:00 |
| Thu 17 00:00 | buy | 12759.2 | admitted | unresolved | stop Thu 12:00 |
| Thu 17 01:15 | buy | 12761.3 | admitted | supported | stop Thu 12:00 |
| Thu 17 01:30 | buy | 12762.7 | admitted | supported | stop Thu 12:00 |
| Thu 17 02:05 | buy | 12767.1 | admitted | unresolved | stop Thu 12:00 |
| Thu 17 02:35 | buy | 12772 | admitted | unresolved | stop Thu 08:05 |
| Thu 17 03:30 | buy | 12769.4 | admitted | unresolved | stop Thu 12:00 |
| Thu 17 07:55 | sell | 12764.3 | admitted | unresolved | stop Thu 08:35 |
| Thu 17 17:00 | buy | 12780.3 | admitted | unresolved | stop Thu 18:05 |
| Thu 17 18:40 | buy | 12772.4 | admitted | unresolved | neither by Fri close |
| Thu 17 19:35 | buy | 12783.1 | admitted | supported | stop Thu 22:15 |
| Thu 17 21:55 | sell | 12790.1 | admitted | unresolved | stop Fri 06:00 |
| Thu 17 23:35 | buy | 12791.2 | admitted | supported | stop Fri 09:00 |
| Fri 18 01:15 | buy | 12798.6 | admitted | unresolved | stop Fri 07:40 |
| Fri 18 03:40 | sell | 12793.5 | admitted | unresolved | stop Fri 06:05 |
| Fri 18 04:00 | sell | 12793 | admitted | unresolved | stop Fri 06:05 |
| Fri 18 04:25 | sell | 12791.4 | admitted | supported | stop Fri 06:05 |
| Fri 18 05:25 | buy | 12794.9 | admitted | supported | stop Fri 08:00 |
| Fri 18 08:00 | sell | 12780.9 | admitted | supported | stop Fri 09:55 |
| Fri 18 08:20 | sell | 12782.5 | admitted | unresolved | stop Fri 10:00 |
| Fri 18 08:35 | sell | 12784.9 | admitted | supported | stop Fri 11:00 |
| Fri 18 09:15 | sell | 12782.7 | admitted | supported | stop Fri 10:00 |
| Fri 18 18:20 | buy | 12784 | admitted | unresolved | stop Fri 20:55 |

### Ideas refused by PMA_VALIDATION (contradicted), all strategies

| Time (UTC) | Strategy | Dir | Entry | PMA | Reason | First touch |
|---|---|---|---|---|---|---|
| Tue 15 23:00 | slow grind | sell | 12842.6 | contradicted | PMA_VALIDATION: the STP movement is contradicted by price (STP movement STP-GBPUSD-20261215-2205-1: failing) | TP Wed 12:15 |
| Wed 16 13:30 | slow grind | buy | 12765.4 | contradicted | PMA_VALIDATION: the STP movement is contradicted by price (STP movement STP-GBPUSD-20261216-1200-10: failing) | stop Wed 15:50 |
| Fri 18 14:50 | range trade | buy | 12771.6 | contradicted | PMA_VALIDATION: the STP movement is contradicted by price (STP movement STP-GBPUSD-20261218-0815-12: failing) | neither by Fri close |

PMA outcomes across all ideas, as (PMA outcome, admitted):

| Strategy | supported, admitted | unresolved, admitted | contradicted, refused | no PMA, admitted | no PMA, refused |
|---|---|---|---|---|---|
| Slow Grind (105 ideas) | 54 | 49 | 2 | – | – |
| Range Trade (113 ideas) | 32 | 6 | 1 | 32 | 42 |

For Range Trade, "no PMA" means RANGING under RT-1.

### Range Trade ideas refused by a regime / Market Intelligence layer (all 42 by A-2; none by A-3, A-4, B, X-1 or RT-3)

| Time (UTC) | Dir | Entry | Layer | PMA outcome | First touch (12-pip stop / TP as opened) |
|---|---|---|---|---|---|
| Sun 13 21:45 | buy | 12911 | A-2 | not applied (RANGING: RT-1) | stop Mon 07:45 |
| Sun 13 22:05 | buy | 12913.4 | A-2 | not applied (RANGING: RT-1) | stop Mon 07:25 |
| Sun 13 23:15 | sell | 12917.5 | A-2 | not applied (RANGING: RT-1) | TP Tue 07:00 |
| Mon 14 00:40 | sell | 12915.6 | A-2 | not applied (RANGING: RT-1) | TP Tue 12:05 |
| Mon 14 05:35 | sell | 12920.4 | A-2 | not applied (RANGING: RT-1) | TP Tue 07:00 |
| Mon 14 07:40 | buy | 12905.5 | A-2 | not applied (RANGING: RT-1) | stop Mon 07:45 |
| Mon 14 14:20 | sell | 12888.1 | A-2 | not applied (RANGING: RT-1) | TP Wed 07:25 |
| Mon 14 14:25 | sell | 12884.7 | A-2 | not applied (RANGING: RT-1) | TP Wed 07:30 |
| Mon 14 14:30 | sell | 12878.1 | A-2 | not applied (RANGING: RT-1) | TP Wed 07:55 |
| Mon 14 14:30 | sell | 12878.5 | A-2 | not applied (RANGING: RT-1) | TP Wed 07:55 |
| Mon 14 16:20 | sell | 12866.9 | A-2 | not applied (RANGING: RT-1) | TP Wed 08:15 |
| Mon 14 16:25 | sell | 12865.4 | A-2 | not applied (RANGING: RT-1) | TP Wed 10:40 |
| Tue 15 00:10 | sell | 12844 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:50 |
| Tue 15 01:40 | sell | 12844.8 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:50 |
| Tue 15 01:45 | sell | 12843.4 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:50 |
| Tue 15 03:40 | sell | 12839.1 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:05 |
| Tue 15 05:30 | sell | 12840.8 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:20 |
| Tue 15 05:35 | sell | 12839.5 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:10 |
| Tue 15 06:05 | sell | 12843.7 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:50 |
| Tue 15 08:30 | sell | 12841.4 | A-2 | not applied (RANGING: RT-1) | stop Tue 17:20 |
| Tue 15 14:20 | buy | 12821.4 | A-2 | not applied (RANGING: RT-1) | stop Wed 06:50 |
| Tue 15 14:25 | buy | 12826.7 | A-2 | not applied (RANGING: RT-1) | stop Wed 05:00 |
| Tue 15 14:40 | sell | 12827.5 | A-2 | not applied (RANGING: RT-1) | stop Tue 15:25 |
| Tue 15 15:00 | sell | 12830.3 | A-2 | not applied (RANGING: RT-1) | stop Tue 15:55 |
| Tue 15 15:35 | sell | 12832.1 | A-2 | not applied (RANGING: RT-1) | stop Tue 15:55 |
| Tue 15 21:05 | buy | 12847.7 | A-2 | not applied (RANGING: RT-1) | stop Wed 00:15 |
| Tue 15 21:45 | buy | 12843.7 | A-2 | not applied (RANGING: RT-1) | stop Wed 01:35 |
| Wed 16 01:50 | buy | 12834.4 | A-2 | not applied (RANGING: RT-1) | stop Wed 02:20 |
| Wed 16 02:30 | buy | 12823.6 | A-2 | not applied (RANGING: RT-1) | stop Wed 06:30 |
| Wed 16 03:50 | buy | 12821.6 | A-2 | not applied (RANGING: RT-1) | stop Wed 06:50 |
| Wed 16 03:55 | buy | 12824.2 | A-2 | not applied (RANGING: RT-1) | stop Wed 05:55 |
| Wed 16 14:40 | sell | 12764.4 | A-2 | not applied (RANGING: RT-1) | stop Thu 08:35 |
| Wed 16 20:50 | sell | 12756.2 | A-2 | not applied (RANGING: RT-1) | stop Thu 01:30 |
| Thu 17 01:45 | sell | 12766.5 | A-2 | not applied (RANGING: RT-1) | stop Thu 08:35 |
| Thu 17 01:50 | sell | 12764.4 | A-2 | not applied (RANGING: RT-1) | stop Thu 08:35 |
| Thu 17 07:15 | buy | 12769.2 | A-2 | not applied (RANGING: RT-1) | stop Thu 08:05 |
| Thu 17 08:15 | buy | 12765.5 | A-2 | not applied (RANGING: RT-1) | stop Thu 12:00 |
| Thu 17 12:55 | buy | 12758.4 | A-2 | not applied (RANGING: RT-1) | stop Thu 14:00 |
| Thu 17 19:25 | sell | 12780.5 | A-2 | not applied (RANGING: RT-1) | stop Thu 19:40 |
| Fri 18 03:50 | buy | 12794.1 | A-2 | not applied (RANGING: RT-1) | stop Fri 07:40 |
| Fri 18 04:50 | buy | 12790 | A-2 | not applied (RANGING: RT-1) | stop Fri 09:00 |
| Fri 18 04:55 | buy | 12791.2 | A-2 | not applied (RANGING: RT-1) | stop Fri 08:00 |


- Layers were classified from the refusal text: "needs the range's latest edge event" and "is past the band" are A-2.
- First touch uses the Range Trade's 12-pip stop and the 100-pip broker TP as opened. Its real exit, the 100% close at the opposite band, is not modelled here.
- One more Range Trade refusal was by PMA_VALIDATION (Fri 18 14:50, above).

## 5. Wall time and load

- **week_on:** 47:43 wall, peak RSS 176 MB.
- **week_off:** 47:03 wall, peak RSS 151 MB.
- The two ran in parallel, 09:51–10:39 UTC, at nice 19 / ionice idle.
- Peak 1-minute load average in that window was **6.73** on 8 cores (10:16 UTC). That figure includes other sessions' jobs and the live bot.
- Afterwards, the regime post-process (ContextBefore at the 105 Slow Grind ideas) took about 8 min at nice 19.
