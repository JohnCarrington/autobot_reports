# Mixed-timeframe test of the chart indicators: M1 entries with M5 or H1 context and exits, against all-M5 and all-H1

Research only. There was no production change and no broker call. The configurations were declared before any run: `PREREG.md`, sha256 d74d53be…. This extends a7b73a6 and reuses its candles, AutoBot's indicator formulas and its execution.

## 1. Answer

**No mixed-timeframe or higher-timeframe configuration captures the dominant movements profitably on unseen days.**
- **2024** (292 days of archived broker ticks): all 30 configurations lose.
- **2025:** not run. Under the pre-declared rule only configurations positive in 2024 go forward, and none was.

**Moving holding and exit to higher timeframes works as the brief intended**, but it costs entry delay:

| | M1 only | M5 context and exit | H1 context and exit |
|---|---|---|---|
| Premature exits | 1,242–3,578 | 151–783 | 1–46 |
| Unnecessary trades | 2,604–7,814 | 459–4,567 | 30–104 |
| Losses | −22 to −54 pips a day | −6 to −26 a day | −0.4 to −5.5 a day |

- **The M1 entry's responsiveness does not survive a higher-timeframe context.**
  - With M1 entry and M5 context, the median entry comes 17–22 pips into a movement, against 13–21 for M1 alone. The M5 context holds back the early M1 signals.
  - With H1 context, it comes 32–34 pips in (11.5 for the crossover form), and only 119–188 of 829 movements are entered at all.
- **The best rows hold a position for days.** M1+H1 with price beyond the H1 100/200 EMAs and an H1 200 EMA exit made −104 pips over 292 days, with a maximum drawdown of 980 pips. This is a multi-day trend position that gives back its gains in reversals. It is not two or three intraday trades a day.

**On 22 December:**
- The only configurations at or above zero were M1 entry with M5 context and an M5 200 EMA exit (C1 and C2): +3.1 pips.
- The H1 families were holding a sell opened on **14 December** at 12872. On 15–21 December they gained +70.7 marked to market. On 22 December they lost 12.7–54.4 while the morning rally went against that sell.

## 2. How it was run

**Families** (entry timeframe / context and exit timeframe):
- M1all: the a7b73a6 reference;
- M5all;
- H1all;
- M1+M5;
- M1+H1.

**Entry**, on each finished entry candle, when flat:
- **FAST:** EMA7 > 13 > 21 and close > EMA7.
- **MOM:** MACD 35/45/30 histogram > 0.
- **Context**, read from the latest **finished** context candle:
  - C1: close beyond its 100 and 200 EMAs;
  - C2: its 100 EMA sloping the trade's way;
  - C3: its 100 EMA beyond its 200, the crossover state.

**Exit**, on each finished context candle: X100 (close beyond the 100 EMA) or X200 (beyond the 200). Fast EMAs crossing against a position never close it.

**Execution and data:**
- Fill on the first broker tick after the decision: buy at the offer, sell at the bid.
- Results are marked to market daily, because positions can last days.
- A common warm-up applies: no trading until every indicator on M1, M5 and H1 is ready.
- Indicators continue across weekends. Positions are flattened before a missing day.
- On 15–22 December, the M5 and H1 history before the first stored tick (14 December) comes from production's stored broker candles, used for warm-up only.

**Measures**, against the hindsight sustained legs (20-pip zigzag, ≥ 30 pips over ≥ 30 min):
- **Entry delay:** pips from a leg's origin to the first entry in its direction inside it.
- **Premature exit:** an in-direction trade closed before the leg's extreme, after which the leg ran at least 20 pips further.
- **Unnecessary trade:** opened against the sustained leg it falls in, or outside every sustained leg.

## 3. 15–22 December (broker ticks; marked to market)

| Config | 22 Dec trades opened | 22 Dec net (marked to market) | 15–21 Dec net (marked, 5 days) | Days positive (of 6) | Entry delay median (pips) | Legs entered | Premature exits | Unnecessary trades | All trades |
|---|---|---|---|---|---|---|---|---|---|
| M1all C1/X100 | 26 | -52.2 | -325.7 | 2 | 16.0 | 24/25 | 48 | 107 | 199 |
| M1all C1/X200 | 26 | -43.3 | -510.4 | 0 | 16.1 | 23/25 | 66 | 124 | 234 |
| M1all C2/X100 | 41 | -71.8 | -440.3 | 1 | 13.0 | 24/25 | 71 | 159 | 277 |
| M1all C2/X200 | 44 | -75.3 | -668.2 | 0 | 16.1 | 23/25 | 72 | 191 | 331 |
| M1all C3/X100 | 17 | -60.2 | -340.9 | 0 | 24.2 | 20/25 | 39 | 92 | 171 |
| M1all C3/X200 | 13 | -48.6 | -350.1 | 0 | 25.9 | 19/25 | 31 | 64 | 125 |
| M5all C1/X100 | 6 | -25.2 | -310.2 | 1 | 24.5 | 15/25 | 11 | 20 | 48 |
| M5all C1/X200 | 5 | -2.9 | -275.9 | 1 | 24.7 | 14/25 | 12 | 17 | 45 |
| M5all C2/X100 | 9 | -32.4 | -370.1 | 1 | 22.8 | 17/25 | 17 | 30 | 68 |
| M5all C2/X200 | 6 | -9.1 | -409.9 | 1 | 24.7 | 14/25 | 18 | 20 | 54 |
| M5all C3/X100 | 4 | -23.0 | -226.8 | 1 | 28.2 | 12/25 | 7 | 18 | 39 |
| M5all C3/X200 | 3 | -9.4 | -158.1 | 2 | 29.8 | 11/25 | 4 | 14 | 29 |
| H1all C1/X100 | 0 | -14.5 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| H1all C1/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| H1all C2/X100 | 3 | -37.8 | +70.7 | 4 | 51.0 | 1/25 | 0 | 3 | 4 |
| H1all C2/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| H1all C3/X100 | 0 | -14.5 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| H1all C3/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| M1+M5 C1/X100 | 8 | -8.2 | -343.5 | 1 | 24.3 | 16/25 | 17 | 32 | 67 |
| M1+M5 C1/X200 | 6 | +3.1 | -278.1 | 2 | 24.5 | 15/25 | 15 | 21 | 53 |
| M1+M5 C2/X100 | 11 | -17.6 | -410.7 | 1 | 22.0 | 18/25 | 23 | 46 | 91 |
| M1+M5 C2/X200 | 6 | +3.1 | -267.0 | 2 | 24.5 | 15/25 | 15 | 21 | 53 |
| M1+M5 C3/X100 | 20 | -31.9 | -468.4 | 1 | 22.7 | 13/25 | 41 | 124 | 183 |
| M1+M5 C3/X200 | 16 | -29.9 | -354.0 | 1 | 25.6 | 12/25 | 32 | 89 | 134 |
| M1+H1 C1/X100 | 2 | -33.2 | +70.7 | 4 |  | 0/25 | 0 | 3 | 3 |
| M1+H1 C1/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| M1+H1 C2/X100 | 4 | -54.4 | +70.7 | 4 | 51.0 | 1/25 | 0 | 4 | 5 |
| M1+H1 C2/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |
| M1+H1 C3/X100 | 6 | -37.0 | +70.7 | 4 | 16.7 | 1/25 | 1 | 3 | 7 |
| M1+H1 C3/X200 | 0 | -12.7 | +70.7 | 4 |  | 0/25 | 0 | 1 | 1 |

For the H1 families, the "unnecessary" count of 1 is the 14 December sell: it was opened before the scored window began.

### The three 22 December movements, configuration by configuration

| Config | Movement | Position at the origin | First entry in its direction (time, pips after origin) | Exit of that trade (time, pips from the extreme) | Trades opened in it | Of them against it |
|---|---|---|---|---|---|---|
| M1all C1/X100 | Overnight decline | against it (since 21 23:04) | 00:04, 4.9 | 22 00:44, 31.3 | 9 | 4 |
| M1all C1/X100 | Morning rally | against it (since 22 06:11) | 07:58, 13.5 | 22 09:38, 44.2 | 7 | 3 |
| M1all C1/X100 | Afternoon decline | against it (since 22 13:19) | 14:29, 21.1 | 22 14:31, 19.3 | 9 | 4 |
| M5all C1/X200 | Overnight decline | against it (since 21 23:25) | 01:25, 11.5 | 22 08:15, 24.2 | 2 | 1 |
| M5all C1/X200 | Morning rally | against it (since 22 01:25) | 08:15, 24.2 | 22 17:20, 34.4 | 1 | 0 |
| M5all C1/X200 | Afternoon decline | against it (since 22 08:15) | none |  | 0 | 0 |
| M5all C3/X200 | Overnight decline | flat | 01:25, 11.5 | 22 08:15, 24.2 | 1 | 0 |
| M5all C3/X200 | Morning rally | against it (since 22 01:25) | 11:05, 41.7 | 22 17:20, 34.4 | 1 | 0 |
| M5all C3/X200 | Afternoon decline | against it (since 22 11:05) | none |  | 0 | 0 |
| H1all C1/X100 | Overnight decline | with it (since 14 12:00) | none | 22 12:00, 51.1 (the carried trade) | 0 | 0 |
| H1all C1/X100 | Morning rally | against it (since 14 12:00) | none |  | 0 | 0 |
| H1all C1/X100 | Afternoon decline | flat | none |  | 0 | 0 |
| M1+M5 C1/X200 | Overnight decline | against it (since 21 23:25) | 00:05, 4.4 | 22 00:55, 35.1 | 3 | 1 |
| M1+M5 C1/X200 | Morning rally | against it (since 22 01:10) | 08:15, 24.2 | 22 17:20, 34.4 | 1 | 0 |
| M1+M5 C1/X200 | Afternoon decline | against it (since 22 08:15) | none |  | 0 | 0 |
| M1+M5 C1/X100 | Overnight decline | against it (since 21 23:25) | 00:05, 4.4 | 22 00:55, 35.1 | 4 | 1 |
| M1+M5 C1/X100 | Morning rally | against it (since 22 06:07) | 08:15, 24.2 | 22 16:05, 27.6 | 1 | 0 |
| M1+M5 C1/X100 | Afternoon decline | against it (since 22 08:15) | none |  | 1 | 1 |
| M1+H1 C3/X100 | Overnight decline | with it (since 14 12:02) | none | 22 12:00, 51.1 (the carried trade) | 0 | 0 |
| M1+H1 C3/X100 | Morning rally | against it (since 14 12:02) | none |  | 1 | 1 |
| M1+H1 C3/X100 | Afternoon decline | with it (since 22 12:40) | 14:00, 17.1 | 22 15:00, 22.3 | 4 | 0 |
| M1+H1 C1/X200 | Overnight decline | with it (since 14 12:02) | none | 22 19:41, 49.3 (the carried trade) | 0 | 0 |
| M1+H1 C1/X200 | Morning rally | against it (since 14 12:02) | none |  | 0 | 0 |
| M1+H1 C1/X200 | Afternoon decline | with it (since 14 12:02) | none | 22 19:41, 13.3 (the carried trade) | 0 | 0 |

**What it shows:**
- **M1+M5 C1/X200 is the clearest case of the trade-off.**
  - It enters the overnight decline 4.4 pips in, but the M5 200 EMA exit ends that trade at 00:55, 35 pips from the low.
  - It buys the morning rally at 08:15, 24 pips in, and holds through every pullback to the high.
  - It is still holding at 17:20, after the whole afternoon decline: the M5 200 EMA is only crossed after that decline is over.
- **The H1 families never react inside the day.** Their 14 December sell covered the overnight decline, then gave back 51 pips of the morning rally before the H1 100 EMA exit (or never exited, with X200).

## 4. 2024: unseen days

292 days of archived broker ticks, clock-corrected only by the frozen manifest 3e51faf. Results are marked to market daily.

| Config | Days traded | Trades/day | Net pips (marked daily) | Net/day | Losing days | Max drawdown (daily) | Best day | Entry delay (median of segment medians) | Legs entered | Premature exits | Unnecessary trades |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1all C1/X100 | 278 | 31.5 | -11611.1 | -39.76 | 225 | 11627.5 | +135.2 | 15.1 | 746/829 | 2605 | 4907 |
| M1all C1/X200 | 278 | 32.6 | -11767.2 | -40.30 | 218 | 11767.2 | +137.0 | 15.1 | 725/829 | 2620 | 5476 |
| M1all C2/X100 | 278 | 45.3 | -15637.8 | -53.55 | 236 | 15659.4 | +130.1 | 12.9 | 759/829 | 3578 | 7814 |
| M1all C2/X200 | 278 | 43.9 | -15472.4 | -52.99 | 229 | 15472.4 | +123.8 | 15.0 | 725/829 | 3503 | 7756 |
| M1all C3/X100 | 278 | 25.5 | -9255.7 | -31.70 | 231 | 9255.7 | +84.7 | 20.8 | 669/829 | 2102 | 3707 |
| M1all C3/X200 | 278 | 17.0 | -6566.5 | -22.49 | 206 | 6566.5 | +103.4 | 21.0 | 648/829 | 1242 | 2604 |
| M5all C1/X100 | 277 | 5.8 | -1884.0 | -6.45 | 165 | 2021.2 | +115.9 | 24.1 | 557/829 | 320 | 747 |
| M5all C1/X200 | 278 | 5.9 | -2662.9 | -9.12 | 167 | 2713.2 | +136.9 | 24.6 | 521/829 | 374 | 695 |
| M5all C2/X100 | 278 | 8.4 | -2560.0 | -8.77 | 174 | 2697.2 | +114.6 | 22.1 | 607/829 | 562 | 1156 |
| M5all C2/X200 | 278 | 7.8 | -3152.8 | -10.80 | 167 | 3221.8 | +136.9 | 24.5 | 521/829 | 554 | 957 |
| M5all C3/X100 | 276 | 5.1 | -2321.6 | -7.95 | 185 | 2342.1 | +115.9 | 27.9 | 373/829 | 276 | 772 |
| M5all C3/X200 | 278 | 3.3 | -2278.7 | -7.80 | 176 | 2284.0 | +136.9 | 30.1 | 334/829 | 151 | 459 |
| H1all C1/X100 | 253 | 0.5 | -558.8 | -1.91 | 136 | 1124.6 | +136.9 | 44.6 | 92/829 | 4 | 42 |
| H1all C1/X200 | 267 | 0.5 | -379.3 | -1.30 | 143 | 1053.7 | +136.9 | 42.7 | 86/829 | 9 | 49 |
| H1all C2/X100 | 266 | 0.7 | -835.3 | -2.86 | 146 | 1189.1 | +136.9 | 40.4 | 119/829 | 8 | 69 |
| H1all C2/X200 | 272 | 0.7 | -396.4 | -1.36 | 146 | 1088.3 | +136.9 | 41.5 | 89/829 | 25 | 89 |
| H1all C3/X100 | 218 | 0.4 | -582.3 | -1.99 | 128 | 938.4 | +136.9 | 37.1 | 61/829 | 2 | 46 |
| H1all C3/X200 | 243 | 0.3 | -168.4 | -0.58 | 135 | 806.4 | +136.9 | 37.8 | 46/829 | 1 | 30 |
| M1+M5 C1/X100 | 278 | 8.7 | -3147.1 | -10.78 | 168 | 3183.8 | +111.9 | 21.3 | 580/829 | 499 | 1369 |
| M1+M5 C1/X200 | 278 | 7.1 | -2979.7 | -10.20 | 163 | 2984.6 | +136.9 | 22.2 | 539/829 | 425 | 952 |
| M1+M5 C2/X100 | 278 | 11.8 | -3900.2 | -13.36 | 175 | 3973.1 | +116.8 | 19.0 | 631/829 | 783 | 1843 |
| M1+M5 C2/X200 | 278 | 7.7 | -3097.5 | -10.61 | 166 | 3110.6 | +136.9 | 22.2 | 540/829 | 495 | 1040 |
| M1+M5 C3/X100 | 278 | 22.5 | -7698.1 | -26.36 | 199 | 7709.4 | +111.2 | 16.9 | 406/829 | 1371 | 4567 |
| M1+M5 C3/X200 | 278 | 13.9 | -5305.7 | -18.17 | 188 | 5355.1 | +136.9 | 20.1 | 362/829 | 829 | 2740 |
| M1+H1 C1/X100 | 278 | 0.8 | -230.4 | -0.79 | 141 | 1055.1 | +136.9 | 33.1 | 152/829 | 9 | 63 |
| M1+H1 C1/X200 | 278 | 0.6 | -104.1 | -0.36 | 141 | 980.1 | +136.9 | 34.0 | 119/829 | 10 | 41 |
| M1+H1 C2/X100 | 278 | 1.1 | -559.5 | -1.92 | 139 | 1245.9 | +136.9 | 32.0 | 188/829 | 21 | 100 |
| M1+H1 C2/X200 | 278 | 1.0 | -168.9 | -0.58 | 141 | 1077.2 | +136.9 | 33.1 | 124/829 | 46 | 104 |
| M1+H1 C3/X100 | 278 | 5.2 | -1593.4 | -5.46 | 155 | 1668.4 | +138.9 | 11.5 | 170/829 | 245 | 978 |
| M1+H1 C3/X200 | 278 | 3.5 | -983.3 | -3.37 | 148 | 1232.4 | +138.9 | 11.5 | 119/829 | 165 | 659 |

292 days

**Notes on the table:**
- The best single day is +136.9 in most configurations. It is the same day in each: a position held through one large movement.
- Entry delay, premature exits and unnecessary trades are summed over the day segments.

### The trade-off, family by family (2024 ranges over the six context and exit forms)

| Family | Trades/day | Median entry delay (pips) | Movements entered | Premature exits | Unnecessary trades | Net/day |
|---|---|---|---|---|---|---|
| M1all | 17–45 | 12.9–21.0 | 648–759 of 829 | 1,242–3,578 | 2,604–7,814 | −22.5 to −53.6 |
| M5all | 3.3–8.4 | 22.1–30.1 | 334–607 | 151–562 | 459–1,156 | −6.5 to −10.8 |
| M1+M5 | 7.1–22.5 | 16.9–22.2 | 362–631 | 425–1,371 | 952–4,567 | −10.2 to −26.4 |
| H1all | 0.3–0.7 | 37.1–44.6 | 46–119 | 1–25 | 30–89 | −0.6 to −2.9 |
| M1+H1 | 0.6–5.2 | 11.5–34.0 | 119–188 | 9–245 | 41–978 | −0.4 to −5.5 |

## 5. Your questions

| Question | Answer |
|---|---|
| Does M5 or H1 structure hold positions through ordinary pullbacks? | **Yes.** Premature exits fall from thousands (M1) to hundreds (M5) and to tens (H1). On 22 December the M5 200 EMA held the whole morning rally |
| What does it cost? | Exit delay. The M5 200 EMA exit came 34 pips after the 22 December high, giving back the entire afternoon decline. The H1 exits come days late |
| Does M1 entry keep its 5–21-pip responsiveness under M5/H1 context? | **No.** The higher-timeframe context withholds the early M1 signals until the context agrees, by which time the movement is 17–34 pips old (median, 2024). The early M1 entries were also the source of M1's unnecessary trades, so the responsiveness and the noise are the same signal |
| Net result | No configuration is positive on 2024, so none qualifies for 2025. The near-zero H1 rows are slow multi-day holds with drawdowns of about 1,000 pips, not about 100 pips a day across two or three trades |

## 6. Not covered

- **2025:** not run, because no configuration was positive in 2024, as declared.
- **Mixing M5 context with an H1 exit, or the reverse:** not in the declared grid.
- **Spread-free results:** not computed here. The M1 rows are negative before spread in a7b73a6.

## 7. Reproduce

Folder `mixed_tf_20261222/`:
- `mtf.py`: the mechanism, measures and daily marking;
- `run_live.py`: 15–22 December;
- `run_arch.py <year> <out>`: the archive;
- `score.py`.

Results: `live_results.md`, `moves_22dec.md` and `results_2024.md`. `out_live.json` holds every 15–22 December trade.
