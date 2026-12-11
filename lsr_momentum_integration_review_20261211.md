# LSR and Momentum: integration review and design for production AutoBot 167

**Date:** 11 December 2026 · **Status:** review and design only. Nothing was implemented, deployed or restarted, and no production file was changed. **Design approval is needed before any implementation.**

**Supporting files (same folder):**
- `lsr_momentum_integration_review_20261211_port.py`: a pure-Python port of both strategies, used for the parity proof and the clock and spread checks.
- `lsr_momentum_integration_review_20261211_admission.py`: runs production's own analyser, Market Context, regime admission, direction rule and big-news windows at each researched trade, read-only. **Not run in full**: stopped on instruction; for 161 after D-00 (§8.2).

---

## 0. Summary

| # | Finding | Weight |
|---|---|---|
| F-1 | **Parity proven.** The port reproduces the research exactly: all **148/148 LSR trades** (entry, exit, reason and pips) and **all 50 Momentum days**, from the local copy of the research's tick archive. | Foundation for the acceptance tests |
| F-2 | **Clock discrepancy, unresolved.** The research applied a uniform +5 h to the tick archive. On this host the archive behaves as fixed UTC−5 for **2026**, which matches the vendor's documented EST and the earlier audit. For **2024–2025**, though, it behaves as **UK local time − 5 h**, i.e. +4 h from the last Sunday of March to the last Sunday of October. Two physical clocks show this (the weekly open and close, and US release times). If that holds, **24 of the 50 dates** were traded 1 hour late. Not yet compared with the original files on 161 (§3.1, D-00). | **Critical until resolved**: the research results are not declared invalid |
| F-3 | **Sensitivity, conditional on F-2.** Under the measured 2024–25 rule the reference results would be LSR +261.8 (was +742.8) and Momentum +287.2 (was +348.5) on the vendor's prices. With the broker's DEMO spread (1.5 pips fixed 07–21 UTC, against the vendor's median 0.6) they would be LSR +187.1 and Momentum +408.4. | High: expectations (D-01) |
| F-4 | LSR's result depends on its **end-of-day exit**. The 35 trades closed at 19:55 UK made +886.8, more than the whole +742.8. Median holding time is 2 h 27 min. Its **SELL side lost** outside the development days: −67.7 on the first validation set and −166.0 on the second. | High (D-08, D-09) |
| F-5 | The Momentum ratchet is **non-latching**. The tight 10-pip trail only works while profit is still ≥ 20, so in practice it bites only after a peak of about +30. Between +20 and +30 the 30-pip trail is back in force. | Behaviour to approve (D-13) |
| F-6 | Momentum is **in effect a stop-and-reverse system**. In 53 of 92 follow-on entries the next signal came within 60 s of the previous exit, and 24 of those reversed direction. | High: needs confirmed closes and a 1-per-strategy slot (D-14) |
| F-7 | **The live engine cannot run tick strategies today.** It sees only the latest tick each time its loop empties the event queue (about once a second, and never while the loop is blocked by an order call or a candle step). It stores no ticks. It always sends a TP. It moves stops with at least 4 blocking REST calls. New plumbing is needed (§7). | Blocking: design §7, §12 |
| F-8 | **An unknown strategy name stops all trading.** `SWITCH[...]` and `ALLOWED_IN[...]` raise a KeyError, which stops the engine (`trading["engine"] = None`). Once the name is registered, it silently inherits about a dozen name-keyed rules: the 12-pip stop, the 100-pip TP, the direction rule, the big-news close, the level-rejection close, the regime premise with a half close that the sender refuses, and the bounce close-against. Each needs an explicit decision (§10, D-17 to D-28). | High |

**Recommendation.**
- Resolve the clock first (D-00: a direct comparison with the original files on 161), then decide D-01.
- If yes, build behind two switches, both off if left out, with the tick plumbing of §7.
- Begin with a **record-only** stage: signals and would-be trades are journalled but not sent (D-29). The live DEMO account then judges the strategies on the broker's own ticks before any order is placed.

---

## 1. Production baseline on AutoBot 167 (requirement 1)

| Item | Value (checked 11 Dec 2026) |
|---|---|
| Host | `ubuntu-s-2vcpu-4gb-120gb-intel-lon1` (2 CPU, 3.9 GB) |
| Checkout | `/opt/autobot`, branch `deploy-23nov`, HEAD **`810ce30`** = `origin/deploy-23nov` |
| `autobot-prices` (bot) | PID 2004286, started **10 Dec 10:29:19 UTC**, when HEAD was **`5f7365f`** (STP exit corrections C1–C3) |
| `autobot-dashboard` | PID 2042106, started **11 Dec 08:53:10 UTC** on **`810ce30`** |
| `5f7365f..810ce30` | Dashboard files, fixtures and tests only (`dashboard/stp.py`, `dashboard/stp_trades.py`, `dashboard/static/*`, `tests/*`). No bot code. |
| Working tree | Seven untracked files (another session's research). No tracked bot code is modified. |
| Instrument | GBPUSD, prices in broker points (1 point = 1 pip), £10/pip |

**The running production code is `810ce30`.** The bot process is identical to `5f7365f`; the dashboard is on `810ce30`.

**Live switches relevant here:**
- **On:** TRADING, MARKET_CONTEXT, REGIME_ADMISSION, REGIME_MANAGEMENT, REGIME_EXHAUSTION, RANGE_REGIME_TIMING, EDGE_ENTRY, EDGE_REACH, TREND_STRATEGIES_INDEPENDENT.
- **Off:** OPPOSITE_POSITION_RULE, STP_AUTHORISES_ENTRIES, ONE_SIGNAL_ONE_TRADE, all entry filters.
- **Trade defaults:** NEW_TRADES 06:00–20:30 UK, STOP_LOSS_PIPS 12, TAKE_PROFIT_PIPS 100.

---

## 2. Sources reviewed and parity (requirement 2)

| Source | Where (branch `research/backtest-integrity-audit-20261210`, b97a1a0) |
|---|---|
| LSR detector | `research/opportunity_bot_tick_oracle_20261210/trend_focus/scripts/local_swing_reversal_v1_fix.py` (116 lines) |
| LSR management | `trend_focus/scripts/exp_F_original_ml.py:93-170` `manage_trade`, called with `I_MGMT = init_sl 18, protect_at 20, protect_lock 10, trail_pip 35` |
| LSR admission (busy) | `trend_focus/scripts/eval_lsr_v1_fix.py:54-63` `run_vf` |
| Momentum entry | `strategy_research/scripts/entries_and_exits.py:38-57` `tf_momentum(R=30, K=60, lock=30)` |
| Momentum execution | `entries_and_exits.py:154-165` `run_system`; `strategy_research/scripts/common.py:69-119` `execute` |
| Momentum exit | `common.py:155-166` `ratchet_trail(30, 10, 20)` = "ratchet_30_10_20" |
| Reference run | `trend_focus/scripts/eval_targeted_filters.py` (part 34); results in `trend_focus/results/targeted_frozen_daily.csv` and `lsr_v1_fix_trades.csv` |
| 50 days | dev-10 (`experiments_v2/scripts/common_10d.py`), OOS-20 (`results/validation_dates.txt`), FRESH-20 (`results/fresh_validation_dates.txt`) |

**Parity method.**
- The research tick cache (`/mnt/volume_lon1_…/cache/by_utc`) is on another host.
- The same vendor ticks are here in `data/research/ig161/gbpusd_ticks_2024_2026.tar.gz`.
- The port (supporting file) re-implements both strategies without numpy or numba: production's venv has neither. Rolling highs and lows use monotonic deques with the research's earliest-index tie rule, and prices are cast to float32 as the research parquet stores them.
- It uses the research's day stitching and its uniform +5 h.

**Result:**

| | Research | Port | Mismatches |
|---|---|---|---|
| LSR trades (entry ns, exit ns, reason, pips) | 148 / +742.80 | 148 / +742.80 | **0** |
| Momentum per day (trades, pips) | 135 / +348.50 | 135 / +348.50 | **0 of 50 days** |
| By sample (LSR) | dev +367.5, OOS +288.8, fresh +86.5 | identical | 0 |
| By sample (Momentum) | dev +269.0, OOS +46.7, fresh +32.8 | identical | 0 |

This port is the reference implementation the production code must match (§13, T-P1/T-P2).

---

## 3. Research data integrity (bears on requirements 2–4)

### 3.1 Clock (F-2): unresolved discrepancy, evidence so far

The vendor documents its tick timestamps as fixed EST (UTC−5, no daylight saving), and the 10 December audit applied a uniform +5 h. This review **does not declare the research results invalid**. It records a discrepancy that must be resolved on 161 (D-00).

**Provenance of the archive on 167**
- `data/research/ig161/gbpusd_ticks_2024_2026.tar.gz`, sha256 `44dbee9c…3fb68`, checked on 11 Nov (`docs/research/tick_archive_check_20261111.md`).
- 704 daily `.npy` files built on 161 from `/opt/tradingbot/data/tick_cache_daily/GBPUSD/`. That cache was itself built from the block-volume CSVs `GBPUSD_ticks_YYYY.csv`. Per the audit, those CSVs were concatenated from the vendor's monthly ASCII tick files.
- 161's README says the `.npy` bytes were written **before** the +5 h fix and **never rewritten**. So the labels should be the CSV's labels. The parity proof confirms the relationship: the research cache is exactly the `.npy` labels + 5 h, for all 148 LSR trades.
- **Not verified:** whether the CSVs on the block volume equal the vendor's original monthly files, i.e. whether a conversion happened before the CSV. Reaching the 161 archive from this host was refused by the permission system, so the direct comparison was **not** made.

**Tests on 167 that do not depend on any candle file**

| Clock | 2024–2025 labels | 2026 labels |
|---|---|---|
| Friday close / Sunday open (the FX week runs 17:00 to 17:00 New York time) | Label **16:59 / 17:00 in US summer** (52/53 Fridays, every Sunday) and in winter. In the weeks between the US and UK clock changes (10–29 Mar 2024, 27 Oct–1 Nov 2024, 9–28 Mar 2025, 26–31 Oct 2025) **15:59 / 16:00**. | 15:59 / 16:00 from 8 Mar (US summer). Sunday 29 Mar starts at 17:00: at +5 h that is 22:00 UTC, an hour after the open, i.e. a late start (the 10 Nov note found 2026 weeks missing the broker's first hour). |
| US data releases at a known UTC time (payrolls 08:30 New York) | Payroll spike at label **08:30 in both seasons** (14 of 15 releases, e.g. 12:30 UTC releases in summer). The exception, 1 Nov 2024 (07:30), is in a gap week. Other high-impact US releases on the 50 dates agree (e.g. CPI 2024-07-11: 251.6 pips in the +4 h minute against 2.4 in the +5 h minute). | Winter-only releases: +5 |
| The broker's own 5-minute mid in true UTC (161 `GBPUSD_mid_2026`, exact broker prices from 23 Mar 2026) | none overlaps | **+5 h best on every day 23–31 Mar**, including 30–31 Mar after the European change (median gap 0.45–0.65 pips against 5–16 at ±1 h) |

**Reading**
- Sunday opens alone could be late starts, but the Friday-close and release evidence cannot be explained that way: ticks cannot continue after the market has closed, and a release cannot move the price before it is published.
- **2026:** the labels fit **fixed UTC−5**, as documented, so the research is right for its 5 dates in 2026.
- **2024–2025:** the labels fit **UK local time − 5 h**. Fixed EST does not fit:
  - a 16:59 Friday label in US summer would be 21:59 UTC, an hour after the market has closed;
  - a summer payroll at 12:30 UTC would carry the label 07:30.
- So either the 2024–25 CSVs were converted somewhere between the vendor and 161's CSV, or those years' vendor files differ from the documented convention.
- The direct check on 161 (D-00) decides which.

**Withdrawn evidence.** My first check used 161's 2024–25 "broker" 5-minute candles (`data/research/ig161/GBPUSD`), which matched a US-date table 45 of 45. The 11 Nov check found those candles were **built from these same ticks**: all 149,526 candles match exactly. The comparison is circular, and those candles' labels follow US dates (e.g. +4 on 1 Nov 2024, where both physical clocks above give +5). It is not used.

**Timezone of the candles used for comparison**
- `data/research/ig161/GBPUSD` (2024–25, labelled as the broker's bid, UTC): built from the vendor ticks, **not the broker's**, with a US-date conversion. Not a valid reference.
- `GBPUSD_mid_2026` from 23 Mar 2026: the broker's own prices, **true UTC**. On 10 Nov they matched the bot's own broker candles exactly where both exist. January–February 2026 in that folder are 5 h early, as documented.
- Production's live candles (`data/candles/GBPUSD`): the broker's `UTM` timestamps, true UTC. They do not overlap the archive (archive to 31 Mar 2026; live from Oct 2026).

**What the clock affects if the measured rule holds:** 24 of the 50 dates (EU summer time, 2024–25) were 1 hour late in the research. On those days LSR's `07–18 UTC` gate ran 06–17 UTC, and both 19:55 UK deadlines ran at 18:55 UK. Each strategy's own 30- and 60-minute windows are unaffected.

### 3.2 Spread and costs

| | Research | Broker DEMO, live |
|---|---|---|
| Spread, 07–21 UTC | vendor bid/ask, median 0.6 pips (research's own measurement, `SIGNAL_DEFECT_CORRECTION.md:182`) | **1.5 pips** median and p95 for every hour 07–20 UTC (5-minute candles, Nov–Dec 2026) |
| Spread, 21–23 UTC | vendor | 4.4 mean at 21:00 UTC, 16.9 at 22:00 UTC (rollover) |
| Slippage | 0.3 pips per trade, plus a 2-tick delay at entry and exit | market orders filled at the broker's confirmation level (no slippage field is recorded today) |

### 3.3 Sensitivity to the clock and the spread (conditional on 3.1; not a strategy verdict)

All rows use identical code and the same 50 days; only the input changes. Rows 2 and 3 assume the measured rule of 3.1 (2024–25: UK local − 5 h; 2026: +5 h). They become void if the check on 161 confirms a uniform +5 h.

| Run | LSR n / pips (dev / OOS / fresh) | LSR BUY / SELL | Momentum n / pips (dev / OOS / fresh) |
|---|---|---|---|
| Research as published (parity) | 148 / **+742.8** (+367.5 / +288.8 / +86.5) | +791.0 / −48.2 | 135 / **+348.5** (+269.0 / +46.7 / +32.8) |
| Measured clock, vendor prices | 159 / **+261.8** (+221.4 / −23.8 / +64.2) | +538.1 / −276.3 | 134 / **+287.2** (+281.8 / +3.4 / +2.0) |
| Measured clock, broker spread (mid ± ½ typical spread, at least 1.5) | 157 / **+187.1** (+145.6 / +23.8 / +17.6) | +488.2 / −301.2 | 131 / **+408.4** (+255.2 / +64.1 / +89.1) |

**Reading.**
- **LSR:** if the measured rule holds, most of its reference result depends on the 1-hour difference: its gate and its 19:55 deadline ran an hour earlier on the 24 EU-summer days. Its SELL side loses in every row except the in-sample dev-10.
- **Momentum:** totals move by about 120 pips between rows 2 and 3, when only the quotes change (the spread). Its outcome is path-sensitive and rests on a few days: in the reference run the best 5 days give +458.2 of the +348.5 total, and the median day is 0.0.
- **Sample:** the dev-10 days are in-sample for both strategies (parameters chosen there). On the 40 later days the reference run gives LSR +375.3 and Momentum +79.5.

This is reported as a review finding because the brief names +742.8 and +348.5 as the reference. The live DEMO account remains the judge. D-01 asks how to proceed.

---

## 4. LSR: line-by-line review (requirements 2–4)

### 4.1 Recognition (`local_swing_reversal_v1_fix.py:50-116`)

| Line(s) | Behaviour | Review |
|---|---|---|
| 76–79 | Every tick; skipped outside `hours_start ≤ hour < hours_end` (7–18); skipped within `cooldown_s` (1800 s) of the **last raw signal** | `_hour_of_day` (`compression_breakout.py:44-47`) is **UTC hour** from ns mod day. UTC, not UK: 08:00–19:00 UK in summer. **R-1** |
| 81–85 | Window = ticks `[k, i-1]`, where `k` is the last tick at or before `ts[i] − 30 min`. It needs `ts[i-1] − ts[k] ≥ 24 min` (80 %) | Causal. The window starts one tick before the 30-minute cutoff. The 80 % rule tolerates up to 6 minutes of missing ticks at the start, but not data gaps inside the window. |
| 87–93 | `hi`, `lo` = bid max and min over the window (earliest index on ties); skip if `hi − lo > 15 pips` | Bid only. In production this is the broker's SELL price. **R-2** |
| 95–99 | `short_eligible` = high touched ≤ 15 min ago and `hi − bid ≥ 4 pips`; `long_eligible` = mirror | "Touched within 15 min" uses the **earliest** tick at the max. If the max was touched again later, the earlier time counts, so a fresher re-test can fail the 15-minute rule. **R-3** |
| 101–107 | Both eligible: the side whose extreme was touched more recently wins | The v1_fix change. With both eligible the range is 8–15 pips, so the two retreats overlap. 6/723 raw signals; none became a trade. **D-05** |
| 108–115 | Otherwise the eligible side | Same as v1 |
| 57 `touch_tol_pip=0.5` | **Never used** | Redundant parameter. **R-4** |
| 79 / eval 58–59 | The cooldown starts from **every raw signal**, including those refused because a trade is open | A signal refused while busy still blocks the next 30 minutes. A production version that starts the cooldown only on traded signals would trade differently. **D-06** |
| Gate opening | Conditions already true before 07:00 UTC fire on the **first tick at 07:00** | 21 of 148 reference trades fire between 07:00:00 and 07:00:59 UTC (+46.4). On the measured-clock, broker-spread run (3.3): 22 trades, −15.2. **D-07** |
| Performance | Re-scans the 30-minute window on every tick: O(n·w) | A production version must use rolling deques (the port does), or it will hold up the price loop. **R-5** |

### 4.2 Timing and execution (`exp_F_original_ml.py:93-170`)

| Line(s) | Behaviour | Review |
|---|---|---|
| 98–101 | Entry at tick `signal + 2` (DELAY); refused if at or after the deadline (19:55 UK) | The 2-tick delay is ~1–2 s on vendor ticks and ~4–5 s on the broker's stream (0.44 ticks/s, docs/PRICES_AND_CANDLES.md:257). Production fills on a market order instead. **R-6** |
| 101 | BUY at ask, SELL at bid | Correct |
| 102 | `peak_px = bid[e]` for **both** sides | For a SELL the "peak" is the bid trough |
| 104 | `stop_px` set for the initial stop but **not used** while unprotected (line 133 checks `pnl ≤ −18` instead) | Same level in effect. Cosmetic. **R-7** |
| 117–124 | BUY P&L on bid; SELL P&L on ask; SELL trough tracked on **bid** | **Bid/ask asymmetry**: a SELL's trail distance is `ask − bid_trough`, so it is tighter than a BUY's by the spread (1.5 pips at the broker, against 0.6 in the research). **R-8** |
| 126–130 | Protect: at `pnl ≥ 20`, the stop goes to entry ± 10 (latching); `pnl − 10 ≥ 4` (broker minimum) is always true here | The broker-minimum check is redundant at these values. **R-9** |
| 133–141 | Unprotected: exit when `pnl ≤ −18`, i.e. on the bid for a BUY and the ask for a SELL, like a broker stop | **Equivalent to a broker stop at entry ∓ 18.** In the research it fills at tick `i + 2`, not at the stop. Worst reference loss −22.1 (initial stops average −18.59). |
| 142–150 | Trail: exit when `peak − bid ≥ 35` (BUY) or `ask − trough ≥ 35` (SELL), checked in every state | The trail is active from entry. Before protection it can only fire on a peak of about +17 to +20 that falls back 35 pips. After protection it overtakes the +10 lock only above a peak of +45. **R-10** |
| 107–116 | Deadline 19:55 UK: exit at the last tick **before** the deadline, no delay | 35 trades, +886.8 (F-4). The production equivalent is a scheduled close at 19:55 UK (D-10), which comes before production's 20:30 forced close. |
| 161–170 | "end-of-ticks" fallback | Unreachable within the window |
| eval 57–63 | One LSR trade at a time; signals while busy are dropped | Matches production's `max_open_trades_per_strategy = 1` (rules.py:140-142) |
| — | No fixed TP | Production always sends a TP (default 100). Two reference trades reached MFE ≥ 100 (best +132.6), so a 100 TP would change results. **D-12** |

### 4.3 Defect and assumption list (LSR)

- **R-1:** UTC hour gate. If the measured rule of §3.1 holds, the research applied it on a clock 1 h late on 24 days.
- **R-2:** Bid-only recognition, an implicit assumption. The broker's SELL price is the equivalent.
- **R-3:** Earliest-touch tie rule for "touched within 15 min" is undocumented; it differs from "last touch".
- **R-4:** `touch_tol_pip` is unused.
- **R-5:** O(n·w) scan: a performance hazard in a live loop.
- **R-6:** The 2-tick delay is tied to tick density; the broker's stream is about 4× sparser than the vendor's.
- **R-7:** `stop_px` is set but unused before protection.
- **R-8:** A SELL trail is tighter than a BUY's by the spread.
- **R-9:** The broker-minimum check is always true at these values.
- **R-10:** Before protection the 35 trail can fire in a narrow band; it exits slightly before the −18 stop in rare cases.
- **Documentation vs behaviour:**
  - The report says "compression gate, hour gate" without saying the hour is UTC.
  - The cooldown starting on unexecuted signals is not stated.
  - The 07:00 gate-opening cluster is not mentioned.
  - The SELL-side loss is shown but not drawn on.

---

## 5. Momentum: line-by-line review (requirements 2–4)

### 5.1 Recognition (`entries_and_exits.py:38-57`)

| Line(s) | Behaviour | Review |
|---|---|---|
| 39–41 | Window 06:00 UK + `lock_min` 30 = **06:30 UK** to **20:00 UK**; entries at or after 19:55 refused by `execute` | UK clock (unlike LSR's UTC). The research's own audit (RESTRICTIONS_AUDIT M3) classes the lockout as "imposed, not authorised". **M-1** |
| 46 | `if ts[i] - last_signal < 60 * NS` | The comment says "1-s de-dupe"; the code is **60 seconds**. The audit table repeats the wrong "1s". **M-2** (documentation error; behaviour = 60 s) |
| 48–50 | Look-back = bid over `[ts[i] − 60 min, ts[i])` (searchsorted left, current tick excluded) | Causal |
| 51–56 | BUY if `bid − min ≥ 30 pips`, **elif** SELL if `max − bid ≥ 30` | **BUY takes priority** if both hold (needs a 60-minute range ≥ 60 pips). **M-3** |
| — | Signals are generated whether or not a trade is open; the cooldown starts on every raw signal | While the move persists, a signal fires every ≥ 60 s. After an exit, the **first** signal at or after the exit fill is taken (`run_system:159`). **M-4**: stop-and-reverse (F-6) |

### 5.2 Execution and the ratchet (`common.py:69-119`, `155-166`)

| Line(s) | Behaviour | Review |
|---|---|---|
| 79–85 | Entry at `signal + 2` ticks; BUY at ask, SELL at bid | As LSR |
| 86–88 | `peak = bid[e]`, `trough = bid[e]` | |
| 94–99 | Peak and trough on **bid**; P&L on bid (BUY) and ask (SELL) | Same asymmetry as R-8. **M-5** |
| 158 | `R = 10 if running_pnl ≥ 20 else 30`, **recomputed on every tick (non-latching)** | **M-6**: see 5.3 |
| 159–164 | BUY: `peak − bid ≥ R`; SELL: `ask − trough ≥ R` | |
| — | **No initial stop and no TP** | The only protection at entry is the 30-pip trail from the entry bid. As a broker stop that is **31.5 pips** from a BUY's fill at the broker's spread (`ask − spread − 30`) and **30.0** from a SELL's. Worst reference loss −32.2. **M-7** |
| 100–110 | Exit at tick `i + 2`, minus 0.3 slippage | |
| 111–119 | Window end: exits at index `last` = the **first tick at or after** the deadline (`searchsorted`). LSR uses the tick before. | One tick past the deadline: a tiny inconsistency. **M-8** |
| `run_system:158-164` | One at a time; next admitted signal at or after the previous exit fill | Matches `max_open_trades_per_strategy = 1`, but needs the close **confirmed** before the next order (§7.4) |

### 5.3 The non-latching ratchet (M-6)

- On continuous ticks the trail distance is 10 only while profit is still ≥ 20. When the price falls from a peak of P (profit), the 10-pip trail triggers at P − 10, but only if P − 10 ≥ 20. Otherwise R has already reverted to 30.
- So in practice:
  - **peak < +20:** 30-pip trail from the peak;
  - **peak +20 to +30:** 30-pip trail from the peak (the tight trail never bites; such trades can end as losses);
  - **peak ≥ +30:** exit at about peak − 10 (≥ +20).
- Spread shifts the thresholds slightly for a SELL (M-5).

| Run (50 days) | MFE < 20 | MFE 20–30 | MFE ≥ 30 |
|---|---|---|---|
| Reference | 67 / −1097.7 | 18 / +3.0 | 50 / +1443.2 (lowest exit +19.9) |
| Measured clock, broker spread (3.3) | 63 / −1078.0 | 19 / +41.8 | 49 / +1444.8 |

A latching ratchet (10 for good once +20 is reached) gave 151 trades / +334.5 on the reference inputs. It is not a recommendation: D-13 asks only whether the researched non-latching rule is the one wanted.

### 5.4 Defect and assumption list (Momentum)

- **M-1:** UK-clock window, mixed with LSR's UTC gate. The lockout is classed as unauthorised by the research itself.
- **M-2:** Code says 60 s; comments and audit say 1 s. The code is what produced +348.5.
- **M-3:** BUY priority when both sides qualify.
- **M-4:** Stop-and-reverse after an exit. Within the reference run, 53 of 92 follow-on signals came ≤ 60 s after the previous exit, and 24 of them reversed. Up to **11 trades a day**.
- **M-5:** A SELL trail is tighter by the spread.
- **M-6:** The ratchet is non-latching. The documentation's "tighten to 10 at +20" describes something different from the code's behaviour.
- **M-7:** No initial stop; the first broker stop distance is asymmetric (31.5 BUY, 30 SELL at a 1.5 spread).
- **M-8:** The window-end exit price is one tick past the deadline.
- **Concentration:** the 5 best days exceed the 50-day total; the date-order drawdown is 185.8 pips (§3.3).

---

## 6. Bid/ask, spread, slippage and stop execution (requirement 4)

| Topic | Research | Production today | Integration rule (proposed) |
|---|---|---|---|
| Recognition price | Bid only | Engine ticks have `buy` (offer) and `sell` (bid) | Use `tick.sell` for every recognition series (parity) |
| Entry price | ask (BUY), bid (SELL) at signal + 2 ticks | Market order; fill = the broker's confirmation `level` | Record the signal tick's bid and ask, the order-send tick, the fill, and **slippage = fill − signal-tick executable price** (new field) |
| P&L | BUY on bid, SELL on ask | Same convention | Same |
| Spread | Vendor's, median 0.6 | 1.5 fixed in hours; 4–17 at rollover | No spread gate exists in production or the research. None is proposed unless approved (D-30). Both windows end before 21:00 UTC. |
| Slippage | 0.3 per trade | Live journal: median 0.8 adverse between the idea price and the fill (237 trades; the idea price is not always the executable price) | Measure per trade (above) |
| Initial stop | LSR: closing price ≤ entry − 18. Momentum: none (30 trail from the entry bid) | A broker stop is always sent, as a distance | LSR: send `stopDistance` 18. Momentum: send the trail's starting level (M-7, D-15). Both are real broker stops, so a crash or restart never leaves a trade unprotected. |
| Stop moves (protect, trail) | Checked on every tick; exit 2 ticks later at market | `move_stop`: ≥ 4 blocking REST calls, retries 30 s, 3 attempts. The broker's own trailing stop is never used. | §7.3: **bot-side tick monitoring closes at market** when the researched level is crossed (parity). The broker stop is moved as a **backstop**, rate-limited (D-16). |
| Broker minimum distance | 4 pips assumed (unused) | Not pre-checked at entry. Never refused in the journal so far (no `ig_min_stop_refusals.jsonl`). Moves clamped by `_nearest_allowed`. | 18, 30 and 10 pip distances are all well above the market's minimum. Keep the existing refusal handling. |

---

## 7. Real-time integration without look-ahead, duplicates or candle approximation (requirement 5)

### 7.1 What production does now

- `ig/stream.py:374-385` subscribes `CHART:<epic>:TICK` (BID, OFR, UTM), DISTINCT mode.
- The Lightstreamer thread puts each update on a queue. **One main thread** runs `pump()` (empties the queue), then `check()`, then `every_second()` (stream.py:294-313).
- `PriceFeed` validates each tick and keeps only `last_tick` (feed.py:157-199). No receive time is kept, and **ticks are not stored**.
- `every_second()` calls `engine.on_price(feed.last_tick)` (service.py:149-157). Ticks that arrive together, or while the loop is blocked (a candle step, `reconcile`, order sends with blocking confirm waits), **collapse to the last one**.
- The existing intrabar path (`peek`) rebuilds all strategies from a forming candle made of sampled ticks, and allows one try per strategy, direction and 5-minute candle.

So neither strategy can be put on the existing hooks without changing what it sees.

### 7.2 Proposed tick path

1. **Per-tick hook in `PriceFeed.on_tick`.** After validation, every tick goes, in order, to a new `TickStrategies` dispatcher (new module `trading/tick_strategies.py`). Each tick carries broker time (`UTM`) and a new local receive time. The dispatcher runs **in the Lightstreamer-fed main thread inside `pump`**, so it sees every tick even when a batch arrives at once.
2. **Recognition is pure and incremental.** `strategies/local_swing_reversal/` and `strategies/momentum/` each hold a rolling-deque state machine, the production twin of the port. Each takes one tick at a time, never reads a future tick and never reads candles: no look-ahead and no candle approximation.
3. **Signals become ideas, not orders, in the hook.** The dispatcher queues each signal (strategy, side, signal tick, bid/ask). The order is placed by the engine **outside** the tick callback, at the next point where the loop may block (`every_second`). The research's "+2 ticks" delay is then replaced by the real send latency, which is recorded (D-04).
4. **Duplicate protection.**
   - Each strategy has one slot (`max_open_trades_per_strategy = 1`, already the rule).
   - Plus a per-strategy **pending** flag from signal to confirmed open or refusal.
   - Plus a signal identity `(strategy, signal UTM, side)` written to `decisions.jsonl` before sending. A replayed or restarted process never resends one already recorded.
   - The existing `sending` record (fsynced before the broker is contacted, sender.py:1130) covers the order itself.
5. **Busy rule (parity).** A signal that arrives while the strategy's trade is open, or its close is unconfirmed, is **dropped**, not queued. It is journalled as `tick strategy signal not taken: busy`, as in the research. The LSR cooldown follows D-06.
6. **Tick log.** An append-only file `data/ticks/<PAIR>/<date>.csv` (UTM, receive time, bid, ask), written with buffered writes and flushed every second. It is the basis for restart warm-up (7.5), live-versus-research parity checks (T-L1) and audits (D-31).

### 7.3 Exits on ticks

- The same dispatcher drives a `TickExitManager` per open tick-strategy trade, using the researched rules exactly (LSR: −18 stop, +20 → +10 lock, 35 trail, 19:55 UK; Momentum: ratchet_30_10_20, 19:55 UK).
- When a rule fires, it **closes the position at market** through the existing `sender.close` (one REST call, then confirm). This keeps the research's "exit at market after the trigger" rule. No stop amend is needed for the exit itself.
- The **broker stop is a backstop.**
  - It is sent at entry (18 for LSR, the trail's starting level for Momentum).
  - It is moved through `move_stop` **only** on protection (LSR +10 lock) or when the bot-side trail level has improved by ≥ N pips and ≥ T seconds have passed since the last move (D-16; proposed N = 5 and T = 30 s, within the existing retry pacing).
  - This keeps REST use far below the broker's allowance. Allowance errors lead to 60–180 s blocking sleeps and then exit 78 with no restart (ig/client.py:86-98).
- If the tick stream stops (no tick for 60 s), the backstop at the broker protects the trade. No bot-side exit is attempted on a stale price.

### 7.4 Ordering hazards

| Hazard | Guard |
|---|---|
| Momentum reverse within seconds (F-6) | The next entry waits for the previous close's confirmation (the slot is freed only on `closed` or `closed at IG`), as `run_system` admits only after the exit fill |
| Exit and backstop both firing | The close call checks the position at the broker first; a `gone at IG` close is booked once (existing `_gone` path) |
| Tick dispatcher exception | Caught per strategy: the strategy is disabled with an alert, and the engine and other strategies continue. Today any exception sets the whole engine to None (service.py:72-77). The new hook must not inherit that. |
| Candle step blocking the loop | Ticks still queue and are dispatched in order at the next `pump`. Their recognition stays exact; only the order send is late, and the latency is recorded. |

### 7.5 Restart

- **Warm-up.** LSR needs a filled 30-minute window (≥ 24 min of ticks); Momentum needs 60 minutes. After a restart, the strategies first reload today's tick log (7.2.6). If the log has a gap longer than the strategy's window, they do not signal until the window is full of live ticks. They are **never warmed from candles** (no approximation).
- **Open trades.** Today `plan()` recomputes stop and TP from settings on restart (engine.py:179-219). Tick-strategy trades need their own recovery record, like STP's `recovery.stp_plan`: entry fill, peak/trough, protected flag, ratchet state and backstop level. It is journalled on every change (the existing `open_trades.json` pattern in manager.py:482-525).
- **Cooldown and last-signal times** are restored from `decisions.jsonl`, so a restart neither re-fires nor shortens a cooldown.

---

## 8. Market analyser and the five states (requirement 6)

### 8.1 What production classifies

- **The 5-minute analyser** (`analyser/states.py`) has ranging, emerging trend, trend, possible reversal and consolidation. It updates once per finished 5-minute candle.
- **The Market Context regime** (`analyser/regime.py`) has TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, RANGING and UNKNOWN. RANGING with compression is "consolidation". It has hourly and 5-minute stepping.
- **Admission** (Phase 4 A-1 to A-4, RT-3, Phase 6 X-1) depends on the strategy's group:
  - **CONTINUATION:** refused in RANGING, and at a barrier or reversal risk when trading with the journey.
  - **REJECTION:** in RANGING, only at the range edge and inside the band.
  - An unlisted name is a **REJECTION** strategy.
  - With TREND_STRATEGIES_INDEPENDENT on, CONTINUATION strategies are exempt.

### 8.2 Quantification: deferred

- **What was planned.** The planned check (supporting file `_admission.py`) steps production's own 5-minute analyser and Market Context over candles built from the archive ticks. At each researched signal it records:
  - the analyser state and the regime;
  - the regime-admission verdict as REJECTION and as CONTINUATION;
  - the direction rule;
  - the big-news windows (from the historical calendar).
- **Why it stopped.** It takes about 4 minutes a date at production-safe priority (about 3 hours for 50 dates). On your instruction it was stopped after 3 dates; those partial rows are not reported.
- **Conditions for a run on 161.** It is read-only and writes nothing under `/opt/autobot/data`. It should run **after D-00**, because the candles must carry the settled clock. The candle store it reads on 167 (`data/research/tick_store`) was built with the US-date table of `research/ticks.py`, so it would need rebuilding on the settled clock.

**What can be said without it (from the code):**
- **Momentum as a REJECTION strategy (the default for an unlisted name):** in RANGING it is refused unless its entry is at the range edge on the side of a latest edge event (A-2). Momentum enters 30 pips away from the 60-minute extreme, so mid-range entries would be refused.
- **Momentum as CONTINUATION without TREND_STRATEGIES_INDEPENDENT:** refused in every RANGING regime, and at a barrier or reversal risk with the journey (A-1/A-3). With that switch on (live), it is exempt.
- **LSR as REJECTION:** refused in RANGING except at the hourly range edges. LSR fades 4-pip retreats inside a 30-minute ≤ 15-pip compression, which mostly lies inside the hourly range.
- **Direction rule (applies to an unlisted name):** a BUY needs the price above both the daily pivot and the 5-minute 100 EMA, a SELL below both. LSR fades are by construction often against the short-term side.

### 8.3 Proposal per state (no new restrictions assumed)

| State | LSR (fade of a micro-range retreat) | Momentum (30 pips in 60 min, trend-following) |
|---|---|---|
| Trend | Allow (as researched) | Allow (as researched) |
| Emerging trend | Allow | Allow |
| Ranging / RANGING | Allow. The regime's A-2 "edge only" rule would remove the mid-range fades LSR is built on (8.2, from the code). | Allow. A REJECTION grouping, or CONTINUATION without TSI, would refuse its mid-range entries (8.2, from the code). |
| Consolidation | Allow (LSR's own 30-minute ≤ 15-pip compression is its precondition) | Allow |
| Possible reversal | Allow | Allow |

**Recommendation.**
- Register both as **independent of the Market Intelligence programme**, like STP structural: `INDEPENDENT_OF_MARKET_INTELLIGENCE`. Give them an `ALLOWED_IN` row of "any" in every state.
- This keeps the researched behaviour and adds no restriction.
- Whether any existing admission rule should nevertheless apply is **D-17 to D-19**.

---

## 9. Trade management (requirement 7)

| Item | LSR (research) | Momentum (research) | Production default an unlisted name would get | Proposed |
|---|---|---|---|---|
| Initial stop | −18 on the closing price | none; 30 trail from the entry bid | 12 pips (`STOP_LOSS_PIPS`) | Own stops (§6), not the 12 default |
| Profit protection | at +20 the stop goes to +10 (latching) | ratchet 30 → 10 at ≥ +20 (non-latching) | none (break-even only for bounce 5m; lock only slow grind / EMA TP100) | Researched rules in `TickExitManager` |
| Trailing | 35 from the bid peak or trough, every tick | 30 or 10 per the ratchet, every tick | none (`trail()` is None) | Researched rules, bot-side, with a rate-limited broker backstop |
| Broker minimum distance | 4 assumed | n/a | not pre-checked; refusal logged, never widened | Keep |
| Take profit | none | none | **always sent**, 100 default | D-12: no TP (sender change), or a far TP |
| End of day | 19:55 UK, at market | 19:55 UK (window-end) | 20:30 UK forced close, every strategy but breakout | Own 19:55 UK close (D-10); 20:30 stays as the safety net |
| Before big news | not in the research | not in the research | closed 15 min before big news (not in `NEWS_ALLOWED`) | D-18 |
| Level rejection | no | no | closed on a confirmed rejection against it (not in `NO_LEVEL_CLOSE`) | Add both to `NO_LEVEL_CLOSE` (parity), or D-19 |
| Regime premise (REGIME_MANAGEMENT) | no | no | premise set; arrival triggers a **half close the sender refuses** (`HALF_CLOSED` list) and retries every 30 s with no cap (inferred from the code) | Exempt via `INDEPENDENT_OF_MARKET_INTELLIGENCE`. A defect in the existing code for any future unlisted strategy (noted, not fixed). |
| Bounce close-against | no | no | a Bollinger bounce 5m opening closes **every** opposite trade except STP structural | D-21 |

---

## 10. Existing safety rules that would apply automatically (requirement 8)

No rule is removed or added here. The table says what applies by default once the names are registered, and what each would do to the researched behaviour.

| Rule (file) | Applies to a new name | Effect on researched behaviour |
|---|---|---|
| Strategy switch (common.py:483; rules.py:280) | Yes; **KeyError crash if not registered** | Register (§12) |
| `ALLOWED_IN` state table (common.py:82-102) | Yes; KeyError if missing | §8.3 |
| Direction rule (pivot + 5-minute 100 EMA; common.py:507-509) | **Yes**, unless in `NO_DIRECTION_RULE` | Count deferred (8.2); D-17 |
| Regime admission, RT-3, X-1 | Yes, as REJECTION | Count deferred (8.2); D-17 |
| Trading hours NEW_TRADES 06:00–20:30 UK (common.py:299-308) | Yes | No effect: both researched windows are inside |
| Market open (common.py:250-252) | Yes | None (weekdays only) |
| Big news: no opens 15 min before to 30 after; close 15 min before | Yes, unless in `NEWS_ALLOWED` | Count deferred (8.2); D-18 |
| `max_open_trades_per_strategy = 1` (rules.py:140-142) | Yes | **Equals** the research's one-at-a-time rule |
| Most at once 5 (rules.py:145-149) | Counted | Rarely binding; LSR + Momentum add at most 2. D-23 |
| Size £10/pip, funds ≥ £5,000, total risk | Yes | None |
| Rule 9 one view; rule 10 once a day; rule 11 one signal | Not unless the strategy sets those context keys | None |
| Rule 12 opposite position (off live) | Would apply both ways when "all" | Off now; if turned on it would affect the 47 opposite-direction pairs among 130 overlapping LSR/Momentum trades (§3.3 row 3): the later trade of each pair would be refused. D-22 |
| 20:30 UK forced close | Yes | After the strategies' own 19:55 close: safety net only |
| Bounce 5m close-against (engine.py:407-420) | Yes | D-21 |
| Pause file, TRADING master switch | Yes | Wanted |
| Any engine exception stops all trading | Yes | §7.4: the tick hook is isolated per strategy |
| Stale quote (60 s) | Market orders are not gated | Proposed: no tick-strategy signal on a tick older than 5 s by receive time (D-31) |

---

## 11. Alerts, dashboard, records, summaries, switches and restart (requirement 9)

| Area | Today | Needed |
|---|---|---|
| `trades.jsonl` opened/closed | Driven by `idea.strategy`; schema fixed (engine.py:685-752) | Nothing new for names. **Add** for tick strategies: `signal_utm`, `signal_bid`, `signal_ask`, `send_utc`, `fill_slippage_pips`, `exit_rule` (initial / protect / trail / ratchet / end-of-day), `peak_pips` |
| `decisions.jsonl` | Kinds per event | New kinds: `tick strategy signal`, `tick strategy signal not taken` (busy, warm-up, stale, cooldown), `tick strategy exit`, `tick strategy backstop moved` |
| Orders journal | `sending` → `opened` → `closed` | Unchanged; tick-exit closes use the existing close path |
| Telegram | Opened/closed messages carry `t.strategy`; `reasons.one_line` falls back to `"<strategy>: <steps>"` | Works without change. **Proposed:** a short `one_line` entry each, and a rate-limited problem alert when a tick strategy is disabled after an exception, or when the tick stream has been silent for 60 s while a tick-strategy trade is open |
| Dashboard | History, by-strategy tables and the open-trades list are data-driven; "Strategies allowed now" is a hard-coded list (engine.py:927-935, analyser/states.py:92-99) | Add both to the status list. **Proposed:** a small status block per tick strategy: on/off/record-only, warm or warming, last signal, cooldown remaining, open trade with its live stop rule |
| Daily summary | By `strategy` field (book.py:145-152) | Works without change |
| Owner closes | `closed_by_owner` (SYSTEM/WEB) excluded from the bot's results | Works without change. A bot-side exit must not be mistaken for an owner close: it goes through the bot's own close path, so it does not. |
| Switches | `.env` read by config/switches.py; new switches belong in `OPTIONAL`, off if left out; documented in docs/SETTINGS.md (test-enforced) and .env.example | `STRATEGY_LOCAL_SWING_REVERSAL` and `STRATEGY_MOMENTUM`, each `off` / `record` / `on` (D-29). Settings sections `[local_swing_reversal]` and `[momentum]` carry every researched parameter, so nothing is hard-coded. |
| Restart recovery | `orders.jsonl` plus a broker reconcile; `plan()` recomputes TP and stop from settings; `fired` not persisted | §7.5 recovery record; cooldown restored from decisions |

---

## 12. Integration design: every file and component (requirement 10)

**New:**

| File | Purpose |
|---|---|
| `strategies/local_swing_reversal/__init__.py`, `strategy.py` | Incremental LSR recognition (rolling deques; parity with `_port.py`), the v1_fix ambiguity rule, cooldown per D-06, gate per D-07 |
| `strategies/momentum/__init__.py`, `strategy.py` | Incremental tf_momentum (R 30, K 60, 60-s signal cooldown, 06:30–19:55 UK per D-02) |
| `trading/tick_strategies.py` | Dispatcher: per-tick fan-out, pending/busy slots, signal identity, warm-up, per-strategy exception isolation, record-only mode |
| `trade_manager/tick_exits.py` | `TickExitManager`: LSR protect/trail/stop and the Momentum ratchet, per tick; the 19:55 UK close; the backstop move policy (D-16); recovery record |
| `prices/tick_log.py` | Append-only daily tick log, buffered; reader for warm-up |
| `tests/technical/test_lsr_tick.py`, `test_momentum_tick.py`, `test_tick_exits.py`, `test_tick_dispatch.py` | §13 |
| `tests/functional/test_tick_strategies_parity.py`, `test_tick_strategies_isolation.py` | §13 |
| `tests/fixtures/tick_parity/` | The port's reference trades for the 50 days (CSV), plus small tick slices for known-answer cases |

**Changed:**

| File | Change |
|---|---|
| `prices/feed.py` | Call the dispatcher for every validated tick (receive time added); feed the tick log |
| `prices/model.py` | `Tick.received` (local time); optional, default None, so existing callers are unchanged |
| `prices/service.py` | Build the dispatcher when either switch is not `off`; wire it into the engine's `every_second` for queued sends |
| `trading/engine.py` | Take queued tick-strategy ideas in `every_second` → `_place` (existing safety path). Exempt them from the 5-minute `fired` and `tried` keys and from the `peek` path. Status list (927-935). Recovery of tick-strategy trades (179-219) via their recovery record. `_close_against` exemption per D-21. |
| `strategies/common.py` | Names; `SWITCH`; `ALLOWED_IN` ("any" in every state); `INDEPENDENT_OF_MARKET_INTELLIGENCE` (D-17); `NO_DIRECTION_RULE` (D-17); `NEWS_ALLOWED` (D-18); `NO_LEVEL_CLOSE` (D-19); `stop_loss_pips` / `take_profit_pips` branches; `counts_towards_most_at_once` (D-23). `forced_close_at` unchanged (20:30 safety net). |
| `orders/sender.py` | Allow `limitDistance` to be omitted for these two strategies (D-12). Record `fill_slippage_pips`. No other change. |
| `safety/rules.py` | Only what the D-decisions require (e.g. a rule 12 exclusion if D-22 says so). Default: unchanged. |
| `config/switches.py` | `STRATEGY_LOCAL_SWING_REVERSAL`, `STRATEGY_MOMENTUM` in `SWITCHES` and `OPTIONAL` (default `off`) |
| `config/settings.toml`, `config/settings_loader.py` | `[local_swing_reversal]`, `[momentum]`, `[tick_strategies]` (backstop N/T, stale-tick seconds, log folder) |
| `.env.example`, `docs/SETTINGS.md`, `docs/DESIGN.md`, `docs/PRICES_AND_CANDLES.md` | Switches, settings, design text, the tick path |
| `trading/reasons.py` | `one_line` short names |
| `analyser/states.py:92-99` | Display table |
| `tests/conftest.py` | Pretend switches: both `off` |
| `tests/technical/test_regime_admission.py:157-175` | Its partition check: the new names are in `INDEPENDENT_OF_MARKET_INTELLIGENCE` |
| `tests/technical/test_safety.py` (`ALL`) and other tests that enumerate strategies | Extend |

**Not touched:** STP structural and the planner, the analyser's classification logic, the Market Context, every existing strategy module, `strategies/replay.py` (these strategies are not candle strategies and are not added to `StrategyRunner`), and the dashboard's STP views.

---

## 13. Regression and acceptance test plan (requirement 11)

**Parity (P):**
- **T-P1:** Production LSR recognition, fed tick by tick from the archive with research conventions (float32, +5 h, the research's day files), gives the same signal list (index, side, ambiguity flag) as `_port.py` on all 50 days: **723 raw signals, 6 ambiguous**.
- **T-P2:** Production `TickExitManager` plus the busy rule, in a simulated-fill harness (fill = research convention), reproduces **148/148 LSR trades and the 50 Momentum day totals** exactly. Fixture: the port's CSV.
- **T-P3:** Once D-00 settles the clock, the same harness on that clock reproduces the port's run on it, trade for trade. This proves the clock handling.
- **T-P4:** Known-answer slices:
  - LSR: ambiguous tick (recency rule), gate-opening fire, cooldown after a busy-dropped signal, the earliest-touch rule, a 24-minute coverage boundary.
  - Momentum: BUY priority, the 60-s cooldown, the non-latching ratchet at peaks of 25 and 35, immediate reversal after an exit.
  - Exits: −18 stop, +20 → +10 lock, 35 trail; 19:55 UK close; SELL trail measured ask against bid trough.

**Live-path (L):**
- **T-L1:** The fake stream (`tests/technical/fake_stream.py`) delivers a burst of 50 ticks in one `pump`, and the dispatcher sees all 50 in order. A blocked loop (simulated 5-s order confirm) still dispatches every queued tick afterwards.
- **T-L2:** No duplicates:
  - the same signal twice, or a restart between signal and confirm: one order;
  - a busy signal is dropped and journalled;
  - a Momentum reverse waits for the close confirmation.
- **T-L3:** Restart:
  - warm-up from the tick log; no signal before the window is full; never from candles;
  - an open LSR trade restored with protection state, and an open Momentum trade with its peak and ratchet;
  - the cooldown restored.
- **T-L4:** Backstop pacing: no more than one `move_stop` per T seconds per trade; protect-lock move always made; allowance error path does not stop the loop.
- **T-L5:** An exception in either strategy disables only that strategy, with an alert; the engine and every other strategy continue.

**Isolation (I): enabling or disabling either strategy changes nothing else.** Template: `tests/functional/test_stp_structural_live_20261207.py:212-232`.
- **T-I1:** A full engine week on real stored candles, plus a synthetic tick stream built from them, run three ways: both switches off, LSR on, Momentum on. For every **existing** strategy, the orders journal (minus references and deal ids), `decisions.jsonl` and the trade-manager rows are identical.
- **T-I2:** With both off, nothing new is written: no tick log, no new decision kinds, no dispatcher built (as STP structural builds nothing when off).
- **T-I3:** `tests/functional/test_live_entries_real_candles.py` (`peek == step`) and the regime real-candle tests pass unchanged.
- **T-I4:** The full existing suite passes with both switches off. The commit is made from a clean worktree (the shared checkout fails 3 unrelated tests today).
- **T-I5:** Shared-limit interactions, made explicit in tests:
  - "most at once 5" with a tick-strategy trade open (per D-23);
  - the bounce close-against per D-21;
  - rule 12 per D-22.

  These are the only intended cross-strategy effects. Each is asserted, not left implicit.

**Acceptance on the DEMO account (A):**
- **A-1:** Record-only stage (D-29). For each session day, the live signals and would-be trades are compared with an offline run of the port on that day's **logged broker ticks**. The acceptance is **identical signals and trades**. That proves the live tick path, not profitability.
- **A-2:** Then trading on DEMO. Each closed trade is reconciled with the broker's activity and recorded slippage; the exits are those the rules say. Results are judged on live DEMO, not replays.

---

## 14. Decisions for operator approval (requirement 12)

Each is independent. "Researched" means the behaviour that produced the reference results; the default proposal is always parity unless stated.

| # | Decision | Options | Proposal |
|---|---|---|---|
| **D-00** | Settle the tick clock (3.1) | On 161, compare the vendor's **original monthly files** for one EU-summer and one winter month of 2024 and 2025, and for March 2026, with the CSVs on the block volume and the `.npy` cache. Check: (1) the first Sunday label and last Friday label; (2) the label of the 12:30 UTC payroll spike in summer; (3) a byte-for-byte or row-sample comparison of CSV against original. If the originals show 17:00 / 08:30 in summer, the vendor files themselves follow the UK-date rule. If they show 16:00 / 07:30, the conversion happened on 161. Run `_admission.py` (8.2) there afterwards. | **Do this first** |
| **D-01** | Proceed once D-00 is settled? If uniform +5 h is confirmed, the reference results stand as published. If the measured rule is confirmed, they become the conditional figures of 3.3. | (a) implementation with the record-only first stage; (b) first re-run the research on the settled clock and the broker's spread on fresh dates; (c) stop | **After D-00**: your call |
| **D-02** | Clock for the hour rules | (a) as coded: LSR 07–18 **UTC**, Momentum 06:30–19:55 **UK**; (b) if D-00 confirms the measured rule, what the research in effect traded on EU-summer days (LSR 06–17 UTC, deadline 18:55 UK); (c) both on the UK clock | **(a)**: the code as written |
| D-03 | Recognition price | bid only (the broker's SELL price) | **Bid**, as researched |
| D-04 | Entry delay | research: 2 ticks; production: the real order latency, recorded | **Real latency**, recorded |
| D-05 | LSR ambiguity rule | v1_fix recency (as supplied) | **v1_fix** |
| D-06 | LSR cooldown start | (a) every raw signal, including busy-dropped (researched); (b) traded signals only | **(a)** |
| D-07 | LSR at the 07:00 gate opening | (a) fire on the first tick if already eligible (researched: 21 trades); (b) require the retreat after 07:00 | **(a)** |
| D-08 | LSR SELL side (lost on both later samples, and in the conditional runs of 3.3) | (a) keep both sides as researched; (b) any change only after its own study | **(a)**: no restriction added |
| D-09 | LSR `touch_tol_pip` (unused) | drop from settings | **Drop** (no behaviour change) |
| D-10 | End-of-day exit | (a) own close at 19:55 UK for both (researched); (b) leave to production's 20:30 | **(a)**; 20:30 stays as the safety net |
| D-11 | Momentum BUY priority on a dual signal | keep (researched) | **Keep** |
| D-12 | Take profit | (a) none: the sender omits `limitDistance` for these two (researched); (b) a far TP (e.g. 200) as a safety backstop; (c) the 100 default (would have cut 2–4 LSR winners) | **(a)** or (b) |
| D-13 | Momentum ratchet | (a) non-latching as coded; (b) latching | **(a)** |
| D-14 | Momentum reverse after an exit | (a) allow as researched, after the close is confirmed; (b) a pause | **(a)** |
| D-15 | Momentum initial broker stop | (a) the trail's starting level from the entry bid (BUY 31.5 / SELL 30 at a 1.5 spread; exact parity); (b) a symmetric 30 from the fill | **(a)** |
| D-16 | Stop execution | (a) bot-side tick exits at market with a rate-limited broker backstop (move after ≥ 5 pips and ≥ 30 s; lock moves always); (b) the broker's native trailing stops; (c) amend the broker stop on every tick | **(a)**: (b) cannot express the protect/ratchet rules, and (c) breaches the REST allowance |
| **D-17** | Market Intelligence and the direction rule | (a) independent, like STP structural: `INDEPENDENT_OF_MARKET_INTELLIGENCE`, `NO_DIRECTION_RULE`, `ALLOWED_IN` "any" (researched); (b) LSR as REJECTION and Momentum as CONTINUATION with TSI, i.e. exempt from the regime; (c) both default (REJECTION) | **(a)**: 8.2 describes what (b) and (c) would refuse |
| D-18 | Big news | (a) add to `NEWS_ALLOWED` (researched: no news rule); (b) production default: no opens −15/+30, close at −15 | Your call (count deferred, 8.2) |
| D-19 | Close on a level rejection | (a) add to `NO_LEVEL_CLOSE` (researched); (b) default | **(a)** |
| D-20 | REGIME_MANAGEMENT premise | (a) exempt (follows D-17 (a)); (b) apply | **(a)**. Separately: the refused-half-close retry loop for any unlisted name is a latent defect to fix in its own change |
| D-21 | Bounce 5m close-against | (a) exempt, like STP structural; (b) default (closes them) | **(a)** for parity |
| D-22 | Rule 12 (off live) if it is ever turned on | (a) exclude both, like STP; (b) include | Your call |
| D-23 | "Most at once 5" | (a) count them (default); (b) exclude | **(a)** |
| D-24 | Size | £10/pip as every strategy | **Keep** |
| D-25 | Warm-up after a restart | from the tick log, else wait for live ticks; never candles | **As stated** |
| D-26 | Tick logging | daily CSV under `data/ticks/`, kept 90 days | **Approve** (needed for restart and A-1) |
| D-27 | Exception policy | disable only the failing tick strategy, with an alert | **Approve** |
| D-28 | Busy signals | dropped and journalled (researched) | **Approve** |
| **D-29** | Roll-out | (a) `record` mode first: signals and would-be trades journalled, no orders, until A-1 passes on N session days; then `on`; (b) straight to `on` | **(a)** |
| D-30 | Spread gate | none (researched; none in production) | **None**: no new rule |
| D-31 | Stale tick | no signal from a tick received > 5 s after its broker time | **Approve** (a guard, not a strategy rule; it only refuses ticks that are not live) |

**Out of scope, as instructed:** slow grind (experimental), SEF, CB and any other strategy. The SEF and CB filters in part 34 are not part of this design.

---

## Appendix: reproduction

**Parity port:**
```
python3 lsr_momentum_integration_review_20261211_port.py <ticks dir> <dates file> parity <out.csv>
```
- Modes: `parity`, `parity_latch`, `true_vendor`, `ig`, `ig_latch`.
- The ticks are the 50 days plus each previous day, from `data/research/ig161/gbpusd_ticks_2024_2026.tar.gz`.
- The run used a capped systemd unit (`~/research/stp_sg_20261210/capped.sh`: 600 MB, CPU weight 1, watchdog on production's candle log).
- About 6 minutes for all five modes. `true_vendor` and `ig` use the measured rule of §3.1 (`true_shift_h`). The figures in §3.3 are from that rule.

**Admission check (not run in full; for 161 after D-00):** from `/opt/autobot` with its venv:
```
python lsr_momentum_integration_review_20261211_admission.py res_ig.csv out.csv
```
- It reads production's `.env` switches with STP structural forced off (there are no planner files for 2024–26), and the tick-built candle store.
- It redirects the news "unmatched" log to a scratch folder; nothing is written under `/opt/autobot/data`.

**Research worktree used:** `~/worktrees/lsr-mom-review-20261211` (detached at b97a1a0), read-only.
