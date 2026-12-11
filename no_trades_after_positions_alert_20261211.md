# Why AutoBot has not traded since 09:40 (Fri 11 Dec 2026)

Investigate-only. Nothing was restarted, and no code, config or order was changed. The only IG contact was the bot's own read-only IG records check at 14:15 UTC (see Q6). All times are UTC, which is UK time today.

## Answer

The 09:40 alert did **not** stop the bot from trading. When `GET /positions` fails, the code writes one "not checked at IG" line to the order journal, sends the Telegram alert and returns. It sets no flag, pause or "unsafe" state. The service has run without interruption since Thu 10 Dec 10:29:19. It has processed every 5-minute candle since 09:40, and the price stream has not dropped today. The status file shows `trading_on: true`, `paused: false` and no warnings. The failure happened once. The bot has had five of these failures before (12 Nov, 16 Nov, 26 Nov, 3 Dec, 4 Dec), and it kept opening trades after each one.

The bot has not traded since 09:40 because no idea passed the approved rules:
- Every idea from 09:35 to 14:05 was refused by the analyser state, the RANGING regime rule or a switched-off strategy.
- The one allowed idea, an STP structural SELL at 12:30, was refused by the order sender under D-8 (one trade per STP test). Test `STP-GBPUSD-20261211-0800-150#t1` had already been used by the 08:45 SELL, which was stopped out for −13.0 pips.

At 14:15, IG's open positions (none) matched the bot's own open trades (none).

## 1. Is the service running? Restarts or crashes today?

```
● autobot-prices.service - AutoBot live GBPUSD price stream and candle store
     Active: active (running) since Thu 2026-12-10 10:29:19 UTC; 1 day 3h ago
   Main PID: 2004286 (python)
```

Start, stop and failure lines in the journal from 10 Dec 00:00 onwards (`grep Started|Stopped|Main process exited|Failed|Deactivated`, plus the bot's own start and stop messages):

```
Dec 10 10:29:19 ... python[1982914]: ... autobot.prices.service: AutoBot price service stopped at Thu 10 Dec 2026 10:29:19 GMT.
```

That is the planned restart on 10 Dec, when 5f7365f was deployed. There are no start, stop or crash lines today: a grep of today's journal for `service started|service stopped|starting|Started AutoBot|Stopped AutoBot` returned nothing. PID 2004286 has run all day. The journal does not show systemd's own unit messages to the autobot user ("not seeing messages from other users and the system"). The unchanged PID and start time show there was no restart.

## 2. Log lines 09:35 to 09:50, and the error behind the alert

```
2026-12-11T09:35:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 09:30 GMT: buy O 12968.2 H 12969 L 12957 C 12958.4 | sell O 12965.6 H 12967.5 L 12955.5 C 12956.9
2026-12-11T09:35:00 ... autobot.levels: Levels updated: 60 levels in 25 groups (17 lined up).
2026-12-11T09:40:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 09:35 GMT: buy O 12958.5 H 12959.6 L 12949.1 C 12951.7 | sell O 12957 H 12958.1 L 12947.6 C 12950.2
2026-12-11T09:40:00 ... autobot.levels: Levels updated: 60 levels in 25 groups (17 lined up).
2026-12-11T09:40:03 ... autobot.orders: Order record: not checked at IG
2026-12-11T09:40:03 ... WARNING autobot.alerts: ALERT positions-not-read: IG's open positions could not be read (after the candle): GET /positions failed (no reply, ConnectionError). The bot's open trades were not checked against them.
2026-12-11T09:40:03 ... autobot.alerts: Telegram message sent (message 13602): AutoBot PROBLEM: IG's open positions could not be read (after the candle): GET /positions failed (no reply, ConnectionError). The bot's open trades were not checked against them.
2026-12-11T09:45:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 09:40 GMT: buy O 12951.6 H 12958 L 12949.9 C 12957.4 | sell O 12950.1 H 12956.5 L 12948.4 C 12955.9
2026-12-11T09:45:00 ... autobot.levels: Levels updated: 60 levels in 25 groups (17 lined up).
2026-12-11T09:50:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 09:45 GMT: buy O 12957.2 H 12960.9 L 12956.3 C 12957.2 | sell O 12955.7 H 12959.4 L 12954.8 C 12955.7
2026-12-11T09:50:00 ... autobot.levels: Levels updated: 60 levels in 25 groups (17 lined up).
```

Order journal (`data/orders/GBPUSD/orders.jsonl` line 2422):

```
{"time_utc": "2026-12-11T09:40:03Z", "event": "not checked at IG", "pair": "GBPUSD", "why": "after the candle", "error": "GET /positions failed (no reply, ConnectionError)"}
```

**There is no traceback, by design.** `ig/client.py:188-191` keeps only the exception's class name and discards the rest, including the underlying socket or DNS detail:

```python
        except requests.RequestException as e:
            self.calls.append(CallRecord(method, path, None))
            raise IGRequestError(f"{method} {path}", None, type(e).__name__) from None
```

So all that can be said is that `requests` raised a `ConnectionError` and IG sent no HTTP reply. The cause (a connection reset, DNS failure or similar) was not recorded.

## 3. What the code does when the positions check fails

The call comes from `trading/engine.py:306-307`, inside `on_candle`, after every 5-minute candle:

```python
            if self.trading_on:
                self.sender.reconcile("after the candle")   # the bot's open trades against IG's open positions
```

The failure branch is in `orders/sender.py:493-501` (`reconcile`):

```python
        with self._lock:
            try:
                positions = self._positions()
            except IGRequestError as e:
                self._record("not checked at IG", why=why, error=str(e))
                self.alerts.problem("positions-not-read", f"IG's open positions could not be read ({why}): {e}. "
                                                          "The bot's open trades were not checked against them.")
                return []
```

`alerts.problem` (`alerts/telegram.py:175-178`) only logs and sends Telegram:

```python
    def problem(self, key: str, text: str) -> SendResult:
        log.warning("ALERT %s: %s", key, text)
        msg = f"AutoBot PROBLEM: {text}"
        return self.telegram.send(msg, key) if self.telegram else SendResult(False, "Telegram not set up")
```

**No flag, block or unsafe state is set.** Nothing is assigned except the journal row. The method returns an empty list (no trades found gone at IG), and `on_candle` goes on to `_take_recovered`, `_take_gone`, `_after_bars` and `_take_corrections` as normal. Since nothing is set, nothing needs to be cleared. The live status file confirms it (`data/trading/GBPUSD/status.json`, generated 14:14:47Z):

```
 "trading_on": true,
 "paused": false,
 ...
 "open_trades": [],
 ...
 "warnings": []
```

The failure happened only once. The order journal has no further "not checked at IG" row after 09:40:03, and no further `positions-not-read` alert appears in the journal.

**The same failure happened before, and trading continued.** Every "not checked at IG" row in the order journal:

```
{"time_utc": "2026-11-12T17:40:02Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
{"time_utc": "2026-11-16T21:05:02Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
{"time_utc": "2026-11-26T12:20:02Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
{"time_utc": "2026-12-03T07:10:03Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
{"time_utc": "2026-12-04T19:00:03Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
{"time_utc": "2026-12-11T09:40:03Z", "event": "not checked at IG", ... "error": "GET /positions failed (no reply, ConnectionError)"}
```

(`grep -c` gives 6 rows, all shown.) Trades opened after the 3 Dec failure:

```
2026-12-03T08:14:18Z Bollinger bounce 5m sell
2026-12-03T09:25:05Z session sweep buy
2026-12-03T10:45:12Z Bollinger bounce 5m sell
2026-12-03T16:15:04Z Bollinger bounce 5m sell
```

The next opens after the 4 Dec 19:00 failure were on Monday 7 Dec (`2026-12-07T06:20:42Z`, `2026-12-07T08:02:40Z`), after the weekend.

## 4. Is the bot still processing candles? Is the price stream connected?

The newest candles at the time of the check:

```
Dec 11 14:10:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 14:05 GMT: buy O 12942.7 H 12945.3 L 12941.4 C 12942.2 | sell O 12941.2 H 12943.8 L 12939.9 C 12940.7
Dec 11 14:15:00 ... autobot.prices: [GBPUSD] Stored 5m Fri 11 Dec 14:10 GMT: buy O 12942.3 H 12946.1 L 12940.6 C 12941.2 | sell O 12940.8 H 12945 L 12939.1 C 12939.7
```

Hourly candle and analyser after 09:40:

```
2026-12-11T10:00:00 ... Built 1h Fri 11 Dec 09:00 GMT: ... (from 12 of 12 5-minute candles)
2026-12-11T10:00:01 ... autobot.analyser: [GBPUSD] Market state: Fri 11 Dec 09:55 GMT  emerging trend (up): rejected at a level: closed 12962.9 above the reversal high 12956.5; trigger at above 12963.6
Dec 11 14:00:00 ... Built 1h Fri 11 Dec 13:00 GMT: ... (from 12 of 12 5-minute candles)
Dec 11 14:00:04 ... autobot.analyser.context: [GBPUSD] Market context: 2 change(s); hourly ranging (none): the developing reversal up stalled: no new high beyond 12972.4 for 24 candles; a range between its extreme and the broken level: 12918.1 - 12972.4.
```

Hourly stream status. The tick count keeps rising, and connections, drops and re-logins have stayed the same all day (the 1 drop happened before today):

```
2026-12-11T09:31:19 ... Status: 95684 ticks ... 276 five-minute candles stored since start; last tick Fri 11 Dec 2026 09:31:19 GMT: buy 12965.8 sell 12964.3.
2026-12-11T09:31:19 ... Stream connections 2, drops 1, re-logins 0.
2026-12-11T10:31:20 ... Status: 101074 ticks ... 288 five-minute candles ...; last tick Fri 11 Dec 2026 10:31:17 GMT: buy 12965.5 sell 12964.
2026-12-11T11:31:20 ... Status: 105123 ticks ... 300 five-minute candles ...; last tick Fri 11 Dec 2026 11:31:19 GMT
2026-12-11T12:31:20 ... Status: 108682 ticks ... 312 five-minute candles ...; last tick Fri 11 Dec 2026 12:31:20 GMT
2026-12-11T13:31:20 ... Status: 112233 ticks ... 324 five-minute candles ...; last tick Fri 11 Dec 2026 13:31:20 GMT
2026-12-11T13:31:20 ... Stream connections 2, drops 1, re-logins 0.
```

The status file's live price is `"bid": "12939.4", "offer": "12940.9", "time_utc": "2026-12-11T14:14:47Z"`. The stream is connected and the engine is processing each candle. The decision journal has idea rows at every 5-minute mark (Q5).

## 5. Setups found since 09:40, and why each was not traded

From `data/records/GBPUSD/decisions.jsonl` (kind `idea`, plus `order` rows), 09:35 to 14:05:

```
09:35 Asian range breakout | buy | 12957 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
09:40 Asian range breakout | buy | 12950.1 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
09:45 Asian range breakout | buy | 12955.7 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
09:50 Asian range breakout | buy | 12955.6 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
09:55 Asian range breakout | buy | 12956.1 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
10:00 Bollinger bounce 5m | buy | 12963.6 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m
10:00 Bollinger bounce 5m | buy | 12963.6 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m
10:00 Asian range breakout | buy | 12962.8 | allowed= False | its switch STRATEGY_ASIAN_RANGE_BREAKOUT is off
10:05 Bollinger bounce 5m | buy | 12970.4 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m; regime REVERSAL RISK down: the entry 12970.4 is past the band at the bottom (the journey was rejected at 12950.0-12960.3 (07:55, test 1)): at or above the inner zone Moderate 12968.8-12978.6 (4-hour swing low 12971.3 (former support, now resistance)): chasing after the rejection
10:15 range trade | sell | 12963.9 | allowed= False | the analyser's state is emerging trend, which does not allow range trade
10:20 Bollinger bounce 5m | sell | 12961.4 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m   (x3)
10:35 Bollinger bounce 5m | buy | 12967.2 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m   (x2)
10:45 Bollinger bounce 5m | sell | 12962.2 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m   (x2)
10:50 Bollinger bounce 5m | sell | 12954.4 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m
11:05 slow grind | sell | 12955.2 | allowed= False | the analyser's state is emerging trend, which does not allow slow grind
11:45 Bollinger bounce 5m | buy | 12959.6 | allowed= False | the analyser's state is emerging trend, which does not allow Bollinger bounce 5m   (x2)
12:15 Bollinger bounce 5m | buy | 12961.4 | allowed= False | regime RANGING 12918.1-12972.4: a buy needs the range's latest edge event at the bottom (testing or rejected), and there is none yet   (x2)
12:20 Bollinger bounce 5m | buy | 12962.4 | allowed= False | regime RANGING 12918.1-12972.4: a buy needs the range's latest edge event at the bottom (testing or rejected), and there is none yet
12:34 STP structural | sell | 12955.5 | allowed= True |
12:34:14 KIND order {"strategy": "STP structural", "direction": "sell", "result": "safety refused", "reference": "", "reasons": ["STP opportunity test STP-GBPUSD-20261211-0800-150#t1 already traded (one trade per test, D-8)"], "level": null, "stp_key": "STP-GBPUSD-20261211-0800-150#t1"}
12:30 Bollinger bounce 5m | sell | 12955.5 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet   (x2)
12:30 range trade | sell | 12955.5 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet
12:30 STP structural | sell | 12955.5 | allowed= True |
12:50 Bollinger bounce 5m | buy | 12960.1 | allowed= False | regime RANGING 12918.1-12972.4: a buy needs the range's latest edge event at the bottom (testing or rejected), and there is none yet   (x2)
12:55 Bollinger bounce 5m | buy | 12963.1 | allowed= False | regime RANGING 12918.1-12972.4: a buy needs the range's latest edge event at the bottom (testing or rejected), and there is none yet
13:05 range trade | sell | 12958.7 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet
13:10 Bollinger bounce 5m | sell | 12955.6 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet   (x3)
13:10 range trade | sell | 12955.6 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet
13:15 Bollinger bounce 5m | sell | 12952.1 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet
13:30 Bollinger bounce 5m | sell | 12948.8 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet
13:35 Bollinger bounce 5m | sell | 12947.4 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet
13:40 New York open reversal | sell | 12946.6 | allowed= False | its switch STRATEGY_NEW_YORK_OPEN_REVERSAL is off; regime RANGING 12918.1-12972.4: a sell needs ... none yet
13:55 slow grind | sell | 12944.4 | allowed= False | the analyser's state is emerging trend, which does not allow slow grind
13:55 Bollinger bounce 5m | sell | 12943.9 | allowed= False | regime RANGING 12918.1-12972.4: a sell needs ... none yet   (x2)
14:00 Bollinger bounce 5m | sell | 12943.6 | allowed= False | regime RANGING 12897.3-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet   (x2)
14:00 New York open reversal | sell | 12945 | allowed= False | its switch STRATEGY_NEW_YORK_OPEN_REVERSAL is off; regime RANGING 12897.3-12972.4: a sell needs ... none yet
14:05 Bollinger bounce 5m | sell | 12940.5 | allowed= False | regime RANGING 12897.3-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet
14:05 New York open reversal | sell | 12941.2 | allowed= False | its switch STRATEGY_NEW_YORK_OPEN_REVERSAL is off; regime RANGING 12897.3-12972.4: a sell needs the range's latest edge event at the top (testing or rejected), and there is none yet
```

(Rows with identical text at the same minute are shown once with a count. "... none yet" stands for the same RANGING wording as the line above.)

Summary of the reasons:
- **Switch off:** Asian range breakout and New York open reversal.
- **Analyser state "emerging trend" (about 10:00 to 11:45, and slow grind at 13:55):** Bollinger bounce 5m, range trade and slow grind.
- **Regime RANGING edge rule (12:15 onwards):** Bollinger bounce 5m and range trade.
- **The only allowed idea:** STP structural SELL at 12:30. The order sender refused it at 12:34:14 under D-8. The test key `STP-GBPUSD-20261211-0800-150#t1` had been used by the 08:45:15 SELL (`"stp_key": "STP-GBPUSD-20261211-0800-150#t1"`, opened 12954.3), which IG stopped at 12967.3 at 08:56:44, −13.0 pips.

No idea came from EMA pullback, breakout or level reversal after 09:40.

Today's trades before 09:40, for context: breakout BUY 07:10, take profit +50.0 pips; STP structural SELL 08:45, stopped −13.0 pips. Status file: `"trades": 2, "wins": 1, "losses": 1, "pips": "37.0", "gbp": "370.00"`.

## 6. Read-only IG check of open positions, now

The call was made through the bot's own IG records check (`orders/ig_records.py`), which runs inside the price service on its existing IG login. Its notes say a second login must never be used, so no separate session was opened. A request file was dropped into `data/orders/` for the window 09:30 to 14:15:26. The check made four read-only GETs: activity, transactions, **positions** and funds. That is more than the single `GET /positions` asked for. It is the only route that avoids a second login, and none of the four GETs changes anything. It also sent the usual one-line Telegram summary (message 13603).

Result (`data/orders/ig_check_result.2026-12-11_1415.json`):

```
 "asked_utc": "2026-12-11T14:15:27Z",
 "activity": [],
 "transactions": [],
 "open_positions": [],
 "funds": {
  "balance": 95543.61,
  "available": 95543.61,
  "profitLoss": 0.0,
  "deposit": 0.0
 },
 "finished_utc": "2026-12-11T14:15:27Z"
```

```
Dec 11 14:15:27 ... autobot.orders.ig_records: IG records check done: 0 activities, 0 transactions, 0 open positions.
```

**The call succeeded.** IG shows 0 open positions and no activity or transactions since 09:30. The bot's record also shows no open trades (`"open_trades": []`). The last close in the order journal is the breakout take profit at 08:57:37, and the funds then were `"available": "95543.61"`, the same as IG's figure now. **They match.**

## 7. IG login or auth errors today

None. A grep of today's journal for `401|403|client-token-invalid|client-suspended|api-key-disabled|security-token|IGLoginFailure|re-login|login` matched only the hourly lines `Stream connections 2, drops 1, re-logins 0.` (00:31 to 13:31). The IG check at 14:15 succeeded on the existing session.

## Observations (no action taken)

- The alert's wording ("The bot's open trades were not checked against them") is accurate. At 09:40 the bot had no open trades, so the missed check could not have hidden anything.
- The connection error's detail is discarded by `raise ... from None` with only `type(e).__name__` kept (`ig/client.py:191`). Logging `str(e)` would show the network cause next time. This is noted only; it is not a recommendation to change anything now.
