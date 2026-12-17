# EMA Pullback R-B restoration: intrabar touch, immediate arming, tick-level entry (design for approval, 17 Dec 2026)

**Owner, 17 Dec 2026:**
- "Proceed on the basis of R-B".
- "Prepare the restoration of genuine intrabar EMA8 touch recognition, immediate setup arming and tick-level entry execution. The replay machinery must accommodate the strategy, not the other way around".
- Retain: multiple trades, current trade management, the end-of-day close.
- No alternative exit methods, no second engine, no unnecessary options.
- No stake change.

**Sources:**
- the agreed design 3.2 (`docs/DESIGN.md:149-156`);
- 161's audited rules (`ema_pullback_audit_for_new_bot_20261106.md` §4.1, §5.1, §5.3: `intrabar.py:17-37`, `entry.py:1-13`, `config.py:306-316`, `service.py:1785-1812`);
- `PROVENANCE.md`.

Nothing is built or deployed. This is the design only.

## 1. What changes, and what does not

| | Today (167) | Restored (switch on) |
|---|---|---|
| Touch | A finished candle whose low reached the 8 EMA | **The first tick** in the forming candle at or beyond the live 8 EMA (161 `intrabar.py:30-37`: "fires AT MOST ONCE per forming bar") |
| Arming | When the touch candle closes | **At the touch tick** |
| Entry level | 3 pips beyond the 5 completed candles before the touch candle | Unchanged; frozen at arming (161 `entry.py`) |
| Entry | From the next candle (live check on copies of the strategy) | **The first tick that reaches the entry, the touch candle included**, sent to the order sender on that tick |
| 21 EMA cancel | On a close (or immediately, with `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS`, checked once a second) | Immediately, **on every tick**, in the order of section 2 |
| Expiry | Candles starting less than 20 minutes after the touch candle | 20 minutes after **the touch tick** (161 `SETUP_MAX_AGE_SECONDS=1200` from `trigger_ts`) |

**Unchanged:**
- step 0 (hourly) at arming, from the last finished hourly candle;
- admission at entry (analyser state, direction rule, regime, entry filters, safety rules);
- several setups and trades at once;
- stop 12 and take profit 30/100 with the lock;
- the 20:30 close;
- £10/pt.

The live 8 EMA and 21 EMA move with the price: `EMA_live = EMA_prev + α(price − EMA_prev)`. So the price is at or beyond the live EMA **exactly when** it is at or beyond the last finished candle's EMA. Those two finished values are therefore the touch line and the cancel line for the whole forming candle, with no rounding or path ambiguity.

## 2. Chronology on each tick (one buy setup; a sell is the mirror)

The strategy object itself is driven by **every tick the stream delivers** (`Trading.on_tick`, as the tick strategies and the STP zone entry), not by copies once a second. Price is the bid, the chart side, as today for every EMA pullback test. On each tick, in this order:

1. **Expire** waiting setups armed more than 20 minutes ago.
2. **Cancel** any waiting setup when the tick is below the 21 EMA line (`EMA_PULLBACK_CANCEL_ON_EMA21_CROSS` on). With that switch off, a setup is cancelled only by a candle closing below the 21 EMA, as in 161.
3. **Enter**: a waiting setup whose entry the tick reaches becomes an idea at once. It goes through admission and the order sender on this tick (market order). The setup ends whether it is sent or refused.
4. **Touch**: if no buy setup has armed in this forming candle, step 0 qualifies a buy, and the tick is at or below the 8 EMA line, a setup **arms now**, unless the tick is also below the 21 EMA line, in which case it is cancelled at once.

A later tick in the same candle can reach the entry (step 3), so an entry inside the touch candle is possible, as in 161.

- Within one tick, cancellation comes before entry. For a buy the two cannot both hold on one tick unless the entry is below the 21 EMA, which is a degenerate setup.
- A setup whose entry was reached and sent is no longer waiting, so a later crossing does not affect the trade. From then on it is managed exactly as today.

The rule "the touch candle's close beyond the 21 EMA cancels" is kept when the immediate cancel is off, because it was 161's rule. When the immediate cancel is on, step 2 makes it redundant.

## 3. Finished candles, restarts and stream gaps (live)

- When a 5-minute candle finishes, the strategy only updates its lines (8 and 21 EMA, the last 5 completed candles). It does **not** arm or enter from the candle, so nothing is sent late. The EMA pullback is taken out of the once-a-second copy check, so nothing is sent twice.
- **Stream gap** (no tick for more than `tick_strategies.max_gap_seconds` while the market is open, the existing tick-log rule): touches and entries in the gap are not seen and are recorded as "not seen: no live prices".
  - A waiting setup survives a gap unless the 21 EMA was crossed in it. A crossing is detected from the finished candle's low or high, and the setup is then cancelled.
- **Start-up:** waiting setups are rebuilt from the broker tick log on disk (data/ticks, kept since 14 Dec), fed through the same code. Where the log does not cover the 20 minutes before start-up, nothing is armed until a fresh touch.

## 4. Replay accommodates the strategy

- **Broker ticks** (data/ticks, from 14 Dec): the replay feeds each tick to the same object, in order. This is identical to live.
- **History before 14 Dec:** the research tick store (broker-like ticks from vendor prices, 2024–2026, `research/tick_replay.py`) is fed the same way.
- **Candle-only replay**, where no ticks exist: each setup direction is walked along an **adverse-first path** inside each candle (for a buy: open, low, high, close; for a sell: open, high, low, close), with the same four steps at each point. This is the 161 register's own replay convention ("adverse-first synthetic path … a scenario, not a historical fact"). Reports must label candle-only results as such.

The existing replay checks that "the live check gives the same ideas as the finished candle" no longer apply to the EMA pullback when the switch is on. They are replaced by "tick replay = live" tests on the recorded broker ticks.

## 5. Hourly slope and separation: verified against 161

The audited 161 rules are identical to 167's step 0:

| Rule | 161 | 167 |
|---|---|---|
| EMAs | 8/13/20 | 8/13/20 |
| Order | 8 > 13 > 20 | Same |
| Each EMA rising vs the previous hour | Yes | Yes |
| Signed 3-hour slope of each EMA | ≥ 0.16 pips/hour | Same (signed since the 6 Dec restoration) |
| Gaps | 8–13 ≥ 0.25 pips, 13–20 ≥ 0.20 | Same |
| Checked | At arming only; never cancels later | Same (`EMA_PULLBACK_RECHECK_AT_OPEN` off) |

- The legacy percentile thresholds in 161's `H1Qualification` never gated (audit §11.8).
- The trend-only, slope-direction, no-gap-minimum and R3/S3 switches stay as they are.
- **One open point: price basis.** 167 uses broker bid hourly candles. 161 rolled its own 5-minute archive into hours on a basis the audit does not state.
  - On the same broker candles, bid-based and mid-based verdicts differ in 145 of 2,084 hours (7%, 19 Aug – 17 Dec, `h1_basis.txt`).
  - Bid is kept unless 161's code shows otherwise. That needs the repository.

## 6. Directional accuracy (continued; diagnostic only)

All 303 recorded EMA pullback ideas, 9 Nov – 16 Dec, measured on whether the bid moved 12 pips the idea's way before 12 against (`direction.txt`):

| Decided by | Ideas | 12 with first | 12 against first | With / (with + against) |
|---|---|---|---|---|
| Allowed | 104 | 48 | 46 | **51%** |
| Blocked by the analyser's state (consolidation 109, emerging trend 62, ranging 6, other state reasons 18) | 195 | 52 | 86 | **38%** |

On this evidence, the analyser's state removes worse-directed ideas rather than good ones. Your approved direction controls stay as they are.

The controls 161 actually used:
- a veto on an opposing session trend;
- **a gate requiring a positive watch state** (TREND_TRADING or CONTINUATION_CONFIRMED; audit §4.1 step 0.5).

So 161 was not veto-only either.

## 7. Stale-quote and slippage safeguards (continued)

Evidence from 167's 49 live EMA pullback entries (9 Nov – 16 Dec, `fills.txt`):
- every one was sent on the stream's tick within the same second;
- fills ranged from 2.2 pips better to 0.9 pips worse than the triggering tick's executable price;
- none was more than 1 pip worse;
- none of the 105 orders was rejected by the broker.

Neither 161 guard would have refused any of them.

Tick-level entry raises the value of both guards, because a stalled stream (16 Dec 23:57: 129 s silent) can deliver an old tick, and a fast market can jump past the entry. **Proposed, as part of the restored behaviour, with no new switch:**
- **Stale quote:** refuse when the triggering tick is more than 3 s old at sending (161 `QUOTE_MAX_AGE_SECONDS=3`).
- **Slippage:** refuse when the triggering tick is more than 2 pips beyond the entry (161 `MAX_ENTRY_SLIPPAGE_PIPS=2`).
- A refused setup ends, as a refusal does today.

The values would go in `settings.toml`, not `.env`.

## 8. Configuration

- **One new switch:** `EMA_PULLBACK_INTRABAR` (off if left out). With it off, the bot behaves exactly as today.
- It works with the already-built `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS`:
  - **both on:** your specification (intrabar arming and entry, immediate cancel);
  - **intrabar on, immediate cancel off:** 161's original close-only cancellation.
- When `EMA_PULLBACK_INTRABAR` is on, the immediate-cancel check moves from the once-a-second price to every tick (section 2). The cancel's rules are unchanged.

## 9. Build and tests (after approval)

**Code:**
- `strategies/ema_pullback/strategy.py`: `on_tick` (the four steps), the candle role, the adverse-first candle path;
- `trading/engine.py`: every tick goes to the strategy, out of the copy check;
- `strategies/replay.py`: tick-driven runs; start-up from the tick log;
- the order sender's two guards for this strategy;
- the switch, `.env.example` and `docs/SETTINGS.md`;
- dashboard notes for touch, arm, cancel, expire and entry with tick times.

**Tests:**
- every step of section 2, including a touch and an entry in the same candle;
- a cross before an entry; an entry before a cross;
- expiry from the touch tick; one arming per candle per direction;
- stream gaps; start-up from the tick log;
- the two guards;
- off = unchanged;
- tick replay of the recorded broker ticks 14–17 Dec = live engine behaviour on the same ticks.

**Commit and deployment:** the full suite runs at commit (one at a time). Deployment only with your approval, with an owner restart.

## 10. Decisions requested

1. Approve the design (sections 1–4, 8). In particular:
   - 20-minute expiry from the touch tick;
   - one arming per candle per direction;
   - no late sending after a stream gap;
   - adverse-first paths for candle-only replays.
2. Approve the two safeguards in section 7: 3 s and 2 pips, no new switch.
3. Price basis: keep bid for the hourly and 5-minute tests until 161's code is readable. This needs the deploy keys, which GitHub still rejects.
