# Deployment request: trend strategies independent of the market regime (P-TREND-IND, C-1)

9 December 2026. For the owner's approval. Nothing has been deployed.

## 1. What is deployed

| | |
|---|---|
| Commit | **5f329da** on branch `trend-strategies-independent` (pushed); its parent is the live f01367a |
| Production now | `/opt/autobot` on deploy-23nov at f01367a, service PID 1906008 (since 8 Dec 22:02:49 UTC) |
| Merge | deploy-23nov fast-forwards to 5f329da (checked); no conflicts |
| Configuration | one line added to `.env`: `TREND_STRATEGIES_INDEPENDENT=on`. Nothing else changes |
| Restart | the owner restarts autobot-prices (I have no sudo) |
| Rollback | tag `pre-deploy-trend-independent-20261209` at f01367a, plus `.env.bak-20261209-trend-independent`. Quickest rollback: set `TREND_STRATEGIES_INDEPENDENT=off` (or delete the line) and restart; off is exactly as today |

## 2. What changes in trading (switch on)

**Who:** slow grind, EMA pullback, breakout and Asian range breakout. Asian range breakout is switched off, so it is not trading.

**Entry:** the market regime no longer refuses them. That removes three refusals:
- Phase 4 A-1: "moves within the range are not a trend";
- Phase 4 A-3: "continuation waits until the journey continues through";
- Phase 6 X-1: the 4-hour destination.

Their ideas record "market regime at entry: not applied".

**Management:** they get no premise, so Phases 5 and 6 never act on them: no structural half close, break-even or close. They keep their own exits:
- their stop and take profit, the profit lock and the trail;
- EMA pullback's TP100 lock;
- the 20:30 close and the news handling.

**Unchanged:**
- their own entry rules;
- **the 5-minute state table (S-0)**: slow grind still opens only in a 5-minute "trend" in its direction;
- the direction rule and the strategy switches;
- the range and rejection strategies' admission and management, and RT-1 to RT-3;
- STP Structural (P-STP-IND);
- the Market Context;
- the order sender, the trading hours, risk, news and trade limits;
- the engine and the trade manager.

The code change is in `strategies/common.py` only: `trend_independent()` and two early returns. The rest is documents and tests. STP Structural's code, the planner, the order sender, the safety code and `analyser/` are unchanged from f01367a. The diff touches 7 files: `strategies/common.py`, `config/switches.py`, `docs/SETTINGS.md`, `docs/ANALYSER.md`, `.env.example` and the 2 new test files.

**What to expect:** the programme alone refused only 1 of 16 slow grind ideas on 8 December. Under S-0, slow grind will still trade only when the 5-minute state says "trend". The change mainly frees EMA pullback and breakout entries in ranges and at barriers, and stops structural management of trend trades. On 8 December it would have admitted four ideas:

| Idea | What followed |
|---|---|
| 12:30 slow grind sell | −12 first |
| 14:30 breakout buy | −12 first |
| 19:20 breakout buy | about 0 |
| 19:20 EMA pullback buy | about 0 |

This is one day and decides nothing.

## 3. Tests

| Suite | Result |
|---|---|
| Technical `test_trend_strategies_independent.py` | 73 passed |
| Functional `test_trend_strategies_independent_real_candles.py` (real candles, 8–9 Dec) | 6 passed |
| Related existing (Phases 4–6, RT, consolidated, settings documented) | 1,028 passed |
| **Full suite (pre-commit hook)** | **3,524 passed, 3 skipped**, 1 h 13 min |

What the tests check:
- **On:** every trend strategy, in every market situation, with every programme and range-correction switch on, gets no programme refusal and no premise.
- **Their own checks still apply.** Slow grind outside a 5-minute "trend", or against its direction, is still refused. The strategy switch and the direction rule still count.
- **Unchanged on:** the range and rejection strategies and STP give exactly the same answers with the switch on and off.
- **Off is as before:** the continuation refusals and the journey premise are given exactly as today.
- **Real candles, off:** the live refusals of 8 Dec are reproduced word for word (12:30 slow grind, 14:30 breakout, 19:20 breakout and EMA pullback), and so is the 03:05 EMA pullback's premise (destination Major 13027.6–13037.3).
- **Real candles, on:** none of them is refused or given a premise. The 14:45 level reversal sell keeps its refusal, and STP is unchanged.

No existing test needed amending, because the switch is off unless set.

## 4. Deployment steps (after approval)

1. Tag `pre-deploy-trend-independent-20261209` at f01367a. Back up `.env` to `.env.bak-20261209-trend-independent`.
2. In `/opt/autobot`: `git merge --ff-only 5f329da` on deploy-23nov, then push deploy-23nov and the tag.
3. Add to `.env`, with a comment: `TREND_STRATEGIES_INDEPENDENT=on`.
4. The owner restarts autobot-prices (about 2 minutes of start-up; one 5-minute candle gap, as at every restart).

## 5. Post-deployment checks

- **Service:** the service is healthy, IG is logged in (demo), the order record is ready, trading is on, and the price stream is connected.
- **Switches:** the new switch reads on; the other seven programme switches and every existing setting are as before (`.env` diff against the backup: one line); STP_AUTHORISES_ENTRIES is off.
- **Market Context:** it is still written each candle.
- **Trend strategies:**
  - the first trend idea records "not applied";
  - a trend trade opens with "no premise (its existing exits only)";
  - no structure decisions appear for it in the trade manager.
- **Rejection strategies:** they are still admitted or refused by the regime as before. STP Structural is still "not applied".
- **Unchanged files:** the safety, STP, planner and order files are unchanged against f01367a.

## 6. Records

- Register: P-TREND-IND (approved 9 Dec; reports 5003af8).
- Proposal: `trend_strategies_exemption_proposal_20261209.md`.
- Review: `trading_performance_review_20261209.md`.
- Coordination: autobot-c1 is building ST-1/ST-2 (`ANALYSER_SLOW_TREND`) separately on `analyser-slow-trend`. It does not overlap this change except for one line each in the switch documents. Each goes to you separately.
