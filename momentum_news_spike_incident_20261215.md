# Priority incident: Momentum sell at daily S1 on the UK labour release, 15 December 2026 07:00 UTC

AutoBot server 167 (London), demo account. Production code `6fb56da`, process 2216900 (started 14 Dec 21:11:23 UTC).
This is a read-only investigation: no production change, no replay and no backtest. Before the analysis I read the
functional configuration matrix (rows ST-13, HN-01, HN-02, MG-10, MG-12, SF-09 and section 3.1) and the decision
register. Times are UTC, which is UK time in December. Prices are the broker's sell (bid) price unless stated.

**Summary:** the strategy operated exactly as designed. It was not a defect, a delayed entry or a disabled protection. The
existing big-news no-opens window would have refused the entry. Momentum is exempt from that window by the owner's
decision D-18(a) of 11 December 2026.

## 1. The trade

| Item | Value |
|---|---|
| Strategy | **Momentum** (tick strategy, `strategies/tick/momentum.py`), reference `AB261215070012-2aedb84d`. The broker's deal id is redacted |
| Signal | **07:00:12.515**: the bid of 12817.8 was **30.1 pips below the 60-minute high of 12847.9** (made at 06:00:13). The offer was 12820.5, a spread of 2.7 |
| Execution | Order sent 0.297 s after the signal and filled at **12818.2**, 0.4 pips better than the signal bid. Size £10/pip |
| Stop | 30-pip ratchet trail (tightens to 10 from +20; not latching), held at the broker at 12848.2 |
| Target | None, by design |
| Recorded justification | "Momentum sell on the tick at 07:00:12 UTC (bid 12817.8, offer 12820.5): 30.1 pips below the 60-minute high 12847.9". Premise: "no premise (its existing exits only)". Market state recorded: "trend down, slow grind" |
| Status at 07:55 | Open, −13.9 pips. The best it reached was +2.0 |

Sources: `data/records/GBPUSD/trades.jsonl`, `decisions.jsonl`, `data/orders/GBPUSD/orders.jsonl`, `logs/prices.log`, and
the tick log `data/ticks/GBPUSD/2026-12-15.csv`.

## 2. Market conditions at the instant of entry

Only information available at 07:00:12 is used. The indicators are from finished candles; the last finished 5-minute
candle was 06:55.

| Factor | Value |
|---|---|
| **News** | **The UK labour market release at 07:00:00**, including the unemployment rate (classed "big" in `config/news_table.toml`). The existing no-opens window ran from 06:45 to 07:30 (`news.calendar.no_new_trades` returns "Unemployment Rate" at 07:00:12) |
| Daily S1 | 12817.6 (from Monday's daily candle). The entry bid was **0.2 pips above S1**. S2 was 12787.0 |
| Day high, session high | Day high 12849.0 (Asian session), so the entry was 30.8 pips below it. Monday's low of 12839.6 (the New York session low) had already broken. The London session was 12 s old, with a high of 12831.6 |
| The move before it | 06:00:13 → 07:00:00: 12847.9 → 12831.3, a 16.6-pip slow drift. 07:00:00 → 07:00:12: **13.5 pips in 12 seconds** (62 ticks; the spread widened to 6.1). About half the 30-pip trigger was the release spike |
| Bollinger (20, 2) | 5-minute lower band 12830.3: the entry was 12.1 pips below it. Hourly lower band 12824.5: 6.7 pips below it |
| RSI | 5-minute RSI(3) 17.4 and RSI(14) 37.9 at the 06:55 close, before the spike. Hourly RSI(14) 31.0 |
| MACD | 5-minute (12/26/9) histogram −0.83 and falling. Hourly (35/45/30) histogram −0.94, after −0.97. Hourly (12/26/9) +1.54 |
| 5-minute 8 EMA | 12835.2: the entry was 17.0 pips below it |
| Market Analyser | 06:55 candle: **trend (down, slow grind)** ("a bounce failed under the 21 EMA and middle band, then a new low 12831.1 on the lower band") |
| Hourly regime (Market Context) | **Emerging trend (down)**: the breakout was confirmed at 06:10 (two closes below the range bottom 12839.6) |
| STP | **No recommendation.** At 07:00:05 the direction was BEARISH CONTINUATION. SELL: "no Major support zone below the entry zone for the primary destination". BUY (counter-trend): "no defensible entry zone…". No destination and no invalidation were published |
| Afterwards (for context only) | The low was 12813.6 at **07:00:15, 3 s after the fill** and 4.0 pips below S1. Price then rose to an offer of 12835.7 at 07:48 |

## 3. Existing controls that could have prevented the entry

| Control | Matrix | Status | Applies to Momentum? | Would it have refused this entry? |
|---|---|---|---|---|
| **Big-news no-opens window** (15 min before to 30 min after) | HN-02 | On | **No: exempt by D-18(a)** (`strategies/common.py:82` `NEWS_ALLOWED`; the tick-strategy branch at `:302` returns before the window check) | **Yes** (window 06:45–07:30) |
| Close 15 min before big news | MG-12 | On | No: the same exemption | Not applicable (opened in the window) |
| RSI stretch, rule 2b (no sell with 5-minute RSI(3) < 30) | ENT-03 | Retained off by decision (E-5, 14 Dec) | No: tick strategies skip the entry filters | Yes (17.4) |
| Entry near the 8 EMA, rule 2 (within 5 pips) | ENT-02 | Superseded (21 Nov) | No: filters skipped | Yes (17.0 pips) |
| No sell at or below S3 | ENT-09 | Retained off (E-3); EMA pullback only | No | No: the entry was at S1 |
| Rule 3, counter-trend tiring | ENT-06 | On | No: a with-trend sell, and the filters are skipped | No |
| Hourly context, rule 1 | ENT-01 | Withdrawn (E-6) | No | No: the sell was with the context |
| State table, direction rule, regime admission, Phase 5/6 | ST-13, MI rows | On | No: tick strategies are independent (owner, 11 Dec) | No: trend down allows sells |
| STP | STP rows | On | No: STP has no authority over other strategies | No authority (STP showed no room to sell) |
| Rule 12, opposite position | SF-09 | On (all) | Yes | No: the open slow grind position was also a sell |

## 4. Classification

| Category | Finding |
|---|---|
| Defect | **No.** The detector matches its specification: 30 pips from the 60-minute extreme, inside the 05:30–18:00 UK window and outside the 60-second cooldown. Fill, stop and size are correct |
| Delayed entry | **No.** Filled 0.3 s after the signal, 0.4 pips better than the signal price |
| Disabled protection | **No.** The news window is on; it does not apply to Momentum |
| Exemption | **Yes, this is the cause.** The exemption is approved: D-18(a), 11 December 2026, which kept Momentum as researched, without a news rule. Whether it is now judged incorrect is the owner's decision. The evidence is that this entry was triggered by the release spike itself and opened at the extreme |
| Overall | **The strategy operated exactly as designed** |

## 5. Why the bot judged the sell valid

Momentum's only entry test is the distance of the current bid from the 60-minute high or low. It has no concept of
support, pivots, bands, RSI, exhaustion or news. By design it follows a large, fast move rather than fading it.

At 07:00:00 the bid was 16.6 pips under the hour's high. The release added 13.5 pips in 12 seconds and crossed the
30-pip threshold at the bottom of the spike, on S1. The research behind the strategy measured a trend-following edge
across all hours, news included, which is why D-18(a) gave it no news rule.

## 6. Smallest correction (a proposal, not approved)

**Recommendation: switch Momentum from D-18(a) to D-18(b).** Option (b) is the alternative already put to the owner in
`lsr_momentum_integration_review_20261211.md` (D-18): the production default of no opens from 15 min before to 30 min
after big news, and a close 15 min before. It uses the existing big-news window and calendar, and adds no new indicator
or strategy.

- **Change:**
  - Take Momentum out of `NEWS_ALLOWED`.
  - Apply the existing window check in the tick-strategy hours check to tick strategies outside `NEWS_ALLOWED`.
  - Put it behind a new switch that is off if left out, per convention.
  - About 10 lines plus tests.
- **Effect on this trade:** refused (window 06:45–07:30). Momentum could still have opened from 07:30 if its rule fired
  again then.
- **Impact on other strategies:**
  - None on the candle strategies or STP structural: their news handling is unchanged.
  - LSR stays exempt unless the owner also chooses (b) for it. It is exposed in the same way; its 07:38 sell today
    came after the window, so it was not affected.
- **Cost:** Momentum departs from its researched behaviour. The number of affected signals was deferred in the
  integration review (section 8.2) and was not measured here, because replays are excluded.
- **Narrower option:** apply only the no-opens window, without the close, to keep held trades as researched.

Nothing has been built or changed. The proposal awaits the owner's decision.

## Credentials

This report contains no credentials. Broker deal ids and account details are omitted.
