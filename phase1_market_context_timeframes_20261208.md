# Phase 1: Market context and timeframe hierarchy

**Programme:** Market intelligence and trading profitability (see `market_intelligence_roadmap.md`)
**Phase:** 1 of 6. **Status:** proposal, awaiting the owner's approval. Nothing has been built.
**Date:** Tuesday 8 December 2026. Evidence runs to 06:35 UTC on 8 December.
**Production:** unchanged. `/opt/autobot` is at `92dc2be`. No file, switch, service or record was changed.
**Method:** I read the code and the live records, and ran the planner's own read-only `show` command. There are no
backtests, no profitability figures for proposals and no parameter changes. Every reading below was known at the
time it is quoted.

Prices are GBP/USD sell prices in the store's points (12917.3 = 1.29173). A pip is 1.0. Times are UTC, which is UK
time in December.

---

## 1. Summary

1. **The Market Analyser governs trading from the 5-minute chart alone.** All five market states come from 5-minute
   Bollinger bands, EMAs and level rejections, with a 2-hour fade. The analyser has no view of the hourly range, the
   4-hour structure or where price sits on the daily chart. On 4–8 December this produced:
   - 18 state changes on Monday 7 December between 00:00 and 08:00, inside a 20-pip box;
   - a 95-pip rally on Friday that it never called an up trend. From 13:45 it read "emerging trend down" for 5½
     hours while price held the top of the rally.
2. **The analyser keeps no market context across the weekly open.** It restarts at Sunday 21:00 in "consolidation,
   no direction" (deliberately, so that a replay is exact). Friday's reversal and the resistance it reached were
   forgotten by Sunday night.
3. **The higher timeframes exist, but in separate parts that do not share a view.**
   - **4-hour:** direction, the current move and its invalidation exist only inside STP. STP has no authority over
     other strategies, and that stays so.
   - **Hourly:** "trend" is defined four different ways (§3.3).
   - **Daily:** used only for levels and three exception-day rules. Nothing describes the daily structure or where
     price sits within it.
4. **STP read the journey correctly; nothing else could use that reading.** STP kept the 4-hour structure bearish
   and called Friday's rally a correction. On Monday at 09:00 it named the resistance zone 13007.6–13018: price had
   just been rejected from 13020.5 inside it. At 08:22, 47 minutes earlier, a level-reversal buy had opened at 13009,
   inside that same zone.
5. **The structural recorder is the best existing hourly reading, with three flaws:**
   - its "temporary correction" state is driven by the analyser's 5-minute calls, so it inherits their noise;
   - it treats a 2.2-pip lower high as a trend: Friday 20:55, "established down trend", right after a 95-pip rally;
   - it treats a failed breakout's high as a real higher high: Monday 11:55, "established up trend".
6. **Proposal (§6).** A layered, persistent **Market Context** inside the Market Analyser, built from parts that
   already exist:
   - daily for location;
   - 4-hour for the direction of the journey;
   - hourly for the swing structure and regime;
   - 5-minute for the state within that structure (the existing five states, unchanged);
   - tick for execution only.
   It runs observe-only, behind a switch that is off if left out. It carries the higher-timeframe layers across
   restarts and the weekly open. Nothing in trading reads it until a later phase is approved.
7. **Configuration finding (no change made).** The production `.env` contains `ANALYSER_USES_HOURLY=on`,
   `HOURLY_READ=on`, `ANALYSER_GOVERNS_ALL=on` and `TREND_STILL_GOING=on`. None of these switches exists in the
   deployed code (`92dc2be`), so they have no effect. They suggest an hourly input to the analyser that is not there.

---

## 2. What was reviewed

| Part | Code | Live record used |
|---|---|---|
| Market Analyser | `analyser/` (states, features, direction, trend day, day directions), `levels/current.py`, `rejection/watch.py` | `data/analyser/GBPUSD/state_changes.jsonl` |
| STP (Structural Trade Planner) | `planner/` (measure, structure, zones, assess, keeper, opportunities, technical), `stp/`, `strategies/stp_structural/` | `data/planner/GBPUSD/recommendations.jsonl`, `technical.jsonl`; `python -m planner show` |
| Structural classification recorder | `structure_watch/` (classify, recorder, review) | `data/structure_watch/GBPUSD/events.jsonl` |
| Other higher-timeframe users | `strategies/ema_pullback`, `strategies/entry_filters.py`, `trading/against_trend.py`, `safety/rules.py`, `trading/engine.py`, `trade_manager/manager.py` | `data/records/GBPUSD/trades.jsonl` |

The recorder was deployed on 6 December at 17:09. Its records for Friday 4 December are `RECONSTRUCTED`: they were
worked out afterwards, from finished candles only. From Sunday 21:00 they are `LIVE`. Every analyser line quoted is
`LIVE_DECISION`.

---

## 3. How each timeframe is used today

### 3.1 Map

| Timeframe | Who uses it | For what | Governs trading? |
|---|---|---|---|
| **Weekly** | Planner zones; the against-trend bounce rule | Weekly pivots, the previous week's high and low; the Monday-to-Friday weekly pivot | Levels only |
| **Daily** | Level list (`levels/current.py`) | Daily pivot, R1–R3, S1–S3, the previous day's high and low. These are the analyser's "strong levels" | Yes, through rejections |
| | Direction rule (`analyser/direction.py`) | Price against the daily pivot (together with the 5-minute 100 EMA) | Yes |
| | Exception days (`analyser/day_direction.py`, `trend_day.py`) | Trend day (monthly R2/S2 plus daily RSI); the Monday after a Friday move of 80 pips or more; news day. Safety rule 9 refuses reversals against these | Yes, narrowly |
| | Planner | Daily swings (110 pips) and historical daily swings as zone levels; ADR for the zone width; daily and weekly "context, never deciding" | STP only |
| **4-hour** | Planner only | Dominant direction (4-hour swings of 40 pips, candidate C), condition (MACD, RSI, Bollinger), the current move, the structural invalidation, 4-hour EMA100 and Bollinger middle as levels | STP's own trades only |
| **Hourly** | EMA pullback, step 0 | Hourly 8/13/20 EMAs in order, each sloping at least 0.16 pips an hour | Yes, for that strategy |
| | Entry filters, rule 1 (`HOURLY_CONTEXT`, **off**) | Swings with 2 candles each side, plus the hourly 50 EMA | No (off) |
| | Entry filters, rule 2b and others (**off**) | Hourly MACD "tiring" | No (off) |
| | Level list | Hourly turning levels (3 candles each side, a 20-pip move within 6 candles) | Yes, through rejections |
| | Planner and recorder | The same turning-level swings, read as a sequence (up / down / mixed); re-plans; zone tests; zone break by an hourly close | STP; the recorder observes only |
| | STP technical | Hourly EMA20, a 12-candle trend look-back, 48-candle ranges | STP only |
| **5-minute** | Market Analyser | All five states; direction rule (5-minute 100 EMA); evidence fades after 24 candles | **Yes: governs every strategy** |
| | Every strategy | Setups, triggers, stops | Yes |
| | Planner, recorder | Zone activation and destinations; 2-close confirmation of breaks | STP; recorder observes only |
| **Tick** | Engine, order sender, trade manager, Stage B catch-up | Entry triggers on the forming candle; the executable price against the STP zone; stops, trails, locks | Execution |

### 3.2 Responsibilities that are confused or missing

**F-1. The governing classifier uses one timeframe.** The analyser decides trend, range and reversal from the
5-minute chart. A 5-minute rejection at a strong level can start an emerging trend or replace one with the opposite
direction (`states.py`, "rejected at a level against the emerging trend"). In a quiet market this flips direction
over gaps of a fraction of a pip:

| Window | State changes | Price range |
|---|---|---|
| Mon 7 Dec 00:00–08:00 | 18 (13 of them emerging up ↔ emerging down) | 12975–12995 |
| Tue 8 Dec 00:00–06:35 | 11 | 12978–12999 |

The analyser cannot tell a move inside an hourly range from a move that breaks it.

**F-2. There is no persistence across the weekly open.** `StateMachine` starts each week in "consolidation, none".
The design does this so that a replay reaches exactly the live state, and that property must be kept. The cost is
that the whole higher-timeframe picture is dropped every Sunday at 21:00. STP rebuilds its 4-hour picture from
candles, but nothing else uses it.

**F-3. The hourly trend has four definitions.**
1. EMA pullback step 0: 8/13/20 EMA order and slope.
2. Entry filters rule 1: swings with 2 candles each side, plus the 50 EMA.
3. Planner and recorder: turning-level swings with 3 candles each side and a 20-pip move.
4. STP technical: EMA20 and a 12-candle look-back.

They can disagree at the same moment, and none is linked to the analyser's state.

**F-4. The 4-hour structure is held only by a part that has no authority.** STP's direction, current move,
invalidation and Major zones are the right inputs for knowing where the journey is heading. STP directional
authority stays off, by decision. That is correct, but it leaves no other way for the 4-hour picture to reach the
analyser as **context**.

**F-5. The daily chart is used only for levels.** The daily structure exists (5 weekly lower lows in a row; the
23 Nov–2 Dec daily range broken downwards on 3 Dec). Nothing describes where price sits within it: retesting a broken
range floor from below, or how much of the average daily range has been used.

**F-6. Swing sequences turn on differences of a pip or two.**
- Friday 20:55: the recorder called an "established down trend" from swing highs 13012.7 then 13010.5, a "lower
  high" of 2.2 pips, straight after a 95-pip up move.
- Monday 11:55: it called an "established up trend" from the higher high 13020.5. That high was the extreme of a
  breakout the recorder itself had marked false 2½ hours earlier.
- The planner missed a 4-hour swing at 13012.7 by 0.1 pip (a move of 39.9 pips against the 40 needed). STP records
  this as a threshold note; it is not a fault.

**F-7. The analyser's strong levels leave out the structural zones.** A rejection that starts or replaces an
emerging trend must be at a pivot, R/S, a round number or the previous day's high or low. The planner's Major zones
(4-hour and daily swings, flipped support or resistance, confluence) are invisible to the analyser. So a 0.2-pip
rejection at R1 can turn the analyser round, while arriving at a 6-family Major zone means nothing to it.

**F-8. The recorder's hourly reading depends on the analyser's 5-minute calls.** "Temporary correction" begins
whenever the analyser calls a direction against the hourly trend. On Monday 7 Dec between 12:00 and 21:25 the
recorder switched between "established up trend" and "temporary correction" 12 times, once for each analyser flip.

**F-9. Higher-timeframe readings arrive late, with no provisional stage.** An hourly swing becomes known only after
3 candles each side and a 20-pip move: up to 6 hours. A 4-hour swing can take a day. Until then the higher
timeframes repeat the previous structure, and the 5-minute chart is early but noisy. Nothing connects the two.
Example: Friday's low 12917.3 (10:00 candle) became a known hourly swing only at 14:00. By then price was already
95 pips above it.

**F-10. Inert `.env` lines.** `ANALYSER_USES_HOURLY`, `HOURLY_READ`, `ANALYSER_GOVERNS_ALL` and `TREND_STILL_GOING`
are set `on` in production but are not read by the deployed code. They come from branch lines that were not
deployed, and they make the configuration look as if the analyser has an hourly input. I changed nothing.

---

## 4. The market, Friday 4 to Tuesday 8 December

**Background at Friday 00:00:**
- **Weekly:** five lower weekly lows in a row (13341 → 13200 → 13075 → 13010 → 12917 by Friday).
- **Daily:**
  - 23 Nov to 2 Dec traded a 13000–13142 range;
  - Thursday 3 Dec broke below it (close 12964.9), so 13000–13014 became **resistance**;
  - ADR (20 weekdays) 77.4 pips.
- **4-hour:** bearish (lower highs 13092.4 → 13035.6, lower lows 13013.9 → …). The current move began at the 4-hour
  swing high 13035.6 (Wed 2 Dec 08:00). The structure is broken by a 4-hour close at 13038.6 or above.

| Time | What price did |
|---|---|
| Fri 00:00–10:00 | Continued down to **12917.3** (10:00 candle). The 4-hour move from 13035.6 was now 118 pips, 1.5 × ADR |
| Fri 11:00–13:00 | Hourly closes back above the hourly Bollinger middle (12:00). 13:00 candle: NFP; **+95 pips to 13012.7** |
| Fri 14:00–21:55 | Held 12987–13010 **under the 13000–13014 resistance**. Daily candle +17.9 with a 47-pip lower wick |
| Sun 21:00–Mon 08:00 | 12972.8–12995: inside the hourly range |
| **Mon 08:00–08:40** | London push from 12993 to **13020.5**: continuation into the resistance zone, 18 pips below the 4-hour invalidation |
| **Mon 09:00–09:20** | **Rejection:** hourly −17.7. Two closes back below 13012.7 (a false breakout) |
| Mon 10:00–Tue 06:35 | **Ranging** 12977–13007 |

---

## 5. How AutoBot read it, and how it should have read it

Each row shows what each part recorded live (or reconstructed, for the recorder on Friday) and the reading the
proposed hierarchy calls for, using only what was known at that moment.

### 5.1 Friday morning: continuation into an extended low

| | Reading |
|---|---|
| Analyser | Trend down, slow grind, from 07:10 |
| STP | BEARISH, CONTINUATION (06:00) |
| Recorder (reconstructed) | Emerging trend down: a break of the 12951.5 range floor at 06:20 |
| **Should have read** | **Daily:** in a 5-week fall, below the broken daily range; **ADR used:** about 1.5 × ADR in this 4-hour move. **4-hour:** bearish, the move mature. **Hourly:** down. **5-minute:** trend down. *Context:* a late leg, with little room left before the next daily support |

Trades that opened (facts only): sells at 07:40 (12936.9), 07:45 (12936.3), 08:50 (12940.8) and 09:29 (12925.3) all
went to their stops. The context would have described these as continuation entries late in an extended 4-hour
move. Whether that should affect admission is a question for Phase 4.

### 5.2 Friday 13:00–14:00: the reversal

| | Reading |
|---|---|
| Analyser | 13:25 emerging **down** → 13:35 emerging **up** → 13:45 emerging **down**, held until 19:25 |
| STP | 13:00 CORRECTION_ACTIVE (from the 12:00 hourly close). 14:00: a corrective REVERSAL SELL zone, 12989.9–13000.0 (Major, 5 families) |
| Recorder (reconstructed) | 13:35 breakout confirmed above 12951.5: emerging trend up |
| **Should have read** | **4-hour:** bearish, correction active; the corrective move up has started. **Hourly:** range floor reclaimed and a confirmed up leg; the leg starts at 12917.3 (known as a swing from 14:00). **Daily/4-hour barrier:** 13000–13018 (the broken daily range floor, 4-hour swing low 13013.9 now resistance, R3), about 10 pips above. **5-minute:** an up move, whatever its internal flips. *Context:* "a counter-trend rally inside a bearish 4-hour structure, arriving at its first Major resistance" |

The analyser's "emerging trend down" from 13:45 came from a 5-minute rejection at 12996.4. With price 70 pips above
the day's low, that reading told the strategies the opposite of what was happening. The Bollinger bounce 5m sell at
14:17 (12983.7) was stopped. The bounce buy at 17:11 (13008.4) opened inside the resistance zone and was stopped.

### 5.3 Friday 14:00–21:55: holding under resistance

| | Reading |
|---|---|
| Analyser | Emerging down, then consolidation and emerging down alternating |
| STP | BEARISH, CORRECTION_ACTIVE; sell zones at 12989.9–13000.0 and 13003.8–14.2 |
| Recorder (reconstructed) | 15:35 ranging 12951.5–13012.7. **20:55 "established down trend"** (swing highs 13012.7 → 13010.5) |
| **Should have read** | **4-hour:** bearish, correction at resistance, **unresolved**: either rejection (the bearish move resumes) or acceptance above 13018 and 13038.6 (the 4-hour structure turns). **Hourly:** a range 12917.3–13012.7 after the impulse, with price at its top; 13012.7 and 13010.5 are **equal highs**, not a lower high. *Context:* "two-way at resistance; 5-minute direction calls carry little weight here" |

### 5.4 The weekly open

| | Reading |
|---|---|
| Analyser | Sun 21:00: starts afresh in consolidation, no direction |
| STP | Unchanged: BEARISH, CORRECTION_ACTIVE (rebuilt from candles) |
| Recorder | Sun 21:00 "not enough structure", then "established down trend", rebuilt from hourly swings |
| **Should have read** | **The same context as at Friday 21:55.** Nothing on the higher timeframes changed over the weekend |

### 5.5 Monday 00:00–08:00 (Asia)

| | Reading |
|---|---|
| Analyser | 18 changes; 13 of them were emerging trend up ↔ down at rejections 0.1–2 pips beyond the reversal candle |
| STP | BEARISH, CORRECTION_ACTIVE; a buy opportunity at the 12972.8–12981.9 range-floor zone completed 02:10–03:30; sell zones at 12989–13000 |
| Recorder | 23:00–01:45 down trend ↔ correction (5 changes, driven by the analyser). **From 01:55: ranging 12917.3–13012.7, unchanged until 08:40** |
| **Should have read** | **Hourly:** ranging (the new hourly swing low 12972.8 made the sequence mixed). **5-minute:** movement inside the hourly range; *a 5-minute direction change does not change the hourly layer.* **4-hour and daily:** unchanged |

### 5.6 Monday 08:00–09:25: continuation, arrival and rejection

| | Reading |
|---|---|
| Analyser | 07:55 emerging up; **08:20 trend up, strong push** (08:35 slow grind); held until 10:00 |
| STP | 08:00 BEARISH, CORRECTION_ACTIVE. **09:00 SELL opportunity at 13007.6–13018** (Major: daily R3, daily/4-hour/hourly swing lows 13010.1 and 13013.9 now resistance, the NY session high 13012.7, historical daily swings). Invalidated by a 4-hour close at 13038.6 or above |
| Recorder | 08:40 breakout confirmed above 13012.7. **09:20 FALSE BREAKOUT**, back to the range |
| **Should have read** | **5-minute:** strong push up. **Hourly:** a breakout attempt above the range top 13012.7, continuing Friday's up leg. **4-hour/daily:** price **entering the Major resistance zone** 13007.6–13018; 18 pips to the 4-hour invalidation; 4-hour still bearish. *Context at 08:20–08:40:* "a push arriving at Major resistance; room to the structural barrier: 0–10 pips". At 09:20: "rejected at Major resistance; hourly back in range; 4-hour bearish intact" |

The 08:22 level-reversal buy opened at 13009, inside the resistance zone. The EMA pullback buys of 06:20 and 08:02
were in profit at 08:40 (up to +28.2). All three were closed at 09:40, when the bounce sell opened at R3. The live
review of 7 December shows the recorder recognised the false breakout 35 minutes before the analyser ended its
trend.

### 5.7 Monday 10:00 to Tuesday 06:35: ranging

| | Reading |
|---|---|
| Analyser | 29 changes on Monday from 10:00, including **12:50 trend down, slow grind** at 12983 (near the range floor); 11 more on Tuesday by 06:25 |
| STP | Sell zones 12987.9–12998.4 repeatedly; primary destinations reached at the 12975–12982 zone |
| Recorder | 11:55 **"established up trend"** (higher high 13020.5: the failed breakout's extreme), then 12 switches between up trend and correction driven by the analyser. 22:55 ranging 12975.3–13020.5, narrowed to 13007.0 at 05:55 Tuesday |
| **Should have read** | **Hourly:** ranging between 12975 support (a Major zone: hourly swing lows 12972.8 and 12975.3, daily S1) and 13007 resistance; the 13020.5 high was the failed breakout, not a higher high. **4-hour:** bearish, correction capped. **5-minute:** rotations inside the range |

Monday's trades from 10:46 (facts only):
- level-reversal sells at 10:46, 12:50 and 15:58, and level-reversal and breakout buys at 11:24 and 17:10;
- all opened inside the hourly range, 3 to 15 pips from one of its edges;
- the range-trade sell at 11:35 (13001.1, near the top) was the one that fitted the context.

### 5.8 What the example shows

- **The 5-minute chart should time entries, not describe the market.** Every misreading above came from a 5-minute
  rejection or a 5-minute Bollinger reading being taken as a change of market character.
- **The hourly chart should say whether the market is trending or ranging.** The recorder's reading was right for
  most of the period (ranging from 01:55 Monday; the false breakout at 09:20). It went wrong where it leaned on the
  analyser (corrections) or on a 1–2-pip swing difference.
- **The 4-hour and daily charts should say where the journey is going and what stands in the way.** STP had this
  right all through (bearish, correction, resistance at 13007.6–13018, invalidation at 13038.6), but no other part
  could use it.
- **Context must survive the weekend.** The question on Monday morning was still Friday's question: will the
  correction be rejected at the broken daily range floor, or accepted above it?

---

## 6. Proposed timeframe hierarchy

### 6.1 The responsibility of each timeframe

| Layer | Question it answers | Built from (existing code) | Changes when |
|---|---|---|---|
| **Daily (with weekly levels)** | *Where are we?* Daily structure, position against the daily range and key daily/weekly levels, ADR used today, exception days | Planner daily swings (`planner/structure.py`, 110 pips) and historical daily swings; daily/weekly pivots and the previous day's/week's high and low (`levels/current.py`, `planner/zones.py`); ADR (`planner/measure.py`); `analyser/day_direction.py` | At the 00:00 UK roll, or a confirmed daily close beyond a daily structure level |
| **4-hour** | *Which way is the journey going, and how far along is it?* Dominant direction, the current move (start, extreme, size in ADR), condition (impulse / correction / reversal risk), structural invalidation | STP's existing calculation, **read as context only**: `planner/assess.py` direction and condition, `planner/structure.py dominant_structure`. STP's opportunities and lifecycle are not used | Each finished 4-hour candle (the move's extreme also on each finished hourly candle, as the planner already does) |
| **Hourly** | *Is it trending or ranging, and between which boundaries?* Trend up / trend down / range / breakout / reversal developing; the boundaries; the protecting swing; the last failed breakout | The recorder's classification (`structure_watch/classify.py`) on the planner's hourly swings, with the corrections in §6.3 | A newly known hourly swing, or a boundary break confirmed by 2 five-minute closes (existing rule) |
| **5-minute** | *What is price doing within that structure right now?* The five existing states, **unchanged** | `analyser/states.py` exactly as deployed | Each finished 5-minute candle |
| **Tick** | *Execution:* triggers, executable price, stops and management | Engine, order sender, trade manager, unchanged | Each price |

**The rules between the layers:**
1. **Higher layers give context; lower layers give timing.** A layer never overwrites a higher layer.
2. **A lower layer can change a higher layer only through that layer's own confirmation rule.** Five-minute closes
   can confirm an hourly breakout (the existing 2-close rule), and an hourly close can confirm a 4-hour structure
   break (the existing rule). A 5-minute rejection or Bollinger reading never changes the hourly, 4-hour or daily
   layer.
3. **Each layer says when it was known.** Every field carries `known_utc` and comes from finished candles and known
   swings only.
4. **STP keeps its independence.** The context reads STP's structural *calculations* (functions with no side
   effects); it never reads or changes STP's opportunities, lifecycle or trades. STP directional authority and C2
   structural alignment stay off.

### 6.2 The persistent market context

A new part of the Market Analyser, **`analyser/context.py`**, builds one record per pair, after each finished
5-minute candle.

**Contents:**
- **Daily:** structure (up / down / mixed) and its last swings; position (inside, above or below the previous day's
  and week's range); the nearest daily/weekly levels above and below; ADR and today's range as a share of it;
  exception-day directions.
- **4-hour:** direction and why; condition; the current move (start swing, extreme, pips and ADR share);
  invalidation price.
- **Hourly:** state, direction, boundaries, the protecting swing, the last confirmed breakout or false breakout,
  since when.
- **5-minute:** the analyser's state, direction and trend type, since when (copied from the analyser, not
  recalculated).
- **Barriers:** the nearest Major and Moderate structural zones above and below price, from the planner's zone map
  (`planner/zones.py`, reused), with distance in pips and ADR share. *This only records barriers.* Projected
  destinations and journeys are Phase 2.
- **For every field:** `known_utc`, a one-line reason and the evidence, in the same style as the analyser's
  journal.

**Persistence:**
- The daily, 4-hour and hourly layers are **not reset at the weekly open**.
- At start-up the context is rebuilt from stored candles over a fixed look-back that already exists. The planner's
  own look-backs (`h4_swing_lookback_weeks`, `daily_swing_lookback_weeks`) and the level list's
  `turning_levels_lookback_weeks` are reused, so no new number is needed. The same candles give the same context: a
  replay stays exact, as the analyser's design requires.
- The **5-minute layer keeps its weekly start** (the analyser is not changed).

**Records** (same conventions as the analyser and the recorder):
- `data/analyser/<PAIR>/context/current.json`;
- an append-only `context_changes.jsonl` with `LIVE` or `RECONSTRUCTED` provenance;
- a daily review placed beside the recorder's review.

**Running and the switch:**
- It runs in its own low-priority process, as the recorder does, so it never holds up the price service or the
  engine.
- Switch: `MARKET_CONTEXT_OBSERVE`, off if left out.
- Nothing in trading reads the context. Using it (strategy admission, trade management) is a Phase 4 or Phase 5
  decision.

### 6.3 Corrections to the hourly layer

These apply to the context's hourly layer only. The recorder already running stays as it is, for comparison.

- **H-1. Hourly corrections are decided by hourly structure, not by the analyser.** A correction is a retracement
  that has not broken the protecting swing, measured on the hourly chart. The analyser's 5-minute call is recorded
  beside it but does not change it (F-8).
- **H-2. Equal swings are not a trend.** Two swing highs (or lows) within the existing break rule
  (`planner.break_beyond_pips`, 3 pips) of each other are "equal". They make a range boundary, not a lower high or a
  higher high. This reuses an existing number (F-6; Friday 20:55).
- **H-3. A failed breakout's extreme is not a higher high.** If the hourly layer has recorded a false breakout (the
  recorder's existing rule: 2 closes back inside), the extreme of that breakout marks the range's outer limit. It
  does not count as a higher high or lower low until price closes beyond it by the confirmation rule (F-6; Monday
  11:55).

H-2 and H-3 affect how the regime is classified, which overlaps with Phase 3. They are proposed here because,
without them, the hourly layer misdescribes two of the five key moments in the example. The owner may instead
choose
to defer them to Phase 3 (decision P1-D5).

### 6.4 Not proposed in Phase 1

- No change to the analyser's five states, its rules or its weekly start.
- No change to any strategy, filter, safety rule, stop, target or management rule.
- No change to STP, its files, its opportunities or its lifecycle.
- STP directional authority and C2 stay off.
- No reconciliation of the four hourly trend definitions inside the strategies. They are recorded (F-3) for the
  strategy admission phase.
- No destinations or projections (Phase 2), no transition logic beyond §6.3 (Phase 3), no exhaustion signals
  (Phase 6).
- No new indicator and no new tuned number.

---

## 7. Proposed changes for approval

| ID | Change | Where | Production effect |
|---|---|---|---|
| **P1-1** | Adopt the timeframe responsibilities and layer rules of §6.1 as the programme's reference | This document | None |
| **P1-2** | Build the Market Context (§6.2), observe-only, behind `MARKET_CONTEXT_OBSERVE` (off if left out), in its own process | `analyser/context.py` (new), a starter like `structure_watch/keeper.py`, its tests | None until switched on; even then, nothing in trading reads it |
| **P1-3** | Carry the daily, 4-hour and hourly layers across restarts and the weekly open by deterministic rebuild from stored candles, using existing look-backs | `analyser/context.py` | None |
| **P1-4** | Read the 4-hour layer from STP's existing direction and condition functions, as context only, without STP's opportunities or lifecycle | `analyser/context.py` imports `planner/measure.py`, `structure.py`, `assess.py`, `zones.py` | None. STP unchanged |
| **P1-5** | Hourly-layer corrections H-1, H-2, H-3 (§6.3) | `analyser/context.py` (the hourly layer, using `structure_watch/classify.py` rules) | None |
| **P1-6** | A daily context review: the layers' timeline beside the analyser's and the recorder's | Extend `structure_watch/review.py`, or a sibling review | None |
| **P1-7** | Housekeeping (owner's action, not mine): remove or annotate the four inert `.env` lines (F-10) | Production `.env` | Configuration text only; no behaviour change |

After approval, build and test happen on a branch. Deployment, switching on and any restart are separate approvals,
as always.

---

## 8. Functional acceptance criteria

Each criterion is checked on stored candles for Friday 4 December 00:00 to Tuesday 8 December, plus the
determinism tests. "Known-at-time" means the reading comes from finished candles and known swings only at the stated
time.

**Integrity**
- **FAC-1 (determinism).** A replay of the context to any time in the window gives the same record as a run that
  never stopped and as a run stopped and restarted part-way. Tested three ways, as the analyser's replay test does.
- **FAC-2 (known-at-time).** No field uses an unfinished candle or a swing whose `known_utc` is after the time
  asked. Tested by truncating the store at each hour of the window and comparing.
- **FAC-3 (persistence).** The daily, 4-hour and hourly layers at Sunday 6 Dec 21:00 equal those at Friday 4 Dec
  21:55. The 5-minute layer starts the week as the analyser does.
- **FAC-4 (no effect on trading).** With `MARKET_CONTEXT_OBSERVE` on or off, a trading replay of the window gives
  identical orders, refusals and management. No module under `trading/`, `strategies/`, `safety/`, `orders/`,
  `trade_manager/` or `stp/` imports `analyser/context.py` (an import test).
- **FAC-5 (STP unchanged).** STP's files, opportunities and records are byte-identical with the context on or off.
  `STP_AUTHORISES_ENTRIES` and the alignment check are not touched.
- **FAC-6 (isolation).** The context runs in its own low-priority process. A failure in it is logged and never
  stops or delays the price service.

**The example: functional readings (each known-at-time)**
- **FAC-7 (Fri 10:00).** Daily down, price below the previous day's low; 4-hour BEARISH with the current move from
  13035.6, at least 1.4 × ADR; hourly down.
- **FAC-8 (Fri 14:00).**
  - 4-hour BEARISH, CORRECTION_ACTIVE;
  - hourly: the range floor 12951.5 reclaimed, with an up leg from 12917.3;
  - the nearest barrier above is a Major zone that starts no more than 15 pips above price and includes the
    13000–13014 area (broken daily range floor, flipped 4-hour swing low).
- **FAC-9 (Fri 21:00 onwards).** The hourly layer does **not** read "established down trend" from swing highs
  13012.7 and 13010.5 (H-2: equal highs). It reads a range with its top at about 13012.7.
- **FAC-10 (Mon 00:00–08:00).** The hourly layer stays in one state (ranging) through the window. Boundary updates
  from newly known swings are allowed. The analyser's state changes in that window change nothing in the hourly,
  4-hour or daily layers.
- **FAC-11 (Mon 08:40).**
  - hourly: a confirmed breakout above 13012.7;
  - barrier: price inside the Major resistance zone that includes 13007.6–13018;
  - 4-hour: BEARISH, invalidation 13038.6, about 18 pips away (as recorded).
- **FAC-12 (Mon 09:25).** The hourly layer records the false breakout and returns to the range. The 4-hour layer is
  unchanged.
- **FAC-13 (Mon 12:00 to Tue 06:35).** The hourly layer reads ranging, with boundaries near 12975 and 13007 (outer
  limit 13020.5 marked as a failed breakout, H-3). It does not read "established up trend" at 11:55.
- **FAC-14 (explanation).** Every context change has a one-line reason and evidence. The daily review for 4, 7 and
  8 December shows the four layers side by side with the analyser's and the recorder's states.

The analyser's own replay and functional tests must still pass unchanged. That confirms the 5-minute states, the
direction rule and every strategy are untouched.

---

## 9. Decisions requested

| ID | Question | Recommendation |
|---|---|---|
| **P1-D1** | Adopt the timeframe hierarchy and layer rules (§6.1)? | Yes |
| **P1-D2** | Build the Market Context in the Market Analyser, observe-only, behind `MARKET_CONTEXT_OBSERVE` (P1-2, P1-3)? | Yes |
| **P1-D3** | Use STP's existing 4-hour calculations as read-only context, without STP opportunities or authority (P1-4)? | Yes |
| **P1-D4** | Make hourly corrections independent of the analyser's 5-minute calls (H-1)? | Yes |
| **P1-D5** | Equal swings (H-2, existing 3-pip rule) and failed-breakout extremes (H-3): in Phase 1, or deferred to Phase 3? | In Phase 1, so the hourly layer reads the example correctly |
| **P1-D6** | Accept the functional acceptance criteria of §8 as Phase 1's completion test? | Yes |
| **P1-D7** | Remove or annotate the four inert `.env` lines (owner's housekeeping)? | Annotate or remove at the next planned restart |

Phase 2 (price journey and projected destination) will not start without approval.

---

## Appendix A: Analyser state changes, Monday 7 December 00:00–08:00 (LIVE)

| Time | Change |
|---|---|
| 00:15 | consolidation → emerging up (rejection, 12987.8) |
| 00:30 / 00:55 / 01:20 / 01:45 / 02:05 | emerging down / up / down / up / down (rejections 0.3–1.4 pips beyond the reversal candle) |
| 03:15 / 03:35 / 03:55 / 04:15 / 05:05 | up / down / up / down / up |
| 05:15 / 05:20 | consolidation / emerging up |
| 05:45 / 06:00 / 06:35 | down / up / down |
| 07:05 | consolidation (2 closes back above R1 12991.1) |
| 07:55 | emerging up; 08:20 trend up, strong push |

Price from 00:00 to 08:00: 12975.3–12995.2.

## Appendix B: Sources

- Code at `92dc2be` (`/opt/autobot`, read only).
- `data/analyser/GBPUSD/state_changes.jsonl` (`LIVE_DECISION` lines, 4–8 Dec).
- `data/structure_watch/GBPUSD/events.jsonl` (`RECONSTRUCTED` on 4 Dec, `LIVE` from 6 Dec 21:00).
- `data/planner/GBPUSD/technical.jsonl` and `recommendations.jsonl`; `python -m planner show --at 2026-12-07T09:00:05Z`
  (read only).
- `data/candles/GBPUSD/` 1w, 1d, 4h, 1h, 5m.
- `data/records/GBPUSD/trades.jsonl` (trades opened 4–7 Dec; facts only).
- `live_review_20261207.md` in this repository.
