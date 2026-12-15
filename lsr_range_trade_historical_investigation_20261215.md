# LSR and range trade: historical investigation by condition (15 December 2026)

Investigation only. Nothing was implemented, configured or deployed. Production (5b5019e) was not touched.
Tonight's testing was not affected.

The full regime reconstruction ran on 15 December, 17:15–19:29 UTC, at nice 19 with 1 core and 600 MB. It was
started early on the owner's instruction, which gave research priority while demo entries were paused.

Companion files:
- `lsr_range_trade_historical_investigation_20261215_tables.md`: every condition table, for all sources, research
  or replay only and live only, plus every restriction's list of trades lost and avoided.
- `lsr_range_trade_historical_investigation_20261215_per_trade.csv`: one row per trade, with all the conditions.

## 1. Answers in brief

**LSR's independence from Market Intelligence helps under every condition tested.**
- If Market Intelligence had judged LSR as a rejection strategy, it would have refused 71 of 155 trades. Those 71
  netted **+351.1 pips**: 38 winners worth +901.2 and 33 losers worth −550.1.
- The refused trades were profitable in every sample: development days +172.2, OOS-20 +83.0, FRESH-20 (unseen)
  +83.0 and live +12.9.
- As a continuation strategy it would have refused 105 trades worth +389.7.
- Admitting LSR through Market Intelligence would therefore have removed most of its profit. It would not have
  removed its losses.

**LSR's one stable weak condition is trading against an EMERGING hourly regime: 9 trades, 1 win, −123.5 pips.**
- It loses in every sample where it occurs: OOS-20 −37.6, FRESH-20 −49.0 and live −36.9, the last 3 out of 3 on
  14 December.
- Market Intelligence would have **admitted all nine**, so this weakness is not caused by independence. Making LSR
  dependent would not cure it.
- By contrast, LSR **against a confirmed TREND won 5 of 5, +237.4 pips**. Treating TREND and EMERGING alike would
  throw that away.

**REVERSAL RISK must be read on its own, and it shows no stable pattern for LSR.**
- **With the exhausted move:** 11 trades, +83.9 pips. That is 6 wins of 7 in OOS-20, but 1 of 3 in FRESH-20, and
  today's 12:57 sell lost −18.0.
- **Against the exhausted move:** 9 trades, −28.9 pips. That is −81.5 in OOS-20 but +52.6 in FRESH-20.
- Neither cell supports a rule. Barring LSR from trading with the exhausted move would have cost 140.0 pips of
  winners to avoid 56.1 pips of losers.

**Range trade has no demonstrated edge in any broad condition.** Its weak conditions agree across the replay and live
samples:
- the 5-minute trend running against the trade: −58.6 on 14;
- less than 20 pips left to the opposite edge: −52.9 on 21;
- a range formed by a move exhausting at its destination: −61.0 on 32.

The three together would turn −88.5 into +17.0 and cut the drawdown from 131.9 to 41.8. But that combination was
chosen after seeing these data, it removes 49 of 76 trades, and it loses 17 winners worth +90.6. It is a pointer
to what to watch live, not evidence for a rule.

**Waiting for the rejection to be confirmed does not make the entry too late.**
- Entries on the candle straight after the rejection did no better than later ones: −17.2 on 24, against −3.2 on 16
  for entries 15–30 minutes later.
- Entries that had given up the least from the rejection's extreme (under 3 pips) were the worst group: −65.6 on 25.
- The problem is **distance from the zone**, not time. Among trades whose rejection is clearly identified,
  entries within 6 pips of the zone were roughly flat (+16.8 on 29), while those 6–10 pips away lost (−34.5 on 14,
  28.6% wins).
- The underlying weakness is the size of the moves. The average favourable excursion is 4.8 pips against a 12-pip
  stop, so a range trade rarely gets far enough in its favour to pay for the losers.

**Today's reference sells:**
- **LSR 12:57 (−18.0)** was in the REVERSAL RISK "with the exhausted move" cell. That cell was historically
  favourable, and no restriction the history supports would have stopped this trade.
- **Range trade 15:00 (−12.0)** was in all three weak range-trade conditions. The 5-minute-trend-against condition
  alone would have stopped it.

## 2. Data and method

| Sample | Trades | Source | Excursions (MFE/MAE) |
|---|---|---|---|
| LSR research | 148 | the 11 Dec LSR research, live version v1_fix: 50 seeded random days, Jan 2024 – Mar 2026 (dev-10 32 trades, OOS-20 61, FRESH-20 55) | from ticks (a sell enters at the bid and is measured against the ask) |
| LSR live | 7 | demo trades from the broker, 14–15 Dec (all closed) | best pips from the trade record; MAE from production 5-minute candles |
| Range trade replay | 61 | stored 8-week BASE replay, 18 Oct – 11 Dec (replay code 5f7365f) | from 5-minute candles (approximate) |
| Range trade live | 15 | demo trades from the broker, 9 Nov – 15 Dec | as for LSR live |

**How the conditions were obtained.** At each entry, the bot's own analyser and Market Context code (production
5b5019e with the live `.env` switches) was run over the candle store up to the last finished 5-minute candle. From
that it recorded:
- the 5-minute state and the hourly regime with its direction, cause and range edges;
- the last edge event (zone, extreme and confirming close);
- the journey, the Major/Moderate barriers, and the regime changes of the week.

It also recorded the Market Intelligence verdicts LSR would have received had it not been independent:
- `range_admission` as a rejection strategy;
- `analyser/regime.admission` with X-1 as a continuation strategy.

**Validation:** on all 10 live LSR and range trades of 14–15 December, the reconstructed 5-minute state and hourly
regime match the live records exactly.

**Definitions.** All are existing ones.
- **Regime relation:** TREND/EMERGING with or against the trade; AT BARRIER with or against the journey; REVERSAL
  RISK with or against the exhausted move, where the regime's direction is the direction of the exhausted move.
  RANGING, CORRECTION and UNKNOWN (the start of a week, with no context yet) are counted under RANGING / other.
- **Established 5-minute trend:** the analyser state "trend" (not "emerging trend") opposite to the trade.
- **Levels:** Market Context barriers, using the strategies' own distances.
  - "Towards a level": a zone ahead within LSR's +20-pip protection and none behind within 7.
  - "Away from a level": a zone behind within 7 pips, which is LSR's 4-pip retreat plus the 3-pip near-level rule.
  - "Inside a zone": the entry is within a zone.
  - "Open space": neither.
- **Range trade:**
  - distance from the entry to the near edge of the rejection zone (for a sell, zone low − entry; negative means
    inside the zone);
  - pips given up from the rejection's extreme to the entry;
  - remaining distance to the opposite range edge;
  - how the range formed, read from the last regime change into RANGING: from AT BARRIER or REVERSAL RISK (a move
    exhausted at its destination), a stall, a false breakout, or earlier than the week.
- **Results:** break-even is |pips| < 0.5. Maximum drawdown is measured on the trades in time order. Live and
  research results are always also shown separately.

**Limits:**
1. **Samples are small.** About 40 condition cells were examined, so with 9–14 trades in a cell, one striking
   cell can arise by chance. For that reason the LSR cells are checked for stability across the three research
   samples and live (section 3.6), and the range-trade restrictions across replay and live (section 4.6).
2. LSR research prices for 2024 – March 2026 are vendor ticks, not the broker's. The long candle store runs one
   hour different in US summer time in 2024–25, and trades were aligned to it. LSR was designed on the dev-10 days;
   FRESH-20 is the unseen sample, and there LSR made +86.5 on 55 trades against +367.5 on 32 in dev-10.
3. **Range-trade rule eras:** 9 of the 15 live trades (9 Nov – 7 Dec) ran under the rules in force before the
   Market Intelligence programme, and only 6 (11–15 Dec) under the current rules. In the reconstruction, 4 replay trades and 3 live trades were not in a RANGING regime
   (TREND 4, REVERSAL RISK 3). Range-trade excursions measured from candles are approximate.
4. **Stale rejection edges:** for 20 range trades, the Market Context's last rejection was more than 30 minutes
   before the entry, so it was probably not the rejection that triggered the trade. Section 4.2 therefore repeats
   the distance tables on the 51 trades with a rejection 30 minutes old or less.
5. The live demo remains the judge (standing rule). These totals answer the owner's specific question and are not
   a replay verdict on a rule.

## 3. LSR (155 closed trades: 148 research and 7 live)

Overall: 155 trades, 82 wins, 73 losses, 0 break-even, 52.9% wins, **+671.0 pips**. Average win +23.0, average loss
−16.6, maximum drawdown 98.0, maximum MFE 146.4 (average 24.7), maximum MAE 22.9 (average 12.0).

By source: research 148 trades, +742.8, 54.7% wins; **live 7 trades, −71.8, 1 win**.

### 3.1 Hourly regime (REVERSAL RISK and AT BARRIER kept separate)

| Condition | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| With TREND | 16 | 9 | 7 | 0 | 56.2 | +4.0 | 14.7 | −18.3 | 89.5 | 67.5 | 19.8 | 18.7 | 12.2 |
| With EMERGING | 7 | 3 | 4 | 0 | 42.9 | −32.4 | 9.5 | −15.2 | 41.7 | 33.5 | 16.7 | 19.7 | 12.7 |
| **Against TREND** | 5 | 5 | 0 | 0 | 100 | **+237.4** | 47.5 | – | 0.0 | 129.7 | 73.8 | 15.4 | 11.6 |
| **Against EMERGING** | 9 | 1 | 8 | 0 | 11.1 | **−123.5** | 8.9 | −16.6 | 123.5 | 23.2 | 9.1 | 22.9 | 16.3 |
| REVERSAL RISK, with the exhausted move | 11 | 7 | 4 | 0 | 63.6 | +83.9 | 20.0 | −14.0 | 36.6 | 82.9 | 28.0 | 21.6 | 11.0 |
| REVERSAL RISK, against the exhausted move | 9 | 4 | 5 | 0 | 44.4 | −28.9 | 15.7 | −18.3 | 73.1 | 58.2 | 15.5 | 19.2 | 14.1 |
| AT BARRIER, with the journey | 4 | 2 | 2 | 0 | 50.0 | +0.9 | 12.8 | −12.3 | 24.7 | 51.1 | 25.0 | 16.9 | 14.0 |
| AT BARRIER, against the journey | 10 | 5 | 5 | 0 | 50.0 | −6.3 | 17.1 | −18.4 | 55.8 | 61.6 | 19.6 | 18.7 | 12.0 |
| RANGING | 77 | 42 | 35 | 0 | 54.5 | **+360.3** | 22.5 | −16.7 | 77.7 | 136.9 | 24.7 | 19.2 | 11.2 |
| CORRECTION | 5 | 2 | 3 | 0 | 40.0 | +79.2 | 60.4 | −13.8 | 36.2 | 146.4 | 34.3 | 19.4 | 14.7 |
| UNKNOWN (start of week) | 2 | 2 | 0 | 0 | 100 | +96.4 | 48.2 | – | 0.0 | 99.2 | 62.5 | 7.3 | 5.2 |

Grouped:
- **With the hourly regime (TREND or EMERGING):** 23 trades, 52.2% wins, −28.4.
- **Against it:** 14 trades, 42.9% wins, +113.9. The two halves are opposite: TREND +237.4 and EMERGING −123.5.

LSR's profit comes mainly from RANGING hours (+360.3) and from the rare reversals of a confirmed trend.

### 3.2 5-minute analyser state at entry

| Condition | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Emerging trend with | 29 | 19 | 10 | 0 | 65.5 | +322.6 | 24.9 | −15.1 | 36.7 | 129.7 | 30.0 | 18.7 | 10.3 |
| Emerging trend against | 49 | 25 | 24 | 0 | 51.0 | +189.0 | 23.6 | −16.7 | 182.6 | 136.9 | 23.9 | 22.9 | 11.7 |
| Trend with | 19 | 9 | 10 | 0 | 47.4 | +80.6 | 28.1 | −17.2 | 73.7 | 146.4 | 27.5 | 19.7 | 13.7 |
| **Trend against (established)** | 29 | 14 | 15 | 0 | 48.3 | +74.9 | 22.4 | −15.9 | 82.7 | 72.5 | 21.4 | 19.5 | 12.7 |
| Consolidation | 27 | 15 | 12 | 0 | 55.6 | +40.8 | 17.0 | −17.8 | 84.5 | 76.2 | 23.8 | 19.4 | 11.9 |
| Possible reversal | 2 | 0 | 2 | 0 | 0.0 | −36.9 | – | −18.4 | 36.9 | 3.0 | 1.4 | 18.4 | 18.2 |

Against an established 5-minute trend, LSR still made +74.9 on 29 trades. That figure is unstable, though:
- OOS-20 +87.0 and dev-10 +57.3;
- FRESH-20 −39.6, and live 0 of 2 (−29.8), including today's 16:10 sell.

### 3.3 Structural levels

| Condition | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Away from a level, another within 20 ahead | 34 | 23 | 11 | 0 | 67.6 | +306.6 | 20.8 | −15.7 | 65.6 | 129.7 | 28.3 | 19.4 | 11.0 |
| Away from a level, nothing ahead within 20 | 1 | 0 | 1 | 0 | 0.0 | −11.8 | – | −11.8 | 11.8 | 1.1 | 1.1 | 15.0 | 15.0 |
| Towards a level (zone ahead within 20) | 15 | 7 | 8 | 0 | 46.7 | +95.1 | 31.8 | −16.0 | 55.2 | 84.8 | 27.6 | 21.6 | 11.1 |
| Inside a zone | 88 | 42 | 46 | 0 | 47.7 | +207.3 | 23.2 | −16.7 | 152.8 | 146.4 | 22.8 | 22.9 | 12.8 |
| Open space | 17 | 10 | 7 | 0 | 58.8 | +73.8 | 20.7 | −19.0 | 58.9 | 99.2 | 26.3 | 19.2 | 10.3 |

- **Trading away from a level** (a zone behind it to lean on) is LSR's best structural position: 67.6% wins and
  positive in all three research samples.
- **Towards a level:** +150.2 on 11 trades in research, but **0 of 4 (−55.1) live**. The research figure rests
  mostly on OOS-20 (+139.0 on 8 trades), so the two disagree and neither supports a rule yet.

### 3.4 Independence: what Market Intelligence would have done

| Market Intelligence verdict (if LSR were not exempt) | Trades | Net of those trades | Trades lost (winners) | Losses avoided | LSR net without → with MI | Max DD |
|---|---|---|---|---|---|---|
| As a rejection strategy: refused | 71 | +351.1 | 38 (+901.2) | 33 (−550.1) | 671.0 → 319.9 | 98.0 → 84.7 |
| As a continuation strategy: refused | 105 | +389.7 | 56 (+1191.9) | 49 (−802.2) | 671.0 → 281.3 | 98.0 → 134.0 |

The trades Market Intelligence would refuse as a rejection strategy, by sample (trades / wins / net):

| | dev-10 | OOS-20 | FRESH-20 | live |
|---|---|---|---|---|
| Refused | 18 / 11W / +172.2 | 24 / 13W / +83.0 | 28 / 13W / +83.0 | 1 / 1W / +12.9 |
| Admitted | 14 / 9W / +195.3 | 37 / 21W / +205.8 | 27 / 14W / +3.5 | 6 / 0W / −84.7 |

By regime, applying Market Intelligence as a rejection strategy would have:
- **RANGING / other:** refused 63 of 84 trades, worth **+331.2**. Here independence clearly helps.
- **AT BARRIER against the journey:** refused 3 that netted +42.6 and admitted 7 that lost −48.9. It picked the
  wrong ones.
- **REVERSAL RISK:** refused 2 of 11 "with the exhausted move" (+5.5) and 2 of 9 "against" (−11.2), so it makes
  no material difference.
- **TREND / EMERGING, with or against:** admitted all 37. This includes all 9 losing EMERGING-against trades and
  all 5 TREND-against winners, so it makes no difference.

**Conclusion on independence.** It is beneficial in RANGING and neutral in REVERSAL RISK and TREND/EMERGING. In AT
BARRIER, Market Intelligence would have refused the better trades. **No condition was found in which removing
independence would have removed more losses than profits.** LSR's genuinely weak condition (against EMERGING) lies
outside Market Intelligence's reach, because it admits those trades.

### 3.5 Restrictions: profitable trades lost and losing trades avoided

| Restriction (LSR, all 155) | Removed | Winners lost | Losers avoided | Net → | Max DD → | Win % → |
|---|---|---|---|---|---|---|
| Not against an EMERGING regime | 9 | 1 (+8.9) | 8 (−132.4) | 671.0 → **794.5** | 98.0 → 77.7 | 52.9 → 55.5 |
| Not against a TREND regime | 5 | 5 (+237.4) | 0 | → 433.6 | → 132.1 | → 51.3 |
| Not against TREND or EMERGING | 14 | 6 (+246.3) | 8 (−132.4) | → 557.1 | → 96.2 | → 53.9 |
| Not with TREND or EMERGING | 23 | 12 (+160.7) | 11 (−189.1) | → 699.4 | → 94.0 | → 53.0 |
| Not with the exhausted move in REVERSAL RISK | 11 | 7 (+140.0) | 4 (−56.1) | → 587.1 | → 109.2 | → 52.1 |
| Not against the exhausted move in REVERSAL RISK | 9 | 4 (+62.6) | 5 (−91.5) | → 699.9 | → 98.0 | → 53.4 |
| Not in AT BARRIER | 14 | 7 (+111.3) | 7 (−116.7) | → 676.4 | → 90.6 | → 53.2 |
| Not against an established 5-minute trend | 29 | 14 (+313.1) | 15 (−238.2) | → 596.1 | → 120.1 | → 54.0 |
| Not towards a level within 20 | 15 | 7 (+222.8) | 8 (−127.7) | → 575.9 | → 126.4 | → 53.6 |
| Market Intelligence as a rejection strategy | 71 | 38 (+901.2) | 33 (−550.1) | → 319.9 | → 84.7 | → 52.4 |
| Market Intelligence as a continuation strategy | 105 | 56 (+1191.9) | 49 (−802.2) | → 281.3 | → 134.0 | → 52.0 |

The trade-by-trade lists for each restriction are in the tables file.

The EMERGING-against trades:
- **The one winner lost:** LSRR096, 5 Jan 2024 16:48 sell, +8.9.
- **The eight losers avoided:**
  - LSRR095, 5 Jan 2024 buy, −22.1
  - LSRR059, 3 Mar 2025 sell, −19.1
  - LSRR050, 18 Nov 2024 sell, −18.5
  - LSRR098, 25 Jan 2024 buy, −18.4
  - LSRR106, 24 Sep 2024 sell, −17.4
  - live 14 Dec 09:35 buy, −18.0
  - live 14 Dec 15:06 buy, −17.8
  - live 14 Dec 17:33 buy, −1.1

### 3.6 Stability across samples

The cells were split into dev-10, OOS-20, FRESH-20 and live (full table in the tables file).

**Stable:**
- RANGING is positive in every research sample (+116.4, +155.0, +87.8).
- TREND-against is positive wherever it occurs (+48.0, +155.3, +34.1).
- EMERGING-against is negative wherever it occurs (−37.6, −49.0, live −36.9).
- "Away from a level with another ahead" is positive in every sample.

**Unstable (the sign flips between samples):**
- both REVERSAL RISK cells;
- AT BARRIER against the journey;
- an established 5-minute trend against the trade;
- "inside a zone", "open space" and "towards a level".

Only the stable cells can be read as findings. EMERGING-against is the single condition in which LSR's freedom has
cost money consistently. Even so, 9 trades with 1 win is weak evidence on its own. The 14 December live trades
were not used in building LSR, and they repeat it.

## 4. Range trade (76 closed trades: 61 replay and 15 live)

Overall: 76 trades, 30 wins, 43 losses, 3 break-even, 39.5% wins, **−88.5 pips**. Average win +7.0, average loss
−6.9, maximum drawdown 131.9, maximum MFE 18.0 (average 4.8), maximum MAE 17.8 (average 7.1).

By source: replay 61 trades, −24.2, 42.6% wins; live 15 trades, −64.3, 26.7% wins.

### 4.1 Distance between the entry and the rejection zone (all 76)

| Entry's distance from the zone's edge (pips) | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Inside the zone (< 0) | 13 | 4 | 9 | 0 | 30.8 | −46.9 | 6.6 | −8.1 | 53.7 | 13.3 | 3.4 | 16.8 | 9.0 |
| 0 to < 3 | 10 | 5 | 4 | 1 | 50.0 | +8.3 | 7.5 | −7.2 | 16.7 | 18.0 | 5.8 | 13.2 | 6.2 |
| 3 to < 6 | 23 | 9 | 13 | 1 | 39.1 | −15.1 | 7.0 | −6.0 | 26.7 | 17.6 | 5.4 | 14.1 | 6.3 |
| 6 to < 10 | 18 | 7 | 10 | 1 | 38.9 | −16.7 | 6.2 | −6.0 | 25.4 | 11.3 | 4.5 | 17.8 | 6.7 |
| 10 or more | 5 | 3 | 2 | 0 | 60.0 | +8.9 | 5.7 | −4.1 | 8.2 | 13.3 | 6.8 | 9.0 | 5.8 |
| No edge event | 7 | 2 | 5 | 0 | 28.6 | −27.0 | 11.4 | −10.0 | 36.0 | 11.9 | 3.6 | 15.5 | 9.3 |

### 4.2 Is waiting for confirmation too late?

These tables use only the 51 trades whose rejection edge was at most 30 minutes before the entry.

| Time from the rejection candle to the entry | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Avg MFE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 min (the next candle) | 24 | 8 | 13 | 3 | 33.3 | −17.2 | 7.0 | −5.6 | 35.8 | 4.3 | 5.9 |
| 10 min | 11 | 4 | 7 | 0 | 36.4 | −19.4 | 5.9 | −6.2 | 21.7 | 3.8 | 6.9 |
| 15–30 min | 16 | 8 | 8 | 0 | 50.0 | −3.2 | 7.2 | −7.6 | 49.0 | 6.7 | 8.1 |

| Pips given up from the rejection's extreme | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Avg MFE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| < 3 | 15 | 6 | 9 | 0 | 40.0 | −30.5 | 7.8 | −8.6 | 49.0 | 5.2 | 8.8 |
| 3 to < 6 | 13 | 7 | 5 | 1 | 53.8 | +8.0 | 6.1 | −6.9 | 23.1 | 7.0 | 6.0 |
| 6 to < 9 | 14 | 6 | 7 | 1 | 42.9 | +2.5 | 6.8 | −5.5 | 12.0 | 5.1 | 5.7 |
| 9 to < 12 | 4 | 0 | 3 | 1 | 0.0 | −19.2 | – | −6.3 | 19.2 | 1.0 | 9.2 |
| 12 or more | 5 | 1 | 4 | 0 | 20.0 | −0.6 | 7.3 | −2.0 | 7.9 | 1.6 | 4.1 |

| Entry's distance from the zone (fresh edges) | Trades | W | L | BE | Win % | Net | Avg MFE | Avg MAE |
|---|---|---|---|---|---|---|---|---|
| Inside the zone | 6 | 2 | 4 | 0 | 33.3 | −23.4 | 4.7 | 10.3 |
| 0 to < 6 | 29 | 13 | 14 | 2 | 44.8 | +16.8 | 5.8 | 6.0 |
| 6 to < 10 | 14 | 4 | 9 | 1 | 28.6 | −34.5 | 3.3 | 7.2 |
| 10 or more | 2 | 1 | 1 | 0 | 50.0 | +1.3 | 4.8 | 6.0 |

**Answer:** the delay itself is not the problem.
- The earliest entries, on the next candle and within 3 pips of the extreme, were no better than later ones.
- What hurts is an entry 6 or more pips beyond the zone (−34.5 on 14), or 9 or more pips from the extreme (−19.8
  on 9). That happens when the confirming candle itself is long, as at 15:00 today. Entries inside the zone also
  lost.
- These groups are small. Across all 76 trades, barring entries 6 or more pips from the zone saves only 7.8 pips,
  and in the replay it saves nothing (−4.3). So this is a pattern to watch, not a rule.

### 4.3 5-minute trend at entry

| Condition | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Trend against (established)** | 14 | 4 | 9 | 1 | 28.6 | **−58.6** | 4.6 | −8.5 | 63.1 | 11.4 | 3.8 | 17.8 | 9.2 |
| Emerging trend against | 30 | 14 | 14 | 2 | 46.7 | +12.4 | 8.4 | −7.6 | 36.4 | 18.0 | 6.9 | 16.8 | 7.3 |
| Emerging trend with | 10 | 3 | 7 | 0 | 30.0 | +5.4 | 8.7 | −3.0 | 12.0 | 15.4 | 3.8 | 13.2 | 4.4 |
| Trend with | 3 | 1 | 2 | 0 | 33.3 | −12.5 | 4.6 | −8.6 | 12.5 | 10.0 | 4.0 | 11.9 | 7.0 |
| Ranging | 13 | 3 | 10 | 0 | 23.1 | −44.1 | 9.6 | −7.3 | 56.1 | 11.9 | 3.1 | 15.5 | 8.3 |
| Consolidation | 6 | 5 | 1 | 0 | 83.3 | +8.9 | 2.8 | −5.2 | 5.2 | 6.5 | 2.8 | 7.4 | 3.4 |

("Against" means the 5-minute trend is still moving into the zone being faded.)

An emerging trend against the trade is harmless (+12.4 on 30). A confirmed trend against it is not (−58.6 on 14,
28.6% wins). Of the 13 "5-minute ranging" trades, 8 are live trades from before 8 Dec, under the earlier rules.

### 4.4 Remaining distance to the opposite range edge

| Remaining (pips) | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| < 12 (less than the stop) | 10 | 3 | 6 | 1 | 30.0 | −22.8 | 3.7 | −5.7 | 30.8 | 7.3 | 2.2 | 11.9 | 5.6 |
| 12 to < 20 | 11 | 3 | 7 | 1 | 27.3 | −30.1 | 7.1 | −7.3 | 33.2 | 13.3 | 5.6 | 16.1 | 7.1 |
| 20 to < 30 | 11 | 6 | 5 | 0 | 54.5 | +26.9 | 8.5 | −4.8 | 17.4 | 17.6 | 5.7 | 9.2 | 5.9 |
| 30 or more | 37 | 16 | 20 | 1 | 43.2 | −35.5 | 6.5 | −7.0 | 50.3 | 18.0 | 5.3 | 17.8 | 7.5 |
| No range edges | 7 | 2 | 5 | 0 | 28.6 | −27.0 | 11.4 | −10.0 | 36.0 | 11.9 | 3.6 | 15.5 | 9.3 |

### 4.5 How the range formed

| Formation | Trades | W | L | BE | Win % | Net | Avg win | Avg loss | Max DD | Max MFE | Avg MFE | Max MAE | Avg MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **After a move exhausted at its destination (from AT BARRIER / REVERSAL RISK)** | 32 | 13 | 19 | 0 | 40.6 | **−61.0** | 5.2 | −6.7 | 65.1 | 13.3 | 4.2 | 17.8 | 7.2 |
| After a directional move stalled | 9 | 3 | 6 | 0 | 33.3 | −36.5 | 6.1 | −9.1 | 43.8 | 8.8 | 3.4 | 14.1 | 7.8 |
| After a failed breakout | 11 | 5 | 5 | 1 | 45.5 | +12.6 | 8.2 | −5.6 | 22.4 | 15.4 | 5.5 | 11.2 | 6.3 |
| Range formed before that week | 19 | 6 | 11 | 2 | 31.6 | −26.0 | 8.1 | −6.8 | 45.5 | 17.6 | 5.2 | 15.5 | 7.0 |
| Other (hourly structure) | 5 | 3 | 2 | 0 | 60.0 | +22.4 | – | – | – | 18.0 | – | 16.8 | – |

Ranges that formed after a long directional move exhausted at its destination are the most common kind and the
worst. Their average MFE is only 4.2 pips: price drifts or keeps pressing instead of rotating cleanly between the
range edges.

### 4.6 Restrictions: profitable trades lost and losing trades avoided

| Restriction (range trade, all 76) | Removed | Winners lost | Losers avoided | Net → | Max DD → | Replay / live net change |
|---|---|---|---|---|---|---|
| Not against an established 5-minute trend | 14 | 4 (+18.3) | 9 (−76.5) | −88.5 → −29.9 | 131.9 → 96.7 | +37.5 / +21.1 |
| Not with less than 20 to the opposite edge | 21 | 6 (+32.4) | 13 (−85.0) | → −35.6 | → 78.9 | +27.1 / +25.8 |
| Not with less than the stop (12) to the opposite edge | 10 | 3 (+11.1) | 6 (−34.0) | → −65.7 | → 102.8 | – |
| Not in a range formed by exhaustion | 32 | 13 (+67.1) | 19 (−128.1) | → −27.5 | → 82.8 | +31.6 / +29.4 |
| Not against a 5-minute trend or emerging trend | 44 | 18 (+136.4) | 23 (−182.3) | → −42.3 | → 69.3 | – |
| Not more than 6 pips from the zone | 23 | 10 (+60.3) | 12 (−68.2) | → −80.7 | → 119.5 | −4.3 / +12.1 |
| Not more than 9 pips from the extreme | 14 | 5 (+30.4) | 8 (−28.9) | → −89.6 | → 131.0 | – |
| 5-minute trend against OR less than 20 remaining | 32 | 10 (+50.7) | 20 (−137.5) | → −1.4 | → 59.2 | +52.2 / +34.9 |
| The above OR exhaustion-formed | 49 | 17 (+90.6) | 30 (−195.8) | → +17.0 | → 41.8 | +65.2 / +40.3 |

The trade-by-trade lists of winners lost and losers avoided are in the tables file.

Three single conditions agree in direction across replay and live:
- an established 5-minute trend against the trade;
- less than 20 pips to the opposite edge;
- a range formed by exhaustion.

None of them makes range trade profitable alone. The combinations were chosen after looking at these data and
remove most trades, so they show the size of the effect, not an expected result.

## 5. The reference cases (15 December)

| | LSR sell 12:57:33 | Range trade sell 15:00:07 | (also) LSR sell 16:10:18 |
|---|---|---|---|
| Result | −18.0 (MFE 7.1, MAE 21.6) | −12.0 (MFE 7.2, MAE 16.1) | −11.8 (MFE 1.1, MAE 15.0) |
| Hourly regime | REVERSAL RISK down: **with the exhausted move** | RANGING 12812–12839.6, formed at 14:05 from REVERSAL RISK down (**exhaustion-formed**) | RANGING |
| 5-minute state | emerging trend up (against) | **trend up, slow grind (against, established)** | trend up (against, established) |
| Levels | towards a level: Major zone 7.6 ahead, Major 14.4 behind | zone low 12839.6; the rejection's extreme was 12837.4; entry **8.9 below the zone**, 6.7 given up; **18.7 to the opposite edge** | Major zone 0.5 behind (away from a level) |
| Market Intelligence (if not exempt) | rejection group: admitted (A-3: a rejection with the journey); continuation group: refused | rejection rules applied (RT-1): admitted | rejection group: admitted |
| Historical cell | with the exhausted move: 11 trades, +83.9, unstable | in all three weak cells: trend against (−58.6), less than 20 remaining (−52.9), exhaustion-formed (−61.0) | 5-minute trend against: unstable (+74.9 overall; FRESH-20 and live negative) |
| Restriction that would have stopped it | only ones the history rejects (no LSR with the exhausted move: −101.9 research; no LSR towards a level: −150.2 research) | not against an established 5-minute trend (alone); not less than 20 remaining; not exhaustion-formed | no LSR against an established 5-minute trend (−104.7 research) |

The LSR 12:57 loss is consistent with a strategy that wins about 53% of the time. Nothing at entry placed it in a
historically bad condition. The range trade at 15:00 is the typical range-trade loss: an entry on a long
confirmation candle, in a range formed by exhaustion, with the 5-minute trend still pushing into the zone.

## 6. Conclusions

1. **LSR independence: keep it.** It helps in RANGING, makes little difference in REVERSAL RISK and TREND/EMERGING,
   and in AT BARRIER Market Intelligence would have picked the worse trades. Applying Market Intelligence would have
   cost +351 to +390 pips, and the refused trades were profitable in every sample including live.
2. **LSR's single consistent weak condition is against an EMERGING hourly regime: 9 trades, −123.5.** Market
   Intelligence admits these trades, so it is a matter for LSR's own rules, if the owner wishes to act on it. It is
   not a reason to remove independence. Any such rule must not include a confirmed TREND, where LSR won 5 of 5
   (+237.4).
3. **REVERSAL RISK does not separate LSR's winners from its losers.** Both directions flip sign between samples, so
   no restriction is supported. Today's 12:57 loss falls in a cell that was historically favourable.
4. **Range trade: waiting for confirmation does not make entries too late.** The weak points are:
   - entries far from the zone when the confirming candle is long;
   - a confirmed 5-minute trend still pressing into the zone;
   - little room to the opposite edge;
   - ranges born from an exhausted move.
   Each agrees across replay and live, but the samples are small, and even the best in-sample combination only
   brings the strategy to about break-even (+17.0 on 27 trades).
5. **Proposed for observation only, not implementation:** on the live demo, record which of these conditions
   applies to each LSR and range-trade entry:
   - the hourly regime relation, with EMERGING-against separated;
   - the 5-minute state;
   - for range trades, the entry's distance from the zone and the distance remaining to the opposite edge.

   The trade record already carries the 5-minute state. The others can be derived afterwards from the recorded
   Market Context changes, as this study did.

   The live demo can then confirm or refute them. Any rule would be the owner's decision.

## 7. Reproduction

Everything is in `/home/autobot/research/lsr_range_hist_20261215/` and is read-only towards production:
- `prep.py` builds the trades, with their prices and excursions.
- `ctxdrive.py` reconstructs the conditions with production code, using nice 19 and a 600 MB cap.
- `analyse.py` produces the main tables.
- `fresh_edge.py`, `extra.py` and `by_sample.py` produce the supplements.
- `run.log` records the run.
