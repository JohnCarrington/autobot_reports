# Consolidated morning status, 17 December 2026 (as at 08:45 UTC)

Owner request, 17 Dec: "Provide a consolidated morning status report as of now, 17 December." Report only. No production change has been made since the Stage 1 deployment.

## 1. Production
- **Code and configuration:** `a81e9ce`; process 17812 since 16 Dec 20:33:25 UTC, 0 restarts. The 7 Stage 1 switches are on; the pivot rule is off; P-1 is not in the code. The pause has been lifted since 20:42:18.
- **Health:** the status file is 1 s old; the broker stream is live; the "READY for the day" alert went out at 06:00. CPU load is idle (0.5 on 8 CPUs). Memory: 14 of 15 GB available. Disk: 7% used.
- **Overnight issues (all minor, all self-cleared):**
  - one missing 5-minute candle, 22:05–22:10 UTC;
  - the broker stream was silent for 129 s at 23:57–23:59 (daily rollover);
  - so the 16 Dec daily candle has 284 of 288 parts, and the pivots use it as stored.
  - No errors or tracebacks; no reconciliation alert.

## 2. Trades since deployment (all 17 Dec, UTC; £10 a pip)
| Opened | Strategy | Dir | Entry | Outcome | Net pips | £ |
|---|---|---|---|---|---:|---:|
| 06:28 | range trade | sell | 12767.6 | closed 06:50 by the opposite Bollinger band | −0.8 | −8.00 |
| 07:10 | LSR | buy | 12769.7 | **open** | about +9 | – |
| 07:20 | breakout | buy | 12772.6 | stopped by the broker 08:01 | −12.0 | −120.00 |
| 08:03 | STP structural (zone entry, rec 176) | buy | 12760.3 | **open**: half closed at the primary destination 12775.7 (08:35); rest at break-even, TP 12810.5 | half about +15.4; rest about +19 | – |
| 08:35 | STP structural (zone entry, rec 177) | sell | 12774.2 | stopped by the broker 08:37 (8-pip stop, at the range-top breakout) | −8.0 | −80.00 |

**Closed so far:** −20.8 pips, −£208. The STP half-close is booked when the trade closes. Open: LSR buy and STP buy (rest).

## 3. Today's market against the trades
- **Asia:** a tight range, 12753–12776 (regime RANGING 12726.7–12776.2, top rejected at 02:50).
- **07:15 London breakout up:** failed. Breakout buy −12.
- **08:00 dip to 12758:** STP BUY at its authorised zone 12749.5–12760.9.
- **08:30–08:35:** a 26-pip rise to 12784.7, breaking above the range top. Captured by the STP buy and the LSR buy.
- **STP sell at the range top 12774.2:** stopped by that breakout.
- **Not traded:**
  - Bollinger bounce 5m (switch off, as approved);
  - slow grind (no permitting state);
  - range-trade sells while trades were open (the opposite-position and one-trade rules);
  - three allowed ideas before 06:00, refused by the trading-hours rule.
- **Assessment:** no missed sustained movement. The day's only directional move so far (08:00–08:35) was taken by two strategies.

## 4. O-1 recording
- **Coverage:** since deployment, 71 idea records were written, and all 71 carry `opportunity_context`. The fields are candle end, regime, journey, and STP recommendations.
- **Empty values:** only in the 20:35 start-up record (regime and journey). That was the in-memory context not yet filled; it is not a defect.
- **Spot check:** the 06:28 range-trade record has the context candle end 06:25 (the last finished candle). Its regime is RANGING 12726.7–12776.2, the same as the trade's own "market regime at entry". Its STP list includes the active BUY 173.
- **By design:** zone-entry monitor records (130) don't carry the field; the idea record written at each zone entry does.

## 5. STP projection (R1–R6)
- **Build:** all of R1, R2-b (C1–C3, C4-b), R3-1/R3-4 (R3-2/R3-3 built off, record-only), R5 (shared ranking, F7-c0) and R6 (rank, then distance; corrective q90 rule) are built.
- **Swing correction:** done, with the evidence in `S1_CORRECTION.md`.
- **Equivalence with the research code:** exact (`EQUIVALENCE.md`).
- **Targeted tests:** all pass (engine 30, planner projection 26, execution 38, settings/docs 928, existing planner/STP 398, about 580 manager/orders/safety/records/dashboard).
- **Commit:** the development session ended overnight with the build complete and staged, so the roadmap session started the commit (the full suite, 4,134 tests) at 08:42 UTC. The swing correction applies everywhere (option A), because the owner's A/B question is unanswered.
- **Outstanding before an activation request:**
  1. the suite passes and the commit is made;
  2. the owner's A/B answer (B = one flag plus a second suite run);
  3. a live read of the broker's minimum stake and step;
  4. the deployment request.
- **Earliest DEMO:** an activation request on 17 Dec afternoon. Realistically deployed 18 Dec, against the 22–23 Dec route estimate.

## 6. TDST holdout
- **Holdout:** not run. It awaits the owner's explicit approval, and H is single-use.
- **Scoring script check:** the independent verification of the V scoring script started 08:41 UTC; result to follow.

## 7. STP Q1–Q4 under the approved projection architecture
See section 7 of the reply. Unchanged reference: `stp_four_design_questions_options_20261216.md` (`acf2214`).

## 8. Trend-only work
- **Owning session:** it ended overnight.
- **Committed:** `TREND_ONLY_MODE` as `a98c12e` (4,053 passed, 6 skipped), on 5b5019e.
- **Replays on Stage 1 (A1, B1, D1S1):** all finished at 05:40 UTC, with no errors.
- **Report:** a draft exists (`~/research/trend_only_20261216/report_draft.md`, sections 1–7); its summary and Stage 1 tables are not written.
- **Not done:** the switch is not ported to `a81e9ce`; C, TOM and K1 for Nov–Dec are deferred.
