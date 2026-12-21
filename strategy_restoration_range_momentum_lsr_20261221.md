# Strategy restoration: Range Trade, Momentum and LSR (21 December 2026)

Roadmap Build 3, rows 5, 6 and 7. Evidence only. No code was changed. No rule is proposed.

**Sources:**
- the release candidate `rc/movement-led-20261220` at `c883063` (read-only);
- git history of the AutoBot repository;
- the live records under the bot's data folder, read-only: the trade journal, the Market Context change log, the 5-minute candles and the tick log (14–18 Dec);
- this repository: the decision register, the functional matrix, `range_trade_recovery_design_20261220.md`, `lsr_momentum_integration_review_20261211.md` (2f1680c), `lsr_momentum_readiness_20261213.md`, `admission_corrections_spec_20261218.md`.

**Limits:**
- no replays and no profit figures;
- exit evidence is only which level a trade touched first;
- all times are UTC. UK time equals UTC in December.

Per-entry data: `strategy_restoration_range_momentum_lsr_20261221_per_entry.csv` (20 rows).

---

## 1. Range Trade

### 1.1 Question Q2: did the 15 Nov reversion remove the 13 Nov changes?

**Yes.** On the release candidate the setup is pierce, then reject, then trigger.

**The 13 Nov changes:**
- `69ea49d` (13 Nov 20:21): a band *touch* within 3 pips counted as the start of a setup. It changed `rejection/watch.py` and the analyser's ranging flat test (0.2 to 0.5).
- `714d1c6` (13 Nov 21:31): the range trade opened *right at the band*, with no rejection candle and no trigger. It also removed the range trade's close on a level rejection.

**The reversion:** `b5ca37a` (15 Nov 00:05), "Back to step 3 of the Friday replay … (owner, 15 November 2026)". Its message says: "Undone (git revert of 714d1c6, 1a65151, 69ea49d)", including "4d range trade on reaching the band" and "6 range trade entering right at the band". The diff:
- removes the touch branch from `rejection/watch.py`;
- puts back `ranging_band_flat_max_pips_per_candle = 0.2`;
- puts the range trade back into `candidates()` from the watcher;
- takes RANGE_TRADE out of `NO_LEVEL_CLOSE`, so the level-rejection close returns.

`b5ca37a` is an ancestor of the release candidate. Later commits that touch these files do not bring the touch back:
- `05174e2` is first-build-plus. It returned to the 9 Nov build, which is older than 13 Nov.
- `c5a184c` adds STP levels to the level copy. The range version does not read levels.
- `5f97dbe` is RT-1 to RT-3.

**The code in force on the release candidate:**

| Step | Code |
|---|---|
| Pierce (strictly beyond the band; no touch allowance) | `rejection/watch.py:211-217` (`self._h(c) > band.upper`, `self._l(c) < band.lower`); docstring `:23-27` |
| Rejection candle: the next candle only | `rejection/watch.py:285`; `config/settings.toml:490` `rejection_candle_within_candles = 1` |
| Trigger: during the candle after that only | `rejection/watch.py:357`; `config/settings.toml:492` `trigger_within_candles = 1` |
| Ideas from the watcher's triggers | `strategies/range_trade/strategy.py:24-41`; `strategies/replay.py:323, 386` |
| Level-rejection close is on for the range trade | `strategies/common.py:84` (`NO_LEVEL_CLOSE` excludes RANGE_TRADE), `:476-479` |

The owner's question can be closed on this evidence. The 13 Nov changes are not in force.

### 1.2 Every layer between the setup and an order on the release candidate

On the release candidate, the range trade's path is the same as the live build `e6e8fad`. The 24 commits since then change the Level Reversal, Breakout, STP and recording paths only. In the table, "Live" means the production setting as recorded in the functional matrix.

**Setup and second trigger**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 1 | Bollinger pierce, reject, trigger | `rejection/watch.py:211-217, 285, 357` | Design c803d53 §3.4; owner 6 Nov ("one candle pierces the next one rejects the third one goes past the low"); confirmed by `b5ca37a` (owner, 15 Nov) | on | Yes |
| 2 | RT-2 edge entry: a second trigger at the open after the regime's confirmed edge rejection | `strategies/range_trade/strategy.py:50-81`; `replay.py:335-341` | RT-D2, RT-D5 (owner, 8 Dec) | `EDGE_ENTRY` on | Yes: once per edge test, never sent late, all checks applied, band at the executable price |

**Admission**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 3 | Five-minute state table: "ranging", either way | `strategies/common.py:97, 620-628` | Owner 7 Nov ("it should only operate in a ranging market"); ranging numbers owner 7 Nov | on | Yes |
| 4 | Direction rule not applied | `common.py:87` | Owner 7 Nov 14:40 (4c3a551) | – | Yes |
| 5 | RT-1: in RANGING, A-2 replaces the state table | `common.py:610-611, 652-661, 786-788` | RT-D1 (owner, 8 Dec) | `RANGE_REGIME_TIMING` on | Yes |
| 6 | A-1: continuation refused in RANGING | `analyser/regime.py:391` | P4-D2 | – | Does not apply: the range trade is in the rejection group (P4-D1) |
| 7 | A-2: in RANGING, the latest edge event must be at its boundary and the entry inside the band | `regime.py:394-412` | P4-D2 | `REGIME_ADMISSION` on | Yes |
| 8 | RT-3: the band ends at the rejection line when the inner zone is within the edge's reach | `common.py:704-728`; `regime.py:506-528` | RT-D3 ("for ranging markets only: not at journey destinations") | `EDGE_REACH` on | Yes: it returns nothing outside RANGING (`regime.py:517`) |
| 9 | A-3: AT BARRIER / REVERSAL RISK, against the journey: band | `regime.py:414-445` | P4-D3 | on | Yes |
| 10 | B: AT BARRIER, with the journey: refused | `regime.py:421-431` | Admission corrections B (owner, 18 Dec) | `REJECTION_ARRIVED_REFUSAL` on | Yes: AT BARRIER only, REVERSAL RISK unchanged, as in the spec |
| 11 | A-4: no regime reason in other regimes | `regime.py:447` | P4-D4 | on | Yes |
| 12 | X-1: the 4-hour destination band | `regime.py:790-822`; `common.py:719-725` | P6-D1; RT-INT (RT must not bypass X-1) | `REGIME_EXHAUSTION` on | Yes: nothing in RANGING (`regime.py:797`) |
| 13 | Entry filters, rules 1, 2 and 2b | `strategies/entry_filters.py:105-109` | Rule 1 withdrawn (E-6). Rule 2 superseded (ENT-02). Rule 2b kept off (E-5) | off | Code present, off by decision |
| 14 | Rule 3 (counter-trend tiring) | `entry_filters.py:111-112` | Owner 23 Nov; restored RST-02 | – | Does not apply to the range trade |
| 15 | STP authorisation / C2 | `common.py:604-606` | Kept off (PD-03) | off | – |

**Safety rules**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 16 | Hours 06:00–20:30 UK, big-news window | `common.py:292` onward (`may_open`) | Design §6 (DESIGN.md:319) | on | Yes |
| 17 | One at a time | `safety/rules.py:142-144` | Design (DESIGN.md:313) | on | Yes |
| 18 | Most at once: 7 | `safety/rules.py` rule 5 | Owner 13 Dec | on | Yes |
| 19 | Rule 9 | `safety/rules.py:193-200` | Owner 15 Nov | – | The range trade is not a reversal trade |
| 20 | Rule 12: no entry opposite an open position | `safety/rules.py:253-268` | Option A 3 Dec; RST-01 (14 Dec) | `all` | Yes |

**Stop and take profit**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 21 | Stop 12 pips, take profit 100 | `common.py:511-530, 570` | Stop: owner 10 Nov (0e1492b). Take profit: design §4 | 12 / 100 | Yes (owner question Q3 is open) |

**Management**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 22 | Close in full at the opposite band | `trade_manager/manager.py:338-347`; `settings.toml:487` | Owner 11 Nov (02a8dfe); restored 6 Dec | 100 % | Code yes. Docs no (section 1.3). Owner question Q1 is open |
| 23 | Close on a confirmed level rejection seen by the analyser's own watcher | `manager.py:510-516`; `trading/engine.py:110, 395`; `common.py:476` | Design §4 (7–8 Nov); kept by the 15 Nov reversion | on | Yes (owner question R2 is open) |
| 24 | Emerging-trend ladder, for trades opened in a 5-minute "emerging trend" | `manager.py:366-383, 757-790` | Owner 21 Nov (c72499b); RST-01 (14 Dec) | on | Yes. It reaches the range trade only through RT-1 (owner question R3 is open) |
| 25 | Phase 5 premise and M-2..M-4: half close plus break-even at the opposite edge zone; close on rejection or invalidation | `manager.py:1180-1260`; `common.py` `trade_premise` | P5-D1..D3 | `REGIME_MANAGEMENT` on | Yes |
| 26 | X-2: break-even on a developing reversal | Phase 6 management | P6-D2 | on | Yes |
| 27 | 20:30 close; close 15 minutes before big news | `common.py:412-421, 470-473` | Design §4, §6 | on | Yes |

**Recording (release candidate only)**

| # | Layer | Code (rc) | Approval | Live | Matches approved wording? |
|---|---|---|---|---|---|
| 28 | Prospective-movement record attached to the idea | `trading/prospective_recording.py` | F-14 level 1 (record only) | not deployed | Record only. Built after the send on the tick and live paths (`c883063`) |

**Result.** Every layer in the code has an owner approval. None of them changes the approved wording in behaviour. **No unapproved layer was found.** There is nothing in the range trade's code that can be removed as "unapproved" without a new decision.

### 1.3 Divergences from approved wording (documentation only)

The documents describe the original 50 % close and 6-pip stop. The approved settings are 100 % (11 Nov) and 12 pips (10 Nov). The code is correct; these texts are not:
- `strategies/range_trade/strategy.py:7-8`: "Half the trade closes when price reaches the other band … (not built yet)";
- `trade_manager/manager.py:43`: "the range trade's half close at the opposite band (… 50%)";
- `docs/DESIGN.md:183` (§3.4) and `:283` (§4): "closes 50% at the opposite band";
- `docs/DESIGN.md:275`: "the 6-pip stop";
- `strategies/common.py:476-479`: the `closed_on_level_rejection` docstring says "the range trade only". The code also closes Bollinger bounce 5m (matrix MG-13). That strategy is off.
- Functional matrix ST-04: "State table: ranging". Under RT-1 the state table is not applied in RANGING.

### 1.4 Range Trade owner questions still open

These are unchanged from `range_trade_recovery_design_20261220.md`. They are listed here so the list is complete.

| Question | Options |
|---|---|
| Q1 Exit at the opposite band | (a) keep 100 % (owner, 11 Nov); (b) restore 50 %, with the rest managed like other trades (owner, 6 Nov). Any other share would be a new number, from 50 to 100 |
| Q2 Touch or pierce | Answered by `b5ca37a` (section 1.1). Note only |
| Q3 Stop | (a) 12 pips (10 Nov, current); (b) 6 pips (original design); (c) a stop beyond the edge zone (the 18 Nov level stop, lost in the rollback; it would need re-approval) |
| R2 Level-rejection close | (a) keep it; (b) remove it for the range trade |
| R3 Emerging ladder | (a) keep it; (b) exclude the range trade, as PR-2 did for the EMA pullback |
| RT-2 role | (a) keep it as an approved second trigger; (b) treat it as a compensating layer and review it with the PMA work. It is still unverified live |
| RT-D6 / O-1 | Opposite band versus structural destination. A separate design is still outstanding |

---

## 2. Momentum and LSR against their approved specifications

### 2.1 What was approved

- **11 Dec:** the owner asked for both to be built exactly as researched:
  - LSR is v1_fix;
  - Momentum is tf_momentum with the 30/10/20 ratchet;
  - Momentum uses the owner's chosen window: session 05:00 UK, first entry 05:30, entries to 18:00, close 18:00.
- **Research clock:** the corrected clock (417f1e4) put both on the UK clock.
- **D-18 (a), 11 Dec:** news allowed.
- **RST-01 / D-22, 14 Dec:** rule 12 applies.
- **D-18 (b) / MN-1, 15 Dec:** Momentum has a no-opens big-news window.
- **13 Dec:** most at once is 7.

### 2.2 Code comparison (release candidate)

| Item | Approved | Code (rc) | Same? |
|---|---|---|---|
| LSR window | 30 min, at least 80 % coverage, range ≤ 15 pips, on the bid | `strategies/tick/lsr.py:115-146`; `settings.toml:405-409` | Yes |
| LSR retreat | 4 pips from an extreme touched ≤ 15 min ago; the more recent extreme decides when both sides qualify | `lsr.py:147-158` | Yes |
| LSR cooldown | 30 min from every signal, traded or not (D-06 a) | `lsr.py:139-140, 158` | Yes |
| LSR hours | 07:00–18:00 UK; close 18:55 BST / 19:55 GMT | `settings.toml:413-418` | Yes (corrected clock) |
| LSR exits | −18; +20 locks +10; 35 trail; no take profit | `lsr.py:174-205`; `common.py:523` | Yes |
| Momentum trigger | 30 pips beyond the 60-min extreme on the bid; buy first; 60 s cooldown | `momentum.py:105-137`; `settings.toml:433-435` | Yes |
| Momentum window | 05:00 / 05:30 / 18:00 UK; close 18:00 | `settings.toml:439-445` | Yes |
| Momentum exits | Non-latching 30/10 at +20; broker stop at the first trail level; no take profit | `momentum.py:148-173`; `common.py:573-585` | Yes |
| Independence | Free of Market Intelligence and the direction rule; state table "any" (D-17 a) | `common.py:87, 114, 126` | Yes |
| News | Both in NEWS_ALLOWED; Momentum no-opens window while `MOMENTUM_NEWS_NO_OPENS` is on | `common.py:82, 348-361` | Yes |
| Rule 12, limits | Rule 12 applies; 1 per strategy; counted in "most at once" | `safety/rules.py` | Yes |
| Recording on the rc | Prospective record built after the send | `trading/prospective_recording.py` | Record only (F-14 level 1) |

No commit after `b1966e5` touches `strategies/tick/` or `trading/tick_strategies.py`.

**No code divergence from the approved specification was found for either strategy.**

**Record gaps (documentation, not code):**
- The functional matrix ND-08 still lists D-00..D-31 as "Open", other than D-22. The build follows the owner's 11 Dec instruction and the review's proposals. Examples: D-29 went straight to "on"; D-12 has no take profit; D-02 is the UK clock after 417f1e4.
- Matrix HT-10 still calls the tick clock (D-00) unresolved.

---

## 3. Momentum entries since 14 Dec: fresh expansion or late in a leg? (roadmap task 6)

**Method.** No new threshold is used. For each entry:
- **The leg.** The leg is the hourly journey in force at the signal. It comes from the Market Context change log. Each event counts only after its 5-minute candle finished. The table gives the leg's direction, origin (an hourly swing), status, and extreme so far on the chart (bid) price.
- **Momentum's own reference.** This is the 60-minute high or low that the signal measured its 30 pips from, with the time it was set. It comes from the tick log.
- **First touch.** This is which level price touched first after the signal, up to the strategy's 18:00 close:
  - the initial broker stop, which is the first trail level;
  - or +20, where the strategy's own trail tightens (`tighten_at_pips`).

  This is not the trade's actual exit.

| Signal (UTC) | Side | Hourly leg at signal | Leg travel before signal (origin to extreme) | Signal vs leg | Own 60-min reference | First touch |
|---|---|---|---|---|---|---|
| 14 Dec 14:53 | sell | down from 12972.4 (11 Dec), **paused**: hourly range 12867.7–12897.3 | 111 pips | With the leg, at a new leg extreme; the hourly breakout had not been confirmed yet (14:50 candle) | high 12891.3 at 14:15 (38 min earlier), inside the hourly range | neither |
| 15 Dec 07:00 | sell | down from 12972.4, resumed | 155 pips | With the leg, at a new leg extreme; UK labour release | high 12847.9 at 06:00 (60 min: the edge of the look-back) | **stop** |
| 17 Dec 12:30 | buy | up from 12731.6, rejected (false breakout) | 63 pips up, then back | Inside the hourly range; the 60-min low 12711.6 was below the leg's origin | low 12711.6 at 12:01 (29 min) | +20 |
| 17 Dec 13:30 | buy | up from 12731.6, resumed | 63 pips | With the leg, 19 pips short of its high; spread 9.6 pips at the signal tick | low 12744.4 at 12:43 (47 min) | **stop** |
| 17 Dec 14:00 | sell | up from 12731.6, rejected | 63 pips | Against the leg; the move ran from its 13:24 high, which became the next down leg's origin at 14:25 | high 12782.4 at 13:24 (36 min) | +20 |
| 17 Dec 15:53 | buy | down from 12782.4 | 62 pips | Against the leg, from the leg's low (12720.4 vs leg low 12720.2) | low 12720.4 at 15:41 (13 min) | +20 |
| 18 Dec 07:40 | sell | up from 12720.2, rejected at its destination | 98 pips | Against the leg, from the leg's high (12817.7 = leg high) | high 12817.7 at 06:49 (52 min) | +20 |
| 18 Dec 14:35 | sell | up from 12720.2, rejected at its destination | 98 pips | Against the leg; its 13:46 high became the next down leg's origin (12809.2) at 14:40 | high 12809.2 at 13:46 (49 min) | neither |

**What this shows (8 entries; a small sample):**
- **Group 1: counter-leg moves from a fresh hourly turn.** Four entries fired 30 pips away from the hourly leg's own extreme, or from a high that the hourly layer later confirmed as a new leg's origin: 17 Dec 14:00 and 15:53, 18 Dec 07:40 and 14:35. These are fresh expansions from a structural turn. Three touched +20 first; one touched neither.
- **Group 2: continuation late in a long leg.** Two entries came at a new extreme of a leg that had already travelled 111 and 155 pips over several days: 14 Dec 14:53 and 15 Dec 07:00.
  - In both, Momentum's own reference sat mid-leg, not at the leg's origin.
  - The 15 Dec entry was the news spike already investigated (`momentum_news_spike_incident_20261215.md`). It touched the stop first. MN-1 now covers big-news windows.
  - The 14 Dec entry touched neither level.
- **Group 3: inside a mixed hourly range after a failed breakout.** Two entries: 17 Dec 12:30 and 13:30.
  - 12:30 started from a fresh low below the leg's origin and touched +20 first.
  - 13:30 fired 19 pips short of the leg's high, after the range top had already failed once. It touched the stop first. The spread was 9.6 pips at its signal tick. The research had no spread rule (D-30: none).
- The 30-pip trigger cannot tell these groups apart. That is by design (`momentum_entry_methodology_exhaustion_20261215.md`). The hourly leg position can tell them apart at decision time. Nothing here shows that using it would improve results, and no such rule is proposed.

## 4. LSR entries since 14 Dec: compressed range and retreat location (roadmap task 7)

**Method.**
- **Leg:** the same hourly leg as in section 3.
- **Compressed range:** the 30-minute window high and low from the trade record.
- **Touched extreme:** the window extreme that the retreat fades, and how far it was from the hourly leg's extreme at that moment.
- **First touch:** −18 (the initial stop) or +20 (the protection level), up to the 19:55 close.

| Signal (UTC) | Side | Hourly leg at signal | Window (pips) | Touched extreme vs leg | Location | First touch |
|---|---|---|---|---|---|---|
| 14 Dec 09:35 | buy | down from 12972.4, 94 pips | 12878.0–12890.2 (12.2) | **is** the leg's low (94 pips from the origin) | Reversal at the end of a long leg | **stop** |
| 14 Dec 15:06 | buy | down, 112 pips | 12860.9–12875.4 (14.5) | **is** the leg's low (112) | Reversal at the end of a long leg | **stop** |
| 14 Dec 17:33 | buy | down, 131 pips | 12841.8–12851.6 (9.8) | **is** the leg's low (131) | Reversal at the end of a long leg | neither |
| 15 Dec 07:38 | sell | down, 159 pips | 12818.9–12833.6 (14.7) | 20.0 above the leg's low | With the leg, after a pullback | **stop** |
| 15 Dec 08:59 | sell | down, false breakout (hourly RANGING) | 12834.6–12844.4 (9.8) | 30.8 above the leg's low | With the leg, inside the hourly range | +20 |
| 15 Dec 12:57 | sell | down, rejected at its destination | 12819.8–12829.4 (9.6) | 17.4 above the leg's low | With the leg, just above the destination | **stop** |
| 15 Dec 16:10 | sell | down, paused (hourly RANGING) | 12830.8–12845.8 (15.0) | 33.8 above the leg's low | With the leg, inside the hourly range | **stop** |
| 17 Dec 07:10 | buy | down, paused (hourly RANGING) | 12764.2–12770.3 (6.1) | 37.5 above the leg's low | Inside the hourly range | +20 |
| 17 Dec 10:21 | sell | up from 12731.6, 61 pips | 12775.6–12785.3 (9.7) | 7.1 below the leg's high | Against the leg, near its high | +20 |
| 17 Dec 15:46 | buy | down from 12782.4, 62 pips | 12720.4–12735.4 (15.0) | 0.2 above the leg's low (a re-test) | Against the leg, at its low | +20 |
| 18 Dec 08:35 | sell | up from 12720.2, paused (hourly RANGING) | 12781.2–12793.0 (11.8) | 24.7 below the leg's high | Inside the hourly range | **stop** |
| 18 Dec 13:29 | sell | up, 98 pips (hourly TREND up) | 12791.2–12806.2 (15.0) | 11.5 below the leg's high | Against the leg, near its high | +20 |

**What this shows (12 entries; a small sample):**
- **Group 1: at the extreme of a leg that had already travelled 94–131 pips.** The three LSR buys on 14 Dec compressed right at the leg's new low and faded it. This is the roadmap's concern in mirror image: "belated" reversals at the end of a long leg. Two touched the stop first; one touched neither.
- **Group 2: with the leg, after a pullback.** Four sells on 15 Dec faded a pullback high inside a down leg, 17–34 pips above its low. Three touched the stop first.
- **Group 3: against a shorter leg (61–98 pips), near its extreme or at a re-test.** Three entries: 17 Dec 10:21 and 15:46, and 18 Dec 13:29. All three touched +20 first.
- **Inside a paused (hourly RANGING) leg:** 17 Dec 07:10 touched +20 first; 18 Dec 08:35 touched the stop first.
- **The compressed range** was 6–15 pips every time, as specified. The retreat is always 4 pips or more from a window extreme touched within 15 minutes. The detector reads no structure, so the same pattern fires at a leg's end, mid-leg and inside a range.

---

## 5. What can be restored now without a new decision

**No trading behaviour.** For all three strategies, every layer in the code has an owner approval, and the code matches the approved wording. There is no unapproved filter, gate or setting to remove.

Only documentation and records can be aligned with the approved code:
1. `strategies/range_trade/strategy.py:7-8`, `trade_manager/manager.py:43`, `docs/DESIGN.md:183, 283`: say "in full (100 %) at the opposite band" (owner, 11 Nov). Do this only if the owner keeps 100 % under Q1.
2. `docs/DESIGN.md:275`: the stop is 12 pips (owner, 10 Nov).
3. `strategies/common.py:476-479` docstring: also Bollinger bounce 5m (matrix MG-13).
4. Functional matrix ST-04: under RT-1, the state table is not applied in RANGING.
5. Functional matrix ND-08 and HT-10: record what the 11 Dec build implemented (D-02, D-12, D-29 and the others), and the corrected clock (417f1e4).

## 6. Owner questions

### Range Trade
See section 1.4: Q1, Q3, R2, R3, RT-2 and RT-D6. Q2 is answered.

### Momentum (task 6)

**M-1. Structural context for Momentum.**
- (a) No change: the researched design.
- (b) Context and record only: attach the hourly leg (direction, origin, travel, own reference against the leg's extreme) to each Momentum idea. This is within the approved F-14 level 1. It does not change any trade.
- (c) A Momentum-specific use, which would be a new rule and needs its own approval. If wanted, the owner would choose one form:
  - **Refuse continuation late in a leg.** The number would be the leg travel before the signal. The observed range was 111–155 pips. Options:
    - 1 × the average daily range;
    - 1.5 ×;
    - 2 ×;
    - no limit.
  - **Require the 60-minute reference to be a recorded hourly swing or leg extreme.** No number is needed. But a swing is often confirmed only after the signal (14:00 and 14:35 above), so this would delay or remove such entries.
  - **None of these.**

**M-2. Spread at the signal tick** (17 Dec 13:30, 9.6 pips). D-30 approved "no spread rule".
- (a) Keep D-30.
- (b) A new spread rule. This would need a number. Options:
  - 3 pips (the rejection watcher's existing spike limit);
  - 5 pips;
  - 2 × the normal spread.

### LSR (task 7)

**L-1. Structural context for LSR.**
- (a) No change.
- (b) Context and record only, as in M-1 (b).
- (c) A specific LSR rule, which needs its own approval. Choose a form:
  - **Do not fade the leg's own extreme when the leg has already travelled far.** This needs a number. The observed travel was 94–131 pips on 14 Dec and 61–98 pips elsewhere. Options:
    - 1 × the average daily range;
    - 1.5 ×;
    - no limit.
  - **Do not sell a pullback inside an hourly down leg, or buy one inside an up leg** (section 4, group 2). No number is needed.
  - **None of these.**

**L-2. Records.** Record the corrected-clock decisions (D-02) and the build's resolved D-items in the matrix (section 5, item 5). No behaviour change.

No option above is recommended. The live demo remains the judge. These samples are 8 and 12 entries.
