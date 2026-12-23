# STP and direct movement trades, Wed 23 December 2026: Part 1 (read only)

Asked by the owner on 23 December 2026. **Read only: nothing was built, and no code, setting, `.env` or service was
changed.** Fixes A and B are on hold by the owner's instruction; the definition questions are at the end, unanswered.

Live code: `f9ad055`, process 399658, started 22 Dec 23:02:40 UTC. Records read up to 09:15 UTC on 23 December. All
times UTC. The quotes are the bot's own records with long records cut to the fields that matter; no value is altered.

## Summary

1. **The 08:57 sell was the planner's opposite plan, entered by the sequential movement handover.** The buy reached the
   sell plan's zone; the bot closed the buy (+9.7 pips, £58.39) and sold within about a second.
2. **Nothing checked for price turning.** The sell went on the first price of that visit inside the zone, by 0.2 of a
   pip, while price was rising. The price movement analyser had this sell plan as **"contradicted", "failing"** on that
   same price. That reading was recorded only; it could not stop the order.
3. **The planner was not reading sell. It was reading BULLISH on the 4-hour**, on every plan live at 08:00 and 08:57. It
   labelled the buys "corrective reversal" and the sells "countertrend reversal". Its daily structure was down, noted
   only as a warning. So by the planner's own 4-hour label the 08:00 buy was with it and the 08:57 sell was against it.
   This differs from what Fix A assumes.
4. **The buy at 08:00 was entered because no sell plan was allowed at that moment**: the planner's 08:00 re-plan produced
   no sell.
5. **Both morning buys had little room, and the bot's records show it** (9.5 pips against a 25.9-pip stop; 7.8 pips
   against a 12-pip stop). Neither trade was subject to a room check.

## A. The 08:57 sell

### A1. Which strategy, deal ref, entry, stop, target, reason

STP structural, `AB261223085715-2ff7d2f9`, £10 a pip. The recorded open price is **12773.0**, not 12771.5; the bid was 12771.5 at
08:57:14.084, 0.3 seconds before the price that triggered the order. Stop 12789.5 (16.5 pips), target 12715.5 (57.5 pips).

```json
{"event": "opened", "reference": "AB261223085715-2ff7d2f9", "deal_id": "DIAAAAY6NLWREBY", "strategy": "STP structural", "direction": "sell", "size_gbp_per_pip": 10, "market_state": "emerging trend up", "opened_utc": "2026-12-23T08:57:15Z", "entry_price": "12773", "open_price": "12773.0", "stop_pips": "16.5", "stop_price": "12789.5", "take_profit_pips": "57.5", "take_profit_price": "12715.5", "steps": ["STP zone entry: SELL STP-GBPUSD-20261223-0245-242 (version 6, visit STP-GBPUSD-20261223-0245-242#t2.v3): the bid 12773 inside the authorised zone 12772.8-12783.5 on the tick at 08:57:14 UTC (bid 12773, ask 12773.9); stop 12789.5 (zone break 12786.5 + 3.0 pips), primary 12750, extended 12715.5, intermediate 12763.9"]}
```

### A2. Why the buy closed, the price and the result

Closed by the bot at **12773.0, +9.7 pips, £58.39**. The cause was the handover, not its target (12792.9) or its stop. The
stop had been moved to break-even in the same second.

```json
{"event": "closed", "reference": "AB261223080014-e8da654b", "strategy": "STP structural", "closed_utc": "2026-12-23T08:57:15Z", "open_price": "12763.3", "close_price": "12773.0", "close_reason": "completion of movement STP-GBPUSD-20261223-0715-244: terminal arrival at STP-GBPUSD-20261223-0245-242", "pips": "9.7", "gbp": "58.39", "result": "win", "minutes_open": 56, "closed_by": "bot", "stop_moves": [{"time_utc": "2026-12-23T08:57:14Z", "level": "12763.3", "pips": "0.0", "by": "break-even", "why": "8.3 pips up (break-even from 8.0): the stop moves to the open price 12763.3"}], "price_source": "IG's confirmation"}
```

The broker order record, in order:

```json
{"time_utc": "2026-12-23T08:57:14Z", "event": "stop move sending", "reference": "AB261223080014-e8da654b", "stop_level": "12763.3", "why": "8.3 pips up (break-even from 8.0): the stop moves to the open price 12763.3"}
{"time_utc": "2026-12-23T08:57:14Z", "event": "stop moved", "reference": "AB261223080014-e8da654b", "stop_level": "12763.3"}
{"time_utc": "2026-12-23T08:57:15Z", "event": "close sending", "reference": "AB261223080014-e8da654b", "size": "6.02", "why": "completion of movement STP-GBPUSD-20261223-0715-244: terminal arrival at STP-GBPUSD-20261223-0245-242"}
{"time_utc": "2026-12-23T08:57:15Z", "event": "closed", "reference": "AB261223080014-e8da654b", "size": "6.02", "level": "12773.0", "profit": 58.39}
{"time_utc": "2026-12-23T08:57:15Z", "event": "sending", "reference": "AB261223085715-2ff7d2f9", "direction": "sell", "size": "10.0", "checked_quote": {"bid": "12773", "offer": "12773.9"}}
{"time_utc": "2026-12-23T08:57:15Z", "event": "opened", "reference": "AB261223085715-2ff7d2f9", "direction": "sell", "size": "10.0", "stop_level": 12789.5, "level": "12773.0", "limit_level": 12715.5}
```

### A3. Was it the handover? Yes

Plan `STP-GBPUSD-20261223-0245-242`, SELL, zone **12772.8-12783.5** (Major). It became the current sell plan again at 08:30, and was
classed "terminal" because its zone contains the buy's destination, 12772.8:

```json
{"time_utc": "2026-12-23T08:30:21Z", "kind": "STP movement", "paper": false, "event": "current plans", "SELL": "STP-GBPUSD-20261223-0245-242", "BUY": "STP-GBPUSD-20261223-0400-243", "why": {"SELL": "kept", "BUY": "kept"}, "evaluated_utc": "2026-12-23T08:30:04Z"}
{"time_utc": "2026-12-23T08:30:21Z", "kind": "STP movement", "paper": false, "event": "class", "opportunity": "STP-GBPUSD-20261223-0245-242", "trade": "SELL", "cls": "terminal", "movement": "STP-GBPUSD-20261223-0715-244", "zone": ["12772.8", "12783.5"]}
{"time_utc": "2026-12-23T08:30:21Z", "kind": "STP zone entry", "paper": false, "event": "awaiting zone entry", "opportunity": "STP-GBPUSD-20261223-0245-242", "trade": "SELL", "version": 6, "zone": ["12772.8", "12783.5"], "visit": "STP-GBPUSD-20261223-0245-242#t2.v3", "why": "the bid 12758 outside the zone 12772.8-12783.5"}
```

At 08:57:14:

```json
{"time_utc": "2026-12-23T08:57:14Z", "kind": "STP movement", "paper": false, "event": "concluded", "origin": "STP-GBPUSD-20261223-0715-244", "direction": "BUY", "by": "terminal arrival", "at": "STP-GBPUSD-20261223-0245-242", "evidence": {"tick_utc": "2026-12-23T08:57:14.384Z", "bid": "12773", "ask": "12773.9", "primary": "12772.8"}}
{"time_utc": "2026-12-23T08:57:14Z", "kind": "STP movement", "paper": false, "event": "completion close", "trade": "AB261223080014-e8da654b", "direction": "buy", "price": "12773", "done": true, "half_done": false, "why": "terminal arrival at STP-GBPUSD-20261223-0245-242"}
{"time_utc": "2026-12-23T08:57:14Z", "kind": "STP movement", "paper": false, "event": "initiated", "movement": {"dir": "SELL", "origin": "STP-GBPUSD-20261223-0245-242", "lineage": "STP-GBPUSD-20261223-0245-242", "zone": ["12772.8", "12783.5"], "primary": "12750", "intermediate": "12763.9", "extended": "12715.5", "zone_break": "12786.5", "initiated_utc": "2026-12-23T08:57:14.947Z", "cause": "terminal arrival", "evidence": {"tick_utc": "2026-12-23T08:57:14.384Z", "bid": "12773", "ask": "12773.9", "primary": "12772.8"}, "state": "ADVANCING"}, "cause": "terminal arrival", "previous": null}
{"time_utc": "2026-12-23T08:57:14Z", "kind": "STP zone entry", "paper": false, "event": "inside zone", "opportunity": "STP-GBPUSD-20261223-0245-242", "trade": "SELL", "version": 6, "zone": ["12772.8", "12783.5"], "visit": "STP-GBPUSD-20261223-0245-242#t2.v3", "why": "the bid 12773 inside the zone: order sent (visit STP-GBPUSD-20261223-0245-242#t2.v3, version 6)"}
{"time_utc": "2026-12-23T08:57:14Z", "kind": "STP zone entry", "paper": false, "event": "position open", "opportunity": "STP-GBPUSD-20261223-0245-242", "trade": "SELL", "version": 6, "zone": ["12772.8", "12783.5"], "visit": "STP-GBPUSD-20261223-0245-242#t2.v3", "why": "opened AB261223085715-2ff7d2f9 at 12773.0 (visit STP-GBPUSD-20261223-0245-242#t2.v3, version 6)"}
```

Switches on, as read by the bot's own switch reader (`.env` last written 22 Dec 11:57, before the process started):
`STP_STRUCTURAL`, `STP_STRUCTURAL_ZONE_ENTRY`, `STP_BIDIRECTIONAL`, `STP_SEQUENTIAL_MOVEMENT` (this is the handover),
`STP_SEQUENTIAL_FAILED_PASSAGE` (on, not used here), `STP_INTRA_HOUR_PLANNING`, `STP_ZONE_ENTRY_VISIT_DEPARTURE`,
`STP_ONE_ENTRY_PER_PHYSICAL_VISIT`, `STP_ZONE_ENTRY_BOLLINGER_EXCEPTION`, `STP_EXACT_DESTINATION`.

### A4. The sell plan's 4-hour direction, daily structure and condition

- 4-hour direction: **NEUTRAL** when created at 02:45, **BULLISH** from 04:00, still so at the last re-check before the
  entry (07:00) and at 09:00.
- Condition: **CORRECTION_ACTIVE** throughout. Opportunity type: **countertrend reversal** from 04:00.
- Daily structure: **lower highs and lower lows**.

```json
{"id": "STP-GBPUSD-20261223-0245-242", "created_utc": "2026-12-23T02:45:03Z", "trade": "SELL", "dominant_direction": "NEUTRAL", "condition": "CORRECTION_ACTIVE", "opportunity": null, "expected_movement": "UP into resistance, then DOWN", "status_reason": "Major zone (4 families: moving average, pivot, session, structure) containing price, NEAR; the strongest class among the reachable zones, and the nearer of equals", "entry_zone": {"low": "12772.8", "high": "12783.5", "class": "Major"}, "destinations": {"intermediate": "12763.9", "primary": "12750", "extended": "12715.5"}, "invalidation": {"zone_break_close": "12786.5", "structure_break_close": "12805.6"}, "observations": {"daily_structure": "lower highs and lower lows: swing highs 13134.7 then 13062.8, swing lows 13010.1 then 12917.3", "h4_ema_stack": "mixed", "direction_rule_5m": {"side": "sell side", "reason": "price 12781.3 is below the pivot 12783.5 and below the 5m 100 EMA 12787.7"}}, "direction_evidence": ["4-hour structure: mixed: swing highs 12817.7 then 12802.6, swing lows 12711.6 then 12741.8"]}
{"time_utc": "2026-12-23T04:00:06Z", "event": "changed", "id": "STP-GBPUSD-20261223-0245-242", "why": "re-checked, still supported; changed: opportunity None to countertrend reversal", "plan": {"direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL", "reachability": "NEAR", "primary": "12750"}}
{"time_utc": "2026-12-23T07:00:06Z", "event": "supported", "id": "STP-GBPUSD-20261223-0245-242", "why": "re-checked: the structural basis still holds", "plan": {"direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL", "reachability": "PLAUSIBLE", "primary": "12750"}}
{"time_utc": "2026-12-23T09:00:06Z", "event": "changed", "id": "STP-GBPUSD-20261223-0245-242", "why": "re-checked, still supported; changed: primary destination 12750 to 12750.4; reachability PLAUSIBLE to NEAR", "plan": {"direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL", "reachability": "NEAR", "primary": "12750.4"}}
```

The planner's own 08:00 re-plan had declined this same sell zone, because its nearer destination had already been reached.
It then chose the plan again at 08:30:

```json
{"time_utc": "2026-12-23T08:00:07Z", "event": "analysis", "plan": {"direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "trade": "SELL", "zone": null, "no_recommendation": "the primary destination 12763.9 is already reached (the Wed 23 Dec 07:55 GMT 5-minute candle reached 12763.7, at or beyond the destination 12763.9 (zone 12754.0-12763.9; STP_EXACT_DESTINATION)); no recommendation is issued for a destination price has already reached (D-1 correction), so the zone 12772.8-12783.5 is not recommended"}}
```

### A5. Did anything check for price turning? No

The first price inside the zone after 08:20 was the one that triggered the order (stored prices, bid / ask):

```
08:57:11.194  12770.7 / 12772.2
08:57:14.006  12771.6 / 12773.1
08:57:14.084  12771.5 / 12773
08:57:14.214  12772.2 / 12773.1
08:57:14.283  12772.1 / 12773
08:57:14.384  12773   / 12773.9   <- bid inside 12772.8-12783.5: buy closed, sell sent
```

What the code checks before such a sell (`trading/stp_zone_entry.py`): the plan is current and live; its file and the price
are fresh; the bid is inside the zone; this visit has not been traded; the plan's destination, zone break and structure
break have not been hit; the Bollinger extreme exception; the account safety rules; every STP structural buy is closed.
None looks for a turn, a rejection or a closed candle; the module says so:

> "No bounce, rejection, reversal or confirmation candle, breakout trigger, market-analyser admission or per-candle
> "already fired" rule is applied."

The rule that looks at which way price arrived (rising or falling) applies only when no movement is active. It is not used
in a handover. It would not have stopped this sell, because price did arrive rising.

What the analyser recorded for this sell, on the price that triggered it:

```json
{"record": "STP-GBPUSD-20261223-0245-242", "record_pma": {"asof": "2026-12-23T08:57:14.384000+00:00", "state": "active", "verdict": "contradicted", "movement_status": "failing", "defining": {"kind": "deterioration_held_at_m5_close", "t": "2026-12-23T08:55:00+00:00", "relation": "contradicting", "validation": "frozen watcher latest-swing reference at the M5 close: passed validation C (21 vendor weeks, 5m frame-leg turns); its application to a strategy scenario is not independently validated", "basis": "m5_close"}, "price": "12773"}, "pma_direction": {"verdict": {"outcome": "unresolved", "why": "movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet", "category": "structural break"}, "immediate": {"category": "structural break", "confirmation": "developing", "leg": "down", "phase": "breach_held", "protected": "12762.4"}, "hourly": {"category": "range rotation", "state": "ranging", "direction": null, "relation_to_prevailing": null}, "prevailing": {"category": "temporary correction", "direction": "up", "condition": "CORRECTION_ACTIVE"}}}
```

The market state on the trade record is "emerging trend up".

**Afterwards:** price rose to 12786.1 bid / 12787.6 offer by 09:13:52, 1.9 pips short of the sell's 12789.5 stop on the offer.
The bot's records showed the sell still open at 09:15.

## B. The 07:15 plan and the sell plans live with it

At 08:00:14 the planner's file held four live plans:

| Plan | Trade | 4-hour direction | Condition | Type | Zone | Intermediate / primary / extended |
|---|---|---|---|---|---|---|
| 0245-242 | SELL | BULLISH (NEUTRAL at creation) | CORRECTION_ACTIVE | countertrend reversal | 12772.8-12783.5 | 12763.9 / 12750 / 12715.5 |
| 0400-243 | BUY | BULLISH | CORRECTION_ACTIVE | corrective reversal | 12740.7-12750 | 12754.0 / 12792.9 / 12809.2 at creation; primary 12772.8, extended 12792.9 from 05:00 |
| **0715-244** | **BUY** | BULLISH | CORRECTION_ACTIVE | corrective reversal | 12754.0-12763.9 | 12769.7 (12771.3 from 08:00) / 12772.8 / 12792.9 |
| 0745-245 | SELL | BULLISH | CORRECTION_ACTIVE | countertrend reversal | 12754.0-12763.9 | 12750 / 12750 / 12715.5 |

Plans 244 (buy) and 245 (sell) use the **same zone**, one as support and the other as resistance.

As issued:

```json
{"id": "STP-GBPUSD-20261223-0715-244", "created_utc": "2026-12-23T07:15:03Z", "trade": "BUY", "dominant_direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "corrective reversal", "expected_movement": "DOWN into support, then UP", "status_reason": "Major zone (3 families: pivot, session, structure) 2.8 pips away, NEAR; the strongest class among the reachable zones", "entry_zone": {"low": "12754.0", "high": "12763.9", "class": "Major"}, "destinations": {"intermediate": "12769.7", "primary": "12772.8", "extended": "12792.9"}, "invalidation": {"zone_break_close": "12751.0", "structure_break_close": "12738.8"}, "observations": {"daily_structure": "lower highs and lower lows: swing highs 13134.7 then 13062.8, swing lows 13010.1 then 12917.3", "h4_ema_stack": "mixed", "direction_rule_5m": {"side": "sell side", "reason": "price 12766.7 is below the pivot 12783.5 and below the 5m 100 EMA 12772.6"}}, "direction_evidence": ["4-hour structure: higher highs and higher lows: swing highs 12802.6 then 12813.1, swing lows 12711.6 then 12741.8", "warning: the daily structure (down) is against the 4-hour structure (up)"]}
{"id": "STP-GBPUSD-20261223-0745-245", "created_utc": "2026-12-23T07:45:03Z", "trade": "SELL", "dominant_direction": "BULLISH", "condition": "CORRECTION_ACTIVE", "opportunity": "countertrend reversal", "expected_movement": "UP into resistance, then DOWN", "status_reason": "Major zone (3 families: pivot, session, structure) containing price, NEAR; the strongest class among the reachable zones, and the nearer of equals", "entry_zone": {"low": "12754.0", "high": "12763.9", "class": "Major"}, "destinations": {"intermediate": "12750", "primary": "12750", "extended": "12715.5"}, "invalidation": {"zone_break_close": "12766.9", "structure_break_close": "12816.1"}, "observations": {"daily_structure": "lower highs and lower lows: swing highs 13134.7 then 13062.8, swing lows 13010.1 then 12917.3", "h4_ema_stack": "mixed", "direction_rule_5m": {"side": "sell side", "reason": "price 12761.7 is below the pivot 12783.5 and below the 5m 100 EMA 12771.8"}}, "direction_evidence": ["4-hour structure: higher highs and higher lows: swing highs 12802.6 then 12813.1, swing lows 12711.6 then 12741.8", "warning: the daily structure (down) is against the 4-hour structure (up)"]}
```

## C. Why the executor entered the buy at 08:00 and not the sell

Four things happened on the first price after the 08:00 planner file:

1. Until then an older buy movement (`STP-GBPUSD-20261222-1430-236`) was active. It held back the 07:15 buy as "aligned" and
   the 07:45 sell as "behind". At 08:00 it was invalidated.
2. The 08:00 hourly re-plan produced no sell (quoted in A4), so there was **no current sell plan**. A plan that is not
   current is never entered.
3. The buy was then the only candidate. The first-direction rule asks only which way price arrived. It had arrived falling,
   so "BUY qualifies".
4. The ask, 12763.6, was inside the buy zone by 0.3 of a pip, so the order was sent.

```json
{"time_utc": "2026-12-23T07:15:10Z", "kind": "STP zone entry", "paper": false, "event": "not an entry of the movement", "opportunity": "STP-GBPUSD-20261223-0715-244", "trade": "BUY", "version": 1, "zone": ["12754.0", "12763.9"], "visit": null, "why": "aligned with movement STP-GBPUSD-20261222-1430-236: not an independent opportunity (SQ-4)"}
{"time_utc": "2026-12-23T07:45:12Z", "kind": "STP zone entry", "paper": false, "event": "not an entry of the movement", "opportunity": "STP-GBPUSD-20261223-0745-245", "trade": "SELL", "version": 1, "zone": ["12754.0", "12763.9"], "visit": null, "why": "behind for movement BUY STP-GBPUSD-20261222-1430-236 (zone 12773.5-12782.8, primary 12809.2): not an entry (sections 3-5)"}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP movement", "paper": false, "event": "current plans", "SELL": null, "BUY": "STP-GBPUSD-20261223-0715-244", "why": {"SELL": "no recommendation at the hourly re-plan: no current plan", "BUY": "kept"}, "evaluated_utc": "2026-12-23T08:00:07Z"}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP movement", "paper": false, "event": "invalidated", "origin": "STP-GBPUSD-20261222-1430-236", "direction": "BUY", "candle_end_utc": "2026-12-23T08:00:00.000Z", "close": "12764.6", "zone": ["12773.5", "12782.8"], "closes_counted": 3, "note": "the break held for the window: no movement (V1); open positions keep their own management, no new exit (V4)"}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP movement", "paper": false, "event": "selection", "result": "BUY qualifies", "candidates": [{"opportunity": "STP-GBPUSD-20261223-0715-244", "trade": "BUY", "approach": "falling", "expected_movement": "DOWN into support, then UP", "qualifies": true}]}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP movement", "paper": false, "event": "initiated", "movement": {"dir": "BUY", "origin": "STP-GBPUSD-20261223-0715-244", "lineage": "STP-GBPUSD-20261223-0715-244", "zone": ["12754.0", "12763.9"], "primary": "12772.8", "intermediate": "12771.3", "extended": "12792.9", "zone_break": "12751.0", "initiated_utc": "2026-12-23T08:00:14.028Z", "cause": "initial selection", "evidence": {"approach": "falling", "tick_utc": "2026-12-23T08:00:14.023Z", "bid": "12762.1", "ask": "12763.6"}, "state": "ADVANCING"}, "cause": "initial selection", "previous": null}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP zone entry", "paper": false, "event": "not an entry of the movement", "opportunity": "STP-GBPUSD-20261223-0245-242", "trade": "SELL", "version": 6, "zone": ["12772.8", "12783.5"], "visit": null, "why": "superseded: the current SELL plan is none (design section 1: superseded plans are never entered)"}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP zone entry", "paper": false, "event": "not an entry of the movement", "opportunity": "STP-GBPUSD-20261223-0745-245", "trade": "SELL", "version": 1, "zone": ["12754.0", "12763.9"], "visit": null, "why": "superseded: the current SELL plan is none (design section 1: superseded plans are never entered)"}
{"time_utc": "2026-12-23T08:00:14Z", "kind": "STP zone entry", "paper": false, "event": "inside zone", "opportunity": "STP-GBPUSD-20261223-0715-244", "trade": "BUY", "version": 2, "zone": ["12754.0", "12763.9"], "visit": "STP-GBPUSD-20261223-0715-244#t1", "why": "the ask 12763.6 inside the zone: order sent (visit STP-GBPUSD-20261223-0715-244#t1, version 2)"}
```

The switches are those listed in A3. `STP_BIDIRECTIONAL` is why the planner issues both a buy and a sell plan.

The trade as opened (the 25.9-pip stop comes from `STP_TDST_STOP`, on):

```json
{"event": "opened", "reference": "AB261223080014-e8da654b", "deal_id": "DIAAAAY6NF7LGBX", "strategy": "STP structural", "direction": "buy", "size_gbp_per_pip": "6.02", "market_state": "trend down, slow grind", "opened_utc": "2026-12-23T08:00:15Z", "entry_price": "12763.6", "open_price": "12763.3", "stop_pips": "25.9", "stop_price": "12737.4", "take_profit_pips": "29.6", "take_profit_price": "12792.9", "steps": ["STP zone entry: BUY STP-GBPUSD-20261223-0715-244 (version 2, visit STP-GBPUSD-20261223-0715-244#t1): the ask 12763.6 inside the authorised zone 12754.0-12763.9 on the tick at 08:00:14 UTC (bid 12762.1, ask 12763.6); stop 12737.7 (zone break 12740.7 + 3.0 pips), primary 12772.8, extended 12792.9, intermediate 12771.3"]}
```

## D. What the analyser and the structural opportunity record said

**STP buy, 08:00.** Direction verdict: unresolved. The analyser's separate reading of the plan itself was "supported".
Structural opportunity: 9.5 pips of room to the Major zone against a 25.9-pip stop, 0.4 to 1, below the 0.5 reference.
STP structural is exempt from that check, so it was recorded only.

```json
{"record": "STP-GBPUSD-20261223-0715-244", "record_pma": {"asof": "2026-12-23T08:00:14.023000+00:00", "state": "active", "verdict": "supported", "movement_status": "continuing", "defining": {"kind": "progress", "t": "2026-12-23T07:55:00+00:00", "relation": "supporting", "validation": "tick-derived: not independently validated (validation B pending)", "basis": "tick"}, "price": "12762.1"}, "pma_direction": {"verdict": {"outcome": "unresolved", "why": "movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet", "category": "structural break"}, "immediate": {"category": "structural break", "confirmation": "developing", "leg": "down", "phase": "breach_held", "protected": "12762.4"}, "hourly": {"category": "range rotation", "state": "ranging", "direction": null, "relation_to_prevailing": null}, "prevailing": {"category": "temporary correction", "direction": "up", "condition": "CORRECTION_ACTIVE"}}}
{"direction": "buy", "entry": "12763.3", "recorded_only": true, "reference_min_rr": "0.5", "risk_pips": "25.9", "obstacle": {"low": "12772.8", "high": "12783.5", "class": "Major", "reference": "daily pivot 12783.5"}, "room_pips": "9.5", "available_rr": "0.4", "below_reference": true}
```

**Direct price movement buy, 07:50.** There is **no analyser or structural opportunity record for this trade**, and the
approved movement check in the order sender does not cover this strategy. Its own record has the higher timeframes:

```json
{"event": "opened", "reference": "AB261223075014-277f9a85", "deal_id": "DIAAAAY6NEKDFBU", "strategy": "direct price movement", "direction": "buy", "size_gbp_per_pip": 10, "market_state": "range rotation up", "opened_utc": "2026-12-23T07:50:15Z", "entry_price": "12765", "open_price": "12765.0", "stop_pips": "12", "stop_price": "12753.0", "take_profit_pips": null, "take_profit_price": null, "steps": ["EMA21 price cross; range rotation; MACD contracting (H1): watch for reversal; H1 RSI 33.5; M5 RSI 49.2; Major zone 12772.8-12783.5 lower 7.8 pips ahead"], "tick": {"signal_utc": "2026-12-23T07:50:14.219000+00:00", "why": "EMA21 price cross; range rotation; MACD contracting (H1): watch for reversal; H1 RSI 33.5; M5 RSI 49.2; Major zone 12772.8-12783.5 lower 7.8 pips ahead", "direct_destination": "12797", "higher_directions": {"1h": "unresolved", "4h": "up", "1d": "down", "1w": "down"}, "m5_direction": "down"}}
{"event": "closed", "reference": "AB261223075014-277f9a85", "strategy": "direct price movement", "closed_utc": "2026-12-23T08:05:04Z", "open_price": "12765.0", "close_price": "12759.0", "close_reason": "failed passage at turning_low 12759.8 (2.5 pips beyond) (IG's level)", "pips": "-6.0", "gbp": "-60.00", "result": "loss", "minutes_open": 14, "closed_by": "bot", "stop_moves": [], "price_source": "IG's confirmation"}
```

The nearest evidence is an LSR buy idea 19 seconds later at 12765.8. The analyser read unresolved, and there were 7.0 pips of
room against LSR's 18-pip stop. LSR was refused:

```json
{"time_utc": "2026-12-23T07:50:33Z", "kind": "tick strategy signal not taken", "paper": false, "strategy": "LSR", "direction": "buy", "why": "structure: the movement's destination, the range top 12797, is already reached (Market Intelligence: rejected, test 1, 16:05 UTC); continuing through it is a breakout, a different movement"}
{"record": "STP-GBPUSD-20261223-0715-244", "record_pma": {"asof": "2026-12-23T07:50:33.633000+00:00", "state": "active", "verdict": "supported", "movement_status": "continuing", "defining": {"kind": "progress", "t": "2026-12-23T07:45:00+00:00", "relation": "supporting", "validation": "tick-derived: not independently validated (validation B pending)", "basis": "tick"}, "price": "12764.3"}, "pma_direction": {"verdict": {"outcome": "unresolved", "why": "movement developing: price beyond the protected swing (breach episode open); no confirmed structure yet", "category": "structural break"}, "immediate": {"category": "structural break", "confirmation": "developing", "leg": "down", "phase": "breach_held", "protected": "12762.4"}, "hourly": {"category": "range rotation", "state": "ranging", "direction": null, "relation_to_prevailing": null}, "prevailing": {"category": "temporary correction", "direction": "up", "condition": "CORRECTION_ACTIVE"}}}
{"direction": "buy", "entry": "12765.8", "recorded_only": true, "reference_min_rr": "0.5", "risk_pips": "18.0", "obstacle": {"low": "12772.8", "high": "12783.5", "class": "Major", "reference": "daily pivot 12783.5"}, "room_pips": "7.0", "available_rr": "0.4", "below_reference": true}
```

**The bot's trend readings.** At 07:50, on the direct trade's record: hourly "unresolved", 4-hour "up", daily "down", weekly
"down", 5-minute "down". At 08:00 the hourly was "ranging" and the 4-hour still up. So the bot did not read all of the
higher charts as falling: it had the 4-hour as an uptrend in correction. The "trend down, slow grind" in the alert is the
5-minute market state.

## E. Questions for the owner, unanswered (nothing will be built until they are)

1. **Fix A: what decides that the planner is "reading sell"?** By its 4-hour direction on 23 December it was reading buy, so
   Fix A would have stopped the 08:57 sell and allowed the 08:00 buy. By its daily structure it was reading sell.
2. **Fix B: which timeframes decide the trend, and what applies when they disagree?** By the daily or weekly, both morning
   buys were counter-trend. By the 4-hour they were with the trend, so Fix B would not have touched them.
3. **Fix B: what part does the analyser's reading play?** It can describe, be required to confirm, or overrule the trend.
4. **Fix A: when is the condition met?** Either as soon as price is in the zone, or only once price has turned there. The 08:57
   sell is what "as soon as price is in the zone" does.
5. **Fix A: must price rise into the sell zone from below**, or is being inside it enough? (At 07:45 price was already inside.)
6. **Fix B: what counts as a structural level** (Major zones only, or all), **and which hourly swing points count?**
7. **Fix B: is the hourly Bollinger band the forming hour's or the last closed hour's?** What applies when price is already
   beyond the band, or nothing lies ahead?
8. **Should the handover itself stay?** Closing the first trade and opening the opposite one is the approved sequential
   movement design (18 December). Fix A as written changes it.
