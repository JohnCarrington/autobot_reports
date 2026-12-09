# Does ST-1/ST-2 correct the 05:05–10:10 "emerging trend"? A functional check on 9 December's candles

**Written:** 9 December 2026, by autobot-28.

**Scope:** functional verification only. States and the 5-minute state check; no trades, no results, no profitability testing. No code, parameter, rule or deployment change.

**Method:**
- **Code:** the approved release candidate 9826bb5 (ST-1/ST-2 on C-1), in a read-only checkout.
- **Replay:** the analyser's own start-up replay (`StateTracker.replay`) over the real stored GBPUSD 5-minute candles, from the week's open to 9 December 14:30 UTC.
- **Switches:** production's (PROD_20261208 plus `TREND_STRATEGIES_INDEPENDENT=on`), with `ANALYSER_SLOW_TREND` off and then on.
- **Fidelity check:** with ST off, the replay reproduces all 21 state changes recorded live today, exactly.
- **Candle-by-candle trace:** for 05:00–10:15, I recorded each candle's consolidation reading, ranging reading, trend proof and evidence counter in both runs.

## Answer

**No. ST-1/ST-2 does not change this morning at all.**
- Between 05:05 and 10:10 every state, every consolidation reading and every trend-proof result is identical with ST on and off.
- The only difference today is after 12:55 (§4).
- The four slow grind buys would still be refused.
- The Bollinger bounce 5m and range trade stay restricted exactly as they were.

ST was designed for a different case: a slow but sustained trend that the analyser failed to call as "trend" (8 December's 46-pip rise). This morning's problem is the opposite one: a market that had stopped moving, which the analyser kept calling an emerging trend.

## 1. Existing and corrected 5-minute states, 05:05–10:10

| From (UTC) | ST off: existing (= live) | ST on: corrected | Reason given |
|---|---|---|---|
| 05:05 | emerging trend down | emerging trend down | rejected at a level |
| 07:00 | emerging trend up | emerging trend up | rejected at a level against the emerging down trend |
| 08:45 | emerging trend down | emerging trend down | rejected at a level against the emerging up trend |
| 10:00 | emerging trend up | emerging trend up | rejected at a level against the emerging down trend |
| 10:10 | consolidation | consolidation | the emerging up trend settled into consolidation |

**Why ST makes no difference:**
- **ST-1** can only turn an emerging trend into a trend. It never fired here.
  - Every new extreme in the window failed the trend proof in both runs.
  - The persistence route qualified once, at 06:30 (12 closes below the 100 EMA), but other proof conditions still failed.
- **ST-2** can only keep a trend or an emerging trend going: it holds off the consolidation and ranging readings. It cannot end one.

## 2. Why the emerging trend lasted five hours (the existing rules; ST does not touch them)

An emerging trend ends in only five ways:
- its cancel rule;
- the trend proof (it becomes a trend);
- a level rejection the other way, which starts a new emerging trend the other way;
- fading: 24 candles with no new extreme and no new rejection;
- the consolidation reading, held for 2 candles.

**The ranging reading is not checked during an emerging trend at all.** Under the owner's rule of 7 November, an emerging trend ends only in consolidation.

What the trace shows, period by period:

| Period | Market | What kept "emerging trend" |
|---|---|---|
| 05:05–06:55 | A real ~16-pip fall, 13016 → 13000 | Closes outside the bands and a sloping middle band: consolidation correctly not met. A reasonable reading. |
| 07:00–07:50 | A real ~25-pip rise, 13000 → 13025 | The same. A reasonable reading. |
| 07:50–09:10 | **Flat**, 13021–13026 | The bands still carried the rally: 27–33 pips wide against at most 14, middle band sloping 0.7–1.1 against under 0.5. Consolidation impossible. |
| 08:45 | Flat, at the top of the range | A sell rejection at a level flipped the state to **emerging trend down**, with price *above* a rising 100 EMA (13024 against 13015.6). |
| 09:15–09:50 | Flat, the bands now 6–7 pips | The middle band was still too steep until about 09:35. Then the bands were so narrow that small moves closed outside them ("no close outside for 6 candles" failed). |
| 09:55–10:10 | Flat | Consolidation met at 09:55. A buy rejection at 10:00 flipped the state to emerging trend up. Consolidation met again at 10:05 and 10:10, giving **consolidation at 10:10**. |

**Fading never applied.** The quiet-candle counter never got beyond 9 of the 24 needed: new extremes and level rejections with the trend kept resetting it.

**The underlying behaviour:**
1. Once a real move has widened the bands, a quiet market cannot pass the consolidation reading until the bands have contracted.
2. Level rejections at the edges of the quiet range keep restarting "emerging trend" in alternating directions instead of ending it.

## 3. The four slow grind buys

Slow grind is allowed only in **trend**, in the trend's direction (`ALLOWED_IN`).

| Idea | State with ST on | State check |
|---|---|---|
| 08:15 buy | emerging trend up | **refused** (not a trend) |
| 08:30 buy | emerging trend up | **refused** |
| 09:10 buy | emerging trend down | **refused** (not a trend, and against its direction) |
| 09:25 buy | emerging trend down | **refused** |

None would pass the state check with the approved correction.

## 4. The Bollinger bounce 5m and the range trade

- **Range trade** is allowed only in *ranging*.
- **Bollinger bounce 5m** is allowed only in *trend*, against its direction, or in *possible reversal*.

Neither state occurred in either run during the window, so the restrictions are unchanged:

| Strategy | Ideas refused in the window (UTC) | With ST on |
|---|---|---|
| Bollinger bounce 5m | sells 05:10, 05:45, 06:20, 06:30, 06:40, 06:45, 06:50; buys 07:05, 07:15, 07:20, 07:45; sells 08:05, 08:50, 09:05, 09:50, 09:55 | all still refused |
| Range trade | buys 05:30, 06:05, 07:00, 07:05; sells 08:00, 08:05 | all still refused |

**Were any legitimate?**
- **05:05–07:50:** price was moving, so the "emerging trend" reading was defensible. Blocking range trades and bounce-5m entries then follows the approved table.
- **07:50–10:10:** price sat in a flat range of about 7 pips while the analyser said "emerging trend". By the design's own definition (2.2: flat bands, price between them, no direction), this was a range or consolidation that the analyser did not recognise.
  - The range-trade sells at 08:00 and 08:05 at the top of that range were refused only because of this.
  - So were the bounce-5m ideas from 08:05 to 09:55.
  - I make no judgement on whether those entries would have won.
- **ST leaves these restrictions in place.** Its ST-2 rule could, in other circumstances, keep an emerging trend even longer.

## 5. Range against the later trend

- **The later up trend is recognised in both runs:** "trend up (slow grind)" at 12:55, on the trend proof after the 11:50 breakout.
- **ST adds one change today:** after the 13:20 possible reversal and the 13:35 emerging trend up, it calls **trend up (slow grind) again at 13:45**. Without ST the state stays at emerging trend up.
- **The morning range is not recognised in either run.** The flat 07:50–10:10 period reads as emerging trend in both, and ranging appears in neither.

So the corrected analyser recognises the afternoon's trend a little better, but it does not separate the morning range from a trend: there is no change before 12:55.

## 6. Conclusion

ST-1/ST-2 works as designed on today's candles: identical in the morning, one extra trend call at 13:45. It does **not** correct the prolonged 05:05–10:10 emerging trend. On today's evidence it would not have let the slow grind buys, the range trade or the Bollinger bounce 5m trade that morning.

The cause is in rules ST does not touch:
- an emerging trend can end only in consolidation, and the ranging reading is not checked;
- the consolidation reading cannot pass while the bands still carry the previous move;
- an opposite level rejection restarts an emerging trend instead of ending it.

Whether and how to address those is a design decision for the owner. This note proposes no change.

**Reproduction:** the scripts, run read-only against 9826bb5 in a scratch checkout, are `st_replay.py` (states) and `st_diag.py` (the candle-by-candle trace).
