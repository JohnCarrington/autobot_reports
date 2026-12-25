# AutoBot functional and configuration matrix

**Maintained file.** This is the single reference for what AutoBot is approved to do, what is built, what is deployed,
what is switched on and what actually operates in production. It does not replace the decision records. It points to
them. Where this file and a decision record disagree, the decision record wins, and this file must be corrected.

- **Companion files:** the decision register `market_intelligence_decision_register.md` (decisions from 8 Dec 2026),
  the switch reference `docs/SETTINGS.md` and `config/switches.py` in the AutoBot repository, and the deployment
  requests and designs named in each row.
- **Last reconciled:** Saturday 19 December 2026, about 11:25 UTC (after-deployment checks of DEP-AC by Claude): **`e6e8fad` running** (PID 145700 from 11:10:45 UTC, owner restart) = `efc7754` + admission corrections A–C, the 4 A–C switches on. Previous: Friday 18 December 2026, about 17:15 UTC (production version only; read-only check by Claude): **`efc7754` running** (PID 88452 from 06:15:51 UTC, owner restart): STP projection `411f1b7` (deployed 17 Dec 14:20:15, PID 60745) + EMA Pullback EMA21 cancel and intrabar. Earlier: Wednesday 16 December 2026, about 20:50 UTC: **Stage 1 `a81e9ce` deployed and enabled** (PID 17812 from 20:33:25), new DEMO entries resumed 20:42:18 UTC. Earlier: Tuesday 15 December 2026, about 17:25 UTC (pause switch engaged 17:14:06 UTC). Earlier the same day: mast
  (`5b5019e`; record `deployment_record_momentum_news_20261215.md`). RST-01, DEP-STPZ, ACT-ST, RST-02 and D-MI-1 preserved.
- **Reconciled by:** Claude (read-only). No code, setting or service was changed to produce this file.

## 0. Mandatory use (governance)

These rules come from the owner's instruction of 14 December 2026 (register entry GOV-01).

1. **Before you start.** Every AutoBot session reads this file and follows its references before any substantive
   analysis, recommendation or change of functionality. Read section 5 (discrepancies) first.
2. **Keep it current.** Update this file in the same piece of work as any of these:
   - an approved functional change;
   - a configuration change;
   - a deployment;
   - a rollback or restoration.

   Change the affected rows, the production snapshot (section 2) and "Last reconciled".
3. **Before a deployment.** Compare the proposed `.env` and commit with section 3, row by row. List every row where an
   approved control would be off after the deployment, and every switch the deployment changes. Put that list in the
   deployment request. A restoration or rollback must never switch an approved control off without the list naming it
   (this is forensic-audit item O-4).
4. **After a deployment.** Check the running process and the loaded configuration (PID, start time, HEAD, `.env`,
   start-up log). Then update the E (enabled) and O (operational) columns and section 2.
5. **Do not reopen decisions.** An approved decision is not reopened without new evidence and the owner's explicit
   approval.
6. **A rollback is not a withdrawal.** A rollback or configuration restoration does not withdraw an approved decision
   (owner, 3 Dec 2026). Such a control is recorded as "approved, not enabled", with its cause. It is marked superseded
   only when a later approved decision actually covers it.
7. **Neutral terminology.** Say "the broker", "external analyst" and "reference forecast". Do not name vendors.

### Status columns (not interchangeable)

| Code | Meaning | Evidence used |
|---|---|---|
| **A** | **Approved**: the owner approved the behaviour | the decision record named in the row |
| **I** | **Implemented**: the code exists in the production commit (`6fb56da` since 14 Dec 20:36:49 UTC; `f8760c0` before) | the code reference |
| **D** | **Deployed**: that code is what the running process loaded | section 2 |
| **E** | **Enabled**: the loaded configuration switches it on | `.env` value, or the default in `config/switches.py` `OPTIONAL` when the line is absent |
| **O** | **Operational**: there is live evidence that it acted between 8 and 14 Dec 2026 | `data/records/GBPUSD/decisions.jsonl`, `data/trade_manager/GBPUSD/decisions.jsonl`, the start-up log, `data/trading/GBPUSD/status.json` |

Values:
- **Y**: yes.
- **N**: no.
- **–**: not applicable.
- **?**: not shown either way by the evidence read (outside the O column).
- **UNVERIFIED** (O column only): enabled, but the records 8–14 Dec show no live action. Owner's rule (review of
  `ae7e7ef`, 14 Dec): such a capability is never marked Y or (Y).

## 1. Sources read for this reconciliation

- **Production:**
  - `config/switches.py` (`SWITCHES`, `OPTIONAL`);
  - `config/settings.toml`;
  - `strategies/common.py`, `strategies/entry_filters.py`, `safety/rules.py`, `trade_manager/manager.py`,
    `trading/engine.py`, `analyser/regime.py`;
  - `.env`, switch keys only (secrets not read out), and its dated backups;
  - `logs/prices.log`, start-up 14 Dec 08:39–08:41 UTC;
  - live decision records, 8 Dec 22:02 to 14 Dec 19:30 UTC.
- **Decision records (reports repository):**
  - `market_intelligence_decision_register.md`;
  - Phase 1–6 designs and implementations (8 Dec);
  - `range_trading_corrections_design_20261208.md`;
  - `trend_strategies_exemption_proposal_20261209.md`;
  - `stp_strategy_design_20261207.md`;
  - `stp_structural_exit_corrections_design_20261209.md`;
  - `slow_trend_recognition_design_20261209.md`;
  - `m5_state_machine_simplification_assessment_20261209.md`;
  - the deployment requests and verifications of 8–9 Dec;
  - `lsr_momentum_integration_review_20261211.md` and `lsr_momentum_readiness_20261213.md`;
  - `forensic_audit_trend_exhaustion_opposite_positions_20261214.md`;
  - `stp_executor_defect_register_20261214.md`;
  - `stp_zone_entry_implementation_20261214.md`;
  - the replay, STP verification and baseline reports of 11–14 Dec.
- **Decision records (AutoBot host):**
  - `~/research/step3_vs_prod_20261204/restoration_plan.md` and `cfg/R`, `cfg/R2` (the 6 Dec restoration);
  - `~/research/opposite_position_20261203/REPORT.md` and `DEPLOYMENT_PLAN_OPTION_A.md`;
  - the AutoBot repo's `docs/research/*` (entry filters, emerging ladder, analyser control, pullback entry, 18–21 Nov).
- **Session records:** the session notes kept for AutoBot sessions since 6 Nov 2026, used for dates and approvals only.
  Each fact taken from them is tied to a document above wherever one exists.

## 2. Production snapshot (verified 14 Dec 2026)

| Item | Value | Evidence |
|---|---|---|
| Running price/trading process | `autobot-prices`, PID **145700**, started Sat 19 Dec **11:10:45 UTC** (owner's restart for DEP-AC, admission corrections A–C); Trading ON 11:14:54, 0 open trades taken over. Earlier: `autobot-prices`, PID **88452**, started Fri 18 Dec **06:15:51 UTC** (owner's restart for the EMA Pullback integration). Earlier: PID 60745 17 Dec 14:20:15–18 Dec 06:15:51 (STP projection, `411f1b7`); PID 17812 16 Dec 20:33:25–17 Dec 14:20 (Stage 1, `a81e9ce`) | `ps -o lstart`, 18 Dec 17:10 UTC |
| Running code | **`e6e8fad`** (admission corrections A–C on `efc7754`), checked out detached 18 Dec 23:55:28 UTC; `git rev-parse HEAD` = `e6e8fad` (19 Dec 11:01), no uncommitted tracked changes. Earlier: **`efc7754`** (EMA21 cancel `d4cdc8f` + intrabar `09686bf` integrated on the STP projection build `411f1b7`), checked out detached 17 Dec 21:48 UTC; `git rev-parse HEAD` in `/opt/autobot` = `efc7754` (18 Dec 17:10), no uncommitted tracked changes. Trades opened before 06:15:51 on 18 Dec ran on `411f1b7` | `git rev-parse`, `git status` |
| Loaded configuration | `/opt/autobot/.env` last written 18 Dec 23:55:28 UTC (before the 11:10:45 start, so it is what PID 145700 read): 4 lines added, `BREAKOUT_AT_BARRIER_REFUSAL`, `SLOW_GRIND_RANGING_REFUSAL`, `REJECTION_ARRIVED_REFUSAL`, `LEVEL_REVERSAL_CHASE_LIMIT_KEPT`, all `on`; against the backup the switch reader finds only those 4 differ, the other 87 unchanged. Earlier: `/opt/autobot/.env` last written 17 Dec 21:48:30 UTC (before the process start, so it is what PID 88452 read). Since Stage 1 it gained 8 lines, all `on`: 17 Dec ~14:10 `STP_PROJECTED_INTERMEDIATE`, `STP_TDST_STOP`, `STP_DEMARK_EVIDENCE`, `STP_DEMARK_RISK_EXIT`, `STP_PROJECTION_ZONES`, `STP_PROJECTED_DESTINATIONS` (backup `~/backups-env-pre-stp-projection-20261217.env`); 17 Dec 21:48 `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS`, `EMA_PULLBACK_INTRABAR` (backup `~/backups-env-pre-ema-pullback-intrabar-20261217.env`). Verified by `diff` against both backups: no other line changed. `config/settings.toml` also written 17 Dec 21:48:30 (intrabar settings) | `stat`, `diff` |
| Account | Broker DEMO: login to the same DEMO account (****G4CJ) at 18 Dec 06:18:53 UTC; "Trading ON: 3 open trade(s) taken over" 06:20:12 | `logs/prices.log` |
| Start-up confirmations | 08:54:38 store check 0 problems; 08:54:40 states replayed (consolidation since 08:25); 08:56:03 Market Context; 08:56:04 DEMO login; 08:56:15 tick strategies warmed up, "Trading ON: 0 open trade(s) taken over" (both earlier trades closed before the restart: Momentum trail 08:23:14 −26.3, LSR broker stop 08:25:35 −18.0), stream connected; 0 ERROR/Traceback lines | `logs/prices.log` 08:54:37–08:56:27 |
| Undo point | EMA integration: `git checkout --detach pre-deploy-ema-pullback-intrabar-20261217` (= `411f1b7`) and restore `~/backups-env-pre-ema-pullback-intrabar-20261217.env`. STP projection: tag `pre-deploy-stp-projection-20261217` (= `a81e9ce`), backup `~/backups-env-pre-stp-projection-20261217.env`. Then the owner's restart. Tags verified 18 Dec | `git tag` |
| Dashboard process | `autobot-dashboard`, PID 960, started Wed 16 Dec 18:13:50 UTC (droplet reboot), so it runs the code checked out then (`5b5019e`). Later builds changed the STP tab only on unmerged branches; whether the running dashboard shows every current switch is UNVERIFIED (not opened in a browser). See DX-09 | `ps` |
| Master switch | `TRADING=on`. **Pause switch OFF since 16 Dec 20:42:18 UTC** (owner, 16 Dec: "Resume new DEMO entries immediately following successful deployment and operational health checks"); the pause file is kept as `data/control/pause_new_trades.lifted-20261216T204216Z`. It had been on since 15 Dec 17:14:06 | decision record `pause switch` 20:42:18 |
| Process re-checked | Checks 1–4 on PID 2175679; RST-01 PID 2214063; DEP-STPZ PID 2214924; ACT-ST PID 2215892; RST-02 PID 2216900; D-MI-1 PID 2228241; MN-1 PID 2229529, user `autobot` | `ps` |
| How settings reach the process | The app reads `.env` and `config/settings.toml` itself at start-up. The process environment holds none of the 80 `.env` keys | section 2.1 |

### 2.1 Running settings vs `.env` (check 1, 14 Dec 2026 ~20:00 UTC)

**Process:** `autobot-prices`, PID 2175679 (unchanged since the review), user `autobot`.

**How the application gets its settings: it reads `.env` itself after start-up. The environment does not pass
them in.**
- The unit file sets only `Environment=PYTHONUNBUFFERED=1` (`deploy/autobot-prices.service:19`, the same as the
  installed `/etc/systemd/system/autobot-prices.service:19`). It has no `EnvironmentFile=` line.
- `prices/service.py:74`: `settings = settings or load_or_exit()`.
- `config/settings_loader.py:966-971`: `load_or_exit()` → `load_settings(path, switches_from=env_path())`. That
  reads `config/settings.toml`, plus the switches in `.env` through `config/switches.py` `read_switches`
  (`parse(Path(path).read_text())`).
- `config/env_file.py:15-21`: `ENV_PATH` is `/opt/autobot/.env`, overridden only by the environment variable
  `AUTOBOT_ENV_FILE`. The settings file path is overridden only by `AUTOBOT_SETTINGS`
  (`config/settings_loader.py:26, 909`). **Neither variable is in the process environment**, so the defaults
  `/opt/autobot/.env` and `/opt/autobot/config/settings.toml` are the files read.
- Credentials are read from the same `.env` by the app's own readers:
  - `ig/secrets.py` `load_credentials` (broker login);
  - `alerts/telegram.py` `load_telegram` and `news/finnhub.py` `load_key` (these re-read `.env` each time they are
    called);
  - `dashboard/auth.py` (dashboard process).

**`/proc/2175679/environ` holds 12 variables:** `HOME`, `INVOCATION_ID`, `JOURNAL_STREAM`, `LANG`, `LOGNAME`,
`MEMORY_PRESSURE_WATCH`, `MEMORY_PRESSURE_WRITE`, `PATH`, `PYTHONUNBUFFERED`, `SHELL`, `SYSTEMD_EXEC_PID`, `USER`.
**None of the 80 `.env` keys is among them.** So no setting can be compared through the environment. SAME/DIFFERENT
from `/proc` is not applicable to any switch or credential.

**/proc cannot show the settings the app loaded itself.** They are held in the process's memory. The best evidence
without a restart:

| Evidence | What it shows | Result |
|---|---|---|
| `.env` last written 13 Dec 22:42:12 UTC; `config/settings.toml` 13 Dec 22:42:08; process started 14 Dec 08:39:44 | Both files are older than the process, and `load_or_exit()` reads them once at start-up | Loaded switches = current file, unless the file was changed and restored with its old timestamp (no evidence of that) |
| `data/trading/GBPUSD/status.json`, written by the running process (19:48:27 UTC) | `trading_on` and `switched_on` for 10 strategies | All **SAME** as `.env`: `TRADING` on; EMA pullback, breakout, level reversal, STP structural, LSR, Momentum on; Bollinger bounce, Asian range breakout, session sweep, New York open reversal off |
| Start-up log 14 Dec 08:40:45–08:40:50 | "Tick strategies on: LSR, Momentum"; "Trading ON"; Market Context built | **SAME**: `STRATEGY_LSR`, `STRATEGY_MOMENTUM`, `TRADING`, `MARKET_CONTEXT` on |
| Start-up log 08:40:46 | Broker login on a DEMO account | Consistent with `IG_ACC_TYPE`; credential values not compared |
| Live decision records (section 3, O column) | Behaviour consistent with the switch values (no regime refusal of continuation ideas after 9 Dec = TSI on; refusals "its switch … is off") | Consistent; indirect |

**Limits.** No log line or file lists the whole loaded switch set. For the other switches (about 50), the evidence is
only the file timestamps plus behaviour. Behaviour cannot tell "off" from "on but never triggered". An exact proof
needs a settings dump from the process itself at its next restart. Running `python -m config` now would only read the
file again, not the running process, so it was not run.

**Credentials (name only; none is in the process environment, so no /proc comparison is possible):**

| Name | Value | In process environment | SAME / DIFFERENT vs `.env` |
|---|---|---|---|
| `IG_USERNAME` | [REDACTED] | no | n/a (read from `.env` by the app) |
| `IG_PASSWORD` | [REDACTED] | no | n/a |
| `IG_API_KEY` | [REDACTED] | no | n/a |
| `IG_ACCOUNT_ID` | [REDACTED] | no | n/a |
| `IG_ACC_TYPE` | [REDACTED] | no | n/a (log: DEMO login) |
| `TELEGRAM_BOT_TOKEN` | [REDACTED] | no | n/a |
| `TELEGRAM_CHAT_ID` | [REDACTED] | no | n/a |
| `FINNHUB_API_KEY` | [REDACTED] | no | n/a |
| `DASHBOARD_PASSWORD` | [REDACTED] | no | n/a (dashboard process) |
| `DASHBOARD_SECRET_KEY` | [REDACTED] | no | n/a (dashboard process) |

### 2.2 Trade records (check 2)

**Files:**
- `data/records/GBPUSD/trades.jsonl` (the live record: 261 "opened", 258 "closed", 1 "close corrected" events);
- its five `trades.jsonl.before-*-correction` backups (superseded copies; not checked separately);
- the open-trade state `data/trade_manager/GBPUSD/open_trades.json`;
- test data `data/records_test_junk_20261108/` (8 Nov, not trading records: 4 + 10 opened, 3 closed, no field
  missing).

**Each record is an event.** An "opened" event has neither field, by design. Both fields are on the "closed" event:
- (a) `best_pips`: the best open profit reached, in pips;
- (b) `close_reason` (plus `how_closed` and `closed_by`).

For a trade still open, the best profit so far is in `open_trades.json` (`best`) and `status.json` (`best_pips`).
That file is not a closed-trade record.

**Result:** 258 closed events.
- **`close_reason`** is present on all 258.
- **`best_pips`** is present on 252 and **missing (null) on 6**. All 6 are trades the owner closed by hand at the
  broker (channel SYSTEM, `closed_by: owner`), on 9–10 Nov:
  - `AB261109075520-1dd927f0` (breakout);
  - `AB261109082504-e31f720e` (level reversal);
  - `AB261109093903-e6ab2e00` (slow grind);
  - `AB261110151924-2a9a014b` (slow grind);
  - `AB261110162619-81b74285` (level reversal);
  - `AB261110170429-2eb5d332` (Bollinger bounce).
- **No strategy** has the field missing on a bot close.
- 3 trades were still open at the check: `AB261214171208-7681e322` (breakout), `AB261214173302-824ac7df` (LSR) and
  `AB261214193802-2be02d6b`. They have no closed event yet.
- No field was added.

**Example (closed LSR trade, 14 Dec; the broker's deal id redacted):**

```json
{"event": "closed", "paper": false, "reference": "AB261214150612-78198997", "deal_id": "[REDACTED]", "pair": "GBPUSD",
 "strategy": "LSR", "direction": "buy", "size_gbp_per_pip": 10, "market_state": "emerging trend down",
 "opened_utc": "2026-12-14T15:06:12Z", "entry_price": "12870.8", "open_price": "12870.8", "stop_pips": "18",
 "stop_price": "12852.8", "take_profit_pips": null, "take_profit_price": null, "take_profit_kind": "none",
 "reason": "LSR: LSR buy on the tick at 15:06:12 UTC (bid 12869.3, offer 12870.8): 30-minute window high 12875.4 low 12860.9 (14.5 pips); 8.4 pips up from the low",
 "level": "", "tick": {"signal_utc": "2026-12-14T15:06:12.214Z", "bid": "12869.3", "offer": "12870.8", "why": "30-minute window high 12875.4 low 12860.9 (14.5 pips); 8.4 pips up from the low", "ambiguous": false},
 "premise": "no premise (its existing exits only)", "closed_utc": "2026-12-14T17:02:17Z", "close_price": "12853.0",
 "how_closed": "close", "close_reason": "LSR initial stop (18 pips) (IG's level)", "pips": "-17.8", "gbp": "-178.00",
 "result": "loss", "minutes_open": 116, "best_pips": "1.5", "levels_lined_up": "", "half_close": null, "rest": null,
 "closed_by": "bot", "stop_moves": [], "price_source": "IG's confirmation"}
```

## 3. Functional and configuration matrix

The "Approved / amended" column names the decision and its record. "Prod" is the loaded value. A missing `.env` line
shows the default as "(default off)".

### 3.1 Strategies

All candle strategies share these controls unless a row says otherwise:
- entry through `strategies/common.check` (switch, analyser state table, direction rule);
- the entry filters;
- the safety rules (`safety/rules.decide`);
- the trade manager.

The tick strategies bypass the state table, direction rule, regime, STP and entry filters. They still keep the
safety rules (`trading/engine.py _tick_trade`).

| Ref | Strategy | Switch (values) | Approved / amended | Code | A | I | D | E | O | Effective behaviour and exemptions | Discrepancy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ST-01 | Slow grind | `STRATEGY_SLOW_GRIND` (on/off) | 8 Nov (trend only, own hours, lock 15/10, TP 20/100); P-TREND-IND 9 Dec | `strategies/slow_grind` | Y | Y | Y | Y (on) | Y (18 ideas allowed, 10 trades since 8 Dec) | State table: trend only. Own hours instead of NEW_TRADES_FROM/UNTIL: any open hour except 20:30–24:00 UK, the rollover 21:55–22:15 and the first 15 min of the week. Big news allowed. Exempt from regime admission and Phase 5/6 management (TSI on) | – |
| ST-02 | EMA pullback | `STRATEGY_EMA_PULLBACK` | 7 Nov; hours 13 Nov; 20:30 daily close mandatory (6 Dec restoration); TP100 lock 6 Dec; P-TREND-IND | `strategies/ema_pullback` | Y | Y | Y | Y (on) | Y (26 trades) | Own hours (any open hour except Fri after 20:30, rollover, 20:30–22:15). Big news allowed. Direction rule applies (the only strategy it applies to). Not counted in "most at once". No per-strategy limit while ONE_AT_A_TIME is off. No trail or break-even in production. **Corrected 15 Dec:** the emerging-trend ladder (MG-07) DOES apply to an EMA pullback opened in "emerging trend" (the earlier "no ladder" was wrong); TP100 lock (15/10) applies at TP 100. PR-2 (approved 15 Dec) removes it from the ladder: switch `EMERGING_LADDER_EXCLUDES_EMA_PULLBACK`, built, not merged/deployed/activated (ND-13) | DX-03 (approved EMA rules off) |
| ST-03 | Breakout | `STRATEGY_BREAKOUT` | 7–8 Nov; stop 12 (restoration plan row 3, 6 Dec); P-TREND-IND | `strategies/breakout` | Y | Y | Y | Y (on) | Y (11 trades) | Trading hours, big news allowed. Closed Fri 20:30 only (held overnight). Stop 12, TP 50. Pullback entry off (ENT-05). Exempt from regime (TSI) | – |
| ST-04 | Range trade | `STRATEGY_RANGE_TRADE` | 8 Nov; Phase 4 (rejection group), RT-1..RT-3 8 Dec | `strategies/range_trade` | Y | Y | Y | Y (on) | Y (10 trades; 27 regime refusals) | State table: ranging. Fully under Phases 4–6 and RT-1..3. Closed in full at the opposite band. Closed on a level rejection | – |
| ST-05 | Level reversal | `STRATEGY_LEVEL_REVERSAL` | 8 Nov; rule 9 (9 Nov); Phase 4 rejection group 8 Dec | `strategies/level_reversal` | Y | Y | Y | Y (on) | Y (10 trades) | All states except consolidation. Rule 9 one view. Fully under Phases 4–6 and RT. Stop 6 beyond the furthest point, TP 20. No lock, trail or break-even except Phase 5/6 | – (DX-01, DX-02 resolved 14 Dec, RST-01) |
| ST-06 | Bollinger bounce (hourly pierce) | `STRATEGY_BOLLINGER_BOUNCE` | 15 Nov | `strategies/bollinger_bounce` | Y | Y | Y | N (off) | N | Off since the 6 Dec restoration (configuration R; R2 had it on; the owner chose R) | Approved, not enabled (owner's R choice) |
| ST-07 | Bollinger bounce 5m | `STRATEGY_BOLLINGER_BOUNCE_5M` | 19 Nov (kept, renamed); half-close fix 7 Dec | `strategies/bollinger_bounce_5m` | Y | Y | Y | N (off) | N (since 14 Dec 08:39) | Switched off by the owner's LSR/Momentum deployment (13 Dec; readiness report `3a74650`, addendum `0559a0b`) | – (owner decision) |
| ST-08 | Asian range breakout | `STRATEGY_ASIAN_RANGE_BREAKOUT` | 16 Nov | `strategies/asian_range_breakout` | Y | Y | Y | N | N | Off since R (6 Dec) | Approved, not enabled (R) |
| ST-09 | Session sweep | `STRATEGY_SESSION_SWEEP` | 16 Nov | `strategies/session_sweep` | Y | Y | Y | N | N | Off since R (6 Dec) | Approved, not enabled (R) |
| ST-10 | New York open reversal | `STRATEGY_NEW_YORK_OPEN_REVERSAL` | 16 Nov | `strategies/new_york_open_reversal` | Y | Y | Y | N | N | Off since R (6 Dec; R2 had it on) | Approved, not enabled (R) |
| ST-11 | STP structural | `STRATEGY_STP_STRUCTURAL` (needs `STP_OPPORTUNITIES`) | 7 Dec, design rev 3 + D-13(a) (`stp_strategy_design_20261207.md`); P-STP-IND 8 Dec; exit corrections C1–C3 9 Dec | `strategies/stp_structural` (exits, plan); **entries since 14 Dec 20:36 by `trading/stp_zone_entry.py` (STP zone entry, every tick)**; the legacy candle executor (`_place_stp_structural` via the candle runner) is not built while `STP_STRUCTURAL_ZONE_ENTRY` is on (`strategies/replay.py:150`; kept in the code, OD-Z9) | Y | Y | Y | Y (on) | Y (legacy executor until 14 Dec 20:36: 12 trades; 72 "STP structural refused"); zone-entry executor: UNVERIFIED (STP-10) | Independent of MI Phases 1–6 and RT (P-STP-IND). Not under the state table, direction rule or entry filters. Not in rule 12 or rules 9/11. Not counted in "most at once"; 1 open each way. Its own stop, targets and break-even. Keeps hours, news and account-wide safety. No authority over others (PD-03) | Zone-entry executor deployed 14 Dec (DEP-STPZ), addressing executor defects D1–D12 (`stp_executor_defect_register_20261214.md`); live operation UNVERIFIED (STP-10). Before 14 Dec the trades listed were by the legacy executor |
| ST-12 | LSR (tick) | `STRATEGY_LSR` | 11 Dec (integration review `2f1680c`); news D-18(a) 11 Dec; deployed 14 Dec | `strategies/tick/lsr.py`, `trading/tick_strategies.py` | Y | Y | Y | Y (on) | Y (5 trades from 14 Dec) | Own hours (entries 07:00–18:00 UK; closed 19:55 UK in winter, or 20:30 if earlier). No TP. Initial stop 18, protection/trail by its own rules. In NEWS_ALLOWED. Bypasses analyser, regime, STP and entry filters by design. Counted in "most at once" (7); per-strategy limit 1 | Rule 12 applies (D-22 resolved, owner 14 Dec, RST-01). Tick-clock question D-00 open (`lsr_momentum_integration_review_20261211.md`) |
| ST-13 | Momentum (tick) | `STRATEGY_MOMENTUM` | as ST-12; window 05:00/05:30/18:00 UK | `strategies/tick/momentum.py` | Y | Y | Y | Y (on) | Y (2 trades) | Session 05:00 UK; entries 05:30–18:00; closed 18:00. 30-pip ratchet trail, no TP. Bypasses as ST-12 | As ST-12 **15 Dec (owner): D-18 (b) no-opens only approved for Momentum (MN-1, `MOMENTUM_NEWS_NO_OPENS`), **LIVE since 08:54:37 15 Dec (`5b5019e`, `MOMENTUM_NEWS_NO_OPENS=on`); O UNVERIFIED until a live refusal (no big-news window left on 15 Dec)** (incident 15 Dec 07:00:12)** |
| ST-02a | EMA Pullback immediate cancel on an adverse 21 EMA crossing | `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS` | owner 17 Dec ("cancel immediately upon an adverse EMA21 crossing"); `d4cdc8f` | `strategies/ema_pullback` | Y | Y | Y (`efc7754`, 18 Dec 06:15:51) | Y (on) | UNVERIFIED (no EMA Pullback idea since the restart; arming state is in memory only) | EMA Pullback only | – |
| ST-02b | EMA Pullback intrabar arming (every tick; 3 s quote age, 2-pip slippage safeguards) | `EMA_PULLBACK_INTRABAR` | owner 17 Dec, design `02f8fc9` "with both safeguards"; `09686bf` | `strategies/ema_pullback/ticks.py` | Y | Y | Y (`efc7754`) | Y (on) | UNVERIFIED (as ST-02a) | EMA Pullback only | Latent: the tick hook is installed only while LSR/Momentum or STP zone entry is on (report only) |

### 3.2 Safety rules and position limits (`safety/rules.py decide`, every order including tick strategies)

| Ref | Control | Switch / setting | Approved / amended | A | I | D | E | O | Applies to | Exemptions (decision) | Discrepancy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SF-01 | Rule 1, pause switch | `trading.pause_file` | design §6 | Y | Y | Y | Y | **Y (engaged 15 Dec 17:14:06 UTC, owner's research-priority instruction; decision recorded, `status.json` paused: true)** | all | – | – |
| SF-02 | Rules 2–4: strategy checks, switch re-check, hours/news/Friday (`may_open`) | – | design §4, §6 | Y | Y | Y | Y | Y | all | per-strategy hours (HN rows) | – |
| SF-03 | Rule 5, per-strategy limit | `limits.max_open_trades_per_strategy = 1` | 8 Nov; bounce and session strategies 1 each direction (15–16 Nov); STP structural 1 each way (D-10, 7 Dec) | Y | Y | Y | Y | Y | all except EMA pullback | EMA pullback no limit while EMA_PULLBACK_ONE_AT_A_TIME is off | DX-03 |
| SF-04 | Rule 5, most at once | `limits.max_open_trades = 7` | 5 (design) → **7, owner 13 Dec** (`f8760c0`) | Y | Y | Y | Y | UNVERIFIED (the total was never reached; no "most at once" refusal 8–14 Dec) | all counted strategies, LSR and Momentum included | EMA pullback and STP structural not counted (`counts_towards_most_at_once`); bounce and session strategies not held back | `safety/rules.py` and the `counts_towards_most_at_once` docstrings still say 5 (DX-08) |
| SF-05 | Rules 6–8: size £10/pip, total risk ≤ £100,000, funds ≥ £5,000 | `trade.size_gbp_per_pip`, `safety.*` | 8 Nov | Y | Y | Y | Y | UNVERIFIED (no size, risk or funds refusal 8–14 Dec) | all | – | – |
| SF-06 | Rule 9, one view at a time | none (always on) | 9 Nov; bounce excluded 15 Nov | Y | Y | Y | Y | UNVERIFIED (no rule 9 refusal 8–14 Dec) | level reversal against the trend; Bollinger bounce 5m | not the hourly bounce, STP structural or tick strategies | – |
| SF-07 | Rule 10, once a day | none | 16 Nov | Y | Y | Y | Y | – (strategies off) | session strategies only | – | – |
| SF-08 | Rule 11, one signal one trade | `ONE_SIGNAL_ONE_TRADE` (on/off) | 18 Nov (analyser control stage 3) | Y | Y | Y | N (off) | N | ideas with a signal key: hourly bounce, sweep, NYOR (LR and BB5m only via STP Stage B) | STP structural | Off since R (6 Dec); was on before. Approved, not enabled |
| SF-09 | **Rule 12, no entry opposite an open position** | `OPPOSITE_POSITION_RULE` (off/all/stp) | **Option A (`all`) approved and deployed 3 Dec** (`~/research/opposite_position_20261203/`), with precedence over the bounce's no-hindrance; off from the 6 Dec restoration R; **restored by the owner 14 Dec (RST-01), LSR and Momentum included (D-22 resolved)** | Y | Y | Y | **Y (all, since 20:09:26 14 Dec)** | UNVERIFIED (no live refusal recorded yet) | all strategies, LSR and Momentum included | STP structural both ways (D-10): its entries are never refused, and its positions never refuse others | DX-01 resolved by RST-01. Dry run on production code before the restart: LSR buy vs open sell refused, Momentum sell vs open buy refused, STP structural buy vs open sell allowed, EMA pullback buy vs open STP sell allowed |
| SF-10 | IG minimum stop distance not pre-checked | – | 8 Nov | Y | Y | Y | Y | UNVERIFIED (a non-check; no record can show it) | all | – | – |

### 3.3 Market Analyser and Market Intelligence (Phases 1–6), range trading corrections

**Groups (P4-D1):**
- continuation: slow grind, EMA pullback, breakout, Asian range breakout;
- rejection: range trade, level reversal, both bounces, session sweep, New York open reversal;
- independent (no Market Intelligence at all): STP structural (P-STP-IND) and the tick strategies (owner, 11 Dec).

**Effective production scope:**
- TREND_STRATEGIES_INDEPENDENT is on, and four rejection strategies are switched off.
- So Phase 4–6 admission and management act live only on the **range trade** and the **level reversal**.

| Ref | Control | Switch | Approved / amended | Code | A | I | D | E | O | Applies to | Exemptions | Discrepancy / note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MI-00 | 5-minute market states (analyser state table, section 2.2) | none | design §2; first-build-plus 19 Nov; restored Step 3, 6 Dec | `analyser/states.py`, `strategies/common.py ALLOWED_IN` | Y | Y | Y | Y | Y (146 state changes) | candle strategies | bounce, session strategies, STP structural, tick: every state (not checked). Under RT-1 in RANGING: rejection strategies use the regime's edge rule instead | 5-minute exhaustion calls are not wired to any exit, by design (Research 6, 4 Dec; P6-D3) |
| MI-01 | Phase 1 Market Context | `MARKET_CONTEXT` | P1-D1..D8, P1-D2a 8 Dec | `analyser/context.py` | Y | Y | Y | Y | Y (start-up log 08:40:45) | feeds MI-04..06 | – | Start-up cost about 112 s: the 5-minute candle forming at a restart is lost (OI-START) |
| MI-02 | Phase 2 price journey | part of MI-01 | P2-D1..D6 8 Dec | `analyser/journey.py` | Y | Y | Y | Y | Y | – | – | – |
| MI-03 | Phase 3 classification and transitions | part of MI-01 | P3-D1..D5 8 Dec | `analyser/regime.py` | Y | Y | Y | Y | Y (regime in 229 idea records) | – | – | – |
| MI-04 | Phase 4 strategy admission | `REGIME_ADMISSION` (needs MI-01) | P4-D1..D7 8 Dec; P4-Q1 superseded by P-STP-IND; P4-D1 amended by P-TREND-IND (continuation group, while TSI on) | `strategies/common.py regime_admission` | Y | Y | Y | Y | Y (refusals: range trade 27, level reversal 1, others on strategies now off) | rejection strategies | STP structural, tick (independent); continuation group (TSI) | RT-OI-1: only RT-2's edge entry checks the band at the executable price; recorded, not extended (owner) |
| MI-05 | Phase 5 structural trade management (M-1..M-4) | `REGIME_MANAGEMENT` (needs MI-01) | P5-D1..D6 8 Dec | `trade_premise`, `trade_manager/manager.py` | Y | Y | Y | Y | UNVERIFIED (no structural half close, close or break-even in the trade-manager records 8–14 Dec); **disconnected live by defect D-MI-1 (DX-10)** | range trade, level reversal | STP structural (P5-D4, P-STP-IND), tick, continuation group (TSI) | OI-LIVE-1: first live action still to be confirmed |
| MI-06 | Phase 6 exhaustion and reversal (X-1 admission at the 4-hour destination; X-2 break-even on a developing reversal) | `REGIME_EXHAUSTION` (needs MI-01) | P6-D1..D6 8 Dec; no predictive exhaustion rule (P6-D3) | `analyser/regime.py exhaustion_admission` | Y | Y | Y | Y | UNVERIFIED (no X-1 refusal and no X-2 break-even in the records 8–14 Dec); **disconnected live by defect D-MI-1 (DX-10)** | X-1: rejection strategies against the 4-hour journey (band); the continuation part covers only the TSI-exempt group, so it is inert. X-2: premise trades | as MI-05 | – |
| MI-07 | RT-1 regime timing in RANGING | `RANGE_REGIME_TIMING` (needs MI-04) | RT-D1 8 Dec | `range_regime_decides` | Y | Y | Y | Y | UNVERIFIED (no record shows a rejection strategy admitted in RANGING by the edge rule instead of the state table) | rejection strategies | STP structural, tick | – |
| MI-08 | RT-2 edge entry (range trade) | `EDGE_ENTRY` | RT-D2, RT-D5 8 Dec | `strategies/range_trade` | Y | Y | Y | Y | UNVERIFIED (no edge-entry order 8–14 Dec) | range trade | – | OI-LIVE-1 |
| MI-09 | RT-3 edge reach | `EDGE_REACH` | RT-D3 8 Dec (ranging only, not destinations) | `range_admission` | Y | Y | Y | Y | Y ("rejection line" in 5 records) | rejection strategies | STP structural, tick | – |
| MI-10 | RT-D6 / RT-O1 range trade opposite-band exit vs destination | – | design separately; not to be implemented without approval | – | design only | N | N | – | – | – | – | Outstanding |
| MI-11 | Trend strategies independent (P-TREND-IND, C-1, S-0) | `TREND_STRATEGIES_INDEPENDENT` | 9 Dec (`trend_strategies_exemption_proposal_20261209.md`; verification `4764d46`) | `trend_independent` | Y | Y | Y | Y | Y (226 continuation ideas after 9 Dec 09:38, none refused by the regime) | slow grind, EMA pullback, breakout, Asian range breakout | – | Supersedes P4-D1 and the Phase 5/6 premise rules for the continuation group while on |
| MI-12 | Slow trend recognition ST-1/ST-2 | `ANALYSER_SLOW_TREND` | Design approved and built 9 Dec; activation on hold 9 Dec; **activation approved 14 Dec (owner, ACT-ST)** after `analyser_completion_dx04_dx12_20261214.md` | `analyser/states.py`, `analyser/features.py` | Y | Y | Y | Y (on since 20:54:58 14 Dec) | UNVERIFIED in live operation: start-up week replay shows ST-1 (05:25 trend up "held above the 100 EMA for 20 candles") and ST-2 (19:10 pullback holds) on today's candles; no live candle decided by it yet | – | – | Interacts with the emerging ladder (trades opened in an earlier "trend" are not laddered) and the level reversal (allowed where ST-2 keeps "trend"); see the assessment §3 |
| MI-13 | Trend ends only in consolidation | `TREND_ENDS_IN_CONSOLIDATION` | 24 Nov; restoration plan row 14 "Retain; Priority 2" | `analyser/states.py` | Y | Y | Y | N | N | analyser | – | DX-04 |
| MI-14 | Consolidation first (P1) | `ANALYSER_CONSOLIDATION_FIRST` | 3 Dec (P1, deployed 3 Dec); row 14 Retain | `analyser/states.py` | Y | Y | Y | N | N | analyser | – | DX-04 |
| MI-15 | Consolidation ends only on breakout (P2) | `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` | 3 Dec: built, kept off (P2 "costs trend winners") | `analyser/states.py` | built, off by decision | Y | Y | N | N | – | – | – |
| MI-16 | Emerging trend from breakout holds to the 100 EMA | `ANALYSER_TREND_HOLDS_TO_100EMA` | 25 Nov; row 14 Retain | `analyser/states.py` | Y | Y | Y | N | N | analyser | – | DX-04 |
| MI-17 | Consolidation restarts only at significant structural levels (P-1) | `ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART` | Approved 15 Dec (owner, exhaustion brief) | `analyser/states.py`, `analyser/structural_levels.py`, `rejection/watch.py pierces` | Y | Y (branch `analyser-exhaustion-p1-p2-20261215` (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree))) | N | N | N | analyser (consolidation restarts only) | – | Acceptance FAILs: 23 Nov 10:57, 14 Dec 19:25/19:38 (weekly S1 12852.5 qualifies), 8 Dec slow trend lost. **Retained OFF, not approved for activation (owner, 15 Dec)**; narrower alternative (PEC) under investigation. DX-17 |
| MI-18 | ST-2 holds only a proved trend (P-2, failed extension) | `ANALYSER_SLOW_TREND_FAILED_EXTENSION` (matters with `ANALYSER_SLOW_TREND`) | Approved in principle 15 Dec (owner); implemented with the trend proof, no new number | `analyser/states.py _pullback_holds` | Y | Y (`a81e9ce`) | Y | Y | UNVERIFIED (deployed 20:33:25 UTC 16 Dec; no live event checked yet) | analyser | – | Acceptance PASS on the reference days. Over 7 weeks re-admits 2 opposite-direction breakout sells (10 Nov 09:10, 10 Dec 11:25). **Held for a combined deployment decision with PEC (owner, 15 Dec)**. DX-17. **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC |
| MI-19 | Post-exhaustion consolidation (PEC): in the consolidation after a failed extension, a rejection in the exhausted direction restarts only with its close beyond the failed extreme; breakout and opposite direction unchanged | `ANALYSER_POST_EXHAUSTION_CONSOLIDATION` | Approved for implementation 15 Dec (owner); design `exhaustion_post_exhaustion_consolidation_design_20261215.md` | `analyser/states.py _pec_holds`, emerging-trend settle | Y | Y (`a81e9ce`) | Y | Y | UNVERIFIED (deployed 20:33:25 UTC 16 Dec; no live event checked yet) | analyser (consolidation/ranging restarts in the exhausted direction only) | – | Built, off; results in `exhaustion_pec_implementation_20261215.md`. Deployment decision combined with P-2. **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC |
| MI-20 | One-way trend proof: a one-way run of at least `[market_states] one_way_min_candles` (3) 5-minute candles, the emerging trend's start included, may stand in for the failed bounce; option B: a trend proved this way stays subject to the emerging trend's cancel rule until the normal proof passes | `ANALYSER_TREND_PROOF_ONE_WAY`, `ANALYSER_TREND_PROOF_ONE_WAY_PROVISIONAL` (off if left out); setting `one_way_min_candles = 3` | ND-01 (11 Dec); owner 16 Dec: "the combined one-way proof (three-candle minimum plus option B)" | `analyser/states.py` | Y | Y (`a81e9ce`) | Y | Y | Y (start-up replay 16 Dec 20:33:35 shows trend proofs reasoned "ANALYSER_TREND_PROOF_O…" at 16 Dec 00:15, 10:30, 15:55) | analyser | – | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC |

### 3.4 Structural Trade Planner (STP)

| Ref | Control | Switch | Approved / amended | A | I | D | E | O | Note |
|---|---|---|---|---|---|---|---|---|---|
| STP-01 | Planner (hourly re-plan) | `PLANNER_OBSERVE` | 17–18 Nov; Phase 2 lifecycle 28 Nov | Y | Y | Y | Y | Y | The name says "observe", but STP structural trades from its output |
| STP-02 | Multiple opportunities | `STP_OPPORTUNITIES` | OD-01/02/29, 24 Nov; Stage A 25 Nov | Y | Y | Y | Y | Y | Required by ST-11 |
| STP-03 | Bidirectional opportunities | `STP_BIDIRECTIONAL` | OD-06/16/17 | Y | Y | Y | Y | Y | – |
| STP-04 | STP authority over other strategies (Stage B) and C2 structural alignment | `STP_AUTHORISES_ENTRIES` | Stage B approved 25 Nov; **PD-03 (8 Dec): stays disabled**; CF-01/CF-02 | superseded by PD-03 | Y | Y | N | N | Off by decision. C2 (`stp/alignment.py`) runs only while this is on, so it is inert. Not a discrepancy |
| STP-05 | STP keeps consolidation (P3) | `STP_KEEPS_CONSOLIDATION` | 3 Dec | Y | Y | Y | N | N | Acts only with STP-04 on, so no effect while STP-04 is off |
| STP-06 | Exit correction C1: spread-aware SELL destinations | `STP_SPREAD_AWARE_EXITS` | D-1/D-2, 9 Dec; deployed 10 Dec 10:29 (`5f7365f`) | Y | Y | Y | Y | UNVERIFIED (no bid-reached market close of an STP SELL found since 10 Dec 10:29) | STP structural only |
| STP-07 | C2: single-target protection | `STP_SINGLE_TARGET_PROTECTION` | D-3/D-4, 9 Dec | Y | Y | Y | Y | UNVERIFIED (no single-target break-even move identified) | – |
| STP-08 | C3: break-even stepping | `STP_BREAK_EVEN_STEPPING` | D-5..D-7, 9 Dec | Y | Y | Y | Y | Y (stop moves recorded) | – |
| STP-09 | STP dashboard (fills, refused triggers) | – | proposal 1 of `380da54`, 11 Dec | Y | Y | Y (dashboard on `810ce30`) | – | UNVERIFIED (dashboard not inspected; not in the trading records) | – |
| STP-10 | **STP zone entry** (direct zone entry on every tick: executable price inside a live recommendation's authorised zone; bound to ID, direction and version; one trade per visit; OD-Z2, Z5, Z6, Z7; legacy executor kept, OD-Z9) | `STP_STRUCTURAL_ZONE_ENTRY` (needs `STRATEGY_STP_STRUCTURAL`) | Build authorised 14 Dec (defect register `5fbe2ee`); OD-Z1..Z9 decided 14 Dec (`stp_zone_entry_implementation_20261214.md` rev 3, `d146510`); **deployed 14 Dec 20:36:49 (DEP-STPZ)** | Y | Y | Y | Y (on) | UNVERIFIED: executor started (20:37:59 record; `status.json` `stp_zone_entry.on: true`, not stopped); no live recommendation, zone visit or order yet |
| STP-11 | Exact destination (no 3-pip allowance in issuing, lifecycle and catch-up; D6) | `STP_EXACT_DESTINATION` | OD-Z8, 14 Dec | Y | Y | Y | Y (on) | UNVERIFIED (planner ran at 20:40:02 on the new code, `current: true`; no destination event yet) |
| STP-12 | Independent visits within one hourly test (5-minute departure: a finished candle wholly >3 pips clear) | `STP_ZONE_ENTRY_VISIT_DEPARTURE` | OD-Z1, 14 Dec | Y | Y | Y | Y (on) | UNVERIFIED |
| STP-13 | Bollinger extreme exception (STP's own EXHAUSTION recipe on 5 minutes, new extreme required) | `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION` | OD-Z4, 14 Dec | Y | Y | Y | Y (on) | UNVERIFIED |
| STP-14 | Minimum executable zone width 3 pips at the planner | `STP_MINIMUM_ZONE_WIDTH`, `[planner] min_executable_zone_pips = 3` | OD-Z3, 14 Dec: built, **off by the owner's decision** until the owner says otherwise | Y (off) | Y | Y | N (off) | N |
| STP-15 | **Observed-extreme structural reference (Bi)**: while price is beyond the last confirmed 4-hour swing on a plan's side (BUY below the last swing low; SELL above the last swing high), the observed extreme since that swing replaces it for reachability (UNLIKELY) and the 4-hour structure-break close; the confirmed swing keeps direction, structure and condition; swing confirmation unchanged. A published structure break stays fixed (owner) | `STP_OBSERVED_EXTREME_REFERENCE` (off if left out) | Approved 15 Dec (owner) as Bi of `stp_recommendation_generation_investigation_20261215.md` (`76f370f`), plus the fixed published level; A and C not approved; D-1 unchanged | Y | Y (`a81e9ce`) | Y | Y | UNVERIFIED (deployed 20:33:25 UTC 16 Dec; no live event checked yet) | Not deployed. `planner/assess.py structural_reference`, `planner/keeper.py keep_published_structure_break`. Implementation and verification: `stp_observed_extreme_implementation_20261215.md`. **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC |
| STP-16 | Projected intermediate destination (R1) | `STP_PROJECTED_INTERMEDIATE` | owner 16 Dec, design `082760d` A–I; activation request `6534fd4`, approved 17 Dec | Y | Y | Y (`411f1b7` from 17 Dec 14:20:15; in `efc7754`) | Y (on) | UNVERIFIED | Deployed with the STP projection (17 Dec) |
| STP-17 | TDST stop (R2) | `STP_TDST_STOP` | as STP-16 | Y | Y | Y | Y (on) | UNVERIFIED | Deployed with the STP projection (17 Dec) |
| STP-18 | DeMark evidence (R3, recording) | `STP_DEMARK_EVIDENCE` | as STP-16 | Y | Y | Y | Y (on) | UNVERIFIED (records written; no trading effect by design) | Deployed with the STP projection (17 Dec) |
| STP-19 | DeMark risk exit (R3-4) | `STP_DEMARK_RISK_EXIT` | as STP-16 | Y | Y | Y | Y (on) | UNVERIFIED | Deployed with the STP projection (17 Dec) |
| STP-20 | Projection zones (R4) | `STP_PROJECTION_ZONES` | as STP-16 | Y | Y | Y | Y (on) | UNVERIFIED | Deployed with the STP projection (17 Dec) |
| STP-21 | Projected destinations (R5/R6; R6 option (a) label fix built on `stp-r6-q90-leg-20261217`, not deployed) | `STP_PROJECTED_DESTINATIONS` | as STP-16 | Y | Y | Y | Y (on) | UNVERIFIED | Deployed with the STP projection (17 Dec) |
| STP-22 | Sequential structural movement (one active STP movement; alternative / behind / obstacle / terminal classes; terminal arrival; completion close; origin-only entries; first direction by approach; ID-1, ID-3, ID-4, ID-5) | `STP_SEQUENTIAL_MOVEMENT` (off if left out) | owner 18 Dec: "Approve ID-1 to ID-5; build after the queue and A–C deployment"; design `fa2786e` | N | N | N | N | N | Approved, not built: build waits for the queued units (broker close, cadence, A–C) and the A–C deployment |
| STP-23 | Failed passage (existing wick sweep on the current opposing obstacle plan, F1–F5; ID-2) | `STP_SEQUENTIAL_FAILED_PASSAGE` (off if left out; needs STP-22) | as STP-22 | N | N | N | N | N | Approved, not built (as STP-22) |
| STP-24 | First direction only: STP structural never opens a plan labelled "countertrend reversal"; its first trade is closed at that zone only by a bounce or level reversal opening the other way there (exception to D-9, 7 Dec), or by its own exits; the movement ends when that trade closes | `STP_FIRST_DIRECTION_ONLY` (off if left out) | owner 23 Dec: "STP structural should work in the first direction and the reversal should require the Bollinger bounce strategy or level reversal strategy"; "yes, build all seven as recommended, every new switch off" | Y | Y | N | N | N | Built on `stp-first-direction-20261223`, not deployed; report `stp_first_direction_20261223.md` |

### 3.5 Entry restrictions (`strategies/entry_filters.py`, `strategies/common.py`, strategy code)

Every row in this table was **on** before 6 Dec and was switched **off** by restoration configuration R, except
ENT-07 and ENT-14. Under governance rule 6, each such row is approved, not enabled. The "R plan" column gives the
restoration plan's recommendation (`restoration_plan.md`); the owner then chose configuration R.

| Ref | Control | Switch | Approved | R plan (6 Dec) | A | I | D | E | O | Applies to / exempt | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ENT-01 | Rule 1, hourly context | `HOURLY_CONTEXT` | 21 Nov | row 11: decide on the full sample; reverse if neutral | withdrawn (E-6) | Y | Y | N | N | all candle strategies; breakout and ARB exempt | **Withdrawn 14 Dec (owner, E-6)**: superseded by Phase 4 regime admission for the rejection strategies; contrary to C-1 for the continuation strategies. Code kept; line `off` |
| ENT-02 | Rule 2, entry near the 8 EMA | `ENTRY_NEAR_EMA8` | 21 Nov, then replaced the same day by rule 2b | – | superseded | Y | Y | N | N | – | Superseded by ENT-03 (21 Nov). Consistent |
| ENT-03 | Rule 2b, RSI stretch | `RSI_STRETCH` | 21 Nov | row 4: remove the level reversal from scope; row 5: retain for the EMA pullback | Y, retained off (E-5) | Y | Y | N | N | exempt: slow grind, breakout, ARB, sweep | **Retained off by the owner's decision 14 Dec (E-5)**: live evidence since 6 Dec reverses plan rows 4 and 5; the planned form needs new code |
| ENT-04 | Trend day turns off RSI stretch | `TREND_DAY_RSI_OFF` | 21 Nov | follows ENT-03 | Y, retained off (E-5) | Y | Y | N | N | – | Retained off with ENT-03 (E-5) |
| ENT-05 | Breakout/ARB pullback entry | `PULLBACK_ENTRY` | 19 Nov | row 2: **Reverse** | Y→reversed | Y | Y | N | N | breakout, ARB | Consistent with the plan. The switch docstrings still say "ON if left out" (DX-07) |
| ENT-06 | Rule 3, counter-trend tiring (+ emerging, + hourly confirmed) | `COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING`, `COUNTER_TREND_HOURLY_CONFIRMED` | 23–24 Nov | row 10: **Retain** | Y | Y | Y | Y (on since 21:11:23 14 Dec) | UNVERIFIED (no rule 3 decision yet) | bounces, level reversal, sweep, NYOR against the trend | **Restored 14 Dec (owner, E-1)**, all three switches; of its strategies only the level reversal is on. DX-05 rule 3 resolved |
| ENT-07 | Bounce only near 10:00/14:00/16:00 | `BOUNCE_ONLY_NEAR_TIMES` | 15 Nov: owner's switch, off | – | Y (off) | Y | Y | N | – | hourly bounce | Consistent |
| ENT-08 | EMA pullback in "trend" only | `EMA_PULLBACK_TREND_ONLY` | 25 Nov | row 7: **Retain** | Y, retained off (E-2) | Y | Y | N | N | EMA pullback | **Retained off by the owner's decision 14 Dec (E-2)**: live +82.5 refused; would neutralise the ladder for the EMA pullback |
| ENT-09 | EMA pullback no buy ≥ R3 / sell ≤ S3 | `EMA_PULLBACK_NO_R3_S3` | 25 Nov | row 9: **Retain** | Y, retained off (E-3) | Y | Y | N | N | EMA pullback | **Retained off by the owner's decision 14 Dec (E-3)** |
| ENT-10 | EMA pullback slope direction | `EMA_PULLBACK_SLOPE_DIRECTION` | 25 Nov | not in the plan's table | withdrawn (E-4) | Y | Y | N | N | EMA pullback | **Withdrawn 14 Dec (owner, E-4)**: superseded by the unconditional signed slope restored 6 Dec (it can never refuse what that check passes). Code kept; line `off` |
| ENT-11 | EMA pullback re-check at open | `EMA_PULLBACK_RECHECK_AT_OPEN` | 25 Nov | row 6: **Reverse** | Y→reversed | Y | Y | N | N | EMA pullback | Consistent |
| ENT-12 | EMA pullback entry beyond the touch candle | `EMA_PULLBACK_ENTRY_PULLBACK_CANDLE` | 25 Nov | row 6: **Reverse** | Y→reversed | Y | Y | N | N | EMA pullback | Consistent |
| ENT-13 | EMA pullback no hourly gap minimum | `EMA_PULLBACK_NO_HOURLY_GAP_MIN` | 25 Nov | row 6: **Reverse** | Y→reversed | Y | Y | N | N | EMA pullback | Consistent |
| ENT-14 | EMA pullback only in trading hours | `EMA_PULLBACK_TRADING_HOURS` | 21 Nov | row 1: **Reverse** (the 20:30 daily close kept, unswitched) | Y→reversed | Y | Y | N | N | EMA pullback | Consistent |
| ENT-15 | EMA pullback one at a time | `EMA_PULLBACK_ONE_AT_A_TIME` | 21 Nov | row 8: **Reverse** | Y→reversed | Y | Y | N | N | EMA pullback | Consistent. The forensic audit (14 Dec) put its effect that day at +12.2 |
| ENT-16 | Direction rule (section 2.3) | none | 7–8 Nov | – | Y | Y | Y | Y | UNVERIFIED (no direction-rule refusal 8–14 Dec) | EMA pullback only (every other strategy is in `NO_DIRECTION_RULE`) | – |
| ENT-17 | Hourly Bollinger bounce only at a live planner zone labelled "countertrend reversal", in its direction (pierce extreme inside, edges included; live at the pierce and at the opening; none when the planner is out of date) | `BOLLINGER_BOUNCE_PLANNER_ZONES` (off if left out) | 23 Dec: "Hourly Bollinger should be on but limited to working with the planner" | – | Y | Y | N | N | N | hourly bounce only | Built, not deployed (report `stp_first_direction_20261223.md`). Never set `STRATEGY_BOLLINGER_BOUNCE=on` without it |
| ENT-18 | Level reversal: the live planner zones' edges and fixed levels as extra levels, on a watcher of its own | `LEVEL_REVERSAL_PLANNER_ZONES` (off if left out) | 23 Dec (decision 7) | – | Y | Y | N | N | N | level reversal only | Built, not deployed (report `stp_first_direction_20261223.md`) |

### 3.6 Trade management, profit protection and exits

| Ref | Mechanism | Switch / setting | Approved / amended | A | I | D | E | O | Applies to | Not applied to | Discrepancy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MG-01 | Slow grind profit lock 15/10 | `slow_grind.lock_*` | 8 Nov | Y | Y | Y | Y | Y (closes 10 Dec) | slow grind | – | – |
| MG-02 | EMA pullback TP100 lock | `EMA_PULLBACK_TP100_LOCK` | 6 Dec (`1f9ca5c`) | Y | Y | Y | Y | Y (10 Dec closes) | EMA pullback with TP 100 (big-news day or trend day) | EMA pullback with TP 30 | – |
| MG-03 | Profit-lock chronology fix (a finished candle that started before the lock armed cannot trigger it) | none | owner's branch `fix/profit-lock-sequencing-20261213` (`7adc4a7`), in `f8760c0` | Y | Y | Y (since 14 Dec 08:39) | Y | UNVERIFIED (no lock has armed since 14 Dec 08:39) | MG-01, MG-02 | – | Fixes the live finding in `8fe8066` (late closes 3 and 10 Dec) |
| MG-04 | Trail behind the last 3 candles from +12 | `bounce.*`, `[session strategies].trail_*` | 15–16 Nov | Y | Y | Y | Y | – | hourly bounce, session strategies (all off) | every enabled strategy | No enabled candle strategy has a trail |
| MG-05 | Bounce break-even at +6 and half close at the opposite band; pace and target | `bounce.*` | Step 3; half-close fix 7 Dec (`a2e8d1a`) | Y | Y | Y | Y | – (BB5m off since 14 Dec) | Bollinger bounce 5m | – | – |
| MG-06 | Range trade close at the opposite band | `range_trade.close_percent_at_opposite_band` (100: in full) | design §4; Step 3 restoration | Y | Y | Y | Y | Y (11 Dec 19:05, 19:32; 14 Dec 14:38) | range trade | – | The `trade_manager/manager.py` module docstring (item 3) still says "half close … 50%"; the code (line 295) and settings say in full (DX-08) |
| MG-07 | **Emerging-trend ladder** (+5 at +10, +10 at +15) | `EMERGING_LADDER` | 21 Nov (`c72499b`); on until 6 Dec; off from the 6 Dec restoration R; **restored by the owner 14 Dec (RST-01), with its existing applicability and exemptions** | Y | Y | Y | **Y (on, since 20:09:26 14 Dec)** | UNVERIFIED (no ladder stop move recorded yet) | trades opened in "emerging trend" (state recorded on the trade; restored after a restart) | STP structural (`ladder: False`), LSR, Momentum (tick) by code | DX-02 resolved by RST-01. Dry run: EMA pullback, breakout, level reversal opened in "emerging trend" → stop +10 at best +16; "trend", LSR, Momentum, STP structural → not applied. Both trades open at the restart (breakout sell 17:12, EMA pullback sell 19:38) opened in "emerging trend down" and are covered. 15 Dec (`profit_retention_investigation_20261215.md`): owner approved PR-2 (EMA pullback out of the ladder; every other eligible strategy keeps it unchanged; ND-13), deferred PR-2b (break-even at +15), rejected P-3 (b)/(c)/(d) |
| MG-08 | Phase 5 M-2..M-4, Phase 6 X-2 | see MI-05, MI-06 | 8 Dec | Y | Y | Y | Y | UNVERIFIED (as MI-05, MI-06); **disconnected live by defect D-MI-1 (DX-10)** | range trade, level reversal | see MI-05 | – |
| MG-09 | STP structural own exits (half at primary, break-even, C1–C3) | STP-06..08 | 7 and 9 Dec | Y | Y | Y | Y | Y | STP structural | – | Defect register D1–D12 |
| MG-10 | LSR exits (initial stop 18, protection at +20, trail 35) and Momentum exits (30-pip ratchet), no TP | `[lsr]`, `[momentum]` | 11 Dec | Y | Y | Y | Y | Y (14 Dec closes) | tick strategies | – | – |
| MG-11 | 20:30 UK close every day | `hours.close_all_trades_at` | design; EMA pullback daily close mandatory 6 Dec | Y | Y | Y | Y | Y | all except breakout (Friday only); tick: own close or 20:30, whichever is first | breakout on Mon–Thu | – |
| MG-12 | Close 15 min before big news | `news.*` | 7–8 Nov | Y | Y | Y | Y | UNVERIFIED (no pre-news close 8–14 Dec) | all not in `NEWS_ALLOWED` (range trade, level reversal, STP structural, bounces, sessions) | EMA pullback, breakout, slow grind, LSR, Momentum (D-18(a)) | – |
| MG-13 | Close on a confirmed level rejection | – | 7–8 Nov, 15 Nov | Y | Y | Y | Y | Y (BB5m closes 8–11 Dec) | range trade, Bollinger bounce 5m | all others (`NO_LEVEL_CLOSE`) | `closed_on_level_rejection` docstring says "the range trade only", but the code also closes BB5m. Code = live behaviour (DX-08) |
| MG-14 | Fixed stops and TPs | `STOP_LOSS_PIPS=12`, `STOP_LOSS_PIPS_EMA_PULLBACK=12`, `TAKE_PROFIT_PIPS=100`, per-strategy settings | 7–8 Nov; breakout stop 12 (6 Dec) | Y | Y | Y | Y | Y | as `stop_loss_pips` / `take_profit_pips` | – | – |
| MG-15 | Execution integrity (C1: unresolved orders and orphans, one try per candle, peek timing, broker close level) | none | 27 Nov, 2 Dec (`fadf228`); restoration plan row 16 "Retain all" | Y | Y | Y | Y | Y | all | – | – |
| MG-16 | Half-closed trade restore after restart | none | 9 Dec crash fix (in `dabf194`) | Y | Y | Y | Y | UNVERIFIED (no restart with a half-closed trade since the fix; 0 trades taken over on 14 Dec) | all | – | – |
| MG-17 | 5-minute exhaustion calls used for exits | – | **not approved**: Research 6 (4 Dec) found no edge; P6-D3 no predictive rule | N | N | – | – | – | – | – | Recorded so it is not mistaken for a missing control |
| MG-18 | PR-2: the emerging-trend ladder does not manage EMA pullback trades (its own exits apply); every other strategy unchanged | `EMERGING_LADDER_EXCLUDES_EMA_PULLBACK` (off if left out) | Owner 15 Dec (PR-2); ND-13 | Y | Y (`a81e9ce`) | Y | Y | UNVERIFIED (no EMA pullback trade since deployment) | EMA pullback | all other ladder users | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC |

### 3.7 Hours, news and pairs

| Ref | Control | Setting | Prod | Applies to | Exempt |
|---|---|---|---|---|---|
| HN-01 | Trading hours (UK) | `NEW_TRADES_FROM` / `NEW_TRADES_UNTIL` | 06:00 / 20:30 | range trade, level reversal, breakout, bounces, sessions, STP structural | EMA pullback, slow grind (own hours); LSR and Momentum (own windows, owner 11 Dec) |
| HN-02 | Big-news no-new-trades window | `news.*`, `config/news_table.toml` | on (O: UNVERIFIED: no big-news refusal 8–14 Dec) | as HN-01 except below | EMA pullback, breakout, slow grind, LSR, Momentum (`NEWS_ALLOWED`) |
| HN-03 | NYOR not on a 13:30 big-news day | `new_york_open_reversal.no_trade_if_big_news_at` | – (strategy off) | NYOR | – |
| HN-04 | Rollover pause 21:55–22:15 | `ema_pullback.rollover_*`, `slow_grind.rollover_*` | on | EMA pullback, slow grind | – |
| HN-05 | Pairs | `PAIRS_ON` | GBPUSD | – | – |
| HN-06 | Master switch | `TRADING` | on | all | – |

### 3.8 Observe-only components

| Ref | Component | Switch | Approved | E | Note |
|---|---|---|---|---|---|
| OB-01 | Structural classification recorder | `STRUCTURE_OBSERVE` | 6 Dec (CF-04): observe only | Y | Nothing in trading reads it. PD-08 forbids permanent observation-only stages within the MI programme; CF-04 is carried forward outside it. Recorded, not a conflict |
| OB-02 | Termination recorder (crontab, `~/research/termination_observation`) | none | P6-D4 (a): kept as research outside the programme | Y (outside the bot) | – |
| OB-03 | Tick log `data/ticks/GBPUSD` | – | 11 Dec (LSR/Momentum warm-up) | Y | – |
| OB-04 | O-1 opportunity recording: regime, journey and STP's live recommendations copied into idea and trade-open records as `opportunity_context`; read by no decision (boundary test) | `OPPORTUNITY_RECORDING` | Owner 15 Dec (recording only); boundary amendment 16 Dec | Y | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC. First live record 20:35 idea (regime null: the in-memory context lookup is filled from the first live candle after start-up, 20:40) |

### 3.9 Dead `.env` lines (no code reads them)

These lines are in the live `.env`. None is a switch in `config/switches.py`, and no code in `f8760c0` reads them:
- `HOURLY_READ=on`
- `TREND_STILL_GOING=on`
- `ANALYSER_USES_HOURLY=on`
- `ANALYSER_GOVERNS_ALL=on`
- `SCALE_OUT_REVERSAL=on`
- `TRAIL_NO_LOSS=on`
- `LR_ENTRY_NEAR_LEVEL=on`
- `LEVEL_STOPS=on`

Their features (hourly read, stage 4 entries/exits, level stops) were dropped by first-build-plus on 19 Nov. The
lines make the configuration look as if those features were on. P1-D7 (annotate or remove the first four) and forensic
O-3 (all eight) are open owner housekeeping.

### 3.10 Implemented but not deployed, or approved designs not implemented

| Ref | Item | Where | Status | Waiting for |
|---|---|---|---|---|
| ND-01 | Pivot trend rule (`ANALYSER_PIVOT_TREND`) and one-way trend proof (`ANALYSER_TREND_PROOF_ONE_WAY`) | branch `analyser-pivot-trend-20261211` `5677682`; the one-way proof in `a81e9ce` | **One-way proof deployed and enabled 16 Dec 20:33:25 UTC** (see MI-20). The pivot rule is in the code but **off** (left out of `.env`) | Pivot rule: owner |
| ND-02 | STP zone-entry executor redesign (OD-Z1..Z9) | `6fb56da`; report `d146510` | **Deployed 14 Dec 20:36:49 UTC (DEP-STPZ)**; see STP-10..STP-14 | – |
| ND-03 | STP publication entry | branch `stp-execution-20261213` `84a05d9`; report `c02c4d3` | Built, failed validation | Not recommended for deployment |
| ND-12 | STP observed-extreme reference, Bi (STP-15) | `a81e9ce` | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC | – |
| ND-04 | Architecture coherence (`STP_TREND_PHASE`, `STP_TURNING_AREAS`, `STP_PHASE_ADMISSION`, `TREND_DAY_FOLLOWS_PHASE`) | `impl/architecture-coherence` (`a038d84`+) | Preserved, not activated (owner PD-1..PD-5, 5 Dec) | – |
| ND-05 | Phase 3 structural coherence (`STRUCTURAL_COHERENCE`) | branch `structural-coherence` (`7f18c14` line) | Approved 28 Nov (D-1..D-17); not in production; superseded on 3 Dec where C2 covers it. The rest is approved, not deployed (owner, 3 Dec: D-12, D-14, D-18, D-20) | Reassessment and the owner's approval |
| ND-06 | RT-D6 range trade opposite-band exit design | – | Design only, not to be implemented without approval | Owner |
| ND-07 | EMA pullback slope/news/slippage fixes (25 Nov review) | – | Not built | Owner |
| ND-08 | The open LSR/Momentum decisions D-00..D-31 other than D-22 (D-22 resolved 14 Dec: rule 12 applies to LSR and Momentum, RST-01) | `lsr_momentum_integration_review_20261211.md` | Open | Owner |
| ND-13 | PR-2: EMA pullback out of the emerging-trend ladder (MG-18) | `a81e9ce` | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC | – |
| ND-14 | O-1 opportunity recording (OB-04) | `a81e9ce` | **Deployed and enabled 16 Dec 2026 20:33:25 UTC** (`a81e9ce`, PID 17812; owner: "All three Stage 1 deployment decisions are approved"); new DEMO entries resumed 20:42:18 UTC. Field `opportunity_context` confirmed in the live decision record (20:35 idea) | – |
| ND-09 | Planner success accounting (COMPLETED inflated by the 3-pip touch and the missing stop) | `stp_independent_verification_20261214.md` | Finding only; nothing proposed | Owner |
| ND-10 | Exhaustion P-1 / P-2 (MI-17, MI-18) | P-2: `a81e9ce` (deployed, MI-18). P-1: branch `analyser-p1-structural-restart-retained-20261216` `c2e051d` (option (a), owner 16 Dec; not a withdrawal) | P-2 deployed and enabled 16 Dec; **P-1 retained OFF, not in production code** | P-1: owner |
| ND-11 | PEC (MI-19), with P-2 held for a combined decision | same branch (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree)); report `exhaustion_pec_implementation_20261215.md` | Implemented, switch off, not deployed. IDEA-1 done; targeted switch-on tests all PASS; integrated suite FAILED 1 test from P-1's `structural_levels.py` (planner boundary), so no commit. Not ready to deploy | Owner: combined P-2 + PEC deployment decision |
| ND-15 | Admission corrections A–C (`BREAKOUT_AT_BARRIER_REFUSAL`, `SLOW_GRIND_RANGING_REFUSAL`, `REJECTION_ARRIVED_REFUSAL`, `LEVEL_REVERSAL_CHASE_LIMIT_KEPT`); D deferred | `e6e8fad` (= `efc7754` + A–C; suite rc=0, 18 Dec 23:54 UTC) | **LIVE since 19 Dec 11:10:45 UTC (PID 145700, owner restart); after-deployment checks passed 11:25 UTC, all 4 corrections active** (owner, 18 Dec: "Approve deployment of admission corrections A, B and C … Enable all four switches") (owner, 18 Dec: "In addition to the approved deployment of A–C") | Live demo observation |
| ND-16 | First direction only and planner-zone reversals (STP-24, ENT-17, ENT-18) | branch `stp-first-direction-20261223` `0756653` (from `f9ad055`) | Built, three switches off, not deployed | Owner: answers to the report's questions, then the deployment decision |
| ND-17 | v1.15 rebuild (specification v1.15): one movement decision at the order, new entry, room and management rules | branch `rebuild/v1.15-20261224` `85a21eb` | Built, not deployed. Functional acceptance FAILED: 109 of 118 requirements, 108 trades, −9.0 pips over 11 days | Owner: open policies P1–P4, and what to do about the nine requirements not met |
| ND-18 | Movement-based multi-currency build: collection for up to 28 pairs, currency strength, campaigns, confirmed intraday trades, portfolio limits, 13 profiles | branch `dev/movement-multicurrency-20261224` `5087e69` (on `85a21eb`); report `movement_multicurrency_results_20261224.md` | Built, replay only, not deployed. No financial acceptance: no profile passed; profiles needing other pairs' history NOT TESTED | Owner: the decisions listed in the report, before any demo use |

## 4. Strategy control matrix

Key:
- **A**: applies.
- **E**: exempt by decision (reference in brackets).
- **C**: conditional (when it applies is stated in the notes).
- **D**: disabled in production (approved control switched off).
- **N/A**: not applicable to this strategy.

Strategies marked *(off)* are switched off. Their column shows what would apply if they were switched on.

| Control | Slow grind | EMA pullback | Breakout | Range trade | Level reversal | Bounce hourly *(off)* | Bounce 5m *(off)* | ARB *(off)* | Sweep *(off)* | NYOR *(off)* | STP structural | LSR | Momentum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Analyser 5m state table | A (trend) | A (emerging/trend, with trend) | A (emerging/trend) | A (ranging) | A (not consolidation) | E (15 Nov) | A (against the trend / possible reversal) | E (16 Nov) | E (16 Nov) | E (16 Nov) | E (D-10) | E (11 Dec) | E (11 Dec) |
| Direction rule | E | A | E | E | E | E | E | E | E | E | E | E | E |
| MI Phase 1–3 context (read) | C¹ | C¹ | C¹ | A | A | A | A | C¹ | A | A | E (P-STP-IND) | E (11 Dec) | E (11 Dec) |
| MI Phase 4 admission | E (P-TREND-IND) | E (P-TREND-IND) | E (P-TREND-IND) | A | A | A | A | E (P-TREND-IND) | A | A | E (P-STP-IND) | E | E |
| MI Phase 5 management | E (P-TREND-IND) | E | E | A | A | A | A | E | A | A | E (P5-D4) | E | E |
| MI Phase 6 X-1 / X-2 | E (P-TREND-IND) | E | E | A | A | A | A | E | A | A | E | E | E |
| RT-1 / RT-3 (RANGING) | N/A | N/A | N/A | A | A | A | A | N/A | A | A | E (RT-STP) | E | E |
| RT-2 edge entry | N/A | N/A | N/A | A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| STP authority (Stage B) / C2 | D (PD-03) | D | D | D | D (Stage B gated LR) | D (gated) | D (gated) | D | D | D | N/A | E | E |
| Entry filter rule 1 hourly context | D | D | D (exempt anyway) | D | D | D | D | D (exempt) | D | D | N/A (bypasses filters) | N/A | N/A |
| Entry filter rule 2b RSI stretch | D (exempt anyway) | D | D (exempt) | D | D | D | D | D (exempt) | D (exempt) | D | N/A | N/A | N/A |
| Entry filter rule 3 counter-trend | N/A | N/A | N/A | N/A | D | D | D | N/A | D | D | N/A | N/A | N/A |
| EMA-specific entry switches (ENT-08..15) | N/A | D | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| Pullback entry | N/A | N/A | D (reversed, R) | N/A | N/A | N/A | N/A | D | N/A | N/A | N/A | N/A | N/A |
| Rule 9 one view | N/A | N/A | N/A | N/A | C (against a strong push or the day's direction) | E (15 Nov) | A | N/A | C (only with rule 11 on) | C (only with rule 11 on) | E (D-10) | N/A | N/A |
| Rule 10 once a day | N/A | N/A | N/A | N/A | N/A | N/A | N/A | A | A | A | N/A | N/A | N/A |
| Rule 11 one signal | N/A | N/A | N/A | N/A | N/A² | D | N/A² | N/A | D | D | E (D-10) | N/A | N/A |
| **Rule 12 opposite position** | A | A | A | A | A | A | A | A | A | A | E (D-10) | A (D-22, RST-01) | A (D-22, RST-01) |
| Per-strategy limit (1) | A | E (no limit; ENT-15 D) | A | A | A | A (1 each way) | A | A (1 each way) | A (1 each way) | A (1 each way) | A (1 each way) | A | A |
| Most at once (7) | A | E (not counted) | A | A | A | E (not held back) | A | E | E | E | E (not counted, D-10) | A | A |
| Size / risk / funds | A | A | A | A | A | A | A | A | A | A | A | A | A |
| Trading hours 06:00–20:30 | E (own) | E (own) | A | A | A | A | A | A | A | A | A | E (own) | E (own) |
| Big-news window and pre-news close | E | E | E | A | A | A | A | A | A | A + 13:30 rule | A | E (D-18 a) | E (D-18 a) |
| Emerging ladder | C (opened in emerging trend; slow grind opens only in trend) | C (opened in emerging trend) | C (opened in emerging trend) | C (opens only in ranging) | C (opened in emerging trend) | C | C | C | C | C | E (own exits) | E (own exits) | E (own exits) |
| Profit lock | A (15/10) | C (only with TP 100) | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| Candle trail | N/A | N/A | N/A | N/A | N/A | A | N/A | A | A | A | N/A | own trail | own ratchet |
| Break-even | N/A | N/A | N/A | C (Phase 5/6) | C (Phase 5/6) | C | A (+6) and C | C | C | C | A (own, C2/C3) | own protection | N/A |
| Half close | N/A | N/A | N/A | C (Phase 5; the opposite-band exit is a full close) | C (Phase 5) | C | A (opposite band) | C | C | C | A (primary) | N/A | N/A |
| 5m exhaustion → exit | N/A (not approved, MG-17) | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| Close on level rejection | E | E | E | A | E | E | A | E | E | E | E | E | E |
| Forced close 20:30 UK | A (daily) | A (daily, mandatory 6 Dec) | C (Friday only) | A | A | A | A | A | A | A | A | C (own close or 20:30) | C (own close 18:00) |
| Stop / target | 15 / 20 (100 on news or trend day) | 12 / 30 (100 on news or trend day) | 12 / 50 | 12 / 100 | 6 beyond furthest / 20 | 12 / 100 | 12 / 100 | 12 / 100 | price, ≥12 / 100 | 12 / 100 | zone break + buffer / own plan | 18 initial, no TP | 30 trail, no TP |

¹ The continuation strategies read the context only for logging while TSI is on: `regime_admission` returns "not
applied" for them.

² Rule 11 needs a "signal" key in the idea. Only the hourly bounce, the session sweep and the New York open
reversal set one themselves. The level reversal and the bounce 5m get one only from STP Stage B authorisation, which
is off (PD-03).

## 5. Discrepancies requiring the owner's attention

| ID | Discrepancy | Evidence | Classification | Owner decision needed |
|---|---|---|---|---|
| DX-01 | ~~Rule 12 off since the 6 Dec restoration R~~ | `.env` history; forensic §3.1 | **Resolved 14 Dec (RST-01)**: `OPPOSITE_POSITION_RULE=all` live since 20:09:26 UTC, LSR and Momentum included, STP structural exempt both ways | None (O stays UNVERIFIED until a live refusal) |
| DX-02 | ~~Emerging-trend ladder off since R~~ | `.env.pre-restore-step3-20261206` had it on | **Resolved 14 Dec (RST-01)**: `EMERGING_LADDER=on` live since 20:09:26 UTC, existing applicability kept | None (O stays UNVERIFIED until a live stop move) |
| DX-03 | ~~EMA pullback trend-only, R3/S3, slope direction off~~ | `dx03_dx05_entry_controls_review_20261214.md` | **Resolved 14 Dec (owner)**: trend-only (E-2) and R3/S3 (E-3) retained off by decision; slope direction withdrawn as superseded (E-4) | None |
| DX-04 | Analyser: trend ends in consolidation, consolidation first (P1), holds to the 100 EMA. Plan row 14: "Retain; take into Priority 2" | as DX-03 | Approved, not enabled. Partly overlapping with ST-1/ST-2 (MI-12, on hold) and the M5 simplification assessment | 15 Dec (`market_analyser_simplification_investigation_20261215.md`): AN-2 deferred, AN-3 (both variants) rejected, AN-1 the pending P-2/PEC decision retained; the remaining 9 Dec proposals S-B/S-C/S-D closed as not pursued, S-E answered by C-1 + RT-1. **DX-04 stays off; not reopened.** Earlier: decide with the M5 assessment (S-A..S-E); assessment 14 Dec: `analyser_completion_dx04_dx12_20261214.md` (recommends `ANALYSER_SLOW_TREND=on` only; awaits the owner); 14 Dec: the owner approved only `ANALYSER_SLOW_TREND`; the recommendation to record these three as retained off by decision has **not** been decided |
| DX-05 | ~~Entry filters off: RSI stretch, rule 3, hourly context~~ | `dx03_dx05_entry_controls_review_20261214.md` | **Resolved 14 Dec (owner)**: rule 3 restored (E-1, RST-02); RSI stretch and the trend-day exemption retained off (E-5); hourly context withdrawn as superseded (E-6) | None (rule 3 O UNVERIFIED until a live decision) |
| DX-06 | Eight dead `.env` lines show "on" for features that do not exist in the running code | section 3.9 | Configuration misleading, no trading effect | O-3, P1-D7. AN-4 (owner, 15 Dec: development templates only, production `.env` untouched): checked at `5b5019e`: none of the eight lines is in any tracked template (`.env.example` already clean) and no code reads them; nothing to remove. The lines remain only in production `.env` |
| DX-07 | `config/switches.py` docstring and parts of `docs/SETTINGS.md` say "ON if left out" for 13 switches (PULLBACK_ENTRY, HOURLY_CONTEXT, RSI_STRETCH, TREND_DAY_RSI_OFF, EMERGING_LADDER, COUNTER_TREND_*, TREND_ENDS_IN_CONSOLIDATION …). The code default has been **off** since the 6 Dec restoration (`OPTIONAL`). The `trade_manager/manager.py` docstring also says the ladder is "on if left out" | code vs docs | Documentation does not reflect code; no effect today, because every one of these has an explicit `.env` line | Approve a documentation-only correction at the next code change |
| DX-08 | Stale code comments: "most at once (5)" in `safety/rules.py` and `counts_towards_most_at_once` (setting is 7 since 13 Dec); `closed_on_level_rejection` says "the range trade only" but the code also closes the Bollinger bounce 5m; the trade manager's docstring says the range trade half-closes (50%) at the opposite band, but `range_trade.close_percent_at_opposite_band` is 100 (full close, as live) | code | Documentation does not reflect code | As DX-07 |
| DX-09 | The dashboard process runs `810ce30` code (started 11 Dec); production trading runs `6fb56da` (since 14 Dec 20:36). It does not know the LSR/Momentum switches or the STP zone-entry status. **UNVERIFIED**: the dashboard was not inspected in a browser | `ps`, `git diff` | Deployment drift (display only) | Dashboard restart is the owner's |
| DX-10 | Phase 5/6 structural management (M-2..M-5, X-1 management, X-2): **implementation defect D-MI-1**. Live, `_structure(now)` looks the context up with the wall-clock time; `published_before` keys by exact candle start, so it always gets None and returns silently. No structure action since 8 Dec 22:02 (12 premise trades; 1 missed M-4: 14 Dec 08:51 level reversal at 14:15). RT-2 edge entry: still no live case **Fix built (owner's approval, 14 Dec): AutoBot branch `fix-d-mi-1-structure-context-20261214` commit `93b3b98` on `6fb56da`. The context is read at the candle end (floor_5m), and a missing context now warns. 7 regression tests with real arrival times (4 fail on 6fb56da). Full suite: 3,869 passed, 6 skipped. NOT deployed; awaiting the owner's authorisation.** **DEPLOYED 15 Dec 08:05:57 UTC (PID 2228241, `93b3b98`; record `deployment_record_d_mi_1_20261215.md`). Lookup path confirmed; live structural action UNVERIFIED (no premise trade open since).** | `dx10_phase5_phase6_management_investigation_20261214.md` | **Implementation defect** (enabled, disconnected) | Fix C-1 (+ C-2 warning) awaits the owner's approval |
| DX-11 | STP structural executor defects D1–D12: the redesign (ND-02) is **deployed** (DEP-STPZ, 14 Dec 20:36). Whether it resolves them in live trading is **UNVERIFIED** until live zone-entry trades on DEMO (OD-Z9: legacy kept until then) | `stp_executor_defect_register_20261214.md`, `d146510`, `deployment_record_stp_zone_entry_20261214.md` | Deployed, not yet demonstrated | Review after the first live zone entries |
| DX-12 | Slow trend ST-1/ST-2: **activated 14 Dec 20:54:58 (ACT-ST)** after the analyser completion assessment | MI-12 | **Resolved** (enabled); live operation UNVERIFIED | Review live records (assessment §7 item 5) |
| DX-13 | `PLANNER_OBSERVE` is named "observe only", but STP structural trades from the planner's output | `config/switches.py` | Naming only | None |
| DX-14 | **The live broker account ID is published in the PUBLIC reports repository.** The exact value of `IG_ACCOUNT_ID` in the live `.env` appears in 4 files (8 places): `2026-09-27_bb_scalp_2wk/dealing_rules.json`, `2026-09-27_bb_scalp_2wk/report.md`, `rest_burn_storage_20260827.md`, `test_isolation_telegram_rest_allowance_20260827.md`. The README says account numbers are rendered `ACCT-1` | credential scan (section 8) | Credential-class exposure (an account identifier, not a password). It is also in git history, so editing the files alone would not remove it | Scrub the files and rewrite the history, or accept. Nothing was changed by this check |
| DX-15 | **Real broker deal IDs (`DIAAAA…`) are published in 34 files of the PUBLIC repository**, although the README says deal IDs are pseudonymised (`DEAL-01…`) | credential scan (section 8) | Broker identifiers, not credentials | Decide whether to pseudonymise |
| DX-16 | `best_pips` is null on 6 closed trades, all closed by hand by the owner on 9–10 Nov | section 2.2 | Data gap on owner closes only; those trades are outside the bot's results anyway | None required |
| DX-17 | Exhaustion P-1/P-2 (15 Dec): (1) are weekly R1/S1 "significant weekly S/R" for P-1 (built: yes; decides 14 Dec 19:25/19:38); (2) P-1's trade-off (refuses R1/round-number restarts that started real moves: 23 Nov 10:57 state, 8 Dec slow trend); (3) confirm P-2 = ST-2 for proved trends only | `exhaustion_p1_p2_implementation_20261215.md` sections 6, 9 | Open owner decisions | Recommended: P-2 only; P-1 off pending (1)-(2) |

Nothing was found where a superseded decision is still being enforced, or a superseding decision is not in force.
The STP authority / C2 switch-off (PD-03) and P-STP-IND are both correctly reflected in the code and configuration.

## 6. Historical testing integrity (no test was re-run for this file)

| ID | Defect | Affected results | Correction | Conclusions still valid? |
|---|---|---|---|---|
| HT-01 | **Duplicate EMA pullback trades** (no "one try per strategy, direction and candle") | The original Step 3 total +1,518.8 (152 trades) included 22 duplicates worth +389.1 | `ea9bc81` (one try per candle); Step 3 re-run as A = `567943c` (+1,136.0 on 25 Oct–13 Nov) | Pre-`ea9bc81` Step 3 totals are invalid. The A/B/C restoration comparison (6 Dec) used the corrected engine |
| HT-02 | Regression harness week loop never ends when a replay window spans a weekend (`run.py:58`) | 1 Dec production stall (19:00–19:17) while a replay ran; no result affected | Replays only while the market is closed; single-week windows | Operational rule stands: no memory-heavy replays during market hours |
| HT-03 | Sandbox reuse after a killed replay reads back old paper orders | 3 Dec first "off" re-run (44 trades instead of 57) | Rebuild the sandbox before every re-run | The 3 Dec opposite-position results used the clean re-run (57/57) and stand |
| HT-04 | Pivot replay defect 1: the EMA pullback hourly reader was read once, cut at the week's open (0 EMA pullbacks) | Pivot-trend replay interim `e09bd83` | Fixed (`ad0f4e0`, report `8fe8066`; `e09bd83` marked superseded) | Older harnesses had future candles available but did not consume them on the checked week |
| HT-05 | Pivot replay defect 2: snapshots used vendor-archive candles before 25 Oct and daily candles back to 2024, giving different planner zones | All earlier `out/`, `out2/` totals of that harness | `snap_prod` (production files verbatim) | Earlier totals of that harness are invalid |
| HT-06 | Live profit-lock chronology: a finished candle re-checked a lock armed mid-candle, so closes landed at candle end, above the lock level | Live closes 3 Dec 03:42, 10 Dec 13:36, 14:30, 14:32; replays that model the lock on candles | `7adc4a7`, live 14 Dec 08:39 | Live results before 14 Dec include this behaviour |
| HT-07 | STP standalone baseline: a weekend duplicate and a publication look-ahead (fills at the publication candle's open) | First baseline `4c81c43` | Revised `b00c72b` (journal −83.1 on 86) | Revised figures stand |
| HT-08 | STP replay R1: traded a recommendation whose INVALIDATED was back-dated during the 30 Nov outage | −7.9 of the replay's −83.1 | Identified by the independent check `81d59ff` (−78.6 on 85) | Conclusion (no standalone edge) unchanged |
| HT-09 | Planner COMPLETED status is not a trading outcome (3-pip touch, no stop): 58 COMPLETED, 30 verified | Any accuracy claim based on COMPLETED | Executable-price, stop-first sequencing (`81d59ff`, `75780ae`) | Claims of STP accuracy from COMPLETED counts are invalid |
| HT-10 | Prices before 25 Oct 2026 are IG mid plus a typical spread table, not genuine bid/ask. The 2024–Feb 2026 history comes from vendor ticks, stamped in New York time | Every long replay and research run before 25 Oct | Stated in each report since | Results must say "vendor prices close to IG". The tick-clock question (D-00) for the LSR/Momentum research is **unresolved** |
| HT-11 | `planner/__main__.py` loaded settings without switches, so it always built the single tracker | Stage A, 25 Nov, before 09:14 | `fc4db27` | – |
| HT-12 | Owner rule (16 Nov, CF-05): replays only check code on named trades; the live demo is the judge. Several briefs asked for totals explicitly (23 Nov, 4–6 Dec, 12–13 Dec) | – | – | Replay totals are evidence only where the owner asked for them |

## 7. Could not be verified

- Whether configuration R (6 Dec) was meant to switch off the controls the restoration plan marked "Retain"
  (DX-01..DX-05). The owner chose R over R2. No record shows a per-row decision.
- Whether Phase 5/6 management, Phase 6 X-2 and the RT-2 edge entry have acted live (DX-10).
- The dashboard's current display (DX-09).
- The rationale for `EMA_PULLBACK_SLOPE_DIRECTION` being off: not in the restoration plan's table.
- The approval record for the 13 Dec "most at once 5 → 7". It is recorded in the commit message of `f8760c0`
  ("owner, 13 December 2026") and in the deployment addendum `0559a0b`; the owner's own message was not read.
- The full set of switch values held in the running process's memory: no log line lists them, and `/proc` shows
  none because the app reads `.env` itself (section 2.1).
- Rationales for the 7–16 Nov design decisions. They are cited by date from the code and `docs/SETTINGS.md`; the
  original conversations were not re-read.

## 8. Credential scan (check 3, 14 Dec 2026)

**Scope:**
- this matrix and every file changed in this commit (only `autobot_functional_configuration_matrix.md`);
- the decision register as last changed (`ae7e7ef`);
- all 530 files tracked in the reports repository at `ae7e7ef`. **The repository is public.**

**What was searched for:**
- **Exact values** of every credential in the live `.env`, matched in memory and never printed: `IG_USERNAME`,
  `IG_PASSWORD`, `IG_API_KEY`, `IG_ACCOUNT_ID`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `FINNHUB_API_KEY`,
  `DASHBOARD_PASSWORD`, `DASHBOARD_SECRET_KEY`.
- **Patterns:**
  - assignments of password, passwd, api key, secret key, access token, bot token or auth token;
  - broker session headers (`CST`, `X-SECURITY-TOKEN`);
  - Telegram bot tokens;
  - private key blocks;
  - GitHub tokens (`gh?_…`);
  - AWS access keys;
  - broker deal IDs (`DIAAAA…`) and deal references;
  - broker account-ID forms;
  - e-mail addresses.

**Result:**

| Finding | Files | Assessment |
|---|---|---|
| Exact live broker account ID | `2026-09-27_bb_scalp_2wk/dealing_rules.json`, `2026-09-27_bb_scalp_2wk/report.md`, `rest_burn_storage_20260827.md`, `test_isolation_telegram_rest_allowance_20260827.md` | **Credential-class exposure: DX-14** |
| Real broker deal IDs | 34 files (Aug–Dec 2026 reports, CSV/JSONL data and two scripts), including `production_recovery_half_close_crash_20261209.md`, `stp_10dec_reconciliation_and_halves_20261211.md`, `stp_structural_buy_review_20261209.md`, `stp_structural_sell_loss_20261209.md`, `host_161_bb_bounce_s_deal_reference_20260929.csv`, `ladder_real_fires_20260822/ladder_fires.jsonl` and `tm_v2/*.jsonl` | Identifiers, not credentials: DX-15 |
| No password, API key, token, chat ID, private key or session header value found | – | The two "assignment" matches are code references to environment-variable names (`dashboard_hosting_for_new_bot_20261108.md`, `master_phase16_closeout_20260924.md`). They are false positives |
| E-mail addresses | `post_restart_20260822_88f075d/REPORT.md` (git hosting address), `name_scrub_t0b_2026-07-30.md` and `public_scrub_session_2026-07-30.md` (`.local` placeholder) | Not credentials; no personal address |
| This matrix and the register | – | **Clean.** In this matrix the deal id in the quoted trade record is `[REDACTED]`. The credential table shows names only |

Values were never printed or written anywhere. No file other than this matrix was changed.

## 9. O-column changes (check 4, 14 Dec 2026)

Rule (owner, review of `ae7e7ef`): an enabled capability with no live action shown in the records is marked
UNVERIFIED, never Y or (Y). Rows changed, before → after:

| Row | Before | After |
|---|---|---|
| SF-01 | (Y) | UNVERIFIED (the pause switch was never engaged; no "pause switch" decision 8–14 Dec) |
| SF-04 | Y | UNVERIFIED (the total was never reached; no "most at once" refusal 8–14 Dec) |
| SF-05 | (Y) | UNVERIFIED (no size, risk or funds refusal 8–14 Dec) |
| SF-06 | (Y) | UNVERIFIED (no rule 9 refusal 8–14 Dec) |
| SF-10 | Y | UNVERIFIED (a non-check; no record can show it) |
| MI-05 | (Y)? No structural half-close/close action found in trade-manager records 8–14 Dec; forensic §3.6 shows a level-reversal premise recorded 14 Dec | UNVERIFIED (no structural half close, close or break-even in the trade-manager records 8–14 Dec) |
| MI-06 | Y (admission: 2 records with the 4-hour journey); X-2 (Y)? | UNVERIFIED (no X-1 refusal and no X-2 break-even in the records 8–14 Dec) |
| MI-07 | Y | UNVERIFIED (no record shows a rejection strategy admitted in RANGING by the edge rule instead of the state table) |
| MI-08 | ? (no "edge entry" record found) | UNVERIFIED (no edge-entry order 8–14 Dec) |
| STP-06 | Y | UNVERIFIED (no bid-reached market close of an STP SELL found since 10 Dec 10:29) |
| STP-07 | (Y) | UNVERIFIED (no single-target break-even move identified) |
| STP-09 | Y | UNVERIFIED (dashboard not inspected; not in the trading records) |
| ENT-16 | Y | UNVERIFIED (no direction-rule refusal 8–14 Dec) |
| MG-03 | (Y) | UNVERIFIED (no lock has armed since 14 Dec 08:39) |
| MG-08 | (Y)? | UNVERIFIED (as MI-05, MI-06) |
| MG-12 | ? | UNVERIFIED (no pre-news close 8–14 Dec) |
| MG-16 | (Y) | UNVERIFIED (no restart with a half-closed trade since the fix; 0 trades taken over on 14 Dec) |
| HN-02 | on | on (O: UNVERIFIED: no big-news refusal 8–14 Dec) |

Kept as Y, with live evidence in the records 8–14 Dec:
- ST-01..05 and ST-11..13 (trades);
- SF-02 (49 "outside the trading hours" and 203 "switch off" refusals);
- SF-03 (24 per-strategy limit refusals);
- MI-00..04 (state changes; context logged; journey and regime refusals);
- MI-09 ("rejection line" band in 5 records);
- MI-11 (226 continuation ideas after 9 Dec 09:38, none refused by the regime; evidence text added, value unchanged);
- STP-01..03 and 08;
- MG-01, 02, 06, 09, 10, 11, 13, 14 and 15.

## 10. Change log

| Date | Change | By |
|---|---|---|
| 14 Dec 2026 | Created. Reconciled against `f8760c0` / PID 2175679 | Claude (owner's brief, 14 Dec) |
| 14 Dec 2026 | Owner's review of `ae7e7ef`, checks 1–4: section 2.1 (running settings vs `.env`), 2.2 (trade records), 8 (credential scan), 9 (O-column changes). Section 2, "Last reconciled", DX-14..DX-16 and section 7 updated. MI-06's earlier "2 records" claim was a loose text match, now UNVERIFIED. Read-only; no code, setting or service changed | Claude (owner's review, 14 Dec) |
| 14 Dec 2026 | **RST-01** (owner's approval): `OPPOSITE_POSITION_RULE` off → all (LSR and Momentum included; D-22 resolved; STP structural exemption kept), `EMERGING_LADDER` off → on (applicability unchanged). `.env` backup `.env.bak-20261214-rule12-ladder`; only these two lines changed; code `f8760c0` unchanged; owner restart 20:09:26 UTC (PID 2214063); verified: DEMO, 2 open trades found at IG and taken over with their state, Trading ON, no errors. SF-09, MG-07, ST-05, ST-12, ND-08, section 4 rows, DX-01, DX-02, section 2 updated. O column of both: UNVERIFIED until live action | Claude (owner's restart) |
| 14 Dec 2026 | **DEP-STPZ** (owner's approval): code `f8760c0` → `6fb56da` (STP zone entry, OD-Z1..Z9); `.env` + `STP_STRUCTURAL_ZONE_ENTRY=on`, `STP_EXACT_DESTINATION=on`, `STP_ZONE_ENTRY_VISIT_DEPARTURE=on`, `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION=on`, `STP_MINIMUM_ZONE_WIDTH=off`; everything else unchanged (RST-01 preserved). Backup `.env.bak-20261214-pre-stp-zone-entry`, tag `pre-deploy-stp-zone-entry-20261214`. Owner restart 20:36:49 UTC (PID 2214924). Verified: commit, configuration, zone executor started, legacy executor not built, exemptions, DEMO, trading on, no errors. The breakout was closed at the broker at 20:32:06 (SYSTEM channel, recorded as the owner's), before the restart. Section 2, ST-11, STP-10..14 (new), ND-02, DX-09, DX-11 updated; all new rows O = UNVERIFIED | Claude (owner's restart) |
| 14 Dec 2026 | Analyser completion assessment for DX-04/DX-12 (`analyser_completion_dx04_dx12_20261214.md`), read-only; pointer added to DX-04 and DX-12. No status change | Claude |
| 14 Dec 2026 | **ACT-ST** (owner's approval): `.env` + `ANALYSER_SLOW_TREND=on`, everything else unchanged (RST-01, DEP-STPZ, DX-04 controls off). Backup `.env.bak-20261214-pre-slow-trend`. Owner restart 20:54:58 UTC (PID 2215892). Verified: commit, configuration, DEMO, trading on, no errors, ST reasons in the analyser's replay of today. Section 2, MI-12, DX-12, DX-04 updated; MI-12 O = UNVERIFIED | Claude (owner's restart) |
| 14 Dec 2026 | DX-10 investigation (`dx10_phase5_phase6_management_investigation_20261214.md`), read-only: DX-10 reclassified as implementation defect D-MI-1; MI-05, MI-06, MG-08 O notes updated. No production change | Claude |
| 14 Dec 2026 | DX-03/DX-05 review (`dx03_dx05_entry_controls_review_20261214.md`), read-only: recommends restoring rule 3, withdrawing slope direction and hourly context, retaining trend-only, R3/S3 and RSI disabled; decisions E-1..E-6 await the owner. No status change | Claude |
| 14 Dec 2026 | **RST-02 / E-1..E-6** (owner): `.env` `COUNTER_TREND_TIRING`, `COUNTER_TREND_EMERGING`, `COUNTER_TREND_HOURLY_CONFIRMED` off → on (21:09:31); backup `.env.bak-20261214-pre-rule3`; E-2, E-3, E-5 retained off by decision; E-4, E-6 withdrawn as superseded (code kept). ENT-01, 03, 04, 06, 08, 09, 10, DX-03, DX-05 updated. Restart and section 2: see the deployment record | Claude |
| 14 Dec 2026 | D-MI-1 fix built (not deployed): branch `fix-d-mi-1-structure-context-20261214` `93b3b98` (on `6fb56da`); full suite 3,869 passed, 6 skipped (22:51 UTC). Production unchanged | Claude (owner's instruction) |
| 15 Dec 2026 | Momentum incident (07:00:12 sell at S1 on the UK labour release; as designed, D-18 (a) exemption), report `momentum_news_spike_incident_20261215.md`. Owner approved D-18 (b) no-opens for Momentum only (MN-1; no pre-news close; LSR unchanged): built on `momentum-news-no-opens-20261215`, not deployed. Entry-methodology investigation `momentum_entry_methodology_exhaustion_20261215.md`. Production unchanged | Claude (owner's instruction) |
| 15 Dec 2026 | **D-MI-1 DEPLOYED** (owner's authorisation): `/opt/autobot` `6fb56da` → `93b3b98` (08:05); undo tag `pre-deploy-d-mi-1-20261215`; `.env` unchanged; owner restart 08:05:57 UTC (PID 2228241). Verified: DEMO, 2 open trades (Momentum, LSR) found at IG and taken over with saved state, Trading ON, 0 errors, all switches as before. Structural lookup path confirmed; O for MI-05/MI-06/MG-08 UNVERIFIED until a live "structure:" decision. Momentum news suite not interrupted | Claude (owner's instruction) |
| 15 Dec 2026 | *(Entered here, out of order, to avoid a concurrent edit of the rows below.)* STP recommendation generation investigation (`76f370f`, read-only). The owner approved **Bi** with a fixed published structure break; A and C not approved. Implemented on branch `stp-observed-extreme-20261215` `3480bdb`: switch `STP_OBSERVED_EXTREME_REFERENCE`, off. STP-15 and ND-12 added. Not merged, deployed or activated; production unchanged | Claude (owner's approval, 15 Dec) |
| 15 Dec 2026 | **MN-1 prepared** (owner's instruction): Momentum full suite stopped cleanly; `ecfaeca` cherry-picked onto `93b3b98` = `5b5019e`; combined diff reviewed (no unintended change); targeted tests 1,611 passed, 3 skipped; `/opt/autobot` `93b3b98` → `5b5019e` and `.env` + `MOMENTUM_NEWS_NO_OPENS=on` (08:53:06); undo tag `pre-deploy-momentum-news-20261215`, backup `.env.bak-20261215-pre-momentum-news`. Awaiting the owner's restart | Claude (owner's instruction) |
| 15 Dec 2026 | **MN-1 LIVE**: owner restart 08:54:37 UTC (PID 2229529) on `5b5019e`. Verified: DEMO, Trading ON, 0 errors, switch loaded (only change). Reconciled 0 at the broker = 0 in the bot: the Momentum sell closed by its trail 08:23:14 (−26.3) and the LSR sell at its broker stop 08:25:35 (−18.0), both before the restart. MN-1 and D-MI-1 live action UNVERIFIED | Claude (owner's instruction) |
| 15 Dec 2026 | **Roadmap decisions** (owner): profit retention (`profit_retention_investigation_20261215.md`): PR-2 approved and built (ND-13, not deployed), PR-2b deferred, P-3 (b)/(c)/(d) rejected, ST-02 corrected (the ladder did apply to the EMA pullback). Market Analyser (`market_analyser_simplification_investigation_20261215.md`): AN-1 retained (pending P-2/PEC), AN-2 deferred, AN-3 rejected, AN-4 nothing to remove (DX-06), AN-5 overnight ND-01 assessment scheduled 20:31 UTC (analyser-only, coordinated); 9 Dec S-B/S-C/S-D closed as not pursued. Production unchanged (`5b5019e`, PID 2229529) |
| 15 Dec 2026 | **Master architecture roadmap** (`autobot_master_architecture_roadmap.md`): owner approved O-2 (component ownership; one definition per timescale; no new classifier) and O-1 as recording only (ND-14 added: approved, not built). Production unchanged (`5b5019e`, PID 2229529) | Claude (owner's decision, 15 Dec) |
| 15 Dec 2026 | **Pause switch engaged 17:14:06 UTC** (owner: research, development and validation take priority over uninterrupted DEMO trading; suspend new entries, keep open positions managed). Rule 1 file created; `TRADING=on` and `.env` unchanged; no restart. SF-01 O → Y; section 2 master switch row. Research schedule brought forward (`autobot_master_architecture_roadmap.md` §8.2) | Claude (owner's instruction) |
| 15 Dec 2026 | **AN-5 done** (17:15–17:18 UTC, run inside another session's accelerated lane A): ND-01 one-way proof, analyser-only state replay over 7 weeks; report `an5_nd01_one_way_proof_assessment_20261215.md`. Parity exact; recommendation: keep ND-01 implemented, not deployed (owner decision AN-5-D1). No production change |
| 15 Dec 2026 | ND-14 (O-1) implemented: `251fd22` on branch `opportunity-recording-20261215`, switch off; full suite pending. Production unchanged | Claude |
| 15 Dec 2026 | Exhaustion decisions recorded (D-A (i), P-1, P-2 in principle, P-3 deferred, P-4 off, DX-04 unchanged, S-A..S-E deferred, P2 off). **P-1 and P-2 built, not deployed**: branch `analyser-exhaustion-p1-p2-20261215` (not committed: content = frozen patch sha256 aad098d8 (staged in the worktree)) (on `5b5019e`), switches off if left out; MI-17, MI-18, ND-10, DX-17 added. Full suite FAILED on 874f8d4: 3 of 4007 (1 from P-1's `structural_levels.py`, 2 from PR-2); targeted enabled-configuration tests all passed. Production unchanged (`5b5019e`, PID 2229529) | Claude (owner's brief) |
| 15 Dec 2026 | Integrated suite (874f8d4: P-2/PEC patch aad098d8 + PR-2 e1e62ab9 + Bi 3480bdb): 3 failed / 3998 passed / 6 skipped. P-1 `analyser/structural_levels.py` breaks the no-trading-part-uses-the-planner rule (1); PR-2 manager docstring names STP (2). PR-2 reports its 2 are fixed (UNVERIFIED here, no integrated re-run). Targeted enabled-configuration tests all PASS. Exhaustion branch not committed (hook not bypassed); MI-17..19, ND-10/11 updated. Nothing deployed | Claude (owner's brief) |
| 16 Dec 2026 | STP Bi verification (`stp_observed_extreme_verification_20261215.md`): structure break inside the zone is an approved-design limitation (9/159 live recs already); dashboard needs no change; integrated suite on `874f8d4` 3 failed / 3998 passed, none from Bi; PR-2 rewording applied in the integration tree as `3281513`, targeted re-run 142 passed / 1 failed (the P-1 planner-boundary test only); three reference weeks, STP baseline 52 trades +42.6 DD 63.0 vs Bi 92 trades −57.5 DD 90.6, other strategies identical. ND-12 updated. Nothing merged, deployed or activated | Claude |
| 16 Dec 2026 | Owner: **Bi retained** (STP-15/ND-12; historical replay performance is no ground to abandon an approved feature). Projection programme: §11 and amendments A1–A3 approved (A1–A3 explicitly, evening of 15 Dec); recorded in the methodology and stage 1 reports. Nothing merged, deployed or activated | Claude (owner's instruction, 16 Dec) |
| 16 Dec 2026 | Owner: **option (a) approved** for P-1 (separate branch, retained OFF, not a withdrawal); **one-way proof (3-candle minimum + option B) and P-2/PEC to progress to deployment readiness**; four STP design questions to review (options only, no change). Stage 1 deployable tree being built (P-2/PEC without P-1 + one-way + PR-2 + Bi + O-1); final full suite and all-switches-on replay to run on that exact code. Nothing deployed | Claude (owner's instruction, 16 Dec) |
| 16 Dec 2026 | **Stage 1 deployment** (owner's approval): `a81e9ce` live 20:33:25 UTC (PID 17812), 7 switches on (MI-18, MI-19, MI-20 new, MG-18 new, STP-15, OB-04 new), P-1 retained off, pivot rule off; pause lifted 20:42:18 UTC after health checks. Section 2 rows and ND-01/10/12/13/14 updated | Claude (owner's decisions) |
| 18 Dec 2026 | **Production version reconciled** (owner, 18 Dec: "Update the deployment matrix to reflect the verified production version"; read-only check): section 2 rows and "Last reconciled" now show `efc7754` / PID 88452 (owner restart 06:15:51 UTC); the 17 Dec STP projection deployment (`411f1b7`, PID 60745 from 14:20:15, 6 switches) and the 18 Dec EMA integration (2 switches) entered as STP-16..21 and ST-02a/b, E = Y, O UNVERIFIED. No code, setting or service changed. Approved A–C admission corrections remain built, not deployed | Claude |
| 18 Dec 2026 | **STP sequential movement approved** (owner: "Approve ID-1 to ID-5; build after the queue and A–C deployment"): rows STP-22, STP-23 added (not built). Design `fa2786e`; earlier `a30379a`, `2799fea`. No code, setting or service changed | Claude |
| 19 Dec 2026 | **A–C deployment prepared (DEP-AC)** (owner, 18 Dec: "In addition to the approved deployment of A–C"): `/opt/autobot` detached at `e6e8fad` (was `efc7754`; undo tag `pre-deploy-admission-corrections-20261218` = `efc7754`, `.env` backup `~/backups-env-pre-admission-corrections-20261218.env`). Pre-deployment list (§0 rule 3): switches changed = the 4 new A–C switches, all `on`; **no approved control is switched off**; every other `.env` line unchanged; settings dry-run loads all 4 as on. Running process PID 88452 still runs `efc7754` until the owner's restart; section 2 is updated after it | Claude |
| 19 Dec 2026 | **A–C deployed and verified (DEP-AC)**: owner restarted `autobot-prices` (PID 145700, 11:10:45 UTC) on `e6e8fad`. Health checks (Claude, 11:25 UTC): store check 0 problems; broker login, order record ready; Trading ON 11:14:54, 0 open trades taken over (all 4 positions of the 18 Dec 16:50 broker check recorded closed by 20:30); price stream connected and subscribed; 0 errors/tracebacks in the log; dashboard up (API asks for authentication); the 2 defunct child processes are the same as under the previous process (not new). Activation, with the production `.env` on the 18 Dec candles: 06:10 breakout refused (A-3 AT BARRIER), 08:20 slow grind refused (A-1 RANGING), 06:10 level reversal buy refused (REJECTION_ARRIVED_REFUSAL), 08:00 level reversal sell refused at the kept limit 12800.6 (LEVEL_REVERSAL_CHASE_LIMIT_KEPT); EMA Pullback unchanged (not applied). Suites before commit: 4207 passed, 6 skipped. Not deployed (committed only, deployment not approved): tick routing, both-plans, broker-close `c31d3b9`, cadence `8c62d56`. Undo: tag `pre-deploy-admission-corrections-20261218` + `.env` backup | Claude |
| 23 Dec 2026 | **First direction only and planner-zone reversals built** (owner, 23 Dec): STP-24, ENT-17, ENT-18, ND-16 added; report `stp_first_direction_20261223.md`. Not deployed; no `.env`, setting or service changed. Other rows were not reconciled in this entry | Claude (owner's decision, 23 Dec) |
| 24 Dec 2026 | **v1.15 rebuild and multi-currency build recorded** (owner, 24 Dec): ND-17, ND-18 added. Nothing deployed or activated; no `.env`, setting or service changed. Other rows were not reconciled in this entry | Claude (owner's instruction, 24 Dec) |
