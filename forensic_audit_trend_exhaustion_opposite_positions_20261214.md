# Forensic audit, 14 December 2026, 09:00–14:00 UK: unprotected profits and opposing positions

**Scope:** the owner's brief of 14 December 2026, covering two recurring problems:
1. failure to recognise trend exhaustion and protect profitable positions;
2. simultaneous opposing BUY and SELL positions.

**Method:** read only. No production change, no backtest, no new strategy, indicator or rule. UK time equals UTC in December, so all times below are UTC.

**Production audited:** `/opt/autobot` at **f8760c0**, live since 08:39:45 (PID 2175679), with the live `.env`.

**Sources:**
- `data/records/GBPUSD/trades.jsonl` and `decisions.jsonl`;
- `data/trade_manager/GBPUSD/open_trades.json`;
- `data/market_context/GBPUSD/context_changes.jsonl` and the STP planner journal;
- the 5-minute candles;
- the tick log `data/ticks/GBPUSD/2026-12-14.csv`, which holds every tick from 08:40:52.

All P&L is on the side the trade closes at: a SELL at the ask, a BUY at the bid. Trades still open are marked at the last tick at or before 14:00:00: bid 12882.3, ask 12883.8. Pips are at £10 a pip.

**Scripts:** `~/research/forensic_20261214/trades.py` and `counterfactual.py`.

## 1. Summary

**No new functionality is needed to explain today.** Every mechanism the owner has had built for these two problems exists in production code, but none could act today:
- **Switched off.**
  - The opposite-position rule (rule 12, Option A, approved and deployed 3 December).
  - Johnny's emerging-trend ladder (built 21 November).
  - Both were switched off on **6 December** by the "Restore Step 3" configuration **R**, which the owner chose over **R2**. R2 kept rule 12 on.
  - Neither was switched back on afterwards.
  - The LSR/Momentum readiness report of 13 December recorded rule 12 as "off live". The question of whether LSR and Momentum should be exempt if it is turned on (D-22) was left open.
- **Exempt by decision.** The EMA pullback and slow grind get no structural trade management, because TREND_STRATEGIES_INDEPENDENT (C-1, 9 December) exempts them. It made no difference today: the market regime never changed.
- **Never wired to exits.** The 5-minute analyser **did** recognise the trend running out of steam: "consolidation" at 10:15 and 13:25, then "emerging trend up" at 13:45. No exit in production reads the 5-minute state. Phase 3 made it "timing only", and Research 6 (4 December) found the end calls no better than chance, so nothing was built.
- **Exits by design.** The EMA pullback (stop 12, take profit 30) and the level reversal (take profit 20) have only a fixed stop and take profit. They have no lock, trail or break-even. The slow grind's lock (15/10) and the TP100 lock exist, but neither condition was met today.
- **Dropped by the owner.** SCALE_OUT_REVERSAL, TRAIL_NO_LOSS, LEVEL_STOPS and LR_ENTRY_NEAR_LEVEL are still set "on" in `.env`, but no code reads them. Their Stage 4 code was dropped with the owner's "first-build-plus" decision of 19 November.

**Financial impact in the window, at the 14:00 mark, not double-counted:**

| Cause | Mechanism | Status | Impact |
|---|---|---|---|
| Opposing positions | Rule 12 (OPPOSITE_POSITION_RULE) | switched off 6 Dec (R) | **+1.2 pips (£12)** directly. A further +2.8 (£28) through the knock-on effect on LSR's next signal, which is uncertain |
| Unprotected profit | Emerging ladder (EMERGING_LADDER) | switched off 6 Dec (R) | **+5.2 pips (£52)**: only the 11:21 EMA pullback qualified |
| Unprotected profit | 5-minute analyser exhaustion calls | detected, never wired to any exit | none by any existing mechanism. For scale only: closing every open sell at the 13:25 call (known 13:30) would have given +23.6 pips |
| Context, not one of the two problems | EMA_PULLBACK_ONE_AT_A_TIME | switched off 6 Dec (R) | +12.2 pips if it had been on. This replaces the ladder's +5.2, because the 11:21 trade would not have opened |

Profit given back in the window: **72.5 pips across five trades.** That is peak minus result, measured per trade, not a loss.

Window result:
- realised: −7.0 pips (+20.0 −12.0 −15.0);
- still open: +6.2 pips at the 14:00 mark;
- net: **−0.8 pips (−£8)**.

Four trades were still open at 14:00, so the final figures will change.

## 2. Chronology (every bot trade open between 09:00 and 14:00)

| Opened | Strategy | Side | Fill | Stop / TP | Analyser at open | Peak (time, analyser) | Worst | Exit | Result | Given back |
|---|---|---|---|---|---|---|---|---|---|---|
| 08:46:20 | slow grind | sell | 12890.6 | 12905.6 / 12870.6 | trend down, slow grind | +19.9 (11:53, trend down) | −5.0 | 11:55:18 TP at IG | **+20.0** | 0 |
| 08:47:24 | EMA pullback | sell | 12888.8 | 12900.8 / 12858.8 | trend down, slow grind | +19.6 (12:18:07, trend down) | −6.8 | open | +5.0 mark | 14.6 |
| 08:51:11 | level reversal | sell | 12886.4 | 12906.5 / 12866.4 | trend down, slow grind | +17.2 (12:18:07, trend down) | −9.2 | open | +2.6 mark | 14.6 |
| 09:35:03 | **LSR** | **buy** | 12883.5 | 12865.5 / none | trend down, slow grind | +10.6 (10:46:13, consolidation) | −15.8 | open | −1.2 mark | 11.8 |
| 11:21:17 | EMA pullback | sell | 12883.6 | 12895.6 / 12853.6 | **emerging trend down** | +14.4 (12:18:07, trend down) | −4.4 | open | −0.2 mark | 14.6 |
| 11:45:29 | EMA pullback | sell | 12874.1 | 12886.1 / 12844.1 | trend down, slow grind | +4.9 (12:18:07, trend down) | −11.7 | 13:52:20 stop at IG | **−12.0** | 16.9 |
| 12:18:04 | slow grind | sell | 12869.1 | 12884.1 / 12849.1 | trend down, slow grind | −0.1 (12:18:07) | −14.9 | 13:51:17 stop at IG | **−15.0** | 0 |

Before 09:00 there were three buys (range 06:15 and 07:45, Bollinger bounce 5m 06:35), all stopped at −12 by 07:53. They are outside the window.

No trade manager stop move, lock or close was recorded on any trade in the window (`open_trades.json`: `stop_moves: []` on all four open trades). STP had **no live opportunity** between 09:00 and 14:00, so Watch & Wait and STP Structural played no part.

**Analyser (5-minute) state changes:**

| Candle | State | Reason |
|---|---|---|
| 10:15 | consolidation | "the down trend ran out of steam": bands 13.4 pips wide, middle band −0.4 pips a candle |
| 10:30 | emerging trend down | |
| 10:45 | consolidation | |
| 10:55 | emerging trend down | |
| 11:40 | trend down, slow grind | |
| 13:25 | consolidation | "ran out of steam": bands 10.2, middle −0.2 |
| 13:45 | emerging trend up | close 12881.6 above the upper band |

**Market regime (Phases 3–6):**
- "EMERGING down" from 08:45 all window. It never changed to RANGING or REVERSAL RISK, or to anything opposite.
- The hourly layer recorded "consolidation began … the structure stays emerging trend" at 10:15 and 13:25.
- The 4-hour layer stayed BEARISH CONTINUATION; its invalidation is a 4-hour close at or above 12975.4.

**The day's shape:**
- The down move ran from about 12890 at 08:45 to a low of 12867.7 bid at 12:15.
- All the sells peaked together at 12:18:07.
- Price then rose to 12886.5 at 13:50, a retracement of 19 pips.
- The 11:45 EMA pullback and the 12:18 slow grind were stopped at 13:51–13:52.
- At 12:18:07 the open trades were worth +40.2 pips together, even though the LSR buy was at −15.8.

## 3. Mechanism by mechanism

### 3.1 Opposite-position prevention (rule 12): implemented, switched off

- **Code:**
  - `safety/rules.py` `_opposite_position` (line 251), called from `decide()` (line 292);
  - the switch is `OPPOSITE_POSITION_RULE` (off | all | stp), off if left out;
  - it is in the code since 827977d (merged in 6e50e66) and still present in f8760c0.
- **Coverage:** every order goes through `orders/sender.py` → `decide()`. That includes the tick strategies (`trading/engine.py` `_tick_trade` → `self.sender.place`), so it would apply to LSR and Momentum both ways.
- **History:**
  - **3 Dec:** owner approved Option A; deployed with `OPPOSITE_POSITION_RULE=all` (live 19:51:46).
  - **6 Dec:** the owner chose configuration **R** for the Step 3 restoration (6387850, live 12:13:20). `cfg/R/switches.env` sets `OPPOSITE_POSITION_RULE=off`. R2 had it set to `all`, and its other differences were the counter-trend, consolidation-first, STP authorisation, hourly bounce and New York open reversal switches. The restoration plan (row 12) had recommended "Retain".
  - **13 Dec:** the LSR/Momentum readiness report (C-4) and the integration review (D-22) record the rule as "off live". D-22 asks whether LSR and Momentum should be excluded if it is turned on, and is not decided.
  - Every `.env` backup from 6 December on has `OPPOSITE_POSITION_RULE=off`.
- **Today:**
  - **09:35:03.** LSR's buy opened while three sells were open: the slow grind, the EMA pullback and the level reversal. With rule 12 on, it would have been refused ("opposite an open position").
  - **11:21, 11:45 and 12:18.** Three more sells opened while that buy was open. With the buy refused, none of them is opposite anything, so they would still have opened.
- **Classification:** *implemented but switched off.* The switch-off came with an owner-chosen configuration and was never revisited. Under the standing rule that a rollback is not a withdrawal, Option A remains an approved decision that is not deployed.
- **Impact:**
  - **Direct:** +1.2 pips. The buy is at −1.2 at the mark, and it is still open.
  - **Knock-on (uncertain):** LSR would not have been "busy". Its next signal, the 10:06:21 sell at bid 12886.6, is the same side as the other sells, so rule 12 would allow it. Under LSR's own exits it would be +2.8 at the mark (best +17.4; the +20 protection never armed). That is +4.0 in total, but it depends on LSR's dropped-while-busy and cooldown rules behaving identically.

### 3.2 LSR and Momentum against established controls: bypass by design

`trading/engine.py` `_tick_trade` (owner, 11 December; D-18) applies none of these to tick trades:
- the analyser's state;
- the direction rule;
- the market regime;
- STP authorisation and alignment;
- the entry filters;
- the bounce's pace-and-target rule.

They do go through the order sender's safety rules (`decide()`): limits, news, hours, and rule 12 if it were on.

So LSR opened a buy against "trend down, slow grind", the 4-hour BEARISH continuation and three open sells. That is approved behaviour, not a bypass defect.

Momentum gave no signal in the window; its warm-up ran until 09:40:51. LSR's protection arms only at +20, and its best was +10.6, so its own exit did not act. That is also by design.

### 3.3 Profit lock and trailing: operating correctly, not applicable today

**Slow grind lock** (`strategies/common.py` `profit_lock`, 15/10):
- The 08:46 trade reached +19.9 and closed at its take profit, +20.
- The 12:18 trade never went positive.
- The chronology fix 7adc4a7, deployed today, had nothing to act on. **No regression.**

**EMA_PULLBACK_TP100_LOCK (on):**
- It applies only to an EMA pullback with take profit 100 (a news day or trend day).
- Today's EMA pullbacks had take profit 30, so it did not apply.

**Trails:**
- `strategies/common.py` `trail` gives a trail only to the Bollinger bounce and the session strategies.
- The EMA pullback, slow grind and level reversal have none.
- **The EMA pullback and the level reversal have no profit protection of any kind,** by design: fixed stop and take profit only.
- This is why the 08:47 EMA pullback (+19.6), the level reversal (+17.2) and the 11:21 EMA pullback (+14.4) gave back 14.6 pips each.

**TRAIL_NO_LOSS, SCALE_OUT_REVERSAL, LEVEL_STOPS, LR_ENTRY_NEAR_LEVEL:**
- These are set "on" in `.env`, but no code in f8760c0 reads them.
- They were built in bb32457 (Stage 4, 18 November) and live in d9e5d0e on 19 November.
- They were dropped by the owner-approved first-build-plus (02f6c7e, 19 November 18:43): "it drops … Stage 4".
- **Classification:** *superseded by an owner decision.* The `.env` lines are dead and misleading.
- For reference only: SCALE_OUT_REVERSAL on today's level reversal would have taken half at +8 (11:43:42) and stopped the rest at +2 (13:51:21). That gives +5.0 against the +2.6 mark, a difference of +2.4. It is not counted as a failure.

### 3.4 Johnny's emerging-trend ladder: implemented, switched off

- **Code:**
  - `trade_manager/manager.py` `ladder_applies` / `ladder_stop_pips` (lines 321–337) and the stop-move path;
  - built in c72499b (21 November), present in f8760c0;
  - the switch is `EMERGING_LADDER`, off in `.env`.
- **Rule:** a trade opened in "emerging trend" has its stop moved to +5 at +10, then to +10 at +15.
- **History:**
  - It was on in `.env.pre-restore-step3-20261206`.
  - It was switched off by R (6 December), because Step 3 had no ladder.
  - R2 also had it off.
- **Today:** only the 11:21 EMA pullback opened in "emerging trend down". The others opened in "trend down, slow grind", which the ladder does not cover.
  - It reached +10 at 11:46:27 and was stopped at +5 at 12:25:01.
  - Its best was +14.4, so the second step (+15) was never reached.
- **Classification:** *implemented but switched off.*
- **Impact:** **+5.2 pips** (+5.0 against the −0.2 mark).

### 3.5 Market Analyser exhaustion and reversal recognition: detecting the condition, not acting on it

**The 5-minute analyser detected it.**
- It is driven by the Bollinger compression and the middle-band slope, which act as the measure of EMAs converging and momentum fading.
- It called "the down trend ran out of steam" at 10:15 and 13:25, and "emerging trend up" at 13:45.
- The 13:25 call came 12 pips above the 12:15 low and 25 minutes after the sells' common peak. That is consistent with the lag measured in Research 6: a median of 18.4 pips and 50 minutes after the extreme.

**Nothing in production turns a 5-minute state change into an exit.**
- The trade manager reads the analyser only for:
  - the range trade's close on a confirmed level rejection (`closed_on_level_rejection`: range trade only);
  - the emerging ladder's "state at open".
- Phase 3 (P3-D) made the 5-minute state "timing only" for the regime.
- **Classification:** *detected, never designed to act on open positions.* This is not a defect. Research 6 (4 December, `trend_exhaustion_reversal_20261204.md`) found the established-trend end calls no better than chance at matched pullback: 47% reversed, 50% continued. The owner closed it with existing functionality kept and nothing implemented.
- **No existing mechanism, so no failure impact.** For scale only, closing every open sell at the call (a rule that does not exist):

| Call | Known at | Ask then | Effect against outcome |
|---|---|---|---|
| 13:25 | 13:30:00 | 12879.6 | +23.6 pips |
| 13:45 | 13:50:00 | 12883.1 | +6.1 pips |

**The regime layer (Phases 5–6) did not detect a change, correctly by its own rules.**
- Hourly and 4-hour structure did not fail: the 19-pip retracement stayed inside an "EMERGING down" regime and a BEARISH 4-hour.
- **Structural trend failure** (Phase 6 `exhaustion_event`, REGIME_EXHAUSTION on) had no confirmed event.

### 3.6 Phases 5 and 6 on existing positions: operational for the level reversal, exempt for the trend strategies

- **Exempt strategies:**
  - `strategies/common.py` `trade_premise` returns None for the EMA pullback, slow grind and breakout, because of TREND_STRATEGIES_INDEPENDENT (C-1, owner 9 December, 5f329da).
  - So these trades get no structural management. *Implemented but exempted by decision.*
- **Level reversal:**
  - The 08:51 trade has a premise: a journey trade (down), invalidated by RANGING, a reversal, or the journey ending.
  - The regime stayed EMERGING down, so no event came. *Operational, correctly silent.*
- **Impact of the exemption today: 0.** Even without it, the regime gave no event to act on.

### 3.7 Watch & Wait

STP had no live opportunity between 09:00 and 14:00. Every hourly analysis said "no defensible entry" or "no Major support", so there was nothing to watch. Neither STP Structural nor STP authorisation (off) took part. *Not involved.*

### 3.8 Recent deployments: no regression found

f8760c0 went live at 08:39:45. Each change:

| Change | Effect today |
|---|---|
| LSR and Momentum | LSR's buy is the opposing position, by approved design (§3.1, §3.2) |
| Most at once 5 → 7 | No effect: EMA pullback trades are not counted (`counts_towards_most_at_once`), and other open trades never exceeded 3 |
| Profit-lock chronology fix | No lock armed today |
| Bollinger bounce 5m off | Took its slot from 08:40; no effect on these trades |

The restart left the usual one-candle gap (08:35), with no effect.

## 4. Why the mechanisms already built did not prevent a recurrence

1. **The configuration change of 6 December**, not code, removed both protections.
   - "Restore Step 3" set the switches to Step 3's set.
   - That turned off every protection added after 14 November: rule 12, the ladder, EMA one-at-a-time, EMA trend-only, trend-ends-in-consolidation and counter-trend emerging.
   - The owner chose R over R2 for profitability, and R2 kept rule 12. Rule 12 and the ladder were never re-enabled when production moved on to f01367a, 5f329da, dabf194, 5f7365f, 810ce30 and f8760c0.
   - No later deployment checklist compared the live switches with the register of approved decisions.
2. **Tick strategies were added onto that state** with rule 12 off and D-22 (their exemption) undecided. Opposing positions are therefore possible by construction as soon as LSR and Momentum trade against the candle strategies.
3. **The trend strategies' only exits are fixed stops and take profits.**
   - The one exit that reads exhaustion, Phase 6, works on structure, which did not break today.
   - C-1 has exempted the trend strategies from it since 9 December anyway.
   - The 5-minute analyser's exhaustion calls are by design not connected to exits.
4. **Dead `.env` lines** (SCALE_OUT_REVERSAL, TRAIL_NO_LOSS, LEVEL_STOPS, LR_ENTRY_NEAR_LEVEL, HOURLY_READ, TREND_STILL_GOING, ANALYSER_USES_HOURLY, ANALYSER_GOVERNS_ALL) suggest protections that the code no longer has.

## 5. Decisions for the owner (nothing changed)

- **O-1, rule 12:** re-enable `OPPOSITE_POSITION_RULE=all` (switch only, code present, `.env` line plus restart). Decide D-22 at the same time: do LSR and Momentum fall under it?
- **O-2, emerging ladder:** re-enable `EMERGING_LADDER=on`, or leave it off as Step 3 had it. It covers only trades opened in "emerging trend".
- **O-3, clean-up:** remove or comment out the eight dead `.env` lines so the live configuration shows only what runs.
- **O-4, deployment checklist:** add a comparison of the live switches against the approved decisions (approved-but-off listed explicitly), so a configuration restore cannot silently withdraw an approved control.

## 6. Files

- Scripts and output: `~/research/forensic_20261214/` (`trades.py`, `trades.json`, `counterfactual.py`).
- Evidence (production, read only):
  - `data/records/GBPUSD/{trades,decisions}.jsonl`;
  - `data/trade_manager/GBPUSD/open_trades.json`;
  - `data/market_context/GBPUSD/context_changes.jsonl`;
  - `data/ticks/GBPUSD/2026-12-14.csv`;
  - `.env` and its backups `.env.pre-restore-step3-20261206` to `.env.bak-20261213-lsr-momentum`;
  - `~/research/step3_vs_prod_20261204/cfg/{R,R2}/switches.env` and `restoration_plan.md`.
