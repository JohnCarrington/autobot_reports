# STP dashboard executions, replay minimum stop distance, and the missed 14:00 SELL (11 December 2026)

Brief: implement proposals 1 and 3 of report 380da54, with proposal 2 as research only. Broker figures come from the IG DEMO
records. Replay figures are labelled **replay** and only check code on named trades.

Running IG DEMO trading was untouched: autobot-prices PID 2004286 on 5f7365f; `.env`, trading configuration and entry
rules unchanged; no restart of the price service.

---

## 1. STP dashboard: fills and refused triggers per recommendation (deployed)

**Commit:** `810ce30` on deploy-23nov (built and fully tested in a clean worktree, then fast-forwarded
into /opt/autobot). **Deployed:** 11 Dec 08:53:11 UTC: dashboard process only restarted (PID 1648593 → 2042106); autobot-prices untouched (PID 2004286).

What changed (dashboard only; no trading, order, planner or strategy code):

- `dashboard/stp_trades.py` (new, read only) reads the live trade ledger and the decision journal. Per recommendation
  it gives:
  - **Fills:** the open time, direction, IG fill, trigger, close time, close price, pips, £, how it closed, and the STP key.
    Later close corrections are applied.
  - **Refused triggers:** the time, direction, trigger price, the check that refused it, and the recorded reason. This
    covers "STP structural refused" at the entry zone and order checks such as the trading hours, matched by STP key.

  Paper lines are never shown.
- `/api/stp/recommendation` carries `executions`. The overview's opportunity rows and the history rows carry the
  counts and net pips.
- **Structural trading status is shown separately from the authorisation switch:**
  - a new flag reads "STP STRUCTURAL STRATEGY: TRADING ON IG DEMO", or PAPER, PAUSED or OFF;
  - the Stage A flag now says only that STP does not authorise other strategies' entries (`STP_AUTHORISES_ENTRIES` off).
- STP tab: an "STP structural" column in the opportunities and history tables, and fills and refused-trigger tables in
  each recommendation's lifecycle panel. The main card shows both flags.
- Display fix: a price directly before a colon ("13037.3: not opened") is now converted whole. It used to show as
  "1.30370.3".

**Tests**
- New functional tests on the real 9–10 Dec records, plus the dashboard and STP suites.
- Two existing review tests (R4, R7) were updated deliberately. They encoded the old Stage A wording and the exact
  `mode()` keys, both of which this owner-requested change alters.
- Full suite in a clean worktree: 3612 passed, 3 skipped (pre-commit hook, 1 h 31 min).
- In /opt/autobot itself the hook also failed 3 tests that have nothing to do with this change. Two scan tests trip over
  an ignored replay code copy at `data/research/replay/step3_restore_20261115/` (dated 15 Nov). The third is an
  untracked test from another session, `tests/technical/test_tick_replay.py` (11 Nov), which imports a missing module.
  I left all of them alone.

**Live verification of the deployed tab** (11 Dec 08:53 UTC, live API on 127.0.0.1:8766):

- Overview: stage "STAGE A — STP DOES NOT AUTHORISE OTHER STRATEGIES' ENTRIES (STP_AUTHORISES_ENTRIES OFF)"; separately
  "STP STRUCTURAL STRATEGY: TRADING ON IG DEMO" (on, DEMO, not paused).
- **-137** (STP-GBPUSD-20261210-0000-137): 1 fill, 8 refused, net −16.2.
  - FILL 07:46:18 BUY, IG 1.30353 → 1.30191 at 08:07:39, **−16.2 pips** (−£162.00), key #t1.
  - Refused at the entry zone at 00:56, 01:50, 06:05 and 06:36. For example, at 06:05 the trigger was 1.30365 and the
    ask 1.30380 was outside the entry zone 1.30276–1.30373.
  - Refused by the trading hours at 02:31, 04:45, 05:06 and 05:10.
- **-130** (STP-GBPUSD-20261209-0000-130): 1 fill, 27 refused over 9–10 Dec, net −1.4.
  - FILL 08:30:29 BUY, IG 1.30174 → 1.30160 at 08:52:22, **−1.4 pips** (−£14.00), key #t3.
  - On 10 Dec, refused at 08:51, 08:55, 09:00, 09:11, 09:16, 09:25, 12:15, 12:21, 12:25, 13:20 and 13:26, each with the
    ask outside the entry zone 1.30070–1.30180.
- History rows carry the same counts, for example -137: 1 fill, 8 refused, −16.2. The served `stp.js` contains the new
  tables.

---

## 2. Replay: IG's minimum stop distance on break-even moves (replay only)

### How live applies it
`orders/sender.py` `_move_stop`:
1. Reads IG's bid, offer and minimum stop distance at the moment of each amendment.
2. `_nearest_allowed` works out the closest level IG accepts: for a BUY, the bid minus the minimum, floored to a tenth;
   for a SELL, the offer plus the minimum, rounded up to a tenth.
3. Sends the closer of the wanted level and that level, and only if it is closer than the stop already held. Otherwise
   it records "stop not moved", or "waiting for room" for STP structural with `STP_BREAK_EVEN_STEPPING`.

All 178 live stop moves recorded in orders.jsonl carry an IG minimum of 4.0 pips.

### Replay change
The replay used to set a paper stop at exactly the wanted level.

- **Harness commit `75c8d12`** in ~/research/stp_sg_20261210, a local git repository. Baseline as used for efbb64c:
  `98dd7fd`; comparison tool and job file: `2a6b626`.
- `minstop.py`, behind `REPLAY_MIN_STOP_PIPS` (off = exactly before):
  - calls live's own `_nearest_allowed` and applies the same not-closer rule;
  - uses the bid and offer available when the replay moves the stop, which is the open of the 5-minute bar being
    processed, the replay's quote at that moment.
- Production code is untouched; the replay runs on the 5f7365f archive in `cfg/`.

**Regression test** (`tests/test_minstop.py`, 5 passed). The 08:30 BUY on 10 Dec: IG fill 13017.4, with break-even
wanted at 13017.4. Fed IG's recorded bid and offer at each amendment, the replay sender sends exactly IG's sequence and
the trade closes at its stop for **−1.4 pips**:

| Amendment | IG bid | IG offer | Replay sends |
|---|---|---|---|
| 08:49:19 | 13018.4 | 13019.3 | 13014.4 |
| 08:49:51 | 13019.2 | 13020.1 | 13015.2 |
| 08:51:26 | 13019.6 | 13021.1 | 13015.6 |
| 08:51:28 | 13019.9 | 13021.4 | 13015.9 |
| 08:51:28 | 13020.0 | 13021.5 | **13016.0** |

The other tests cover:
- a level no closer than the stop already held is not sent;
- the wanted level itself is sent once IG allows it;
- a SELL uses the offer;
- the trade manager passes the bar's open.

### Rerun of the efbb64c baseline
The rerun used the same dates (6 Dec 21:00 to 10 Dec 12:40 UTC), the same configurations (STPFAST and BASE, the
5f7365f archive with production's switches), the same journal input and the same scheduler, with
`REPLAY_MIN_STOP_PIPS=4.0`. The results are in `out/c1240_minstop/`; the efbb64c outputs are kept in `out/c1240/`.

| Replay, 8–10 Dec (to 12:40 on 10 Dec) | Trades | Won | Lost | Flat | Net pips |
|---|---|---|---|---|---|
| STPFAST, STP structural, before | 8 | 3 | 4 | 1 | −2.2 |
| STPFAST, STP structural, after | 8 | 3 | 4 | 1 | −2.2 |
| BASE, all strategies, before | 31 | 9 | 21 | 1 | −118.9 |
| BASE, all strategies, after | 31 | 9 | 21 | 1 | −118.9 |

Per day the figures are also unchanged: STPFAST +2.4 / +11.1 / −15.7 and BASE −44.3 / −50.0 / −24.6.

**Which trades changed:** one, in both runs: the **10 Dec 08:30 STP structural BUY**. Its pips did not change, but its
path did:

| Replay | Fill | Stop path | Closed | Pips |
|---|---|---|---|---|
| before | 13017.8 | → 13017.8 at 08:50 | 08:50, stop at break-even | 0.0 |
| after | 13017.8 | → 13014.5 at 08:50 (bid 13018.5), → 13016.0 at 08:55 (bid 13020.0), → 13017.8 at 09:00 (bid 13022.1) | 11:50, stop at break-even | 0.0 |

Elsewhere the rule refused two moves, on the 9 Dec 07:05 trade at 07:30 and 07:35: IG would allow only 13005.8 and
13005.9 against a held 13007.8. That trade's result is unchanged. No other trade's stop path or result changed.

### Why the replay still differs from IG on the 08:30 BUY (−1.4 broker against 0.0 replay)

1. **Timing of stop moves.**
   - The replay moves stops once per 5-minute bar, at the bar's open. At the 08:50 open the bid was 13018.5, so IG's
     nearest level was 13014.5. The 08:50 bar's lowest bid, 13014.8, did not reach it, and by 08:55 the replay stop was
     at 13016.0 with the bid above it.
   - Live, the trade manager stepped the stop on ticks inside the 08:45–08:50 bars up to 13016.0 by 08:51:28. The bid
     then fell to 13016.0 at 08:52:22, inside the 08:50 bar.
   - The replay has no ticks, so it cannot see that order of events within a bar. This is a granularity limit, not a
     difference in the rule: given IG's quotes at the amendment times, the regression test reproduces −1.4 exactly.
2. **Modelled fill.**
   - The replay fills at the trigger plus 0.3 pip slippage: 13017.8. IG filled at 13017.4, with a quote of bid 13016.1 /
     offer 13017.6 when the order was sent.
   - The 0.4 pip difference moves break-even and the stop levels by 0.4. It does not explain the outcome on its own.

The 07:46 BUY (−16.2 broker, −15.7 replay) is unaffected by this change. It never reached break-even, and the 0.5 pip
gap is the same fill modelling: replay 13035.0 against IG 13035.3.

**Conclusion:** the change makes replay stop moves obey IG's minimum distance, as live does, and the regression test
pins the live arithmetic. On the efbb64c baseline it changes no totals and no comparison in that report. Replay totals
remain non-binding.

---

## 3. The missed 14:00 SELL on 10 Dec (read only)

### Timeline (planner journal and live records)

| UTC | Event |
|---|---|
| 13:00:12 | -145 created: SELL zone 13002.5–13012.7; WAITING |
| 13:10:00 | -145 ACTIVE: the 13:05 candle reached the zone |
| 13:10–13:45 | the engine's rejection watcher opens SELL setups that pierce -145's zone, or the level group 13007–13018 |
| 13:30 | CPI candle, spread 16 points; -145's primary destination 13000.5 reached |
| **13:35:00** | **-145 COMPLETED** ("price reached the primary destination 13000.5 … after the zone"). From then on there was no live SELL opportunity. |
| 14:00:00 | 14:00 candle opens: bid 12998.7, offer 13000.2. Six SELL triggers come due on the setups pierced 13:10–13:45: three at 12996.6 and three at 12998.1. |
| **14:00:10** | **-146 first calculated**, in the planner run on market data to 14:00:00: SELL zone **12990.5–13000.5** (Major, 5 families); intermediate target 12978.6, primary 12917.3; invalidation on an hourly close ≥ 13003.5 or a 4-hour close ≥ 13065.8; status WAITING (live). |
| ~14:00:10 onward | **Visible to the engine** on its next tick. The live STP structural source re-reads the planner file whenever it changes, on every price (`stp/source.py` FileSource), so it does not wait for the 14:05 close. |
| 14:00:26 | Another strategy (EMA pullback) sold at 12992.7, which shows the bid was inside -146's zone then |
| 14:05 / 14:10 | -146 reached by the 14:00 candle ("ambiguous"), then ACTIVE |
| 14:35, 14:58 | -146 SELL triggers refused: bid 12969.1 and 12952.6, below the zone |

### What the engine had at 14:00
I reran the production watcher on the production candles and planner journal, read only, twice: once with the state
before -146 was written (14:00:04) and once after it (14:00:11).

- **Before 14:00:10:** no live SELL opportunity. -145 had completed at 13:35 and -146 did not exist yet. The bid at the
  triggers was 12996.6 to 12998.1. There was no zone, target or invalidation to trade against.
- **After 14:00:10:** -146 was live. The bid, around 12992.7 to 12998, was inside its zone, and its target and
  invalidation were defined. **Still no candidate.** The rule in `strategies/stp_structural/strategy.py` `on_candle`
  accepts a trigger only for an opportunity whose exact entry zone was among the zones the setup pierced. The six setups
  had pierced -145's zone (13002.5–13012.7) and the group 13007–13018 between 13:10 and 13:45. None had pierced
  12990.5–13000.5, which did not exist then. The engine recorded nothing at 14:00 because no candidate was produced.

### Verdict
**No.** Under the approved rules, using only what was known at 14:00, the bot could not take that SELL.

- **Up to 14:00:10:** no valid SELL zone existed. -145 had legitimately completed at 13:35 when its primary destination
  was reached, and -146 had not been calculated.
- **From 14:00:10:** a valid zone with a target and invalidation existed and the bid was inside it. But the approved
  STP structural rule requires the confirmed rejection to be at that live zone: the setup must have pierced the
  opportunity's own zone. These setups were rejections at -145's zone and the levels above it, not at -146's.

**A rule change would have been needed.** For example:
- (a) let a trigger be accepted for a live same-direction zone created after its pierce, while the trigger price lies
  inside that zone; or
- (b) hand a completed opportunity's open setups over to its successor in the same direction.

Either would accept a rejection that the approved design, STP structural rev 3 ("confirmed rejection at the live STP
zone"), does not count: the pierce happened at a different, higher zone that had already paid out. It would also take
an entry below -145's completed destination, where the move -145 forecast had already happened.

Nothing in the record shows a defect: the planner ran on time (10 s after the hour), the file was read live, and every
refusal and non-candidate follows the approved rules. Whether to allow (a) or (b) is a decision for the owner. Nothing
has been built or tested for it.
