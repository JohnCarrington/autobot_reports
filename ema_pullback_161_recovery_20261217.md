# EMA Pullback: recovering the server 161 service and comparing it with 167 (17 Dec 2026)

**Status:** read-only archaeology. Nothing in production, `.env`, git or any service was changed. `/opt/autobot/.env` was not read; the switch values below come from `config.switches.read_switches`, and only names and booleans were printed. Production is `/opt/autobot` at `a81e9ce`, PID 17812, started 16 Dec 20:33:24 UTC. `.env` was last modified 16 Dec 20:18:33 UTC, before that start, so the values below are the ones in force.

**The answer in one paragraph.** The final deployed 161 EMA Pullback service is **not on this server**. No code, archive, unit file, `.env`, `setup_history.jsonl` or broker record from `/opt/ema_pullback` exists here. The one primary-quality source is a **read-only audit of the running 161 service, dated 6 Nov 2026**: `/home/autobot/autobot_reports/ema_pullback_audit_for_new_bot_20261106.md`, with redacted copies in `dev/reports-master-roadmap`, `dev/reports-stp-oe` and `worktrees/stp-dashboard-work/reports`. It quotes the live code with file:line references and reproduces the live `.env` with secrets masked. That audit contradicts the October register on one point. By 6 Nov the service **was** executing at the broker: `EXECUTION_ENABLED=true`, `MECHANICAL_ENTRY_MODE=market_on_trigger`, 21 trades filled and closed, and 42 broker rejections. Its own tally for 27 Oct–6 Nov is **−166.8 pips** (2 wins, 19 losses). That tally is **not broker-confirmed**, and at least one row cannot be reconciled with the broker's prices (section 2.3). The "successful" evidence on record is the owner's own statements of 6–7 Nov, centred on one trade on Fri 6 Nov around 08:15 UTC that he closed by hand. No record of that trade's result exists here.

---

## 1. Inventory

### 1.1 Primary evidence about the 161 standalone service (`/opt/ema_pullback` on 161)

| Path | Date | What it is | Final deployed version? |
|---|---|---|---|
| `/home/autobot/autobot_reports/ema_pullback_audit_for_new_bot_20261106.md` (reports commit `9d7a21c`) | 6 Nov 2026, read on 161 | Read-only audit of the **running** service. Covers the tree (:12-34), the module list with line counts (:38-70), the live `.env` verbatim with secrets masked (:697-768), the code defaults (:773-783), the rules with file:line quotes, and the results from `state/setup_history.jsonl` (:854-924). | **Yes, as of 6 Nov 13:29 UTC** (latest event :860). This is the best available description of the deployed service. It is a description, not the code. |
| Same file in `/home/autobot/dev/reports-master-roadmap/`, `/home/autobot/dev/reports-stp-oe/`, `/home/autobot/worktrees/stp-dashboard-work/reports/` | same | Identical copies | — |
| `/home/autobot/.claude/projects/-opt-autobot/91da1fc6-3f99-4f02-85e3-545d59737449.jsonl`, entry 386 (21 Nov 09:03 UTC) | 21 Nov | A three-way comparison (167, the 161 standalone service, the July fix in 161's main bot), written in chat from the 6 Nov audit. It is not in git. It confirms that this server "has no SSH key for 161… never connected to it". | Derived, not primary |
| `/opt/autobot/docs/research/owner_own_words_20261106_20261111.md:425-433, 2250-2340` | 6–7 Nov | The owner's words: "you can look at the ema pullback separate service to get the spec it is very effective" (6 Nov 13:49 UTC, :425). "autobots ema pullback stand alone service took the trade" (7 Nov 13:15, :2274). "I had to close the ema pullback trade… otherwise it would have run all day" (:2286). | The only "success" evidence |
| `/home/autobot/autobot_reports/nms_audit_for_new_bot_20261106.md:70-71, 795-807` | 6 Nov | Shows that the service read 161's NMS cache files (`nms_gate.py`, `watch_state_gate.py`) | Corroborates the dependencies |
| `/home/autobot/autobot_reports/candle_cache_audit_for_new_bot_20261106.md:177-208, 292-294, 628, 659` | 6 Nov | `ema-pullback.service` boot path: 60 days of M5 from `/opt/tradingbot/data/candles/GBPUSD`, no IG history fetch, 6 restarts, no 403 back-off, `/opt/ema_pullback` 295 MB | Corroborates |
| `/home/autobot/autobot_reports/autobot161_dashboard_index_20261108.html:2829-2831, 3090-3095` | 8 Nov | The 161 dashboard maps `ema-pullback.service` to the deal prefix `EMAPB` (one of 5 services) | Corroborates. Holds no trade data |

### 1.2 The other 161 EMA pullback (inside 161's main bot `/opt/tradingbot`, not the standalone service)

| Path | What it shows |
|---|---|
| `autobot_reports/ema_pb_briefing_exec_segments_20260811.md:38-104` | `gbpusd_ema_pullback.py` change points: fan gate `ea509bd` (20 Jul), armed machine retired `8a0f192` (28 Jul), ribbon gate, velocity gate. 108 fires; the pre-retirement fires that have a P&L sum to −187.9 p, and the 8 fires after retirement to −47.2 p. |
| `autobot_reports/best_periods_config_20261007.md:87, 100, 122` | Main-bot EMA_PULLBACK: P1 (25 May–30 Jun) 49 trades −197.4 raw; P2 (14–31 Jul) 10 trades −2.8; 4 Sep–7 Oct 2 trades −4.4 |
| `autobot_reports/overnight_build_2026-10-08.md:181, 236-237` | `GBPUSD_EMA_PULLBACK_ENABLED` changed 1→0 in the main bot (8 Oct) |
| `autobot_reports/phase0_audit_20260911.md:40, 105, 249` | Two main-bot implementations: `ema_pullback.py` (tick-based, dead flag) and `gbpusd_ema_pullback.py` |

None of these is the standalone service. No period of these records is net positive for EMA_PULLBACK.

### 1.3 What 167 has that was derived from 161

- `/opt/autobot/strategies/ema_pullback/strategy.py:1-16` and `config/settings.toml:256-268` take the hourly 8/13/20 slope and gap minimums and the 5-candle ±3-pip entry from the 161 audit.
- `/opt/autobot/docs/research/spec_audit_20261112.md:90, 139-166, 245-247` traces each rule to the 161 audit and to the owner's words.
- `/opt/autobot/data/research/ig161/` (README :1-17) and `data/research/replay_stores/check161` hold **candles and ticks only** (vendor prices for 2024–Feb 2026; memory note `ig161-history-is-vendor-not-ig.md`). They contain no trades.

### 1.4 Searched and NOT found on this server

- No copy of the `ema_pullback` package or any of its modules (`service.py`, `trend.py`, `intrabar.py`, `nms_gate.py`, `exit_state_machine.py`, etc.). A full-disk `find` for these names returned nothing outside 167's own `strategies/ema_pullback`.
- No `ema-pullback.service` unit and no `/opt/ema_pullback/.env` or `.env.example`.
- No `EMA_PULLBACK_REMEDIATION_REGISTER.md` and no `Scalping_strategy_original_transcript.md`. They are known only through quotes in the audit (:76-77, :795-824).
- No `state/setup_history.jsonl`, no `broker_tracker_state.json`, no `logs/ema_pullback.log`, and no `backups/` or `_backups/` trees.
- No IG/broker transaction export with `EMAPB-` deal references. A grep of `/opt/autobot/data`, `research`, `autobot_reports` and `backups` found the string only in the audit and the dashboard HTML. 167's records contain no 161 deals.
- Every tar, tgz, zip and bundle on the disk was listed. None contains `ema_pullback` service files, `setup_history` or `/opt/tradingbot` content; the hits were 167 code copies.
- In git, `/opt/autobot` has no branch or commit that imports or ports the 161 service. The 53 EMA-pullback commits are all 167 work. The 161-related commits are research, news-table, dashboard-style and order-sender ports (e.g. `6803b30`, `d1bef18`, `c7a428c`), not the EMA service.
- **Access.** Two read-only deploy keys were created today at 09:49 UTC: `~/.ssh/github_ro_autobot_161` and `~/.ssh/github_ro_ema_pullback`, with `.pub` files. `git ls-remote git@github.com:JohnCarrington/AutoBot_161.git` and `…/ema_pullback.git` with those keys both return **"Permission denied (publickey)"**. The keys are not yet registered on GitHub. `gh` is not installed. 161 has never been reachable from here (transcript 91da1fc6, entry 386).

---

## 2. The 161 service: effective configuration and trades

### 2.1 Effective configuration (as audited on 6 Nov 2026)

Source: the audit's live `.env` (:697-768) and the code defaults it cites (:773-783). Secrets are masked in the source.

- **Execution:** `EXECUTION_ENABLED=true`, `EMA_PULLBACK_LIVE_APPROVED=true`, `ACCOUNT_MODE=DEMO`, `MECHANICAL_ENTRY_MODE=market_on_trigger`, `INTRABAR_ENABLED=true`, `LIVE_PRICE_FEED_ENABLED=true`, `LIVE_PRICE_POLL_SECONDS=2.0`, `LIVE_PRICE_STALE_SECONDS=15.0`, `STAGE_E_SHADOW_MODE=0` (live broker closes on, :1021-1026).
- **Size:** `TRADE_SIZE=2.0` (£2 a point). `ENTRY_BUFFER_PIPS=3`, `MAX_ENTRY_SLIPPAGE_PIPS=2.0`, `QUOTE_MAX_AGE_SECONDS=3.0`.
- **H1:** EMAs 8/13/20 and 200 completed candles. Defaults: slope ≥0.16 pips/hour for each EMA over 3 bars, gaps ≥0.25 (8–13) and ≥0.20 (13–20), `H1_ENFORCE_QUALIFICATION=true`.
- **M5:** EMAs 8/13/21.
- **Exits:** `EXIT_MODE=method_b`, `BROKER_SL_PIPS=12`, `BROKER_TP_PIPS=100`, `STRUCTURAL_BUFFER_PIPS=3`, `TRAILING_BUFFER_PIPS=3`, `TP1_RISK_MULTIPLE=1.0`, `PARTIAL_CLOSE_FRACTION=0.5`. `STOP_LOSS_PIPS=12` and `TAKE_PROFIT_PIPS=15` are Method A leftovers and unused (:946-951).
- **Gates:** `NMS_GATE_ENABLED=true` (fail closed, snapshot ≤900 s old), `EMAPB_WATCH_STATE_GATE_ENABLED=1` (fail closed, ≤900 s).
- **Setup expiry:** `SETUP_MAX_AGE_SECONDS=1200`.
- **Hours:** `TRADING_HOURS_ENABLED=1` but `TRADING_HOURS_SHADOW_MODE=1`, so the hours were logged only, not enforced (:648-653).
- **Shutdown:** `EMAPB_SHUTDOWN_POLICY=cancel_orders_only`.
- **Inputs:** `CANDLE_ARCHIVE=/opt/tradingbot/data/candles/GBPUSD` and `AUTOBOT_ROOT=/opt/tradingbot`, so the service depends on 161's main bot.

### 2.2 Trade record (from the audit only)

The source is `state/setup_history.jsonl` on 161, as summarised in audit :854-924.

- **Window:** 27 Oct 09:53 UTC to 6 Nov 13:29 UTC, about 8 trading days.
- **Setups:** 522 in total: 373 cancelled, 61 blocked by NMS, 42 rejected by the broker, 21 closed, 16 blocked by the watch-state gate, 7 expired, 2 still armed (:867-878).
- **Closed trades:** 21. Wins 2 (+47.1), losses 19 (−213.9), **net −166.8 pips** (:882-890).
- **Exit reasons:** `broker_closed` 16, `broker_sl` 2, `software_sl` 2, `trailing_stop` 1. TP1 partial closes: 2 (:894-908).
- **First trade:** 29 Oct 14:20:22 UTC BUY at 1.33367, −12.0. **Last trade in the audit:** "6 Nov 08:16:34 UTC SELL fill 1.34171, exit 1.34291, broker_closed, −12.0" (:912-916).
- **Caveats in the audit itself:** the exit tracker was abandoning trades before the 4 Nov fill-bar guard, and the shadow trading hours admitted trades out of hours (:918-924, :953-961).

### 2.3 Reliability of that record

- **Not broker-confirmed.** The figures are the service's own journal. 16 of the 21 trades are `broker_closed`, which means the service lost track of them and IG closed them (:896, :953-961).
- **One row does not reconcile with the broker's prices.** 167's broker candles for 6 Nov (`/opt/autobot/data/candles/GBPUSD/5m/2026-11-06.csv.gz`) show the sell price trading 13417.1 only in the 06:45–07:00 UTC candles. After 06:45 the buy price never reached 13429.1; the 06:40–08:30 buy highs are 13425.0 and below, and 08:15's high is 13411.3. So "fill 1.34171, exit 1.34291 at 08:16:34" cannot be a real 08:16 fill and stop-out.
  - Inference: the −12.0 on `broker_closed` rows looks like it was **assumed** to equal the stop distance, not read from IG. If so, the −166.8 total is unreliable in both directions.
- **The owner's "successful" trade.** On 7 Nov 13:04–13:43 UTC the owner names "0815 ema pullback" as the trade the 161 service took on Friday 6 Nov. He closed it by hand while building 167 ("it was 13401"; `owner_own_words_20261106_20261111.md:2254-2286, 2324, 2328`).
  - 167's candles show a decline from about 13400 at 08:20 to 13341–13360 by 14:00–15:00 UTC (`…/1h/2026-11-06.csv.gz`).
  - Its fill, exit time and result are **not recorded anywhere on this server**. The audit's "2 ARMED, still live" rows are pre-fill states.
- **Conclusion.** No broker-confirmed 161 EMA Pullback trade record exists on this server. It can come only from IG's transaction history for the 161 account (references prefixed `EMAPB-`) or from 161's `state/` and logs.

---

## 3. The current 167 EMA Pullback, `a81e9ce`

### 3.0 Live switch values (EMA-pullback-relevant; names and booleans only)

| Switch | Value |
|---|---|
| ema_pullback (`STRATEGY_EMA_PULLBACK`) | True |
| ema_pullback_trading_hours | False |
| ema_pullback_one_at_a_time | False |
| ema_pullback_tp100_lock | True |
| ema_pullback_trend_only | False |
| ema_pullback_slope_direction | False |
| ema_pullback_recheck_at_open | False |
| ema_pullback_no_r3_s3 | False |
| ema_pullback_entry_pullback_candle | False |
| ema_pullback_no_hourly_gap_min | False |
| emerging_ladder | True |
| emerging_ladder_excludes_ema_pullback | True |
| trend_strategies_independent | True |
| regime_admission / regime_management / regime_exhaustion / market_context | True / True / True / True |
| rsi_stretch / hourly_context / trend_day_rsi_off | False / False / False |
| pullback_entry | False |
| trend_only_mode | not set (branch `trend-only-mode-20261216` `a98c12e`, not deployed) |
| trading | True |

`opposite_position_rule` is set (non-boolean; not printed). The matrix records it as `all` since 14 Dec (`dev/reports-master-roadmap/autobot_functional_configuration_matrix.md:253, 599`).

### 3.1 Independence from the market analyser: **not independent**

- `strategies/common.py:94`: `EMA_PULLBACK: {EMERGING: "trend", TREND: "trend"}`. `allowed()` refuses unless 167's analyser state is emerging trend or trend, in the trade's direction (`common.py:539-571`, state check at :562-571).
- The idea is checked against the state after the last finished candle (`strategies/replay.py:272-277` step, `:213-217` peek, `common.py:672-695` check).
- **What `TREND_STRATEGIES_INDEPENDENT=True` removes:** the regime admission and the premise management (`common.py:129-134, 137-139, 153-154, 169-170`).
- **What it keeps:** the 5-minute state table and the direction rule (`common.py:131-132`).

### 3.2 Directional authority: **three authorities must agree**

1. The strategy's own hourly test (`strategy.py:91-98, 202-211`).
2. The analyser state's direction (`common.py:562-571`).
3. The direction rule: price above the daily pivot **and** above the 5m 100 EMA for a buy (`analyser/direction.py:50-66`). It applies because the EMA pullback is not in `NO_DIRECTION_RULE` (`common.py:87-88, 572-574`).

Rule 12 (opposite an open position) can also refuse it (`safety/rules.py:35-38, 251-264, 292`).

### 3.3 Hourly EMA slope and fan separation

- Hourly 8/13/20 EMAs on the sell (bid) price (`strategy.py:72-77`; `settings.toml:161, 262-268`).
- **Order:** f>m>s, with each EMA above its value one hourly candle before (`strategy.py:91-95`).
- **Slope:** signed 3-candle slope ≥0.16 pips/hour (`strategy.py:99-106`; the sign was restored 6 Dec).
- **Gaps:** ≥0.25 and ≥0.20 pips (`strategy.py:104-108`), unless `EMA_PULLBACK_NO_HOURLY_GAP_MIN` (off).
- **When it is checked:** at the touch only, from the last finished hourly candle (`strategy.py:202`). It is not re-checked at the open unless `EMA_PULLBACK_RECHECK_AT_OPEN` (off; `:172-182`). Hourly history: 600 stored candles (`settings.toml:270`).

### 3.4 M5 EMA structure

- 5m 8 and 21 EMAs on the sell price. `mid_ema_periods = 13` is configured (`settings.toml:254`) but **read by no code**: grep of `strategies`, `trading` and `analyser` finds no use.
- **No M5 fan/order requirement.** This matches the design: "No fanning rule" (`docs/DESIGN.md:155`).
- **Touch:** candle low ≤ the previous finished candle's 8 EMA (`strategy.py:205`).
- **Touch-candle validity:** the close must be on the right side of the 21 EMA (`strategy.py:212-216`).

### 3.5 Intrabar entry and cancellation (and the EMA21 instruction)

- **Live check.** Once a second the price service calls `engine.on_price` (`prices/service.py:155-167`). That calls `_live_entries` (`trading/engine.py:895-906, 988-1021`), which builds the forming candle from those **once-a-second samples** (`engine.py:975-986`) and gives it to a **fork** of the strategies (`strategies/replay.py:178-217`, forks at :198-202).
  - A setup created on an earlier, **finished** touch candle fires when the forming candle's high/low reaches its entry (`strategy.py:166-195`). The engine then sends a market order (`engine.py:1013-1021`).
- **No entry inside the touch candle.**
  - Touches are detected only after the loop over existing setups (`strategy.py:200-240`).
  - The fork that sees a touch in the forming candle is thrown away (`replay.py:199, 206`), so the real setup is created only when the touch candle finishes (`replay.py:239-276`, pullback at :265).
  - The entry is looked for from the next candle (`strategy.py:39-42`).
- **Cancellation:** a **finished** 5m close beyond the 21 EMA (`strategy.py:196-199`; the touch candle's own close at `:212-216`), or 20-minute expiry (`strategy.py:161-165`; `settings.toml:248`).
  - Inside a forming candle, a price beyond the live 21 EMA only drops the setup **in that second's fork** (`strategy.py:196`, run via `replay.py:206`). The real setup survives.
  - Entry is tested **before** the cancel (`strategy.py:166-195` vs `:196`). So if price crosses the 21 EMA intrabar and later reaches the entry in the same candle, the trade still opens.
- **The owner's instruction "cancel immediately upon an adverse EMA21 crossing".**
  - **Where it is recorded:** I found it only in the owner's message of 17 Dec 09:48 UTC (session `1d21ba2e…jsonl`). It is in no report, register or matrix row, no memory note, no earlier owner message since 26 Nov (all transcripts were searched for EMA21/21 EMA), and no commit.
  - **Status:** **NOT implemented** on 167; the code cancels only on a finished close, as above.
  - The 161 service also cancelled only on a **completed** M5 close, "wicks do NOT cancel" (audit :443-462).
  - So the instruction differs from both implementations. Building it is a code change for the owner to authorise.

### 3.6 Setup lifecycle

- **Created** at a finished touch candle, with hourly qualified and the close on the right side of the 21 EMA (`strategy.py:200-240`).
- **Entry** frozen at that point: 5 prior finished candles ±3 pips (`:226-232`; `settings.toml:249-250`).
- **Ends** as expired (`:161-165`), triggered (`:170-195`) or cancelled (`:196-199`).
- **Several setups at once:** "every touch candle starts its own setup" (`strategy.py:35`).
- **No per-strategy limit:** `safety/rules.py:122-124` (`EMA_PULLBACK_ONE_AT_A_TIME` is off). EMA pullback trades are not counted in the most-at-once limit (`common.py:489-492`).
- **Not logged:** setups that never reach their entry are kept only in `notes` and are not written to records (memory `ema-pullback-review-2026-11-21.md`).

### 3.7 Execution timing

- The entry is evaluated once a second on the latest sampled price (`prices/service.py:155-167`), so the forming candle's high/low reflects sampled prices, not every tick.
- The live path waits until the previous finished candle is stored (`replay.py:227-237`). Ideas missed live are sent at the candle close (`engine.py:16-21`).
- The order is a market order through the order sender and safety rules (`engine.py:1013-1017`).
- **No quote-age or slippage budget for the EMA pullback.** ND-07 "slope/news/slippage fixes: Not built" (`autobot_functional_configuration_matrix.md:406`).
- **Hours** (`common.py:282-298`):
  - opens any time the market is open, big news included (`common.py:82`);
  - not after 20:30 UK on Friday;
  - not from 21:55 to 22:15 UK;
  - not from 20:30 until 22:15 UK.

### 3.8 Trade management

- **Stop:** 12 pips at IG (`common.py:495-521`; `STOP_LOSS_PIPS_EMA_PULLBACK`).
- **Take profit:** 30 pips, or 100 on a big-news day or a trend day in its direction (`common.py:462-486`; `settings.toml:247`). The TP100 lock (15→10) is on (`common.py:433-446`).
- **Clock close:** 20:30 UK every day (`common.py:363-385`). `DESIGN.md:276` still says it is held overnight; the code governs.
- **Ladders and trails:**
  - The emerging-trend ladder is off for the EMA pullback (`trade_manager/manager.py:282-283`).
  - No trail (`common.py:388-393`; `manager.py:290-296`).
  - No break-even (`manager.py:311-318`).
  - No partial close (`manager.py:299-308`).
- **Not closed** before big news (`common.py:82`) or on a level rejection (`common.py:84`).

---

## 4. Comparison, area by area

| Area | 161 standalone service (audit, 6 Nov) | 167 `a81e9ce` | Material difference |
|---|---|---|---|
| Independence from the market analyser | Separate process. It reads 161's AutoBot NMS **files** as blocking gates: no SELL in STRONG/EMERGING_UP and no BUY in the DOWN versions; RANGE/NORMAL/UNKNOWN pass; fail closed (audit :240-252). The watch-state gate blocks and cancels in WATCH_AND_WAIT/REVERSAL_CONFIRMED (:254-267, :470-481). | Inside the engine. It **requires** analyser state emerging/trend in its direction (`common.py:94, 562-571`). | 161 only **vetoed** against-direction states. 167 **requires** a positive trend state. Neither is analyser-free. |
| Directional authority | H1 alone gives the direction (:185-207); H4 is information only (:269-283); no pivot or 100 EMA rule | H1 + analyser state + pivot/100 EMA direction rule + rule 12 | 167 adds two authorities that 161 did not have |
| Hourly slope and fan separation | Order, 1-bar same-sign slope, 3-bar slope ≥0.16 with the right sign, gaps 0.25/0.20 (:188-238); checked at arming only; H1 change never cancels (:464-468) | Same order, same 1-bar rule, signed 3-bar slope, same minimums (`strategy.py:91-108`); checked at the touch | **Equivalent** since the sign was restored on 6 Dec |
| M5 EMA structure | 8/13/21; no fan required (register "unresolved", :800, :999-1005); touch low ≤ EMA8 and close ≥ EMA21 (:333-345) | 8/21 used, 13 unused; no fan; same touch and close test | Equivalent |
| Intrabar entry and cancellation | Touch on the **live tick** vs the **live** EMA8, polled every 2 s; arms immediately, at most once per forming bar (:307-326). Entry frozen at arming; market order on the first tick at or past it, **which can be inside the touch candle** (:347-410). Refused if the quote is >3 s old or slippage >2 pips (:381-394). Cancel on a completed close beyond EMA21 only, or the watch state (:440-481). | Touch only on a **finished** candle; entry from the next candle (`strategy.py:200-240, 39-42`); sampled once a second (`service.py:155-167`); no quote-age or slippage check; cancel on a finished close beyond the 21 EMA only | 167 is **up to one candle later** to arm and cannot enter in the touch candle; it has no stale/slippage guard. **Neither** cancels on an intrabar EMA21 crossing (the 17 Dec instruction is unimplemented). |
| Setup lifecycle | **One** active setup or trade at a time (:294-297, :666-674). States WATCHING → ARMED → SUBMITTING/UNCERTAIN/ESCALATED → IN_TRADE, plus CANCELLED, EXPIRED, REJECTED, SKIPPED. Expiry 1200 s from the touch, with SUBMITTING/UNCERTAIN/ESCALATED exempt (:483-511). Every setup is logged to `setup_history.jsonl`. | Many parallel setups; no per-strategy limit; 20-minute expiry from the touch-candle start (`strategy.py:161`); unreached setups not recorded | Concurrency and auditability differ |
| Execution timing | Live tick poll every 2 s; MARKET on trigger; broker confirm, then a reconciler for uncertain orders (:499-511) | Sampled price once a second; market order via the order sender; IG-records reconciliation (`5902147`) | Comparable cadence. 167 lacks 161's quote-age and slippage refusal. |
| Trade management | **Method B:** broker SL 12 and TP 100; software structural stop at the touch-candle extreme ±3; 50% closed at 1R; break-even, then a 3-candle trail ±3 (:525-602); fill-bar guard (:604-615); no clock close; positions left open on shutdown (:1013-1019); hours logged only; no news rule; £2 a point | SL 12, TP 30/100, TP100 lock, 20:30 daily close; no partial, break-even, trail or structural stop; £10 a pip (stake not to be changed) | **Largest difference.** 161's results were produced by Method B exits; 167 has none of them. |

### 4.1 Can the complete 161 service be ported to 167 instead of reconstructed?

**Not from this server.** The code, `.env`, state and logs are absent (section 1.4).

Even with the repository, a straight port is not a drop-in. The service depends on 161-only inputs:

- `/opt/tradingbot/data/candles/GBPUSD/*.csv` (audit :99-106);
- 161's NMS `session_trend_GBPUSD.json` and `nms_watch_state_GBPUSD.json` (:158-179), which fail closed when absent (:251-252, :766-768). 167 has no NMS.
- its own IG client, `.env` and execution-owner/systemd guards (:54-58, :749-752);
- a size of £2 a point (:684-689), against the approved £10 per point.

So a port needs, at minimum, an adapter for the candle source, a decision on what replaces the NMS and watch-state gates, and the size kept at 167's approved stake. Those are owner decisions, and no rule was added here.

**Recommended route** (proposal only; nothing done):

1. Register the two deploy keys created today (`~/.ssh/github_ro_autobot_161.pub`, `~/.ssh/github_ro_ema_pullback.pub`) as read-only deploy keys on the private repos, then re-run `git ls-remote`.
2. Identify the commit matching the 6 Nov deployed tree, using the audit's module line counts as a fingerprint (`service.py` 3438, `trend.py` 622, `intrabar.py` 265, `exit_management.py` 249, `exit_state_machine.py` 252, `config.py` 443; audit :38-70).
3. Get 161's `state/setup_history.jsonl`, `logs/ema_pullback.log` and the IG transaction history (`EMAPB-` references) for 27 Oct–6 Nov and later. This is the only way to establish the actual, broker-confirmed record, including the 6 Nov 08:15 trade.
4. Only then diff the code module by module against `strategies/ema_pullback/strategy.py` and decide port versus targeted alignment.

---

## 5. What only the private repositories or server 161 can supply

- **The exact deployed code:** the `ema_pullback` package at the 6 Nov deployment, and any later commits. That includes `service.py` (`_open_setup_intrabar`, `_check_cancellations`, `_check_setup_expiry`, the slippage and age gates), `intrabar.py`, `trend.py`, `exit_management.py`, `exit_state_machine.py`, `entry_bar_guard.py`, `nms_gate.py`, `watch_state_gate.py` and `broker_submit.py`.
- **Deployment artefacts:** `/opt/ema_pullback/.env` (secrets masked), `.env.example`, `systemd/ema-pullback.service`, `TRADING_HOURS_DEPLOYMENT.md`, `backups/` and `_backups/` with `BACKUP_NOTES.md`, and the deployment history (git log, tags).
- **The October remediation register** `docs/EMA_PULLBACK_REMEDIATION_REGISTER.md` and the original transcript. They would show when "intrabar live execution blocked" (audit :814-817) was lifted. The audit shows it had been lifted by 6 Nov.
- **The actual trade records:**
  - `state/setup_history.jsonl`, `state/broker_tracker_state.json` and `logs/ema_pullback.log`, for every setup and fill after 27 Oct, including after 6 Nov 13:29 if the service kept running;
  - IG's own transaction history for the 161 account, for broker-confirmed fills, closes and the owner's manual close of the 6 Nov trade.
- **161 main-bot context** the service depended on: the NMS `session_trend` and `nms_watch_state` writers and their states over the period.
