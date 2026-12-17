# AutoBot trend-only trading: research results and the TREND_ONLY_MODE switch

**Brief:** the owner's brief "AutoBot — Trend-Only Trading Research and Implementation", 16 December 2026, and the owner's
instruction of 17 December 2026: "Complete the trend-only results report. Keep the AutoBot trend-only switch work distinct
from the independent longer-term trading system."
**Date:** 17 December 2026.
**Status:** research complete to the stage recorded here (runs not done are listed in section 9). Production is Stage 1,
`a81e9ce`, live since 16 Dec 20:33:25 UTC, with new DEMO entries resumed at 20:42:18 UTC. **Nothing from this research is
deployed and nothing in production was changed by it.** `TREND_ONLY_MODE` is committed on branch
`trend-only-mode-20261216` as `a98c12e`, based on `5b5019e`. It is **not ported to `a81e9ce` and not deployed**
(Part B).
**Prepared by:** Claude (research only). Vendor-neutral terms are used throughout ("the broker", "vendor prices").

**Scope.** This report is about the **existing AutoBot** only: its analyser, its trend strategies and a switch that limits
it to trend trades. **Nothing in this report is the independent longer-term trading system**, which is separate research
with its own owning session. No longer-horizon idea is proposed here.

**How to read the numbers.** Three kinds of figure appear, and they are labelled where they appear:
* **Hindsight measures** say what the market did, using knowledge no rule could have had at the time: the available
  movement (section 2), the leg classifications (sections 3, 6.1, 7). **They are never results.**
* **Executable replay results** come from the production engine replaying stored candles with no look-ahead, at the
  executable side with the broker's spread (sections 6 and 8, appendix A). The owner asked for replay totals in this brief,
  so they are reported, neutrally. Replays are diagnostic. **The live DEMO is the judge**, and no approved capability is
  recommended for abandonment on the basis of a replay total.
* **Re-simulations and counterfactuals** are causal but not the engine itself: the fast simulator (section 4), the gate
  counterfactual (section 6.2) and the exit re-simulator (section 6.4).

## 0. Summary for decision

**1. The 2,000-pip monthly ambition.** No configuration tested comes near it. On the broker weeks (2 Nov–15 Dec), all
sustained movement in both directions averaged about 2,800 pips a month (hindsight, 00:00–20:30 UK). The sum of every
day's whole high-to-low range was about 1,410 a month. 2,000 net would need 71–87% of all two-way leg movement after
spread and every loss. The best replayed configurations net about 530–590 a month on the broker weeks. On the 2026
vendor-price weeks, every trend-only configuration tested is below zero. The remaining gap is therefore about 1,400 a
month on the broker weeks, and more than 2,000 on the vendor weeks (section 8.4).

**2. Why the preliminary trend-only replay beat the demo record (brief section 11).** The cause is code-version drift.
The replay runs today's code over the whole period. The demo record mixes more than 25 deployments, rollbacks and
configuration changes, mostly with different exits. In the one week when live ran the current code, live and replay
agree closely. The one-candle look-ahead trap was found and avoided, and it does not explain the preliminary result
(sections 1 and 5).

**3. Trend recognition (brief C).** The analyser permits the right direction in 90–94% of legs, after a median lag of 14–16
pips. Its main defect is that pullbacks are read as reversals. About a third of leg movement happens while the analyser
says the *opposite* trend, and 93–94% of the wrong-way emerging-trend time starts with a level rejection. The tested
alternatives to the replacing-rejection rule (K1, K2) improve the readings only modestly. In trading, D1K1 did worse than
D1 on the broker weeks (+548.9 against +737.7). **No change to the rejection rule is proposed from this evidence**
(sections 3, 7 and 8.2).

**4. Executable replay results** (same engine, data and costs; broker weeks to 15 Dec 13:00 UTC; vendor weeks 23 Mar–30
Oct 2026):

| Config | What it is | Broker weeks: trades, net, PF, max DD | Vendor weeks 2026 (old base): trades, net, PF, max DD |
|---|---|---|---|
| A1 | production as now live (Stage 1) | 521, **+862.9**, 1.34, 303.2 | not run |
| B1 | trend-only: EMA pullback, slow grind and breakout, in emerging trend or trend, with the trend (= `TREND_ONLY_MODE` as built) | 205, **+622.2**, 1.47, 326.7 | B: 829, **−923.2**, 0.84, 961.7 |
| D1S1 | trend-only, new entries only in a confirmed `trend` (`EMA_PULLBACK_TREND_ONLY` on, breakout off) | 124, **+805.0**, 2.15, 173.5 | D1: 451, **−87.7**, 0.97, 400.1 |

The older-base equivalents are A +904.1, B +617.8 and D1 +737.7. Section 6.0 explains how the two bases differ. Stage 1's
analyser corrections add slow grind trades in every configuration. D1S1 is identical, trade for trade, to D1C.

* **Opening in a confirmed trend is better than opening in an emerging one.** This holds in every data set: the broker
  weeks, the vendor weeks, and the simulator's 2024, 2025 and 2026 runs. On the vendor weeks, B's emerging-trend entries
  lost −835.5 against −87.7 for its confirmed-trend entries.
* **The broker weeks were mostly one falling market.** Sells made most of every result, and the vendor weeks did not
  confirm the broker-week profit for B or D1. Strongest and weakest months are in section 8.4.
* **The state gates protect.** The 225 blocked trend ideas, opened anyway, would have lost −1,439.1 (section 6.2).
* **The current exits are the best of nine pre-registered rule sets** on D1's entries, and close to the best on B's.
  Break-even moves, trails and state exits lose (section 6.4).
* **Closing the breakout at 20:30 UK every day** costs −4.8 pips in the replay, against B (section 6.4).

**5. The switch (Part B).** `TREND_ONLY_MODE` is reversible and off if left out. When it is on, a new safety rule refuses
every new trade that is not slow grind, EMA pullback or breakout, opened in an emerging trend or trend, in the trend's
direction. Open trades and their management are unchanged. The other strategies keep their own switches; their trades
are refused, not removed. The full suite passed on the commit: 4,053 passed, 6 skipped. The switch replays
identically to B (27 trades, +217.9, on 8–13 Nov). It must be ported to `a81e9ce` before it can be deployed. A dry merge
check shows textual conflicts in three configuration and documentation files only.

**Decisions for the owner.** No production change is made or requested without approval.
* **D-TO-1.** Approve porting `TREND_ONLY_MODE` to `a81e9ce`, with the full suite and the matrix updated. This is a
  research-side task with no deployment.
* **D-TO-2.** Decide whether to activate trend-only on the DEMO after the port, and in which form:
  * **(a)** `TREND_ONLY_MODE=on` alone. This is the brief's configuration, and B1 behaviour.
  * **(b)** (a) plus `EMA_PULLBACK_TREND_ONLY=on` and `STRATEGY_BREAKOUT=off` (D1S1 behaviour). This turns off an approved
    strategy (the breakout). It also reverses the owner's earlier retention of `EMA_PULLBACK_TREND_ONLY` off (E-2).
    It is therefore presented as an option only, not a recommendation.
  * **(c)** Neither. Production stays as A1.

  The replay evidence is mixed: the broker weeks favour D1S1 on profit factor and drawdown, and the vendor weeks favour
  no trend-only form. Only the live DEMO can judge.
* **D-TO-3.** Approve or decline the daily 20:30 UK closure of the breakout. It is currently held Monday–Thursday by
  approved design. The replay effect is −4.8.
* **D-TO-4.** Say whether any of the deferred runs in section 9 are still wanted: C and TOM on the remaining weeks, K1 on
  Nov–Dec, the Stage 1 base on vendor prices, and an out-of-sample exit grid.

---

# Part A — Trend-only research results (AutoBot)

## 1. Data, code and method (reproducibility)

| Item | Value |
|---|---|
| Old base (A, B, B_EOD, C, D1, D1C, D1K1, K*, TOM, all vendor-price runs) | `5b5019e`, production from 15 Dec 08:54:37 UTC until 16 Dec 20:33 UTC, with the live `.env` switches of that time (`base.env`: credentials and the 8 dead lines removed; `TRADING=off` in replays) |
| Stage 1 base (A1, B1, D1S1) | `a81e9ce`, production since 16 Dec 20:33:25 UTC (DEMO entries resumed 20:42:18), worktree `/home/autobot/dev/trend-only-S1-20261216`, `base_s1.env` = the live Stage 1 `.env` with credentials removed and `TRADING=off` (checked on 17 Dec: every other line identical, name and value) |
| Replay engine | the W-4 harness (`w4_trading_replay_20261215/run.py`), unchanged in its engine path: each stored 5-minute candle → synthetic ticks (open, the two extremes in candle-colour order, close) → `Trading.on_candle` → STP keeper 3 s after the candle (A only). Network and writes outside the sandbox are refused (`guard.py`); no candle after the one being processed is readable |
| Broker-price data | `/opt/autobot/data/candles` — genuine broker bid/ask from 25 Oct 2026; news calendar from 31 Oct 2026 |
| Vendor-price data | `/opt/autobot/data/research/replay_stores/main` — Jan 2024–10 Nov 2026; vendor prices close to the broker's before 23 Mar 2026, the broker's mid after, with the broker's spread table (HT-10). No news calendar before 31 Oct 2026 |
| Research folder | `~/research/trend_only_20261216` (scripts, outputs, logs, the frozen C patch and its SHA-256) |
| Worktrees | `/home/autobot/dev/trend-only-20261216` (branch `trend-only-mode-20261216`), `/home/autobot/dev/trend-only-C-20261216` (5b5019e + `c_recognition_oneway_p2pec.patch`, sha256 e776fbf2…ed0cb) |

**Chronological validation.** Mechanism research: develop on 2024, validate on 2025 with parameters frozen, test on
2026 (vendor-store months, then the broker weeks). Exit research on the engine's own entries: the 32 vendor weeks of 2026
and the 7 broker weeks.

**A trap found and avoided (one-candle look-ahead).** The analyser records each state change at the START time of the
candle that decided it; the change is only known at that candle's END. Reading it at the start time makes a simple
"follow the analyser" rule look like +1,397 pips in 7 weeks (profit factor 3.3); read correctly, the same rule loses
−324. Every result here reads a state only from the end of the candle that decided it. (Checked separately: this trap
does **not** explain the brief's preliminary +411.6; filtering the replay's own trades by state gives similar totals
either way.)

## 2. How much trend movement is there? (hindsight measure, never a result)

A *sustained directional movement* is a ZigZag leg (20-pip reversal threshold, mid prices) of at least 30 pips lasting at
least 30 minutes, inside a UK trading day. Both directions count. This is hindsight: it says what moved, not what any
rule could have known.

| Period | Days | Leg pips / month, 06:00–20:30 UK | Leg pips / month, 00:00–20:30 UK | Sum of daily high–low ranges / month (06:00–20:30) |
|---|---:|---:|---:|---:|
| 2024 (vendor prices) | 260 | 3,066 | 3,369 | 1,541 |
| 2025 (vendor prices) | 259 | 3,920 | 4,552 | 1,757 |
| 2026 Jan–Oct (vendor / broker mid) | 198 | 2,884 | 3,352 | 1,462 |
| Broker weeks 26 Oct–15 Dec 2026 | 37 | 2,291 | 2,803 | 1,410 |

Lowest month: August 2026 (1,320 leg pips at 06:00–20:30). Highest: March 2026 (6,458).

**What 2,000 net pips a month would need.** In the broker weeks, 2,000 is 71–87% of *all* sustained movement in *both*
directions, net of spread and every losing trade; it is also more than the sum of every day's whole high-to-low range
(1,410). Over 2024–2026 it is 45–68% of all leg movement. For comparison, the best replayed configuration on the broker
weeks nets about 19–21% of the 00:00–20:30 leg movement (section 6), and on the 2026 vendor-price weeks every trend-only
configuration tested nets less than zero (section 8).

## 3. Does the Market Analyser recognise trends? (C: recognition)

For every leg: the analyser's state at each 5-minute candle (as known at that candle's start), "permits" = emerging trend
or trend in the leg's direction. Production analyser (`5b5019e`, live switches).

| Period | Legs | Leg pips | Never permitted | Share of leg movement while permitted | Share while the analyser says the OPPOSITE trend | Median lag before the first permit |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 762 | 37,963 | 8% | 37% | 34% | 14.8 pips (25 min); 31% of the leg |
| 2025 | 973 | 48,342 | 8% | 36% | 34% | 16.4 pips (25 min) |
| 2026 Jan–Oct | 571 | 27,192 | 10% | 39% | 32% | 15.0 pips (25 min) |
| Broker weeks | 83 | 4,037 | 6% | 47% | 30% | 14.1 pips (20 min) |

Time inside legs by state (2024 / broker weeks): emerging trend with the leg 35% / 29%; trend with 20% / 32%; **emerging
trend against 18% / 17%**; consolidation 17% / 13%; trend against 8% / 6%; ranging 2% / 1%; possible reversal 1% / 1%.

Findings, against the brief's questions:
1. **Early enough?** It permits the right direction in 90–94% of legs, but only after a median 14–16 pips (about 30% of a
   typical 49-pip leg).
2. **Too late / exhaustion too early?** The possible-reversal state is rare inside legs (1%), and the analyser almost
   never ends permission early: the pips left after the last permit ended are 4–5% of leg movement. Premature exhaustion
   is not the problem.
3. **Pullbacks confused with reversals — yes, this is the main defect.** About a third of sustained leg movement happens
   while the analyser says *the opposite* trend. The cause, tallied on 2024: **level rejections**. 405 of 726
   wrong-direction emerging trends inside legs came from "a confirmed rejection at a strong level the other way replaces the
   emerging trend" and 188 from a level rejection out of consolidation; per leg there are about 2.7 emerging-trend starts
   (both ways). Each pullback that touches a strong level flips the reading.
4. **Restoration.** Flips back to the leg's direction happen (1,356 "with" starts in 2024 legs), mostly by the same
   level-rejection rule; restoration exists but costs the lag again each time.
5. **Unnecessary switching — yes:** median 3–4 state changes per leg.
6. **Stale exhaustion into the next day — no.** At 06:00 UK the state is never possible reversal (broker weeks 0 of 38;
   2024 0 of 260) and only 1 morning in 260 carried a state older than 8 hours.
7. **The approved corrections (C: one-way trend proof minimum 3 + option B, P-2/PEC)** change this little: broker weeks
   permitted share 47% → 49%, opposite-trend leg pips 1,194 → 1,070, lag unchanged. They mainly promote emerging trends to
   "trend" sooner (which matters to the slow grind's entries; see the C trading replay).

## 4. Can a simple causal trend rule capture the legs? (D: alternative mechanisms)

Fast simulator (`sim.py`, `alt.py`): decided on a finished candle, acted on at the next candle's open at the executable
side, stop-first inside a candle, every trade closed at 20:30 UK, one trade at a time. Pre-registered: develop on 2024,
validate 2025 with parameters frozen, test 2026.

**Development (2024), 36 analyser-driven + 42 alternative rules.** Every analyser-driven rule lost: following emerging
trends lost 1,598 to 6,224 pips (≈ 14 emerging trends a day, mostly noise); following the `trend` state was the best
(−10.5 on 559 trades, profit factor 1.00, i.e. a small gross edge entirely paid away in spread). Of the textbook rules
(channel breakouts 4/8/24 h, with and without an hourly EMA 20/50 filter, the analyser trend with the hourly filter, the
London opening-range breakout; three exit families; once per side per day or repeated), only the 8-hour channel with the
hourly filter, once per side per day, was positive (+30.7 / +57.5 / +157.8, PF 1.02–1.07).

**Validation (2025), frozen:** all candidates lost — analyser trend state −885 to −1,264; 8-hour channel family −324 to
−454. **Test (2026 Jan–Oct):** analyser trend state −556 / −590; channel −287.

**Conclusion:** neither the analyser's state on its own nor a textbook intraday trend rule separates sustained legs from
noise well enough to pay GBPUSD's spread on 5-minute data. Whatever edge AutoBot's trend trading has must come from the
existing strategies' more selective entries; that is tested with the full engine below.

## 5. Why the trend-only replay looked so much better than the demo (section 11 of the brief)

**Live demo, 9 Nov–15 Dec 2026 (the record, `data/records/GBPUSD/trades.jsonl`):** 269 closed trades, −467.0 pips. The
three trend strategies: 116 trades (bot and owner closes), +14.9; bot closes only −14.7 (the brief's −14.5).
**Production replay of the same period** (Baseline A = W-4 PROD, `5b5019e`, equivalence-checked trade for trade on
1–6 Nov: 97 trades, +192.8, identical): the trend strategies 155 trades, +438.0.

Trade-by-trade matching (same strategy and direction, opened within 15 minutes):

| Group | Trades | Live pips | Replay pips |
|---|---:|---:|---:|
| Matched (the same trade both sides) | 67 | +132.6 | +476.9 |
| Live only | 49 | −117.7 | – |
| Replay only | 88 | – | −38.9 |

By week (matched live / replay; live-only; replay-only):

| ISO week | Matched n | Live | Replay | Live-only n, pips | Replay-only n, pips |
|---|---:|---:|---:|---|---|
| W46 (9–13 Nov) | 14 | +48.8 | +219.9 | 20, −45.3 | 12, +10.0 |
| W47 (16–20 Nov) | 15 | −148.7 | −103.8 | 3, −42.0 | 19, −28.1 |
| W48 (23–27 Nov) | 7 | +67.6 | +51.0 | 13, +7.4 | 19, −40.1 |
| W49 (30 Nov–4 Dec) | 5 | −2.0 | +20.0 | 9, −34.9 | 24, +58.6 |
| W50 (7–11 Dec) | 16 | +92.1 | +245.1 | 4, −2.9 | 11, −47.3 |
| **W51 (14–15 Dec, live = today's code)** | **10** | **+74.8** | **+44.7** | **0** | **3, +8.0** |

Where the gap comes from:
1. **Code-version drift (the main cause).** The replay runs today's code over the whole period; live ran under more than
   25 deployments, rollbacks and configuration changes between 9 Nov and 15 Dec (deployment records and the matrix). The
   matched-trade gap of +344 pips is concentrated in exits that today's code handles differently: on 10 Dec live closed
   three trend trades at the profit lock (+9.5, +22.1, +23.4) through the lock chronology defect HT-06 (fixed 14 Dec),
   where today's code let them reach +65.5 to +100; on 10 Nov 13:30 a matched slow grind filled 22 pips apart (live −15, replay +100 at the big-news-day
   take profit); the emerging ladder was off from 6 to 14 Dec (forensic audit, RST-01) and on in the
   replay. In the only week where live ran today's code (W51), live and replay agree closely and live did *better*
   (+74.8 vs +44.7, nothing live-only).
2. **Entries that differ by version.** The 49 live-only trades (−117.7) are mostly W46–W49: early EMA pullback rules
   (11 live-only EMA pullbacks −111.9 in W46–W47) and entries blocked by other strategies' positions in one and not the
   other (rule 12, limits).
3. **Owner closes** (SYSTEM / WEB channel) account for only about −10 of the matched gap.
4. **Entry slippage is small:** +26.3 pips in total over 67 matched trades (0.4 a trade).
5. **The replay's own optimism is small for the trend strategies.** Re-simulating the replay's B entries with a
   deliberately pessimistic intrabar rule (stop first whenever a candle reaches both) gives 213.7 against the engine's
   217.9 on the week tested (−2%).
6. **What the replay cannot reproduce.** The tick strategies (LSR, Momentum) never trade in the replay (four synthetic
   ticks per candle do not drive them): live they made 9 trades, −82.5. They are outside trend-only anyway.

**So the brief's question is answered as follows:** the preliminary trend-only replay was not wrong about *today's* code
in *that* period; the demo record is a mixture of earlier versions with materially different exits, and cannot be used
to judge today's trend strategies. Neither can a single falling market (see the direction split in section 6).

## 6. Baselines A and B on the broker weeks (executable replay)

Window: Sunday 1 Nov 22:00 UTC to Tuesday 15 Dec 13:00 UTC (32 weekdays, the last one to 13:00), genuine broker bid/ask, the stored news
calendar, identical engine, data, costs and starting conditions. **A** = production (`5b5019e`, live switches). **B** =
the same with every non-trend entry route off (range trade, level reversal, LSR, Momentum, STP structural and its zone
entry; the bounces, session sweep, New York reversal and Asian breakout were already off). Strategy parameters unchanged.
B is deterministic (8 Nov week re-run identically) and the harness's day-file cache was proven identical on every field.

| Config | Trades | Net pips | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / day | Monthly equivalent (21 days) | Share of available leg movement |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A production | 440 | +904.1 | +3,025.1 | −2,121.0 | 43.6 | 1.43 | 205.9 | +15.8 | −8.6 | +28.3 | ≈ +593 | 21.4% |
| B trend-only | 198 | +617.8 | +1,867.8 | −1,250.0 | 43.9 | 1.49 | 289.4 | +21.5 | −11.3 | +19.3 | ≈ +405 | 14.6% |

(Full monthly, strategy, state, session and direction tables: appendix A.)

### 6.0 The two bases: old base (`5b5019e`) and Stage 1 (`a81e9ce`)

Production changed while this research ran: Stage 1 (`a81e9ce`) went live on 16 Dec at 20:33:25 UTC and new DEMO entries
resumed at 20:42:18 (the pause was lifted). Every result above and in sections 3–7 was produced on the **old base**. To
keep the report about the bot as it now runs, the three central configurations were replayed again on the **Stage 1
base** (finished 17 Dec 05:40 UTC): **A1** = production as now live, **B1** = trend-only on it, **D1S1** = D1 (section
6.3) on it. Same broker weeks, harness, costs and window (to 15 Dec 13:00 UTC, 32 weekdays).

What differs between the bases: the code (`5b5019e` → `a81e9ce`) and 15 `.env` lines that Stage 1 switched on:
`ANALYSER_GOVERNS_ALL`, `ANALYSER_TREND_PROOF_ONE_WAY` with `…_PROVISIONAL` (minimum 3 candles), `ANALYSER_SLOW_TREND_FAILED_EXTENSION`,
`ANALYSER_POST_EXHAUSTION_CONSOLIDATION`, `ANALYSER_USES_HOURLY`, `HOURLY_READ`, `LEVEL_STOPS`, `LR_ENTRY_NEAR_LEVEL`,
`EMERGING_LADDER_EXCLUDES_EMA_PULLBACK`, `TRAIL_NO_LOSS`, `TREND_STILL_GOING`, `SCALE_OUT_REVERSAL`,
`STP_OBSERVED_EXTREME_REFERENCE`, `OPPORTUNITY_RECORDING`. The analyser corrections among them are the same ones as
research configuration C.

| Config | Base | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / day | Monthly equiv. (21 d) | Share of available leg pips |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A production | old | 440 | +904.1 | +3,025.1 | −2,121.0 | 43.6 | 1.43 | 205.9 | +15.8 | −8.6 | +28.3 | ≈ +593 | 21.4% |
| **A1 production** | **Stage 1** | 521 | +862.9 | +3,389.4 | −2,526.5 | 41.7 | 1.34 | 303.2 | +15.6 | −8.3 | +27.0 | ≈ +566 | 20.4% |
| B trend-only | old | 198 | +617.8 | +1,867.8 | −1,250.0 | 43.9 | 1.49 | 289.4 | +21.5 | −11.3 | +19.3 | ≈ +405 | 14.6% |
| **B1 trend-only** | **Stage 1** | 205 | +622.2 | +1,957.9 | −1,335.7 | 42.4 | 1.47 | 326.7 | +22.5 | −11.3 | +19.4 | ≈ +408 | 14.7% |
| D1 confirmed trend only | old | 113 | +737.7 | +1,393.5 | −655.8 | 47.8 | 2.12 | 142.5 | +25.8 | −11.1 | +23.1 | ≈ +484 | 17.5% |
| **D1S1 confirmed trend only** | **Stage 1** | 124 | +805.0 | +1,505.5 | −700.5 | 49.2 | 2.15 | 173.5 | +24.7 | −11.1 | +25.2 | ≈ +528 | 19.1% |

(Net / day over the 32 weekdays 2 Nov–15 Dec; available leg movement in the window 4,222 pips, hindsight, 00:00–20:30 UK.
Over the full seven weeks to 16 Dec 12:00 UTC: A1 538 trades +912.2, B1 215 +680.1, D1S1 133 +841.1. Full tables:
appendix A.)

Where the bases differ, by strategy (net pips, old → Stage 1):

| Strategy | A → A1 | B → B1 | D1 → D1S1 |
|---|---|---|---|
| slow grind | 51 +381.4 → 56 +439.1 | 51 +383.8 → 56 +439.1 | 51 +383.8 → 56 +439.1 |
| EMA pullback | 114 +256.7 → 113 +263.5 | 115 +244.7 → 114 +251.5 | 62 +353.9 → 68 +365.9 |
| breakout | 31 +1.3 → 34 −56.4 | 32 −10.7 → 35 −68.4 | off |
| STP structural | 188 +158.9 → 266 +98.5 | off | off |
| level reversal | 32 +79.2 → 30 +96.9 | off | off |
| range trade | 24 +26.6 → 22 +21.3 | off | off |

Reading:
1. **The analyser corrections prove trends sooner, which adds slow grind trades** (+5 trades, +55.3 in every
   configuration) and a few confirmed-trend EMA pullbacks. **D1S1 is identical, trade for trade, to D1C** (D1 plus
   correction C on the old base): for D1's entries the whole Stage 1 difference is the analyser corrections; the other
   Stage 1 switches changed none of D1's trades in these weeks.
2. **The breakout did worse on Stage 1** (B → B1 −57.7 on three more trades). Not attributed to a particular switch in this
   work (candidates: `LEVEL_STOPS`, `TRAIL_NO_LOSS`, `ANALYSER_USES_HOURLY`); a replay observation, not a finding about the
   breakout's design.
3. **A1 trades the STP structural strategy more** (266 against 188, net +98.5 against +158.9), consistent with the Stage 1
   STP changes (`STP_OBSERVED_EXTREME_REFERENCE`). That is outside the trend-only question and is reported only so the
   A1 total can be read.
4. The ordering of the three configurations is the same on both bases: by net, A ≈ A1 ≥ D1/D1S1 > B/B1; by profit
   factor and drawdown, D1/D1S1 are the steadiest.

**B ≈ A's own trend strategies.** Week by week B reproduces A's EMA pullback, slow grind and breakout trades; it adds a
handful that production refused because another strategy held a position (the opposite-position rule and the limits),
e.g. 12 Nov 19:00 EMA pullback sell. **In this replay A beats B by the non-trend strategies' replayed contribution**
(STP structural +146.5, level reversal +79.2, range trade +13.9). **On the live demo those strategies were the losses**:
of −467.0 live, the trend strategies were +14.9 and everything else −481.9 (level reversal −212.9, Bollinger bounce 5m
−112.0, LSR −71.8, range trade −64.3, STP structural −57.1, Bollinger bounce −54.4 …), much of it under earlier versions
and with strategies now switched off. The replay cannot test LSR and Momentum at all.

**One market, one direction.** These seven weeks were mostly a falling market: A's sells +1,117.2 against buys −228.2;
B's trades opened in "trend down" carry most of its result. That flatters any trend-following configuration and is the
reason for the 32-week vendor-price test (section 8).

### 6.1 Where B's trend pips come from and where it misses (hindsight decomposition)

87 sustained legs, 4,328 pips (00:00–20:30 UK, hindsight). B opened a trade in the leg's direction inside 57 legs
(3,195 leg pips) and those trades made +1,099.9 (25.4% of all available movement; B's net including the trades that were
not inside legs: +665.9 over the full 7 weeks).

| Leg outcome | Legs | Leg pips | Why |
|---|---:|---:|---|
| Traded | 57 | 3,195 | – |
| Idea blocked | 17 | 681 | the state table: slow grind not in an emerging trend (27 ideas), not in consolidation (12) |
| Permitted, no setup | 6 | 214 | no EMA pullback / slow grind / breakout setup formed |
| Not permitted | 6 | 195 | the analyser never said emerging trend / trend that way |
| Order refused | 1 | 43 | slow grind already had a trade open |

The same decomposition for **D1** (confirmed trend only, old base): 44 legs traded (2,557 leg pips, 100 trades, +877.0
inside legs); 30 legs idea blocked (1,320 leg pips); not permitted, no setup and order refused unchanged (6, 6, 1). D1
gives up 13 traded legs against B (mostly early-leg entries in an emerging trend) and keeps most of the pips made inside
legs (+877.0 against +1,099.9) on half the trades.

### 6.2 Are B's gates refusing good trend trades? (D: gates)

Every blocked trend idea, opened anyway at its executable price and managed with its strategy's own exits (one at a time
per strategy, never while the strategy had a real trade open): **225 counterfactual trades, −1,439.1 pips.**

| Blocking rule | Trades | Net | Win % |
|---|---:|---:|---:|
| state emerging trend: no slow grind | 99 | −417.9 | 44 |
| state consolidation: no slow grind | 62 | −380.3 | 34 |
| state consolidation: no EMA pullback | 32 | −300.2 | 9 |
| state ranging: no slow grind | 8 | −99.0 | 12 |
| EMA pullback against the emerging trend | 10 | −100.1 | 20 |
| others | 14 | −141.6 | – |

**The gates protect.** No gate examined refuses profitable trend trades on balance; relaxing them would lose.

### 6.3 Entries by state: confirmation matters (D1)

| B, state at open | Trades | Net | PF |
|---|---:|---:|---:|
| emerging trend / EMA pullback | 51 | −50.7 | 0.85 |
| emerging trend / breakout | 25 | −32.7 | 0.82 |
| trend / EMA pullback | 57 | +204.9 | 1.63 |
| trend / slow grind | 47 | +346.6 | 2.26 |

(First six weeks.) Entries opened in an *emerging* trend lose; entries opened once the analyser has proved the trend earn.
The same ordering held in every year of the simulator (section 4: emerging-state entries were the worst rules in 2024,
2025 and 2026). This is the brief's own policy ("emerging trend: subject to confirmation"), and it defines configuration
**D1**: trend entries only in the `trend` state (EMA pullback through the existing switch `EMA_PULLBACK_TREND_ONLY`; the
breakout, which by design opens out of consolidation into an emerging trend, off).

### 6.4 Profit management on B's entries (E)

The engine's own 207 entries, managed again from their fills by each rule set (pre-registered; pessimistic inside a
candle; calibration: current rules re-simulated +695.2 vs the engine's +665.9).

| Rule set | Net | PF | Max DD | EMA pullback | Slow grind | Breakout |
|---|---:|---:|---:|---:|---:|---:|
| E0 current rules | +695.2 | 1.54 | 314.6 | +307.7 | +406.3 | −18.8 |
| E1 take profit × 2 | +715.4 | 1.55 | 304.5 | +297.8 | +376.7 | +40.9 |
| E2 no take profit (lock and ladder kept) | +790.4 | 1.61 | 333.7 | +272.8 | +373.2 | +144.4 |
| E3 no TP, break-even at +10, trail 6 candles from +15 | +141.9 | 1.12 | 373.7 | −41.6 | +184.5 | −1.0 |
| E4 half at the TP, the rest trailed 6 candles | +686.8 | 1.53 | 325.4 | +316.1 | +372.0 | −1.3 |
| E5 no TP, close when the analyser turns against | +248.3 | 1.24 | 228.8 | −11.4 | +239.7 | +20.0 |
| E6 current without the emerging ladder | +772.1 | 1.55 | 304.3 | +312.6 | +406.3 | +53.2 |
| E7 no TP, trail 15 pips from +15 | +368.1 | 1.30 | 407.9 | +117.9 | +274.2 | −24.0 |
| E8 current, breakout also closed at 20:30 UK daily | +691.0 | 1.54 | 306.3 | +307.7 | +406.3 | −23.0 |

Findings: (1) **break-even moves, trails and state-based exits all lose a lot**: they close trades in healthy pullbacks
(the brief's suspicion confirmed). (2) The present fixed targets and the slow grind's lock are close to the best rule
tested; the gains of E2/E6 (+77 to +95) come almost entirely from a few breakout trades held overnight in a falling
market (within noise; the exit grid was **not** re-run out of sample on the vendor weeks: section 9). (3) The breakout's overnight hold (production design) makes
little difference here (E8 −4.2).

The same pre-registered grid on **D1's** entries (old base, broker weeks, 120 entries; calibration E0 +805.7 against the
engine's +758.3 over the full seven weeks):

| Rule set | Net | PF | Max DD | EMA pullback | Slow grind |
|---|---:|---:|---:|---:|---:|
| E0 current rules | +805.7 | 2.18 | 147.9 | +399.4 | +406.3 |
| E1 take profit × 2 | +806.8 | 2.18 | 150.5 | +430.1 | +376.7 |
| E2 no take profit (lock and ladder kept) | +778.3 | 2.14 | 150.5 | +405.1 | +373.2 |
| E3 no TP, break-even at +10, trail 6 candles from +15 | +304.0 | 1.52 | 157.0 | +119.5 | +184.5 |
| E4 half at the TP, the rest trailed 6 candles | +785.5 | 2.15 | 147.9 | +413.5 | +372.0 |
| E5 no TP, close when the analyser turns against | +365.9 | 1.65 | 122.7 | +126.2 | +239.7 |
| E6 current without the emerging ladder | +805.7 | 2.18 | 147.9 | +399.4 | +406.3 |
| E7 no TP, trail 15 pips from +15 | +558.1 | 1.88 | 180.5 | +283.9 | +274.2 |
| E8 current, breakout closed 20:30 UK daily | +805.7 | 2.18 | 147.9 | +399.4 | +406.3 |

Under D1 the current exits are the best tested (E1 equal within 1 pip); E6 and E8 are identical to E0 because D1 opens
nothing in an emerging trend and has no breakout. **No exit change (configuration E) is proposed.**

**Mandatory end-of-day closure for the breakout (B_EOD, engine replay, owner's request of 16 Dec).** The breakout is the
only trend strategy production holds overnight (Monday–Thursday, closed Friday 20:30 UK, approved design). Closing it at
20:30 UK every day instead: 198 trades, +613.0 against B's +617.8 (−4.8 in the window; −4.8 over the full seven weeks too).
Only three breakout trades differ (11 Nov 13:10 sell +50.0 held → +26.3 closed; 18 Nov 19:05 and 14 Dec 17:10 sells
smaller losses when closed). The daily closure costs almost nothing in these weeks; the financing saved is not modelled.

## 7. The key-level rejection rule: reversal or pullback? (owner's question, 16 December)

**What the rule does.** In the analyser (`analyser/states.py`) a confirmed bounce rejection at a strong level
(pivot, R1–R3, S1–S3, round numbers, the previous day's high or low) moves the state in three ways: (a) from consolidation
or ranging it starts an emerging trend in the rejection's direction; (b) **in an emerging trend, a rejection the other
way at once replaces it with an emerging trend that way** (the "replacing rejection"); (c) after a move of at least
`possible_reversal.min_trend_move_pips`, it puts an emerging trend or a trend into *possible reversal*, whose trigger then
starts an emerging trend the other way. (`TREND_ENDS_IN_CONSOLIDATION` is off in production, so (c) applies to trends too.)

**Where the wrong-direction readings come from.** Every period the analyser spent in an emerging trend *against* a
sustained hindsight leg, attributed to the event that started that emerging trend (production rule, vendor history):

| Started by | 2024 | 2025 | 2026 (to Oct) |
|---|---:|---:|---:|
| replacing rejection (b) | 51.0% | 45.7% | 48.3% |
| level rejection out of consolidation (a) | 30.0% | 31.1% | 30.4% |
| possible-reversal trigger (c) | 9.3% | 14.8% | 12.7% |
| level rejection out of ranging (a) | 3.3% | 2.7% | 1.5% |
| breakout out of consolidation or ranging | 6.3% | 5.7% | 7.1% |

**93–94% of the wrong-direction emerging time begins with a level rejection (every year); breakouts account for 6–7%.** The owner's
suspicion is confirmed in kind: a rejection at a level is very often a pullback in the existing move, and the rule reads
it as a reversal.

**Alternatives tested** (research code only: `/home/autobot/dev/trend-only-K-20261216`, `StateMachine.rejection_rule`;
pre-registered; K0, the production rule on that tree, reproduces production's 1,380 broker-week state changes exactly):

* K1 — an opposite rejection replaces an emerging trend only if its candle closes beyond the emerging trend's start
  price (the move has been given back entirely); otherwise it is a pullback and the trend stands.
* K2 — an opposite rejection is noted, and replaces the emerging trend only if within 6 candles (30 minutes) a close
  goes beyond the rejection candle's extreme the new way, or beyond the start; otherwise the trend stands.
* K3 — an opposite rejection never replaces an emerging trend (its other exits are unchanged).
* K4 — K1, plus the existing switch `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` (no rejection ends consolidation).
* K5 — (added after the first attribution, before its result) K1, and a rejection that does not break the start makes
  no possible reversal from an emerging trend either.

Time in each reading, as a share of all leg time (vendor history; production → alternative):

| Year | Rule | Trend, right way | Emerging, right way | Emerging, WRONG way | Trend, wrong way | Median lag |
|---|---|---:|---:|---:|---:|---:|
| 2024 | production | 19.5% | 34.5% | 18.5% | 7.7% | 14.8 |
| | K1 | 21.4% | 34.5% | 16.7% | 7.8% | 16.1 |
| | K2 | 21.6% | 33.9% | 16.1% | 7.8% | 15.8 |
| | K3 | 20.2% | 32.2% | 16.4% | 7.5% | 16.0 |
| | K4 | 14.2% | 23.4% | 9.3% | 5.5% | 19.4 |
| 2025 | production | 18.2% | 35.4% | 19.5% | 7.5% | 16.4 |
| | K1 | 19.3% | 35.4% | 18.3% | 8.0% | 18.0 |
| | K2 | 18.9% | 34.6% | 17.2% | 8.1% | 17.8 |
| | K3 | 18.1% | 30.6% | 19.6% | 7.2% | 19.5 |
| | K4 | 12.3% | 22.9% | 11.1% | 5.3% | 22.5 |
| 2026 | production | 20.9% | 33.9% | 17.6% | 6.8% | 15.0 |
| | K1 | 22.3% | 32.8% | 16.8% | 7.2% | 16.5 |
| | K2 | 21.6% | 32.8% | 16.0% | 6.7% | 16.0 |
| | K3 | 21.1% | 31.0% | 15.7% | 7.3% | 16.8 |
| | K4 | 14.8% | 21.8% | 9.9% | 5.8% | 20.4 |

Broker weeks (Nov–Dec 2026): production 28.4 / 31.2 / 16.8 / 5.3%; K1 30.7 / 31.4 / 14.7 / 5.7%; K2 28.0 / 31.2 / 14.7 /
6.3%; K3 29.1 / 30.1 / 13.2 / 4.1%; K4 18.8 / 22.6 / 9.0 / 3.7%; K5 30.1 / 31.6 / 14.8 / 5.7%.

Findings:
1. **K1 and K2 help in every year, but modestly**: 0.7–2.1 points more time in a right-way trend, 0.8–2.4 points less in a
   wrong-way emerging trend, at a cost of 1.0–1.6 pips of extra median lag. K3 is inconsistent (2025 worse); K4 removes
   wrong readings only by permitting far less of everything.
2. **Suppressing the replacement is not enough**, because the same rejection then reaches the possible-reversal rule
   (c): under K1 the possible-reversal trigger's share of the wrong-way time rises from 9–15% to 18–25%. K5 (closing that
   path for emerging trends) changes almost nothing on the broker weeks, so the extra possible reversals come mainly from
   proven trends, where (c) is production's rule.
3. Rejections out of consolidation (a) are the second large source (30%) and no tested alternative addresses them
   without also removing right-way starts (K4).

What this means for trading is measured in section 8 (D1K1: confirmed-trend entries with rule K1).

## 8. Configurations, out-of-sample check and the gap to 2,000

### 8.1 The policy table mapped to the analyser's real states

The analyser has five states: ranging, emerging trend, trend, possible reversal and consolidation. Each state change is
known at the end of the candle that decided it. The brief's policy maps onto them as follows.

| Brief's market condition | Analyser state | Production today (all strategies) | Trend-only, B / `TREND_ONLY_MODE` | D1 / D1S1 |
|---|---|---|---|---|
| Established trend | `trend` (up/down, incl. its slow-trend form) | trend strategies with the trend; other strategies by their own rules | EMA pullback, slow grind, breakout with the trend | EMA pullback, slow grind with the trend |
| Developing trend ("subject to confirmation") | `emerging trend` | EMA pullback and breakout with it; others by their own rules | EMA pullback and breakout with it | no new entries (waits for `trend`) |
| Range | `ranging` | range and bounce strategies (per switches) | no new entries | no new entries |
| Consolidation | `consolidation` | breakout out of it; STP and others by their own rules | no new entries (a breakout opens only once the state is an emerging trend) | no new entries |
| Exhaustion / possible reversal | `possible reversal` | counter-trend and reversal routes by their own rules | no new entries | no new entries |

The trend strategies already obeyed this table in production: EMA pullback and breakout open in an emerging trend or a
trend, slow grind only in a trend, and all of them only in the trend's direction. Trend-only therefore removes the other
entry routes; it does not change how the trend strategies read the state.

### 8.2 Every configuration on the broker weeks (executable replay)

The window is 2 Nov–15 Dec 13:00 UTC (32 weekdays), with broker bid/ask, the stored news calendar and identical
engine, costs and starting conditions. Available leg movement in the window is 4,222 pips (hindsight).

| Config | Base | Definition | Trades | Net | Win % | PF | Max DD | Net / day | Monthly equiv. |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | old | production | 440 | +904.1 | 43.6 | 1.43 | 205.9 | +28.3 | ≈ +593 |
| A1 | Stage 1 | production as now live | 521 | +862.9 | 41.7 | 1.34 | 303.2 | +27.0 | ≈ +566 |
| B | old | trend-only (non-trend routes off) | 198 | +617.8 | 43.9 | 1.49 | 289.4 | +19.3 | ≈ +405 |
| B1 | Stage 1 | trend-only | 205 | +622.2 | 42.4 | 1.47 | 326.7 | +19.4 | ≈ +408 |
| TOM | old | production + `TREND_ONLY_MODE=on` only | 8–13 Nov only: 27 | +217.9 | | | | | |
| B_EOD | old | B, breakout closed at 20:30 UK daily | 198 | +613.0 | 43.9 | 1.50 | 281.4 | +19.2 | ≈ +402 |
| C | old | B + the approved analyser corrections (one-way trend proof, minimum 3 candles, option B; P-2/PEC) | 1–6 Nov only: 45 | +217.3 (B the same week: 42, +211.4) | | | | | |
| D1 | old | B, new entries only in `trend` (EMA pullback via `EMA_PULLBACK_TREND_ONLY`, breakout off) | 113 | +737.7 | 47.8 | 2.12 | 142.5 | +23.1 | ≈ +484 |
| D1C | old | D1 + C's analyser corrections | 124 | +805.0 | 49.2 | 2.15 | 173.5 | +25.2 | ≈ +528 |
| D1K1 | old | D1 + rejection rule K1 (section 7) | 123 | +548.9 | 43.1 | 1.69 | 223.0 | +17.2 | ≈ +360 |
| D1S1 | Stage 1 | D1 | 124 | +805.0 | 49.2 | 2.15 | 173.5 | +25.2 | ≈ +528 |

D1C and D1K1 were defined before any of their results. Findings:
1. **TOM = B exactly** on its week. Rule 13 refuses at the safety checks what B switches off at the strategies.
2. **D1C = D1S1 exactly**, trade for trade. Stage 1 already carries C's analyser corrections, so B1 largely stands in for
   the C weeks that were not run (section 9).
3. **D1K1 did worse than D1.** Its trend-up entries lost −99.2, against +88.6 under D1. Rule K1's modest gain in the
   readings (section 7) did not become better trades in these weeks.
4. **Configurations E and F.** No exit rule set beat the current rules on D1's entries (section 6.4), so no engine variant
   E was built. The combined configuration F is D1 on the Stage 1 base, which is D1S1, because Stage 1 already includes the
   approved analyser corrections. No further combination was built.
5. **Re-entry.** No dedicated re-entry variant was run. On the broker weeks, only one leg (43 pips, hindsight) was missed
   because a strategy already had a trade open (section 6.1).

### 8.3 Out-of-sample: 32 vendor-price weeks, 23 Mar–30 Oct 2026 (executable replay, old base)

B and D1 were replayed with the same engine on the vendor-price store. That store holds the broker's mid with the
broker's spread table from 23 March 2026. D1 was defined on broker-week evidence (section 6.3), so these weeks are out of
sample for it.

Caveats:
* The vendor store has **no news calendar** before 31 Oct. News blackouts and the big-news-day take profit are therefore
  inactive in these weeks.
* Several weeks have candle gaps (955–1,254 candles against about 1,428).
* March covers 7 trading days only.
* A, A1, B1 and D1S1 were not run on vendor prices (section 9).

Available leg movement in the window is 21,805 pips (hindsight, 00:00–20:30 UK).

| Month | B trades | B net | B PF | D1 trades | D1 net | D1 PF | Leg pips available (hindsight) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-03 (from 23rd) | 37 | −239.6 | 0.31 | 28 | −207.1 | 0.28 | 2,535 |
| 2026-04 | 131 | −57.3 | 0.94 | 67 | −6.8 | 0.99 | 4,006 |
| 2026-05 | 103 | −282.3 | 0.66 | 45 | −113.9 | 0.72 | 2,709 |
| 2026-06 | 125 | −100.5 | 0.88 | 76 | +88.0 | 1.18 | 2,938 |
| 2026-07 | 95 | +259.6 | 1.48 | 59 | +283.7 | 1.76 | 2,889 |
| 2026-08 | 112 | −209.8 | 0.72 | 65 | −109.8 | 0.75 | 1,468 |
| 2026-09 | 112 | −167.3 | 0.77 | 58 | −73.3 | 0.84 | 2,489 |
| 2026-10 | 114 | −126.0 | 0.83 | 53 | +51.5 | 1.15 | 2,769 |
| **All** | **829** | **−923.2** | **0.84** | **451** | **−87.7** | **0.97** | **21,805** |

B's max drawdown was 961.7 and D1's 400.1. By strategy:
* B: EMA pullback −576.2 (418 trades), breakout −370.4 (166), slow grind +23.4 (245).
* D1: EMA pullback −111.1 (206), slow grind +23.4 (245).

By state at open, B lost −835.5 on its emerging-trend entries and −87.7 on its trend entries. D1's 451 trades are exactly
B's trend-state trades. By direction:
* B: buys −208.0, sells −715.2.
* D1: buys +47.1, sells −134.8.

By session, New York (16:00–20:30 UK) was the weakest in both B and D1, as it was on the broker weeks. Full tables are in
appendix A.7–A.8.

**Reading.** The vendor weeks do not confirm the broker-week profit for either trend-only form. They do confirm the
ordering: confirmed-trend entries do much better than emerging-trend entries. This is a replay of the old base without a
news calendar. It is reported as found and does not, on its own, argue for or against any approved capability.

### 8.4 Strongest and weakest months, and the gap to 2,000

| Data | Config | Strongest month | Weakest month | Best monthly equivalent | Gap to 2,000 a month |
|---|---|---|---|---:|---:|
| Broker weeks | A1 | Dec (11 days) +441.1 | Nov +421.8 | ≈ +566 | ≈ 1,430 |
| Broker weeks | B1 | Dec (11 days) +339.6 | Nov +282.6 | ≈ +408 | ≈ 1,590 |
| Broker weeks | D1S1 | Nov +520.6 | Dec (11 days) +284.4 | ≈ +528 | ≈ 1,470 |
| Vendor weeks | B | Jul +259.6 | May −282.3 (Mar, 7 days: −239.6) | Jul ≈ +237 | > 2,000 on average |
| Vendor weeks | D1 | Jul +283.7 | May −113.9 (Mar, 7 days: −207.1) | Jul ≈ +259 | > 2,000 on average |

On these figures, 2,000 net pips a month is not reachable by AutoBot's trend strategies in any configuration tested. The
movement constraint in section 2 would apply to any intraday rule on this pair: 2,000 net exceeds the sum of the daily
ranges in the broker weeks.

## 9. What was not done, and caveats

**Runs deliberately not done** (pre-claimed as deferred in `claims_deferred.txt`, to keep host load off production):

| Run | Done | Not done |
|---|---|---|
| C (trend-only + approved analyser corrections, old base) | 1–6 Nov | 8 Nov–16 Dec (6 weeks). Largely stood in for by B1, since Stage 1 carries the same corrections, and by D1C = D1S1 |
| TOM (production + `TREND_ONLY_MODE`, old base) | 8–13 Nov (= B exactly) | 6–11 Dec week |
| K1 alone (trend-only + rule K1, engine, broker weeks) | analyser timelines on all data; D1K1 on all 7 weeks | B + K1 engine replay, 1 Nov–16 Dec (7 weeks) |

**Also not done:**
* A, A1, B1 and D1S1 on vendor prices. Only B and D1 were run, on the old base.
* The exit grid out of sample on the vendor weeks.
* Engine variants E and F (section 8.2).
* A dedicated re-entry study.
* Attribution of the breakout's weaker Stage 1 result to a particular switch.

**Caveats:**
* **Coverage.** The broker weeks are seven weeks of mostly falling market. The vendor weeks carry no news calendar and
  have candle gaps.
* **Strategies the replay cannot test.** The tick strategies (LSR, Momentum) cannot be replayed. They are outside
  trend-only anyway.
* **Replay against live.** Replay against live differs mainly by version drift (section 5).
* **Live trading since Stage 1.** The live DEMO since Stage 1 (from 16 Dec 20:42 UTC) is not part of this report.
* **Hindsight figures.** Section 2, the leg classifications in sections 3, 6.1 and 7, and the "available leg pips"
  columns are hindsight and are never results.

---

# Part B — AutoBot `TREND_ONLY_MODE` switch: implementation and status

This part concerns AutoBot's own trading only. It is **not** the independent longer-term trading system, which is
separate work owned by another session and is not touched here.

**B.1 What it does.** `TREND_ONLY_MODE` takes `on` or `off`, and is off if left out. When it is on, new rule 13 in
`safety/rules.py` (`decide()`, after the opposite-position rule) refuses a new trade unless all three conditions hold:
* its strategy is slow grind, EMA pullback or breakout (`TREND_ONLY_STRATEGIES` in `strategies/common.py`);
* the analyser's state is emerging trend or trend;
* its direction matches the trend (buy with up, sell with down).

Every applicable reason is given. Other details:
* Open trades and their management are unchanged.
* No trade-manager, order or trading file reads the switch.
* Other strategies keep their own switches. Their ideas are still produced and refused at the safety checks, including
  the STP zone entry route.
* With the switch off, behaviour is unchanged.

**B.2 Code and tests.**
* Commit: `a98c12e` on branch `trend-only-mode-20261216` (pushed), based on `5b5019e`.
* Six files: `safety/rules.py`, `strategies/common.py`, `config/switches.py`, `.env.example`, `docs/SETTINGS.md`, and
  `tests/technical/test_trend_only_mode_20261216.py`.
* The new tests cover:
  * off or left out never refuses;
  * trend strategies are admitted with the trend and refused against it;
  * trades are refused outside emerging trend and trend;
  * every other route is refused even with its own switch on;
  * all reasons are given;
  * the rule sits only in `decide`.
* The full suite passed on the commit: **4,053 passed, 6 skipped**.

**B.3 Replay equivalence.** Production's switches plus `TREND_ONLY_MODE=on` (TOM) produced the same 27 trades, +217.9,
as B on 8–13 Nov. The TOM run on 6–11 Dec was deferred.

**B.4 Status.**
* **Not ported to `a81e9ce` and not deployed.** Production runs Stage 1 `a81e9ce`, which does not contain the switch.
* A dry merge (`git merge-tree`, nothing written) of `a98c12e` onto `a81e9ce` merges the code files cleanly
  (`safety/rules.py`, `strategies/common.py`, the test file). It shows textual conflicts in `.env.example`,
  `config/switches.py` and `docs/SETTINGS.md`, where both sides add switch lines at the same place.
* The port (D-TO-1) has four steps:
  1. Resolve those conflicts.
  2. Re-run the switch's tests and the full suite on the Stage 1 base.
  3. Replay one Stage 1 week with the switch on, and check it equals B1 for that week.
  4. Record the switch in the functional matrix (section 3.10, implemented, not deployed).

**B.5 Activation and rollback** (only after owner approval, D-TO-2).
* **Activation:**
  1. Tag the running commit.
  2. Deploy the ported commit.
  3. Add `TREND_ONLY_MODE=on` to `.env` (plus, for option (b) only, `EMA_PULLBACK_TREND_ONLY=on` and
     `STRATEGY_BREAKOUT=off`).
  4. The owner restarts `autobot-prices`.
* **Rollback:**
  1. Set `TREND_ONLY_MODE=off`, or remove the line (and undo the option (b) lines).
  2. The owner restarts `autobot-prices`.
  3. If needed, return to the tag.
* The switch has no state and changes no open trade, so rollback needs no clean-up.

**B.6 Proposed configuration for approval.** The configuration the brief specifies is option (a), `TREND_ONLY_MODE=on`
on Stage 1 with everything else as live. Its replay behaviour is B1. Option (b), D1S1 behaviour, is presented alongside
with its evidence for the owner's choice. Neither is applied without approval, and either would be judged on the live
DEMO.

---

## Appendix A — full tables (executable replay)

Columns follow the brief.
* "Net / trading day" in the month and "All" rows divides by weekdays: 32 on the broker weeks, 160 on the vendor weeks.
* In the strategy, state, session and direction rows, it divides by the days on which that group traded.
* Sessions are on the UK clock: Asia 00:00–07:00, London 07:00–12:00, overlap 12:00–16:00, New York 16:00–20:30, late
  20:30–24:00.
* The share of available movement is in sections 6.0 and 8.

### A.1 A production, old base (5b5019e), broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 316 | +483.8 | +2021.4 | -1537.6 | 42.1 | 1.31 | 205.9 | +15.2 | -8.4 | +23.0 |
| 2026-12 | 124 | +420.3 | +1003.7 | -583.4 | 47.6 | 1.72 | 163.8 | +17.0 | -9.0 | +38.2 |
| **All** | 440 | +904.1 | +3025.1 | -2121.0 | 43.6 | 1.43 | 205.9 | +15.8 | -8.6 | +28.3 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 114 | +256.7 | +960.6 | -703.9 | 43.0 | 1.36 | 201.3 | +19.6 | -10.8 | +9.9 |
| STP structural | 188 | +158.9 | +870.4 | -711.5 | 37.2 | 1.22 | 89.2 | +12.4 | -6.0 | +5.1 |
| breakout | 31 | +1.3 | +217.7 | -216.4 | 38.7 | 1.01 | 127.5 | +18.1 | -11.4 | +0.1 |
| level reversal | 32 | +79.2 | +198.5 | -119.3 | 62.5 | 1.66 | 31.9 | +9.9 | -9.9 | +4.4 |
| range trade | 24 | +26.6 | +88.4 | -61.8 | 62.5 | 1.43 | 21.8 | +5.9 | -6.9 | +1.9 |
| slow grind | 51 | +381.4 | +689.5 | -308.1 | 51.0 | 2.24 | 71.4 | +26.5 | -12.3 | +13.6 |
| **All** | 440 | +904.1 | +3025.1 | -2121.0 | 43.6 | 1.43 | 205.9 | +15.8 | -8.6 | +28.3 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| consolidation none | 39 | -22.6 | +102.7 | -125.3 | 38.5 | 0.82 | 52.9 | +6.8 | -5.2 | -1.4 |
| emerging trend down | 117 | +258.7 | +744.4 | -485.7 | 48.7 | 1.53 | 94.3 | +13.1 | -8.1 | +8.6 |
| emerging trend up | 100 | -252.0 | +328.4 | -580.4 | 34.0 | 0.57 | 328.9 | +9.7 | -8.8 | -9.3 |
| possible reversal down | 1 | -7.1 | 0 | -7.1 | 0.0 | 0.0 | 7.1 | – | -7.1 | -7.1 |
| possible reversal up | 1 | -10.2 | 0 | -10.2 | 0.0 | 0.0 | 10.2 | – | -10.2 | -10.2 |
| ranging none | 7 | +20.8 | +43.7 | -22.9 | 57.1 | 1.91 | 12.0 | +10.9 | -7.6 | +4.2 |
| trend down | 100 | +750.5 | +1254.5 | -504.0 | 49.0 | 2.49 | 83.1 | +25.6 | -9.9 | +35.7 |
| trend up | 75 | +166.0 | +551.4 | -385.4 | 44.0 | 1.43 | 61.1 | +16.7 | -9.2 | +10.4 |
| **All** | 440 | +904.1 | +3025.1 | -2121.0 | 43.6 | 1.43 | 205.9 | +15.8 | -8.6 | +28.3 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 73 | +439.6 | +775.2 | -335.6 | 46.6 | 2.31 | 84.2 | +22.8 | -8.6 | +16.9 |
| Late 20:30-24 | 1 | -12.0 | 0 | -12.0 | 0.0 | 0.0 | 12.0 | – | -12.0 | -12.0 |
| London 07-12 | 145 | +108.5 | +901.9 | -793.4 | 39.3 | 1.14 | 164.9 | +15.8 | -9.0 | +3.6 |
| New York 16-20:30 | 102 | -162.0 | +240.8 | -402.8 | 38.2 | 0.6 | 169.7 | +6.2 | -6.4 | -6.2 |
| Overlap 12-16 | 119 | +530.0 | +1107.2 | -577.2 | 52.1 | 1.92 | 110.4 | +17.9 | -10.1 | +17.1 |
| **All** | 440 | +904.1 | +3025.1 | -2121.0 | 43.6 | 1.43 | 205.9 | +15.8 | -8.6 | +28.3 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 193 | -237.5 | +861.1 | -1098.6 | 35.2 | 0.78 | 342.5 | +12.7 | -8.8 | -8.2 |
| SELL | 247 | +1141.6 | +2164.0 | -1022.4 | 50.2 | 2.12 | 117.3 | +17.5 | -8.3 | +35.7 |
| **All** | 440 | +904.1 | +3025.1 | -2121.0 | 43.6 | 1.43 | 205.9 | +15.8 | -8.6 | +28.3 |


### A.2 A1 production, Stage 1 (a81e9ce), broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 370 | +421.8 | +2214.4 | -1792.6 | 40.3 | 1.24 | 303.2 | +14.9 | -8.1 | +20.1 |
| 2026-12 | 151 | +441.1 | +1175.0 | -733.9 | 45.0 | 1.6 | 179.3 | +17.3 | -8.8 | +40.1 |
| **All** | 521 | +862.9 | +3389.4 | -2526.5 | 41.7 | 1.34 | 303.2 | +15.6 | -8.3 | +27.0 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 113 | +263.5 | +1028.7 | -765.2 | 38.1 | 1.34 | 248.3 | +23.9 | -10.9 | +10.1 |
| STP structural | 266 | +98.5 | +1149.9 | -1051.4 | 36.5 | 1.09 | 147.1 | +11.9 | -6.2 | +3.1 |
| breakout | 34 | -56.4 | +187.7 | -244.1 | 38.2 | 0.77 | 155.2 | +14.4 | -11.6 | -2.8 |
| level reversal | 30 | +96.9 | +198.5 | -101.6 | 66.7 | 1.95 | 31.9 | +9.9 | -10.2 | +5.7 |
| range trade | 22 | +21.3 | +83.1 | -61.8 | 59.1 | 1.34 | 21.8 | +6.4 | -6.9 | +1.8 |
| slow grind | 56 | +439.1 | +741.5 | -302.4 | 55.4 | 2.45 | 71.4 | +23.9 | -12.1 | +15.7 |
| **All** | 521 | +862.9 | +3389.4 | -2526.5 | 41.7 | 1.34 | 303.2 | +15.6 | -8.3 | +27.0 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| consolidation none | 52 | -61.5 | +149.3 | -210.8 | 34.6 | 0.71 | 88.1 | +8.3 | -6.2 | -2.8 |
| emerging trend down | 124 | +212.1 | +742.6 | -530.5 | 42.7 | 1.4 | 81.2 | +14.0 | -7.5 | +6.8 |
| emerging trend up | 95 | -218.1 | +360.6 | -578.7 | 36.8 | 0.62 | 264.6 | +10.3 | -9.6 | -7.8 |
| possible reversal down | 1 | -7.1 | 0 | -7.1 | 0.0 | 0.0 | 7.1 | – | -7.1 | -7.1 |
| possible reversal up | 1 | +6.8 | +6.8 | 0 | 100.0 | – | 0.0 | +6.8 | – | +6.8 |
| ranging none | 6 | +16.6 | +43.1 | -26.5 | 50.0 | 1.63 | 19.2 | +14.4 | -8.8 | +4.2 |
| trend down | 144 | +775.1 | +1454.8 | -679.7 | 47.2 | 2.14 | 132.7 | +21.4 | -8.9 | +33.7 |
| trend up | 98 | +139.0 | +632.2 | -493.2 | 39.8 | 1.28 | 95.9 | +16.2 | -8.4 | +7.7 |
| **All** | 521 | +862.9 | +3389.4 | -2526.5 | 41.7 | 1.34 | 303.2 | +15.6 | -8.3 | +27.0 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 82 | +436.7 | +838.7 | -402.0 | 43.9 | 2.09 | 98.1 | +23.3 | -8.7 | +16.2 |
| Late 20:30-24 | 1 | -12.0 | 0 | -12.0 | 0.0 | 0.0 | 12.0 | – | -12.0 | -12.0 |
| London 07-12 | 169 | +128.3 | +998.1 | -869.8 | 37.3 | 1.15 | 211.2 | +15.8 | -8.2 | +4.1 |
| New York 16-20:30 | 125 | -186.4 | +357.4 | -543.8 | 36.8 | 0.66 | 187.4 | +7.8 | -6.9 | -6.4 |
| Overlap 12-16 | 144 | +496.3 | +1195.2 | -698.9 | 50.0 | 1.71 | 123.5 | +16.6 | -9.7 | +15.5 |
| **All** | 521 | +862.9 | +3389.4 | -2526.5 | 41.7 | 1.34 | 303.2 | +15.6 | -8.3 | +27.0 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 266 | -325.8 | +1146.0 | -1471.8 | 34.2 | 0.78 | 453.8 | +12.6 | -8.4 | -10.2 |
| SELL | 255 | +1188.7 | +2243.4 | -1054.7 | 49.4 | 2.13 | 102.4 | +17.8 | -8.2 | +37.1 |
| **All** | 521 | +862.9 | +3389.4 | -2526.5 | 41.7 | 1.34 | 303.2 | +15.6 | -8.3 | +27.0 |


### A.3 B trend-only, old base, broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 140 | +322.7 | +1222.7 | -900.0 | 42.9 | 1.36 | 247.8 | +20.4 | -11.2 | +15.4 |
| 2026-12 | 58 | +295.1 | +645.1 | -350.0 | 46.6 | 1.84 | 136.3 | +23.9 | -11.3 | +26.8 |
| **All** | 198 | +617.8 | +1867.8 | -1250.0 | 43.9 | 1.49 | 289.4 | +21.5 | -11.3 | +19.3 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 115 | +244.7 | +960.6 | -715.9 | 42.6 | 1.34 | 213.3 | +19.6 | -10.8 | +9.4 |
| breakout | 32 | -10.7 | +217.7 | -228.4 | 37.5 | 0.95 | 139.5 | +18.1 | -11.4 | -0.5 |
| slow grind | 51 | +383.8 | +689.5 | -305.7 | 51.0 | 2.26 | 71.4 | +26.5 | -12.2 | +13.7 |
| **All** | 198 | +617.8 | +1867.8 | -1250.0 | 43.9 | 1.49 | 289.4 | +21.5 | -11.3 | +19.3 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| emerging trend down | 47 | +154.1 | +364.3 | -210.2 | 57.4 | 1.73 | 92.5 | +13.5 | -10.5 | +7.3 |
| emerging trend up | 38 | -274.0 | +110.0 | -384.0 | 15.8 | 0.29 | 354.0 | +18.3 | -12.0 | -18.3 |
| trend down | 73 | +649.1 | +1049.7 | -400.6 | 49.3 | 2.62 | 83.0 | +29.2 | -10.8 | +32.5 |
| trend up | 40 | +88.6 | +343.8 | -255.2 | 45.0 | 1.35 | 84.4 | +19.1 | -11.6 | +5.9 |
| **All** | 198 | +617.8 | +1867.8 | -1250.0 | 43.9 | 1.49 | 289.4 | +21.5 | -11.3 | +19.3 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 42 | +402.1 | +633.1 | -231.0 | 57.1 | 2.74 | 54.0 | +26.4 | -12.8 | +21.2 |
| Late 20:30-24 | 1 | -12.0 | 0 | -12.0 | 0.0 | 0.0 | 12.0 | – | -12.0 | -12.0 |
| London 07-12 | 66 | +62.0 | +542.0 | -480.0 | 42.4 | 1.13 | 180.8 | +19.4 | -12.6 | +2.3 |
| New York 16-20:30 | 38 | -115.8 | +80.4 | -196.2 | 31.6 | 0.41 | 138.0 | +6.7 | -7.5 | -6.1 |
| Overlap 12-16 | 51 | +281.5 | +612.3 | -330.8 | 45.1 | 1.85 | 106.0 | +26.6 | -11.8 | +14.8 |
| **All** | 198 | +617.8 | +1867.8 | -1250.0 | 43.9 | 1.49 | 289.4 | +21.5 | -11.3 | +19.3 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 78 | -185.4 | +453.8 | -639.2 | 30.8 | 0.71 | 285.4 | +18.9 | -11.8 | -8.8 |
| SELL | 120 | +803.2 | +1414.0 | -610.8 | 52.5 | 2.31 | 141.5 | +22.4 | -10.7 | +30.9 |
| **All** | 198 | +617.8 | +1867.8 | -1250.0 | 43.9 | 1.49 | 289.4 | +21.5 | -11.3 | +19.3 |


### A.4 B1 trend-only, Stage 1, broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 146 | +282.6 | +1259.9 | -977.3 | 40.4 | 1.29 | 271.3 | +21.4 | -11.2 | +13.5 |
| 2026-12 | 59 | +339.6 | +698.0 | -358.4 | 47.5 | 1.95 | 136.3 | +24.9 | -11.6 | +30.9 |
| **All** | 205 | +622.2 | +1957.9 | -1335.7 | 42.4 | 1.47 | 326.7 | +22.5 | -11.3 | +19.4 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 114 | +251.5 | +1028.7 | -777.2 | 37.7 | 1.32 | 260.3 | +23.9 | -10.9 | +9.7 |
| breakout | 35 | -68.4 | +187.7 | -256.1 | 37.1 | 0.73 | 167.2 | +14.4 | -11.6 | -3.3 |
| slow grind | 56 | +439.1 | +741.5 | -302.4 | 55.4 | 2.45 | 71.4 | +23.9 | -12.1 | +15.7 |
| **All** | 205 | +622.2 | +1957.9 | -1335.7 | 42.4 | 1.47 | 326.7 | +22.5 | -11.3 | +19.4 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| emerging trend down | 43 | +111.9 | +347.4 | -235.5 | 48.8 | 1.48 | 140.5 | +16.5 | -10.7 | +5.6 |
| emerging trend up | 38 | -294.7 | +105.0 | -399.7 | 13.2 | 0.26 | 344.7 | +21.0 | -12.1 | -19.6 |
| trend down | 79 | +715.4 | +1121.7 | -406.3 | 51.9 | 2.76 | 79.1 | +27.4 | -10.7 | +32.5 |
| trend up | 45 | +89.6 | +383.8 | -294.2 | 44.4 | 1.3 | 103.4 | +19.2 | -11.8 | +6.4 |
| **All** | 205 | +622.2 | +1957.9 | -1335.7 | 42.4 | 1.47 | 326.7 | +22.5 | -11.3 | +19.4 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 44 | +393.1 | +648.1 | -255.0 | 54.5 | 2.54 | 54.0 | +27.0 | -12.8 | +19.7 |
| Late 20:30-24 | 1 | -12.0 | 0 | -12.0 | 0.0 | 0.0 | 12.0 | – | -12.0 | -12.0 |
| London 07-12 | 67 | +137.0 | +626.0 | -489.0 | 41.8 | 1.28 | 209.1 | +22.4 | -12.5 | +5.1 |
| New York 16-20:30 | 40 | -98.0 | +118.3 | -216.3 | 32.5 | 0.55 | 143.0 | +9.1 | -8.0 | -4.9 |
| Overlap 12-16 | 53 | +202.1 | +565.5 | -363.4 | 41.5 | 1.56 | 106.0 | +25.7 | -11.7 | +10.1 |
| **All** | 205 | +622.2 | +1957.9 | -1335.7 | 42.4 | 1.47 | 326.7 | +22.5 | -11.3 | +19.4 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 83 | -205.1 | +488.8 | -693.9 | 30.1 | 0.7 | 315.1 | +19.6 | -12.0 | -9.8 |
| SELL | 122 | +827.3 | +1469.1 | -641.8 | 50.8 | 2.29 | 129.9 | +23.7 | -10.7 | +29.5 |
| **All** | 205 | +622.2 | +1957.9 | -1335.7 | 42.4 | 1.47 | 326.7 | +22.5 | -11.3 | +19.4 |


### A.5 D1 confirmed trend only, old base, broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 78 | +466.3 | +908.4 | -442.1 | 48.7 | 2.05 | 142.5 | +23.9 | -11.1 | +22.2 |
| 2026-12 | 35 | +271.4 | +485.1 | -213.7 | 45.7 | 2.27 | 80.5 | +30.3 | -11.2 | +24.7 |
| **All** | 113 | +737.7 | +1393.5 | -655.8 | 47.8 | 2.12 | 142.5 | +25.8 | -11.1 | +23.1 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 62 | +353.9 | +704.0 | -350.1 | 45.2 | 2.01 | 126.3 | +25.1 | -10.3 | +17.7 |
| slow grind | 51 | +383.8 | +689.5 | -305.7 | 51.0 | 2.26 | 71.4 | +26.5 | -12.2 | +13.7 |
| **All** | 113 | +737.7 | +1393.5 | -655.8 | 47.8 | 2.12 | 142.5 | +25.8 | -11.1 | +23.1 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trend down | 73 | +649.1 | +1049.7 | -400.6 | 49.3 | 2.62 | 83.0 | +29.2 | -10.8 | +32.5 |
| trend up | 40 | +88.6 | +343.8 | -255.2 | 45.0 | 1.35 | 84.4 | +19.1 | -11.6 | +5.9 |
| **All** | 113 | +737.7 | +1393.5 | -655.8 | 47.8 | 2.12 | 142.5 | +25.8 | -11.1 | +23.1 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 25 | +360.0 | +483.0 | -123.0 | 64.0 | 3.93 | 30.0 | +30.2 | -13.7 | +27.7 |
| London 07-12 | 34 | +91.8 | +343.8 | -252.0 | 44.1 | 1.36 | 98.0 | +22.9 | -13.3 | +5.4 |
| New York 16-20:30 | 24 | -68.6 | +49.4 | -118.0 | 29.2 | 0.42 | 99.7 | +7.1 | -6.9 | -5.7 |
| Overlap 12-16 | 30 | +354.5 | +517.3 | -162.8 | 53.3 | 3.18 | 58.0 | +32.3 | -11.6 | +27.3 |
| **All** | 113 | +737.7 | +1393.5 | -655.8 | 47.8 | 2.12 | 142.5 | +25.8 | -11.1 | +23.1 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 40 | +88.6 | +343.8 | -255.2 | 45.0 | 1.35 | 84.4 | +19.1 | -11.6 | +5.9 |
| SELL | 73 | +649.1 | +1049.7 | -400.6 | 49.3 | 2.62 | 83.0 | +29.2 | -10.8 | +32.5 |
| **All** | 113 | +737.7 | +1393.5 | -655.8 | 47.8 | 2.12 | 142.5 | +25.8 | -11.1 | +23.1 |


### A.6 D1S1 confirmed trend only, Stage 1, broker weeks 2 Nov–15 Dec 13:00 UTC

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 88 | +520.6 | +1010.4 | -489.8 | 50.0 | 2.06 | 173.5 | +23.0 | -11.1 | +24.8 |
| 2026-12 | 36 | +284.4 | +495.1 | -210.7 | 47.2 | 2.35 | 76.3 | +29.1 | -11.1 | +25.9 |
| **All** | 124 | +805.0 | +1505.5 | -700.5 | 49.2 | 2.15 | 173.5 | +24.7 | -11.1 | +25.2 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 68 | +365.9 | +764.0 | -398.1 | 44.1 | 1.92 | 132.3 | +25.5 | -10.5 | +19.3 |
| slow grind | 56 | +439.1 | +741.5 | -302.4 | 55.4 | 2.45 | 71.4 | +23.9 | -12.1 | +15.7 |
| **All** | 124 | +805.0 | +1505.5 | -700.5 | 49.2 | 2.15 | 173.5 | +24.7 | -11.1 | +25.2 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trend down | 79 | +715.4 | +1121.7 | -406.3 | 51.9 | 2.76 | 79.1 | +27.4 | -10.7 | +32.5 |
| trend up | 45 | +89.6 | +383.8 | -294.2 | 44.4 | 1.3 | 103.4 | +19.2 | -11.8 | +6.4 |
| **All** | 124 | +805.0 | +1505.5 | -700.5 | 49.2 | 2.15 | 173.5 | +24.7 | -11.1 | +25.2 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 28 | +368.0 | +503.0 | -135.0 | 64.3 | 3.73 | 30.0 | +27.9 | -13.5 | +24.5 |
| London 07-12 | 39 | +210.5 | +483.5 | -273.0 | 46.2 | 1.77 | 83.0 | +26.9 | -13.0 | +11.1 |
| New York 16-20:30 | 23 | -53.3 | +49.4 | -102.7 | 30.4 | 0.48 | 95.2 | +7.1 | -6.4 | -4.8 |
| Overlap 12-16 | 34 | +279.8 | +469.6 | -189.8 | 52.9 | 2.47 | 70.0 | +26.1 | -11.9 | +18.7 |
| **All** | 124 | +805.0 | +1505.5 | -700.5 | 49.2 | 2.15 | 173.5 | +24.7 | -11.1 | +25.2 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 45 | +89.6 | +383.8 | -294.2 | 44.4 | 1.3 | 103.4 | +19.2 | -11.8 | +6.4 |
| SELL | 79 | +715.4 | +1121.7 | -406.3 | 51.9 | 2.76 | 79.1 | +27.4 | -10.7 | +32.5 |
| **All** | 124 | +805.0 | +1505.5 | -700.5 | 49.2 | 2.15 | 173.5 | +24.7 | -11.1 | +25.2 |


### A.7 B trend-only, old base, vendor prices, 23 Mar–30 Oct 2026

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-03 | 37 | -239.6 | +107.5 | -347.1 | 24.3 | 0.31 | 258.2 | +11.9 | -12.4 | -34.2 |
| 2026-04 | 131 | -57.3 | +836.3 | -893.6 | 42.7 | 0.94 | 325.4 | +14.9 | -11.9 | -2.6 |
| 2026-05 | 103 | -282.3 | +542.4 | -824.7 | 35.0 | 0.66 | 360.0 | +15.1 | -12.3 | -13.4 |
| 2026-06 | 125 | -100.5 | +741.1 | -841.6 | 40.8 | 0.88 | 176.0 | +14.5 | -11.4 | -4.6 |
| 2026-07 | 95 | +259.6 | +803.8 | -544.2 | 52.6 | 1.48 | 118.4 | +16.1 | -12.1 | +11.3 |
| 2026-08 | 112 | -209.8 | +541.2 | -751.0 | 41.1 | 0.72 | 237.7 | +11.8 | -11.4 | -10.0 |
| 2026-09 | 112 | -167.3 | +574.3 | -741.6 | 44.6 | 0.77 | 347.4 | +11.5 | -12.0 | -7.6 |
| 2026-10 | 114 | -126.0 | +608.7 | -734.7 | 44.7 | 0.83 | 144.9 | +11.9 | -11.7 | -5.7 |
| **All** | 829 | -923.2 | +4755.3 | -5678.5 | 42.1 | 0.84 | 961.7 | +13.6 | -11.8 | -5.8 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 418 | -576.2 | +2369.2 | -2945.4 | 36.6 | 0.8 | 598.4 | +15.5 | -11.1 | -4.4 |
| breakout | 166 | -370.4 | +664.7 | -1035.1 | 47.6 | 0.64 | 423.9 | +8.4 | -11.9 | -3.5 |
| slow grind | 245 | +23.4 | +1721.4 | -1698.0 | 47.8 | 1.01 | 256.6 | +14.7 | -13.3 | +0.2 |
| **All** | 829 | -923.2 | +4755.3 | -5678.5 | 42.1 | 0.84 | 961.7 | +13.6 | -11.8 | -5.8 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| emerging trend down | 189 | -580.4 | +682.3 | -1262.7 | 43.4 | 0.54 | 598.5 | +8.3 | -11.8 | -6.7 |
| emerging trend up | 189 | -255.1 | +865.3 | -1120.4 | 46.0 | 0.77 | 401.0 | +9.9 | -11.0 | -3.1 |
| trend down | 224 | -134.8 | +1570.0 | -1704.8 | 37.5 | 0.92 | 356.3 | +18.7 | -12.2 | -1.6 |
| trend up | 227 | +47.1 | +1637.7 | -1590.6 | 42.3 | 1.03 | 269.0 | +17.1 | -12.1 | +0.5 |
| **All** | 829 | -923.2 | +4755.3 | -5678.5 | 42.1 | 0.84 | 961.7 | +13.6 | -11.8 | -5.8 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 157 | -46.7 | +1077.7 | -1124.4 | 45.2 | 0.96 | 158.0 | +15.2 | -13.1 | -0.5 |
| Late 20:30-24 | 16 | -150.0 | +30.0 | -180.0 | 6.2 | 0.17 | 156.0 | +30.0 | -12.0 | -11.5 |
| London 07-12 | 269 | -175.9 | +1694.5 | -1870.4 | 44.6 | 0.91 | 345.1 | +14.1 | -12.6 | -1.4 |
| New York 16-20:30 | 167 | -378.6 | +553.9 | -932.5 | 37.7 | 0.59 | 388.6 | +8.8 | -9.0 | -4.1 |
| Overlap 12-16 | 220 | -172.0 | +1399.2 | -1571.2 | 42.7 | 0.89 | 277.5 | +14.9 | -12.5 | -1.6 |
| **All** | 829 | -923.2 | +4755.3 | -5678.5 | 42.1 | 0.84 | 961.7 | +13.6 | -11.8 | -5.8 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 416 | -208.0 | +2503.0 | -2711.0 | 44.0 | 0.92 | 440.7 | +13.7 | -11.6 | -1.8 |
| SELL | 413 | -715.2 | +2252.3 | -2967.5 | 40.2 | 0.76 | 743.8 | +13.6 | -12.0 | -6.2 |
| **All** | 829 | -923.2 | +4755.3 | -5678.5 | 42.1 | 0.84 | 961.7 | +13.6 | -11.8 | -5.8 |


### A.8 D1 confirmed trend only, old base, vendor prices, 23 Mar–30 Oct 2026

| Month | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-03 | 28 | -207.1 | +80.0 | -287.1 | 17.9 | 0.28 | 222.1 | +16.0 | -12.5 | -29.6 |
| 2026-04 | 67 | -6.8 | +511.5 | -518.3 | 37.3 | 0.99 | 151.7 | +20.5 | -12.3 | -0.3 |
| 2026-05 | 45 | -113.9 | +300.0 | -413.9 | 31.1 | 0.72 | 174.9 | +21.4 | -13.4 | -5.4 |
| 2026-06 | 76 | +88.0 | +577.6 | -489.6 | 43.4 | 1.18 | 74.0 | +17.5 | -11.4 | +4.0 |
| 2026-07 | 59 | +283.7 | +654.6 | -370.9 | 50.8 | 1.76 | 79.9 | +21.8 | -12.8 | +12.3 |
| 2026-08 | 65 | -109.8 | +322.6 | -432.4 | 40.0 | 0.75 | 169.6 | +12.4 | -11.1 | -5.2 |
| 2026-09 | 58 | -73.3 | +376.9 | -450.2 | 37.9 | 0.84 | 208.0 | +17.1 | -12.5 | -3.3 |
| 2026-10 | 53 | +51.5 | +384.5 | -333.0 | 47.2 | 1.15 | 87.4 | +15.4 | -11.9 | +2.3 |
| **All** | 451 | -87.7 | +3207.7 | -3295.4 | 39.9 | 0.97 | 400.1 | +17.8 | -12.2 | -0.5 |

| Strategy | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EMA pullback | 206 | -111.1 | +1486.3 | -1597.4 | 30.6 | 0.93 | 253.3 | +23.6 | -11.2 | -1.2 |
| slow grind | 245 | +23.4 | +1721.4 | -1698.0 | 47.8 | 1.01 | 256.6 | +14.7 | -13.3 | +0.2 |
| **All** | 451 | -87.7 | +3207.7 | -3295.4 | 39.9 | 0.97 | 400.1 | +17.8 | -12.2 | -0.5 |

| State at open | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trend down | 224 | -134.8 | +1570.0 | -1704.8 | 37.5 | 0.92 | 356.3 | +18.7 | -12.2 | -1.6 |
| trend up | 227 | +47.1 | +1637.7 | -1590.6 | 42.3 | 1.03 | 269.0 | +17.1 | -12.1 | +0.5 |
| **All** | 451 | -87.7 | +3207.7 | -3295.4 | 39.9 | 0.97 | 400.1 | +17.8 | -12.2 | -0.5 |

| Session (UK) | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Asia 00-07 | 102 | +84.7 | +828.7 | -744.0 | 47.1 | 1.11 | 118.0 | +17.3 | -13.8 | +1.2 |
| Late 20:30-24 | 10 | -78.0 | +30.0 | -108.0 | 10.0 | 0.28 | 84.0 | +30.0 | -12.0 | -8.7 |
| London 07-12 | 138 | +56.3 | +1100.9 | -1044.6 | 42.8 | 1.05 | 175.2 | +18.7 | -13.2 | +0.8 |
| New York 16-20:30 | 84 | -162.6 | +313.0 | -475.6 | 31.0 | 0.66 | 223.5 | +12.0 | -8.2 | -3.2 |
| Overlap 12-16 | 117 | +11.9 | +935.1 | -923.2 | 39.3 | 1.01 | 218.9 | +20.3 | -13.0 | +0.2 |
| **All** | 451 | -87.7 | +3207.7 | -3295.4 | 39.9 | 0.97 | 400.1 | +17.8 | -12.2 | -0.5 |

| Direction | Trades | Net | Gross win | Gross loss | Win % | PF | Max DD | Avg win | Avg loss | Net / trading day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BUY | 227 | +47.1 | +1637.7 | -1590.6 | 42.3 | 1.03 | 269.0 | +17.1 | -12.1 | +0.5 |
| SELL | 224 | -134.8 | +1570.0 | -1704.8 | 37.5 | 0.92 | 356.3 | +18.7 | -12.2 | -1.6 |
| **All** | 451 | -87.7 | +3207.7 | -3295.4 | 39.9 | 0.97 | 400.1 | +17.8 | -12.2 | -0.5 |

