# AutoBot trading on Friday 18 December 2026 (00:00–16:52 UTC): what happened and why

**Scope:** read-only, as the owner asked.
- No historical replay, no optimisation, no code or configuration change, no deployment.
- The build queue (commit units for broker close, cadence and admission corrections) was not touched.
- Production was only read. One read-only broker records check was run inside the price service, in three time windows, the same way as the 11:56 check.

**Builds on** this morning's two reports, both to about 11:56:
- `trade_review_20261218.md` (2a0b669);
- `trade_authorisation_investigation_20261218.md` (5fd07da).

Their findings for trades 1–11 were checked against the broker and are reused here. Trades 12–19 and the whole-day analysis are new.

**Sources:**
- the broker's activity, transaction and position records (16:49–16:50 UTC);
- the bot's trade, decision, trade-manager, STP zone-entry, analyser and Market Context records;
- stored 5-minute and hourly candles and ticks;
- the news calendar;
- `.env` and the running process;
- the production code at `efc7754`.

Working files: `~/research/day_investigation_20261218/` (`pnl.py`, `timing.py`, `chart.py`, `broker/`).

![Annotated chart](day_investigation_20261218_chart.svg)

*Chart: 5-minute bid candles, every entry (▲ buy, ▼ sell) and exit (○), the analyser's state strip, key levels and the 07:00 release. Open positions are marked at 16:52.*

---

## Executive summary

**Result:** realised **−£1,358.50** on 17 closing deals. Four positions are open, worth **+£357.50** at 16:52:15 (bid 12783.4, offer 12784.9).
- Net so far: **−£1,001.00** (−100.1 pips at £10 a pip).
- The broker and the bot's records agree to the penny on every deal.

**What kind of day it was:** a 54-pip range day, 12763.9 to 12817.7. It had no sustained trend:
- a rally into Major resistance;
- a news drop of 37 pips;
- six hours of two-way trading between 12773 and 12809;
- a 45-pip afternoon decline;
- a 22-pip rebound.

**The principal causes, in order of money:**

1. **Entries made after the move had finished, at the day's extremes (−£919 from 7 of the 12 losing trades).**
   - Seven of the twelve closed losers entered after price had already travelled 14.6–37.2 pips their way in the previous hour. Momentum's open sell (#16) did too.
   - Five of the seven losing sells were opened in the **bottom 4–20 %** of the day's range so far. All three losing morning buys were opened in the **top 91–96 %**.
   - The three biggest winners did the opposite. Each was entered within 6 pips of a turn, at a structural zone on the far side of the range: #14, #15 and #19.
   - This comes from strategy design (Momentum's 30-pip trigger, slow grind's trend proof, level reversal's untimed trigger, the breakout into a Major zone). It is not a code defect.
2. **One market move traded five times over (−£587 net from five sells, 07:40–08:35).**
   - Momentum, level reversal, range trade, slow grind and LSR each sold the remains of the 07:15–07:40 news drop. They acted independently, through different gates.
   - Exposure reached −£55 a pip net short at the range low.
   - No rule limits same-direction exposure across strategies. The only limits are one trade per strategy and seven in total.
3. **The layers that read the market disagreed, and each strategy obeys a different one.**
   - The 5-minute analyser said **trend down** from 08:00 to 10:50, through a 20-pip range.
   - The regime layer said **RANGING**, then **TREND up** from 09:55.
   - STP published a **BUY and a SELL on the identical zone** at 01:00, 10:00 and 15:00.
   - Each strategy follows a different one of these:
     - slow grind and breakout follow the analyser and are exempt from the regime (P-TREND-IND);
     - range trade and level reversal follow both;
     - LSR and Momentum follow neither;
     - STP follows only itself and is exempt from the opposite-position rule.
   - So the bot held BUY and SELL at the same time with no single rationale:
     - 07:05;
     - 09:01–10:14;
     - 10:43–14:31;
     - 14:38;
     - 15:36, when slow grind SOLD and STP BOUGHT 7 seconds apart at the same price.
4. **Exits that fit neither a trend nor a range (−£422 from #5, #9 and #12).**
   - Momentum (#5) and LSR (#9) are breakout-style tick strategies with 30- and 18-pip exits and no time limit. They held morning range sells for 4.6–5.5 hours, until the midday rally stopped them.
   - STP #12 reached +16.9, then gave it all back plus its stop. Its plan had no step before the primary destination: the half close and break-even were both at 12810.5, and the high was 12809.2.
   - The 10:00 hourly structure exit closed two sells at the top of a 20-pip spike. That spike also flipped the regime to TREND up.
5. **No implementation defect caused a loss.**
   - Every fill was within 0.6 pips of its trigger, and every stop was a genuine price touch.
   - Three record and operational points need the owner (section 6.1). One of them: the **14:38 STP BUY (−£85) was closed on the broker's MOBILE channel, not by the bot**, but the bot's record says `closed_by: bot`.

**Approved changes awaiting deployment would have refused four of today's losers (−£527).** These are A (breakout and slow grind), B (level reversal at the barrier) and C (level reversal chase limit). That is the losses of those trades, not a replay result.

**Not addressed by anything approved:** −£1,068 of losing trades (8 trades), plus Momentum's open −£58:
- late Momentum and slow grind entries in other regimes;
- the duplicated same-direction exposure;
- STP trading both sides of one zone;
- the exits.

---

## 1. Facts

### 1.1 Code and switches in force

| Period | Process | Code | Switches |
|---|---|---|---|
| 00:00–06:15:51 | PID 60745 (started 17 Dec 14:20:15) | `411f1b7` (STP projection) | `.env` as read at 17 Dec 14:20:15: the 17 Dec projection set, **without** the two EMA Pullback switches |
| 06:15:51 to now | PID 88452 (owner restart) | `efc7754` (EMA21 cancel + intrabar on 411f1b7) | the present `.env` (last written 17 Dec 21:48:30). It differs from the backup `~/backups-env-pre-ema-pullback-intrabar-20261217.env` only by `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS=on` and `EMA_PULLBACK_INTRABAR=on` |

**Trades by period:**
- Trades **1–3** (06:10–06:12) were taken by the **old process on `411f1b7`**. The restart took them over at 06:20:12.
- Trades **4–19** were taken on **`efc7754`**.
- The EMA switches cannot have affected trades 1–3: EMA Pullback raised no idea after 05:35.

**Switches that decided today's trades:**
- on: `REGIME_ADMISSION`, `TREND_STRATEGIES_INDEPENDENT` (breakout and slow grind exempt from the regime), `OPPOSITE_POSITION_RULE=all` (STP exempt both ways), `ANALYSER_SLOW_TREND`, `STP_STRUCTURAL_ZONE_ENTRY`, `STP_BIDIRECTIONAL`, `STRATEGY_LSR`, `STRATEGY_MOMENTUM`, `MOMENTUM_NEWS_NO_OPENS`;
- off: `STP_AUTHORISES_ENTRIES` (C2).

**Limits:** one trade per strategy and at most seven open. There is **no daily loss limit and no same-direction limit**.

**Governance note:**
- The functional matrix's production snapshot (section 2) still names `a81e9ce` and PID 17812. Production is `efc7754` with PID 88452.
- This report does not change the matrix, because it is read-only. The snapshot needs reconciling at the next matrix update.

### 1.2 Every trade, reconciled with the broker

All 19 positions carry the bot's own deal references. For every closed deal, broker profit and the bot's record agree exactly. Broker deal IDs are left out (DX-15).

| # | Opened | Strategy | Dir | Broker open | Closes (time size@level, by) | Realised £ | Open £ (16:52) | Total £ | Best pips | Code |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 06:10 | breakout | BUY | 12809.6 | 07:23 10@12797.6 (stop) | −120.00 | – | −120.00 | 8.1 | 411f1b7 |
| 2 | 06:10 | level reversal | BUY | 12809.5 | 07:25 10@12799.6 (bot: structure rejection) | −99.00 | – | −99.00 | 8.2 | 411f1b7 |
| 3 | 06:12 | STP structural (197) | SELL | 12810.7 | 07:22 5@12802 (bot, half); 13:46 5@12810.7 (stop at break-even) | +43.50 | – | +43.50 | 35.7 | 411f1b7 |
| 4 | 07:05 | STP structural (198) | BUY | 12814.5 | 07:23 10@12797.7 (stop) | −168.00 | – | −168.00 | 2.9 | efc7754 |
| 5 | 07:40 | Momentum | SELL | 12787.7 | 13:13 10@12804 (bot: 30-pip trail) | −163.00 | – | −163.00 | 12.7 | efc7754 |
| 6 | 08:03 | level reversal | SELL | 12780.2 | 10:00 10@12796 (bot: hourly structure exit) | −158.00 | – | −158.00 | 5.2 | efc7754 |
| 7 | 08:10 | range trade | SELL | 12785.7 | 09:00 10@12779.3 (bot: opposite band) | +64.00 | – | +64.00 | 6.4 | efc7754 |
| 8 | 08:21 | slow grind | SELL | 12782.5 | 10:00 10@12797.5 (stop) | −150.00 | – | −150.00 | 7.5 | efc7754 |
| 9 | 08:35 | LSR | SELL | 12785.8 | 13:13 10@12803.8 (stop)¹ | −180.00 | – | −180.00 | 10.8 | efc7754 |
| 10 | 09:01 | STP structural (201 #t1) | BUY | 12778.8 | 10:14 10@12778.8 (stop at break-even) | 0.00 | – | 0.00 | 17.7 | efc7754 |
| 11 | 09:40 | range trade | SELL | 12787.2 | 10:00 10@12796.1 (bot: hourly structure exit) | −89.00 | – | −89.00 | 2.2 | efc7754 |
| 12 | 10:43 | STP structural (203) | BUY | 12792.3 | 14:31 10@12784.4 (stop) | −79.00 | – | −79.00 | 16.9 | efc7754 |
| 13 | 12:01 | level reversal | SELL | 12792.5 | 13:43 10@12807.9 (stop) | −154.00 | – | −154.00 | 1.7 | efc7754 |
| 14 | 13:29 | LSR | SELL | 12800.4 | open; broker stop 12790.4 (+10 locked) | – | +155.00 | +155.00 | 35.1 | efc7754 |
| 15 | 13:48 | STP structural (202) | SELL | 12803.2 | 14:38 5@12777.4 (bot, half); 5 open, stop at break-even | +129.00 | +91.50 | +220.50 | 37.9 | efc7754 |
| 16 | 14:35 | Momentum | SELL | 12779.1 | open; broker stop 12796.6 | – | −58.00 | −58.00 | 13.8 | efc7754 |
| 17 | 14:38 | STP structural (201 #t2) | BUY | 12778.9 | 14:39:34 10@12770.4 (**broker channel MOBILE**) | −85.00 | – | −85.00 | −0.2 | efc7754 |
| 18 | 15:36 | slow grind | SELL | 12766.0 | 15:51 10@12781 (stop) | −150.00 | – | −150.00 | 0.7 | efc7754 |
| 19 | 15:36 | STP structural (205) | BUY | 12766.5 | open; broker stop 12757.2 | – | +169.00 | +169.00 | 19.7 | efc7754 |
| | | | | | **Total** | **−1,358.50** | **+357.50** | **−1,001.00** | | |

¹ **Trade 9:** the broker's stop filled at 13:13:41. In the same second, LSR's own tick exit sent a close, which the broker refused because the position was already gone. The bot recorded the broker's level correctly. This is benign, not a defect.

**Costs:**
- **Spread:** 1.5 pips at every entry except #19 (0.9). That is about **£279 of spread** in the 19 positions, already inside the prices above.
- **Overnight financing:** none yet. Nothing was held through 22:00 into today. The four open positions will be charged if held past tonight's cut-off.
- **Commission:** none on this account type.
- **Account:** the broker's open profit read +£378.50 at 16:50. The difference from +£357.50 is the price move between the two readings.

**Partial closes:**
- #3: half at +8.7, rest at break-even;
- #15: half at +25.8, rest open at break-even.

### 1.3 Breakdowns

**By strategy** (realised + open at 16:52):

| Strategy | Trades | Won / lost | Realised £ | Open £ | Total £ | Pips |
|---|---|---|---|---|---|---|
| Level reversal | 3 | 0 / 3 | −411.00 | – | −411.00 | −41.1 |
| Slow grind | 2 | 0 / 2 | −300.00 | – | −300.00 | −30.0 |
| Momentum | 2 | 0 / 2 | −163.00 | −58.00 | −221.00 | −22.1 |
| Breakout | 1 | 0 / 1 | −120.00 | – | −120.00 | −12.0 |
| Range trade | 2 | 1 / 1 | −25.00 | – | −25.00 | −2.5 |
| LSR | 2 | 1 / 1 | −180.00 | +155.00 | −25.00 | −2.5 |
| STP structural | 7 | 3 / 3 (1 flat) | −159.50 | +260.50 | **+101.00** | +10.1 |
| EMA Pullback | 0 | – | – | – | – | – |

**By direction:**
- SELL: 12 trades, −£619.00.
- BUY: 7 trades, −£382.00.

**By entry hour (UTC):**

| Hour | Trades | Total £ |
|---|---|---|
| 06 | 3 | −175.50 |
| 07 | 2 | −331.00 |
| 08 | 4 | −424.00 |
| 09 | 2 | −89.00 |
| 10 | 1 | −79.00 |
| 12 | 1 | −154.00 |
| 13 | 2 | +375.50 |
| 14 | 2 | −143.00 |
| 15 | 2 | +19.00 |

**Before and after 13:00:**
- 06:00–12:59: 13 trades, **−£1,252.50**, every one closed.
- 13:00 on: 6 trades, **+£251.50**.

**Where the realised losses came from:**

| Window | Realised £ | What closed |
|---|---|---|
| 07:22–07:25 | −387 net (−343.50 cumulative) | three longs at the Major zone after UK retail sales |
| 10:00 | −397 | three sells on the 09:50–10:00 spike |
| 13:13–13:43 | −497 | two morning sells and the 12:01 sell, on the midday rally |
| 14:31–15:51 | −314 | STP #12, the MOBILE close #17, slow grind #18 |
| Rest of the day | +185 | the winners |

---

## 2. Today's market, and what AutoBot thought it was

### 2.1 What price did (bid)

| Phase | Time (UTC) | Price | What happened |
|---|---|---|---|
| Asia | 00:00–05:30 | 12782–12803 | Quiet range under weekly S2 / Major 12792.2–12800.6 |
| A | 05:30–06:45 | 12790 → 12817.7 | Rally out of the range into **Major 12810.5–12817.7** (historical daily swing high). The day's high, 06:45 |
| News | 07:00 | – | **UK retail sales**, high impact in the calendar (MoM +0.3 vs −0.2 expected). The bot's own news table rates it *medium*, so there was no no-new-trades window |
| B | 07:15–07:40 | 12817 → 12780.3 | **−37 pips** after the release, from the Major zone |
| C | 07:45–13:40 | 12773.5–12809.2 | Two-way range. Range top 12792–12803 (weekly S2) was tested four times to 09:50. A spike to 12796.5 at 10:00, a dip to 12777.3 at 10:20, a climb to 12801.9 at 11:40, then a whipsaw 12789–12809 from 12:50 to 13:40 (test 2 of the Major zone at 13:40, 12809.2) |
| D | 13:40–15:45 | 12809 → 12763.9 | **−45 pips**, the day's largest move, on no high- or medium-impact release (US current account 13:30 is medium). The New York session low 12763.9 at 15:45 sits on the **daily pivot 12767.6** |
| E | 15:45–16:52 | 12763.9 → 12786 | **+22-pip** rebound from the pivot |

**Data gap:** the 5-minute candle 06:15–06:20 is missing from the store, because of the owner's restart at 06:15:51. It is recorded in `gaps.csv`. No decision used it.

### 2.2 What AutoBot understood

| Time | 5-minute analyser | Regime layer (hourly) | STP | Reality |
|---|---|---|---|---|
| 00:00–05:40 | consolidation / ranging, short emerging-down spells | RANGING 12711.6–12800.6 | SELL 193/195 and BUY 196 on the **same** zone 12792.2–12800.6 | range, correct |
| 05:40–06:30 | emerging up, then **trend up** 06:20–06:30 | TREND up 05:50 → **AT BARRIER** 06:05 | SELL 197 at 12810.5–12817.2 (06:00) | rally arriving at Major resistance. The regime saw the barrier; the analyser and breakout did not |
| 06:30–07:35 | consolidation | AT BARRIER → REVERSAL RISK 07:20 | 07:05: SELL 197's zone amended down to 12804.9–12815.4, **BUY 198 published on the same zone** | top before the news drop. The analyser saw the drop at 07:35, 20 minutes late |
| 07:35–10:50 | emerging down 07:35, **trend down (slow grind) 08:00–10:50** | RANGING 07:55; **TREND up 09:55** (hourly higher highs) | SELL 199 at 12792–12803 (08:00), BUY 201 at 12767.6–12778.7 (09:00), **SELL 202 + BUY 203, same zone 12792.0–12803.2** (10:00) | **range 12773–12799.** The analyser called a down trend for 2 h 50 min in a range. The regime flipped to TREND up on the 10:00 spike, which fully retraced by 10:20 |
| 10:50–13:40 | consolidation; emerging down 11:55; **four flips** emerging up/down 13:10–14:00 | TREND up until AT BARRIER 13:40, REVERSAL RISK 13:45 | (202/203 alive) | two-way range. The analyser was flip-flopping |
| 14:00–15:50 | emerging down 14:00, **trend down 14:30** (slow grind, strong push 14:40) | REVERSAL RISK, then **6 flips** 15:15–16:30 between TREND up / REVERSAL RISK / CORRECTION around swing low 12773.5 | 201 #t2 BUY traded 14:38; SELL 204 + **BUY 205, same zone 12765.1–12776.2** (15:00) | real down move. The analyser saw it after 25 of 45 pips. The regime never called it a down trend: its hourly up-structure rests on the swing low 12711.6 |
| 15:50 on | possible reversal up 15:50, emerging up 16:00 | flipping | SELL 206 at 12792–12803 (16:00) | rebound. The analyser was correct within 5 minutes of the low |

**The main misreadings:**
1. **Trend down 08:00–10:50 in a range.** One news leg proved the trend. ST-2 kept it alive after the consolidation reading passed (5fd07da §2).
2. **The regime called TREND up from 09:55 to 13:40 on a spike.** It then never called the afternoon's 45-pip fall a down trend.
3. **STP issued opposite plans on identical zones** three times. That is the approved OD-33 alternatives design, but it means STP gives no direction.
4. **The analyser and the regime disagreed in direction** from 09:55 to 10:50 (trend down against TREND up). There is no reconciliation between them.

---

## 3. Every trade

Abbreviations:
- **TSI**: `TREND_STRATEGIES_INDEPENDENT`.
- **Opp**: the opposite-position rule.
- **Room**: the regime journey's remaining distance to its destination.
- **Pos**: entry position within the day's range so far (0 % = low, 100 % = high).
- **Prior**: pips already travelled in the trade's direction in the 60 minutes before entry.

Gates are shown for the 5-minute strategies: analyser state, then regime admission (unless TSI), then safety rules. LSR and Momentum pass only the safety rules: their records say "analyser not applied (tick strategy)". STP passes its zone entry and the safety rules, exempt from Opp.

| # | Why taken (its record) | Direction justified at entry? | Timing / location | Authorised by | Levels and conditions considered? | Management | Followed approved design? |
|---|---|---|---|---|---|---|---|
| 1 BO BUY −120 | close 12807.0 above the consolidation band | **No.** 2.4 pips under Major 12810.5, regime AT BARRIER, STP SELL 197 live there | **Late.** Prior 17.7, Pos 96 % | breakout rules; TSI exempted the regime refusal; safety | No. Breakout ignores barriers when TSI is on | Normal; stopped in the news drop | Yes. **Pending A refuses it** |
| 2 LR BUY −99 | bounce off round 12800 / previous-day high | **No.** Its own premise said the destination had already been reached | Late. Prior 17.6, Pos 95 % | LR rules; regime A-3 passes with-journey rejections; safety | Recorded (premise) but never used for admission | Structure exit saved 4.9 pips | Yes. **Pending B refuses it** |
| 3 STP SELL 197 +43.50 | zone entry at Major 12810.5–12817.2 | **Yes.** At the day's resistance | Good. Pos 100 % | STP zone entry | Yes | Half +8.7; rest stopped at break-even 13:46 after five hours | Yes |
| 4 STP BUY 198 −168 | zone 12804.9–12815.4 published 07:05:04, entered at once at 12814.5 | **No.** Same zone as its own open SELL 197, 5 minutes after the release, at the Major top | Poor. 0.9 pips under the zone top, so a 16.8-pip stop. Pos 91 % | STP (bidirectional, OD-33); Opp exempt | STP only | Stopped 07:23 | Yes (approved rules). **Not addressed** |
| 5 Mom SELL −163 | bid 30 pips below the 60-minute high | The drop was real, but already over | **Late by design.** Prior 30.0, Pos 20 % | Momentum rules; safety | No. Ignores levels and regime | **Held 5.5 hours.** Best +12.7 never reached its 20-pip tightening; the 30-pip trail gave it all back | Yes. **Not addressed** |
| 6 LR SELL −158 | pierce 12800 at 07:30, trigger hit 08:03 | Weak | **Late.** Entered 23 pips below the level; Prior 37.2, Pos 4 % | LR; regime RANGING band; safety | The band moved when the regime changed (5fd07da §1b) | Closed by the 10:00 hourly structure exit at the spike high | Yes. **Pending C refuses it** |
| 7 Range SELL +64 | first rejection test at the range top | Yes | Fair. Pos 18 % | range rules; regime RANGING (top rejected) | Yes | Opposite band | Yes |
| 8 SG SELL −150 | analyser trend down (slow grind) 08:00, break of the pause low | **No.** A range | Late. Prior 20.7, Pos 10 % | SG; TSI exempted the regime's RANGING refusal | Analyser only | Stopped on the 10:00 spike (best +7.5, under break-even) | Yes. **Pending A refuses it** |
| 9 LSR SELL −180 | 30-minute window 15 pips, 4 back from the high | A range sell, valid locally | Mid-range. Pos 18 % | LSR; safety | No | **Held 4.6 hours.** Best +10.8, protection only at +20; stopped at 13:13 | Yes. **Not addressed** |
| 10 STP BUY 201 #t1 0.00 | zone 12767.6–12778.7 (daily pivot) | Yes. Range low | Good. Pos 12 % | STP | Yes | Break-even at +13.2; best +17.7; stopped at break-even. No step to the 31-pip primary | Yes |
| 11 Range SELL −89 | third rejection test of the range top | Yes | Fair. Pos 31 % | range; regime | Yes | Closed by the 10:00 structure exit at the spike, 3.1 pips before its stop | Yes |
| 12 STP BUY 203 −79 | zone 12792.0–12803.2, entered at the bottom edge | Yes. Regime TREND up; 22 pips of room | Fair. Prior 15.0, Pos 43 % | STP | Yes | **Best +16.9, then −7.9.** Intermediate = primary = 12810.5, so both break-even and half were set 18.2 pips away. High 12809.2 fell 1.3 short. Held 3 h 48 min | Yes (D-5/D-6). **Not addressed** |
| 13 LR SELL −154 | pierce of 12794.2 / round 12800 at 11:40; trigger 12:01 | **Against** regime TREND up with 17 pips of room to its destination | Mid. Prior 9.4, Pos 43 % | LR; regime A-2 band (rejection against the journey); safety | The regime said up, the analyser said emerging down | Stopped at 13:43 when the up journey arrived at 12809 | Yes. **Not addressed** |
| 14 LSR SELL +155 (open) | 15-pip window, 5.8 back from the high 12806.2 | Yes. Top of the range | **Good.** Prior 5.8 | LSR | – | +10 locked at 14:35; best +35.1; the 35-pip trail is still giving back | Yes |
| 15 STP SELL 202 +220.50 | zone 12792.2–12803.2, entered at the top edge 12803.2 | Yes. Regime AT BARRIER, journey arrived | **Good.** Prior 6.0, Pos 67 % | STP | Yes | Break-even 14:10; half +25.8; rest open | Yes. **Best trade of the day** |
| 16 Mom SELL −58 (open) | bid 30 pips below the 60-minute high | The move was real, but 30 pips old | Late by design. Prior 30.1, Pos 24 % | Momentum | No | Open; best +13.8 | Yes |
| 17 STP BUY 201 #t2 −85 | second visit of the 09:00 BUY zone, a 5.5-hour-old plan | **No.** Analyser trend down, strong push at 14:40; regime REVERSAL RISK | Falling knife: bought a 12-pip bounce in a 30-pip fall | STP; Opp exempt (three sells open) | STP only | **Closed 70 s later on the broker's MOBILE channel at 12770.4.** The bot did not close it. Its broker stop 12760.1 was never reached (day low 12763.9) | Entry yes. Close not by the bot |
| 18 SG SELL −150 | pause of 10 candles, break of 12766 | **No.** Its own journey had ARRIVED at the daily pivot (0.0 pips of room); regime REVERSAL RISK up | **Late.** Prior 14.6; Pos 4 % (2.1 pips above the day's low) | SG; TSI exempted the regime | Not by SG | Stopped at the top of the rebound | Yes. **Not addressed by pending A** (A covers RANGING only) |
| 19 STP BUY 205 +169 (open) | zone 12765.1–12776.2 at the daily pivot | Yes | **Good.** Prior 2.6, Pos 5 % | STP; Opp exempt | Yes | Open; break-even only at the intermediate 12789.6 (+23.1) | Yes. **Opened 7 seconds after #18 sold at the same price** |

**Trade quality in summary:**
- **Entry direction:** 7 of 19 trades were not justified by what was known at entry: #1, #2, #4, #8, #13, #17, #18.
- **Timing:** 8 were late (#1, #2, #5, #6, #8, #16, #18, and #17 counter to a live push).
- **Rules:** every trade followed its approved design.
- **Management:** went wrong in four ways:
  - long holds of #5 and #9;
  - no step before a distant break-even on #12;
  - 10:00 structure exits at a spike high on #6 and #11;
  - a 35-pip giveback so far on #14.

---

## 4. Collective behaviour

### 4.1 Many strategies losing in the same conditions

**Two conditions caused about two-thirds of the losing trades' £1,595.**

**(a) The Major 12810–12817 zone before and after UK retail sales: −£387.**
- Three long strategies bought into resistance (breakout, level reversal, STP 198).
- Breakout and level reversal have no barrier rule in force. TSI exempts breakout, and A-3 passes with-journey rejections.
- STP published a BUY on the zone it was also selling.

**(b) The 07:40–10:00 range after the news drop: −£651 from four losing sells (−£587 net of the range trade's +£64).**
- Five strategies sold a move that had ended, each through a different gate:
  - Momentum: a 30-pip trigger;
  - level reversal: an untimed trigger;
  - slow grind: the analyser's "trend down";
  - LSR: a local swing in the range;
  - range trade: the regime's range top.
- The only gate they share is the safety rules. Those count trades per strategy, not exposure per idea.

### 4.2 Duplicated exposure

| Time | Net exposure | Gross | Open positions |
|---|---|---|---|
| 08:35 | **−£55 a pip** | – | five 10-pip sells + STP rest |
| 09:40 | – | **£65 a pip** | – |

- All five 07:40–08:35 sells expressed one view: "the news drop continues".
- The four losers lost **−£651** between them; the range trade made +£64.
- The 13:13 and 13:43 closes (−£497) were the same view, still held five hours later.
- **No rule limits correlated exposure.** The most-at-once limit (7) and one-per-strategy are the only limits.

### 4.3 BUY and SELL held at the same time

**Every one of today's opposing positions involved STP.** STP is exempt from the opposite-position rule by the approved RST-01 / OD-33 decisions. The rule itself **worked as built for the other strategies**:
- LSR SELL refused at 07:00 (two buys open);
- LSR BUY refused at 08:05;
- breakout BUY refused at 13:15.

**Opposing pairs:**

| Time | Pair | Coherent? |
|---|---|---|
| 07:05 | STP BUY 198 vs STP SELL 197, on overlapping zones | No. STP traded both sides of its own resistance zone |
| 09:01–10:14 | STP BUY 201 (range low) vs four sells | Yes. A range-low buy, but hedged by four morning sells |
| 10:43–14:31 | STP BUY 203 vs Momentum/LSR sells; from 13:48 vs STP **SELL 202 on the identical zone** | No. Same zone both ways; the BUY lost −79 while the SELL made +220.50 |
| 14:38 | STP BUY 201 #t2 vs Momentum, LSR and STP sells | No. Bought into a strong push down |
| 15:36:42 / 15:36:49 | **slow grind SELL and STP BUY, 7 seconds apart, at 12766.0 / 12766.5** | No. One said "trend continues", the other "zone reversal"; nothing compared them |

**The opposite-position rule also blocked one good trade:**
- The 07:00 LSR SELL at 12805.3 was refused only because the losing breakout and level reversal longs (#1, #2) were open.
- Price then fell 25 pips.
- The rule protected two bad trades from a good one.

### 4.4 Repeating what had already failed

**Within the day:**
- level reversal sold again at 12:01 after the 08:03 sell had lost;
- slow grind sold again at the low at 15:36 after the 08:21 sell had lost;
- Momentum chased a 30-pip move twice;
- breakout tried to buy the Major zone again at 13:15. It was blocked only by the opposite-position rule.

Nothing in the bot adapts to the day's results: there is no daily loss limit, no loss-streak cooldown and no regime "day type".

**Across days (from earlier reports):**
- STP opposite entries on overlapping zones (17 Dec, `stp_185_186_opposite_entries_20261217.md`);
- slow grind in ranges: 3 of 7 trades since 9 Dec opened in RANGING (`admission_corrections_spec_20261218.md`);
- late level-reversal triggers (5fd07da).

### 4.5 Largest drawdowns

| Time | £ | Why losses accumulated |
|---|---|---|
| 07:22–07:25 | −387 | three longs at one Major zone, one release |
| 10:00:07–10:00:24 | −397 | the spike to 12796.5 stopped the slow grind and flipped the regime to TREND up. The hourly structure exit then closed the level reversal and range sells at the top. Price was back at 12777 by 10:20 |
| 13:13–13:43 | −497 | two 08:00-era sells held 4.6–5.5 hours with wide exits, plus the 12:01 sell, all stopped by the climb to test 2 of the Major zone |

---

## 5. Missed opportunities (information available at the time only)

| Move | Captured | Why the rest was missed |
|---|---|---|
| A: 05:30–06:45 rally +27 | Nothing useful. The 06:10 longs bought the last 8 pips into resistance | Before 06:00 UK, the trading-hours rule refused the 05:46 breakout. EMA Pullback was BUY-qualified hourly, but its entry level (12819.6+) was never reached. The analyser said consolidation |
| B: 07:15–07:40 drop −37 | STP SELL 197 half (+43.50) | **LSR SELL 12805.3 at 07:00 was refused by the opposite-position rule** (losing longs open). Momentum can only enter after 30 pips. The analyser said consolidation until 07:35, so slow grind and range trade were blocked. EMA Pullback was hourly BUY-qualified (it could not sell) |
| C-up: 10:20–11:40 +24 | STP BUY 203 reached +16.9 and then lost −7.9 | Range trade BUY at 10:30 refused: analyser "trend" state. Slow grind BUYs at 11:25 and 11:40 refused: analyser "consolidation". STP's only step was 1.3 pips beyond the high |
| **D: 13:40–15:45 decline −45 (the day's move)** | LSR #14 (+155 open) and STP SELL #15 (+220.50): a good share, from the top | Level reversal sells at 14:05 and 14:30 refused by the A-2 chase band (correct). Slow grind SELL at 14:25 refused: analyser "emerging". The analyser confirmed the trend at 14:30, the regime never. EMA Pullback **hourly BUY-qualified in the 14:00 hour**: the hourly EMAs lag a range day. Momentum came in 30 pips late; slow grind at the low |
| E: 15:45–16:45 rebound +22 | STP BUY 205 (+169 open) | Range trade SELL at 16:45 refused: emerging state |

**Was AutoBot mostly trading against the market?** Not in the usual sense. Most losers traded **with the move that had just happened, after it ended**, on a day whose moves did not continue:
- 7 of the 12 closed losers had a prior move of 14.6 pips or more their way;
- every winner entered near a turn at a structural zone.

The bot's continuation logic treats every completed leg as the start of a trend:
- the analyser's one-leg trend proof;
- Momentum's 30-pip trigger;
- breakout and slow grind exempt from the regime.

That logic has no "range day" reading to stop it.

---

## 6. Root causes

### 6.1 Implementation defects and record points (none caused a loss)

1. **The 14:38 STP BUY was closed on the broker's MOBILE channel, not by the bot.** It was closed at 12770.4 at 14:39:34, deal reference not in the bot's format.
   - The bot correctly raised "no longer open at the broker, but the bot did not close it".
   - Its trade record, however, says `closed_by: bot`.
   - The owner's rule treats SYSTEM and WEB closes away from a stop or take profit as the owner's. MOBILE is "not the owner's unless he says so".
   - **Owner to confirm.** If it was the owner's close, the bot's own realised result is **−£1,273.50**, and the record and summary need the owner-close label.
2. **Missing 06:15 candle** at the owner's restart: recorded, with no effect on any decision.
3. **Stale matrix snapshot** (section 1.1).
4. **The news table rates UK retail sales as medium.** The calendar rates the MoM release high. This is configuration, already reported in 5fd07da §5f.

### 6.2 Strategy design deficiencies

| ID | Deficiency | Trades / £ | Status |
|---|---|---|---|
| SD-1 | Breakout and slow grind bypass the regime (TSI) | #1 −120, #8 −150, #18 −150 | **A covers #1 and #8. #18 (REVERSAL RISK, journey arrived) is not covered** |
| SD-2 | With-journey rejection at an arrived destination | #2 −99 | **B covers it** |
| SD-3 | Level reversal trigger has no time or distance limit | #6 −158 | **C covers it** |
| SD-4 | Momentum enters only after 30 pips; 30-pip trail; no time limit; ignores levels and regime | #5 −163, #16 −58 open | Not addressed |
| SD-5 | LSR held a range sell 4.6 h; protection only at +20 | #9 −180 | Not addressed |
| SD-6 | STP publishes and trades both sides of one zone (OD-33), exempt from the opposite rule; re-enters 5.5-hour-old plans | #4 −168, #12 −79, #17 −85 | Approved design ("no first-trade-wins", owner 17 Dec). The cadence build's physical-visit rule covers **same-direction** overlap only, so it does not cover these |
| SD-7 | STP break-even and half both at the primary when intermediate = primary | #12 (+16.9 → −7.9) | Approved design D-5/D-6. Not addressed |
| SD-8 | No portfolio rules: no same-direction or correlated exposure cap, no daily loss stop, no loss-streak cooldown | §4.2, §4.4 | Not addressed; never designed |

### 6.3 Incorrect market interpretation

| ID | Misreading | Effect | Status |
|---|---|---|---|
| MI-1 | Analyser: one news leg proves a trend; ST-2 holds it through a range (08:00–10:50) | admitted #8; framed #5, #6, #9 | Not addressed (5fd07da §2; no decision pending) |
| MI-2 | Regime: hourly structure anchored on the far swing low 12711.6. It flipped to TREND up on a spike (09:55), never called the afternoon fall, and flipped 6 times 15:15–16:30 | the 10:00 structure exits (#6, #11); #13 admitted against "TREND up" | Not addressed |
| MI-3 | No reconciliation of the analyser, the regime and STP direction | §4.3 | The architecture coherence design (D-1..D-7, CL-1/CL-2, 4 Dec) is implemented but **not activated** (PD-1..PD-5). Not assessed against today |

### 6.4 Poor entry timing

Covered by SD-1, SD-3, SD-4 and MI-1. The measured pattern is in §3: Prior and Pos.

### 6.5 Conflicting strategy decisions

Covered by SD-6 and MI-3 (§4.3), including the 15:36 slow grind SELL and STP BUY.

### 6.6 Excessive or duplicated exposure

Covered by SD-8 (§4.2).

### 6.7 Poor trade management

| Point | Trades | Status |
|---|---|---|
| Long holds by tick strategies (SD-4, SD-5) | #5, #9 | Not addressed |
| STP break-even placement (SD-7) | #12 | Not addressed |
| Hourly structure exit firing on a spike that was also a noisy regime flip (MI-2) | #6, #11 | Not addressed |

### 6.8 What the approved, undeployed changes cover

None of these was active today.

| Change | Status | Today |
|---|---|---|
| A: breakout refusal at AT BARRIER and REVERSAL RISK; slow grind refusal in RANGING | built, off, commit queued, deployment needs approval | refuses #1 (−120) and #8 (−150). **Not #18** |
| B: with-journey rejection refused at the barrier | same | refuses #2 (−99) |
| C: level reversal chase limit kept | same | refuses #6 (−158) |
| STP planning cadence (C-1..C-5) | built, off, queued | its physical-visit rule is same-direction only. No effect shown on #4, #12 or #17 (not tested) |
| Q4-B, R6 q90 labels, broker close / limitLevel, both-plans tab | queued | no effect identified on today's entries (not tested) |
| D: spread rule in hourly swings | deferred by the owner | – |

**Totals:**
- Covered: **−£527** (4 trades).
- Uncovered losing trades: **−£1,068** realised (#4, #5, #9, #11, #12, #13, #17, #18). It is −£983 if #17 was the owner's close.
- Uncovered open: Momentum #16, −£58.

These are the recorded losses of those trades, not replay estimates. Refusing a trade can change what happens after it: for example, #1 and #2 refused would have let the 07:00 LSR SELL through the opposite rule.

---

## 7. Conclusions and recommended actions (for approval; nothing done)

**Today's loss comes from three structural gaps, not from one strategy or one defect:**
1. Continuation strategies enter after moves finish.
2. Several strategies take the same view separately, with no cap on the combined exposure.
3. Three market readings (analyser, regime, STP) disagree, and each strategy listens to a different one.

Adding more per-strategy filters would leave all three in place.

| Priority | Recommended action | Type | Addresses |
|---|---|---|---|
| 1 | **Deploy the approved A–C corrections** after their queued suite, with a deployment request under matrix §0.3 | deployment (approved) | SD-1 (part), SD-2, SD-3: −£527 of today's losses |
| 2 | **A portfolio exposure layer, as a design for approval.** One position per direction per move, across all strategies, STP included: a later same-direction entry inside the same leg is refused or replaces the first. Plus explicit rules for holding both directions (which strategy wins, when to stand aside). Plus a daily loss stop or loss-streak pause | design | SD-8, §4.2, §4.3 (−£651 of duplicated sells; the 15:36 pair) |
| 3 | **One market reading for admission.** Decide which layer governs when the analyser, the regime and STP disagree, and add a "range day" classification that refuses continuation entries after a leg has ended (Prior / room, which the regime journey already computes but TSI and the tick strategies never consult). The approved but not activated architecture coherence implementation (a038d84+) should be assessed first, read-only, against today | investigation, then design | MI-1..MI-3, SD-1 (#18), SD-4 entry side |
| 4 | **STP: reopen OD-33 on new evidence?** Today STP traded both sides of the same zone three times: −£247 on its losing side against +£220.50, and an opposite plan published within minutes of an open trade. This is an approved decision (17 Dec: "no first-trade-wins"), so it needs the owner's explicit approval to reopen | owner decision | SD-6 |
| 5 | **Management review of the tick strategies and STP's break-even,** on live records only: Momentum and LSR holds (5.5 h / 4.6 h), Momentum's 30-pip trail, STP with intermediate = primary | investigation | SD-4, SD-5, SD-7 |
| 6 | **Owner confirmations:** (a) was the 14:39:34 MOBILE close yours? (b) should UK retail sales be high impact in the news table? (c) reconcile the matrix snapshot to efc7754 / PID 88452 | owner | §6.1 |

**Owner decisions requested:**
- R1: deploy A–C?
- R2: commission the exposure-layer design?
- R3: commission the read-only coherence assessment?
- R4: reopen OD-33?
- R5: commission the management review?
- R6(a)–(c): the confirmations above.

## Limits

- The day is not over. Four positions are open: LSR SELL, STP SELL rest, Momentum SELL, STP BUY. Open figures are marks at 16:52:15.
- No replay was run. Statements about what pending changes would refuse come from their approved specifications and today's recorded regime and premise fields, not from running the code.
- EMA Pullback's arming and cancel state is held in memory only. Its absence today is worked out from the hourly step 0 (re-run read-only with the production reader) and from the records.
