# Phase 6 implementation: exhaustion and reversal by confirmed structure

**Programme:** Market intelligence and trading profitability (`market_intelligence_roadmap.md`)
**Phase:** 6 of 6, exhaustion and reversal integration.
**Status: built and functionally verified (`9fa2f58`); not deployed.** It is on branch `market-context-phase1`, behind the
switch `REGIME_EXHAUSTION` (off if left out; needs `MARKET_CONTEXT`). Deployment is a separate request for the
owner's approval.
**Date:** Tuesday 8 December 2026.
**Approval:** P6-D1 to P6-D6 (owner, 8 December 2026: break-even at a developing reversal; the termination recorder
kept as research outside the programme; a switch of its own). Design: `phase6_exhaustion_reversal_design_20261208.md`.
**Production:** unchanged (`7a19335`, Phases 1–5 live).

---

## 1. What was built

| File | Change |
|---|---|
| `analyser/journey.py` | `H4JourneyTracker`: the 4-hour journey with the hourly journey's own confirmation rules, on the same code path. These are arrival (3-pip touch, tests, re-armed when wholly clear), continuation (2 closes beyond the far edge, then the next Major zone) and rejection (2 closes back beyond the near edge). Its direction and origin come from the 4-hour layer; its condition class is not read. `H4JourneyLayer` gains `status`, `destination_tests`, `rejected_at` and `passed`, all empty while the switch is off. `h4_confirmed` puts the tracker's values in the layer |
| `analyser/context.py` | With the switch on, the context engine steps the tracker on every candle from the anchor, on the re-plan at the last 4-hour close. Off, no tracker runs and the layer is exactly as before |
| `analyser/regime.py` | `exhaustion_admission` (X-1 in admission), run by `admission(..., exhaustion=True)` after A-1 to A-4, which are unchanged (now `_admission`). `h4_premise` and `exhaustion_event`: X-1 in management, and X-2 |
| `strategies/common.py` | The switch passed to admission, the premise and the structural event |
| `trade_manager/manager.py` | The developing-reversal event: break-even if the trade is in profit (through `_structure_break_even`), otherwise recorded and left to its stop |
| `analyser/context_report.py` | A "4-hour journey" section in the daily review, only when it has events (off: the review as before) |
| `config/switches.py`, `.env.example`, `docs/SETTINGS.md`, `docs/ANALYSER.md` | The switch, documented |
| Tests | `tests/technical/test_regime_exhaustion.py` (20), `tests/functional/test_regime_exhaustion_real_candles.py` (3); the import guard allows the new functions in `strategies/common.py` |

**No change to:**
- STP structural, the planner, the order sender, the engine;
- the existing exits;
- the Phase 4 rules A-1 to A-4 and the Phase 5 rules M-1 to M-7.

STP authority and C2 are not read.

---

## 2. Differences from the design

1. **The 4-hour journey's destination map is re-planned at each 4-hour close, not each hour.** Re-planning every
   hour made the context's start-up pass over a full week about 4× slower (345 s instead of 84 s), delaying the broker
   login on every restart. The 4-hour direction changes only at a 4-hour close, so the 4-hour cadence is the layer's
   own. Arrival, continuation and rejection are still checked on every 5-minute candle. **Cost: about 45 s more
   start-up over a full week** (128 s instead of 84 s on Friday). This adds to the 90 s start-up delay already noted.
2. **A 4-hour rejection counts only while the zone it was rejected at is not yet behind price** (J-4's own rule).
   Without this, the Thursday 23:00 rejection at 12948.8–12960.3 kept blocking Friday's 07:10, 07:40 and 07:45 trend
   sells. Price was already below that zone, but the re-plan had redrawn the destination as the overlapping zone
   12938.7–12950, so no continuation was counted. Those sells must stay admitted (RB-6), and the design said X-1 adds
   nothing there. With the rule, it adds nothing.
3. **A Phase 4 refusal stands first.** X-1's reason appears only when A-1 to A-4 admit. On Friday 08:20–08:50 the
   hourly AT BARRIER rule already refuses continuation; X-1 would refuse it too (shown directly in the test).

---

## 3. Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| P6-FAC-1 off changes nothing | **Pass** | Off: no tracker runs and the 4-hour layer is the per-candle reading. Admission equals Phase 4's (`_admission`); management equals Phase 5's (no `h4` in the premise, no developing-reversal event). The 23 entries of 4–8 December get the same result with Phase 6 on and off |
| P6-FAC-2 the 4-hour journey on Friday | **Pass** | One arrival at Major 12938.7–12950 at 08:15 (test 1), steady at 08:25–08:40 where the old flag read arrived / not / arrived. Continued through at 08:55, then "no Major destination in the map" |
| P6-FAC-3 X-1 admission | **Pass** | At 08:20 and 08:50 a continuation sell gets "continuation into the 4-hour journey's destination waits". At 09:25 the slow grind sell stays admitted |
| P6-FAC-4 X-1 management | **Pass** | Synthetic: a journey trade with no hourly destination takes the 4-hour one. Arrival gives M-2 once; rejection gives M-3. Arrived before entry gives no M-2; an hourly destination decides first |
| P6-FAC-5 X-2 | **Pass** | Synthetic: a developing reversal after entry moves the stop to break-even once if in profit. Not in profit: recorded, nothing moved. A tighter stop is kept. The confirmed reversal still closes it |
| P6-FAC-6 no STP authority, C2, condition class or broker | **Pass** | Source checks on the Phase 6 functions; STP structural gets no premise (Phase 5 test) |
| P6-FAC-7 live paths | **Pass** | The break-even goes through `_move_stop` (confirmed by IG, existing retries), as Phase 5's |

---

## 4. Tests

- **Phase 6:** 20 technical and 3 functional tests passed.
- **All technical tests:** 2,721 passed.
- **Phases 1 to 5:** unchanged and passing.
- **Full suite (pre-commit, commit `9fa2f58`):** 3,281 passed, 3 skipped (50 min). Branch pushed.

## 5. Next step

Phase 6 is built and functionally verified. **Deploying it is the owner's decision.** The request will cover:
- fast-forwarding `/opt/autobot` to the Phase 6 commit;
- one `.env` line, `REGIME_EXHAUSTION=on`;
- a price-service restart by the owner (about 45 s more start-up);
- an undo tag and a `.env` backup;
- post-deploy checks.

With Phase 6 the six-phase programme is complete.
