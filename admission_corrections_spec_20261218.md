# Admission corrections A–D: implementation specification (for approval)

**Owner's decisions, 18 December 2026:** A, B, C and D as given, and E (no other change).

**Basis:** the investigation trade_authorisation_investigation_20261218.md.

**How this is built:**
- Read-only analysis only. There is no profitability replay, no configuration change and no deployment.
- Each change sits behind its own switch, **off if left out**. With every switch off, the bot behaves exactly as efc7754.
- The build starts only after approval, on its own branch from efc7754. Its full-suite commit joins the end of the existing queue (tick routing → both-plans → broker-close → STP cadence), so it delays nothing.

**Frequency counts** below come from the live trade records and the live Market Context journal (9–18 Dec). They are counts of trades, never profit figures. The regime was read at the minute each trade opened, so a trade that opened exactly at a regime change may be counted either way.

## A. The at-barrier refusal for the breakout and the ranging refusal for the slow grind

**Switches:** `BREAKOUT_AT_BARRIER_REFUSAL` and `SLOW_GRIND_RANGING_REFUSAL`, each off if left out.

**Change** (`strategies/common.py` `regime_admission`, at the `trend_independent` early return): while TREND_STRATEGIES_INDEPENDENT exempts a strategy, two existing refusals apply again, and nothing else:
- **Breakout:** the existing A-3 continuation refusal, word for word as `analyser/regime.py:389–392` gives it: "continuation into the journey's destination waits until the journey continues through it".
- **Slow grind:** the existing A-1 refusal in RANGING, `analyser/regime.py:368–370`: "moves within the range are not a trend (continuation waits for a confirmed breakout)".

**What stays exactly as it is:**
- every other regime answer for both strategies (no A-1 for the breakout, no A-3 for the slow grind);
- Phase 6's 4-hour check (X-1) stays off for both;
- no premise, so no structural trade management (Phases 5 and 6);
- the EMA pullback (fully exempt, as now) and the Asian range breakout;
- all their own entry rules, stops, targets and exits.

The trade's steps will say which single refusal applies and that everything else remains exempt.

**Interaction with existing rules:**
- The 5-minute state table, the direction rule, the entry filters and the safety rules run as before. The regime refusal is added to the reasons, as it was before 9 Dec.
- In the replay harness, A runs through the same `check()`, so the replay and live agree.
- A refused breakout idea is handled like any other refused idea. If the analyser's breakout setup is still inside its own 3-candle window and the regime has changed, it can be refused or admitted again exactly as today.

**Unintended consequences:**
- **Breakout:** since 9 Dec, 3 of 9 breakout trades opened in AT BARRIER or REVERSAL RISK in their own direction (10 Dec 07:20, 10 Dec 11:25, 18 Dec 06:10).
- **Slow grind:** 3 of 7 slow grind trades opened in RANGING (11 Dec 17:15, 15 Dec 00:48, 18 Dec 08:21).
  - The regime has been RANGING 33% of the time since 9 Dec.
  - A slow grind that is real on the 5-minute chart but still inside an hourly range will be refused until the hourly layer confirms a breakout (2 hourly closes beyond the range).
  - This is the cost C-1 was approved to avoid. C-1's evidence, though, was about the 5-minute trend proof, not A-1.
- **Not addressed:** a breakout admitted earlier is not closed when the regime later reaches AT BARRIER, because management stays exempt.

**Clarification needed (A-Q1):** A-3's continuation refusal covers two regimes. One is **AT BARRIER**, where the journey is at its destination (today's case). The other is **REVERSAL RISK**, where it has just been rejected there; 1 of the 3 breakout trades above was this case. Your words say "at-barrier".
- **(a)** Recommended: A-3 as written, both regimes.
- **(b)** AT BARRIER only.

## B. The arrived-destination refusal for rejection trades with the move

**Switch:** `REJECTION_ARRIVED_REFUSAL`, off if left out.

**Change** (`analyser/regime.py` `_admission`, the A-3 "with the journey" branch, lines 388–393):
- While the regime is **AT BARRIER** (the journey has arrived at its destination), a REJECTION-group idea *with* the journey is refused. The refusal reuses A-3's existing continuation text and condition: "regime AT BARRIER up: the journey has arrived at its destination 12810.5–12817.2; a trade with the journey into it waits until the journey continues through it".
- The fact used is the one the premise already records as `arrived_before_entry`.
- The refusal lifts on its own once the regime moves on: back to TREND or EMERGING when the journey continues through the zone, or to REVERSAL RISK, RANGING and so on.

**Who it applies to:** the REJECTION group (range trade, level reversal, Bollinger bounce, Bollinger bounce 5m, session sweep, New York open reversal).

**Unchanged:**
- **Opposing reversals:** a rejection trade *against* the journey (a sell off an arrived up-journey's destination) keeps A-3's A-2 band.
- **REVERSAL RISK:** with-journey trades there keep "the existing checks decide". Your decision covers the arrived destination only.
- **STP structural and the tick strategies:** independent of the programme, untouched (`INDEPENDENT_OF_MARKET_INTELLIGENCE`).
- **STP zone entry:** its own rules, untouched.
- Continuation strategies (A covers them), RANGING (A-2, RT-1 to RT-3), and every other regime.

**Interaction with existing rules:**
- Phase 6's X-1 only checks what A-1 to A-4 admit, so it sees fewer ideas. Nothing else changes.
- With STP_AUTHORISES_ENTRIES on, an idea STP authorised would still be refused here. That is the same as every regime refusal today; the switch is off anyway.

**Unintended consequences:**
- **Counts:** since 9 Dec, 1 of 7 level reversal trades (18 Dec 06:10) and none of the other rejection strategies' trades opened in this situation.
- **AT BARRIER duration:** 35 periods since 29 Nov, median about 30 minutes, longest 200 minutes (8 Dec). With-journey rejection trades are unavailable for those periods.
- **A level far below the destination:** the journey counts as arrived within 3 pips of its destination zone, so AT BARRIER means price is already at it. A bounce from a level well below the destination is refused only while the regime says AT BARRIER.

## C. Keep the chase limit for the same level reversal rejection when the regime changes

**Switch:** `LEVEL_REVERSAL_CHASE_LIMIT_KEPT`, off if left out.

**What happened today (rebuilt read-only from the stored candles with the strategy's own watcher):**
- **Setup 22:** pierce 07:25 at round number 12800, reversal 07:30, confirmation 07:35, trigger at 12787.8 at 07:40.
  - Refused: "regime REVERSAL RISK up: the entry 12787.8 is past the band … at or below the inner zone 12792.2–12800.6: chasing after the rejection". The limit was 12800.6.
- **Setup 24:** pierce 07:30 (setup 22's reversal candle), same level, trigger at 12780.3 at 08:00.
  - Admitted under RANGING, whose band ran to 12776.2.
- They are two watcher setups but one rejection of 12800.

**Change:**
1. **Record the limit.** When a level reversal idea is refused for "chasing after the rejection", the runner keeps:
   - direction;
   - the strategy's level (the candidate's `level`);
   - the refusal time;
   - the band's limit price and its zone text.
   - `_band` returns the limit as data beside its text. This is a small refactor with no change in behaviour.
2. **What counts as the same rejection:** a later level reversal idea in the same direction, at the same level, whose setup's **pierce candle started at or before the refusal**. It was already in progress when the refusal was made.
   - Its entry is refused when it is at or past the kept limit (at or below it for a sell, at or above it for a buy).
   - The refusal reads: "the same rejection of 12800 was refused at 07:40 as chasing (limit 12800.6); a regime change does not authorise a less favourable entry".
   - An entry better than the kept limit is decided by the current regime, as now.
3. **Genuinely new setups:** a setup whose pierce candle starts **after** the refusal is a new rejection and is unaffected. No expiry, no new number, no EMA filter.
4. **Where it lives:** in the strategies runner (`strategies/replay.py`), which drives both live and replay through `check()`. So live and replay agree.
   - After a restart, the runner's existing week replay rebuilds the kept limits. This will be confirmed by a test.
   - Limits are dropped at the UK day's end, and also once they can no longer match: every setup that started at or before the refusal has triggered, been cancelled or expired.
   - The candidate gains `pierce_utc` in its context. Today that is set only while STP authorisation is on (`rejection_candle`).

**Interaction with existing rules:**
- Only the level reversal is affected.
- The kept limit applies on top of today's regime answer and never admits anything the current regime refuses.
- The range trade, A-2 or A-3 bands, RT-3 and every other strategy are unchanged.

**Unintended consequences:**
- **Today:** it refuses 08:03 (setup 24) and nothing else. The 12:00 and 12:17 level reversal sells had no earlier chase refusal.
- **A deep pierce:** a setup that pierces deeper but started before the refusal is treated as the same rejection. That is intended.
- **The opposite case:** a setup that started a few seconds after the refusal on the same impulse is treated as new. That is the price of defining "new" by its pierce time, without inventing a number.
- **A stricter limit:** the kept limit can be stricter than the later regime's own band. That is the purpose.

## D. The wide-spread protection in hourly swing detection: findings first

**The existing protection:** `[rejection] max_spread_pips` (3). A 5-minute candle whose widest bid-ask gap (open, high, low or close) is over 3 pips cannot start a setup. Its stated cases are "the 22:00 rollover, news".

**Finding 1: the contaminated low changed no classification.**
- I re-ran the production Market Context read-only for 17 Dec 12:00 to 18 Dec 12:00 (288 candles) with only the 17 Dec 22:00 hour cleaned. Every 5-minute candle in that hour had a 16.9-pip spread.
- The hourly layer and the regime were **identical on all 288 candles**: the 05:55 up trend, AT BARRIER at 06:10, REVERSAL RISK at 07:25, RANGING at 08:00 and TREND up at 10:00.
- Only the protecting swing low changed, from 12759.8 to 12777.2. The 23:00 hour's low of 12777.2 itself came from a wide-spread candle; its clean low would be 12789.1.
- So the 12759.8 low did not cause the 10:00 flip, and it had no effect on any trade today.

**Finding 2: the protection as written would change a great deal.**
- Since 16 Nov, 74 of 592 hourly extremes (55 lows, 19 highs) were set by a 5-minute candle with a spread over 3 pips.
- Most are in the 21:00 and 23:00 UTC hours (46). Others are release hours: 12:00, 13:00 and 06:00–09:00.
- One of them is **the range's own bottom, 12711.6**: the 17 Dec 12:00 interest-rate decision. Its spread at the low was 3.5 pips, the ask traded down to 12715.1 with it, and the move was genuine.
- With the rule applied to every hour, the same 288 candles gave a **different hourly classification or regime on 277 of them**. Among the differences:
  - the range bottom moved to 12720.2;
  - 18 Dec 05:55 became EMERGING instead of TREND;
  - 10:00 stayed RANGING (12720.2–12817.7) instead of TREND up.
- That is a large change to the market assessment, driven mostly by genuine news extremes, not the rollover.

**Change, if you confirm D** (switch `HOURLY_SWING_SPREAD_RULE`, off if left out):
- In the Market Context's hourly layer only (`analyser/context_hourly.py` HourlyView, which feeds the hourly structure, the regime and the journey), each hourly candle's high and low come from its 5-minute candles within the spread rule.
- An hour with none contributes only its open and close.
- This uses stored candles only, so live and replay agree.
- Not changed: the STP planner's swings and the strategies' turning levels (`planner/structure.py`, `levels/`). STP is excluded from this work, and the levels feed STP's zones.

**Decision needed (D-Q1), given Finding 2:**
- **(a)** Recommended: do not build D now. The contamination had no effect on today's classifications. Record the defect, and revisit with a definition you approve, for example rollover hours only.
- **(b)** Build it exactly as the existing rule, with Finding 2's consequences, including the loss of genuine news extremes such as 12711.6.
- **(c)** Build it for the rollover only: the hours whose 5-minute candles are all over the spread limit. That catches 17 Dec 22:00 and the nightly rollover, but not the news candles where only part of the hour was wide. This is a definition you would be approving, not the existing rule.

## E. Everything else is unchanged.

## Tests (each switch on and off)
- **A:**
  - 18 Dec 06:10 breakout: AT BARRIER, refused.
  - 18 Dec 08:21 slow grind: RANGING, refused.
  - A breakout in RANGING and a slow grind in AT BARRIER: still admitted.
  - EMA pullback: unchanged.
  - No premise and no X-1 for either strategy.
- **B:**
  - 06:10 level reversal BUY: refused.
  - A sell against the arrived up journey: A-2 band unchanged.
  - REVERSAL RISK with the journey: unchanged.
  - STP and tick strategies: unchanged.
- **C:**
  - Setups 22 and 24 from today's candles: 24 is refused.
  - A setup piercing after the refusal: admitted under the current band.
  - An entry better than the kept limit: decided by the regime.
  - Restart: the week replay rebuilds the limit.
  - The range trade: unaffected.
- **D (if built):** the 17 Dec 22:00 hour; an hour with no clean candle; HourlyView unchanged with the switch off.
- Then the related suites, and the full suite through the existing commit queue.

**For approval:** A (with A-Q1), B, C, and D-Q1 (a, b or c). On approval I build on a new branch and report the test results. Deployment stays separate.
