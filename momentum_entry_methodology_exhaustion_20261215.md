# Momentum: can the existing entry methodology tell a new directional move from an exhausted move at structure? (15 December 2026)

This follows the priority incident `momentum_news_spike_incident_20261215.md`: the 07:00:12 UTC sell at daily S1 on
the UK labour release. The investigation is read-only. It uses existing evidence and existing functionality only: no
new indicator, no new threshold and no replay. Prices are the broker's sell (bid) price.

## Answer

**No.** Momentum's entry methodology cannot distinguish them, by construction. The existing evidence does not show that
an existing structural measure would separate them reliably either. The only existing control directly supported by
the incident is the big-news no-opens window, which the owner approved for Momentum today (section 4).

## 1. What the entry rule can see

`strategies/tick/momentum.py` `MomentumDetector.on_tick` takes exactly three inputs:

- the bid;
- the highest and lowest bid of the previous 60 minutes;
- the clock (the 05:30–18:00 UK window and the 60-second cooldown).

It signals when the bid is 30 pips beyond the 60-minute extreme. It reads no levels, pivots, session extremes, bands,
RSI, MACD, analyser state, regime, STP or news. Two moves that each reach 30 pips from the hour's extreme give an
identical signal, whether they are the start of a trend or the last leg into support.

It does not even measure how the 30 pips accumulated: a steady hour and a 12-second spike look the same. That is the
15 December case, where 16.6 pips came in an hour and 13.5 pips in 12 seconds. The exits (the 30-pip ratchet, no
target) do not test structure either.

This is the researched design. The edge measured for it comes from following moves of any kind, and D-18 (a) kept it
without a news rule "as researched". It is not a defect.

## 2. Existing evidence: the researched trades at daily levels

The 134 researched Momentum trades are in the production-window reference list
(`tests/functional/fixtures/tick_parity/momentum_uk_05_18_50.csv`, the same list as the parity test). For each trade:

- the daily pivot levels (P, S1–S3, R1–R3) and the previous day's high and low are worked out from the stored daily
  candle before the entry, with the formula production uses (reproducing today's S1 of 12817.6);
- "at a level" uses the bot's existing allowance `[rejection] near_level_within_pips` (3);
- only levels in the direction of travel count: supports and the previous low for a sell, resistances and the previous
  high for a buy.

103 trades have a stored previous daily candle; the other 31 date from before November 2024.

| Group | Trades | Total pips | Average | Won | Median best excursion |
|---|---|---|---|---|---|
| All with data | 103 | +185.0 | +1.8 | 46 % | 18.5 |
| **Entry within 3 pips of a daily level ahead** | **18** | **+12.3** | **+0.7** | **50 %** | **17.2** |
| Not at a daily level | 85 | +172.7 | +2.0 | 45 % | 18.7 |

The same trades by distance to the next daily level ahead:

| Room to the next level ahead | Trades | Total | Average | Won |
|---|---|---|---|---|
| 0–10 pips | 23 | +12.3 | +0.5 | 48 % |
| 10–20 | 25 | −30.7 | −1.2 | 32 % |
| 20–40 | 28 | +12.9 | +0.5 | 50 % |
| 40+ or none | 19 | +117.3 | +6.2 | 47 % |

How to read this:

- Entries at a daily level earned less per trade than the others (+0.7 against +2.0), but they did not lose: 9 of 18
  won.
- 12 of those 18 were at the central pivot P, which is not an extreme support or resistance. The six at S1/S3/R1/R3 or
  the previous day's high or low netted +10.6.
- The room-to-level groups do not rise steadily: 0–10 pips of room was no worse than 20–40, and 10–20 was the worst.
  Most of the profit (+117.3 of +185.0) came from 19 entries with 40+ pips of room or no level ahead. That suggests the
  best trades started in open space, but the pattern is not consistent across the groups.
- With 18 trades at a level and noisy groups, these figures cannot support an entry rule. Any cut-off would be a new,
  arbitrary threshold, which the brief excludes.

Limits of this evidence:

- The research prices come from external ticks (HT-10), and the stored daily candles before 25 October 2026 are not
  the broker's own.
- Before-entry "day high" and "session high" cannot be measured for the researched trades: the research tick archive
  is not on this server, and the stored 5-minute candles begin on 25 October 2026.
- News timing of the researched trades cannot be checked: the stored calendar begins on 24 November 2026. The
  integration review deferred that count (section 8.2).

## 3. Live evidence

| Opened (UTC) | Side | Entry | At structure? | Result |
|---|---|---|---|---|
| 14 Dec 14:53:41 | sell | 12861.4 | not checked here | +15.6 (closed at the 18:00 UK Momentum close) |
| 15 Dec 07:00:12 | sell | 12818.2 | **0.2 pips above daily S1, on a big UK release** | open, about −14 at 07:55 |

Two live trades are not evidence either way. Under the governance rules the live demo remains the judge.

## 4. What follows, using existing approved designs only

- **The big-news no-opens window** (`MOMENTUM_NEWS_NO_OPENS`, approved for Momentum only by the owner on 15 Dec; built
  separately, not deployed). This is the only existing control the incident directly supports. It removes entries that
  are created by a release spike, like the 15 December one. It does not address exhaustion at structure outside
  big-news windows.
- **No structural entry filter is recommended for Momentum.** The bot's existing controls for that are the RSI stretch
  (retained off, E-5), entry near the 8 EMA (superseded) and the analyser, regime and STP (tick strategies are
  independent by the owner's decision of 11 Dec). Applying them would reverse the approved independence, and the
  evidence above does not show they would help. If the owner wants this pursued, the next evidence would be the live
  record, not a replay.

Nothing has been changed in production.
