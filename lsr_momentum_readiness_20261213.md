# LSR and Momentum: integration completed, deployment readiness and Bollinger bounce 5m comparison (13 December 2026)

AutoBot branch `lsr-momentum-20261211`, commit **`b1966e5`**, pushed 13 December 2026. It is built on `810ce30`.
Production today: the bot process runs `5f7365f` code and the dashboard runs `810ce30`.
**Nothing deployed. Production `.env`, code and services are unchanged.**

## 0. Summary for approval

| Item | Status |
|---|---|
| Implementation | Complete in `b1966e5`, committed 11 December. Pushed today. No outstanding defects were found, so the code needed no change today |
| Full regression (pre-commit, 11 Dec) | **3726 passed, 6 skipped, 0 failed** (3 h 53 min). The skipped tests include the parity test, which needs the tick archive |
| Parity (re-run today with the archive) | **3 passed**: LSR **148 trades, +742.80**; Momentum **135, +348.50** (research hours); Momentum **134, +398.50** (selected 05:00/05:30/18:00 UK window). Trade for trade identical to the reference |
| Own UK trading hours | Confirmed and tested. The universal NEW_TRADES window does not apply (§2) |
| Tonight's profit-lock correction (`7adc4a7`, branch `fix/profit-lock-sequencing-20261213`) | **Compatible.** The trial merge onto `b1966e5` is clean, and the tests pass on the merged tree (§3). It is not merged into this branch; that is the deploy order decision in §6 |
| Concurrent trade limit | **Not changed.** It stays at 5 at once (`max_open_trades`) and 1 per strategy. No increase was introduced |
| News-blackout exemption | **In the commit, by your instruction of 11 December 18:03 UTC** ("Add Momentum and LSR to NEWS_ALLOWED to match the research", D-18 (a)). It covers both the entry window and the close before news. Applies only to LSR and Momentum. Can be reversed if you no longer want it (§4) |
| Bounce 5m vs LSR | §5. Same week, same prices; only one week of overlapping data exists without a new backtest |
| Configuration | §6: Bollinger bounce 5m off, LSR and Momentum on, each switch independent |

## 1. Status found today

- `b1966e5` was committed on 11 December after the full suite passed (log: 3726 passed, 6 skipped). The branch had **not** been pushed and the build report had not been published. Both are done now.
- The 11 December change "LSR and Momentum in NEWS_ALLOWED" is in `b1966e5`, together with the matching skip of the no-new-trade window. It is covered by `test_safety_rules_their_hours_and_the_news_window`.
- No later commits touch the branch. STP, the Market Analyser and the other strategies are untouched. Since 11 December other work went to other branches: pivot trend (`5677682`), STP publication entry (`84a05d9`) and the profit-lock fix (`7adc4a7`). None of them is merged here.

## 2. Own UK trading hours (independent of the universal window)

| | Entries | Own close (forced) |
|---|---|---|
| LSR | 07:00–18:00 UK | 18:55 BST / 19:55 GMT |
| Momentum | session 05:00 UK, first entry 05:30, entries to 18:00 UK | 18:00 UK |

How this works in the code:
- `may_open` (`strategies/common.py`) gives the tick strategies their own branch. They skip `trading_hours_reasons` (NEW_TRADES_FROM 06:00 / NEW_TRADES_UNTIL 20:30) and are refused only at or after their own close.
- The entry windows are part of the detectors (`strategies/tick/session.py`, Europe/London, daylight saving automatic).
- `forced_close_at` uses the strategy's own close. The 20:30 UK close stays only as a safety net and never comes first.

Tests that check this:
- `test_safety_rules_their_hours_and_the_news_window`: Momentum is allowed at 05:30 UK while EMA pullback is refused then; Momentum is refused at 18:00; LSR is allowed at 19:54 GMT and refused at 19:55; the forced closes fall at 18:55 BST / 19:55 GMT (LSR) and 18:00 BST / GMT (Momentum).
- `test_momentum_opens_at_0530_uk_...` sends a real order at 05:30 UK through the engine.
- `test_lsr_entry_window_is_uk_time_in_both_seasons` and `test_momentum_opening_lock_first_entry_0530_uk_both_seasons`.
- `test_lsr_sell_protection_and_its_own_close_at_1955_gmt`.

## 3. Compatibility with tonight's profit-lock correction (`7adc4a7`)

- `7adc4a7` (on `5f7365f`) changes only `trade_manager/manager.py` and its two test files. It adds `lock_eligible_from` and `step(..., finished=)`.
- `git merge --no-commit 7adc4a7` onto `b1966e5` auto-merged with **no conflicts**.
- The two sets of changes do not interact:
  - The lock exists only for the slow grind and for the EMA pullback with TP100 (`profit_lock`); the tick strategies get `lock=None`. Every new line in `7adc4a7` is guarded by `t.lock is not None`, and `lock_eligible_from` is saved only when set.
  - The tick strategies' own exits (LSR's +20 locks +10, Momentum's ratchet) are in `strategies/tick` and close through `close_now`. They do not use the trade manager's lock.
- Tests on the merged tree: **1240 passed, 0 failed** (test_trade_manager including the new lock-chronology tests, test_trading, the three tick-strategy test files, half-close restart, settings, strategies, range corrections on real candles).

## 4. Concurrent limit and news exemption: status

- **Concurrent trade limit: not increased.** `max_open_trades = 5` and `max_open_trades_per_strategy = 1` are unchanged. A tick trade takes one of the 5 shared places, exactly like any strategy (conflict C-3 in the 11 December build notes). Turning Bollinger bounce 5m off frees the place it used.
- **News-blackout exemption: implemented, on your 11 December instruction.** For LSR and Momentum only:
  - they may open from 15 minutes before to 30 minutes after a big release;
  - they are not closed 15 minutes before it.

  Every other strategy keeps both news rules. There is no separate switch for this. Reversing it means one code change: remove `TICK_STRATEGIES` from `NEWS_ALLOWED` and the window skip in `may_open`. Tell me if you want it reversed before deployment.

## 5. Bollinger bounce 5m vs LSR

**The limit of what exists without a new backtest.**
- LSR's results come from the tick vendor's archive, 2024 to 31 March 2026.
- Every existing AutoBot replay with Bollinger bounce 5m starts on 22 March 2026, and the candles are built from the same vendor ticks.
- So the only overlap is **one week, Monday 23 to Friday 27 March 2026**.
- The 50 LSR research days (July 2025 to February 2026) have no Bounce 5m replay. Producing one would need the full engine (analyser, regime context) week by week, about 22 minutes per week at full speed; I did not start that.

**What was run for this comparison:**
1. **LSR**, with the branch's production code under the research conventions (entry and exit 2 ticks after the signal, 0.3 slippage, one trade at a time), on the archive ticks for 23–27 March. This takes seconds.
2. **Bollinger bounce 5m, today's production rules.** The production code `5f7365f` with production's switches, run through the full engine replay harness for that single week. Paper mode, candles from the same vendor ticks, entries at the candle. No STP state: STP authorisation is off in production. The run was capped (600 MB, lowest priority).
3. **Existing results, for reference only.** The 3 December production code (`6e50e66`) replayed on the same week in the Step 3 study, with rebuilt STP state (C) and without STP state (B).

| 23–27 Mar 2026 | Trades | Net pips | Win rate | Max drawdown | Gross win / loss |
|---|---|---|---|---|---|
| **LSR** (production code, ticks) | 21 | **+126.3** | 61.9 % | 65.4 | +274.1 / −147.8 |
| **Bounce 5m, today's production rules** | 10 | **−52.7** | 20.0 % | 54.0 | +6.2 / −58.9 |
| Bounce 5m, 3 Dec code, rebuilt STP (existing) | 20 | −61.0 | 35.0 % | 96.7 | +85.9 / −146.9 |
| Bounce 5m, 3 Dec code, no STP (existing) | 5 | +43.7 | 60.0 % | 12.0 | +67.7 / −24.0 |

How to read these results:
- One week is a small sample.
- LSR's week depends on one trade: Monday 10:33, +127.8 on its 35-pip trail. Without it LSR is −1.5 for the week.
- The execution conditions differ by design. LSR enters on ticks with 2-tick latency; Bounce 5m enters on candles as production does. Both use the same vendor price history.

**Overlapping trades (open at the same time), today's rules:** 8 of the 10 Bounce 5m trades were open at the same time as an LSR trade: 7 distinct LSR trades in all.

| Bounce 5m | Pips | LSR trade | LSR pips | Direction |
|---|---|---|---|---|
| Tue 07:30 sell | 0.0 | Tue 07:00 buy | +9.2 | opposite |
| Tue 09:55 buy | 0.0 | Tue 09:24 buy | +9.6 | same |
| Tue 11:00 buy | +1.3 | Tue 09:24 buy | +9.6 | same |
| Tue 12:30 buy | −12.0 | Tue 12:24 buy | −18.1 | same |
| Tue 13:55 buy | +4.9 | Tue 13:43 buy | +17.8 | same |
| Wed 15:55 buy | −7.2 | Wed 16:08 sell | −18.4 | opposite |
| Thu 18:10 buy | −8.4 | Thu 16:14 sell | +29.0 | opposite |
| Fri 10:25 buy | −7.3 | Fri 08:01 buy | −18.3 | same |

- With both on, these would be concurrent positions, 5 in the same direction and 3 opposite. The opposite-position rule is off in production, so they would not block each other.
- Each would take one of the 5 shared places.
- The Bounce 5m week used no STP state, as production has STP authorisation off. Its other trades that week: EMA pullback 18, level reversal 13, slow grind 12, range trade 10, breakout 2.

**Longer evidence, same strategy definitions, different dates (not like for like):**

| | Period | Trades | Net pips | Win rate | Max drawdown |
|---|---|---|---|---|---|
| LSR, research reproduction | 50 days, Jul 2025 – Feb 2026 | 148 | +742.8 | 54.7 % | 98.0 |
| Momentum, selected window | same 50 days | 134 | +398.5 | 47.0 % | 220.4 |
| Bollinger bounce 5m, **live demo** (bot journal, not broker-reconciled) | 20 Nov – 11 Dec 2026 | 36 | −100.0 | 30.6 % | 100.1 |
| Bollinger bounce 5m, live since the current rules (8 Dec 22:02 UTC) | 9 – 11 Dec 2026 | 4 | −13.2 | 25.0 % | 13.3 |

LSR and Momentum have no live record yet. The live demo stays the judge.

## 6. Configuration and deployment (for approval; nothing done)

**Candidate.** Choose one:
- **A. `b1966e5` alone.** This is the tested commit. The profit-lock fix would follow separately.
- **B. `b1966e5` + `7adc4a7` merged.** The merge is clean and the targeted tests pass. A merge commit would run the full suite again in the pre-commit hook, which takes about 4 hours on this host.

**`.env` lines.** Each switch is independent; any one can be changed alone.

```
# Bollinger bounce 5m off (owner, 13 December 2026: replaced by the tick strategies)
STRATEGY_BOLLINGER_BOUNCE_5M=off
# The tick strategies LSR and Momentum (owner, 11 December 2026): each off if left out
STRATEGY_LSR=on
STRATEGY_MOMENTUM=on
```

To enable only one of them, set the other to `off` or leave its line out. Bounce 5m off does not depend on either tick switch. With both tick switches off, the code behaves exactly like `810ce30`.

**Steps (the owner's):**
1. Confirm the DEMO account, the commit (A or B) and the test results above.
2. Make the undo tag `pre-deploy-lsr-momentum-20261213` on the current production commit, and back up `.env`.
3. In `/opt/autobot`, check out the chosen commit. First check `git status` for other sessions' uncommitted bot code.
4. Edit the three `.env` lines above.
5. Restart `autobot-prices` (the owner). Restart the dashboard for the "Tick strategies" section.
6. After the start, check:
   - the decisions journal shows "tick strategies started" and "warming up". The first start has no tick log, so LSR waits 30 minutes and Momentum 60 minutes;
   - `data/ticks/GBPUSD/<date>.csv` grows;
   - the dashboard shows both strategies running and Bounce 5m switched off.

**Undo:**
- Set `STRATEGY_LSR` and `STRATEGY_MOMENTUM` back to `off` and `STRATEGY_BOLLINGER_BOUNCE_5M` back to `on`, then restart.
- Or check out the undo tag.

## 7. Files

- Code: AutoBot `lsr-momentum-20261211` @ `b1966e5`.
- The 11 December build notes (what was built, live path, conflicts C-1..C-8) are in the appendix below.
- Comparison scripts (scratch, not committed): LSR week run `lsr_week.py`, overlap `compare.py`, and a copy of the replay harness from `~/research/pivot_trend_replay_20261212` (`run.py`, cfg BASE = `5f7365f` with production switches).

## Appendix: build notes of 11 December 2026 (unchanged in b1966e5)

### A1. What was built

**Strategies (`strategies/tick/`)**
- `lsr.py`: the original v1_fix recognition, unchanged:
  - 30-minute window, range ≤ 15, 4-pip retreat from an extreme touched within 15 minutes, 80 % window coverage;
  - the more recent extreme decides when both sides qualify;
  - 30-minute cooldown from every raw signal, including signals dropped while busy;
  - its exits: −18 initial stop; at +20 the stop locks +10; then a 35-pip trail. A SELL's trail is measured on the ask against the bid's trough.
- `momentum.py`: the original tf_momentum:
  - ±30 pips against the 60-minute low or high, the current tick excluded;
  - BUY wins when both qualify;
  - 60-second signal cooldown;
  - the non-latching ratchet_30_10_20: trail 10 while the profit is ≥ 20, otherwise 30, worked out again on every tick.
- `session.py`: Europe/London hours with automatic daylight-saving changes; each time has its own summer and winter setting.
- `replay.py`: the research harness used only for parity.

**Hours (settings `[lsr]`, `[momentum]`; each strategy independently configurable)**

| | Entries | Own forced close |
|---|---|---|
| LSR | 07:00–18:00 UK | 18:55 BST / 19:55 GMT |
| Momentum | session 05:00 UK; first entry 05:30 (30-minute opening lock); entries to 18:00 UK | 18:00 UK |

The universal NEW_TRADES window (06:00–20:30 UK) does not apply to them. A Momentum entry at 05:30 is allowed (tested).

**Live path**
- Every bid/ask update the price stream delivers goes from `prices/feed.py` (`on_each_tick`) to `Trading.on_tick`, then `trading/tick_strategies.py`.
  - It runs in the price service's single thread, in arrival order, never sampled.
- Each tick is:
  1. logged (`prices/tick_log.py`: `data/ticks/<PAIR>/<UTC date>.csv`, kept 90 days);
  2. passed through recognition;
  3. passed to each open trade's own exits.
- Signal → one market order through the existing order sender:
  - safety rules, order journal, the broker's confirmation, reconciliation and duplicate protection;
  - **no take profit** (`limitDistance` null);
  - LSR's stop is 18 pips; Momentum's stop is the first level of its 30-pip trail from the signal's bid (31.5 for a BUY at a 1.5 spread, 30 for a SELL).
- A signal while the strategy has a trade open, or an order not yet settled, is dropped and journalled ("busy"), as researched.
- **Exits** are the bot's own tick exits, closed at market through the trade manager's `close_now`. If the broker does not confirm, the trade manager retries.
  - The broker's stop is a backstop: LSR's protection is moved at once; trail moves wait for ≥ 5 pips of improvement and ≥ 60 s.
  - A refused move is asked again only after 60 s.
- **Restart**:
  - warm-up from the last 2 hours of the tick log;
  - each open trade's exits are rebuilt from the logged ticks since it opened; an exit that fired while the bot was down closes on the first live tick;
  - if the log stops more than 120 s before the first live tick, each strategy waits until its own window (LSR 30 min, Momentum 60 min) is filled with live ticks. It never warms up from candles.
- **Faults**: a strategy whose code fails is switched off alone, with a Telegram alert. The engine and all other strategies carry on. A last-resort guard in the price service detaches the tick hook and alerts; it never stops trading.
- **Visibility**:
  - decisions journal: signal, not taken, exit, backstop, disabled, warm-up;
  - trades.jsonl with the signal tick, send latency and slippage;
  - Telegram open/close (TP shown as "none");
  - dashboard "Tick strategies" section: switched on, running, hours, in entry window, warm, last signal, cooldown, open trade's exit state, today's signals/taken;
  - Market Analyser status: "LSR (every tick, own hours)", "Momentum (every tick, own hours)";
  - daily profitability reports include them, as every strategy (trades.jsonl).
- **Switches**: `STRATEGY_LSR`, `STRATEGY_MOMENTUM` (on/off, off if left out). No record/shadow mode.

**Not applied to them**, because they are candle-based recognition, direction or exit logic:
- the analyser's state table ("any");
- the direction rule;
- regime admission and regime management (no premise);
- the level-rejection close;
- the bounce 5m close-against;
- the emerging-trend ladder;
- STP authorisation and alignment;
- the entry filters;
- the trade manager's candle trails, profit locks, half close and break-even (none is defined for them).

### A2. Parity

**Method**
- Production detectors and exits, fed with the archive's ticks on the true UTC clock, float32, pip 1e-4.
- Research conventions around them: entry and exit at signal + 2 ticks, 0.3 slippage, LSR's deadline at the last tick before the close, Momentum's at the first tick at or after it, busy signals dropped.
- 50 dates (`dates_50.txt`).

| Run | Settings | Trades | Net pips | Reference |
|---|---|---|---|---|
| LSR | production settings (07–18 UK, close 18:55/19:55) | 148 | **+742.80** | `recovered_50.csv` (417f1e4): identical, 148/148 |
| Momentum | research's effective hours (05:00 BST / 06:00 GMT to 18:55 BST / 19:55 GMT) | 135 | **+348.50** | `recovered_50.csv`: identical, 135/135 |
| Momentum | production settings (05:00 / 05:30 / 18:00 UK) | 134 | **+398.50** | reference port, same window: identical, 134/134 |

Committed as `tests/functional/test_tick_strategies_parity.py`, with the reference fixtures. It needs the archive: set `LSR_MOMENTUM_TICK_ARCHIVE` to the extracted `.npy` folder. It takes about 3 minutes and passed on this branch.

### A3. Conflicts with the researched behaviour (kept as production has them; for your decision)

| # | Production control | Research | Effect | Kept / option |
|---|---|---|---|---|
| C-1 | Big-news window: no new trade from 15 min before to 30 min after a big release; open trades closed 15 min before | No news rule | — | **Resolved by the owner, 11 December 2026 (D-18 (a))**: both added to `NEWS_ALLOWED`; they may open in the window and are not closed before big news, as researched |
| C-2 | **20:30 UK forced close** | Own close only | None: both own closes come first; safety net only | Kept |
| C-3 | **Most at once 5** (counted) | No cross-strategy limit | A tick trade takes one of the 5 shared places and can hold back another strategy, or be held back | Kept (D-23 (a)) |
| C-4 | **Rule 12, opposite position** (OPPOSITE_POSITION_RULE, **off live**) | No such rule | If turned on, it would refuse the later of opposite-direction LSR/Momentum trades and act between them and other strategies both ways | Not changed. Exclude like STP structural if it is ever turned on (D-22) |
| C-5 | **Real order latency** | Entry and exit at signal + 2 ticks | Fills differ from the research by the real send latency and slippage; both recorded on every order | By design (D-04) |
| C-6 | **Broker stop as a backstop** | Exits on ticks only | If the bot is down, the broker's stop (LSR protection/trail; Momentum the 30-pip level only) protects the trade; it can fill a few pips from where the tick exit would have been | By design (D-16) |
| C-7 | **Warm-up after a gap** | Each day from a cold start | After a restart with a log gap over 120 s, no signal until the strategy's window is filled with live ticks | By design (D-25) |
| C-8 | **Pause file, TRADING, market hours, size £10/pip, funds and risk checks, per-strategy limit 1** | — | Same as every strategy; per-strategy limit 1 equals the research's one-trade-at-a-time | Kept |

**Documentation note**: the Momentum research write-up says "10-minute cooldown" in one place and "1 s" in another. The researched code, and so production, uses **60 seconds**. That is what produces the +348.50.

**Not added** (proposed in the review, not in this brief): D-31's stale-tick guard. The universal stale-quote check does not gate market orders, so it does not gate these either.


## Addendum, 13 December 2026, 22:50 UTC: IG DEMO deployment prepared (not restarted)

- Integrated build: `f8760c0` on branch `deploy-lsr-momentum-20261213` (pushed). It contains production 810ce30, LSR and Momentum (b1966e5), the profit-lock chronology fix (7adc4a7, merged without conflicts in 1aa1ab0), and the limit change (most trades open at once 5 → 7; each strategy's own limit of 1 unchanged).
- Regression: the full suite on the final tree, run by the pre-commit hook: **3743 passed, 6 skipped** (1 h 41 min).
- STP, STP structural, the Market Analyser, the planner and `prices/indicators.py` are byte-identical to 810ce30. The STP workstream was told before and after the checkout switch.
- `/opt/autobot` is detached at f8760c0. `.env`: Bollinger bounce 5m off; LSR on; Momentum on. Every other switch is unchanged (backup: `.env.bak-20261213-lsr-momentum`).
- Loaded settings check: tick strategies on = LSR, Momentum; max open 7, per strategy 1; NEWS_ALLOWED includes LSR and Momentum; own hours unchanged (LSR 07:00–18:00 entries, close 18:55 BST / 19:55 GMT; Momentum 05:00 session, first entry 05:30, entries and close 18:00 UK).
- Account: IG DEMO (`IG_ACC_TYPE=DEMO`, demo gateway; the order sender refuses any non-demo URL; account ****G4CJ).
- Rollback: `git -C /opt/autobot checkout --detach pre-deploy-lsr-momentum-20261213`, restore `.env` from the backup, restart.
- The production service restart is the owner's.

## Addendum, 14 December 2026: live on IG DEMO

- Restarted by the owner at 08:39:45 UTC (PID 2175679) on f8760c0. No positions were open before the restart, either in the bot or at the broker (broker check at 08:37 UTC).
- Start-up: logged in to DEMO account ****G4CJ; "Tick strategies on: LSR, Momentum"; trading on with 0 open trades taken over; order sender ready with 0 open trades; price stream connected; tick log writing.
- Status: Bollinger bounce 5m off; LSR and Momentum running and inside their entry windows; every other switch unchanged.
- Warm-up after the restart (the tick log was empty): LSR can signal from 09:10:51 UTC, Momentum from 09:40:51 UTC.
- The restart left one missing 5-minute candle (08:35), as previous restarts have.
