# Deployment request: exhaustion and reversal by confirmed structure (market intelligence Phase 6)

**Superseded (owner, 8 Dec 2026):** Phase 6 is not deployed separately. It goes in one consolidated deployment request
with the range trading corrections RT-1 to RT-3, after integration and a full suite. Kept for reference.

**For:** the owner's approval. **Nothing has been deployed.**
**Date:** Tuesday 8 December 2026.
**What:** Phase 6 (P6-D1 to P6-D6), behind `REGIME_EXHAUSTION`:
- X-1: the 4-hour journey's confirmed events, in admission and management;
- X-2: break-even on a developing reversal.

**Commit:** `9fa2f58` on branch `market-context-phase1` (pushed). It sits directly on production's `7a19335` (Phases 1–5).
**Tests:** full suite under the pre-commit check: 3,281 passed, 3 skipped. Every Phase 6 acceptance criterion passes
(`phase6_implementation_20261208.md`).

---

## 1. What changes in trading

With `REGIME_EXHAUSTION=on`:
- **The 4-hour journey** gets the same confirmations as the hourly journey: arrival with test counting, continuation
  through the zone, and rejection. Its destination map is re-planned at each 4-hour close. This replaces today's
  per-candle "arrived" reading, which flickers.
- **Admission** (with `REGIME_ADMISSION`, outside a range). While the 4-hour journey is at its destination (arrived,
  or rejected while the rejected zone is not yet behind price):
  - a continuation strategy in its direction is refused until the 4-hour journey continues through;
  - a rejection strategy against it must be inside the Phase 4 band against that zone.

  The Phase 4 rules decide first.
- **Management** (with `REGIME_MANAGEMENT`):
  - a journey trade whose hourly journey has no destination takes the 4-hour one: half close and break-even at
    arrival, close at its rejection;
  - the hourly layer's developing reversal against a journey trade in profit moves its stop to break-even once.
- **Limits:** it only tightens. It uses the existing confirmed paths and has no predictive exhaustion rule (P6-D3).
- **Unchanged:**
  - STP structural (no premise; its own exits), the planner, the order sender, the engine;
  - the Phase 4 and 5 rules themselves.

  STP authority and C2 stay off.

**On 4–8 December:** the 23 entries get the same admission result with Phase 6 on and off, and Friday's trend sells
stay admitted. Phase 6 matters when the larger move reaches its own destination after the hourly map has run out, or
in an established hourly trend. The week had neither.

**Start-up cost:** the context's start-up pass takes about **45 s longer** over a full week (Friday: 128 s instead of
84 s). It runs before the broker login, so the stream and trading start that much later after a restart. Early in
the week the cost is smaller.

**Another branch in progress (for the owner's attention):** another session is building the owner's range trading
corrections RT-1 to RT-3 on `range-trading-corrections`, from `7a19335`. It edits some of the same files:
`analyser/regime.py`, `strategies/common.py` and the switch files. Phase 6 does not rename `_band`, or change
`allowed()` or `check()`; the Phase 4 rules now sit in `_admission`, unchanged, behind a thin `admission()` wrapper.
Whichever of the two reaches production second must be merged onto the other and pass the full suite again before its
deployment.

---

## 2. Production now

| Item | State |
|---|---|
| Checked | 8 Dec, 16:26 UTC |
| `/opt/autobot` | branch `deploy-23nov` at `7a19335`, no tracked changes |
| `autobot-prices` | active since 14:36:41 UTC, PID 1893656 |
| `.env` | `MARKET_CONTEXT=on`, `REGIME_ADMISSION=on`, `REGIME_MANAGEMENT=on`, `STRATEGY_STP_STRUCTURAL=on`, `STP_AUTHORISES_ENTRIES=off`; no `REGIME_EXHAUSTION` line (off) |
| Phase 5 live | No trade has opened since its restart, so no structural action yet |
| Open trades | None. A trade open at the restart is taken over as usual, with any premise it was saved with |

---

## 3. Steps

I do steps 1–5, the owner does step 6, and I do step 7.

1. **Check again just before:**
   - `/opt/autobot` still at `7a19335` with no tracked changes;
   - no other session's edits.
2. **Undo point:**
   - tag `pre-deploy-regime-exhaustion-20261208` at `7a19335`;
   - back up `.env` as `.env.bak-20261208-regime-exhaustion`.
3. **Code:** fast-forward `deploy-23nov` to `9fa2f58`, then push it and the tag.
4. **`.env`:** add one line and its comment:
   ```
   REGIME_EXHAUSTION=on
   ```
5. **Check before restart:**
   - the settings load with `REGIME_EXHAUSTION`, `REGIME_MANAGEMENT`, `REGIME_ADMISSION` and `MARKET_CONTEXT` on;
   - the `.env` diff against the backup is exactly that line and its comment.
6. **Owner restarts `autobot-prices`.** The dashboard does not need a restart.
7. **Post-deploy checks** (§4).

**When:** at the owner's choice; after the 20:30 UK close is quietest. Expect the stream and trading about
45 s later than at the last restart.

---

## 4. Post-deploy checks

| Check | Expect |
|---|---|
| Service | Active, new PID; no traceback or warning |
| Context | Start-up line logged, then the broker login; `current.json` updated each candle. Its `h4_journey` has a `status` (UNDER WAY / ARRIVED / REJECTED) |
| Matches the replay | The live context, the 4-hour journey's status, destination and tests included, equals the one worked out from the stored candles |
| Admission | Ideas carry "market regime at entry"; a Phase 6 refusal starts "4-hour journey: ..." |
| Management | A Phase 6 action is a trade-manager decision "structure: arrival ... (no hourly destination)" or "structure: developing reversal ...", confirmed by IG |
| Unchanged | STP structural's own exits; existing exits; Phase 4 and 5 decisions |

I will report each check, and the first Phase 6 refusal or action when one happens.

---

## 5. Undo

| Need | How | Restart |
|---|---|---|
| Stop Phase 6, keep Phases 1–5 | `REGIME_EXHAUSTION=off` | owner |
| Back to the code before | `git checkout pre-deploy-regime-exhaustion-20261208`, restore `.env.bak-20261208-regime-exhaustion` | owner |

With the switch off, the new code behaves as `7a19335` (P6-FAC-1).

---

## 6. Approval asked

Deploy `9fa2f58` to `/opt/autobot` by steps 1–5, adding `REGIME_EXHAUSTION=on`, for the owner to restart
`autobot-prices`.
