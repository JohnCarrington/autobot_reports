# STP / AutoBot execution mismatch — diagnosis, fix attempt and validation (13 December 2026)

**Outcome in one line:** the publication entry was built and tested, and the engine reproduces it. It improved the weeks the work was developed on. It **failed** on 31 untouched weeks (March–October 2026), as did every other execution mechanism tried, the current production rule included. The reason is upstream of execution. On that longer history STP's zones show no directional edge at the moment they become tradable, so no M5 entry design can turn them into profit. The new switch is committed **off** and is **not recommended for IG DEMO**. No production setting, service or file was changed.

All figures are **replay** pips, not broker results: GBPUSD, spread from bid/ask candles, plus 0.3 pip entry slippage in the harness. They come from the targeted simulator (checked trade-for-trade against the engine) and from the production engine where marked.

## 1. Diagnosis, 7–11 December (48 STP recommendations)

The per-recommendation table is in the research repo (`out/diag-dev.md`). For each recommendation it gives the idea first seen, the publication, price in the zone, the first executable moment, setups/triggers, whether it was executed and why not, the STP outcome, a first-touch trade under the production plan, and the hindsight best.

| What happened to the 48 recommendations | n |
|---|---|
| Executed (rejection entry) | 12 |
| Never executable inside 06:00–20:30 UK | 13 |
| No rejection setup formed while live | 12 |
| Trigger came after price had left the zone | 7 |
| One open each way already | 4 |
| Zone test already traded (D-8) | 3 |
| Other (hours on a later trigger, entry check) | 3 (overlapping) |

| Measure | Value |
|---|---|
| Price already inside the zone at publication | 43 of 48 |
| Median zone width / primary beyond near edge / stop | 10.0 / 7.1 / 10–17 pips |
| Idea first seen before publication | 38 of 48; median 35 h earlier (same lineage re-issued) |
| STP outcome | 30 completed, 18 invalidated |
| Baseline triggers refused because price was outside the zone | 91 |
| Every STP-authorised in-hours trigger taken regardless of zone | 87 trades, about −1000 pips |
| First touch of every touched zone, production plan | 35 trades, −80.6 |
| …of the 22 that STP later called completed | −3.9 (hindsight best 496.5) |

**Synchronisation misses do exist.** Many triggers come after price has left the zone, and setups fail to form inside an hour-long zone. But the trades those misses would have produced lose money. That is true when the trigger is taken anyway, and it is true when you enter at first touch. The "missed" profit is hindsight: entering at the moment the information existed, at the executable price, does not earn it.

## 2. Does STP predict at the moment it can be traded?

Price move in STP's direction after publication, from the executable price (bid/ask):

| Sample | Publications | Right after 1 h | Mean 1 h | Right after 4 h | Mean 4 h | Primary before stop |
|---|---|---|---|---|---|---|
| Live journal 23 Nov–11 Dec | 139 | 40% | −2.2 | 37% | −1.7 | 70 vs 63 |
| Rebuilt, Mar–Jun (untouched) | 795 | 39% | −2.6 | 43% | −2.3 | 49% |
| Rebuilt, Jul–24 Oct (untouched) | 876 | 38% | −2.2 | 41% | −2.3 | 47% |
| Rebuilt, 25 Oct–4 Dec | 298 | 40% | −2.6 | 46% | −1.2 | 48% |

By type, 4 h mean pips:

| Type | Mar–Jun | Jul–Oct | 25 Oct–4 Dec |
|---|---|---|---|
| corrective reversal | −3.0 (n 133) | −2.4 (209) | **+4.9** (68) |
| countertrend reversal | −1.8 | −2.6 | −3.3 |
| healthy-trend pullback | −4.4 | −1.9 | −3.7 |
| no type | −2.2 | −2.0 | −2.3 |

The median risk (12–14 pips) is larger than the median reward to the primary (8–10). Primary-before-stop is a coin toss. This contradicts the brief's premise that the prediction is sound and the problem is only execution. The only positive pocket, corrective reversals in late October–December, is where the fix came from, and it did not hold up earlier in the year.

## 3. Mechanisms tried (H1 idea kept as the authority; only the M5 entry changed)

The fix kept STP's direction, destinations, zone-break/structure-break invalidation, stops, exits, hours, one each way and D-8 unchanged. Only the entry moment changed. Variants:

- **baseline**: the production four-stage rejection.
- **publish0.5**: enter at the publication candle at open ∓0.5 pip, if inside the zone.
- **rej0.33**: one M5 rejection candle closing in its outer third, entry next open.
- **limit0 / limit0.5**: resting limit at the zone near edge / 0.5 inside it, placed causally from the previous candle's state.
- **@corr**: corrective reversals only.
- **combined**: baseline plus publication entry for corrective reversals. This is the one built.
- Wider stops (+10, +40 pips) were also tried. They helped 7–11 Dec only and were dropped.

Look-ahead was caught and removed during the work. The first limit-order version used the open of the candle in which the opportunity was created (published at hh:00:07). Made causal, it went from +50.8 to −79.3 on 7–11 Dec.

### Rebuilt planner, 37 weeks

The current planner code was run hourly over the stored candles, with a 15 s lag, and the same harness was used throughout. Weeks from 25 Oct were the ones looked at while developing. March to 24 October was untouched until the decision was made.

| Mechanism | Period | Trades | W | L | BE | Gross win | Gross loss | Net | Drawdown | Avg |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline (production) | untouched 31 wk | 387 | 150 | 206 | 31 | 965.3 | −2043.8 | **−1078.5** | 1078.5 | −2.79 |
| baseline (production) | seen 6 wk | 68 | 31 | 30 | 7 | 305.9 | −281.5 | +24.4 | 72.0 | +0.36 |
| **combined (built)** | untouched | 455 | 175 | 246 | 34 | 1181.4 | −2476.9 | **−1295.5** | 1295.5 | −2.85 |
| combined | seen | 80 | 38 | 34 | 8 | 372.7 | −329.1 | +43.6 | 95.2 | +0.54 |
| publish0.5@corr | untouched | 140 | 54 | 77 | 9 | 381.7 | −788.9 | −407.2 | 431.6 | −2.91 |
| publish0.5@corr | seen | 28 | 16 | 10 | 2 | 158.5 | −97.5 | +61.0 | 36.9 | +2.18 |
| baseline@corr | untouched | 90 | 32 | 51 | 7 | 207.8 | −505.2 | −297.4 | 300.2 | −3.30 |
| publish0.5 | untouched | 664 | 270 | 355 | 39 | 2087.2 | −3692.3 | −1605.1 | 1605.1 | −2.42 |
| rej0.33 | untouched | 661 | 255 | 354 | 52 | 1973.7 | −3566.0 | −1592.3 | 1593.5 | −2.41 |
| limit0.5 | untouched | 705 | 236 | 414 | 55 | 2433.0 | −3982.8 | −1549.8 | 1549.8 | −2.20 |

Untouched baseline exits: the stop 266 trades −1327.7; take profit 29 trades +419.2; zone break 22 trades −195.9; 20:30 close 67 trades +18.4. Every month March–October is negative, from −19.6 in August to −223.5 in April.

### Live journal weeks (the planner's real published states)

| Period | Mechanism | Trades | Net | Drawdown |
|---|---|---|---|---|
| 7–11 Dec (development) | baseline | 13 | −22.4 | |
| 7–11 Dec | combined | 13 | −15.1 | 40.6 |
| 30 Nov–4 Dec (unseen) | baseline | 7 | +61.7 | |
| 30 Nov–4 Dec | combined | 8 | +65.8 | 15.4 |
| 23–27 Nov (unseen) | baseline | 6 | −13.3 | |
| 23–27 Nov | combined | 10 | 0.0 | 43.6 |

These three weeks are all the live STP history there is. The type selection came from them, so they are not a real hold-out.

### Production engine check (branch code, switch off vs on)

| Window | Switch off | Switch on |
|---|---|---|
| 10 Dec 21:00–11 Dec 17:30 | 1 trade −12.9 | identical |
| 6 Dec 21:00–10 Dec 21:00 | 12 trades −11.2 | 12 trades −3.4 |

The off run equals the previous engine baseline. The on run changes exactly the trades the simulator predicted:

- added: 7 Dec 09:00 sell +17.9, 15:55 sell −17.2, 8 Dec 16:00 sell −8.0;
- dropped: 7 Dec 09:20 +2.9, 11:55 −7.5, 8 Dec 17:45 −10.5.

The 23 Nov–4 Dec engine runs were stopped once the untouched result was in. They could not change the decision.

## 4. Success criteria

| Criterion | Result |
|---|---|
| Better conversion, earlier entries | Yes. Corrective reversals are entered at publication; on 7–11 Dec 20 and 105 minutes earlier than the rejection entry. |
| Better net after costs, development and unseen | Development and 3 live weeks: slightly better (+24.7 over 3 weeks). **31 untouched weeks: worse (−217.0).** |
| No disproportionate drawdown increase | No. Drawdown is higher in every sample. |
| No regression in other strategies | Yes. Off = before; the code touches STP structural only. |
| No look-ahead | Yes. Causal state, executable prices, the engine reproduces the simulator. |

**Not met.** The improvement on the weeks it was developed on is the luck of the type selection.

## 5. Why it failed, and what this means

1. At publication time, STP's zones put price where the bid/ask move over the next 1–4 hours goes against the trade slightly more often than with it. The stop needed to survive the zone is wider than the distance to the primary. Any entry that commits on the H1 idea inherits that negative expectancy, early or late, market or limit.
2. The four-stage rejection does not lose because it is slow. It is a filter on a negative base rate: it loses less per trade than the faster entries (−2.79 against −2.4 to −2.9 when they trade more). Loosening it adds losing trades.
3. In replay, STP structural as it runs today loses about 2.8 pips a trade over March–October. Its recent weeks are close to flat. That is a replay finding about the live strategy, and the live demo remains the judge. It is the question to put to the owner, rather than a new entry mechanism.

## 6. What was delivered

- **AutoBot branch `stp-execution-20261213`** (84a05d9, from production 810ce30, pushed, not merged), with switch `STP_PUBLICATION_ENTRY`:
  - off if left out; off = 810ce30 exactly;
  - takes a comma list of STP types;
  - 19 technical tests; the 109 STP structural tests pass;
  - kept for the record only. **Do not switch on.**
- **Risk controls**: unchanged; no changes proposed.
- **Research code**: `~/research/stp_exec_20261213` (local git a364229): the simulator, mechanisms, diagnosis, skill study and rebuilt batches. The engine jobs and history-event harness change are in `~/research/stp_sg_20261210` (e3ec416, d3c7413).
- **Production**: untouched; no restart, no `.env` change.

## 7. Correction to earlier figures

An earlier interim result in this work quoted "37 rebuilt weeks" for the mechanism grid. The candle copy used then started on 25 October, so only the last 6 weeks had any STP states; the other 31 were empty. The tables above are rerun with the full candle history. The 25 Oct–4 Dec figures are unchanged.
