# Deployment request: Market Context with strategy admission (market intelligence Phases 1–4)

**For:** the owner's approval. **Nothing has been deployed.**
**Date:** Tuesday 8 December 2026.
**What:** Phases 1–4 together:
- the Market Context;
- the price journey;
- the market regime;
- its first trading use, strategy admission by the regime (PD-08, P1-D8, P4-D6).

**Commit:** `d210374` on branch `market-context-phase1` (pushed). It sits directly on production's `92dc2be`:
`92dc2be → 109f28d → c98969e → 1700584 → d210374`.
**Tests:** full suite under the pre-commit check: 3,214 passed, 3 skipped. Every acceptance criterion of Phases 1–4
passes on the stored candles of 4–8 December.

---

## 1. What changes in trading

With both switches on:
- **In a confirmed range (RANGING):**
  - Continuation strategies (slow grind, EMA pullback, breakout, Asian range breakout) are refused until the hourly
    layer confirms a breakout.
  - Rejection strategies (range trade, level reversal, both bounces, session sweep, New York open reversal, **STP
    structural**) are admitted only when two things hold. First, the range's latest edge event is at their own
    boundary: a sell at the top, a buy at the bottom, testing or rejected. Second, the entry is inside the band
    between that edge zone and the first inner Major or Moderate zone (no chasing).
- **At a journey's destination (AT BARRIER, REVERSAL RISK):**
  - continuation into the destination is refused until the journey continues through it;
  - a rejection strategy against the journey follows the same band.
- **TREND, EMERGING, CORRECTION, or no context:** nothing changes.
- **The regime only refuses.** All existing checks, filters, stops, targets, the trade manager and STP structural's
  own watcher are unchanged. STP authority and C2 stay off (`STP_AUTHORISES_ENTRIES=off`; C2 runs only behind it).

**On 4–8 December** this refuses the Monday continuation buys in the range, the mid-range sells, both Tuesday 07:45
sells and the Tuesday 09:22 STP structural buy. It admits the Monday 09:40, 11:35 and 13:15 edge entries, and leaves
Friday's breakout sells to the existing checks (Phase 4 design §5). **The accepted cost (P4-Q2):** it also refuses
winners like Monday's 06:20 and 08:02 EMA pullback buys.

**Also new:** `data/market_context/GBPUSD/` holds:
- `current.json`;
- `context_changes.jsonl`, an append-only record of every layer change and regime change, with its cause;
- `daily/<date>.md`, the daily review.

---

## 2. Production now (checked 8 Dec, 11:11 UTC)

| Item | State |
|---|---|
| `/opt/autobot` | branch `deploy-23nov` at `92dc2be`, no tracked changes (untracked research files only) |
| `autobot-prices` | active since 7 Dec 22:36:36 UTC, PID 1858091 |
| `.env` | `STRATEGY_STP_STRUCTURAL=on`, `STRUCTURE_OBSERVE=on`, `STP_AUTHORISES_ENTRIES=off`; no `MARKET_CONTEXT` or `REGIME_ADMISSION` line (both off) |
| Open trades | 1: level reversal buy `AB261208110618-cefe3f2c` (11:06 UTC). It is taken over at restart as usual |

---

## 3. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:** `/opt/autobot` still at `92dc2be` with no tracked changes, and no other session's
   edits in the checkout (it is shared).
2. **Undo point:**
   - tag `pre-deploy-market-context-20261208` at `92dc2be`;
   - back up `.env` as `.env.bak-20261208-market-context`.
3. **Code:** fast-forward `deploy-23nov` to `d210374` (`git merge --ff-only`), then push `deploy-23nov` and the tag.
4. **`.env`:** add two lines (no other change):
   ```
   MARKET_CONTEXT=on
   REGIME_ADMISSION=on
   ```
5. **Check before restart:**
   - the settings load with both switches on;
   - the `.env` diff against the backup is exactly those two lines.
6. **Owner restarts `autobot-prices`.** The dashboard does not need a restart.
7. **Post-deploy checks** (§4).

**When:** at the owner's choice. The quieter the market the better; after the 20:30 UK close is quietest. The open
trade, if any, is taken over as at every restart.

**Start-up:**
- The context replays the trading week once at start-up, about 70 s, then about 0.1 s a candle (P2-I5 (a)).
- Until the first context is published (the first candle close after the restart, plus that replay), ideas carry
  "no regime" and only the existing checks decide.
- **The regime refuses nothing for up to about 6 minutes after the restart.**

---

## 4. Post-deploy checks

| Check | Expect |
|---|---|
| Service | `autobot-prices` active, new PID; no traceback in the log |
| Context | log line "[GBPUSD] Market context from <anchor>: ..." once; `data/market_context/GBPUSD/current.json` written after the first candle, with the regime (at present RANGING 12975.3–13007.0 or its successor) |
| No warning | no "REGIME_ADMISSION is on but MARKET_CONTEXT is off"; no "Market context not updated" |
| Ideas | the next ideas in the book carry "market regime at entry: ..."; any regime refusal has a reason starting "regime ..." |
| Unchanged | candles stored on time; analyser states recorded; STP structural and the planner running; the open trade managed |
| Matches the replay | `current.json`'s regime equals the context worked out from the stored candles at the same time (determinism, P1-FAC-1) |

I will report each check, and the first regime refusal or admission when one happens.

---

## 5. Undo

| Need | How | Restart |
|---|---|---|
| Stop the regime refusing, keep the context | `REGIME_ADMISSION=off` | owner |
| Remove the context too | also `MARKET_CONTEXT=off` | owner |
| Back to the code before | `git checkout pre-deploy-market-context-20261208`, restore `.env.bak-20261208-market-context` | owner |

With both switches off, the new code behaves as `92dc2be` (P4-FAC-1, and Phases 1–3 read by nothing in trading).

---

## 6. Approval asked

Deploy `d210374` to `/opt/autobot` by steps 1–5, with `MARKET_CONTEXT=on` and `REGIME_ADMISSION=on`, for the owner to
restart `autobot-prices`.

---

## 7. Deployed (8 December 2026)

**Owner's approval:** "Approved, proceed with the deployment steps".

**Steps 1–5:**
- `/opt/autobot` was re-checked: 92dc2be, no tracked changes.
- Tag `pre-deploy-market-context-20261208` created at 92dc2be and pushed.
- `.env` backed up as `.env.bak-20261208-market-context`.
- `deploy-23nov` fast-forwarded to `d210374` and pushed.
- `.env` +3 lines: a comment, `MARKET_CONTEXT=on`, `REGIME_ADMISSION=on`. The production loader reads both as on;
  `STP_AUTHORISES_ENTRIES` stays off.

**Owner's restart:**
- PID 1887282 started at about 11:23 and was stopped (SIGTERM) at 11:24:44.
- **LIVE from 11:24:45 UTC as PID 1887455.**

### Post-deploy checks

| Check | Result |
|---|---|
| Service | Active, PID 1887455; no traceback or error. The store check, levels and analyser replay were normal. Trading ON: 1 open trade taken over (11:26:16) |
| Context start-up | "[GBPUSD] Market context from 2026-11-29T21:00:00Z: ..." at 11:26:15. `current.json`, `context_changes.jsonl` and `daily/` were written |
| No warning | No "Market context not updated"; no "REGIME_ADMISSION is on but MARKET_CONTEXT is off" |
| Matches the replay | The context at 11:24:45 worked out from the stored candles equals the live `current.json` in every layer (daily, 4-hour, hourly, barriers, journey, 4-hour journey, regime) |
| Live updates | At 11:30 the context updated: the hourly false breakout back below 13007.0 at 11:25, the up journey's breakout rejected, regime REVERSAL RISK up → **RANGING 12977.1–13007.0**, testing the top Major 12999.1–13010.1 (test 1). The 5-minute "emerging trend up" is flagged as "a move within the range, not a new trend" |
| Ideas | The 11:25 candle's ideas (two bounce sells, refused by the existing checks) had no regime. The context of the candles before 11:25 was never published, because the 11:20 candle arrived during the start-up pass: the expected start-up window. The regime's reading goes into each sent trade's order record (its steps), and a regime refusal into `decisions.jsonl` as `blocked_by`. **The first regime refusal or admission has not happened yet** |

**Finding (start-up):**
- The context's start-up pass runs in the price service's first after-candle step, **before the IG login and the trading
  take-over**. It took about 90 s (11:24:46 → 11:26:15), so the price stream and trading started about 90 s later
  than before.
- §3 described the cost as the regime refusing nothing for a few minutes; it did not say the stream itself was
  delayed. The cost is the one accepted in P2-I5 (a), but its effect is wider than §3 said.
- No action taken. A start-up pass moved after the login is for the owner to decide.
