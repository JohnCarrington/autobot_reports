# Deployment verification: trend strategies independent of the market regime (P-TREND-IND, C-1)

9 December 2026. Owner approved the deployment of commit 5f329da with `TREND_STRATEGIES_INDEPENDENT=on` (request: `deployment_request_trend_independent_20261209.md`, d14f512). ST-1/ST-2 is kept separate and has its own request.

## Deployment

| Step | Result |
|---|---|
| Undo tag | `pre-deploy-trend-independent-20261209` at f01367a, pushed |
| `.env` backup | `.env.bak-20261209-trend-independent` |
| Code | deploy-23nov fast-forwarded f01367a → 5f329da, pushed. 7 files changed, as in the request |
| `.env` | one change against the backup: `TREND_STRATEGIES_INDEPENDENT=on` with its comment |
| Restart | the owner restarted autobot-prices; new PID 1952438, started 09:35:21 UTC (old PID 1906008 stopped cleanly 09:35:22) |

**Safety check before the restart (09:05 UTC, confirmed independently by autobot-c1 at 09:15):**
- one open trade, the STP structural buy AB261209070745-68dc2060: half closed, stop at break-even, stop and take profit held at IG;
- no order in flight;
- no GBP or USD release before 13:00 UTC.

## Post-deployment checks

| Check | Result |
|---|---|
| Service | started; store check 0 problems, 0 new gaps; no gap since the last stored candle |
| IG | logged in (demo account ****G4CJ, already active) 09:37:44 |
| Order record | ready; the open STP trade found at IG and taken over, its saved best (21.6) restored |
| Trading | "Trading ON: 1 open trade(s) taken over" 09:38:08 |
| Price stream | connected 09:38:09; the 09:35 and 09:40 candles stored |
| Restart gap | none in the store: the 09:30 candle was stored before the stop, and the 09:35 one after |
| Switches (as the service loads them) | TREND_STRATEGIES_INDEPENDENT on; MARKET_CONTEXT, REGIME_ADMISSION, REGIME_MANAGEMENT, REGIME_EXHAUSTION, RANGE_REGIME_TIMING, EDGE_ENTRY, EDGE_REACH on; STP_AUTHORISES_ENTRIES off; STRATEGY_STP_STRUCTURAL on |
| Market Context | replayed at start-up (09:37:44); `current.json` written at 09:45:00 for the 09:40 candle |
| Strategy switches still apply | 09:40 Asian range breakout idea refused by "its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off" |
| Unchanged code | analyser, planner, prices, orders, safety and STP are identical to f01367a; the diff touches only the 7 files of 5f329da |

**Still to see in live trading** (these need the market to produce the event):
- the first slow grind, EMA pullback or breakout idea recording "not applied" for the market regime;
- a trend trade opening with no premise, and no structure decisions for it;
- a range or rejection idea still admitted or refused by the regime; STP structural still "not applied".

These will be reported in the end-of-day update to `trading_performance_review_20261209.md`.

## Rollback

- Quickest: set `TREND_STRATEGIES_INDEPENDENT=off` (or remove the line) and restart. Off is exactly the behaviour before.
- Full: check out `pre-deploy-trend-independent-20261209` and restore `.env.bak-20261209-trend-independent`, then restart.

## Next

ST-1/ST-2 (autobot-c1): merged onto 5f329da, combined regression suite running; separate deployment request for after today's 20:30 UK close, with its own switch `ANALYSER_SLOW_TREND`. Development freezes once both deployments are verified.
