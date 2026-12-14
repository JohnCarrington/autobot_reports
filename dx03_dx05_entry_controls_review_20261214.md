# DX-03 and DX-05: disabled EMA pullback and entry-filter controls (14 December 2026)

AutoBot, server 167, London (`/opt/autobot`). Not AutoBot 161. Production `6fb56da`.

**Method:**
- Read-only, from:
  - the matrix;
  - the decision register;
  - the restoration plan (`~/research/step3_vs_prod_20261204/restoration_plan.md`);
  - the R and R2 configurations (`cfg/R`, `cfg/R2`);
  - `restore_report.md`;
  - the production code.
- No replay was run.
- **Live check on recorded trades:**
  - The production filter function (`strategies/entry_filters.py check`) was run on every bot-closed candle-strategy trade opened since R went live (6 Dec 12:13 to 14 Dec, 54 trades; the owner-closed 14 Dec breakout excluded).
  - Each control was switched on alone, in scratch copies of `.env`.
  - This is first-order only: it shows which live trades each control would have refused and how they ended. It does not show what would have opened instead.
  - The slow-grind trend day was not running in that period (`TREND_DAY_RSI_OFF` off), so its exemption is not applied.
- Nothing in production was changed.

## 1. How these controls came to be off

- On 6 Dec the owner's Priority 1 brief was to restore Step 3's trading behaviour. The owner chose configuration **R** (Step 3's switch set) over **R2** (R plus the ranging improvements).
- **Both R and R2 had every DX-03 control off**, and also RSI stretch and the hourly context.
- R2 had rule 3 on. The owner chose R as a package, mainly because R2's STP authorisation and C2 refused trend winners (`restore_report.md`: R +1,072.7, R2 +370.0 on 25 Oct–13 Nov).
- So no option the owner was shown kept trend-only, R3/S3, slope direction, RSI or the hourly context on. Rule 3 went off only as part of the R/R2 choice.
- The restoration plan's own rows had said **Retain** (trend-only, R3/S3, RSI on the EMA pullback, rule 3) or **Correct** (RSI on the level reversal). Its "proposed restoration set" kept them.
- No record shows the owner deciding these rows one by one.
- Under governance rule 6 they are **approved, not enabled**. None is withdrawn.

## 2. Control by control

### 2.1 EMA pullback trend-only (`EMA_PULLBACK_TREND_ONLY`, ENT-08)

1. **Purpose:** the EMA pullback opens only when the analyser says "trend" its way, not "emerging trend". Approved 25 Nov.
2. **Evidence for approval:** plan row 7. Historically it cost +125.5 on 25 Oct–13 Nov and saved −247.0 over six other weeks, net −121.5. Rated D (demonstrated) and **Retain**.
3. **Disabled:** 6 Dec, by R and R2, as part of the Step 3 restoration.
4. **Superseded?** No.
   - Option S-B(a) of the M5 assessment (unapproved) proposes the same rule.
   - Since `ANALYSER_SLOW_TREND` went live (ACT-ST, 20:54), more "trend" calls mean trend-only would refuse fewer pullbacks.
5. **Interactions:**
   - **It conflicts with the restored emerging ladder.** The ladder applies only to trades opened in "emerging trend", and trend-only removes every such EMA pullback, so the ladder would never act on an EMA pullback.
   - No effect on rule 12, STP zone entry or the tick strategies.
6. **Live, since 6 Dec:** it would have refused **12 EMA pullbacks: 7 won, 5 lost, +82.5 pips**. Examples: 10 Dec 13:36 +23.4 and 17:26 +27.9; 14 Dec 11:21 +30, 14:30 +30.
   - **Recommendation: retain disabled.** Live evidence contradicts the historical benefit, and it would neutralise the ladder for the EMA pullback. Reconsider only with S-B.

### 2.2 EMA pullback R3/S3 (`EMA_PULLBACK_NO_R3_S3`, ENT-09)

1. **Purpose:** no EMA pullback buy at or above the day's R3, and no sell at or below S3. Approved 25 Nov.
2. **Evidence:** plan row 9: −60.0 over 5 trades. D, small sample, **Retain**.
3. **Disabled:** 6 Dec, by R and R2.
4. **Superseded?** No.
5. **Interactions:** none with the ladder, rule 12, ACT-ST or STP.
6. **Live:** it would have refused **6 EMA pullbacks, all on 14 Dec** (S3 was 12891.3): 3 won, 3 lost, **+61.3**. That includes the 08:47, 11:21 and 14:30 sells at +30 each. On a trend day it blocks continuation beyond S3/R3.
   - **Recommendation: retain disabled.** Both samples are small and point opposite ways.

### 2.3 EMA pullback slope direction (`EMA_PULLBACK_SLOPE_DIRECTION`, ENT-10)

1. **Purpose:** each hourly EMA (8/13/20) must be beyond its value 3 hourly candles before, in the trade's direction. Approved 25 Nov. It was the switch that brought back the signed slope lost on 19 Nov.
2. **Evidence:** the plan said the signed slope "should stay on". There was no separate figure.
3. **Disabled:** 6 Dec, by R. In the same restoration, the **signed slope itself was restored in the code, without a switch** (`strategies/ema_pullback/strategy.py:99`: "Step 3, restored 6 December 2026").
4. **Superseded: yes, exactly.**
   - The unconditional check requires each EMA's signed slope over the same 3 candles to be ≥ 0.16 pips/hour. That is (now − 3 hours ago) ≥ 0.48 pips in the trade's direction.
   - That already implies "higher (lower) than 3 hours before".
   - The switch can never refuse a pullback the base check passes.
5. **Interactions:** none.
6. **Recommendation: withdraw** (record it as superseded by the 6 Dec restoration). Leave the line `off`.

### 2.4 RSI stretch (`RSI_STRETCH`, with `TREND_DAY_RSI_OFF`; ENT-03/04)

1. **Purpose:** no sell when the 5-minute RSI(3) is below 30, and no buy when it is above 70.
   - It applies to the EMA pullback, level reversal, range trade, bounces and the New York open reversal.
   - It is exempt for slow grind, breakout, the Asian range breakout and the session sweep.
   - On the slow-grind trend day it is lifted for trades in the trend's direction.
   - Approved 21 Nov.
2. **Evidence:**
   - plan row 4: on the level reversal it **cost** +153.8 over 48 trades, in both samples (D). The plan said **Correct**: take the level reversal out of its scope with one code line.
   - plan row 5: on the EMA pullback it **saved** −90.0 over 11 trades, one sample, **Retain**.
3. **Disabled:** 6 Dec, by R and R2. The row 4 correction was never built: `RSI_EXEMPT` in `6fb56da` still has no level reversal.
4. **Superseded?** No.
5. **Interactions:**
   - Restoring it as it stands brings back the level-reversal cost the plan identified.
   - Restoring it as planned needs a code change (the level-reversal exemption).
   - It does not apply to STP zone entry or the tick strategies, which bypass the entry filters.
6. **Live:** it would have refused **26 trades: 12 won, 14 lost, +64.1**. By strategy:
   - **EMA pullback +115.7** (refusing winners: the opposite of row 5);
   - **level reversal −55.8** (refusing losers: the opposite of row 4);
   - range trade +5.8;
   - bounce 5m −1.6.

   With the trend day running, 14 Dec's sells would probably have been exempt. The trend day itself is UNVERIFIED.
   - **Recommendation: retain disabled (both switches).** Live evidence reverses both historical findings, and the planned form needs new code. The owner decides whether a level-reversal-only RSI rule is worth a design.

### 2.5 Rule 3, counter-trend tiring (`COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING`, `COUNTER_TREND_HOURLY_CONFIRMED`; ENT-06)

1. **Purpose:**
   - A reversal-type trade against the analyser's trend opens only when the hourly MACD 35/45/30 histogram is tiring, or the 5-minute histogram has crossed zero.
   - It covers both bounces, the level reversal, the session sweep and the New York open reversal.
   - The "emerging" switch extends it to "emerging trend".
   - The "hourly confirmed" switch requires that the histogram was on the trend's side since the state began.
   - Approved 23–24 Nov (Johnny's rule of 21 Oct).
2. **Evidence:** plan row 10: −58.0 over 8 trades (it refused losers). D, small sample, **Retain**.
3. **Disabled:** 6 Dec, by R. R2 had it on. It went off only with the R/R2 package choice.
4. **Superseded?** Partly. Rule 9 refuses a reversal trade against a **strong push** only, and rule 12 refuses one against an open position. Neither covers a counter-trend level reversal in a slow-grind trend or an emerging trend.
5. **Interactions:**
   - Of its strategies, only the **level reversal** is on now (the bounces, sweep and New York open reversal are off).
   - ACT-ST adds "trend" calls and ST-2 lengthens emerging trends, so it will check more level reversals.
   - It complements rule 9 and rule 12 without overlap.
   - It does not touch the ladder, STP or the tick strategies.
6. **Live:** it would have refused **3 Bollinger bounce 5m trades (−0.6)** and **no level reversal**. There is no live evidence against it.
   - **Recommendation: restore (all three switches).** It is approved, the plan said Retain, it was lost only in a package choice, it costs nothing live, and it fills a gap between rules 9 and 12 that ACT-ST will widen.

### 2.6 Hourly context, rule 1 (`HOURLY_CONTEXT`, ENT-01)

1. **Purpose:**
   - In an hourly DOWN context (lower swing highs, close below a falling 50 EMA), no buy within 5 pips of the daily pivot or the hourly 50 EMA. The mirror rule applies for UP.
   - It covers every candle strategy except breakout and ARB.
   - Approved 21 Nov.
2. **Evidence:** plan row 11: about +15, neutral, "decide on the full sample; reverse if still neutral". The full sample was never run.
3. **Disabled:** 6 Dec, by R and R2.
4. **Superseded: yes in substance.**
   - For the rejection strategies, Phase 4 regime admission (hourly swings, journey, zones, live since 8 Dec) decides on the same hourly structure.
   - For the continuation strategies, the owner removed the hourly regime's veto on purpose (C-1, `TREND_STRATEGIES_INDEPENDENT`). Rule 1 would partly bring it back.
5. **Interactions:** it overlaps Phase 4 and conflicts with C-1's intent.
6. **Live:** it would have refused 1 level reversal (−13.2). That is the neutral evidence again.
   - **Recommendation: withdraw** (superseded by Phase 4 for the rejection strategies; contrary to C-1 for the continuation strategies). Leave the line `off`.

## 3. Exact configuration changes recommended

Only one change to `.env`:

```
COUNTER_TREND_TIRING=on
COUNTER_TREND_EMERGING=on
COUNTER_TREND_HOURLY_CONFIRMED=on
```

All three lines exist now as `off`. Every other line stays as it is:
- `EMA_PULLBACK_TREND_ONLY=off`
- `EMA_PULLBACK_NO_R3_S3=off`
- `EMA_PULLBACK_SLOPE_DIRECTION=off`
- `RSI_STRETCH=off`
- `TREND_DAY_RSI_OFF=off`
- `HOURLY_CONTEXT=off`

No code change. Steps: back up `.env`, then the owner restarts.

## 4. Decisions for the owner

| # | Decision | Recommendation |
|---|---|---|
| E-1 | Restore rule 3 (the three lines above) | Restore |
| E-2 | `EMA_PULLBACK_TREND_ONLY` | Retain disabled (with S-B, if taken up) |
| E-3 | `EMA_PULLBACK_NO_R3_S3` | Retain disabled |
| E-4 | `EMA_PULLBACK_SLOPE_DIRECTION` | **Withdraw**: superseded by the unconditional signed slope (6 Dec) |
| E-5 | `RSI_STRETCH` / `TREND_DAY_RSI_OFF` | Retain disabled; optionally commission a level-reversal-only RSI design (new code) |
| E-6 | `HOURLY_CONTEXT` | **Withdraw**: superseded by Phase 4; contrary to C-1 |

Once decided, the matrix rows ENT-01, 03, 04, 06, 08, 09, 10 and DX-03/DX-05 are updated to match.
