# The owner's 1-minute chart indicators as a directional mechanism: 22 December 2026 and unseen days

Research only. There was no production change and no broker call. Production data was only read. The configurations were declared before any run: `PREREG.md`, sha256 d6737cb4….

## 1. Answer

**On the 1-minute chart, none of the 21 pre-declared mechanisms built from these indicators captures the dominant movements.**
- **22 December:** every configuration loses, from −38.1 to −141.3 pips on 14–84 trades. Dominant movements available: 142 pips.
- **15–21 December:** every configuration loses on at least four of the five days.
- **2024, 292 unseen days of broker ticks:** every configuration loses, from −6,641 to −27,111 pips. That is 17–90 trades a day, and 72–97% of days lose.
- **Before spread:** still negative in every configuration, about −0.25 to −0.58 pips a trade.
- **2025:** under the pre-declared rule only configurations positive in 2024 go forward, and none was. 2025 was therefore not run.

**Why:**
- **Holding.** The 1-minute 100 and 200 EMAs cover only 100–200 minutes of price. Inside each 22 December movement, price closed beyond the 100 EMA against the movement in 6 to 12 separate episodes. So they cannot hold a position through ordinary pullbacks. They fail as a holding basis, and each crossing becomes a loss plus a spread.
- **Entry.** Fast-EMA alignment with MACD and price beyond the 100/200 enters early: 5–21 pips into a movement. But it enters just as readily on the 10–20-pip fluctuations inside movements and ranges. Most entries are of that kind, which is why only 12–24% of trades win.
- **Requiring the 100/200 crossover** delays entry by about 9, 34 and 27 pips on the three movements: 8.6 of 36, 34.4 of 71 and 27.1 of 35. In 2024 it loses least of the four contexts, but only because it trades least.
- **The MACD / Bollinger / RSI exhaustion exit** exits more often, not more accurately. Each configuration loses more with it than with the plain 100 EMA exit.

## 2. Implementation (reusing AutoBot)

**Candles and indicators:**
- 1-minute **bid** candles (the chart side) were built from the broker ticks, with offer candles alongside.
- The indicators are AutoBot's own formulas (`prices/indicators.py`). The numpy copy used for speed was checked against AutoBot's functions on the 21–22 December candles (`parity.py`): every EMA, the MACD histogram, RSI 3 and the upper band agree within 2e-10 over 2,379–2,575 values each.
- Daily pivot: (H+L+C)/3 of the previous UTC day. For 22 December it is 12776.3, the same as production's.

**Execution:**
- Decisions only at a finished 1-minute close.
- Fill at the first broker tick after it: buy at the offer, sell at the bid.
- No stop distance, target or trading hours were given, so none were added.

**The 21 configurations:**

**Entry, long (mirror for short):**
- **FAST:** EMA7 > EMA13 > EMA21 and close > EMA7.
- **MOM:** MACD (35, 45, 30) histogram > 0.
- **Context:**
  - C0: none;
  - C1: price above the 100 and 200 EMAs;
  - C2: the 100 EMA rising;
  - C3: 100 EMA > 200 EMA, the crossover state.

The opposite entry signal never closes a position, so fast EMAs crossing against a trade do not exit it.

**Exits:**
- **X100:** close beyond the 100 EMA.
- **X200:** close beyond the 200 EMA.
- **XS:** close beyond a turning 100 EMA.
- **XE:** exhaustion, then deterioration, with X100 as a backstop. It is armed once RSI3 > 70 and the close is outside the upper band. It then exits on EMA7 < EMA13 with the MACD histogram falling.

**Indicator-by-indicator tests** (each changes C1/X100 by one condition):
- A1: without FAST;
- A2: without MOM;
- A3: price must be beyond the daily pivot;
- A4: no entry with RSI3 already beyond 70/30;
- A5: no entry with the close already outside the band.

## 3. 22 December

**Results by configuration** (`live_results.md`; net pips, trades in brackets):

| Config | 22 Dec trades | 22 Dec net | 15 Dec | 16 Dec | 17 Dec | 18 Dec | 21 Dec |
|---|---|---|---|---|---|---|---|
| C0/X100 | 46 | -91.6 | -139.5 (64) | +15.8 (30) | -76.1 (52) | -91.1 (54) | -203.2 (63) |
| C0/X200 | 36 | -65.1 | -132.6 (53) | -66.9 (47) | -106.7 (42) | -142.4 (54) | -204.6 (55) |
| C0/XS | 46 | -91.6 | -139.5 (64) | +15.8 (30) | -76.1 (52) | -91.1 (54) | -203.2 (63) |
| C0/XE | 84 | -141.3 | -231.3 (97) | -135.4 (99) | -134.7 (91) | -148.0 (99) | -260.3 (99) |
| C1/X100 | 27 | -54.4 | -118.0 (48) | +8.6 (21) | -48.2 (30) | -59.5 (31) | -158.9 (40) |
| C1/X200 | 25 | -43.4 | -129.7 (47) | -24.1 (24) | -90.6 (32) | -125.7 (41) | -148.5 (42) |
| C1/XS | 27 | -54.4 | -118.0 (48) | +8.6 (21) | -48.2 (30) | -59.5 (31) | -158.9 (40) |
| C1/XE | 31 | -50.4 | -127.1 (56) | -32.4 (33) | -57.5 (35) | -57.4 (39) | -171.9 (50) |
| C2/X100 | 41 | -81.8 | -123.3 (55) | +16.0 (24) | -61.2 (44) | -75.8 (45) | -176.1 (48) |
| C2/X200 | 36 | -65.1 | -131.1 (52) | -39.7 (37) | -106.7 (42) | -128.0 (47) | -194.2 (50) |
| C2/XS | 41 | -81.8 | -123.3 (55) | +16.0 (24) | -61.2 (44) | -75.8 (45) | -176.1 (48) |
| C2/XE | 46 | -72.0 | -130.1 (63) | -33.7 (39) | -77.2 (52) | -91.4 (56) | -189.7 (62) |
| C3/X100 | 18 | -61.8 | -89.9 (36) | +9.5 (24) | -31.7 (19) | -71.6 (25) | -121.4 (33) |
| C3/X200 | 14 | -50.2 | -79.5 (23) | -6.5 (20) | -51.9 (14) | -87.6 (20) | -116.9 (26) |
| C3/XS | 18 | -61.8 | -89.9 (36) | +9.5 (24) | -31.7 (19) | -71.6 (25) | -121.4 (33) |
| C3/XE | 21 | -57.3 | -92.7 (40) | -10.6 (34) | -26.8 (22) | -54.0 (27) | -128.2 (40) |
| A1 no FAST | 27 | -52.5 | -121.9 (54) | +12.4 (23) | -59.0 (35) | -75.0 (35) | -156.2 (43) |
| A2 no MOM | 30 | -52.4 | -149.6 (59) | +7.3 (23) | -68.5 (36) | -82.4 (36) | -139.8 (42) |
| A3 +pivot | 17 | -43.9 | -73.1 (25) | +31.9 (15) | -69.3 (17) | -57.8 (16) | -141.0 (31) |
| A4 +RSI not stretched | 21 | -38.1 | -106.9 (43) | +7.0 (17) | -38.0 (25) | -25.6 (24) | -103.4 (32) |
| A5 +inside band | 25 | -52.6 | -113.8 (48) | +7.7 (20) | -46.8 (30) | -47.1 (29) | -148.6 (39) |

XS gives exactly the same trades as X100. Whenever price closes beyond the 1-minute 100 EMA, that EMA is already turning the same way.

### The three movements: entry and exit delays (`delays_22dec.md`)

| Movement | Pips | 100/200 cross in its direction (time, pips after origin) | Config | First entry in its direction (time, pips after origin) | That trade's exit (pips back from the extreme) | Net captured in the movement |
|---|---|---|---|---|---|---|
| Overnight decline | 35.7 | 00:34, 8.6 | C1/X100 | 00:04, 4.9 | 31.3 (00:44) | -2.1 on 9 trades |
| Overnight decline | 35.7 | 00:34, 8.6 | C3/X100 | 00:34, 9.4 | 31.3 (00:44) | -8.5 on 7 trades |
| Overnight decline | 35.7 | 00:34, 8.6 | C3/X200 | 00:34, 9.4 | 31.2 (00:45) | -15.2 on 7 trades |
| Overnight decline | 35.7 | 00:34, 8.6 | A4 +RSI not stretched | 00:16, 5.7 | 31.3 (00:44) | +2.8 on 7 trades |
| Morning rally | 71.4 | 08:21, 34.4 | C1/X100 | 07:59, 12.8 | 44.2 (09:38) | -13.1 on 7 trades |
| Morning rally | 71.4 | 08:21, 34.4 | C3/X100 | 08:21, 35.2 | 44.2 (09:38) | -23.2 on 5 trades |
| Morning rally | 71.4 | 08:21, 34.4 | C3/X200 | 08:21, 35.2 | 29.5 (12:59) | -1.0 on 2 trades |
| Morning rally | 71.4 | 08:21, 34.4 | A4 +RSI not stretched | 08:04, 18.3 | 44.2 (09:38) | -17.1 on 6 trades |
| Afternoon decline | 35.4 | 16:17, 27.1 | C1/X100 | 14:29, 21.1 | 19.3 (14:31) | -37.5 on 9 trades |
| Afternoon decline | 35.4 | 16:17, 27.1 | C3/X100 | 16:17, 27.8 | 11.2 (16:55) | -24.8 on 5 trades |
| Afternoon decline | 35.4 | 16:17, 27.1 | C3/X200 | 16:17, 27.8 | 13.8 (16:56) | -28.1 on 4 trades |
| Afternoon decline | 35.4 | 16:17, 27.1 | A4 +RSI not stretched | 15:34, 20.0 | 20.1 (15:36) | -17.9 on 6 trades |
| Movement | Closes beyond the 100 EMA against it | Closes beyond the 200 EMA against it | Separate episodes beyond the 100 EMA |
|---|---|---|---|
| Overnight decline | 116 of 375 | 103 of 375 | 6 |
| Morning rally | 79 of 362 | 45 of 362 | 9 |
| Afternoon decline | 66 of 201 | 100 of 201 | 12 |

How the first two columns of the last table were counted: closes from 30 minutes after each movement's origin to its extreme.

**What this shows:**
- **Entries come early.** C1 is in the morning rally 12.8 pips after its origin, and in the overnight decline after 4.9.
- **The first ordinary pullback through the 1-minute 100 EMA ends each trade.**
  - The rally buy exited at 09:38, still 44 pips below the high.
  - Re-entries came at higher prices, and each was stopped out by the next pullback.
  - C1/X100 netted −13.1 in the rally and −37.5 in the afternoon decline.
- **C3/X200 (the crossover state, held on the 200 EMA) held the rally longest.** It bought at 08:21 and sold at 12:59, but it entered 35 pips late and exited 30 pips from the high: +6.7 on a 71-pip movement.

Every 22 December trade for C1/X100, C3/X200 and A4 is listed with its MAE in `trades_22dec.md`. All the trades for every configuration are in `out_live.json`.

## 4. Unseen days: 2024 (292 days, broker ticks, frozen manifest 3e51faf, same day set as 5578b2a)

| Config | Trades | Trades/day | Net pips | Net/day | Losing days | Max drawdown | Winning trades | Net ÷ sustained leg pips |
|---|---|---|---|---|---|---|---|---|
| C0/X100 | 15504 | 53.1 | -18167.4 | -62.22 | 252 (86%) | 18234.3 | 13% | -45.5% |
| C0/X200 | 12009 | 41.1 | -14762.5 | -50.56 | 239 (82%) | 14896.2 | 12% | -36.9% |
| C0/XS | 15504 | 53.1 | -18167.4 | -62.22 | 252 (86%) | 18234.3 | 13% | -45.5% |
| C0/XE | 26194 | 89.7 | -27110.7 | -92.84 | 283 (97%) | 27116.5 | 18% | -67.8% |
| C1/X100 | 9356 | 32.0 | -11987.1 | -41.05 | 231 (79%) | 12082.5 | 17% | -30.0% |
| C1/X200 | 9116 | 31.2 | -11588.5 | -39.69 | 226 (77%) | 11721.3 | 13% | -29.0% |
| C1/XS | 9356 | 32.0 | -11987.1 | -41.05 | 231 (79%) | 12082.5 | 17% | -30.0% |
| C1/XE | 11605 | 39.7 | -13703.6 | -46.93 | 253 (87%) | 13756.0 | 24% | -34.3% |
| C2/X100 | 12834 | 44.0 | -15479.8 | -53.01 | 247 (85%) | 15546.7 | 14% | -38.7% |
| C2/X200 | 11190 | 38.3 | -13822.0 | -47.34 | 237 (81%) | 13954.8 | 12% | -34.6% |
| C2/XS | 12834 | 44.0 | -15479.8 | -53.01 | 247 (85%) | 15546.7 | 14% | -38.7% |
| C2/XE | 15614 | 53.5 | -17629.1 | -60.37 | 259 (89%) | 17656.4 | 20% | -44.1% |
| C3/X100 | 7038 | 24.1 | -8945.7 | -30.64 | 236 (81%) | 9012.7 | 16% | -22.4% |
| C3/X200 | 4870 | 16.7 | -6641.0 | -22.74 | 209 (72%) | 6746.8 | 16% | -16.6% |
| C3/XS | 7038 | 24.1 | -8945.7 | -30.64 | 236 (81%) | 9012.7 | 16% | -22.4% |
| C3/XE | 8497 | 29.1 | -9752.8 | -33.40 | 252 (86%) | 9775.7 | 23% | -24.4% |
| A1 no FAST | 10211 | 35.0 | -12972.8 | -44.43 | 235 (80%) | 13070.6 | 16% | -32.5% |
| A2 no MOM | 10654 | 36.5 | -13631.5 | -46.68 | 231 (79%) | 13731.8 | 16% | -34.1% |
| A3 +pivot | 5642 | 19.3 | -7488.2 | -25.64 | 212 (73%) | 7561.1 | 17% | -18.7% |
| A4 +RSI not stretched | 7724 | 26.5 | -9305.3 | -31.87 | 229 (78%) | 9384.3 | 18% | -23.3% |
| A5 +inside band | 8963 | 30.7 | -11063.0 | -37.89 | 230 (79%) | 11159.1 | 17% | -27.7% |

292 days

**Before spread** (approximate: the day's median spread for each trade; `gross_2024.md`):
- every configuration is negative, from −2,806 to −6,521 pips;
- per trade, that is −0.25 to −0.58.

### What each indicator contributes (2024, against C1/X100 at −11,987)

| Change | Net | Difference |
|---|---|---|
| Without FAST (A1) | −12,973 | −986 (worse) |
| Without MOM (A2) | −13,632 | −1,644 (worse) |
| + daily pivot side (A3) | −7,488 | +4,499 |
| + RSI3 not already beyond 70/30 (A4) | −9,305 | +2,682 |
| + close not already outside the band (A5) | −11,063 | +924 |
| Context C3, the 100/200 crossover state, instead of C1 | −8,946 | +3,041 |
| Exit X200 instead of X100 | −11,589 | +398 |
| Exhaustion exit XE instead of X100 | −13,704 | −1,717 (worse) |

Each condition that "helps" does so by removing trades, not by making them profitable. No combination of them turns positive: the best row, C3/X200, is still −22.7 pips a day. The fast alignment and MACD conditions are not obstacles, since removing either makes the result worse.

## 5. Your questions, answered

| Question | Answer |
|---|---|
| Can fast-EMA alignment, price action and momentum identify emerging movements? | They identify them early: 5–21 pips in on 22 December. But they fire equally on fluctuations, and 76–88% of 2024 trades lost |
| How much does requiring the 100/200 crossover sacrifice? | On 22 December, 8.6, 34.4 and 27.1 pips of the three movements (36, 71, 35). Across 2024 it reduces losses only by reducing trades |
| Are the 100/200 EMAs a reliable basis for holding through pullbacks? | **Not on the 1-minute chart.** Price closed beyond the 100 EMA against the movement in 6–12 separate episodes inside each 22 December movement |
| Do MACD and the Bollinger Bands separate pullbacks from exhaustion? | No. The exhaustion exit is worse than the plain 100 EMA exit in every context. This agrees with the 4 December and 22 December pullback-versus-reversal results |
| Do momentum deterioration, rejection, fast-EMA change and slower-EMA deterioration give timely exits and opposite entries? | The exits are timely, but they come too often. The opposite entries that follow are mostly into the next fluctuation |

## 6. Not covered

- **2025 validation:** not run, because no configuration was promising on 2024, as declared in advance.
- **Higher-timeframe versions of the same EMAs**, such as the 100/200 on 5-minute or hourly candles: not tested, because the brief specified the 1-minute chart.
- **Order latency beyond the next tick:** not modelled.

## 7. Reproduce

Folder `chart_indicators_20261222/`:
- `bars.py` and `ind.py`, with `parity.py` checking them against AutoBot;
- `mech.py`, the 21 configurations;
- `run_live.py`, the broker-tick days, from the frozen copies of 5578b2a;
- `delays.py`;
- `run_arch.py <year> <out>`, the archive;
- `score.py`.

All outputs are included. The trade list for every configuration over 2024 is `out_2024.json` (38 MB, not published; `results_2024.md` and `gross_2024.md` hold its totals).
