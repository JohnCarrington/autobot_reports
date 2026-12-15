# Market Analyser simplification: investigation and recommendations

**AutoBot, server 167 (London), GBP/USD, 15 December 2026. Investigation and proposal only.**

Nothing was changed: no code, no settings, no restarts, no production files. This report covers the M5 simplification
options S-A to S-E (deferred 9 Dec, `1c2bcb2`), the 11 Dec emerging-trend fixes A–F (`f6d0ede`, `02252e4`) and the
pending P-2/PEC work (`exhaustion_p1_p2_implementation_20261215.md`, `exhaustion_post_exhaustion_consolidation_design_20261215.md`),
which is assumed **not** deployed or approved for activation.

Evidence: the live analyser journal (`state_changes.jsonl`, 1 Nov – 15 Dec 13:00), the stored 5-minute candles, the
live trade journal, the code at the running commit, and **analyser-only variant replays**: the production
`StateTracker` (start-up replay code, `record=False`), each variant a single textual change to `StateMachine.step` (or
`_pullback_holds`) in a scratch process, 7 weeks 2 Nov – 15 Dec 13:00, about 10 s a week at `nice 19` (no trading
replay, no profit figures). **Parity:** the unchanged harness reproduces the live journal exactly for the period run
under today's code and switches (14 Dec 21:00 – 15 Dec 12:55: 34 of 34 changes). Scripts:
`~/research/analyser_simplification_20261215/` on server 167.

"Trading hours" = 06:00–20:30 UTC on weekdays. "Range days" and "trend days" are a hindsight classification used only
to evaluate (net move ÷ day range ≤ 0.33, or ≥ 0.6): range days 2, 3, 17, 26 Nov, 2, 3, 7, 9, 11 Dec; trend days 6, 9,
10, 11, 18, 23, 24, 27 Nov, 8, 10, 14, 15 Dec.

---

## 1. Baseline (verified 15 Dec, about 13:10 UTC)

Production: `autobot-prices` PID **2229529** (started 08:54:37 UTC), `/opt/autobot` detached at **`5b5019e`**, no tracked
changes, `.env` unchanged since 08:53:06. Analyser switches: `ANALYSER_SLOW_TREND=on` (ST-1/ST-2, since 14 Dec 20:54);
`TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST`, `ANALYSER_TREND_HOLDS_TO_100EMA` off (DX-04, undecided);
`ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` off (confirmed off 15 Dec); `COUNTER_TREND_EMERGING=on` (RST-02). Matrix
reconciled 15 Dec 08:58; no change since. The P-2/PEC branch (`analyser-exhaustion-p1-p2-20261215`) and its overnight
tests, and the STP Bi work, were not touched.

Owner decisions in force, not reopened: D-A(i) (C-1 kept), P-1 retained off, P-2 held for a combined decision with PEC,
PEC design approved for implementation (off), IDEA-1 tonight, E-2/E-3 retained off, DX-04 unchanged, P2 off, ND-01
(pivot/one-way proof) built and awaiting a deployment decision.

## 2. Summary

1. **The analyser spends half of trading hours in "emerging trend" (50% with today's rules over 2 Nov – 15 Dec), 59% on
   range days, and it is rising: 64–84% on 7–10 Dec.** "Ranging" is almost never read (2–3%).
2. **"Emerging trend" covers two different markets:** ranges, whose edges flip its direction (124 flips in trading
   hours, 25% of all changes since 6 Dec), and real trends that have not passed the trend proof (10 Dec, a 120-pip
   one-way day, read "trend" 13% of the time live).
3. **Root causes (all approved design, no defect):** entering needs only a rejection at any strong level or one close
   beyond a narrow band; leaving needs a flip (which keeps the state), a cancel, or the narrow consolidation reading;
   **the ranging reading is never checked in an emerging trend**; **the 24-candle fade almost never fires** (0 times live in trading hours; 4 in 7 weeks with today's rules)
   because with-trend level rejections reset it although its reason says "no new low for 24 candles"; ST-2 (since 14 Dec)
   also holds emerging trends through the consolidation reading; and since the 6 Dec restoration the proof rarely passes
   in one-way moves.
4. **Exit-side changes give modest gains, and the larger ones cost trend winners** (variant replays, section 5):
   - P-2 (pending): range-day emerging 59 → 55%, trend days unchanged, refuses no existing trade (re-admits two losing
     breakouts, as the PEC report found);
   - B, fade by progress (only a new extreme refreshes the 24-candle fade): 59 → 56%, changes no existing trade's
     admission, slightly fewer trend readings on trend days (41 → 39%);
   - D, no flip: 59 → 52%, but **refuses 14 Dec 14:30 (+30), 10 Dec 17:26 (+27.9), 25 Nov slow grind (+20) and 9 Dec
     level reversal (+20)**: rejected;
   - A, ranging reading ends an emerging trend: 59 → 55%, but **refuses 23 Nov 10:57 slow grind (+20)**: rejected.
   This confirms the 9 Dec lesson: the trend proof grows out of the emerging state, so cutting it short costs trends.
5. **The current complexity is mostly necessary in its parts; what is unnecessary is small** (dead `.env` lines; an
   nearly inert fade; the ranging state's near-absence). No wholesale redesign is justified or proposed.

**Recommended smallest coherent set:** AN-1 decide P-2 + PEC together (already built and designed; this report
independently confirms P-2's effect); AN-2 optional: make the fade count from the last new extreme (B), after AN-1 has
been observed; AN-3 reject D and A; AN-4 S-A limited to the dead `.env` lines; S-B, S-C, S-D not recommended; S-E
recorded as already answered by C-1 + RT-1; AN-5 test ND-01's one-way proof with the same state-level harness overnight
before any decision on the trend-proof side.

## 3. How the state machine produces "emerging trend" (code at `5b5019e`, `analyser/states.py`)

**Entering it is cheap** (`step`, :450–471, `_start_emerging` :559):
- from consolidation or ranging: **any confirmed rejection at a strong level** (:454–455). Strong levels
  (`strong_level_types`): pivot, R1–R3, S1–S3, round numbers 00/50, previous day's high/low, or a turning level lined up
  with one (:507). On GBP/USD these are rarely more than 10–25 pips apart, so a range of 20–40 pips always has some;
- from consolidation: **one close beyond a Bollinger band** (:456–462), with bands that are by definition ≤ 14 pips;
- from ranging: 2 closes beyond a band (:463–471);
- from a possible reversal: its trigger (:351).

**Leaving it is narrow** (:377–421):

| Exit | Rule | Live count, trading hours, 2 Nov – 15 Dec | Note |
|---|---|---|---|
| Flip | an opposite strong-level rejection starts an emerging trend **the other way** (:377–382) | **124** (25% of all changes since 6 Dec) | the state stays "emerging trend": a range's two edges alternate its direction |
| Cancel | 2 closes back past the rejected level, or 2 closes back inside the bands after a breakout (`_cancel_check` :532) | 88 | goes to the base reading, almost always consolidation |
| Consolidation reading | bands ≤ 14 (or narrowing 6), flat middle, no close outside for 6, small bodies (:201), held 2 candles; **not while ST-2's pullback holds** (:419) | 88 | a 20–35-pip box has bands of 15–25 pips: the reading fails |
| Ranging reading | **not checked in emerging trend at all** (:415–421: "ends only in consolidation", owner's rule 7 Nov) | 0 | the ranging reading itself is strict (both bands flat < 0.2 pips/candle, 100 EMA moved < 3): 2.5% of time overall |
| Fade | 24 candles without "news" (:408) | **0** (today's rules replayed: 4 in 7 weeks; 18 with B) | a with-trend strong-level rejection counts as news (:394–397), so a range that keeps touching a level in the trend's direction never fades |
| Trend proof | new extreme after a failed bounce on an EARLIER candle, on the band, EMAs stacked 3, beyond 7/13/21/100, band sloping or (ST-1) held beyond the 100 EMA (:249) | 56 | since the 6 Dec restoration: one-way slides never prove (no green failed bounce; `02252e4`) |
| Possible reversal | opposite rejection after ≥ 30 pips moved (:383–393) | 3 | – |

**Consequence.** On a range day the machine cycles:
emerging (rejection at a level) → flip at the other edge → flip back → … → cancel or consolidation → emerging again.
"Emerging trend" therefore covers two different markets: **ranges** (the edges alternate its direction) and **real
trends that have not passed the proof** (since 6 Dec the proof's earlier-candle failed bounce rarely occurs in one-way
moves). The 9 Dec assessment showed its direction carries no information over the next 1–3 hours, while "trend" does.

**Worked example, 8 Dec (range 12979–13014 around round number 13000, emerging 66% of trading hours):** 06:25 flip
down; 07:55 consolidation (bands 9.8); 08:20 rejection → emerging down; 09:55 consolidation; 10:00 one close above an
11.6-pip band → emerging up; 10:35 cancelled; 10:55 rejection at 13000 → emerging up; 11:30 cancelled; 11:40 rejection
→ emerging down; 12:15 trend down (proved); 13:45 over (100 EMA); 13:55 rejection → emerging down; 14:20 consolidation;
14:25 breakout → emerging up; 14:40 flip down; 15:55 cancelled (back above 13000); 16:45 rejection → emerging up; 18:15
consolidation; 19:15 breakout → emerging up; 19:30 flip down; 20:05 consolidation. 20 changes in 14 hours; no
"ranging" reading all day.

**Consumers that make the mislabel matter:**
- state table (`strategies/common.py ALLOWED_IN`): EMA pullback and breakout trade "emerging trend" in its direction;
  the level reversal trades every state except consolidation; the range trade only "ranging" (but RT-1 hands rejection
  strategies to the hourly regime's edge rule when the regime reads RANGING);
- rule 3 with `COUNTER_TREND_EMERGING` (on, RST-02): a level reversal **against** an emerging trend needs the hourly
  MACD "tiring" test, so a range-edge fade against the last flip's direction is held to the trend test;
- rule 9 (direction rule, `safety/rules.py trend_direction`): emerging counts as a trend direction;
- the emerging ladder (trades opened in emerging);
- the breakout strategy's setup **is** the analyser's consolidation/ranging → emerging change.

Actual records (bot closes, enabled strategies, opened in "emerging trend"): on range days the level reversal won 1 of
10, the breakout 2 of 5, the EMA pullback 2 of 4; on trend days the EMA pullback 6 of 14, the breakout 1 of 8, the level
reversal 3 of 7. (Counts only; several builds.)

## 4. Live evidence (analyser journal, trading hours)

Share of each state per day, as the bot read it live (rules as deployed on each day). Range = day high − low (pips,
06:00–20:30 sell price); net = |close − open|.

| Day | Range | Net | Emerging | Trend | Consol. | Ranging |
|---|---|---|---|---|---|---|
| 3 Nov (range) | 30.8 | 6.9 | 49% | 11% | 36% | 4% |
| 13 Nov | 46.6 | 16.9 | 71% | 5% | 21% | 1% |
| 17 Nov (range) | 55.1 | 9.5 | 53% | 26% | 15% | 6% |
| 23 Nov (trend) | 132.0 | 84.4 | 36% | 51% | 13% | 0% |
| 26 Nov (range) | 27.2 | 6.2 | 44% | 12% | 32% | 11% |
| 2 Dec (range) | 35.2 | 1.5 | 47% | 16% | 27% | 10% |
| 3 Dec (range) | 39.0 | 3.7 | 56% | 13% | 32% | 0% |
| 7 Dec (range) | 43.4 | 14.0 | 64% | 17% | 17% | 2% |
| 8 Dec | 38.5 | 29.6 | 66% | 10% | 24% | 0% |
| 9 Dec (range) | 91.5 | 22.5 | **84%** | 3% | 12% | 0% |
| 10 Dec (trend) | 138.6 | 120.6 | **71%** | **13%** | 13% | 0% |
| 11 Dec (range) | 73.8 | 6.8 | 52% | 6% | 42% | 0% |
| 14 Dec (trend) | 78.9 | 64.6 | 58% | 29% | 12% | 0% |
| All days 2 Nov – 15 Dec | | | 48.6% | 26.5% | 21.7% | 2.5% |

Transitions in trading hours (live): before the 6 Dec restoration (582 changes) 88 flips, 149 starts from consolidation
or ranging, 47 proofs; after it (146 changes, 1.4 weeks) 36 flips, 42 starts, **9 proofs**. Fades: 0 in both periods.

## 5. Variant replays (state level only; production code with one change each)

| Variant | Change (one textual change in `step` or `_pullback_holds`) | All days EM / TR / CO / RA | Range days EM / TR | Trend days EM / TR | Proofs | Flips |
|---|---|---|---|---|---|---|
| BASE | today's production | 50 / 29 / 18 / 2 | 59 / 16 | 40 / 41 | 49 | 115 |
| P (P-2) | ST-2 holds a proved trend only (the P-2 build's rule) | 49 / 29 / 20 / 2 | 55 / 16 | 39 / 41 | 49 | 111 |
| B | only a new extreme refreshes the 24-candle fade (with-trend rejections are still noted, but no longer reset it) | 50 / 27 / 20 / 2 | 56 / 17 | 41 / 39 | 53 | 114 |
| A | the ranging reading (2 candles) ends an emerging trend, unless ST-2's pullback holds | 48 / 28 / 19 / 4 | 55 / 16 | 38 / 41 | 48 | 112 |
| D | an opposite strong-level rejection ends an emerging trend (base reading) instead of flipping it | 43 / 25 / 28 / 3 | 52 / 10 | 30 / 38 | 44 | 0 |
| P+B | both | 49 / 27 / 21 / 2 | 55 / 15 | 41 / 39 | 52 | 111 |
| P+A | both | 45 / 29 / 20 / 5 | 50 / 16 | 37 / 42 | 48 | 108 |
| P+D | both | 41 / 26 / 29 / 3 | 47 / 11 | 30 / 38 | 44 | 0 |
| P+D+A+B | all | 39 / 23 / 31 / 6 | 42 / 10 | 31 / 35 | 44 | 0 |

**Entry-state check on every existing bot trade of the enabled candle strategies since 2 Nov** (state table only;
the state-at-trade method cannot see ideas a variant would newly create, the IDEA-1 limitation):

| Variant | Newly refused | Newly admitted |
|---|---|---|
| P | none | 10 Nov 09:10 breakout (−6.0), 10 Dec 11:25 breakout (−12.0): the same two the PEC report found |
| B | **none** | **none** |
| P+B | none | the two P cases |
| A | 16 Nov 20:00 EMA (−12.0), **23 Nov 10:57 slow grind (+20)** | 10 Nov 09:10 breakout (−6.0), 12 Nov 11:30 breakout (+21.1) |
| D | 17 Nov 10:05 LR (−20.8), 17 Nov 16:46 slow grind (−10.4), 23 Nov 15:54 EMA (+6.7, owner close), **25 Nov 03:37 slow grind (+20)**, **9 Dec 07:07 LR (+20)**, 9 Dec 20:15 LR (−2.9), **10 Dec 17:26 EMA (+27.9)**, 14 Dec 15:26 EMA (−12), **14 Dec 14:30 EMA (+30)** | 10 Dec 11:25 breakout (−12) |
| P+D+A+B | 11, including all D winners above, 23 Nov 10:57 (+20) | 3 |

Reference-period checks (P+B): 8 Dec slow trend up 17:20–21:55 unchanged (ST-2's own case); 14 Dec evening:
consolidation read at 19:15 (P-2), restarts at 19:25/20:10/20:45 remain (the PEC rule is what holds them); 9 Dec trend
share 32 → 26% under B (the one day where B removes trend readings: an emerging trend faded before its proof).

**Why D and A cost winners.** A flip keeps the extreme-tracking alive in the new direction; ending it instead (D) sends
the market to consolidation, where the next with-trend entry is refused and the proof must start again. The ranging
exit (A) changes the path of the 23 Nov morning so that 10:57 reads "emerging trend up" instead of "trend down". Both
are the 9 Dec lesson again (V1 there: trend calls 52 → 46).

## 6. Root causes

| # | Finding | Classification | Evidence |
|---|---|---|---|
| AN-RC1 | Emerging starts on any strong-level rejection or one close beyond a ≤ 14-pip band | **Approved design** (owner 7 Nov strong-level rule; Step 3) | §3; 8 Dec example |
| AN-RC2 | An opposite rejection flips, so a range keeps "emerging trend" | **Approved design**; removing it costs trend winners (D) | §5 |
| AN-RC3 | The ranging reading never ends an emerging trend, and is itself strict | **Approved design** (owner 7 Nov: "ends only in consolidation"); changing it costs 23 Nov 10:57 (A) | §5 |
| AN-RC4 | The 24-candle fade is nearly inert: with-trend level rejections reset it, so it fired 0 times live in trading hours (4 in 7 weeks with today's rules), although its reason text says "no new low for 24 candles" | **Implementation does not match its own stated rule** (functional gap, minor; not a defect against an approved decision, as the reset is in the code since the first build) | §3, §4 (0 fades) |
| AN-RC5 | ST-2 holds an emerging trend through the consolidation reading after a failed extension | **Approved, side effect** (RC-2 of `f7889b8`); P-2 built, held for PEC | §5 P |
| AN-RC6 | Real one-way trends stay "emerging" (proof needs a failed bounce on an earlier candle) | **Approved design** (Step 3, restored 6 Dec); ND-01 one-way proof built, awaiting decision | 10 Dec 13% trend; `02252e4` |
| AN-RC7 | "Emerging" also drives rule 3 (`COUNTER_TREND_EMERGING`), rule 9 and the ladder | **Approved** (RST-02, RST-01) | §3 |

## 7. The deferred options S-A to S-E, reassessed

| Option | 9 Dec proposal | Now | Recommendation |
|---|---|---|---|
| S-A | remove off-switch code paths and dead `.env` lines | DX-04's three switches are still **approved, not enabled, undecided**; ST is now on; P-2/PEC add switches | **Dead `.env` lines only** (DX-06/O-3, no behaviour change). Keep the DX-04 code until the owner disposes DX-04 |
| S-B | gate strategies on proven trend vs no proven trend | its EMA-pullback leg is E-2 (retained off 14 Dec); the breakout's setup *is* the emerging change; LR/range trade now run under Phase 4/RT-1 | **Not recommended** (would reopen E-2 or remove the breakout's setup) |
| S-C | merge ranging into consolidation | ranging is 2.5% of time and almost never reached from emerging | **Not recommended**: little to gain; A shows that widening ranging's role costs a winner |
| S-D | fold possible reversal back into its trend | 0.7% of time; the 14 Dec 16:05 reversal and its cancel behaved as the owner describes (`f7889b8` §4) | **Not recommended** (keep the existing reversal confirmation) |
| S-E | one authority for trend vs range | answered in practice by C-1/D-A(i) (continuation strategies follow the 5-minute state) and RT-1 (rejection strategies follow the hourly regime in RANGING) | **Record as answered**; no build |

## 8. Recommendations

**AN-1. Decide P-2 together with PEC (already the owner's plan).** This investigation confirms independently: P-2
lowers range-day emerging 59 → 55% with no change on trend days and no refused trade; its only trade-level effect is the
two re-admitted breakouts (10 Nov 09:10, 10 Dec 11:25). PEC supplies the 14 Dec 19:38 refusal. No further analyser change
should be stacked on top before P-2/PEC is decided and observed live.

**AN-2 (optional, after AN-1 is observed). Make the fade count from the last new extreme (B).** Behaviour: an emerging
trend or trend that makes no new extreme for `evidence_fades_after_candles` (24, existing) fades, as its reason text
already says; with-trend level rejections are still recorded in the evidence but no longer restart the count. One line
in `step` (:396), behind a switch off if left out. Evidence: range-day emerging −3 points, no existing trade's admission
changed in 7 weeks, proofs 49 → 53; cost: trend days 41 → 39% trend, notably 9 Dec 32 → 26%. Value is modest; it
mainly makes a nearly inert rule work as written (fades in trading hours 4 → 18 in 7 weeks).

**AN-3. Reject D (no flip) and A (ranging ends emerging)** for failing named acceptance trades (14 Dec 14:30; 23 Nov
10:57). The 11 Dec fixes C (cancel tolerance) and F (wider consolidation) are also not recommended without new evidence:
F is the V6 family rejected on 9 Dec (more churn, fewer trends); C adds a new number.

**AN-4. S-A limited to the dead `.env` lines** (ANALYSER_USES_HOURLY, ANALYSER_GOVERNS_ALL, TREND_STILL_GOING and the
other five of DX-06), at the next configuration change, with the matrix updated. No code removal until DX-04 is decided.

**AN-5. The trend-proof side (AN-RC6): test ND-01's one-way proof with this harness before any decision.** ND-01
(`5677682`, on `810ce30`) has only a one-week trading comparison (`8fe8066`). A state-level comparison on the 7 weeks
(about 2 minutes, `nice 19`, outside trading hours) would show whether it lifts trend readings on days like 10 Dec
without new refusals. This is not built into production and not proposed for deployment here.

**Not proposed:** a new state, new indicators, new numbers, changes to the strong-level list (P-1's lesson: the list is
not the underlying problem), changes to possible reversal, any automatic close.

## 9. Alternatives considered

| Alternative | Result | Why not |
|---|---|---|
| D: end instead of flip (11 Dec fix D, 9 Dec V1) | biggest exit-side reduction | refuses 4 winners incl. 14 Dec 14:30 (+30) |
| A: ranging reading ends emerging (11 Dec fix A) | −4 points on range days | refuses 23 Nov 10:57 (+20) |
| P+D+A+B | range days 42% emerging | 11 refusals incl. 5 winners; trend days 35% trend |
| No level-rejection starts (9 Dec V4) | – | broke trend recognition (52 → 19 trend calls) |
| Simple 12-candle range test (9 Dec V6) | – | more churn, fewer trends |
| S-B gating | – | reopens E-2; breakout setup depends on emerging |
| Reconnect Phase 4 for continuation | – | contrary to D-A(i) |

## 10. Risks and adverse consequences

- **AN-1:** two losing breakouts re-admitted in 7 weeks (P-2 alone); new breakout ideas on new consolidation → emerging
  changes are not visible to this method (IDEA-1 tonight addresses it).
- **AN-2:** fewer trend readings on some days (9 Dec); slow trends that hold a level without new extremes for 2 hours
  fade sooner. ST-2's 8 Dec case is unchanged. New breakout ideas after a fade are not visible here (same IDEA-1 caveat).
- **All:** the range/trend day classification is hindsight, used for evaluation only. Seven weeks; one market.
  Live demo is the judge.

## 11. Functional acceptance criteria

| Ref | Criterion |
|---|---|
| AN-A1 | Any new switch off: the analyser journal is identical to production on all 7 recorded weeks (parity, as this harness: 34/34 on the current-configuration period) |
| AN-A2 (AN-2) | With B on: an emerging trend or trend with no new extreme for 24 candles fades even if with-trend level rejections occurred; those rejections still appear in the evidence; the fade reason text is true |
| AN-A3 | 14 Dec: 08:46, 08:47, 08:51, 11:21, 14:30 entries still admitted; 16:05 possible reversal still cancelled at 17:00 |
| AN-A4 | 23 Nov: 10:21 LR, 10:57 slow grind, 14:39 EMA, 14:50 LR still admitted |
| AN-A5 | 8 Dec: trend up 17:20–21:55 unchanged |
| AN-A6 | 15 Dec 00:48 slow grind still admitted |
| AN-A7 | No existing trade newly refused across the 7 weeks; every newly admitted trade listed |
| AN-A8 | Range days: emerging share does not rise; trend days: trend share does not fall by more than the figures reported here (2 points) |
| AN-A9 | IDEA-1-style idea-level check on the reference days, outside trading hours |
| LIVE | Live operation UNVERIFIED until deployed |

## 12. Testing required and scheduling

- Done today: analyser-only replays (7 weeks × 9 variants, about 10 s a week each at `nice 19`), no trading replay, no
  suite.
- Proposed, outside trading hours and **after** the P-2/PEC IDEA-1 run (from 20:35 UTC) and any full suite it starts
  (check `pgrep -af pytest` and running replays first): (1) ND-01 one-way proof through this harness, ~2 minutes;
  (2) if AN-2 is approved, its build's unit tests, then the idea-level check, then the full suite.
- Nothing here needs to run during trading hours.

## 13. Owner decisions required

1. **AN-1:** P-2 + PEC as one decision (already pending) — this report adds no new condition.
2. **AN-2:** build B (fade by progress) behind a switch, off, for observation after AN-1 — yes or no.
3. **AN-3:** confirm D and A rejected (11 Dec fixes A, D; also C and F not pursued).
4. **AN-4:** remove the dead `.env` lines at the next configuration change; keep DX-04 code until DX-04 is decided.
5. **S-A..S-E:** accept the dispositions in §7 (S-B, S-C, S-D not pursued; S-E recorded as answered by C-1 + RT-1).
6. **AN-5:** approve the overnight state-level check of ND-01's one-way proof.

**Nothing has been implemented.** Production remains `5b5019e` (PID 2229529).
