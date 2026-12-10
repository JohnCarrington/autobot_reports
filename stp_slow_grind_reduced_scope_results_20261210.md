# STP execution and slow-grind admission: reduced-scope offline results, 8–10 December 2026

Research only. Nothing deployed and no configuration changed. Production (5f7365f, PID 2004286) was not restarted and was not affected.

## Method

- **Period:** 8 December 00:00 UK to 10 December 12:40 UTC. Every configuration has the same cutoff. Trades are grouped by the UK day they opened.
- **Baseline:** 5f7365f with production's switches.
- **Variants:** development code 17e07b7. Every new switch is off unless named; with all of them off, the code behaves exactly like the baseline.
- **Prices:** recorded broker bid/ask candles. Entries fill at the executable side plus 0.3 pips of slippage. Exits use the broker stop, take profit or the stated rule.
- **No look-ahead:** STP recommendations are production's own recorded planner states, replayed at the time each one existed.
- **Duplicates:** each STP key is used at most once, by the order sender's D-8 check (`orders/sender.py`); the harness has no duplicate check of its own.
- **D-8 and STP-1:** I checked that D-8 does not block STP-1's re-entries. STP-1 gives a re-entry its own key (`#t1r1` or `#t1p1`), and D-8 checks that key.
- **Replay check:** the replay's slow-grind decisions on 10 Dec up to 12:40 match production's recorded decisions exactly: 4 ideas, same prices, same refusal reasons.
- **Full regression suite:** not run (owner's instruction). The new technical and functional tests (44) pass.

## Part 1: STP structural trade execution (STP structural trades only)

### 10 December

| Configuration | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|
| Baseline 5f7365f | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 15.7 | −15.7 |
| STP-1 re-entry | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 15.7 | −15.7 |
| STP-2 selection | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 15.7 | −15.7 |
| STP-3A zone retest | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 18.3 | −18.3 |
| STP-3B confirmation close | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 14.0 | −14.0 |
| STP-3A + 3B | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 18.3 | −18.3 |
| STP-1 + 3A + 3B | 2 | 0 | 1 | 1 | 0.0% | 0.0 | 18.3 | −18.3 |

### 8–10 December

| Configuration | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|
| Baseline 5f7365f | 8 | 3 | 4 | 1 | 37.5% | 36.9 | 39.1 | −2.2 |
| STP-1 re-entry | 8 | 3 | 4 | 1 | 37.5% | 36.9 | 39.1 | −2.2 |
| STP-2 selection | 10 | 3 | 6 | 1 | 30.0% | 36.9 | 52.7 | −15.8 |
| STP-3A zone retest | 8 | 3 | 4 | 1 | 37.5% | 36.9 | 31.4 | +5.5 |
| **STP-3B confirmation close** | **8** | **3** | **3** | **2** | **37.5%** | **35.2** | **25.5** | **+9.7** |
| STP-3A + 3B | 8 | 3 | 3 | 2 | 37.5% | 35.2 | 29.8 | +5.4 |
| STP-1 + 3A + 3B | 9 | 3 | 4 | 2 | 33.3% | 35.2 | 41.5 | −6.3 |

Net pips for 8 Dec and 9 Dec separately:
- Baseline: +2.4 and +11.1.
- STP-3A: +2.4 and +21.4.
- STP-3B: +2.9 and +20.8.

### What each variant changed

| Variant | Date and time | Direction | Entry | Exit | Net pips | Instead of |
|---|---|---|---|---|---|---|
| STP-3B | 10 Dec 07:40 | BUY | 13033.3 | 13019.3 | −14.0 | 07:45 baseline trade at −15.7 |
| STP-3B | 9 Dec 17:30 | BUY | — | stopped at break-even | 0.0 | 18:25 baseline trade at −12.0 |
| STP-3A | 10 Dec 06:10 | BUY (retest at -137) | 13037.6 | 13019.3 | −18.3 | uses -137's key, so the 07:45 trade at −15.7 does not happen |
| STP-3A | 9 Dec 17:50 | BUY | — | — | −1.7 | 18:25 baseline trade at −12.0 |
| STP-2 | 8 Dec 08:25 | SELL (added) | 12992.1 | 13004.4 | −12.3 | — |
| STP-2 | 8 Dec 14:45 | SELL (added) | 12992.2 | 12993.5 | −1.3 | — |
| STP-1 + 3A + 3B | 9 Dec 18:20 | BUY (added re-entry) | 13040.4 | 13028.7 | −11.7 | — |

STP-1 alone made no trades in this period. It refused the 08:50–09:10 re-entries at -130 because they were "not a fresh rejection". The ask was about 13027.5, outside -130's entry zone (13007–13018), so no entry was possible either way.

### Missed STP opportunities on 10 Dec

Production refused BUYs at 06:05, 06:35, 09:15, 09:25 and 12:15–12:25, all because the trigger price was outside the entry zone.
- **06:05 and 06:35:** only STP-3A captured one, as the 06:10 retest above, which lost 18.3 pips.
- **The rest:** no variant captured them, because price never came back into the zone.

## Part 2: Slow-grind admission

**Configurations**

| Name | What it is |
|---|---|
| Baseline | 5f7365f with production's switches |
| ST-1/ST-2 | baseline plus ANALYSER_SLOW_TREND=on |
| SG-2 emerging | SLOW_GRIND_ADMISSION=emerging |
| SG-2 persistence | SLOW_GRIND_ADMISSION=persistence |
| SG-2 hourly | SLOW_GRIND_ADMISSION=hourly |
| SG-2 emerging + ST | SLOW_GRIND_ADMISSION=emerging plus ANALYSER_SLOW_TREND=on |

The three SG-2 modes are alternative values of one switch, so they cannot be combined with each other. The only combination possible is SG-2 with ST. SG-2 emerging is the best SG-2 mode, so that is the one combined.

### Slow-grind trades only

| Configuration | Day | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|---|
| Baseline | 8 Dec | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |
| Baseline | 9 Dec | 0 | 0 | 0 | 0 | – | 0.0 | 0.0 | 0.0 |
| Baseline | 10 Dec | 0 | 0 | 0 | 0 | – | 0.0 | 0.0 | 0.0 |
| ST-1/ST-2 | 8 Dec | 2 | 1 | 1 | 0 | 50.0% | 2.4 | 15.0 | −12.6 |
| ST-1/ST-2 | 9 Dec | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |
| ST-1/ST-2 | 10 Dec | 0 | 0 | 0 | 0 | – | 0.0 | 0.0 | 0.0 |
| SG-2 emerging | 8 Dec | 4 | 2 | 2 | 0 | 50.0% | 15.8 | 30.0 | −14.2 |
| SG-2 emerging | 9 Dec | 6 | 4 | 2 | 0 | 66.7% | 59.9 | 30.0 | +29.9 |
| SG-2 emerging | 10 Dec | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |
| SG-2 persistence | 8 Dec | 5 | 1 | 4 | 0 | 20.0% | 5.8 | 60.0 | −54.2 |
| SG-2 persistence | 9 Dec | 1 | 1 | 0 | 0 | 100.0% | 10.0 | 0.0 | +10.0 |
| SG-2 persistence | 10 Dec | 0 | 0 | 0 | 0 | – | 0.0 | 0.0 | 0.0 |
| SG-2 hourly | 8 Dec | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |
| SG-2 hourly | 9 Dec | 2 | 1 | 1 | 0 | 50.0% | 20.0 | 15.0 | +5.0 |
| SG-2 hourly | 10 Dec | 0 | 0 | 0 | 0 | – | 0.0 | 0.0 | 0.0 |
| SG-2 emerging + ST | 8 Dec | 4 | 2 | 2 | 0 | 50.0% | 15.8 | 30.0 | −14.2 |
| SG-2 emerging + ST | 9 Dec | 5 | 3 | 2 | 0 | 60.0% | 39.9 | 30.0 | +9.9 |
| SG-2 emerging + ST | 10 Dec | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |

**8–10 December, slow-grind trades only**

| Configuration | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|
| Baseline | 1 | 0 | 1 | 0 | 0.0% | 0.0 | 15.0 | −15.0 |
| ST-1/ST-2 | 3 | 1 | 2 | 0 | 33.3% | 2.4 | 30.0 | −27.6 |
| **SG-2 emerging** | **11** | **6** | **5** | **0** | **54.5%** | **75.7** | **75.0** | **+0.7** |
| SG-2 persistence | 6 | 2 | 4 | 0 | 33.3% | 15.8 | 60.0 | −44.2 |
| SG-2 hourly | 3 | 1 | 2 | 0 | 33.3% | 20.0 | 30.0 | −10.0 |
| SG-2 emerging + ST | 10 | 5 | 5 | 0 | 50.0% | 55.7 | 75.0 | −19.3 |

### All strategies together, since slow-grind changes affect other strategies' trades

| Configuration | Day | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|---|
| Baseline | 8 Dec | 17 | 5 | 12 | 0 | 29.4% | 51.9 | 96.2 | −44.3 |
| Baseline | 9 Dec | 10 | 3 | 7 | 0 | 30.0% | 43.1 | 93.1 | −50.0 |
| Baseline | 10 Dec | 4 | 1 | 2 | 1 | 25.0% | 3.1 | 27.7 | −24.6 |
| ST-1/ST-2 | 8 Dec | 17 | 6 | 11 | 0 | 35.3% | 54.3 | 84.2 | −29.9 |
| ST-1/ST-2 | 9 Dec | 12 | 3 | 9 | 0 | 25.0% | 43.1 | 109.9 | −66.8 |
| ST-1/ST-2 | 10 Dec | 3 | 0 | 2 | 1 | 0.0% | 0.0 | 27.7 | −27.7 |
| SG-2 emerging | 8 Dec | 20 | 7 | 13 | 0 | 35.0% | 67.7 | 111.2 | −43.5 |
| SG-2 emerging | 9 Dec | 16 | 7 | 9 | 0 | 43.8% | 103.0 | 123.1 | −20.1 |
| SG-2 emerging | 10 Dec | 5 | 1 | 3 | 1 | 20.0% | 3.1 | 42.7 | −39.6 |
| SG-2 persistence | 8 Dec | 21 | 6 | 15 | 0 | 28.6% | 57.7 | 141.2 | −83.5 |
| SG-2 persistence | 9 Dec | 11 | 4 | 7 | 0 | 36.4% | 53.1 | 93.1 | −40.0 |
| SG-2 persistence | 10 Dec | 4 | 1 | 2 | 1 | 25.0% | 3.1 | 27.7 | −24.6 |
| SG-2 hourly | 8 Dec | 17 | 5 | 12 | 0 | 29.4% | 51.9 | 96.2 | −44.3 |
| SG-2 hourly | 9 Dec | 12 | 4 | 8 | 0 | 33.3% | 63.1 | 108.1 | −45.0 |
| SG-2 hourly | 10 Dec | 4 | 1 | 2 | 1 | 25.0% | 3.1 | 27.7 | −24.6 |
| SG-2 emerging + ST | 8 Dec | 19 | 7 | 12 | 0 | 36.8% | 67.7 | 99.2 | −31.5 |
| SG-2 emerging + ST | 9 Dec | 17 | 7 | 10 | 0 | 41.2% | 84.4 | 126.7 | −42.3 |
| SG-2 emerging + ST | 10 Dec | 4 | 0 | 3 | 1 | 0.0% | 0.0 | 42.7 | −42.7 |

**8–10 December, all strategies**

| Configuration | Trades | Wins | Losses | Break-even | Win rate | Gross winning pips | Gross losing pips | Net pips |
|---|---|---|---|---|---|---|---|---|
| Baseline | 31 | 9 | 21 | 1 | 29.0% | 98.1 | 217.0 | −118.9 |
| ST-1/ST-2 | 32 | 9 | 22 | 1 | 28.1% | 97.4 | 221.8 | −124.4 |
| **SG-2 emerging** | **41** | **15** | **25** | **1** | **36.6%** | **173.8** | **277.0** | **−103.2** |
| SG-2 persistence | 36 | 11 | 24 | 1 | 30.6% | 113.9 | 262.0 | −148.1 |
| SG-2 hourly | 33 | 10 | 22 | 1 | 30.3% | 118.1 | 232.0 | −113.9 |
| SG-2 emerging + ST | 40 | 14 | 25 | 1 | 35.0% | 152.1 | 268.6 | −116.5 |

### Slow-grind trades the variants made

Every entry is an executable price. Stops are 15 pips; take profits are 20 pips.

| Date and time | Direction | Entry | Exit | Net pips | How it closed | Taken by |
|---|---|---|---|---|---|---|
| 8 Dec 00:20 | BUY | 13000.1 | 12985.1 | −15.0 | broker stop | emerging, persistence |
| 8 Dec 05:10 | SELL | 12979.2 | 12994.2 | −15.0 | broker stop | persistence |
| 8 Dec 06:05 | BUY | 12989.7 | 12999.7 | +10.0 | profit lock | emerging |
| 8 Dec 08:15 | BUY | 12999.0 | 12984.0 | −15.0 | broker stop | persistence |
| 8 Dec 12:15 | SELL | 12983.8 | 12998.8 | −15.0 | broker stop | emerging (instead of the baseline's 12:30 SELL, also −15.0) |
| 8 Dec 12:30 | SELL | 12978.8 | — | −15.0 | broker stop | baseline, ST, persistence, hourly |
| 8 Dec 16:50 | BUY | 13010.2 | 13016.0 | +5.8 | 20:30 UK close | emerging, persistence |
| 8 Dec 18:00 | BUY | 13013.6 | 13016.0 | +2.4 | 20:30 UK close | ST |
| 9 Dec 00:40 | SELL | 13008.7 | 13023.7 | −15.0 | broker stop | emerging |
| 9 Dec 02:15 | BUY | 13021.6 | 13006.6 | −15.0 | broker stop | hourly |
| 9 Dec 05:40 | SELL | 13013.5 | 13028.5 | −15.0 | broker stop | emerging |
| 9 Dec 08:15 | BUY | 13028.0 | 13048.0 | +20.0 | take profit | emerging, hourly |
| 9 Dec 12:55 | BUY | 13046.9 | 13056.9 | +10.0 | profit lock | emerging, persistence |
| 9 Dec 14:20 | BUY | 13056.2 | 13041.2 | −15.0 | broker stop | ST |
| 9 Dec 16:05 | SELL | 13046.0 | 13026.0 | +20.0 | take profit | emerging (not taken by emerging + ST) |
| 9 Dec 19:50 | BUY | 13036.1 | 13046.0 | +9.9 | profit lock | emerging |
| 10 Dec 10:00 | BUY | 13033.8 | 13018.8 | −15.0 | broker stop | emerging, emerging + ST |

### The 8 and 9 December slow-grind moves

**Baseline.** It refused every slow-grind idea on 8 and 9 Dec except the 8 Dec 12:30 SELL (−15.0). The refusals all had the same cause: the analyser's state was "emerging trend", "consolidation" or "ranging", and none of these allows slow grind.

**SG-2 emerging.** The only variant that traded the 9 Dec moves well:
- the morning rise: 08:15 BUY, +20.0;
- the midday continuation: 12:55 BUY, +10.0;
- the afternoon fall: 16:05 SELL, +20.0;
- the evening rebound: 19:50 BUY, +9.9.

It also took four 15-pip losers, on 8 Dec 00:20 and 12:15 and on 9 Dec 00:40 and 05:40. Most of these came overnight or before London opened, when an emerging trend reverses quickly.

**ST-1/ST-2.** It confirmed a trend late on 9 Dec, so its only 9 Dec trade bought the top at 14:20 (−15.0). It then refused the 16:05 SELL that made +20.0, because "the trend is up".

**SG-2 persistence.** It caught the 12:55 BUY but took three losers on 8 Dec.

**SG-2 hourly.** It caught the 08:15 BUY but lost 15.0 at 02:15.

### The slow-grind ideas refused on 10 December

Up to 12:40, production recorded four refused slow-grind ideas. The replay reproduces all four.

| Time (UTC) | Direction | Idea price | Production refusal | Baseline | ST | Emerging | Persistence | Hourly | Emerging + ST |
|---|---|---|---|---|---|---|---|---|---|
| 01:35 | SELL | 13036.6 | state: consolidation | refused | refused | refused | refused | refused | refused |
| 09:40 | BUY | 13029.9 | state: emerging trend | refused | refused | refused | refused | refused | refused |
| 10:00 | BUY | 13032.0 | state: emerging trend | refused | refused | **taken: 13033.8 → 13018.8, −15.0** | refused | refused | **taken, −15.0** |
| 11:45 | SELL | 13023.3 | state: consolidation | refused | refused | refused | refused | refused | refused |

The 09:40 BUY was refused under SG-2 emerging too, because its emerging-trend admission conditions were not met.

The brief mentions six refused ideas. Two more came after the 12:40 cutoff, so they are outside this comparison:
- 13:50 SELL at 13001.6, refused (emerging trend);
- 14:30 SELL at 12978.8. Production admitted it in a trend, and it made **+22.1 pips** live.

No variant would have improved 10 Dec before the cutoff. The only trade any variant added was the 10:00 BUY, and it lost.

## Recommendations (for the owner's decision; nothing deployed)

1. **STP: take STP-3B (confirmation-close entry) forward as a candidate.**
   - It is the only change that improved the result without adding losing trades: +9.7 against −2.2, a gain of +11.9 pips.
   - It gets there by entering the same setups one candle earlier, at better prices.
   - Test it on more days before any deployment decision.
2. **STP-1, STP-2 and STP-3A: do not take forward on this evidence.**
   - STP-1 had no effect.
   - STP-2 added two losers.
   - STP-3A's 10 Dec retest lost more than the baseline trade it displaced.
   - The combinations are worse than STP-3B alone.
3. **Slow grind: SG-2 emerging is the strongest variant, but the evidence is weak.**
   - All strategies: +15.7 pips over the baseline (−103.2 against −118.9).
   - Slow grind alone: about break-even (+0.7 on 11 trades). That is +29.9 on 9 Dec, offset by −14.2 on 8 Dec and −15.0 on 10 Dec.
   - Recommend observing it only, or testing it on more days. Do not deploy on this evidence.
4. **ST-1/ST-2, SG-2 persistence and SG-2 emerging + ST: do not take forward.** All three are worse than the baseline over all strategies:
   - ST-1/ST-2: −5.5;
   - SG-2 persistence: −29.2;
   - SG-2 emerging + ST: +2.4 against the baseline, but −13.3 against emerging alone.
5. **SG-2 hourly: neutral.** +5.0 over the baseline. Not enough to recommend.
6. **The sample is very small:** three days, 8 baseline STP trades and 1 baseline slow-grind trade. These results check behaviour on named trades; they are not a measure of edge, and the live demo remains the judge.

## Methodological notes and delays

- **STP-1 "fresh rejection" rule.** It uses a strict comparison, so a rejection candle that starts exactly at the close time does not count. It changed nothing in this period, and I did not fix it because no further development was authorised.
- **Restarted combination run.** I first started the SG-2 emerging + ST run with the ST switch missing. I stopped it within a minute, before it produced any results, and restarted it correctly.
- **Run times.**
  - STP: about 60 minutes, against the 25 minutes estimated.
  - Slow grind: 13:46–15:09 UTC, about 83 minutes. Each full-system run took 21–37 minutes with three in parallel on two shared CPUs.
  - No job failed, and production candles stayed on time throughout.

## Evidence

All under `~/research/stp_sg_20261210`:
- trades: `out/c1240/<config>.json`;
- decisions: `out/c1240/<config>.decisions.jsonl.gz`;
- tables: `c1240.py`;
- scheduler logs: `logs/sched_c1240_*.txt`.

Development code: worktree `stp-execution-sg-20261210`, changes staged but not committed. The configurations use snapshot 17e07b7.
