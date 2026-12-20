# Range Trade recovery: trace and design for owner decision (20 Dec 2026)

> **Revised (owner, 20 Dec):** "Range Trade: recognise actual range rotation and rejection at relevant boundaries." Also: "Do not impose a universal higher-timeframe directional restriction." (Roadmap section 6.)
>
> Option R1(a) below, "admitted only in hourly RANGING", would be a higher-timeframe gate. It is withdrawn. It would also refuse a local 5-minute rotation inside an hourly trend.
>
> The replacement keeps the range trade's own Bollinger setup and adds PMA evidence of rotation at the range's own scale, with the Market Intelligence range box and edges as context. A-2 and RT-2 stay until they are replaced.
>
> Questions R2, R3 and section 4 still stand. R3 (the emerging ladder's analyser key) and R2 (the level-rejection close) are part of the Market Analyser consumer register now being built.

Research only. Nothing was changed on the live bot, in `/opt/autobot` or in `.env`. There are no P&L figures; the only exit evidence is which of a trade's own stop or TP was touched first.

The evidence comes from three places:
- the dossier `~/research/strategy_dossiers_20261220/dossier_range_trade.md`;
- the functional trace `~/research/range_trade_trace_20261220/out/trace.md` and `trace.jsonl`;
- the live build e6e8fad replayed with A–C on and TRADING off, 26 Oct – 18 Dec (8 weeks).

## 1. Purpose and where it operates in the movement

The range trade is a rotation inside an established sideways range: it fades one edge and heads for the other. It is the counterpart of the Breakout, which trades the range's end.

In the owner's words:
- 6 Nov: "Ranging market. Trade is opened at one bollinger band and closed when price reaches the other."
- 7 Nov: "it should only operate in a ranging market".

The roadmap describes it as "Rotation from actual range edge towards other edge, not arbitrary mid-range continuation".

The setup is unchanged since the 15 Nov reversion: the Bollinger band is pierced, the next candle rejects, and the trade triggers past the rejection candle.
- **Price validates:** the strategy's own watcher.
- **The higher timeframe informs:** the hourly structure says whether there is a range and where its edges are.

## 2. What the trace shows

- **Setups:** 2,601. The watcher's own expiry ended 1,517 of them.
- **Ideas:** 1,006 (783 from the watcher, 223 from RT-2 edge entries). **Entries:** 42.
- **Hourly regime RANGING:** 662 ideas and 40 of the 42 entries. Here RT-1 already skips the 5-minute state table, and A-2 decides. A-2 needs the setup at the hourly range's edge. That is the roadmap's "actual range edge", so for the range trade A-2 matches the purpose.
- **Outside RANGING:** 344 ideas. The 5-minute state table refused 336 of them (trend 157, emerging 122, consolidation 49, possible reversal 8).
  - The 8 it let through all had a 5-minute "ranging" inside an established hourly trend.
  - 2 of the 8 entered: 13 Nov 09:55 buy (stop first) and 16 Nov 17:25 sell (neither).
  - Of the other 6, 5 were refused by hours and 1 by rule 12.
- **Which was touched first on entries**, between the 12-pip stop and the 100-pip TP, up to the scheduled close: stop 21, neither 21, TP 0.
  - The engine usually closed the trade earlier: at the opposite band, on a level rejection, or on structure.
  - So "stop first" often came after the trade had already been closed.
- **18 Dec:** the replay opened the same two sells that live opened, at 08:10 and 09:40. Both were RT-2 edge entries in RANGING. From 06:30 the regime was no longer RANGING, and the state table refused every idea.

## 3. Market Analyser dependencies and the proposed replacement

**Admission.** The only Market Analyser judgement left in the range trade's admission is the 5-minute state table outside hourly RANGING: `ALLOWED_IN[RANGE_TRADE] = {RANGING: "any"}`.

**R1. Which range.** This is open owner question 1 in the dossier. It needs your choice; the switch would be RANGE_TRADE_HOURLY_STRUCTURE, off if left out.
- (a) The range is the hourly structural range only. The range trade is admitted only in hourly regime RANGING, and the 5-minute state table no longer applies.
  - Inside RANGING nothing changes, because RT-1 already does this.
  - Outside RANGING, the 8 ideas above (a 5-minute "ranging" inside an established hourly trend) would be refused.
- (b) Keep the 5-minute state table outside RANGING, which keeps the Market Analyser dependency.

**Not admission, but Market Analyser in trade management.** You said no change to management without approval, so these are questions only:
- **R2. Level-rejection close.** The range trade is the only enabled strategy still closed on a level rejection seen by the analyser's own watcher. Keep it, or remove it for the range trade?
- **R3. Emerging ladder.** Through RT-1, a range trade can open in a 5-minute "emerging trend", and the ladder then applies. That was not possible under the original "ranging only" rule. Keep it, or not apply the ladder to the range trade?

**Unchanged in every option:**
- the Bollinger band setup;
- the RT-2 edge entry (an approved Market Intelligence edge rejection, which matches "rejection at established outer boundary");
- A-2, A-3, B, C, X-1 and RT-3;
- the 12-pip stop and the 100% close at the opposite band;
- the Phase 5/6 management;
- hours, rules 9 and 12, and one at a time.

## 4. Other owner questions from the dossier

1. **Exit.** The original design closed 50% at the opposite band and managed the rest like the other strategies, "so that a range turning into a trend or breakout is kept". Since 11 Nov it closes 100%. Restore the 50%, or keep 100%?
2. **Touch or pierce.** Can you confirm that the 15 Nov reversion (b5ca37a, "back to step 3") removed the 13 Nov touch-counts and entry-at-the-band changes? The pierce, reject, trigger setup would then be the one in force.
3. **Stop.** Is the 12-pip stop, in place since 10 Nov, the baseline?

## 5. Next step

Once you answer R1–R3 and the questions in section 4, I'll build the chosen options:
- behind switches that are off unless set;
- with acceptance and scoped tests;
- demonstrated on the same weeks plus the independent weeks;
- then merged into the release candidate.

The unified-architecture session has been told about the admission part.
