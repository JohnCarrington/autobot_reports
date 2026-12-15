# Post-exhaustion consolidation: design investigation (the narrower alternative to P-1)

**AutoBot, server 167 (London), GBP/USD, 15 December 2026. Investigation and proposal only.**

Nothing was built or deployed. Production is unchanged (`5b5019e`, PID 2229529).

- The rule was tried as a temporary patch on the analyser's own replay, in the scratchpad, outside the branch.
- It covered the analyser only, for every recorded week from 1 Nov to 15 Dec.
- No profitability replay was run and no totals are given.

## Owner's decisions in force

- **P-1** (`ANALYSER_CONSOLIDATION_STRUCTURAL_RESTART`) stays **OFF**. It failed functional acceptance and is not approved for activation.
- The qualifying level list is **not** the underlying problem (agreed).
- **P-2** (`ANALYSER_SLOW_TREND_FAILED_EXTENSION`) remains a candidate for independent deployment once the full regression suite passes. See section 6 for a new finding that bears on that.

## 1. Proposed design: the post-exhaustion consolidation condition (PEC)

**Begins** when an emerging trend in direction *d* settles into consolidation by the consolidation reading, while it carries a recorded **failed extension**.
- A failed extension is the ST-2 pullback: a failed bounce, then a new extreme that did not pass the trend proof (P-2's evidence).
- The analyser keeps:
  - the **exhausted direction** *d*;
  - the **extreme E** of the preceding move (`extreme`, the failed extension's high or low).

**Does not begin** (ordinary consolidation, behaviour unchanged):
- a proved trend that "ran out of steam" (a pause in a healthy trend);
- an emerging trend that was cancelled (back beyond its level, or back inside the bands);
- an emerging trend that faded (24 candles, the existing fade);
- an emerging trend that settles without ever extending (no pullback recorded);
- exits through the 100 EMA or the ranging reading from a trend;
- the week's start.

**Persists** while the state is consolidation or ranging (moving between the two keeps it). E does not move. No time limit: no new number.

**Ends** when the analyser leaves consolidation or ranging by any route, or at the weekly reset (existing).
- **Exhausted direction (*d*): genuine renewed progress is required.**
  - The existing band breakout (a close beyond a band from consolidation; 2 closes from ranging) restarts, as now.
  - A confirmed strong-level rejection restarts only if its **confirming close is beyond E**: a completed close beyond the previous extreme.
  - A rejection that closes inside E does **not** restart. The state's evidence would say why.
- **Opposite direction: unchanged.** The existing rules apply: band breakout, or confirmed strong-level rejection.
  - Exhaustion adds no route and authorises no opposite trade.
  - The possible-reversal requirements (30-pip move plus a confirmed level rejection) are untouched; PEC is not a reversal signal.

**Existing machinery and parameters used:**
- the consolidation reading;
- the ST-2 pullback tracking and the trend proof (failed extension);
- `extreme`;
- the band breakout;
- the rejection confirmation and strong levels;
- `persistence_candles`.

No new number.

## 2. Confirmation mechanisms assessed (the same episodes, all recorded weeks)

| Variant | Rule in the exhausted direction | Existing trades whose entry state changes (vs P-2 alone) | Verdict |
|---|---|---|---|
| **C2 (proposed)** | breakout as now; a rejection restarts only with its close beyond E | **14 Dec 19:38 EMA pullback sell refused** (consolidation). Nothing else in 7 weeks | Proposed |
| C1 | breakout only; no rejection restart | same trades as C2, but it delays the genuine resumptions on 3 Nov and 11 Nov further than C2 | Stricter, no gain |
| C4 | any restart (breakout too) needs a close beyond E | 19:38 refused, **and the 15 Dec 00:48 slow grind sell (+10.5) refused**: breakouts before 01:00 did not exceed 12839.6 | Rejected: costs a winner |
| C2R | C2, plus opposite-direction breakouts blocked during PEC | refuses **10 Nov** 11:50 and 13:11 breakouts, the 13:30, 13:56 (+17.1) and 15:19 (+37.8) slow grinds; 10 Dec 11:25 | **Rejected**: blocks genuine reversals (10 Nov fell 13458 → 13390). Opposite recognition must stay as it is |

Conclusions:
- **The existing breakout is the right confirmation in both directions.** Requiring the breakout to exceed E as well (C4) costs a genuine continuation.
- **A completed close beyond E is the right test for a rejection restart in the exhausted direction (C2).** It separates "turning at the box edge" from "renewed progress".

## 3. Evidence: is it general or fitted to 14 December?

**PEC episodes.** With production's switches plus P-2, in UK and overnight hours, 1 Nov – 15 Dec:
- **17 episodes in 7 weeks**, about 2.4 a week. 5 also occur without P-2.
- **Ended in the opposite direction: 10.** Unchanged by the design.
- **Ended in the exhausted direction: 7.**
  - 2 by a band breakout: allowed, unchanged.
  - **5 by a rejection whose close was inside E**: the ones C2 would hold.

**What happened after each held rejection.** This uses hindsight, for evaluation only:

| Episode (exhausted direction, E) | Held rejection | Price afterwards | Under C2 |
|---|---|---|---|
| 3 Nov, up, 13415.3 | 12:50, close 13409.8 | **genuine resumption**: a close beyond E 20 minutes later (13:10); 17 pips beyond E within 2 hours | restarts at 13:10 (a rejection closing at 13418.9, beyond E). 20 minutes later, no trade affected |
| 11 Nov, down, 13345.5 | 03:25, close 13348.3 | **genuine resumption** (overnight): beyond E at 03:45 | restarts at 03:45. 20 minutes later, no trade affected |
| 26 Nov, up, 13122.9 | 15:30, 17:50, 18:20, 19:45 | **no progress**: no close beyond E in 8 hours; ended by a breakout down at 21:55 | holds consolidation. Correct |
| 2 Dec, up, 13018.0 | 20:05, close 13015.8 | **no progress**: no close beyond E in 8 hours | a band breakout at 20:10 restarts anyway (existing route). Five minutes, no trade affected |
| 14 Dec, down, 12839.6 | 19:25, 19:45, 20:10, 20:45 | **no progress**: next close beyond E at 01:00 (5h35 later) | holds consolidation; 19:38 refused; breakout restart at 21:55 (after hours) |

- In 3 of the 5 cases there was no renewed progress: 26 Nov, 2 Dec, 14 Dec.
- In the 2 genuine resumptions, the move was recognised 20 minutes later, at the first close beyond E, and no trade was affected.
- No other recorded trade changed state in 7 weeks.

**Assessment.**
- The rule behaves the same on the four episodes that did not motivate it as on 14 Dec. It holds where no progress followed and recognises progress when it comes.
- It is not a 14 Dec-only patch in mechanism.
- But the **sample is small** (5 held cases, one trade-level effect). **Statistical generality is UNVERIFIED.**
- The new-idea limitation (section 6) also applies.

## 4. Risks to healthy trend trading

1. **Delayed resumption.** A genuine resumption that restarts by a rejection inside E waits for a close beyond E or a band breakout (3 and 11 Nov: 20 minutes). Early continuation entries in that window are refused by the state table.
2. **Grinding resumption.** A slow resumption that never closes beyond a band or E stays in consolidation, and slow grind (trend only) cannot trade it. No recorded case; UNVERIFIED.
3. **Depends on P-2 for the 14 Dec case.** With slow trend on, the 14 Dec emerging trend never settles without P-2, so PEC would never begin. P-2's own side effect (section 6) comes with it.
4. **Healthy trends are untouched by construction.** A proved trend's consolidation is ordinary; pullbacks, the proof, the 100 EMA exit and fading are unchanged.
5. **No reversal is authorised by exhaustion.** Opposite routes are unchanged (C2R showed that restricting them blocks genuine reversals).

## 5. Acceptance criteria (for a build, if approved)

| Ref | Criterion |
|---|---|
| PEC-1 | Begins only on an emerging trend settling into consolidation with a recorded failed extension; never from a proved trend, a cancel, a fade, an emerging trend without extension, or the week start (technical tests) |
| PEC-2 | Holds d and E; persists through consolidation ↔ ranging; ends on any exit from consolidation/ranging or the weekly reset |
| PEC-3 | Exhausted direction: band breakout restarts as now; a rejection restarts only with its confirming close beyond E; held rejections are noted in the evidence |
| PEC-4 | Opposite direction: identical to production (breakout or strong-level rejection); no possible-reversal change |
| PEC-5 | Switch off: identical to production (parity on all recorded weeks) |
| REF-14D | 14 Dec: consolidation 19:15; no restart at 19:25/19:45/20:10/20:45; **19:38 refused**; 08:46, 08:47, 08:51, 11:21, 14:30 unchanged; 16:05 possible reversal still cancelled; no reversal from exhaustion |
| REF-15D | 15 Dec 00:48 slow grind still admitted (trend down) |
| REF-23N | 23 Nov 10:21, 10:57, 14:39, 14:50 admitted (unchanged) |
| REF-08D | 8 Dec slow trend up 17:20–21:55 unchanged (ST-2's own case) |
| REF-OTHER | 13 Nov, 18 Nov, 4 Dec, 7 Dec: no entry state changed |
| GEN-1 | All recorded weeks: entry state changes limited to those listed in section 3; each held rejection listed with what followed |
| IDEA-1 | **New ideas:** a targeted idea-level check on the reference days (which ideas the changed states would newly allow, notably breakout ideas on new consolidation → emerging transitions). Short and bounded, needs approval. Not done: the state-at-trade method sees existing trades only |
| LIVE | Live operation UNVERIFIED until deployed |

## 6. New finding on P-2 deployed alone

Comparing P-2 alone with production across **all 7 recorded weeks** (not only the reference days), **two existing trades change state**:

| Trade | Production today (slow trend on) | With P-2 | Result when it traded live (before slow trend was activated) |
|---|---|---|---|
| 10 Nov 09:10 breakout sell | refused (consolidation) | **admitted** | −6.0 |
| 10 Dec 11:25 breakout sell | refused (emerging up) | **admitted** | −12.0 |

**Why.**
- Both are opposite-direction band breakouts out of a post-exhaustion consolidation.
- Today's ST-2 suppresses that consolidation. P-2 restores it, so a single band close starts the opposite emerging trend and the breakout strategy can trade it. That is the pre-14-Dec behaviour.
- P-2 alone refuses no trade in 7 weeks; on 14 Dec it adds consolidation readings but not the 19:38 refusal.

**Correction to my earlier statement.** I said P-2 "changes no entry state on the reference days". That holds for the eight reference days. It does not hold across all recorded weeks (the two trades above). Separately, the state-at-trade method cannot see ideas newly created by changed states (IDEA-1).

**On deploying P-2 independently.**
- Technically it can be deployed on its own once the suite passes: it is independent of P-1, and parity holds with it off.
- On the evidence, P-2 alone shows **no trade-level benefit and two re-admitted losing breakouts** in 7 weeks. Its value is as the foundation of the PEC rule (it supplies the failed-extension consolidation that PEC starts from).
- **Recommendation:** decide P-2 together with the PEC design, rather than deploying P-2 alone. If you still want P-2 alone, accept the two cases above, and IDEA-1 should be done first.

## 7. Decisions for the owner

1. Approve, amend or reject the PEC design (section 1), confirmation C2 (section 2) and the acceptance criteria (section 5), for a build on the existing branch with its own switch, off if left out.
2. P-2: deploy alone (accepting section 6), or hold it to be decided with PEC (**recommended**).
3. Approve the short targeted idea-level check (IDEA-1) on the reference days, to run outside trading hours.

Nothing will be built or deployed without your approval.
