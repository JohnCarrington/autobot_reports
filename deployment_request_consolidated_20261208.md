# Consolidated deployment request: Phase 6, STP structural independence, range trading corrections RT-1 to RT-3

**For:** the owner's approval. **Nothing has been deployed.**
**Date:** Tuesday 8 December 2026.
**Replaces:** `deployment_request_phase6_20261208.md` (superseded, P6-DEP).

**What:**
1. **Phase 6**: exhaustion and reversal by confirmed structure (P6-D1 to P6-D6), behind `REGIME_EXHAUSTION`.
2. **STP structural independence** (P-STP-IND, superseding P4-Q1; confirmed for both sessions). **No switch: it takes
   effect with the code.**
3. **Range trading corrections RT-1 to RT-3** (RT-D1 to RT-D6), behind `RANGE_REGIME_TIMING`, `EDGE_ENTRY` and
   `EDGE_REACH`.

**Commit:** `f01367a` on branch `integration/phase6-rt` (pushed). It merges two branches, both built on production's
`7a19335`:
- `market-context-phase1` at `48dbe83`: Phase 6 `9fa2f58`, then P-STP-IND;
- `range-trading-corrections` at `5f97dbe`.

**Review:** both development sessions reviewed every resolved conflict.

**Tests on the merged commit:**
- full suite under the pre-commit check: **3,445 passed, 3 skipped** (77 min);
- combined targeted acceptance suite: **377 passed** (13 files: the consolidated, range-correction, regime
  admission, exhaustion and management tests, and the STP structural technical, functional and real-engine tests).

Every approved acceptance criterion passes: P6-FAC-1 to P6-FAC-7, RT-FAC-1 to RT-FAC-9, Phases 1 to 5, and the
P-STP-IND tests.

---

## 1. What changes in trading

### 1.1 STP structural independence (P-STP-IND), no switch

STP structural is independent of the Market Intelligence programme (Phases 1 to 6) and of RT-1 to RT-3:
- **Not applied to it:** no regime admission, no range-boundary or band restriction, no Phase 5 or 6 trade
  management, no range correction. Its ideas record "market regime at entry: not applied ...".
- **It keeps:** its own recommendation, rejection confirmation, entry zone, invalidation, stop, target and trade
  management, and the account-wide risk, news and trading-hours controls.
- **It gains no authority:** STP has no directional authority over any other strategy. `STP_AUTHORISES_ENTRIES` and
  C2 stay off.
- **Other strategies:** they stay subject to the approved rules.

**In production today**, under P4-Q1, the regime can refuse STP structural (as on Tuesday at 07:45 and 09:22).
After deployment it cannot. The only way back is the code undo (§5), since there is no switch.

### 1.2 Phase 6 (`REGIME_EXHAUSTION=on`)

- **The 4-hour journey** gets the hourly journey's confirmations: arrival with test counting, continuation through
  the zone, and rejection. Its destination map is re-planned at each 4-hour close. This replaces today's per-candle
  "arrived" reading, which flickers.
- **Admission** (outside a range). While the 4-hour journey is at its destination (arrived, or rejected while the
  rejected zone is not yet behind price):
  - continuation in its direction waits until it continues through;
  - a rejection strategy against it must be inside the Phase 4 band against that zone.

  The Phase 4 rules decide first.
- **Management:**
  - a journey trade with no hourly destination takes the 4-hour one: half close and break-even at arrival, close at
    its rejection;
  - a developing reversal against a journey trade in profit moves its stop to break-even once.
- **Limits:** it only tightens, through the existing confirmed paths. It has no predictive exhaustion rule (P6-D3).
- **Start-up:** the context's start-up pass takes about **45 s longer** over a full week (Friday: 128 s instead of
  84 s). This is before the broker login.

### 1.3 Range trading corrections

_Section written by the range-correction session (autobot-f7); its RT-specific post-deploy checks and undo are in §4 and §5._

Design: `range_trading_corrections_design_20261208.md`. Register: RT-D1 to RT-D6, RT-REQ, RT-STP, RT-OI-1, RT-O1 and RT-INT.
Built on `range-trading-corrections` at `5f97dbe`, from `7a19335`, and merged here.

#### Switches (.env, each off if left out, each needs REGIME_ADMISSION)

```
RANGE_REGIME_TIMING=on   # RT-1
EDGE_ENTRY=on            # RT-2
EDGE_REACH=on            # RT-3
```

All three off gives Phase 4 exactly. That was checked against production's own decision record for 8 Dec, 14:40 to 16:00.

#### What changes in trading with them on

Everything below applies only while the Market Context's regime is **RANGING**. Nothing changes in TREND, EMERGING, AT BARRIER, REVERSAL RISK, CORRECTION, UNKNOWN or with no context. Continuation strategies are unchanged everywhere. STP structural is never affected (P-STP-IND).

- **RT-1, RANGE_REGIME_TIMING.** For the rejection strategies (range trade, level reversal, both bounces, session sweep, New York open reversal), the 5-minute state table no longer refuses. The regime's edge rule (A-2) decides, and the 5-minute state is recorded in the idea as "timing only". Before this, range trade was allowed only in the 5-minute "ranging" state, about 0.8 h in the week to 8 Dec. Every A-2 refusal stays: a mid-range entry, the wrong edge, or chasing past the band.
- **RT-2, EDGE_ENTRY.** The range trade gets a second trigger, the edge entry. It fires at the open of the candle straight after the regime confirms an edge rejection (2 closes back beyond the rejection line): a buy after the bottom's rejection, a sell after the top's.
  - There is one per edge test, never after a gap. It is never sent late: if the live prices did not show it at the open, it is recorded as "not sent late".
  - Its band is checked at its **executable price**: the offer for a buy, the bid for a sell, spread included.
  - Every other check is unchanged: trading hours, risk, news, open positions, the trade manager. Its stop (12), take profit (100) and exits are the range trade's own.
  - The range trade's own Bollinger trigger is unchanged.
- **RT-3, EDGE_REACH.** This applies in RANGING only, not at journey destinations (RT-D3). When the first inner Major or Moderate zone lies within the edge's own reach (the edge zone's near side ∓ 3 pips), the band ends at the rejection line instead of at that zone. Before this, a band could be 1 pip wide, as at 8 Dec's top: inner zone 12997.9, top zone 12999.1. An entry past the rejection line is still refused as chasing.
- **Integration with Phase 6:** an idea that RT-3 admits is still subject to X-1 when REGIME_EXHAUSTION is on. X-1 never acts in RANGING, so this is a safety net only.

#### Acceptance (RT-FAC-1 to RT-FAC-9, approved RT-D5): all pass

Tests: `tests/technical/test_range_corrections.py` and `tests/functional/test_range_corrections_real_candles.py`, plus the merged tree's `test_consolidated_phase6_rt*`. The functional tests use the real stored candles of 4 to 8 Dec, production's 8 Dec switch values, paper mode and executable prices.

- **RT-FAC-1.** Tue 8 Dec, 15:10 bottom rejection: the range trade buy at the 15:15 open is admitted at **12986.7** (the offer; 12985.8 on the chart). The band ends at 12987.9. Through the real engine in paper mode it opens and fills at 12986.7 with a 12-pip stop, and its premise is an edge trade to 13010.5–13020.5.
- **RT-FAC-2.** Tue afternoon's six rejections give one edge entry each. 12:15 and 15:15 are admitted. 11:50, 12:00, 14:00 and 14:25 are refused as past the band at their executable prices.
  - Over 4 to 8 Dec there are 19 edge entries, 12 admitted. Each was verified independently from the raw candles and the context before the expectations were widened (owner's instruction): RANGING, the range's own edge zone, a touch, both confirming closes, the executable price inside the recomputed band, and one entry per edge test.
  - Engine outcome of the 12 admitted, in paper mode:
    - opened: Fri 12:25, Mon 09:45, Mon 14:15, Tue 08:20, 12:15 and 15:15;
    - refused by trading hours: Fri 01:40, 02:20 and Tue 02:30, 03:55, 05:35;
    - not opened through the trade manager's existing rejection-setup check: Mon 11:35.
- **RT-FAC-3.** The Tue 14:40 range trade sell at 12996.8 is admitted under RT-3 (the band ends at the rejection line 12996.1). The 14:45 to 15:00 sells and the 15:40 to 15:55 bounce buys stay refused, the buys also at executable prices.
- **RT-FAC-4 (P-STP-IND).** The Tue 07:45 level reversal sell is refused as chasing, at chart 12991 and executable 12990.8. The Tue 07:45 STP structural sell and the 09:22 STP structural buy get no regime or RT reason ("not applied") with every Market Intelligence and RT switch on.
- **RT-FAC-5 and RT-FAC-6.** Every Phase 4 entry of 4 to 8 Dec keeps its approved result. With RT on and off, every idea outside RANGING, and every continuation idea, has the same verdict and reasons. This was checked over Fri 4 Dec and Mon 7 to Tue 8 Dec.
- **RT-FAC-7.** The state table applies unchanged with no context and in every regime but RANGING, and to continuation strategies in RANGING.
- **RT-FAC-8.** Also tested:
  - once per edge test;
  - none after a gap;
  - none on a test;
  - none outside RANGING;
  - buy at the offer and sell at the bid;
  - a spread taking the offer past the band is refused;
  - RT-3 adjacent and not adjacent, both ways;
  - nothing at AT BARRIER;
  - the edge entry is never sent late, while the range trade's own trigger is still sent at its candle's close.
- **RT-FAC-9.** All three off reproduces production's decisions exactly. Each switch off on its own:
  - EDGE_ENTRY off: no edge entries;
  - EDGE_REACH off: the 14:40 sell is refused at the inner zone;
  - RANGE_REGIME_TIMING off: the state table decides again, and only Mon 11:35 passes it, in the 5-minute "ranging" state.
- The RT branch's full suite: 3,400 passed, 3 skipped. RT-targeted tests: 174 passed.

#### Outstanding, not in this release

- **RT-OI-1.** Only the edge entry checks the band at its executable price. Every other strategy is checked at its chart (sell) entry price, as Phase 4 approved. The owner decided not to extend this at this stage.
  - Visible consequence: at Mon 7 Dec 13:15 the approved bounce 5m buy is admitted at chart 12987.1. An edge entry at the same moment would be refused at its offer of 12988.6.
- **RT-O1 (RT-D6, design only).** The range trade's 5-minute opposite-band exit can close an edge trade before its structural destination. In the paper replay the 15:15 buy closed at 13001.9 in the 15:55 candle, before the 13010.5 destination. This is unchanged in this release.

### 1.4 How the parts fit together

- **RT-3 and Phase 6:** RT-3 replaces only A-2's band reason. An idea it admits still goes through Phase 6's 4-hour
  destination check when `REGIME_EXHAUSTION` is on. X-1 does not act in RANGING (its approved design) and RT-3 acts
  only in RANGING, so this is a safeguard. Outside RANGING, RT-3 never acts and Phase 6's refusals stand. Both are
  tested.
- **More rejection ideas admitted at range edges:** with RT-1 on, the range trade's own Bollinger trigger and the bounce
  5m are no longer held back by the 5-minute state in RANGING. Expect more of their ideas admitted at the edges, in
  addition to the edge entries. The replay's trades opened on Tuesday 8 December included ordinary range trade and
  bounce 5m trades as well as edge entries.
- **Switches:** each is independent. With all four new switches off, the merged code behaves as production's
  Phases 1 to 5, except for P-STP-IND, which has no switch.

---

## 2. Production now

| Item | State |
|---|---|
| Checked | 8 Dec, 21:56 UTC |
| `/opt/autobot` | branch `deploy-23nov` at `7a19335`, no tracked changes |
| `autobot-prices` | active since 14:36:41 UTC, PID 1893656 |
| `.env` | `MARKET_CONTEXT=on`, `REGIME_ADMISSION=on`, `REGIME_MANAGEMENT=on`, `STRATEGY_STP_STRUCTURAL=on`, `STP_OPPORTUNITIES=on`, `STP_AUTHORISES_ENTRIES=off`. There are no `REGIME_EXHAUSTION`, `RANGE_REGIME_TIMING`, `EDGE_ENTRY` or `EDGE_REACH` lines, so all four are off |
| Open trades | None. One trade since the Phase 5 restart: an STP structural buy, opened 20:18:11, closed 20:30:05 by the end-of-day forced close. It recorded "no premise (its existing exits only)", as Phase 5 designs for STP structural. No Phase 5 structural action has happened live yet |

---

## 3. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:**
   - `/opt/autobot` still at `7a19335` with no tracked changes;
   - no other session's edits;
   - no open trade, or the owner's go-ahead with one open.
2. **Undo point:**
   - tag `pre-deploy-consolidated-20261208` at `7a19335`;
   - back up `.env` as `.env.bak-20261208-consolidated`.
3. **Code:** move `deploy-23nov` to `f01367a`. It is a fast-forward: `f01367a` descends from `7a19335` through both
   branches. Then push it and the tag.
4. **`.env`:** add four lines, with comments:
   ```
   REGIME_EXHAUSTION=on
   RANGE_REGIME_TIMING=on
   EDGE_ENTRY=on
   EDGE_REACH=on
   ```
5. **Check before restart:**
   - the settings load with these four plus `MARKET_CONTEXT`, `REGIME_ADMISSION` and `REGIME_MANAGEMENT` on, and
     `STP_AUTHORISES_ENTRIES` off;
   - the `.env` diff against the backup is exactly those lines and their comments.
6. **Owner restarts `autobot-prices`.** The dashboard does not need a restart. Expect the stream and trading about
   45 s later than at the last restart.
7. **Post-deploy checks** (§4).

**When:** at the owner's choice; after the 20:30 UK close is quietest.

---

## 4. Post-deploy checks

| Check | Expect |
|---|---|
| Service | Active, new PID; no traceback or warning; the context's start-up line, then the broker login |
| Switches | The four new switches on, as loaded by the running service |
| Context | `current.json` updated each candle. Its `h4_journey` has a `status` (UNDER WAY / ARRIVED / REJECTED). The live context equals the one worked out from the stored candles |
| STP structural | Its ideas read "market regime at entry: not applied ...", with no RT-1 step and no RT-3 text. Its own exits act as before; it gets no premise and no "structure:" decision |
| Phase 6 | A refusal starts "4-hour journey: ...". An action is "structure: arrival ... (no hourly destination)" or "structure: developing reversal ...", confirmed by IG |
| RT-1 | The first idea in RANGING from a rejection strategy reads "5-minute state ...: timing only; ... (RT-1, RANGE_REGIME_TIMING)", with no "analyser's state ... does not allow" reason |
| RT-2 | The first edge entry is a range trade idea with `edge_entry: true`, at the open of the candle straight after a "rejected" edge event. Its `executable_price` is that candle's offer (buy) or bid (sell), and there is one per rejection. If admitted and within hours: sent at the open, filled about the executable price. If not seen live at the open: "not sent late", and no order. Outside 06:00–20:30 an edge entry is refused by the order sender's trading hours ("safety refused"), as for any strategy; this is expected overnight (e.g. Tue 02:30, 03:55 and 05:35 in the replay) |
| RT-3 | "the band ends at the rejection line ... (RT-3)" appears only when the inner zone lies within the reach. Entries past the line are refused as chasing |
| Outside RANGING | No RT text. The 5-minute state reasons appear as before |
| Unchanged | Existing exits; Phase 4 and 5 decisions for the other strategies |

I will report each check, and then the first live case of each: an STP structural idea, a Phase 6 refusal or action,
an RT-1 idea, an edge entry, and an RT-3 band.

---

## 5. Undo

| Need | How | Restart |
|---|---|---|
| Stop Phase 6 | `REGIME_EXHAUSTION=off` | owner |
| Stop one range correction | its switch off (`RANGE_REGIME_TIMING`, `EDGE_ENTRY` or `EDGE_REACH`); each is independent | owner |
| Back to production's code (P4-Q1 for STP structural again) | `git checkout pre-deploy-consolidated-20261208` and restore `.env.bak-20261208-consolidated` | owner |

The saved state and records keep their formats: the new keys appear only in ideas, and in a trade's premise when
Phase 6 is on.

---

## 6. Approval asked

Deploy `f01367a` to `/opt/autobot` by steps 1–5, adding `REGIME_EXHAUSTION=on`, `RANGE_REGIME_TIMING=on`,
`EDGE_ENTRY=on` and `EDGE_REACH=on` to `.env`, for the owner to restart `autobot-prices`.

---

## 7. Deployed (8 December 2026)

**Approved by the owner, 8 December 2026. LIVE since 22:02:49 UTC** (`autobot-prices` PID 1906008, restarted by the
owner). **Development frozen** after verification (owner, 8 December 2026).

| Item | Result |
|---|---|
| Commit | `/opt/autobot` branch `deploy-23nov` fast-forwarded `7a19335` → **`f01367a`**, pushed |
| Undo point | Tag `pre-deploy-consolidated-20261208` at `7a19335` (pushed); `.env.bak-20261208-consolidated` |
| `.env` | Against the backup: exactly four lines added, with their comments: `REGIME_EXHAUSTION=on`, `RANGE_REGIME_TIMING=on`, `EDGE_ENTRY=on`, `EDGE_REACH=on`. Every existing setting is unchanged |

### Post-deploy checks

| Check | Result |
|---|---|
| Service health | **Pass.** Active, new PID 1906008, started at 22:02:49 from `/opt/autobot` at `f01367a`. No traceback or error. The store check at start-up found 0 problems and 0 new gaps |
| IG connectivity | **Pass.** Logged in at 22:04:47 (IG demo account; the default account unchanged). Order record ready. Price stream connected at 22:05:05 (WS-STREAMING), ticks and 5-minute subscribed |
| Trading readiness | **Pass.** "Trading ON: 0 open trade(s) taken over" at 22:05:04. The economic calendar was fetched |
| Start-up time | 112 s for the context's start-up pass (22:02:54 to 22:04:46). The first candle after the restart (22:00–22:05) is missing, as at earlier restarts: recorded as a gap, with a Telegram alert |
| Switches | **Pass.** As loaded from `.env`: `MARKET_CONTEXT`, `REGIME_ADMISSION`, `REGIME_MANAGEMENT`, `REGIME_EXHAUSTION`, `RANGE_REGIME_TIMING`, `EDGE_ENTRY` and `EDGE_REACH` on; `STP_AUTHORISES_ENTRIES` off; STP structural and STP opportunities on |
| Market context freshness | **Pass.** `current.json` was written at 22:10:01 for the candle ending 22:10, and is updated each candle |
| Market context accuracy | **Pass.** The live context equals the one worked out independently from the stored candles on every structural layer: daily, 4-hour, hourly, journey, regime, barriers, and the Phase 6 4-hour journey. The only difference is the 5-minute timing state, which the live analyser supplies and the stored-candle replay leaves empty |
| Phase 6 active | **Pass.** The 4-hour journey has a status: down, REJECTED at Major 12972.8–12981.6 (daily S1; 15:30, test 20). Regime AT BARRIER (up) since 18:50 |
| STP structural independent | **Pass in code and configuration.** `INDEPENDENT_OF_MARKET_INTELLIGENCE = ("STP structural",)`; it is in neither regime group. STP structural, the planner, STP and the order sender are unchanged from `7a19335`. The planner and STP are publishing (`issued.jsonl` at 21:00, `current.json` at 22:15). There has been no STP structural idea since the restart; the first one will be checked for "market regime at entry: not applied" |
| Existing strategies under the approved rules | **Pass.** At 22:05, three Bollinger bounce 5m sells were refused by the 5-minute state (emerging trend). That is correct outside RANGING: RT-1 does not apply, and the regime adds no reason |
| Account-wide safety controls | **Pass, unchanged.** No change since `7a19335` to the order sender (trading hours, risk, retries), the settings file (`max_open_trades = 5`, `max_open_trades_per_strategy = 1`), the news or the market hours. The changed files are the analyser, `strategies/common.py`, the range trade, the replay, the trade manager (Phase 6 break-even) and the engine (RT-2's "not sent late") |
| Earlier today | Between the Phase 5 restart and this one, one STP structural buy opened at 20:18:11 and was closed at 20:30:05 by the end-of-day forced close. It recorded "no premise (its existing exits only)", as designed |

The first live case of each change will be reported when it happens: an STP structural idea ("not applied"), a
Phase 6 refusal or action, an RT-1 idea in RANGING, an edge entry, and an RT-3 band.
