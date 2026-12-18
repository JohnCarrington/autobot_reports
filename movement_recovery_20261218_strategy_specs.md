# Strategy recovery records: original intent, current layers, drift (18 December 2026)

Companion to `market_analyser_movement_recovery_20261218.md` section 8. Compiled read-only from the code at `efc7754`, git history, DESIGN.md, the owner's own-words record and the reports. Key claims (state table entries, direction-rule exemptions, the breakout's analyser trigger, the range trade's pierce) were re-checked in the code; other line references are as found by the audit. Nothing here reopens an approved decision.

## Continuation strategies: original intent, layers, drift (read-only audit, 18 Dec 2026, efc7754)
Source quotes: docs/research/owner_own_words_20261106_20261111.md (OW), DESIGN.md c803d53, matrix.


Slow grind (ST-01, on): owner OW:34/2352 "slow trend that doesn't pullback, hugs the band". Orig c803d53 §3.1 pause 3 below EMA21,
 emerging+trend, direction rule, stop 6/TP100. Now: pause 2, trend only (analyser state), no direction rule, 15/20 (100 news/trend day),
 lock 15/10, own hours. Drift: admission depends wholly on analyser "trend" proof (late by design). Position: established trend staircase.
EMA pullback (ST-02, on): OW:36 pullback to EMA cluster then resume. Orig 167 design §3.2 H1 EMA step0 + steps1-5, stop 12/TP30.
 Now + intrabar + EMA21 immediate cancel (17 Dec), state table emerging/trend + direction rule (only strategy), TP100 lock, 20:30 close,
 ladder excluded (PR-2). Drift vs transcript: no M5 fanning, fixed 12/30 not structural +-3/1R. Position: pullback within established/early trend.
Breakout (ST-03, on): OW:2364/2785 breakout after a range/consolidation, day-open alignment. Orig b2514d8/f366916 stop 6 TP50.
 Now: triggered ONLY by analyser state transition ranging/consolidation->emerging (setup lives in the analyser), stop 12, ladder applies.
 Drift: setup depends on later analyser rules (PEC, P-2, one-way proof). Correction A at-barrier approved not built. Position: origin/early progression after range.
ARB (ST-08, off since R): dc261d7 16 Nov, Asian range 00-07 UK, close beyond 07-10, self-contained, no analyser input. Drift: P4-D1 continuation group
 (neutralised by TSI), rule 12 vs "without hindrance". Position: origin of London move.
Shared: TSI on -> Phase 4/5/6 not applied; Stage B off (PD-03); rule 12 all; admission correction A (18 Dec) approved, not built.
Doc inconsistency: DESIGN.md §3.5/§4/§6 breakout stop 6, EMA pullback held overnight (contradicts settings).

## Rejection strategies: original intent, layers, drift (read-only audit, 18 Dec 2026, efc7754). Key claims re-checked in the code (see header).

Range trade (ST-04, on): 015ce1a 7 Nov design 3.4: 5m BB pierce, next candle rejection, trigger in the following candle; half at the other band; ranging only.
 Now: + RT-2 edge entry, Phase 4 A-2/RT-1/RT-3, Phase 5/6, full close at opposite band, level-rejection close, stop 12.
 Flag: 13 Nov "band touch counts, no pierce" (69ea49d) absent since first-build-plus 19 Nov; no explicit withdrawal found.
 Flag: under RT-1 a range trade can open in 5m "emerging trend", so the ladder could apply (matrix says only ranging). Position: rotation in established range, fade the edge.
Level reversal (ST-05, on): 45628cc/251c918 8 Nov: rejection at 00/S2/R2 (12-pip allowance R2/S2, 5 at 00), stop 6 beyond, TP 20, all states except consolidation.
 Now: + rule 9, rule 3 (on 14 Dec), Phase 4/5/6, RT. Flag: 13 Nov daily pivot level, 2 at once, TP at next pivot (69ea49d, 1a65151) absent. Position: confirmed rejection at a strong fixed level, any phase.
BB hourly (ST-06, off since R): 9b61661 15 Nov: 5m candle >3 pips beyond forming hourly band, red, confirmation within 3, "without hindrance".
 Drift: rule 3, rule 12, Phase 4/5/6 now apply despite "without hindrance". Position: overextension beyond hourly envelope.
BB5m (ST-07, off since 14 Dec): 015ce1a/13e12c2 7 Nov: pierce of band or level, reversal + confirmation; possible reversal + trend against.
 Flag: 13 Nov emerging-in-direction allowance not in ALLOWED_IN; direction rule per 13e12c2 but now NO_DIRECTION_RULE (date unknown). Position: exhaustion of a 5m push.
Session sweep (ST-09, off): dc261d7 16 Nov: Asian/London extreme swept >=3 pips then close back inside, confirmation; without hindrance. Drift: rule 3, rule 12, P4. Position: failed break of a session extreme.
NYOR (ST-10, off): dc261d7 16 Nov: >=30 pips 07:00 to 13:30, counter candle 13:30-15:00 + confirmation. Drift as sweep. Position: reversal of London move at NY open.
Matrix flags: section 4 marks rule 3 "D" but ENT-06 + .env show on since 14 Dec (section 4 stale). Admission corrections B/C built, not deployed.

## STP structural, LSR, Momentum: original intent, layers, drift (read-only audit, 18 Dec 2026, efc7754)


STP structural (ST-11, on): Planner V1 17 Nov (c93bbb5) observe-only, "counter-trend corrections to sell into in a downtrend";
 own strategy 7 Dec rev 3.1 + D-13(a) (cb29b47): confirmed rejection entry D-3(a), half at primary D-5, BE at intermediate D-6,
 D-8 one per test, D-10 one each way outside rule 12. Now: zone arrival entry every tick (D-3(a) reversed by owner 14 Dec, DEP-STPZ),
 Bollinger exception OD-Z4 (5m indicator gate), exits C1-C3 + R1 thirds/TDST/DeMark (17 Dec). No external authorisation (P-STP-IND).
 Live 17-18 Dec: mid-visit publication entries, both directions in one zone, sell on active buy path. STP-22/23 approved not built.
 NOTE: no single original spec (V1 with-trend vs 7 Dec rejection vs 14 Dec owner restatement): roadmap must name its baseline.
 Position: end of a counter-movement into a 4H/H1 structural zone, joining resumption toward next destination.
LSR (ST-12, on): b97a1a0 research (host 161), fade of a micro-range retreat (30 min window <=15 pips, 4-pip retreat), -18 stop, +20 lock +10,
 trail 35, no TP, EOD dependent. Built b1966e5 11 Dec unchanged. Bypasses analyser/regime/STP. Drift: UK vs UTC hours clock (D-00 open);
 rule 12 applies (RST-01); no record-only stage. Position: fresh local extreme of a compressed range.
Momentum (ST-13, on): 30 pips in 60 min trend-following, ratchet 30/10, effectively stop-and-reverse. Drift: window 05:00/05:30/18:00 UK
 (no decision ID found), D-18(b) news no-opens 15 Dec, rule 12. Position: after 30 pips in 60 min, joining an established intraday impulse.
Matrix stale: STP O-columns UNVERIFIED despite live 17-18 Dec trades; SF-04 docstrings say 5.
