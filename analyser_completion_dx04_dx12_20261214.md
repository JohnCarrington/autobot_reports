# Analyser completion: DX-04 and DX-12 (14 December 2026)

AutoBot, server 167, London (`/opt/autobot`). Not AutoBot 161. Production baseline `6fb56da`.

**Method:**
- Read-only, from existing reports, decision records and the production code.
- No replay was run.
- Nothing was changed, deployed or restarted.

Code references are to `6fb56da`. Times are UTC.

## 1. Summary

- **DX-12 (ST-1/ST-2, `ANALYSER_SLOW_TREND`)** is the only existing control that recognises a slow trend. Its design was approved and built on 9 December. Activation was put on hold only until the M5 simplification assessment was available.
  - That assessment's main option, S-B, leaves slow grind exactly as it is ("trend only"). So nothing else in the code or in any proposal covers this case.
- **DX-04** holds three approved controls that are off: `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST` and `ANALYSER_TREND_HOLDS_TO_100EMA`.
  - None of them recognises a trend earlier.
  - Two of them make trend or emerging-trend states last longer. That overlaps with ST-2 in one case, and works against the prolonged-emerging problem in the other.
  - One removes the analyser's only reversal state from trends.
- **Smallest coherent configuration:** switch on `ANALYSER_SLOW_TREND` only. Keep the three DX-04 controls off, recorded as "approved, retained off by decision" (not withdrawn). Keep P2 off. That is a single `.env` line.
- **What stays unresolved under it:**
  - prolonged emerging-trend classification;
  - quiet trend starts and one-way slides;
  - a predictive rule for genuine exhaustion or reversal;
  - which layer, the 5-minute analyser or the hourly regime, has the final say on "trend or range".

  The existing controls cannot fix these. Every candidate fix is an unapproved proposal.

## 2. The controls and their approval status

| Row | Switch (production) | What it does in `analyser/states.py` | Approval | Status |
|---|---|---|---|---|
| MI-12 | `ANALYSER_SLOW_TREND` (absent = off) | **ST-1:** the trend proof also accepts 12 closes in a row beyond the 100 EMA in place of band speed (`proof`, :259). **ST-2:** the consolidation and ranging readings do not end an emerging trend or a trend while the last pullback holds (`_pullback_holds`, :487; used at :419, :431, :433) | Design approved and built 9 Dec (`slow_trend_recognition_design_20261209.md`). **Activation on hold** (owner, 9 Dec ~15:40) pending the M5 assessment | Implemented, deployed, off |
| MI-13 | `TREND_ENDS_IN_CONSOLIDATION=off` | In TREND only (`stay`, :376): no possible reversal from a trend (:384), and every exit (100 EMA, fade, ranging reading) goes to consolidation (:411, :428, :435) | Owner's rule, 24 Nov; live 24 Nov – 6 Dec. Restoration plan row 14: "Retain; Priority 2" | Approved, not enabled (R, 6 Dec) |
| MI-14 | `ANALYSER_CONSOLIDATION_FIRST=off` | Where both readings pass, consolidation is chosen over ranging (`base`, :233; :475) | P1, owner 3 Dec; live 3–6 Dec. Row 14 Retain | Approved, not enabled (R) |
| MI-15 | `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT=off` | From consolidation only a breakout starts an emerging trend, not a level rejection (:453) | P2: built, **deferred by the owner** 3 Dec ("costs trend winners") | Off by decision |
| MI-16 | `ANALYSER_TREND_HOLDS_TO_100EMA=off` | An emerging trend that began with a breakout is cancelled by **one** close back past the 100 EMA, instead of 2 closes back inside the bands (`_cancel_check`, :538; :574) | Owner 25 Nov. Row 14 Retain | Approved, not enabled (R) |

**Related controls in production:**
- `EMERGING_LADDER=on` (RST-01 today). It manages the stop of trades **opened in "emerging trend"** (`trade_manager/manager.py:321`).
- `TREND_STRATEGIES_INDEPENDENT=on` (C-1, P-TREND-IND, 9 Dec). The continuation strategies are free of the hourly regime's admission (Phase 4/6) and get no Phase 5 premise.
- `REGIME_EXHAUSTION=on` (MI-06, P6-D1..D6). This is the hourly exhaustion admission (X-1) and the break-even on a developing reversal (X-2). Both are UNVERIFIED live. There is no predictive exhaustion rule (P6-D3).
- `COUNTER_TREND_TIRING=off` (rule 3). Approved and retained (row 10, DX-05), but not enabled.
- Rule 9 now refuses only a reversal trade against a **strong push** (`safety/rules.py:_one_view`). It uses POSSIBLE_REVERSAL through `trend_direction`.
- State table (`strategies/common.py:92`):
  - slow grind: trend only;
  - EMA pullback and breakout: emerging trend or trend;
  - range trade: ranging only;
  - level reversal: every state except consolidation.

**Unapproved proposals.** None of these is in the production code, except S-A, which would *remove* code.
- **M5 options S-A..S-E** (`m5_state_machine_simplification_assessment_20261209.md` §6): await the owner. S-A would delete the DX-04 code paths, which conflicts with governance rule 6 and with this brief.
- **Variant V1**: an opposite level rejection ends an emerging trend instead of flipping it. Read-only script only.
- **Fixes A–F** (`emerging_trend_reading_20261211.md`, `emerging_to_trend_proof_20261211.md`): await the owner.
- **ND-01, the pivot trend rule and the one-way proof** (`ANALYSER_PIVOT_TREND`, `ANALYSER_TREND_PROOF_ONE_WAY`):
  - built on branch `analyser-pivot-trend-20261211` `5677682`, from `810ce30`;
  - **not on the `6fb56da` line**;
  - deployment not approved.
- **Corrected pivot assessment** (`pivot_trend_replay_corrected_week_20261206.md`, `8fe8066`):
  - covers **one week only**, 6–11 Dec;
  - pivot rule −58.6 pips against production;
  - one-way proof +25.0;
  - both −33.7.
- The 150-run history behind that assessment stopped on 13 Dec after 6–8 weeks per configuration. It was never verified or reported, so it is **not evidence**.

## 3. How the controls interact (from the code)

**Order of a trend's exits** (`states.py` :419–440):
1. 2 closes back past the 100 EMA;
2. otherwise the consolidation reading, **unless the last pullback holds (ST-2)**;
3. otherwise the ranging reading, ignored while the pullback holds (ST-2);
4. otherwise the ranging reading, counted as consolidation under `TREND_ENDS_IN_CONSOLIDATION`.

The 100 EMA exit and the 24-candle fade come before ST-2 and are not deferred.

| Pair | Relation | Effect |
|---|---|---|
| ST-2 and `TREND_ENDS_IN_CONSOLIDATION` | **Overlapping** (both against premature trend termination) and compatible in code | ST-2 delays the flat readings while structure holds. TEIC removes the possible-reversal exit and relabels every exit as consolidation. Together, a trend loses its two fastest non-EMA exits. With both on, a live result could not be attributed to either |
| `TREND_ENDS_IN_CONSOLIDATION` and possible reversal / rule 9 / Bollinger bounce 5m | **Conflicting** with the analyser's only reversal state | No POSSIBLE_REVERSAL from a trend. Rule 9's possible-reversal path and the bounce's "possible reversal: either way" disappear for trends. The 24 Nov check: the 10 Nov 16:50 possible reversal was gone, and with it two winning bounce buys |
| ST-2 and emerging-trend length | **Conflicting** with the prolonged-emerging problem | ST-2 also defers "emerging trend settled into consolidation" (:419) while a pullback holds. The extra emerging time was **not measured** (the ST design measured trend calls only) |
| `ANALYSER_TREND_HOLDS_TO_100EMA` and emerging-trend length | **Conflicting** with the prolonged-emerging problem; **complementary** to the trend proof | Breakout-origin emerging trends last until a 100 EMA close, which gives the proof more time to form (25 Nov: the 07:55 emerging trend held to the 09:40 trend). But emerging trends already take 53% of trading hours, and their direction carries no information (M5 §4). Breakouts that start on the wrong side of the 100 EMA (13 of 78) are cancelled at the next close |
| `ANALYSER_CONSOLIDATION_FIRST` | **Independent** of trend recognition; a partial form of S-C | It only relabels flat periods from ranging to consolidation. The range trade (ranging only) and the level reversal (not in consolidation) are admitted less often. Replay 23 Nov–2 Dec: +4.0 pips over the base (`regime-corrections` replay), i.e. no measurable effect |
| P2 and V4 | **Overlapping** | Both stop level rejections starting emerging trends. V4 cut trend calls from 52 to 19. P2 is deferred, and should stay so |
| ST-1 and `EMERGING_LADDER` | **Interacting** | Trades opened after an earlier ST-1 trend call are opened in "trend" and get no ladder. On 14 Dec, 5 of the 6 candle-strategy sells opened in "trend down" got no ladder (forensic audit) |
| ST-2 and the level reversal | **Interacting** | Where ST-2 keeps "trend" in place of consolidation, a level reversal that the state table would have refused in consolidation is allowed. Rule 9 refuses it only against a strong push. The regime's admission (MI-04) still applies |
| ST and C-1 | **Complementary** | On 8 Dec the slow grind ideas that ST unlocked were still refused by the regime ("RANGING", "AT BARRIER"). C-1, live since 9 Dec, removes that second refusal. ST now reaches slow grind's own checks, which it did not when it was approved |
| ST and the hourly regime | **Overlapping authority (S-E)** | Both say "trend or range". C-1 hands the continuation strategies to the 5-minute analyser, and RT-1 hands the rejection strategies to the regime in RANGING. ST changes only the 5-minute side |

## 4. Which existing controls address each problem

| Problem | Existing controls that address it | Gap |
|---|---|---|
| Early trend recognition | ST-1 (persistence route); `ANALYSER_TREND_HOLDS_TO_100EMA` (indirectly: the breakout emerging trend survives long enough to be proven). EMA pullback and breakout already trade emerging trends | One-way slides with no green failed bounce (11 Dec: the slope passed, ST does not help). The only candidate is ND-01's one-way proof (unapproved, not on `6fb56da`) |
| Slow-grind recognition | **ST-1 + ST-2 only**. Trend typing (slow grind vs strong push) is unchanged | Quiet starts (8–9 Dec 23:00–03:00) need a new way to start an emerging trend. Not proposed |
| Prolonged emerging-trend classification | **None of the approved analyser controls shortens it.** The emerging ladder manages trades opened in it. C-1 removes the regime's second veto | V1, S-B and fixes A–F are all unapproved. ST-2 and the 100 EMA hold can lengthen it |
| Premature trend termination | ST-2 (flat readings while structure holds); `TREND_ENDS_IN_CONSOLIDATION` (no possible reversal from a trend). Overlapping | ND-01's "restored trend" (decision 2) is unapproved |
| Genuine exhaustion and reversal | The 5-minute POSSIBLE_REVERSAL state (0.5% of the time); `REGIME_EXHAUSTION` X-1/X-2 (on, UNVERIFIED); rule 3 (off, DX-05) | There is no predictive rule (P6-D3). Research 6, the termination model and the 5 Dec methodology found no skill. The 5-minute consolidation calls are wired to no exit (forensic audit, 14 Dec). TEIC removes POSSIBLE_REVERSAL from trends |

## 5. Smallest coherent configuration (existing functionality only)

| Switch | Value | Change from now |
|---|---|---|
| `ANALYSER_SLOW_TREND` | **on** | **yes** (the only one) |
| `TREND_ENDS_IN_CONSOLIDATION` | off | no; record as approved, retained off by decision |
| `ANALYSER_CONSOLIDATION_FIRST` | off | no; as above |
| `ANALYSER_TREND_HOLDS_TO_100EMA` | off | no; as above |
| `ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT` | off | no (P2 deferred) |
| `EMERGING_LADDER`, `TREND_STRATEGIES_INDEPENDENT`, `REGIME_EXHAUSTION` | on | no |

**Why ST alone:**
1. **It is the only existing control that addresses slow-grind recognition** (DX-12), and it covers early recognition and premature termination as well.
2. **The reason for the hold is answered.** The hold waited for the M5 assessment, and that assessment shows S-B leaves slow grind unchanged. ST and S-B are therefore not alternatives: S-B is about gating, ST is about recognition.
3. **Off is proven identical.**
   - Switched off, ST reproduced the recorded states in every week from 2 Nov to 9 Dec.
   - Its tests (`tests/technical/test_slow_trend.py`, `tests/functional/test_slow_trend_real_candles.py`) are part of the `6fb56da` suite (3,862 passed).
   - No code change is needed.
4. **Strong-trend calls are unchanged in start and end**, and the genuine ranges in the design's examples stay ranges (design §3).
5. **Adding the DX-04 controls in the same step would mix effects.**
   - `TREND_ENDS_IN_CONSOLIDATION` overlaps ST-2 and removes the reversal state.
   - The 100 EMA hold lengthens emerging trends, which is the opposite of what DX-04's own problem needs.
   - `ANALYSER_CONSOLIDATION_FIRST` has no effect on the problems in scope.
   - On the live demo, one change at a time is the only way to attribute an outcome.

## 6. What remains unresolved under that configuration

1. **Prolonged emerging-trend classification.**
   - Emerging trends take 53% of trading hours, and their direction carries no information.
   - ST-2 may lengthen emerging trends whose pullback holds. That is not measured, and is **UNVERIFIED**.
2. **ST's cost.** Of the 22 added or earlier trend calls (2 Nov – 9 Dec), about 8 came before a sustained move. The rest stalled or turned, and the existing exits ended most of them within 1.5 hours (design §3).
3. **Quiet starts, the 8 Dec 15:35 impulse churn and one-way slides** are not recognised.
4. **The sell-price rollover spike at 22:00–22:15** can produce a false trend. ST removed the 8 Dec 22:30 one in the replay, but the data question stays open.
5. **Genuine exhaustion and reversal.**
   - There is no predictive rule.
   - 5-minute exhaustion calls reach no exit.
   - Continuation trades get no Phase 5/6 management (C-1).
6. **The ladder covers fewer trades** where ST-1 calls a trend earlier.
7. **Two authorities for "trend or range"** (S-E) remain.
8. **DX-04's three controls** stay approved but not enabled. Their case would have to be made again with live evidence after ST.

## 7. Recommendation

1. **Approve activation of `ANALYSER_SLOW_TREND=on`, and nothing else**, as one `.env` line on `6fb56da`.
   - Steps: back up `.env`, add the line, then the owner restarts `autobot-prices`.
   - Rollback: remove the line and restart.
   - No code change.
   - Live evidence of its action: analyser evidence lines that end "(ANALYSER_SLOW_TREND)", for example "held above the 100 EMA for N candles" or "the last pullback's low … holds".
   - Until such lines appear, the O column stays UNVERIFIED.
2. **Record DX-04's `TREND_ENDS_IN_CONSOLIDATION`, `ANALYSER_CONSOLIDATION_FIRST` and `ANALYSER_TREND_HOLDS_TO_100EMA` as "approved, retained off by the owner's decision"**, with the reasons in §3. This is not a withdrawal. Revisit them only with live evidence after ST.
3. **Keep P2 (`ANALYSER_CONSOLIDATION_ENDS_ON_BREAKOUT`) off**, as deferred.
4. **Do not act on S-A** (it would remove approved controls). Leave S-B..S-E, V1, fixes A–F and ND-01 as unapproved proposals.
   - The only remaining route to the prolonged-emerging problem is S-B or V1.
   - The only route to one-way slides is ND-01's one-way proof, which would first need rebasing onto `6fb56da`, a full suite run and the owner's approval.
   - Each of these is a separate decision for the owner.
5. **After ST has run on the demo,** review:
   - slow grind ideas admitted in "trend" through the persistence route;
   - the trades they opened;
   - which trades lost the ladder;
   - level reversals admitted where ST-2 deferred consolidation.

   Use live records only.

**Nothing in this report has been applied.** Item 1 needs the owner's approval and the owner's restart.
