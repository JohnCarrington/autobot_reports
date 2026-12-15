# Deployment record: D-MI-1 structural context lookup fix (`93b3b98`), 15 December 2026

Server 167 (London), demo account. Authorised by the owner on 15 Dec 2026: "Deploy 93b3b98 to production on server 167
immediately, ready for my restart… No other changes."

## 1. What is deployed

- **Commit `93b3b98`** (branch `fix-d-mi-1-structure-context-20261214`), one commit on top of production `6fb56da`. Its
  changes:
  - `trading/engine.py` `_structure`: the Market Context and the finished candle are read at the 5-minute mark
    (`floor_5m(now)`), not at the moment the candle arrived. A missing context for an open premise trade is logged as
    a warning, once until it is found again.
  - A new test file, `tests/functional/test_regime_management_live_context_20261214.py`.
- **Tests:** full suite on `93b3b98`, 3,869 passed and 6 skipped (14 Dec, 22:51 UTC). The 7 new tests use real arrival
  times; 4 of them fail on `6fb56da`.
- **Defect:** D-MI-1 (matrix DX-10; `dx10_phase5_phase6_management_investigation_20261214.md`). Phase 5/6 structural
  management never acted live.

## 2. Deployment steps (08:05 UTC)

| Step | Result |
|---|---|
| Before | `/opt/autobot` detached at `6fb56da`, no tracked changes. Process 2216900 (from 14 Dec 21:11:23) |
| Ancestry | `93b3b98` descends from `6fb56da`. Diff: 2 files (the engine and the new test) |
| Undo tag | `pre-deploy-d-mi-1-20261215` = `6fb56da`, pushed |
| `.env` | **Not changed** (md5 identical before and after). Copied to `.env.bak-20261215-pre-d-mi-1` (mode 600) as a precaution. `MARKET_CONTEXT`, `REGIME_MANAGEMENT`, `REGIME_EXHAUSTION` and `TREND_STRATEGIES_INDEPENDENT` stay on. All 14 Dec changes (RST-01, DEP-STPZ, ACT-ST, RST-02) are kept |
| Open-position state | `data/trade_manager/GBPUSD/open_trades.json` was not touched; a copy was kept outside production. Two trades were open: Momentum sell 12818.2 and LSR sell 12829.6. Both are tick strategies with no premise, so structural management does not apply to them |
| Checkout | `git checkout --detach 93b3b98`. Import check: the new `_structure` is loaded from the checkout |
| Momentum news suite | Not interrupted: it runs in its own worktree (`momentum-news-no-opens-20261215`) |

## 3. Restart and verification

The owner restarted `autobot-prices`. New process **PID 2228241**, started **08:05:57 UTC** (NRestarts 0), HEAD `93b3b98`.

| Check | Evidence | Result |
|---|---|---|
| Health | Store check at start-up: 13,841 candles, 0 problems, 0 new gaps. Analyser states replayed: trend (down, slow grind) since 06:55. Market Context built. Login to the same DEMO account (****G4CJ) at 08:07:21. "Trading ON" at 08:07:35. Stream connected 08:07:36. 5-minute candles storing (08:05 candle at 08:10:00). **0 ERROR/Traceback/CRITICAL lines** since the start. `status.json` (08:10:09): trading on, not paused, no warnings | Healthy |
| Position reconciliation | "Order record: found at IG" for both `AB261215070012-2aedb84d` (Momentum sell 12818.2) and `AB261215073803-f016d3a2` (LSR sell 12829.6). Saved bests restored (2.0 and 3.6 pips). "Tick strategies LSR, Momentum: warmed up from 12120 logged tick(s); 2 open trade(s) taken over". Stops unchanged (30 and 18) | Reconciled: 2 at the broker = 2 in the bot |
| Configuration | `.env` md5 unchanged. Loader: `MARKET_CONTEXT`, `REGIME_MANAGEMENT`, `REGIME_EXHAUSTION`, `TREND_STRATEGIES_INDEPENDENT`, rule 3 (all three), `EMERGING_LADDER`, `ANALYSER_SLOW_TREND`, STP zone entry and exact destination, LSR and Momentum on; `OPPOSITE_POSITION_RULE=all` | All 14 Dec changes preserved |
| Structural context lookup | The context is published per candle start. At 08:10:01 the context for the **08:05 candle** was written. The fixed engine asks at `floor_5m(arrival)` = 08:10:00, and `published_before` looks up 08:10 − 5 min = 08:05, the entry just published. The 7 regression tests with real arrival times passed in the full suite. 0 "no Market Context" warnings since the start | **Lookup path confirmed. Live action UNVERIFIED:** both open trades are tick strategies with no premise, so `_structure` stops before the lookup. The first live structural decision, or a warning, will come with the first premise trade (range trade or level reversal) |

The matrix O column for MI-05, MI-06 and MG-08 stays **UNVERIFIED** until a "structure:" decision is recorded live.

## 4. Rollback

1. `git -C /opt/autobot checkout --detach pre-deploy-d-mi-1-20261215`
2. Restart.

`.env` needs no change.
