# Deployment request: STP structural exit corrections (C1, C2, C3)

**Status: awaiting the owner's deployment decision. Not deployed.**

- **Date:** Wednesday 9 December 2026.
- **What:** the three corrections of `stp_structural_exit_corrections_design_20261209.md` (decisions D-1 to D-8,
  approved for implementation on 9 December). Each is behind its own switch, off if left out:

| Switch | Correction |
|---|---|
| `STP_SPREAD_AWARE_EXITS` | C1: spread-aware structural exits (D-1, D-2) |
| `STP_SINGLE_TARGET_PROTECTION` | C2: break-even half way to the primary for single-target trades (D-3, D-4) |
| `STP_BREAK_EVEN_STEPPING` | C3: break-even execution inside IG's minimum stop distance, no false alerts (D-5, D-6, D-7) |

- **Release candidate:** **`5f7365f`** on branch `stp-exit-corrections` (pushed).
  - It is one commit on top of **`dabf194`**: the half-close restart fix, which the owner approved for deployment
    after 20:30 UK tonight with `ANALYSER_SLOW_TREND=off` and `TREND_STRATEGIES_INDEPENDENT=on`.
  - Deploying it is a fast-forward from `dabf194`.
  - It does not touch the analyser, ST-1/ST-2 (which stays off), C-1 or the crash fix. Files changed:
    `strategies/stp_structural/strategy.py`, `trade_manager/manager.py`, `orders/sender.py`, `config/switches.py`,
    `.env.example`, `docs/SETTINGS.md`, and the tests.
- **Tests:** the full suite (technical, functional and regression; the pre-commit check) gave **3,604 passed,
  3 skipped** (1 h 28 min).
  - That is `dabf194`'s 3,569 plus the 35 new tests: 23 technical and 12 functional acceptance tests.

---

## 1. What changes, by switch

### C1 — `STP_SPREAD_AWARE_EXITS`

- **Destinations on the bid.** An STP structural **SELL**'s destinations count as reached when the **bid** reaches
  them. The bid is the price STP draws its levels on. This covers:
  - the half at the primary;
  - the whole at the primary when there is no extended destination;
  - the whole at the extended destination.
- **The close.** The bot then closes at market, through the existing close and half-close paths, so the fill is
  the ask quoted at that moment. There is no spread allowance.
- **IG's take profit is unchanged** and stays as a backstop. For a sell it can only fill after the bid has already
  gone past the destination.
- **Buys are unchanged:**
  - a buy's half already triggers on the bid;
  - a buy's final target is still IG's limit.

### C2 — `STP_SINGLE_TARGET_PROTECTION`

- **When it applies:** only when an STP structural plan has no break-even today, that is, no extended destination
  and the intermediate not before the primary.
- **Trigger:** once the trade is half way from its fill to the primary, measured on the bid.
- **Action:** the stop moves to the open price.
- Nothing is closed early, and every other plan keeps D-5 and D-6 exactly.

### C3 — `STP_BREAK_EVEN_STEPPING`

C3 changes how an STP structural trade's stop is moved at IG.
- **Minimum distance is a wait, not a failure.** When only IG's minimum stop distance stops the move, the move
  waits for room. The wait is recorded once as "stop waiting for room". It counts no attempt and sends no alert.
- **No requests while there is no room.** IG is not asked again until the live price leaves more room than the
  stop IG holds, and more than at the last wait.
- **Steps and the final move.** The best level IG allows is sent:
  - a step short of break-even at most once every `orders.close_retry_seconds` (30 s);
  - the final move to break-even as soon as IG allows it.
- **One info message** when break-even is complete.
- **Genuine failures are unchanged.** If IG rejects a level, the answer is unclear or the position cannot be read,
  the existing path runs: 3 attempts, then a PROBLEM alert. If IG's minimum distance cannot be read, a wait is
  asked again only every 30 s.
- **STP structural only (D-7).** The bounce trail, the emerging-trend ladder and every other strategy use the old
  path.

**Unchanged:**
- STP's analysis, recommendations, entry zones, entry method and entry checks;
- the planner, `stp/`, the rejection watcher and the order sender's entry path;
- every other strategy, the analyser, ST-1/ST-2, C-1 and the Market Intelligence programme;
- `settings.toml` (no new values).

**Code:**
- `strategies/stp_structural/strategy.py` (`trade_exits` gives the options).
- `trade_manager/manager.py`, with generic options only (the T49/T55 isolation tests still pass):
  - `targets_on_chart`, `break_even_on_chart`, `room_wait`;
  - `_step_stop` for the stepping;
  - `_move_failed`: the old failure tail moved into its own method, behaviour unchanged.
- `orders/sender.py`: `move_stop(..., room_wait=False)`. Without `room_wait`, every answer is as before.
- `config/switches.py` and `.env.example`.

---

## 2. Functional acceptance (passed)

The tests use the real stored 9 December 5-minute candles and the real trade manager.
- **Inputs:** production's switches, each trade's real frozen plan and real fill, and a pretend IG that applies the
  4.0-pip minimum stop distance.
- **IG's own quotes:** the BUY's break-even is also run on the 48 quotes IG gave with its stop moves (from the order
  record).
- **File:** `tests/functional/test_stp_exit_corrections_real_candles_20261209.py`.

| # | Check | Result |
|---|---|---|
| FAC-1 | SELL, C1 on | Closed by the bot in the **06:50 candle**, when the bid reached 13000.5, at the ask: **13001.7–13002.0, +8.3 to +8.6 pips** (live: −14.0) |
| FAC-2 | BUY, C1 on | **Identical to off**: the half in the 07:15 candle (13010.9 replayed); the rest left to IG's limit. That is how it ended live: IG's take profit 13035.5 at 11:56:24 |
| FAC-3 | SELL, C2 on | Break-even 4.9 pips. Asked after the 06:35 candle (bid 13004.1). The stop placed at 13010.3 by the 06:40 candle. The trade then **ended at its open price, 0.0 pips, in the 07:10 candle** (the ask came back to 13011.3) |
| FAC-4 | BUY, C3 on, live prices | No PROBLEM alert; stop stepped only ever closer; **break-even complete in the 07:20 candle**; one info message |
| FAC-4 | BUY, C3 on, IG's own quotes | **0 PROBLEM alerts, 1 info**. **5 stop moves sent instead of 48 requests**. Break-even at 07:32:41, no later than live |
| FAC-5 | A genuine refusal | The PROBLEM alert after 3 attempts is kept |
| FAC-6 | All three off | SELL stopped in the 07:45 candle at −14.0 (replayed), as live. On IG's quotes, **the live record is reproduced exactly**: the same 8 stop moves at the same times and levels, and 11 "gave up" PROBLEM alerts |

### Two corrections to the design's predictions

These come from the real candles and do not change the decisions.

1. **C2 alone on the SELL ends at break-even in the 07:10 candle, not in the 07:45 rally.**
   - The ask came back to 13011.3 in the 07:10 candle, above the open price 13010.3.
   - The result is the same: about 0.0 instead of −£140.
2. **Where the SELL's break-even is placed.** At 5-minute resolution, the SELL's break-even is placed in the 06:35
   or the 06:40 candle; the design said "the same candle". It is in place either way before C1's close at 06:50.

### One honest trade-off in C3's 30-second step limit

- Between 07:16:31 and 07:17:13, the BUY's stop on IG's quotes was 13006.8 instead of the 13007.0–13007.1 the live
  path reached. That is 0.2–0.3 pips less protection for 42 seconds.
- It made no difference to the trade.
- It is the price of 5 requests instead of 48.

---

## 3. Deployment steps (after `dabf194` is live and verified)

1. **Check open trades.** Confirm there is no open STP structural trade. With `dabf194` live, a half-closed trade
   of any strategy is safe across the restart.
   - The switches apply to a trade's exits when it is managed, including after a restart.
   - Restarting with one open would give it the new behaviour mid-trade.
   - If one is open, wait for it to close, or have the owner decide.
2. **Tag the undo point:** `pre-deploy-stp-exit-corrections-20261209` at the live commit (`dabf194` once it is live).
3. **Back up `.env`:** `.env.bak-20261209-stp-exit-corrections`.
4. **Fast-forward** `/opt/autobot` `deploy-23nov` to `5f7365f`. Check first that other sessions' uncommitted
   changes are not in the tracked tree.
5. **Add to `.env`:** `STP_SPREAD_AWARE_EXITS=on`, `STP_SINGLE_TARGET_PROTECTION=on`, `STP_BREAK_EVEN_STEPPING=on`.
   Any can stay off: each is independent.
6. **Pre-restart check:** `load_or_exit()` reads the three switches; every other switch is unchanged against the
   backup, `ANALYSER_SLOW_TREND` included (off).
7. **The owner restarts** autobot-prices. The dashboard does not need a restart.
8. **Post-checks:**
   - new PID and a clean start-up log;
   - Trading ON, the order sender ready, the stream connected;
   - the switches in status;
   - on the first STP structural trade: `trade_exits` options in its first record, and C1/C2/C3 decisions as
     designed.

**Rollback:** set any switch to off and restart; that correction is gone. Full undo: the tag and the `.env` backup.

---

## 4. Decision for the owner

Approve deploying **`5f7365f`** after `dabf194` is live and verified, with all three switches on? Or name the
switches to leave off.
