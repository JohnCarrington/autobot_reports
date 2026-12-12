# Pivot rule and one-way trend proof: build and replay of 11 Dec 2026 (code check)

# Update, 12 Dec 2026: decisions 1 and 2 built (commit 5677682)

**Approved by Johnny on 12 December:**
1. **Pivot crossing:** keep the existing build. Any completed 5-minute close strictly beyond the daily pivot confirms an established emerging trend in that direction. There is no minimum distance and no strong-level requirement, and a close exactly at the pivot does not count.
2. **Restored trend:** after a failed reversal restores the confirmed trend, a further possible reversal needs a fresh 30-pip move from the restoring candle's close.

Decision 1 needed no code change. Decision 2 is built on the same branch `analyser-pivot-trend-20261211`, behind the same switch `ANALYSER_PIVOT_TREND`, which is still off if left out. Nothing is deployed, nothing was restarted and production configuration is unchanged. No other rules, thresholds or filters were added, and no strategy, STP, LSR or Momentum code is touched.

## What decision 2 changes (`analyser/states.py`)

- **The reference is set at the restore** (`_cancel_check`, the D branch). It is the restoring candle's sell close, and the restore reason now ends "a possible reversal now needs a fresh 30-pip up move from this close". The trend's start, direction and extreme are restored unchanged and used for everything else: the trend type, fading, the 100 EMA, the consolidation and ranging exits, reporting, and `start_price` in the market-state history.
- **The fresh move** is the furthest price on the trend's side reached on candles **after** the restoring candle (the highest high for up, the lowest low for down), minus the reference. It is updated in `step()`. As with the existing move, the current candle does not count towards its own check.
- **The 30-pip check:** when the trend is a restored one, `moved` in the possible-reversal check is the fresh move. The reversal reason then says "… pips since the trend was restored at X (ANALYSER_PIVOT_TREND)". Otherwise the check is unchanged.
- **Repeated failures:** each further restore sets a new reference. The reference is cleared by any new emerging trend (including a reversal's trigger) and by any change to a state other than trend or possible reversal. A possible reversal that goes back to the trend keeps it.
- The behaviour is the same for up and down trends.

## Validation

- **Targeted tests:** `tests/technical/test_pivot_trend.py`, 18 tests, 5 of them new:
  - the old move is not reused after a restore;
  - 29.0 pips is not enough and 30.0 is;
  - repeated failed reversals each reset the reference while the original start is kept;
  - the mirror for a trend up;
  - without a restore, the move still counts from the trend's start.

  One existing test's expected reason was updated for the new ending of the restore reason. One new test's expected value was corrected from my own arithmetic slip: the move counts from the emerging trend's start close, 11650, so it is 40.0, not 36.0. That matches the unchanged rule.
- **Both switches off = production:** replaying the whole trading week on the branch gives the live journal's **198 of 198** state changes, reasons included (Sun 21:00 to Fri 21:55).
- **The all-green/all-red trend proof is unchanged:** no line of `proof()` or of the one-way tracking differs from cb65c57, and the 07:10 change is identical in both builds ("every candle since the emerging trend started was green … new high 12923.7 …").
- **Documentation and settings coverage** were checked before the full run: `docs/SETTINGS.md` and the switch description in `config/switches.py` are updated, and `test_settings_documented` passes.
- **Full regression suite:** **3630 passed, 3 skipped, 0 failed** (pre-commit hook, 1 h 29 min 43 s), before commit 5677682 was made. The branch `analyser-pivot-trend-20261211` (cb65c57 + 5677682) is now pushed to the AutoBot repository; neither commit is merged or deployed.

## 11 December again: 08:55, 09:10, 09:30, 09:35

| Time | Previous build (cb65c57) | This build |
|---|---|---|
| **08:55** | emerging trend down cancelled → **trend up restored** | the same, and the **reference is set at the close, 12967.1** ("…the confirmed up trend is restored (ANALYSER_PIVOT_TREND); a possible reversal now needs a fresh 30-pip up move from this close") |
| **09:10** | sell confirmation at London session high 12964.7 / turning low 12971.3 → **possible reversal down**, "after a up move of 53.6 pips", counting from 07:05's 12915.2 | the same confirmation **does not qualify**. The fresh move since 08:55 is the 09:00 high 12968.8 − 12967.1 = **1.7 pips** (< 30), so the state stays **trend up** |
| **09:30** | the reversal's trigger → **emerging trend down** | no reversal is pending, so nothing happens: **trend up** |
| **09:35** | close 12950.2, 0.9 below the pivot, in emerging down → **trend down** | the same close, but the state is trend up and E says the pivot acts only on an active opposing emerging trend: **trend up** |

**Later changes on the day:**
- **Removed:** 09:35 trend down, 09:45 consolidation (100 EMA exit), 09:55 emerging trend up and 10:00 trend up.
- **Trend up now runs without a break from 08:55 to 11:50.** It still ends at 11:50 on the consolidation reading (narrowing bands), `states.py` "ran out of steam", which is unchanged.
- **Sell confirmations in that run did not qualify:** at 10:15, 10:40 and 11:05 the fresh move was 5.3 pips (high 12972.4 at 10:05 − 12967.1). The previous build blocked these too, because that trend counted from 09:55.
- **From 11:50 to 16:00, nothing changes:**
  - 12:45 emerging up, 12:50 trend up (pivot);
  - 13:40 consolidation (100 EMA);
  - 14:10 emerging down, 14:15 trend down (pivot), held to 16:00.
- Because the replay starts at Sunday's open, the earlier days differ too: 227 changes this week with both on, against 233 in the previous build and 189 live up to 16:05 on 11 Dec.

## 11 December 07:00–16:00, every completed 5-minute candle

Sell prices. "vs pivot" is the close minus 12951.1. ◀ marks a state change on that candle. **Bold** marks where this build differs from the previous one.


| UK | O | H | L | C | | vs pivot 12951.1 | live (both off) | previous build cb65c57 | this build |
|---|---|---|---|---|---|---|---|---|---|
| 07:00 | 12907.1 | 12913.6 | 12907.1 | 12909.8 | G | −41.3 | consolidation | consolidation | consolidation |
| 07:05 | 12909.6 | 12916.6 | 12907.6 | 12915.2 | G | −35.9 | emerging up ◀ | emerging up ◀ | emerging up ◀ |
| 07:10 | 12915.5 | 12923.7 | 12915.2 | 12920.7 | G | −30.4 | emerging up | trend up (slow grind) ◀ | trend up (slow grind) ◀ |
| 07:15 | 12920.4 | 12922.8 | 12919.6 | 12921.1 | G | −30.0 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 07:20 | 12921 | 12924.6 | 12920.6 | 12924.2 | G | −26.9 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 07:25 | 12924.3 | 12928.3 | 12924.3 | 12927.8 | G | −23.3 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 07:30 | 12927.9 | 12933.6 | 12927.8 | 12933.4 | G | −17.7 | emerging up | trend up (strong push) ◀ | trend up (strong push) ◀ |
| 07:35 | 12933.3 | 12939 | 12932.9 | 12937.3 | G | −13.8 | emerging up | trend up (strong push) | trend up (strong push) |
| 07:40 | 12938 | 12946.9 | 12937.6 | 12944 | G | −7.1 | emerging up | trend up (strong push) | trend up (strong push) |
| 07:45 | 12944.1 | 12950.6 | 12943.3 | 12948.8 | G | −2.3 | emerging up | trend up (strong push) | trend up (strong push) |
| 07:50 | 12948.6 | 12951 | 12939.7 | 12944.4 | R | −6.7 | emerging up | trend up (strong push) | trend up (strong push) |
| 07:55 | 12943.6 | 12944.2 | 12939.3 | 12942.8 | R | −8.3 | consolidation ◀ | trend up (strong push) | trend up (strong push) |
| 08:00 | 12942.9 | 12946.9 | 12939.6 | 12940.5 | R | −10.6 | consolidation | trend up (strong push) | trend up (strong push) |
| 08:05 | 12940.4 | 12942.3 | 12936.5 | 12941.3 | G | −9.8 | consolidation | trend up (slow grind) ◀ | trend up (slow grind) ◀ |
| 08:10 | 12941.4 | 12945.1 | 12940.4 | 12943.6 | G | −7.5 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:15 | 12944.1 | 12945.4 | 12940.3 | 12944.7 | G | −6.4 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:20 | 12944.9 | 12948.4 | 12944.6 | 12947.7 | G | −3.4 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:25 | 12947.4 | 12962.6 | 12946.8 | 12956.3 | G | +5.2 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:30 | 12956 | 12962.5 | 12954.6 | 12961.1 | G | +10.0 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:35 | 12961 | 12964.7 | 12959 | 12959.8 | R | +8.7 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 08:40 | 12959.6 | 12960.1 | 12954.7 | 12956.1 | R | +5.0 | consolidation | poss. reversal down ◀ | poss. reversal down ◀ |
| 08:45 | 12956 | 12961.3 | 12954.2 | 12960.5 | G | +9.4 | consolidation | emerging down ◀ | emerging down ◀ |
| 08:50 | 12960.3 | 12963.6 | 12960.1 | 12962.8 | G | +11.7 | consolidation | emerging down | emerging down |
| 08:55 | 12963.1 | 12968.7 | 12961.8 | 12967.1 | G | +16.0 | consolidation | trend up (slow grind) ◀ | trend up (slow grind) ◀ |
| 09:00 | 12966.9 | 12968.8 | 12963.2 | 12965.5 | R | +14.4 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 09:05 | 12965.3 | 12966.5 | 12962.1 | 12965.8 | G | +14.7 | consolidation | trend up (slow grind) | trend up (slow grind) |
| 09:10 | 12965.7 | 12967.1 | 12959.6 | 12959.9 | R | +8.8 | consolidation | poss. reversal down ◀ | **trend up (slow grind)** |
| 09:15 | 12960.2 | 12966.5 | 12959.8 | 12964.3 | G | +13.2 | consolidation | poss. reversal down | **trend up (slow grind)** |
| 09:20 | 12964.2 | 12967.6 | 12962.8 | 12965.8 | G | +14.7 | consolidation | poss. reversal down | **trend up (slow grind)** |
| 09:25 | 12965.7 | 12968.2 | 12964.5 | 12965.7 | - | +14.6 | consolidation | poss. reversal down | **trend up (slow grind)** |
| 09:30 | 12965.6 | 12967.5 | 12955.5 | 12956.9 | R | +5.8 | consolidation | emerging down ◀ | **trend up (slow grind)** |
| 09:35 | 12957 | 12958.1 | 12947.6 | 12950.2 | R | −0.9 | consolidation | trend down (slow grind) ◀ | **trend up (slow grind)** |
| 09:40 | 12950.1 | 12956.5 | 12948.4 | 12955.9 | G | +4.8 | consolidation | trend down (slow grind) | **trend up (slow grind)** |
| 09:45 | 12955.7 | 12959.4 | 12954.8 | 12955.7 | - | +4.6 | consolidation | consolidation ◀ | **trend up (slow grind)** |
| 09:50 | 12955.6 | 12958.2 | 12954.6 | 12955.7 | G | +4.6 | consolidation | consolidation | **trend up (slow grind)** |
| 09:55 | 12956.1 | 12963.6 | 12954.2 | 12962.9 | G | +11.8 | emerging up ◀ | emerging up ◀ | **trend up (slow grind)** |
| 10:00 | 12962.8 | 12970.4 | 12960.9 | 12967.6 | G | +16.5 | emerging up | trend up (slow grind) ◀ | **trend up (slow grind)** |
| 10:05 | 12967.5 | 12972.4 | 12967.4 | 12968.9 | G | +17.8 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:10 | 12969 | 12969.9 | 12963.9 | 12964.5 | R | +13.4 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:15 | 12963.9 | 12965.7 | 12961.4 | 12961.4 | R | +10.3 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:20 | 12961.5 | 12961.8 | 12955.1 | 12957.1 | R | +6.0 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:25 | 12957 | 12963.5 | 12956.3 | 12961.4 | G | +10.3 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:30 | 12961.7 | 12967.2 | 12961.6 | 12965.2 | G | +14.1 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:35 | 12965.3 | 12968.7 | 12963.4 | 12965.2 | R | +14.1 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:40 | 12965.1 | 12965.5 | 12962.2 | 12962.5 | R | +11.4 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:45 | 12962.6 | 12963.9 | 12954.4 | 12954.9 | R | +3.8 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:50 | 12955.2 | 12957.7 | 12953.7 | 12957.5 | G | +6.4 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 10:55 | 12957.6 | 12961.8 | 12955.3 | 12956.1 | R | +5.0 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:00 | 12956.4 | 12957.8 | 12955.2 | 12957.6 | G | +6.5 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:05 | 12957.8 | 12958.5 | 12949.4 | 12952.4 | R | +1.3 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:10 | 12952.5 | 12952.5 | 12949.9 | 12950.6 | R | −0.5 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:15 | 12950.5 | 12957.6 | 12950.5 | 12957.5 | G | +6.4 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:20 | 12957.6 | 12958.5 | 12955.8 | 12956 | R | +4.9 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:25 | 12956.1 | 12959.9 | 12956.1 | 12957.3 | G | +6.2 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:30 | 12957.6 | 12959.1 | 12955.4 | 12956.2 | R | +5.1 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:35 | 12956.3 | 12957.7 | 12954.9 | 12957.7 | G | +6.6 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:40 | 12958.2 | 12959.6 | 12956.2 | 12958.9 | G | +7.8 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:45 | 12959 | 12961.5 | 12955.6 | 12956.2 | R | +5.1 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 11:50 | 12957 | 12960.9 | 12956.1 | 12957.9 | G | +6.8 | consolidation ◀ | consolidation ◀ | consolidation ◀ |
| 11:55 | 12958.2 | 12959.7 | 12955.8 | 12955.9 | R | +4.8 | consolidation | consolidation | consolidation |
| 12:00 | 12956 | 12957.6 | 12952.8 | 12956.3 | G | +5.2 | consolidation | consolidation | consolidation |
| 12:05 | 12956.4 | 12961.4 | 12954.9 | 12959.5 | G | +8.4 | consolidation | consolidation | consolidation |
| 12:10 | 12959.3 | 12961 | 12957.9 | 12958 | R | +6.9 | consolidation | consolidation | consolidation |
| 12:15 | 12958.1 | 12962.4 | 12956 | 12962.4 | G | +11.3 | consolidation | consolidation | consolidation |
| 12:20 | 12962.6 | 12962.9 | 12957.8 | 12958.9 | R | +7.8 | consolidation | consolidation | consolidation |
| 12:25 | 12959 | 12959.4 | 12955.5 | 12955.7 | R | +4.6 | consolidation | consolidation | consolidation |
| 12:30 | 12955.6 | 12958.6 | 12955.3 | 12955.7 | G | +4.6 | consolidation | consolidation | consolidation |
| 12:35 | 12955.2 | 12955.5 | 12952.2 | 12955 | R | +3.9 | consolidation | consolidation | consolidation |
| 12:40 | 12955.1 | 12956 | 12954 | 12955.2 | G | +4.1 | consolidation | consolidation | consolidation |
| 12:45 | 12955.3 | 12960.1 | 12955.2 | 12959.3 | G | +8.2 | emerging up ◀ | emerging up ◀ | emerging up ◀ |
| 12:50 | 12959.4 | 12963.1 | 12959.2 | 12962.2 | G | +11.1 | emerging up | trend up (slow grind) ◀ | trend up (slow grind) ◀ |
| 12:55 | 12962.1 | 12965.3 | 12960.7 | 12964.2 | G | +13.1 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:00 | 12964.1 | 12964.4 | 12958.7 | 12960 | R | +8.9 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:05 | 12959.7 | 12961.2 | 12955.6 | 12955.7 | R | +4.6 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:10 | 12955.8 | 12956.5 | 12952.1 | 12952.5 | R | +1.4 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:15 | 12952.3 | 12953.3 | 12950.1 | 12952.1 | R | +1.0 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:20 | 12952.2 | 12953.7 | 12948.8 | 12949.5 | R | −1.6 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:25 | 12949.4 | 12953.1 | 12949.2 | 12952.3 | G | +1.2 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:30 | 12952.5 | 12953.2 | 12947.4 | 12948.3 | R | −2.8 | emerging up | trend up (slow grind) | trend up (slow grind) |
| 13:35 | 12947.7 | 12948.8 | 12943.9 | 12945.2 | R | −5.9 | emerging down ◀ | trend up (slow grind) | trend up (slow grind) |
| 13:40 | 12946.6 | 12947.8 | 12944.8 | 12946.1 | R | −5.0 | emerging down | consolidation ◀ | consolidation ◀ |
| 13:45 | 12946 | 12949.7 | 12944.4 | 12947.4 | G | −3.7 | emerging down | consolidation | consolidation |
| 13:50 | 12947.5 | 12948.6 | 12944.8 | 12946.1 | R | −5.0 | emerging down | consolidation | consolidation |
| 13:55 | 12946.2 | 12948.3 | 12943.6 | 12944.6 | R | −6.5 | emerging down | consolidation | consolidation |
| 14:00 | 12945 | 12945.2 | 12940.5 | 12941.1 | R | −10.0 | emerging down | consolidation | consolidation |
| 14:05 | 12941.2 | 12943.8 | 12939.9 | 12940.7 | R | −10.4 | emerging down | consolidation | consolidation |
| 14:10 | 12940.8 | 12945 | 12939.1 | 12939.7 | R | −11.4 | emerging down | emerging down ◀ | emerging down ◀ |
| 14:15 | 12939.6 | 12947.4 | 12939.6 | 12945 | G | −6.1 | emerging down | trend down (slow grind) ◀ | trend down (slow grind) ◀ |
| 14:20 | 12945.3 | 12946.3 | 12939.3 | 12940.3 | R | −10.8 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:25 | 12940.4 | 12942.4 | 12938 | 12940.8 | G | −10.3 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:30 | 12941 | 12943.7 | 12937 | 12938.7 | R | −12.4 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:35 | 12938.8 | 12940 | 12935.4 | 12936.3 | R | −14.8 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:40 | 12936.1 | 12937.4 | 12933.1 | 12933.2 | R | −17.9 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:45 | 12933.3 | 12933.6 | 12926.7 | 12930.6 | R | −20.5 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:50 | 12930.5 | 12931.4 | 12925.8 | 12925.9 | R | −25.2 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 14:55 | 12925.1 | 12926.1 | 12919 | 12919.3 | R | −31.8 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:00 | 12919.4 | 12928.3 | 12917.2 | 12924.6 | G | −26.5 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:05 | 12924.9 | 12925.4 | 12919.9 | 12924.1 | R | −27.0 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:10 | 12924 | 12926.6 | 12921.5 | 12925.7 | G | −25.4 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:15 | 12925.6 | 12926.3 | 12919.1 | 12920.3 | R | −30.8 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:20 | 12921 | 12924.6 | 12918.3 | 12924.3 | G | −26.8 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:25 | 12924.6 | 12930.7 | 12923.9 | 12929.1 | G | −22.0 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:30 | 12929 | 12935.5 | 12929 | 12933.9 | G | −17.2 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:35 | 12934 | 12934.3 | 12930.4 | 12932.1 | R | −19.0 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:40 | 12932 | 12932 | 12929 | 12930.8 | R | −20.3 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:45 | 12930.9 | 12932.9 | 12927.9 | 12928.8 | R | −22.3 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:50 | 12928.9 | 12930.4 | 12924.3 | 12926.6 | R | −24.5 | emerging down | trend down (slow grind) | trend down (slow grind) |
| 15:55 | 12927.4 | 12928.9 | 12922.8 | 12924.2 | R | −26.9 | emerging down | trend down (slow grind) | trend down (slow grind) |

---

# Original report, 11 Dec 2026 (cb65c57)

Johnny's answers A–F of 11 December, after `morning_trend_up_20261211.md`. **Built offline behind two new switches, both off if left out. Nothing deployed, no restart, no `.env` change, no IG call.** Branch `analyser-pivot-trend-20261211` (worktree `/home/autobot/worktrees/analyser-pivot-trend`), off the live code 810ce30. Committed locally as autobot (cb65c57), not pushed. The replays turn the switches on **in memory only**, in an offline process (`StateTracker(record=False)` writes nothing; nice 19, 1.5 GB memory cap, 5-minute timeout). This is a code check, not a performance test. Prices are sell (bid), as Johnny asked in B; all times are UK (= UTC today). The daily pivot is 12951.1.

## What was built

| Switch | Fix | What it does |
|---|---|---|
| `ANALYSER_PIVOT_TREND` | 5, with A, B, D, E | **A/B:** while an emerging trend down is active, a later completed 5-minute close strictly below the daily pivot makes it "trend down". The candle that starts the emerging trend never does, and a close exactly at the pivot changes nothing. Mirror for up. No other condition. **D:** when a possible reversal interrupts a confirmed trend up and triggers an emerging trend down, the trend up is kept. If that emerging trend down is then **cancelled** (by its existing cancel rule) before a qualifying pivot close, "trend up" is restored with its old start and extreme, instead of the fall back to consolidation or ranging. Fading, the consolidation reading and a replacing rejection behave as before. Mirror for a trend down. **E:** the pivot does nothing anywhere else (trend, possible reversal, consolidation, ranging). The flip opens no trade itself. |
| `ANALYSER_TREND_PROOF_ONE_WAY` | 6 | The trend proof's "a bounce failed on an earlier candle" may instead be: **every completed 5-minute candle from the one that started the emerging trend up to and including the new-high candle is green** (red for down). Every other proof condition is still needed. The existing pullback path is unchanged. |

Code (`analyser/states.py` on the branch):

- `step()` takes the pivot: `:334-336`. The caller passes the levels' pivot, the same levels the rejection watcher uses at that candle (`analyser/market_state.py:171-172`).
- One-way run kept per candle: `:340-342`. The starting candle sets it (`_start_emerging`, `:640`).
- Proof accepts the one-way run: `:273-280`, reason text `:295-297`.
- A/B, the pivot flip, checked first for an active emerging trend: `:424-433`.
- D, the trend kept at the trigger: `:388-400`; the old trend's start and extreme remembered at the possible reversal: `:447`; restored on cancel: `:612-624`. Any other state change forgets it (`_change`, `:211`).
- Switches: `config/switches.py` (both default `off`), `.env.example`.

Tests: `tests/technical/test_pivot_trend.py`, 13 tests: switches off if left out; A/B flip, not on the starting candle, not at exactly the pivot, mirror, off; E; D restore, pivot close instead, off; one-way, spoiled by a starting or later counter-coloured candle, rest of proof needed, off. Results: **full suite 3625 passed, 3 skipped** (the pre-commit run of commit cb65c57, 1 h 43 min). The first full run found one failure, `test_every_setting_is_described_in_settings_doc` (the two switches were not in `docs/SETTINGS.md`); they are now described there.

**Switches off = live, checked.** Replaying the week on the branch with both off gives the same 189 state changes as the live journal, reasons included (`state_changes.jsonl`: 187 rows since Sun 22:00 plus the 21:00 and 21:40 rows at the open).

**Both on changes earlier days too.** The machine replays from Sunday's open: 233 changes this week instead of 189, from Thu 10 Dec 11:25 on. Today's 07:00 state is the same as live: consolidation.

## F. 11 December 07:00–16:00, every completed 5-minute candle

"vs pivot" is the sell close minus 12951.1. ◀ marks a state change on that candle. **Bold** in the last column = differs from live.

| UK | O | H | L | C | | vs pivot 12951.1 | live (both off) | both switches on |
|---|---|---|---|---|---|---|---|---|
| 07:00 | 12907.1 | 12913.6 | 12907.1 | 12909.8 | G | −41.3 | consolidation | consolidation |
| 07:05 | 12909.6 | 12916.6 | 12907.6 | 12915.2 | G | −35.9 | emerging up **◀** | emerging up **◀** |
| 07:10 | 12915.5 | 12923.7 | 12915.2 | 12920.7 | G | −30.4 | emerging up | **trend up (slow grind)** ◀ |
| 07:15 | 12920.4 | 12922.8 | 12919.6 | 12921.1 | G | −30.0 | emerging up | **trend up (slow grind)** |
| 07:20 | 12921 | 12924.6 | 12920.6 | 12924.2 | G | −26.9 | emerging up | **trend up (slow grind)** |
| 07:25 | 12924.3 | 12928.3 | 12924.3 | 12927.8 | G | −23.3 | emerging up | **trend up (slow grind)** |
| 07:30 | 12927.9 | 12933.6 | 12927.8 | 12933.4 | G | −17.7 | emerging up | **trend up (strong push)** ◀ |
| 07:35 | 12933.3 | 12939 | 12932.9 | 12937.3 | G | −13.8 | emerging up | **trend up (strong push)** |
| 07:40 | 12938 | 12946.9 | 12937.6 | 12944 | G | −7.1 | emerging up | **trend up (strong push)** |
| 07:45 | 12944.1 | 12950.6 | 12943.3 | 12948.8 | G | −2.3 | emerging up | **trend up (strong push)** |
| 07:50 | 12948.6 | 12951 | 12939.7 | 12944.4 | R | −6.7 | emerging up | **trend up (strong push)** |
| 07:55 | 12943.6 | 12944.2 | 12939.3 | 12942.8 | R | −8.3 | consolidation **◀** | **trend up (strong push)** |
| 08:00 | 12942.9 | 12946.9 | 12939.6 | 12940.5 | R | −10.6 | consolidation | **trend up (strong push)** |
| 08:05 | 12940.4 | 12942.3 | 12936.5 | 12941.3 | G | −9.8 | consolidation | **trend up (slow grind)** ◀ |
| 08:10 | 12941.4 | 12945.1 | 12940.4 | 12943.6 | G | −7.5 | consolidation | **trend up (slow grind)** |
| 08:15 | 12944.1 | 12945.4 | 12940.3 | 12944.7 | G | −6.4 | consolidation | **trend up (slow grind)** |
| 08:20 | 12944.9 | 12948.4 | 12944.6 | 12947.7 | G | −3.4 | consolidation | **trend up (slow grind)** |
| 08:25 | 12947.4 | 12962.6 | 12946.8 | 12956.3 | G | +5.2 | consolidation | **trend up (slow grind)** |
| 08:30 | 12956 | 12962.5 | 12954.6 | 12961.1 | G | +10.0 | consolidation | **trend up (slow grind)** |
| 08:35 | 12961 | 12964.7 | 12959 | 12959.8 | R | +8.7 | consolidation | **trend up (slow grind)** |
| 08:40 | 12959.6 | 12960.1 | 12954.7 | 12956.1 | R | +5.0 | consolidation | **poss. reversal down** ◀ |
| 08:45 | 12956 | 12961.3 | 12954.2 | 12960.5 | G | +9.4 | consolidation | **emerging down** ◀ |
| 08:50 | 12960.3 | 12963.6 | 12960.1 | 12962.8 | G | +11.7 | consolidation | **emerging down** |
| 08:55 | 12963.1 | 12968.7 | 12961.8 | 12967.1 | G | +16.0 | consolidation | **trend up (slow grind)** ◀ |
| 09:00 | 12966.9 | 12968.8 | 12963.2 | 12965.5 | R | +14.4 | consolidation | **trend up (slow grind)** |
| 09:05 | 12965.3 | 12966.5 | 12962.1 | 12965.8 | G | +14.7 | consolidation | **trend up (slow grind)** |
| 09:10 | 12965.7 | 12967.1 | 12959.6 | 12959.9 | R | +8.8 | consolidation | **poss. reversal down** ◀ |
| 09:15 | 12960.2 | 12966.5 | 12959.8 | 12964.3 | G | +13.2 | consolidation | **poss. reversal down** |
| 09:20 | 12964.2 | 12967.6 | 12962.8 | 12965.8 | G | +14.7 | consolidation | **poss. reversal down** |
| 09:25 | 12965.7 | 12968.2 | 12964.5 | 12965.7 | - | +14.6 | consolidation | **poss. reversal down** |
| 09:30 | 12965.6 | 12967.5 | 12955.5 | 12956.9 | R | +5.8 | consolidation | **emerging down** ◀ |
| 09:35 | 12957 | 12958.1 | 12947.6 | 12950.2 | R | −0.9 | consolidation | **trend down (slow grind)** ◀ |
| 09:40 | 12950.1 | 12956.5 | 12948.4 | 12955.9 | G | +4.8 | consolidation | **trend down (slow grind)** |
| 09:45 | 12955.7 | 12959.4 | 12954.8 | 12955.7 | - | +4.6 | consolidation | consolidation **◀** |
| 09:50 | 12955.6 | 12958.2 | 12954.6 | 12955.7 | G | +4.6 | consolidation | consolidation |
| 09:55 | 12956.1 | 12963.6 | 12954.2 | 12962.9 | G | +11.8 | emerging up **◀** | emerging up **◀** |
| 10:00 | 12962.8 | 12970.4 | 12960.9 | 12967.6 | G | +16.5 | emerging up | **trend up (slow grind)** ◀ |
| 10:05 | 12967.5 | 12972.4 | 12967.4 | 12968.9 | G | +17.8 | emerging up | **trend up (slow grind)** |
| 10:10 | 12969 | 12969.9 | 12963.9 | 12964.5 | R | +13.4 | emerging up | **trend up (slow grind)** |
| 10:15 | 12963.9 | 12965.7 | 12961.4 | 12961.4 | R | +10.3 | emerging up | **trend up (slow grind)** |
| 10:20 | 12961.5 | 12961.8 | 12955.1 | 12957.1 | R | +6.0 | emerging up | **trend up (slow grind)** |
| 10:25 | 12957 | 12963.5 | 12956.3 | 12961.4 | G | +10.3 | emerging up | **trend up (slow grind)** |
| 10:30 | 12961.7 | 12967.2 | 12961.6 | 12965.2 | G | +14.1 | emerging up | **trend up (slow grind)** |
| 10:35 | 12965.3 | 12968.7 | 12963.4 | 12965.2 | R | +14.1 | emerging up | **trend up (slow grind)** |
| 10:40 | 12965.1 | 12965.5 | 12962.2 | 12962.5 | R | +11.4 | emerging up | **trend up (slow grind)** |
| 10:45 | 12962.6 | 12963.9 | 12954.4 | 12954.9 | R | +3.8 | emerging up | **trend up (slow grind)** |
| 10:50 | 12955.2 | 12957.7 | 12953.7 | 12957.5 | G | +6.4 | emerging up | **trend up (slow grind)** |
| 10:55 | 12957.6 | 12961.8 | 12955.3 | 12956.1 | R | +5.0 | emerging up | **trend up (slow grind)** |
| 11:00 | 12956.4 | 12957.8 | 12955.2 | 12957.6 | G | +6.5 | emerging up | **trend up (slow grind)** |
| 11:05 | 12957.8 | 12958.5 | 12949.4 | 12952.4 | R | +1.3 | emerging up | **trend up (slow grind)** |
| 11:10 | 12952.5 | 12952.5 | 12949.9 | 12950.6 | R | −0.5 | emerging up | **trend up (slow grind)** |
| 11:15 | 12950.5 | 12957.6 | 12950.5 | 12957.5 | G | +6.4 | emerging up | **trend up (slow grind)** |
| 11:20 | 12957.6 | 12958.5 | 12955.8 | 12956 | R | +4.9 | emerging up | **trend up (slow grind)** |
| 11:25 | 12956.1 | 12959.9 | 12956.1 | 12957.3 | G | +6.2 | emerging up | **trend up (slow grind)** |
| 11:30 | 12957.6 | 12959.1 | 12955.4 | 12956.2 | R | +5.1 | emerging up | **trend up (slow grind)** |
| 11:35 | 12956.3 | 12957.7 | 12954.9 | 12957.7 | G | +6.6 | emerging up | **trend up (slow grind)** |
| 11:40 | 12958.2 | 12959.6 | 12956.2 | 12958.9 | G | +7.8 | emerging up | **trend up (slow grind)** |
| 11:45 | 12959 | 12961.5 | 12955.6 | 12956.2 | R | +5.1 | emerging up | **trend up (slow grind)** |
| 11:50 | 12957 | 12960.9 | 12956.1 | 12957.9 | G | +6.8 | consolidation **◀** | consolidation **◀** |
| 11:55 | 12958.2 | 12959.7 | 12955.8 | 12955.9 | R | +4.8 | consolidation | consolidation |
| 12:00 | 12956 | 12957.6 | 12952.8 | 12956.3 | G | +5.2 | consolidation | consolidation |
| 12:05 | 12956.4 | 12961.4 | 12954.9 | 12959.5 | G | +8.4 | consolidation | consolidation |
| 12:10 | 12959.3 | 12961 | 12957.9 | 12958 | R | +6.9 | consolidation | consolidation |
| 12:15 | 12958.1 | 12962.4 | 12956 | 12962.4 | G | +11.3 | consolidation | consolidation |
| 12:20 | 12962.6 | 12962.9 | 12957.8 | 12958.9 | R | +7.8 | consolidation | consolidation |
| 12:25 | 12959 | 12959.4 | 12955.5 | 12955.7 | R | +4.6 | consolidation | consolidation |
| 12:30 | 12955.6 | 12958.6 | 12955.3 | 12955.7 | G | +4.6 | consolidation | consolidation |
| 12:35 | 12955.2 | 12955.5 | 12952.2 | 12955 | R | +3.9 | consolidation | consolidation |
| 12:40 | 12955.1 | 12956 | 12954 | 12955.2 | G | +4.1 | consolidation | consolidation |
| 12:45 | 12955.3 | 12960.1 | 12955.2 | 12959.3 | G | +8.2 | emerging up **◀** | emerging up **◀** |
| 12:50 | 12959.4 | 12963.1 | 12959.2 | 12962.2 | G | +11.1 | emerging up | **trend up (slow grind)** ◀ |
| 12:55 | 12962.1 | 12965.3 | 12960.7 | 12964.2 | G | +13.1 | emerging up | **trend up (slow grind)** |
| 13:00 | 12964.1 | 12964.4 | 12958.7 | 12960 | R | +8.9 | emerging up | **trend up (slow grind)** |
| 13:05 | 12959.7 | 12961.2 | 12955.6 | 12955.7 | R | +4.6 | emerging up | **trend up (slow grind)** |
| 13:10 | 12955.8 | 12956.5 | 12952.1 | 12952.5 | R | +1.4 | emerging up | **trend up (slow grind)** |
| 13:15 | 12952.3 | 12953.3 | 12950.1 | 12952.1 | R | +1.0 | emerging up | **trend up (slow grind)** |
| 13:20 | 12952.2 | 12953.7 | 12948.8 | 12949.5 | R | −1.6 | emerging up | **trend up (slow grind)** |
| 13:25 | 12949.4 | 12953.1 | 12949.2 | 12952.3 | G | +1.2 | emerging up | **trend up (slow grind)** |
| 13:30 | 12952.5 | 12953.2 | 12947.4 | 12948.3 | R | −2.8 | emerging up | **trend up (slow grind)** |
| 13:35 | 12947.7 | 12948.8 | 12943.9 | 12945.2 | R | −5.9 | emerging down **◀** | **trend up (slow grind)** |
| 13:40 | 12946.6 | 12947.8 | 12944.8 | 12946.1 | R | −5.0 | emerging down | **consolidation** ◀ |
| 13:45 | 12946 | 12949.7 | 12944.4 | 12947.4 | G | −3.7 | emerging down | **consolidation** |
| 13:50 | 12947.5 | 12948.6 | 12944.8 | 12946.1 | R | −5.0 | emerging down | **consolidation** |
| 13:55 | 12946.2 | 12948.3 | 12943.6 | 12944.6 | R | −6.5 | emerging down | **consolidation** |
| 14:00 | 12945 | 12945.2 | 12940.5 | 12941.1 | R | −10.0 | emerging down | **consolidation** |
| 14:05 | 12941.2 | 12943.8 | 12939.9 | 12940.7 | R | −10.4 | emerging down | **consolidation** |
| 14:10 | 12940.8 | 12945 | 12939.1 | 12939.7 | R | −11.4 | emerging down | emerging down **◀** |
| 14:15 | 12939.6 | 12947.4 | 12939.6 | 12945 | G | −6.1 | emerging down | **trend down (slow grind)** ◀ |
| 14:20 | 12945.3 | 12946.3 | 12939.3 | 12940.3 | R | −10.8 | emerging down | **trend down (slow grind)** |
| 14:25 | 12940.4 | 12942.4 | 12938 | 12940.8 | G | −10.3 | emerging down | **trend down (slow grind)** |
| 14:30 | 12941 | 12943.7 | 12937 | 12938.7 | R | −12.4 | emerging down | **trend down (slow grind)** |
| 14:35 | 12938.8 | 12940 | 12935.4 | 12936.3 | R | −14.8 | emerging down | **trend down (slow grind)** |
| 14:40 | 12936.1 | 12937.4 | 12933.1 | 12933.2 | R | −17.9 | emerging down | **trend down (slow grind)** |
| 14:45 | 12933.3 | 12933.6 | 12926.7 | 12930.6 | R | −20.5 | emerging down | **trend down (slow grind)** |
| 14:50 | 12930.5 | 12931.4 | 12925.8 | 12925.9 | R | −25.2 | emerging down | **trend down (slow grind)** |
| 14:55 | 12925.1 | 12926.1 | 12919 | 12919.3 | R | −31.8 | emerging down | **trend down (slow grind)** |
| 15:00 | 12919.4 | 12928.3 | 12917.2 | 12924.6 | G | −26.5 | emerging down | **trend down (slow grind)** |
| 15:05 | 12924.9 | 12925.4 | 12919.9 | 12924.1 | R | −27.0 | emerging down | **trend down (slow grind)** |
| 15:10 | 12924 | 12926.6 | 12921.5 | 12925.7 | G | −25.4 | emerging down | **trend down (slow grind)** |
| 15:15 | 12925.6 | 12926.3 | 12919.1 | 12920.3 | R | −30.8 | emerging down | **trend down (slow grind)** |
| 15:20 | 12921 | 12924.6 | 12918.3 | 12924.3 | G | −26.8 | emerging down | **trend down (slow grind)** |
| 15:25 | 12924.6 | 12930.7 | 12923.9 | 12929.1 | G | −22.0 | emerging down | **trend down (slow grind)** |
| 15:30 | 12929 | 12935.5 | 12929 | 12933.9 | G | −17.2 | emerging down | **trend down (slow grind)** |
| 15:35 | 12934 | 12934.3 | 12930.4 | 12932.1 | R | −19.0 | emerging down | **trend down (slow grind)** |
| 15:40 | 12932 | 12932 | 12929 | 12930.8 | R | −20.3 | emerging down | **trend down (slow grind)** |
| 15:45 | 12930.9 | 12932.9 | 12927.9 | 12928.8 | R | −22.3 | emerging down | **trend down (slow grind)** |
| 15:50 | 12928.9 | 12930.4 | 12924.3 | 12926.6 | R | −24.5 | emerging down | **trend down (slow grind)** |
| 15:55 | 12927.4 | 12928.9 | 12922.8 | 12924.2 | R | −26.9 | emerging down | **trend down (slow grind)** |

## The times Johnny asked to see

| What | Live (both off) | Both switches on | Rule |
|---|---|---|---|
| Morning trend up | never ("emerging up" 07:05, consolidation 07:55–09:55) | **emerging up 07:05 → trend up 07:10** | one-way proof, `states.py:273-280`. 07:05 and 07:10 both green; every other proof condition passed: "new high 12923.7 on the upper band 12917.1; EMAs 7/13/21 stacked up for 25 candles, close 12920.7 above them and the 100 EMA 12911.0; band sloping 0.8 pips/candle" |
| 08:40 reversal | — (not in trend) | **possible reversal down 08:40** ("rejection at a level (turning_low 12956.7, turning_low 12960.3, london_session_high 12962.6) confirmed after a up move of 49.5 pips"), **emerging down 08:45** ("price went below 12954.7"), **trend up restored 08:55** ("2 closes in a row back above the london_session_high 12962.6 it was rejected at (last 12967.1); the confirmed up trend is restored (ANALYSER_PIVOT_TREND)") | possible reversal `:440-450` (unchanged); D restore `:612-624`. No close below the pivot came in between (08:45 +9.4, 08:50 +11.7) |
| Afternoon emerging down | 13:35 (strong rejection at round 12950 / pivot replaced the emerging up) | **14:10** ("rejected at a level: closed 12939.7 below the reversal low 12940.5", round 12950 / pivot) | start from consolidation `:513-514` (unchanged) |
| Afternoon confirmed down | never (emerging down to 16:00) | **14:15** ("closed 12945.0 below the daily pivot 12951.1 in an emerging down trend"), held to 16:00 | A/B `:424-433` |

### The 13:05 rejection does not qualify as emerging trend down, in either replay

The 13:05 event is "confirmation sell #684 | closed 12955.7 below the reversal low 12958.7; trigger at below 12955.6 | pierced ['upper Bollinger band 12963.0', 'new_york_session_high 12963.1'] | strong []".

- **Live (state emerging trend up since 12:45):** blocked by `states.py:434-439`. Only a rejection at a **strong** level (`important_rejection`, `:376-382`: pivot, R1–R3, S1–S3, round numbers 00/50, previous day high/low, or a turning level lined up with one) may replace an emerging trend. Neither the band nor the New York session high is strong. The possible-reversal path `:440-450` also blocks it: the up move since 12:45 was 6.0 pips, under `min_trend_move_pips` 30.
- **Both on (state trend up since 12:50):** blocked by `:444`, `moved >= self.s.possible_reversal.min_trend_move_pips`. The trend up started at 12959.3 (12:45) with its high at 12965.3, so it had moved 6.0 pips, not 30. (The replacing rule `:434-439` applies only in an emerging trend.)
- The **13:35** rejection at round 12950 / pivot 12951.1 / turning low 12951.5 *is* strong. In the live state, emerging up, it replaced it with emerging down. In the both-on state, trend up, it could not (`:444`, still 6.0 pips moved), so the trend up ended at 13:40 on the 100 EMA instead (below), and emerging down came at 14:10.

Johnny's "3 red candles out of consolidation" has no rule in the code. 13:00–13:15 were four red candles, but the state then was emerging up (live) or trend up (both on), not consolidation.

## Other rules that end "trend up" between 09:30 and 13:30 (both on), as they stand

These rules are unchanged by the build. Line numbers are on the branch; the same code on live is `:383-393`, `:408-414`, `:422-442`.

| Time | What happened | Rule, file and line |
|---|---|---|
| 09:10 | **trend up → possible reversal down**: "rejection at a level (london_session_high 12964.7, turning_low 12971.3) confirmed after a up move of 53.6 pips: closed 12959.9 below the reversal low 12963.2; trigger at below 12959.6". The restored trend kept its 07:05 start (12915.2), so the move was over 30 pips. No strong level. | possible reversal from a trend on any non-band level: `analyser/states.py:440-450` (`at = self._levels_of(stp)`, `:443`; `moved >= …min_trend_move_pips`, `:444`) |
| 09:30 | possible reversal → **emerging trend down**: "price went below 12959.6 (during this candle)" (low 12955.5, close 12956.9) | the reversal trigger: `:387-400` |
| 09:35 | **emerging down → trend down**: "closed 12950.2 below the daily pivot 12951.1" (−0.9). By B this counts | A/B: `:424-433` |
| 09:45 | trend down → consolidation: "price closed back above the 100 EMA 12930.2 for 2 candles" (09:40 12955.9, 09:45 12955.7) | the 100 EMA exit with persistence: `:482-489`, `_persist` `:502` |
| 09:55 → 10:00 | emerging up (strong rejection at round 12950 / pivot) → **trend up** "closed 12967.6 above the daily pivot" | `:513-514`, then A/B `:424-433` |
| 10:15, 10:40, 11:05 | sell confirmations at turning lows / London session high in trend up. **Did not end it**, because the trend from 09:55 (start 12962.9) had moved under 30 pips | would be `:440-450`; blocked by `:444` |
| 11:35–11:45 | 18–20 candles without a new high or with-trend strong rejection; fading needs 24 | fading: `:467-473` (not reached) |
| 11:45, 11:50 | **trend up → consolidation at 11:50**: "the up trend ran out of steam: bands 14.4 pips wide (narrow: <= 14, or narrowing for 6 candles: 8), middle band -0.3 pips/candle, no close outside the bands for 6 candles, average body 1.4 pips, green/red 1.0". **Narrowing bands:** the bands had narrowed for 7 and then 8 candles (needs 6), with the middle band flat (under 0.5) and small, mixed bodies. The reading passed at 11:45 and again at 11:50 (2 in a row) | the consolidation reading `:225-236` (narrow = width ≤ 14 **or** narrowing for ≥ 6 candles, `:227`), ending a trend at `:490-491`, with persistence `_persist` `:502` |
| 12:45 → 12:50 | emerging up (strong rejection at round 12950 / pivot) → **trend up** "closed 12962.2 above the daily pivot" | `:513-514`, A/B `:424-433` |
| 13:05 | sell confirmation, no effect (above) | `:444` |
| 13:20, 13:30 | sell closes 1.6 and 2.8 below the pivot while in trend up: **no effect** (E) | — |
| 13:35, 13:40 | **trend up → consolidation at 13:40**: "price closed back below the 100 EMA 12946.3 for 2 candles: the up trend is over" (13:35 12945.2, 13:40 12946.1) | the 100 EMA exit: `:482-489`, `:502` |

The ranging reading never passed between 09:30 and 13:30.

## What this shows (code check only, no verdict)

- **The morning:** fix 6 makes it "trend up" from 07:10. Fix 5 D brings it back after the 08:40 reversal at minor levels. That holds it 07:10–09:10.
- **09:10–09:45:** the restored trend's start (07:05) makes the 30-pip move check pass, so a second reversal at minor levels (09:10) starts. Its emerging trend down closed **0.9 pips below the pivot at 09:35**, which by B is "trend down". Two candles later the 100 EMA exit ended it. This is the sub-pip dip flagged in the last report. The rules as answered produce it.
- **10:00–11:50:** "trend up" held, then the consolidation reading (narrowing bands) ended it at 11:50.
- **12:50–13:40:** "trend up" again via the pivot, ended by the 100 EMA exit at 13:40, one candle after the strong 13:35 rejection.
- **Afternoon:** emerging down 14:10, trend down 14:15, held to 16:00.
- **No strategy opens a trade on the flip itself.** This replay runs the analyser only, not strategies or orders.

### Each switch alone (in memory, the same day)

- **`ANALYSER_PIVOT_TREND` alone:**
  - morning as live: emerging up 07:05, cancelled 07:55 while every close was still below the pivot (07:00–08:20);
  - emerging up 09:55 → trend up 10:00 (pivot) → consolidation 11:50 (consolidation reading);
  - emerging up 12:45 → trend up 12:50 → consolidation 13:40 (100 EMA);
  - emerging down 14:10 → trend down 14:15.
- **`ANALYSER_TREND_PROOF_ONE_WAY` alone:**
  - trend up 07:10;
  - possible reversal 08:40, emerging down 08:45, **consolidation 08:55** (no restore without the pivot switch);
  - after that as live: emerging up 09:55, consolidation 11:50, emerging up 12:45, emerging down 13:35, no trend down.

## Before any switching on, for Johnny

1. **09:35.** As answered (B), a 0.9-pip close below the pivot after a minor-level reversal made "trend down" for two candles. Is that what he wants, or should only a strong-level emerging trend (or a minimum distance) count? Not built: B says any strict close.
2. **The restored trend's move.** D restores the old start (07:05), so 30 pips is already met and the next minor-level confirmation (09:10) starts another reversal. Restoring the extreme only, or a fresh start at the restore, would change that. Not built: D says restore.
3. **The trend-ending rules** listed above (consolidation reading 11:50, 100 EMA 13:40, possible reversal on any non-band level) are unchanged, as instructed.

Branch `analyser-pivot-trend-20261211`, commit cb65c57 (local only, not pushed). Diff: `git diff 810ce30 cb65c57`, 6 files (the five above plus `docs/SETTINGS.md`).
