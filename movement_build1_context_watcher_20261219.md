# AutoBot movement-led delivery — Build 1 result: five-scale context + price watcher
19 December 2026 | Research worktree only | No production change, no P&L replay, no rule activation

Instruction: autobot_movement_led_delivery_roadmap_20261219.md (autobot_reports 3e8acf8), Build 1. This is the first
integrated result the roadmap asks for before it is expanded.

## 1. Where it stands, in one paragraph
The higher-timeframe context is **built and working** in the existing movement worktree. It runs W1, D1, H4, H1 and M5
side by side on one clock and one price stream, from the existing providers. It reads each candle point in time, at
the moment the production candle builder would have stored it, and rebuilds identically after a restart. It keeps a
daily downtrend, a 1H rally and a 5M sell leg separate. The **price watcher's evidence is not demonstrated useful**
under the decision rule that was pre-registered before the runs, at any scale, on either fresh period. The watcher is
the episode layer on the frames' references, with ticks where they were recorded. Its evidence is mostly
well-founded: 85–99% of the M5 breaches that held at a close came after the reference movement had already turned.
But it comes late: about 20 min / 9 pips after the turn at M5, 2–3 hours at H1 and days at H4. Ticks bring it about
5 minutes earlier than bars. By the roadmap's own rule, migration does not start on this reading. Build 2 (STP) is
also still waiting for the A–C restart (section 2).

## 2. Production and queue (verified, not inferred)
- **Service process:** autobot-prices PID 88452, started Fri 18 Dec 06:15:51 UTC.
- **Checkout at that start:** efc7754 (checked out 17 Dec 21:48:30). **Running code = efc7754.**
- **Checkout now:** /opt/autobot is at e6e8fad (A–C), checked out 18 Dec 23:55:28.
  - **The A–C restart has not happened.**
  - Restart and verification belong to the unified-architecture session. Nothing was touched.
- **Consequence:** under the approved order, Build 2 (sequential STP) starts only after that restart is verified.
- **Not disturbed:** the STP sequential 7–18 Dec verification (sim.py FP, PID 124201) is still running.
- **This work:** production, .env, the functional matrix and the queue are all unchanged.

## 3. What was built (worktree ~/worktrees/movement-recovery-20261218, branch research/movement-recovery-20261218)

### Foundation and supplied code
- **Base commit:** the 18 Dec study files had been staged but never committed (the commit was queued behind the full
  suite). They are committed now as the base commit.
- **Five-timeframe patch:** `five_timeframe_foundation.patch` applied unchanged to `movement.py`. `test_five_timeframes.py`
  copied unchanged.
- **test_adapters.py:**
  - Its "foundation unchanged" check now proves something stronger: `movement.py` = supplied v1 + exactly the
    published patch.
  - The 26 original foundation tests and the 9 new contract tests pass.
- **swing_ledger.py:** copied unchanged from autobot_reports h4_research_review/comparison (sha256 11ce946d…).
  - Its 4 standalone tests pass.
  - The 2 fixture-parity tests need the C1 fixture archive, which is not on this server (as the Williams report
    says).

### New: htf_context.py, the five-scale observer

**Providers.** Every one is an existing provider; no number was added.

| Frame | Structure source | Range |
|---|---|---|
| 1d | `planner.structure.swings/structure` on the store's daily candles: the exact call in analyser/context.py and planner/assess.py (3/110/6; break P-B10/11) | none (no approved rule) |
| 4h | `dominant_structure` (candidate C) | none |
| 1h | Market Context hourly layer (HourlyView/HourlyClassifier) | its ranging box |
| 5m | the original strict 3/3 swing shape | none |
| 1w | **no approved weekly rule exists.** Research reading only: Williams W1 formations + the existing P-B12 sequence rule. No weekly break event is sent | none |

Williams W1/W2/W3 promotions are recorded on every frame as reference facts, never as direction.

**True availability.** Each daily and weekly candle is read when `prices/builder.build_due` would have stored it.
- Daily candles usually hold 284–287 of 288 parts, so production stores them at **00:05**, not 00:00.
- Friday's daily and weekly candles are stored only when the **first Sunday 5-minute candle** arrives (21:05 UTC). The
  first Sunday prices are seen before them.
- The production store on Saturday 19 Dec confirms this: it holds no 18 Dec daily candle and no 14–18 Dec weekly
  candle.

**Warm rebuild.** Every structure reading the providers would have published (all weekly and daily closes, plus four
weeks of 4h closes) is replayed in time order before any price is observed. So the last established leg does not
depend on where a run starts.
- This was a defect found during the work: reading only the latest fact lost the weekly "down" leg carried through
  the November weekly contraction.
- Each leg's extreme so far is seeded from completed hourly candles since its origin became known. It is labelled
  `extreme_seeded`, and no intrabar time is claimed.

**Phases.** Each phase is relative to the frame's own last established leg:
- established, opposite_established, restored
- continuation, correction
- failed_extension_swing (a confirmed lower high in an up leg; a fact, not a reversal)
- breach_unconfirmed, breach_held, reclaimed
- invalidated (by the frame's own rule only)
- range, mixed, unknown, gap_unresolved

A mixed or range *reading* never deletes the last established leg.

**Breach episodes (the watcher).** Raw crossings of a frame's protected reference are grouped into one episode
without adding a number.
- **Open:** at the first observation beyond (tick time, or the bar end without ticks).
- **Resolved by the completed M5 close:** back inside gives `failed_breach_closed_inside`; still beyond gives
  `breach_held_at_m5_close`, reported once.
- **Or superseded** by the frame's own structure.
- **Scale:** on 15–18 Dec, about 1,200 raw M5 tick crossings became 63 episodes.

**Read contract.** `premise_evidence(observer, tf, up|down)` returns support / contradict / unresolved for one
premise on its own frame, with the defining event. It is never a permission.

**Not changed:** the production tick hook and service routing. The observer takes ticks as (time, bid, offer), the
shape `prices/service._tick_hook` delivers.

**Build 1b:** `LocalEpisodes` runs the same episodes on the latest Williams W1 formation against the leg (the
roadmap's "earlier reference").

### Tests
`test_htf_context.py`: 15 tests on the real copied store and synthetic contracts.
- A prefix to 09:00 is identical whether the run stops there or goes on to 22:00 (no look-ahead).
- Rebuild is deterministic.
- Restart mid-week gives the same 1w/1d/4h legs.
- The last established leg is independent of the start (the defect test).
- No reference is used before it is known.
- Daily reads at 00:05; weekly reads at the Sunday open, after the first Sunday prices.
- A weekend gap marks every frame.
- Bars are used only where no tick exists.
- Episodes are fewer than raw crossings.
- Flicker gives one episode; held is reported once; structure supersedes.
- Duplicate or equal-time ticks add nothing.
- Premise verdicts are frame-local.

**Totals:** 60 module tests pass (26 foundation + 10 adapter + 9 five-scale + 15 Build 1), plus 4 standalone ledger
tests. The bot's full suite (tests/, 4,180 tests) runs in the commit hook. No bot code was changed.

Source hashes (sha256, first 12 characters):
```
d5b1ce7f28e4  htf_context.py
2b5da4e256c2  build1_accept.py
eeca940cce25  test_htf_context.py
08eda64cb428  control_18dec.py
```

## 4. Acceptance: pre-registered, fresh periods
- **PREREGISTRATION_BUILD1.md** (sha256 772ed60b…, logged before any run):
  - Test period: 2–13 Nov 2026, not used by the 18 Dec study (diagnosis 7–18 Dec, holdout 16–27 Nov).
  - Reference movements: unchanged (1H 3/20/6, 4H 3/40/6, 5M zigzag).
  - Rule: price evidence counts as useful only if (a) held episodes are "already turned" more often than failed ones,
    **and** (b) a held episode precedes the frame's structural recognition on more than half the recognised turns.
- **PREREGISTRATION_BUILD1B.md** (edd06167…, before its run): the one change is the W1 local reference.
  - Period: the remaining unused week, 30 Nov–4 Dec.
- **Ticks:** none exist for either fresh period. The tick store starts on 14 Dec, so 14–18 Dec is shown, labelled as
  *not independent*.

Columns:
- **turns:** reference turns.
- **no held:** turns with no held episode against the old leg (misses).
- **held** / **failed:** episode counts.
- **% turned:** the share "already turned" when the episode opened.
- **lag:** median from the reference turn.
- **held first:** decision rule (b).
- **structural rec.:** the frame leg's recognition, unchanged study code.
- **opp:** time against the move.

| run | tf | turns | no held | held | % turned | held lag min / pips | failed | % turned | held first | structural rec. (delay) | opp | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2–13 Nov, bars, protected ref | 5m | 525 | 414 | 140 | 87.9% | 20 / 9.0 | 0 | –% | 14/51 | 50/525 (15.0 min / 6.5 p) | 51.9% | **not demonstrated** |
| 2–13 Nov, bars, protected ref | 1h | 30 | 23 | 18 | 55.6% | 117.5 / 26.8 | 0 | –% | 0/2 | 2/30 (250.0 min / 34.9 p) | 22.0% | **not demonstrated** |
| 2–13 Nov, bars, protected ref | 4h | 5 | 4 | 4 | 100.0% | 2617.5 / 107.8 | 0 | –% | 0/0 | 0/5 (– min / – p) | 62.6% | **not demonstrated** |
| 30 Nov–4 Dec, bars, protected ref | 5m | 257 | 209 | 60 | 85.0% | 20 / 9.1 | 0 | –% | 5/28 | 28/257 (15.0 min / 4.6 p) | 52.4% | **not demonstrated** |
| 30 Nov–4 Dec, bars, protected ref | 1h | 5 | 5 | 0 | –% | – / – | 0 | –% | 0/0 | 0/5 (– min / – p) | 27.9% | **not demonstrated** |
| 30 Nov–4 Dec, bars, protected ref | 4h | 2 | 2 | 0 | –% | – / – | 0 | –% | 0/1 | 1/2 (805 min / 79.9 p) | 0.0% | **not demonstrated** |
| 30 Nov–4 Dec, bars, W1 local ref (1b) | 5m | 257 | 187 | 91 | 92.3% | 20.0 / 9.0 | 58 | 93.1% | 5/28 | 28/257 (15.0 min / 4.6 p) | 52.4% | **not demonstrated** |
| 30 Nov–4 Dec, bars, W1 local ref (1b) | 1h | 5 | 2 | 24 | 54.2% | 200 / 31.5 | 15 | 26.7% | 0/0 | 0/5 (– min / – p) | 27.9% | **not demonstrated** |
| 30 Nov–4 Dec, bars, W1 local ref (1b) | 4h | 2 | 2 | 0 | –% | – / – | 0 | –% | 0/1 | 1/2 (805 min / 79.9 p) | 0.0% | **not demonstrated** |
| 14–18 Dec, bars (not independent) | 5m | 251 | 204 | 56 | 94.6% | 25 / 11.8 | 0 | –% | 2/21 | 21/251 (15 min / 5.3 p) | 50.0% | **not demonstrated** |
| 14–18 Dec, bars (not independent) | 1h | 15 | 11 | 9 | 100.0% | 90 / 64.8 | 0 | –% | 1/1 | 1/15 (450 min / 41.9 p) | 32.0% | **not demonstrated** |
| 14–18 Dec, bars (not independent) | 4h | 3 | 3 | 0 | –% | – / – | 0 | –% | 0/0 | 0/3 (– min / – p) | 37.1% | **not demonstrated** |
| 14–18 Dec, ticks (not independent) | 5m | 251 | 204 | 56 | 94.6% | 20 / 10.6 | 48 | 66.7% | 2/21 | 21/251 (15 min / 5.3 p) | 50.0% | **not demonstrated** |
| 14–18 Dec, ticks (not independent) | 1h | 15 | 11 | 9 | 100.0% | 85 / 64.7 | 4 | 100.0% | 1/1 | 1/15 (450 min / 41.9 p) | 32.0% | **not demonstrated** |
| 14–18 Dec, ticks (not independent) | 4h | 3 | 3 | 0 | –% | – / – | 0 | –% | 0/0 | 0/3 (– min / – p) | 37.1% | **not demonstrated** |
| 14–18 Dec, ticks, W1 local (not independent) | 5m | 251 | 194 | 71 | 98.6% | 20.0 / 9.2 | 57 | 93.0% | 2/21 | 21/251 (15 min / 5.3 p) | 50.0% | **not demonstrated** |
| 14–18 Dec, ticks, W1 local (not independent) | 1h | 15 | 9 | 14 | 92.9% | 190 / 29.9 | 14 | 92.9% | 1/1 | 1/15 (450 min / 41.9 p) | 32.0% | **not demonstrated** |
| 14–18 Dec, ticks, W1 local (not independent) | 4h | 3 | 1 | 14 | 71.4% | 615.0 / 82.7 | 17 | 76.5% | 0/0 | 0/3 (– min / – p) | 37.1% | **not demonstrated** |

These are the results *after* the warm-rebuild fix. The original runs (out/build1/*, without `_fix`) give the **same
numbers at 5m/1h/4h on every row**. Only the 1w/1d starting readings changed:
- 2 Nov: 1w down; 1d starts invalidated, then up at 00:05.
- 30 Nov: 1w down, where the original said "none".

### What this says
1. **The evidence is well-founded but late, not early.** At M5, 85–99% of held breaches came after the reference
   movement had already turned, a median 20 min / 9 pips after it. At H1 the lag was 85–200 min and 27–65 pips; at
   H4 it was 600–2,600 min.
   - Cause: the protected reference is the last confirmed swing, which is far behind the turn by construction.
   - The W1 local reference (1b) cuts misses at M5 (187 vs 209 of 257 turns) and H1 (2 vs 5 of 5). It does not make
     the evidence earlier (still 20 min at M5, 200 min at H1).
2. **Failed and held visits are not separated at M5.** With the W1 reference on the fresh week, 92.3% of held vs
   93.1% of failed were "already turned", so (a) fails. At H1 on the fresh week the split does separate (54% vs 27%),
   but there was no structural recognition to compare against for (b).
3. **What ticks add (14–18 Dec, same inputs):**
   - The same 56 held M5 episodes, about 5 minutes earlier (lag 20 vs 25 min).
   - 48 failed visits that bars cannot show (bars have none by construction).
   - That is timeliness of a few minutes and pips, not a different reading.
4. **The M5 structural reading (strict 3/3) is uninformative at the zigzag scale.** It is against the reference move
   50–52% of the time, as in the 18 Dec study, so episodes anchored on its references inherit that.
5. **Higher-timeframe separation works as specified.**
   - Daily: three changes in the scored windows (2 Nov up; 13 Nov invalidated; 2 Dec down). Hourly and M5 turns
     never moved it.
   - Weekly: unchanged throughout.
   - On 18 Dec all four STP moments read 1w down (mixed structure), 1d down, 4h down (correction), 1h up, 5m local.
6. **Weekly is unresolved, for a precise reason.** The weekly W1 sequence is a **contraction**: highs 13567.9
   (11 Sep) then 13503.1 (6 Nov), lows 13135.6 (16 Oct) then 13272.5 (30 Oct). Lower high + higher low = mixed.
   - The last *established* weekly leg (down, from 13675.5, protected 13567.9) is carried.
   - No approved weekly rule exists, so the weekly frame is a research reading. It needs an owner decision before it
     is used for anything.

## 5. The 18 Dec control case (actual ticks)
Full table: [movement_build1_20261219/control_18dec.md](movement_build1_20261219/control_18dec.md). Five scales at the walkthrough moments SELL 06:12,
BUY 09:01, SELL 14:00:14 (failed passage), BUY 15:00:14 (terminal), plus every non-raw evidence event 06:00–16:00
with its reference and provenance. Points worth seeing:
- **06:12 and 09:01:** the higher frames stand together (1w/1d/4h down, in correction) while 1h is up. The 1h premise
  verdicts at both moments are BUY *support*, SELL *contradict*: the 06:12 STP SELL was against the H1 leg in
  progress.
- **Around 14:00:** the 5m frame re-established up at 13:55, so a SELL premise read *contradict* at 14:00:14. A held
  5m breach against it followed at 14:10 and again at 14:25. The 1h breach held at 14:40, five minutes before the H1
  classifier's confirmed reversal at 14:45. The M5 3/3 structure turned down only at 15:40.
  - This is where the watcher gives material evidence ahead of the structural rule on a real sequence.
  - The systematic tables in section 4 show this is not the typical case.
- **09:28–10:10:** the 5m flicker at 12787.4 became 6 episodes from 52 raw tick crossings. Five failed at the close. One held at 09:55 and closed back inside at 10:10.

## 6. What is working and what is not
| Working (demonstrated on stored records) | Not working / not demonstrated |
|---|---|
| Five scales side by side, one clock and stream; parent vs local legs coexist | Price evidence as an *early* turn signal: late at every scale, both fresh periods |
| Point-in-time reads at production builder timing (00:05 daily, Sunday-open weekly/Friday daily) | Held/failed split uninformative at M5 |
| Restart/rebuild determinism; last established leg independent of start | M5 3/3 structure against the move about half the time (known) |
| Episode grouping (63 from ~1,200 crossings), with provenance | Weekly: no approved rule; contraction, unresolved |
| Premise read contract for a strategy runner | No fresh tick period exists before 21 Dec |

## 7. Missing source or data (disclosed)
- **No independent tick period.** Ticks were recorded only 14–18 Dec, which is inside the old diagnosis period. The
  first fresh tick test is possible from Mon 21 Dec onwards, on live stored ticks.
- **M5 history** starts on 25 Oct 2026. The fresh bar periods (2–13 Nov; 30 Nov–4 Dec) are the only unused ones left.
- **No approved weekly swing/break rule, and no daily/4h/M5 range rule.** These are shown as missing, not invented.
- **1h/4h candle availability** uses each candle's end. The builder's late-candle wait is applied only to daily and
  weekly here.
- **The original NMS code is not on this host** (as the 18 Dec study recorded).

## 8. Next, per the roadmap
- **No migration.** Section 4 is the roadmap's "do not start migration on unproven reading".
- **Build 2** (approved sequential STP, A/B first) starts when the A–C restart is verified. The C variant can then
  read `premise_evidence` beside STP's plan without changing any STP rule.
  - 18 Dec 14:00–15:40 above is the kind of decision it would examine.
- **Decisions only the owner can make** (material, so raised rather than assumed):
  1. **Weekly structure.** Accept the Williams W1 + P-B12 research reading for 1w, approve another weekly rule, or
     keep 1w context-only and unresolved.
  2. **Watcher references.** The evidence is late because a protected reference lags the turn by design. Making it
     earlier needs a reference nearer the price: a local reference rule at M5/H1. That would be a new structural
     rule, not a tuning change. Should one be proposed and tested on the live ticks from 21 Dec, or should the
     watcher stay as context evidence only (its demonstrated role)?
