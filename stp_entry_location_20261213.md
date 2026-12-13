# STP execution research: baseline corrections, entry location, Bollinger extremes, momentum and RSI (13 December 2026)

**In one line:** no configuration is profitable. That covers every entry depth, with or without excluding adverse Bollinger-extreme entries, and with or without a momentum/RSI filter.

**Corrections to the baseline.** Two errors were fixed:
- one trade was counted twice;
- a few seconds of look-ahead at publication.

They leave the immediate-entry baseline as negative as before:
- the live published recommendations: 86 trades, −83.1, was −99.4;
- the rebuilt genuine bid/ask weeks: −241.1, was −216.3.

**Entry location.** Entering deeper in the zone improves the entry price by up to about 4 pips at the far edge. It also cuts the win rate from about 37–39% to 14–27%. It misses up to about a third of the immediate entry's winners: 121 of 477 at the far edge on the development weeks. The depth that looks best changes from sample to sample, and per-trade expectancy does not improve. Deeper totals look smaller only because fewer trades are made.

**Bollinger extremes.** Entries at the adverse Bollinger extreme (a BUY at or above the upper band, a SELL at or below the lower) are 0–8% of trades. Their share of losing pips is close to their share of trades.

**Momentum and RSI.** The existing measures do not reliably separate continuation from exhaustion at those extremes. Thresholds chosen on the development weeks do not hold up on later data.

All figures are replay pips. Prices are in IG points, which for GBPUSD here are pips. No production code, setting or service was touched.

## 0. Corrections to the standalone baseline (autobot_reports 4c81c43)

### 0.1 The unexplained trade

The first report's attribution covered 90 of the 91 published-recommendation trades, leaving −15.3 pips unexplained. The 91st trade was a **duplicate**:
- STP-GBPUSD-20261204-1400-100 was still live over the weekend of 5–6 December;
- the simulator restarted every Sunday, so it counted the recommendation as newly published at 6 Dec 22:00 and traded it a second time (7 Dec 06:20, −17.2), after its real trade on 4 Dec (−15.3);
- the attribution table was keyed by recommendation, so one of the two trades dropped out.

The same defect re-counted 22 of the 1,969 rebuilt recommendations and produced 1 extra rebuilt trade. Every one of the 91 trades is now reconciled; the per-trade list is in `out/reconcile_91.md`.

| Class (existing execution vs the same recommendation) | Trades | Pips |
|---|---|---|
| Traded by the existing execution | 26 | −29.3 |
| Rejection: no trigger while live | 32 | −96.7 |
| Rejection: trigger late, outside the zone, out of hours, or STP's check | 25 | +89.2 |
| Refused by concurrency only | 7 | −45.4 |
| Duplicate (same recommendation re-counted after the weekend) | 1 | −17.2 |
| **Total** | **91** | **−99.4** |

### 0.2 Look-ahead at publication

**Confirmed, and corrected.** The first baseline let a recommendation fill at the **open** of the 5-minute candle in which it was published (hh:00:00). It also counted a touch anywhere in that candle. But STP publishes at about hh:00:03–hh:00:10, and the engine reads it at about hh:00:15. That is a look-ahead of seconds, and it affected many trades:
- 57 of the 91 journal trades were filled in the publication candle, 45 of them at its open;
- in the rebuilt history, 81–84% of trades were filled there.

**Corrected rule.** A recommendation may be entered in candle c only when STP already had it live in the state read before c began (the previous candle's read), and still has it live at c's read. Nothing before c's open is used.

The revised baseline also runs as one continuous pass, so a recommendation keeps its identity, its trade and its publication time across weekends.

| Immediate entry (B), session rules | First report | Revised |
|---|---|---|
| Live published recommendations, 18 Nov–11 Dec | 91 trades, −99.4 | **86 trades, −83.1** (portfolio −22.9) |
| Rebuilt, 22 Mar–24 Oct (estimated spread) | 1,074 trades, −1,753.4 | **997 trades, −1,768.2** (portfolio −1,771.8) |
| Rebuilt, 25 Oct–4 Dec (genuine bid/ask) | 186 trades, −216.3 | **175 trades, −241.1** (portfolio −141.3) |

The production rejection entry (A) needed no correction. It decides on finished candles, after STP's state at the decision.

### 0.3 A wrong line in the first report

The first report said "1 pip = 10 points". For GBPUSD in AutoBot's store, 1 IG point is 1 pip (`points_per_pip` 1). Every pip figure in the first report was computed correctly; only that sentence was wrong.

## 1. Method

**Samples.** Chronological, chosen before any result:
- **dev:** rebuilt recommendations published 22 Mar–30 Jun, with estimated spread;
- **val1:** rebuilt, 1 Jul–24 Oct, estimated spread;
- **genuine:** rebuilt, 25 Oct–4 Dec, genuine IG bid/ask;
- **journal:** the recommendations production really published, 18 Nov–11 Dec, genuine bid/ask.

Thresholds were chosen on dev only and applied unchanged to the other three. The estimated-spread samples use IG's exact mid, with bid and ask set half a typical spread either side (see the first report).

**Configurations:**
- **A:** existing production STP structural (the rejection entry), unchanged.
- **B to F:** a resting order at a depth into the **original** zone:
  - for a SELL, measured from the lower boundary up: level L = low + d × width, filled on the BID anywhere in [L, high];
  - for a BUY, measured from the upper boundary down: U = high − d × width, filled on the ASK anywhere in [low, U];
  - the fill is the open when the executable open is already in range; otherwise the level, reached from the near side; otherwise the far edge, when price comes in from beyond the zone;
  - B is d = 0 (the first executable interaction), C is 0.25, D is 0.5, E is 0.75, F is 1 (the far edge).

Every configuration keeps:
- the original STP stop (zone-break close plus STP's buffer), the destinations, the hourly zone-break and 4-hour structure-break closes;
- the half at the primary, break-even and take profit, through production's `frozen_plan`, `stop_buffer` and `trade_exits`;
- entries only 06:00–20:30 UK, with the 20:30 close;
- the H1 planner, unchanged.

**Views:**
- **S (standalone):** every recommendation independent. This is the headline.
- **P (portfolio):** one open trade each way and one per STP test key, as production.

**Indicators (phases 2–3).** AutoBot's own functions (`prices/indicators.py`) on the chart (bid) price, at the last 5-minute candle finished before the entry candle:
- Bollinger 20/2;
- RSI 3 (the chart's) and RSI 14 (`[stp_technical]`);
- the 5-minute MACD 35/45/30 histogram: its value, its change over 2 candles, and whether it is fading towards zero (the planner's own exhaustion test).

These are oriented to the trade, so "high" means strength in the trade's direction.

## 2. Phase 1: entry location (S view; "missed" = immediate-entry winners not traded)

| Sample | Config | Never reached depth (any hour / in hours) | Trades | W/L/BE | Win rate | Gross win | Gross loss | **Net** | Per day | Max DD | Entry vs B | Missed winners | Portfolio net |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev (787 recs, 72 days) | A | – | 187 | 73/98/16 | 39.0% | +443.8 | −1107.3 | **−663.5** | −9.2 | 677.6 | −1.60 | 125 | – |
| | B | 156 / 310 | 477 | 188/249/40 | 39.4% | +1699.5 | −2581.5 | **−882.0** | −12.2 | 883.0 | 0 | 0 | −807.7 |
| | C | 208 / 347 | 440 | 162/244/34 | 36.8% | +1580.5 | −2478.1 | **−897.6** | −12.5 | 897.6 | +0.52 | 30 | −734.4 |
| | D | 260 / 385 | 402 | 138/240/24 | 34.3% | +1567.0 | −2346.2 | **−779.2** | −10.8 | 795.3 | +1.22 | 58 | −656.2 |
| | E | 322 / 431 | 356 | 109/229/18 | 30.6% | +1226.9 | −2017.7 | **−790.8** | −11.0 | 809.6 | +2.35 | 87 | −659.2 |
| | F | 384 / 476 | 311 | 79/217/15 | 25.4% | +1019.1 | −1581.1 | **−562.0** | −7.8 | 564.9 | +4.04 | 121 | −573.5 |
| val1 (866, 83) | A | – | 200 | 77/108/15 | 38.5% | +521.5 | −936.5 | **−415.0** | −5.0 | 415.0 | −0.89 | 128 | – |
| | B | 167 / 346 | 520 | 192/273/55 | 36.9% | +1574.9 | −2461.1 | **−886.2** | −10.7 | 909.8 | 0 | 0 | −964.1 |
| | C | 207 / 374 | 492 | 181/267/44 | 36.8% | +1570.5 | −2397.2 | **−826.7** | −10.0 | 852.7 | +0.43 | 17 | −887.1 |
| | D | 282 / 426 | 440 | 142/263/35 | 32.3% | +1262.8 | −2205.1 | **−942.3** | −11.4 | 971.5 | +1.08 | 55 | −940.5 |
| | E | 361 / 486 | 380 | 105/252/23 | 27.6% | +1083.0 | −1864.2 | **−781.2** | −9.4 | 814.6 | +2.19 | 101 | −729.6 |
| | F | 417 / 528 | 338 | 74/252/12 | 21.9% | +791.2 | −1502.2 | **−711.0** | −8.6 | 752.1 | +3.82 | 134 | −679.5 |
| genuine (294, 30) | A | – | 68 | 31/30/7 | 45.6% | +305.9 | −281.5 | **+24.4** | +0.8 | 75.8 | −1.50 | 40 | – |
| | B | 60 / 119 | 175 | 64/86/25 | 36.6% | +563.4 | −804.5 | **−241.1** | −8.0 | 325.5 | 0 | 0 | −141.3 |
| | C | 72 / 128 | 166 | 63/86/17 | 38.0% | +641.4 | −813.2 | **−171.8** | −5.7 | 281.5 | +0.55 | 5 | −107.1 |
| | D | 107 / 154 | 140 | 48/79/13 | 34.3% | +577.7 | −706.9 | **−129.2** | −4.3 | 238.2 | +1.18 | 22 | −70.2 |
| | E | 126 / 167 | 127 | 39/78/10 | 30.7% | +464.7 | −609.1 | **−144.4** | −4.8 | 241.1 | +2.20 | 30 | −76.8 |
| | F | 148 / 185 | 109 | 30/75/4 | 27.5% | +339.8 | −472.5 | **−132.7** | −4.4 | 181.5 | +3.78 | 39 | −69.9 |
| journal (146, 18) | A | – | 27 | 9/14/4 | 33.3% | +185.1 | −125.8 | **+59.3** | +3.3 | 41.2 | −0.58 | 18 | – |
| | B | 41 / 60 | 86 | 25/42/19 | 29.1% | +318.4 | −401.5 | **−83.1** | −4.6 | 153.9 | 0 | 0 | −22.9 |
| | C | 48 / 67 | 79 | 24/42/13 | 30.4% | +379.9 | −399.5 | **−19.6** | −1.1 | 132.1 | +0.72 | 2 | −18.4 |
| | D | 61 / 78 | 68 | 20/40/8 | 29.4% | +267.6 | −370.1 | **−102.5** | −5.7 | 166.2 | +1.55 | 10 | −100.5 |
| | E | 76 / 89 | 57 | 13/40/4 | 22.8% | +227.1 | −326.2 | **−99.1** | −5.5 | 148.7 | +2.46 | 15 | −107.1 |
| | F | 86 / 97 | 49 | 7/39/3 | 14.3% | +84.6 | −253.9 | **−169.3** | −9.4 | 173.6 | +3.70 | 18 | −150.7 |

"Entry vs B" is the average entry price improvement in pips against the immediate entry, on the same recommendation (positive = better). A enters on average 0.6–1.6 pips **worse** than B: the rejection waits for price to turn away from the zone.

Per-trade expectancy (S):

| Sample | B | C | D | E | F |
|---|---|---|---|---|---|
| dev | −1.85 | −2.04 | −1.94 | −2.22 | −1.81 |
| val1 | −1.70 | −1.68 | −2.14 | −2.06 | −2.10 |
| genuine | −1.38 | −1.03 | −0.92 | −1.14 | −1.22 |
| journal | −0.97 | −0.25 | −1.51 | −1.74 | −3.46 |

What phase 1 shows:
- **Profitability does not depend on entry location in any consistent way.** The best depth is F on dev, F on val1, D on genuine and C on the journal.
- **Per trade, only C (25%) beats B in 3 of the 4 samples:** val1 −1.68 against −1.70 (barely), genuine −1.03 against −1.38, journal −0.25 against −0.97.
  - It is worse on dev (−2.04 against −1.85), so a choice made on dev would not pick it.
  - It is negative in every sample.
  - Against B, its net is −15.6 on dev, then +59.5, +69.3 and +63.5. That is about one small zone-edge effect, not an edge: C still loses 1,916 pips over the four samples.
- Where the deeper totals are smaller, it is because they trade less: the losses scale with the number of trades.
- A better price (up to about 4 pips at the far edge) is paid for with a lower win rate. The trades that never reach the deeper levels include many winners: price touches the near edge and leaves in STP's direction.
- On the chronological test, a depth chosen on dev (F) does not hold. F is better than B in val1 and genuine (fewer trades) and worse on the journal: −169.3 against −83.1.

## 3. Phase 2: Bollinger extremes (S view)

The adverse extreme: a BUY whose entry is at or above the upper band, or a SELL at or below the lower band.

| Sample | Config | BUY at the upper extreme | BUY elsewhere | SELL at the lower extreme | SELL elsewhere | Extreme: share of trades / of gross losing pips |
|---|---|---|---|---|---|---|
| dev | A | 10: −13.5 | 88: −305.3 | 12: +11.2 | 77: −355.9 | 11.8% / 7.9% |
| | B | 15: +27.5 | 229: −327.4 | 13: −67.9 | 220: −514.2 | 5.9% / 5.5% |
| | D | 5: +1.8 | 194: −242.7 | 6: −12.3 | 197: −526.0 | 2.7% / 2.5% |
| | F | 0 | 150: −39.4 | 3: −22.2 | 158: −500.4 | 1.0% / 1.4% |
| val1 | A | 6: −34.8 | 93: −253.6 | 10: +15.0 | 91: −141.6 | 8.0% / 6.3% |
| | B | 19: −84.0 | 240: −514.9 | 22: −62.7 | 239: −224.6 | 7.9% / 9.6% |
| | D | 11: −68.3 | 208: −598.2 | 16: −20.7 | 205: −255.1 | 6.1% / 6.5% |
| | F | 1: −7.9 | 169: −439.8 | 1: −6.0 | 167: −257.3 | 0.6% / 0.9% |
| genuine | A | 0 | 28: −22.8 | 4: −0.4 | 36: +47.6 | 5.9% / 1.8% |
| | B | 3: −24.6 | 70: −213.1 | 7: −7.3 | 95: +3.9 | 5.7% / 5.8% |
| | D | 0 | 59: −175.6 | 3: −17.2 | 78: +63.6 | 2.1% / 2.7% |
| | F | 0 | 53: −100.3 | 0 | 56: −32.4 | 0% / 0% |
| journal | A | 1: −15.4 | 12: +17.3 | 1: −5.0 | 13: +62.4 | 7.4% / 16.2% |
| | B | 1: −16.0 | 32: −91.3 | 1: +8.4 | 52: +15.8 | 2.3% / 4.0% |
| | D | 0 | 28: −97.3 | 0 | 40: −5.2 | 0% / 0% |
| | F | 0 | 22: −83.5 | 0 | 27: −85.8 | 0% / 0% |

C and E fall between their neighbours; they are in the research output (`out/tables_p12.md`).

What phase 2 shows:
- **Entries at the adverse extreme are not responsible for a disproportionate share of losses.** They are rare, because STP's zones sit away from price: 0–8% of trades for B to F. Their share of losing pips is within a few points of their share of trades. The exceptions are A on the journal (2 trades) and B on val1 (9.6% against 7.9%).
- Per trade they are worse in val1, genuine and the journal: about −3.2 to −3.8 for B, against −0.9 to −1.5 elsewhere. In dev they are not: −1.4 against −1.9.
- **Leaving them all out** helps B in every sample (+40, +147, +32, +8 pips), but it changes no sign: B is still −842, −740, −209 and −76.

**Sensitivity.** A wider definition, "near the extreme" (%b ≥ 0.8 for a BUY, ≤ 0.2 for a SELL), covers about 20–30% of B's trades:
- B's near-extreme trades: dev −275.2 (128 trades), val1 −68.4 (145), genuine −103.8 (52), journal **+64.4** (17).
- So they are not consistently worse either.

The entries' full %b distribution is in `out/phase3.txt`.

## 4. Phase 3: momentum and RSI at the adverse extremes

**How the rules were tested:**
- For each configuration, the adverse-extreme entries in **dev only** were compared, winners against losers, on RSI 3, RSI 14, the MACD histogram, its 2-candle change and the fading test.
- The candidate rules were "skip the adverse-extreme entry when the feature is ≥ or ≤ a threshold", at the dev 20/40/50/60/80% quantiles, plus fading / not fading.
- The rule with the best dev net was kept, and needed at least 3 trades skipped and 3 kept.
- It was then applied unchanged to val1, genuine and the journal, and only to adverse-extreme entries.

**Separation in dev.** The AUC measures how well a feature separates winners from losers: 0.5 is no separation, 1.0 is perfect.
- At the band, dev had 28 adverse entries for B and 22 for A. The best feature was the 2-candle MACD-histogram change, with AUC 0.36 (B) and 0.18 (A). Losers had momentum still accelerating into the band.
- RSI 3 and RSI 14 gave AUC 0.39–0.63, no better than chance.

**The rules chosen on dev,** "skip when the MACD histogram rose by at least t in the trade's direction over the last 2 candles". Pips are the net effect of skipping; positive = the rule helped.

| Config | t | dev (chosen here) | val1 | genuine | journal |
|---|---|---|---|---|---|
| A | 0.09 | +62.9 (11 skipped) | +30.6 (6) | +0.4 (3) | +20.4 (2) |
| B | 0.18 | +72.1 (15) | +59.8 (14) | +3.3 (5) | 0 (0) |
| C | 0.19 | +63.4 (14) | +35.0 (11) | +7.5 (3) | 0 |
| D | 0.24 | +40.0 (4) | +3.1 (4) | 0 | 0 |
| E, F | – | too few adverse entries for any rule | | | |

**The same feature after dev.** In val1, the AUC of that MACD change for B is **0.49**, and for RSI 3 0.51: no separation. In genuine, the AUCs range from 0.31 to 0.6, often reversing dev's sign. The journal has 2 or fewer adverse entries per configuration.

**Against simply excluding every adverse entry,** for B:

| Sample | M/RSI filter | Exclude all adverse |
|---|---|---|
| val1 | −826.4 | −739.5 |
| genuine | −237.8 | −209.2 |
| journal | −83.1 | −75.5 |

**With the wider "near the extreme" definition,** dev chose RSI 3 thresholds. They fail out of sample. For B, the skipped trades:
- val1: **+39.1** (the filter skipped winners);
- genuine: −14.1;
- journal: **+92.0** (it cost 92 pips).

**What phase 3 shows:**
- **The existing momentum and RSI measures do not reliably tell continuation from exhaustion at the adverse extremes.** The one rule that did no harm out of sample touches about 3% of trades and is worth at most +60 pips over 4 months, while separating winners from losers no better than chance in validation. Excluding every adverse entry does at least as well.
- **No threshold is supported by the evidence.**

## 5. Phase 4: every configuration, with filters (S view; portfolio rows from the same run)

Legend:
- **−adv:** adverse-extreme entries excluded.
- **+M/RSI:** the dev-chosen MACD-change rule, applied to adverse entries only.
- **Entry:** the average entry improvement against B, in pips.
- **Missed:** immediate-entry winners not traded.

| Config | dev net (trades, DD, per day) | val1 net | genuine net | journal net | Entry (dev/val1/gen/jnl) | Missed (dev/val1/gen/jnl) |
|---|---|---|---|---|---|---|
| A | −663.5 (187, 677.6, −9.2) | −415.0 (200, 415.0, −5.0) | **+24.4** (68, 75.8, +0.8) | **+59.3** (27, 41.2, +3.3) | −1.60/−0.89/−1.50/−0.58 | 125/128/40/18 |
| A −adv | −661.2 (165) | −395.2 (184) | +24.8 (64) | +79.7 (25) | −1.14/−0.65/−1.49/−0.48 | 134/136/41/18 |
| A +M/RSI | −600.6 (176) | −384.4 (194) | +24.8 (65) | +79.7 (25) | | 128/129/41/18 |
| B | −882.0 (477, 883.0, −12.2) | −886.2 (520, 909.8, −10.7) | −241.1 (175, 325.5, −8.0) | −83.1 (86, 153.9, −4.6) | 0 | 0 |
| B −adv | −841.6 (449) | −739.5 (479) | −209.2 (165) | −75.5 (84) | 0 | 16/11/4/1 |
| B +M/RSI | −809.9 (462) | −826.4 (506) | −237.8 (170) | −83.1 (86) | 0 | 7/4/2/0 |
| C | −897.6 (440) | −826.7 (492) | −171.8 (166) | −19.6 (79) | +0.52/+0.43/+0.55/+0.72 | 30/17/5/2 |
| C −adv | −872.7 | −714.4 | −145.9 | −28.0 | | 41/27/6/3 |
| C +M/RSI | −834.2 | −791.7 | −164.3 | −19.6 | | 36/21/6/2 |
| D | −779.2 (402) | −942.3 (440) | −129.2 (140) | −102.5 (68) | +1.22/+1.08/+1.18/+1.55 | 58/55/22/10 |
| D −adv | −768.7 | −853.3 | −112.0 | −102.5 | | 63/63/23/10 |
| D +M/RSI | −739.2 | −939.2 | −129.2 | −102.5 | | 58/57/22/10 |
| E | −790.8 (356) | −781.2 (380) | −144.4 (127) | −99.1 (57) | +2.35/+2.19/+2.20/+2.46 | 87/101/30/15 |
| E −adv | −788.7 | −741.8 | −125.5 | −99.1 | | 88/102/30/15 |
| F | −562.0 (311) | −711.0 (338) | −132.7 (109) | −169.3 (49) | +4.04/+3.82/+3.78/+3.70 | 121/134/39/18 |
| F −adv | −539.8 | −697.1 | −132.7 | −169.3 | | 121/134/39/18 |

Full rows (wins/losses/break-even, win rate, gross pips, drawdown, per day for every variant, and the B–F portfolio rows) are in `out/phase4.md`.

**Available recommendations:**

| Sample | Recommendations |
|---|---|
| dev | 787 |
| val1 | 866 |
| genuine | 294 |
| journal | 146 |

**What the existing execution's rejection requirement keeps out, on the revised immediate baseline (B):**

| Sample | Profitable prevented | Losing avoided | Net avoided | Same recommendations, immediate vs existing |
|---|---|---|---|---|
| dev | 115, +1,010.3 | 141, −1,453.0 | **−442.7** | −476.7 vs −658.2 |
| val1 | 118, +974.8 | 144, −1,352.4 | **−377.6** | −496.5 vs −405.1 |
| genuine | 37, +264.8 | 51, −485.0 | **−220.2** | −10.9 vs +24.4 |
| journal | 17, +202.8 | 24, −220.1 | **−17.3** | −22.8 vs +53.0 |

Of everything tested, the existing execution (A) is the least bad in every sample, and it is the only one positive on genuine prices. Nearly all of its advantage comes from not trading most recommendations.

## 6. Intrabar uncertainty (5-minute candles only)

The headline is conservative: the stop first, when a candle reaches both the stop and a target. The alternative order (targets first; the fill-candle stop only when price certainly reached it after the fill) gives S nets of:

| Config | dev | val1 | genuine | journal |
|---|---|---|---|---|
| B | −878.5 (26 trades depend on order) | −830.9 (24) | −202.6 (6) | −83.1 (1) |
| C | −889.6 (18) | −782.7 (16) | −132.1 (5) | −19.6 (1) |
| D | −769.1 (16) | −899.5 (10) | −80.8 (3) | −102.5 (0) |
| E | −790.8 (13) | −739.7 (9) | −96.0 (3) | −99.1 (0) |
| F | −562.0 (12) | −688.6 (8) | −108.9 (2) | −169.3 (0) |

No sign changes and no ranking reverses in a way that would change a conclusion.

**Other limits:**
- The deeper fills are resting-limit fills with no queue: the best case.
- The dev and val1 samples use an estimated spread.
- The adverse-extreme samples are small: 2–41 trades per configuration and sample.

## 7. Conclusions

1. **The corrected baseline stands: STP's recommendations entered immediately lose money.** The corrections changed −99.4 to −83.1 on the published recommendations, and −216.3 to −241.1 on the genuine rebuilt weeks.
2. **Entry location within the zone does not decide profitability.** Deeper entries buy price with win rate and missed winners. No depth is profitable, none is consistently best, and per-trade expectancy does not improve.
3. **Adverse Bollinger-extreme entries are a small, mostly proportionate part of the losses.** Removing them helps slightly and consistently for B and C (+8 to +147 pips per sample), but leaves every configuration negative.
4. **The existing momentum and RSI measures add nothing reliable at those extremes.** No threshold survives chronological validation better than simple exclusion.
5. **Nothing here is a candidate for IG DEMO.** The production rejection entry remains the least bad execution of STP's recommendations. The open question remains STP's own expectancy, upstream of execution.

## Files

Research code and outputs, in `~/research/stp_baseline_20261213` (local git):
- `phase.py`: the corrected simulator (continuous, causal, depths B–F, S/P, both intrabar orders, indicators at entry).
- `features.py`: AutoBot's Bollinger, RSI and MACD at entry.
- `ana.py`, `report_tables.py`, `phase3.py`, `phase4.py`: the tables.
- `out/phase_rebuilt.json` and `out/phase_journal.json`: every trade and recommendation.
- `out/tables_p12.md`, `out/phase3.txt`, `out/phase4.md`, `out/reconcile_91.md`.
