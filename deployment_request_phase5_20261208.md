# Deployment request: trade management by structure (market intelligence Phase 5)

**For:** the owner's approval. **Nothing has been deployed.**
**Date:** Tuesday 8 December 2026.
**What:** Phase 5, the trade manager acting on each trade's structural premise (P5-D1 to P5-D6), behind
`REGIME_MANAGEMENT`.
**Commit:** `7a19335` on branch `market-context-phase1` (pushed). It sits directly on production's `d210374` (Phases 1–4).
**Tests:** full suite under the pre-commit check: 3,258 passed, 3 skipped. Every Phase 5 acceptance criterion passes
(`phase5_implementation_20261208.md`).

---

## 1. What changes in trading

With `REGIME_MANAGEMENT=on`:
- **At entry:** each trade records its premise from the context its admission read. It is an edge trade, a journey
  trade, a turn trade, or none. The premise also gives the destination and the invalidation. The opened record shows
  it ("premise: ...").
- **After each finished candle, once the trade's own exits have run:**
  - **Arrival at the destination:** half close (unless a half close is already done) and stop to break-even at IG, if
    that is tighter than the stop IG holds.
  - **Rejection at the destination, or the premise invalidated:** the bot closes the trade, or the rest of it.
    Invalidated means a breakout through the edge it traded from; the journey's false breakout, stall, reversal or
    invalidation; or the journey continuing through the zone a turn trade turned from.
  - **Continuation:** recorded, no action.
- **It only takes profit earlier or tightens.** It never widens a stop, moves a take profit, reopens or adds.
- **It uses the existing paths:** the bot close, the order sender's half close and the confirmed stop move. Each counts
  only when IG confirms it, with the existing retries.
- **Unchanged:**
  - every existing exit;
  - admission (Phase 4);
  - STP structural, which keeps its own structural exits and gets no premise;
  - the planner.

  STP authority and C2 stay off.
- **Trades with no premise keep only their existing exits.** These are trades in CORRECTION, UNKNOWN or with no
  context, and trades open at the restart.

**Example: today's 11:06 level reversal buy.** Phase 5 would have closed it at the close of the 11:15 candle, because
the up journey was rejected at Major 13010.5–13020.5. In fact IG stopped it at 11:44.

**What does not change, checked against `d210374`:**
- **STP Structural (P5-D4):**
  - its break check in `trading/engine.py` is identical, line for line;
  - no file in `strategies/stp_structural/`, `planner/`, `stp/` or `orders/` is changed;
  - it never gets a premise, so no Phase 5 rule can act on its positions (tested).
- **Phase 4 admission:** `admission()` and `regime_admission()` are identical, and the regime's context still reaches
  the strategies when `REGIME_ADMISSION` is on.
- **With the switch off:**
  - the trade manager's saved state (`open_trades.json`) has exactly the fields it had before (tested);
  - no premise is recorded and no structural decision is made (P5-FAC-1).
- **Existing lines altered outside the new Phase 5 code:**
  - the engine's context set-up, now serving both switches, and its start-up warning;
  - the saved-state line, which adds the premise only for a trade that has one;
  - one line of the import guard test.

---

## 2. Production now

| Item | State |
|---|---|
| Checked | 8 Dec, 14:31 UTC |
| `/opt/autobot` | branch `deploy-23nov` at `d210374`, no tracked changes |
| `autobot-prices` | active since 11:24:45 UTC, PID 1887455 |
| `.env` | `MARKET_CONTEXT=on`, `REGIME_ADMISSION=on`, `STRATEGY_STP_STRUCTURAL=on`, `STP_AUTHORISES_ENTRIES=off`; no `REGIME_MANAGEMENT` line (off) |
| Phase 4 live | First regime admission at 12:40: a Bollinger bounce 5m buy at the range bottom, after the rejection at Major 12972.8–12981.1. Refusals by the regime alone include the 11:55 level reversal sell, the 12:30 slow grind and STP structural sells (mid-range), and the 12:50 and 13:00 bounce buys (chasing) |
| Open trades | None. The 12:40 Bollinger bounce 5m buy closed at 13:35 (12987.4). Any trade open at the restart is taken over **without a premise** and keeps its own exits only |

---

## 3. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:**
   - `/opt/autobot` still at `d210374` with no tracked changes;
   - no other session's edits in the checkout.
2. **Undo point:**
   - tag `pre-deploy-regime-management-20261208` at `d210374`;
   - back up `.env` as `.env.bak-20261208-regime-management`.
3. **Code:** fast-forward `deploy-23nov` to `7a19335` (`git merge --ff-only`), then push `deploy-23nov` and the tag.
4. **`.env`:** add one line (and a comment), no other change:
   ```
   REGIME_MANAGEMENT=on
   ```
5. **Check before restart:**
   - the settings load with `REGIME_MANAGEMENT`, `MARKET_CONTEXT` and `REGIME_ADMISSION` on;
   - the `.env` diff against the backup is exactly that line and its comment.
6. **Owner restarts `autobot-prices`.** The dashboard does not need a restart.
7. **Post-deploy checks** (§4).

**When:** at the owner's choice; after the 20:30 UK close is quietest. As at the last restart:
- the context's start-up pass delays the stream and trading by about 90 s;
- the regime decides nothing until the first context is published, up to about 6 minutes.

---

## 4. Post-deploy checks

| Check | Expect |
|---|---|
| Service | `autobot-prices` active, new PID; no traceback in the log |
| No warning | no "REGIME_MANAGEMENT ... on but MARKET_CONTEXT is off"; no "Market context not updated" |
| Context and admission | as after the last deploy: `current.json` updated each candle; ideas carry "market regime at entry" |
| First new trade | its opened record carries "premise: ..." (or "no premise"); `open_trades.json` holds its premise |
| First structural action | a trade-manager decision whose reason starts "structure: arrival / rejection / invalidation / continuation", confirmed by IG (a half close, a stop move, or a close), or "close not done" with its retry |
| Unchanged | existing exits recorded as before; STP structural's own breaks; the taken-over trade has no premise |

I will report each check, and the first structural action when one happens.

---

## 5. Undo

| Need | How | Restart |
|---|---|---|
| Stop trade management, keep admission | `REGIME_MANAGEMENT=off` | owner |
| Back to the code before | `git checkout pre-deploy-regime-management-20261208`, restore `.env.bak-20261208-regime-management` | owner |

With the switch off, the new code behaves as `d210374` (P5-FAC-1).

---

## 6. Approval asked

Deploy `7a19335` to `/opt/autobot` by steps 1–5, adding `REGIME_MANAGEMENT=on`, for the owner to restart
`autobot-prices`.

---

## 7. Deployed (8 December 2026)

**Owner's approval:** "Approved, proceed with the deployment steps".

**Steps 1–5 (about 14:35 UTC):**
- `/opt/autobot` was re-checked: `d210374`, no tracked changes, and the fast-forward was clean.
- Tag `pre-deploy-regime-management-20261208` created at `d210374` and pushed.
- `.env` backed up as `.env.bak-20261208-regime-management`.
- `deploy-23nov` fast-forwarded to `7a19335` and pushed.
- `.env` +2 lines: a comment and `REGIME_MANAGEMENT=on`. The production loader reads `REGIME_MANAGEMENT`,
  `MARKET_CONTEXT` and `REGIME_ADMISSION` as on and `STP_AUTHORISES_ENTRIES` as off.

**Owner's restart: LIVE from 14:36:41 UTC as PID 1893656.**

### Post-deploy checks (14:47 UTC)

| Check | Result |
|---|---|
| Service | Active, PID 1893656. No traceback, error or warning since the restart |
| No warning | No "... on but MARKET_CONTEXT is off"; no "Market context not updated" |
| Start-up | Context start-up line at 14:37:54 (about 73 s), then the IG login. "Trading ON: 0 open trade(s) taken over" at 14:38:09 |
| Context and admission | `current.json` updated at the 14:40 candle. The 14:40 range trade sell was refused with the regime's reason ("regime RANGING 12977.1-13007: ...") |
| Matches the replay | The context at 14:40, worked out from the stored candles, equals the live `current.json`: RANGING 12977.1–13007.0; the latest edge event rejected at the top, Major 12999.1–13010.1 (14:20, test 3); the up journey REJECTED; hourly ranging 12977.1–13007.0 |
| Taken-over trades | None, so no trade without a premise |
| First new trade and first structural action | **Not yet: no trade has opened since the restart.** The opened record will carry "premise: ...", and a structural action shows as a trade-manager decision starting "structure:" |
| Unchanged | STP structural's code is identical to `d210374`, and it gets no premise. Existing exits are unchanged |
