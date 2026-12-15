# Deployment record: Momentum big-news no-opens (MN-1) with D-MI-1, `5b5019e`, 15 December 2026

Server 167 (London), demo account. Owner's instruction, 15 Dec 2026: "Stop the current full regression suite cleanly.
Integrate the Momentum news restriction with production commit 93b3b98. Run targeted tests… Review the combined code
diff… If all checks pass, prepare for deployment with MOMENTUM_NEWS_NO_OPENS=on. Preserve all existing configuration
and functionality."

## 1. What is deployed

- **Commit `5b5019e`** (branch `deploy-d-mi-1-momentum-news-20261215`, pushed) = production `93b3b98` (D-MI-1, live
  since 08:05:57) + a cherry-pick of `ecfaeca` (branch `momentum-news-no-opens-20261215`, from `6fb56da`). The
  cherry-pick applied without conflicts.
- **Change:** `MOMENTUM_NEWS_NO_OPENS` (off if left out). With it on, the existing big-news no-new-trades window (15 min
  before to 30 min after a big release for the pair, using the existing news calendar) refuses a new **Momentum** trade
  in `strategies/common.py may_open`. That check is read by `safety.rules.decide` for every tick order, with the
  engine's calendar.
- **Not changed:**
  - Momentum stays in `NEWS_ALLOWED`, so an open Momentum trade is **not** closed before big news.
  - LSR is unchanged.
  - No other strategy is affected.
- **Decision:** MN-1, D-18 (b) no-opens only for Momentum (owner, 15 Dec). Incident:
  `momentum_news_spike_incident_20261215.md`.

## 2. Verification before deployment

| Check | Result |
|---|---|
| Full suite on `ecfaeca` | **Stopped cleanly on the owner's instruction** at about 9 % (no failures to that point). The process was gone, with no lock left and nothing committed by the hook. `ecfaeca` was then committed with `--no-verify`, as recorded in its message |
| Combined diff `93b3b98..5b5019e` | 5 files: `.env.example` (+2), `config/switches.py` (switch and docs), `docs/SETTINGS.md` (+1), `strategies/common.py` (the tick branch of `may_open`, +11/−2), the new test file. **No unintended change.** `NEWS_ALLOWED`, `closed_before_big_news`, the engine, the order sender and the D-MI-1 code are untouched |
| Targeted tests on `5b5019e` (Momentum, tick strategies, news gating, LSR, order admission and reconciliation, rule 12, configuration loading and documentation, strategies, D-MI-1 / regime management) | **1,611 passed, 3 skipped, 0 failed** (24 min 50 s). The skips are the research-parity tests, which need the research tick archive (not on this server). This change does not touch the detector or the exits |
| Real `.env` with the switch on | `read_switches`: no warnings, and the only difference is `momentum_news_no_opens` False → True. On the stored real calendar: Momentum at 07:00:12 refused ("in a big-news window: Unemployment Rate (MOMENTUM_NEWS_NO_OPENS)"); Momentum at 07:38 allowed; LSR at 07:00:12 allowed |

## 3. Deployment steps (08:53 UTC)

| Step | Result |
|---|---|
| Before | `/opt/autobot` detached at `93b3b98`, no tracked changes. Process 2228241 (from 08:05:57) |
| Undo tag | `pre-deploy-momentum-news-20261215` = `93b3b98`, pushed |
| `.env` backup | `.env.bak-20261215-pre-momentum-news` (mode 600) |
| Checkout | `git checkout --detach 5b5019e` |
| `.env` | Appended at 08:53:06: a comment and `MOMENTUM_NEWS_NO_OPENS=on`. `diff` shows only those lines; `read_switches` shows only this switch changed. Every other setting is preserved (RST-01, DEP-STPZ, ACT-ST, RST-02, D-MI-1) |
| Open positions | Not touched: Momentum sell 12818.2 and LSR sell 12829.6. Neither will be closed by this change |

## 4. Restart and verification

The owner restarted `autobot-prices`. New process **PID 2229529**, started **08:54:37 UTC** (NRestarts 0), HEAD `5b5019e`.

| Check | Evidence | Result |
|---|---|---|
| Health | Store check: 13,850 candles, 0 problems, 0 new gaps. States replayed: consolidation since 08:25. Market Context built 08:56:03. DEMO login (****G4CJ) 08:56:04. Tick strategies warmed up from 6,564 logged ticks. "Trading ON" 08:56:15. "Every tick to the engine: LSR, Momentum, STP zone entry". Stream connected 08:56:15. **0 ERROR/Traceback/CRITICAL lines.** `status.json` 08:56:27: trading on, not paused, no warnings | Healthy |
| Position reconciliation | **0 open at the broker, 0 in the bot.** No "found at IG" line; "0 open trade(s) taken over"; `status.json` lists no open trades. Both trades open at the preparation had closed **before** the restart, under PID 2228241 and unaffected by this change: Momentum `…2aedb84d` closed by its own 30-pip ratchet trail at 08:23:14 (12844.5, **−26.3 pips, −£263**); LSR `…f016d3a2` stopped at the broker at 08:25:35 (12847.6, **−18.0 pips, −£180**; the bot's own close then got "already closed", as designed) | Reconciled |
| Configuration | Loader: `momentum_news_no_opens` True. `read_switches`: only this switch differs from the backup. All other settings as before | Correct |
| Momentum news gate | Tested on the real calendar before deployment (section 2). **No big-news window remains today after 09:00 UTC**, so a live refusal cannot occur today | **Live action UNVERIFIED** until the next big-news window in Momentum's hours |
| D-MI-1 | Still in the code (`5b5019e` includes `93b3b98`). No premise trade open | Live action UNVERIFIED (unchanged) |

## 5. Rollback

- **Switch off only:** set `MOMENTUM_NEWS_NO_OPENS=off`, or restore `.env.bak-20261215-pre-momentum-news`, then
  restart.
- **Full rollback to D-MI-1 alone:** `git -C /opt/autobot checkout --detach pre-deploy-momentum-news-20261215`,
  restore `.env.bak-20261215-pre-momentum-news`, then restart.
