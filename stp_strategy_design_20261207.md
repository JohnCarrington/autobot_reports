# The Structural Trade Planner as an independent strategy: design, revision 3.1 (7 December 2026)

**Status:** design approved by the owner on 7 December 2026, with the recommended option for each decision in §8,
and amended by the owner the same day: the entry zone is a mandatory execution boundary (§10). Nothing is built or
deployed, and nothing in production was changed. D-13 (a) and the D-5 clarification were approved the same day
(revision 3.1). The strategy is built behind its switch (off) and reviewed; it is not deployed.

**No backtest.** No profitability backtest or parameter optimisation was done. The figures below are counts taken
from STP's own records and from the stored 5-minute candles. They show how the design's rules behave. They say
nothing about whether the trades would make money.

**Reference build:** production `a2e8d1a`, with these settings:
- STP tracker on: `STP_OPPORTUNITIES` and `STP_BIDIRECTIONAL`;
- Stage B check off: `STP_AUTHORISES_ENTRIES`;
- `ONE_SIGNAL_ONE_TRADE` off;
- `OPPOSITE_POSITION_RULE` off.

**Changes in revision 3.1 (owner's approvals, 7 December 2026):**
- **D-5 clarified:**
  - the broker take profit is at the **extended** destination;
  - AutoBot itself closes half the position at the primary destination;
  - with no extended destination, the broker take profit is at the primary and everything closes there.
  - The broker cannot take part of a position at its take profit, so a broker take profit at the primary would close
    the whole position there and the rest could never run on (§7, §8, §11.2 test 1).
- **D-13 approved as (a)** (§10.5).
- **The half close:** it never executes twice, and the rest keeps its broker stop and its take profit at the extended
  destination (§7).
- Every other approved decision is unchanged.

**Changes in revision 3 (owner's amendment, 7 December 2026):**
- the entry zone is a mandatory execution boundary, checked again on the executable price just before the order
  is sent (§10);
- acceptance tests for it, technical and functional (§11);
- §3, §7 and §8 updated to match. Every other approved decision is unchanged.

**Changes in revision 2:**
- answers to the owner's five questions of 7 December (§1 to §5);
- the 20:30 UK close every day is now fixed, and the Friday-only option is gone;
- the old D-7 (STP's levels changing at 00:00 UK) is withdrawn, because no STP trade is open at 00:00 UK;
- a correction about range and breakout opportunities (§6, D-1).

---

## 1. The three STP opportunity types, with examples

STP (`planner/assess.py`) gives each hourly plan a label. The label comes from two things:
- the **4-hour direction** (BEARISH or BULLISH, from the 4-hour structure);
- the **condition** of the current move (CONTINUATION, EXHAUSTION, CORRECTION_LIKELY, CORRECTION_ACTIVE,
  REVERSAL_RISK or INDETERMINATE, from the 4-hour MACD, RSI and Bollinger bands).

The label does not change how a plan is built. Every type picks its zone, destinations and invalidation by the
same rules.

| Type | When STP uses it | What it expects |
|---|---|---|
| **Healthy-trend pullback** | The trade goes with the 4-hour direction, and the condition is CONTINUATION: a new extreme in the move, momentum still with it, the close on the trend side of the middle band | A pullback into a zone, then the trend carries on |
| **Corrective reversal** | The trade goes with the 4-hour direction, and the condition is EXHAUSTION, CORRECTION_LIKELY or CORRECTION_ACTIVE | A correction against the trend runs into a zone, and the trend takes over again |
| **Countertrend reversal** | Any other plan while the 4-hour direction is BEARISH or BULLISH. This is mainly a trade against the 4-hour direction (OD-17, both directions), but also a trade with it when the condition is not one of the four above | A reaction at a zone without the trend's support |

Counts from 18 Nov to 7 Dec:
- corrective reversal: 34;
- countertrend reversal: 23 (20 BUY, 3 SELL);
- healthy-trend pullback: 7;
- 47 more from before the labels existed.

The three SELL countertrend reversals were with-trend SELLs in an INDETERMINATE condition. The label covers both
cases, so the owner may want to treat them differently (D-2).

### Example 1: corrective reversal, STP-GBPUSD-20261125-0400-27 (SELL)

- **Context:** 4-hour direction BEARISH; condition CORRECTION_ACTIVE (price corrects upwards inside a falling
  structure).
- **Plan:**
  - entry zone 13084.1–13093 (Major);
  - intermediate destination 13080.7, primary 13050, extended 13037.3;
  - zone-break price 13096 (an hourly close 3 pips above the zone);
  - 4-hour structure break 13145.1.
- **What happened:** price reached the zone at 04:10 UTC on 25 Nov. The 04:35 candle went up to 13094.3, inside
  the zone. STP recorded the primary destination as reached at 11:40 (COMPLETED).

### Example 2: countertrend reversal, STP-GBPUSD-20261207-1000-110 (BUY)

- **Context:** 4-hour direction BEARISH; the trade is a BUY against it, at a support zone.
- **Plan:**
  - entry zone 12989.3–13000.5 (Major);
  - intermediate and primary destination both 13007.6, extended 13027.1;
  - zone-break price 12986.3.
- **What happened:** price reached the zone at 10:10 UTC today. The low was 12996.0, at 10:30. STP recorded the
  primary destination as reached at 11:15.
- **The other side:** the countertrend BUY just before it, STP-GBPUSD-20261207-0900-109 (zone 13007.6–13018), was
  BROKEN by the 09:00 hourly close at 12993.2.

### Example 3: healthy-trend pullback, STP-GBPUSD-20261203-1000-95 (SELL)

- **Context:** 4-hour direction BEARISH; condition CONTINUATION.
- **Plan:**
  - entry zone 12981.2–12991.8 (Major);
  - intermediate destination 12964.5, primary 12956.7, no extended destination;
  - zone-break price 12994.8.
- **What happened:** price reached the zone at 10:20 UTC on 3 Dec. The high was 12983.1, only 1.9 pips into the
  zone. STP recorded the primary destination as reached at 22:05, which is after the 20:30 UK close (see §4).

---

## 2. A close-based invalidation versus a broker stop

### 2.1 The difference

- **STP's invalidation is a close.** A zone is broken only when an **hourly candle closes** at or beyond the
  zone-break price (the zone's far edge plus 3 pips). STP checks this on the chart (sell) price, once an hour.
  A wick through the line does not count.
- **A broker stop works on touch.** IG fills it as soon as its own price reaches the level, at any moment. A SELL
  position's stop is triggered by the buy (offer) price, about 1–1.5 pips above the chart price. A BUY position's
  stop is triggered by the sell (bid) price.
- **The result:** a broker stop at the zone-break price can close a trade that STP still considers valid.
  Without any broker stop, losses would be unlimited within the hour.

### 2.2 What STP's records show

These counts cover the 68 opportunities that went ACTIVE from 18 Nov to 7 Dec. Each was followed from
activation to its ending, on IG's trigger side of the price (offer for a SELL, bid for a BUY).

| Outcome | Count |
|---|---|
| The zone-break price was never touched | 33 |
| Touched, then an hourly close beyond it (a confirmed break) | 21 |
| Touched, no close beyond, and STP later recorded the primary destination as reached | 8 |
| Touched, no close beyond, and the opportunity ended another way (superseded, levels changed, or a destination already reached) | 6 |

So 14 of the 35 touches were not breaks by STP's own rule:
- 5 of them were caused by the spread alone (the chart price never reached the line). They went 0.3–1.2 pips past
  it on the offer side.
- The others went 0.2–5.2 pips past it, and one went 20.2 pips.

In the 21 confirmed breaks, measured past the zone-break price:
- **at the breaking hourly close:** median 4.5 pips, range 0.1–21.6;
- **furthest point before that close:** median 9.3 pips, range 1.5–22.8;
- **time from the first touch to the breaking close:** 5 minutes to over 4 hours.

These counts start at activation, not at a trade entry, so they describe STP's zones, not trades.

### 2.3 The resolution: two layers, as STP already does

STP's own technical forecaster (`planner/technical.py`, observe only) already separates two invalidations. "The
TRADE invalidation is the stop (price touches it); the STRUCTURAL invalidation needs a confirmed H1 close beyond a
structural level, so a normal 3-pip overshoot of a zone does not end the forecast." The proposal reuses that split.

1. **Structural invalidation decides, at STP's own close.**
   - When an hourly candle closes at or beyond the zone-break price, the trade manager closes the trade at once.
   - This is the same test STP applies. The trade manager uses the catch-up reading Stage B already has
     (`stp/authorise.py` step 4), so it does not wait for STP's next run.
   - The trade and STP's assessment therefore never disagree about whether the zone has failed.
2. **A broker stop protects, beyond that line.**
   - The protective stop sits at **the zone-break price plus STP's existing stop buffer**: `[stp_technical]
     stop_buffer_range_share`, 0.3 of the H1 average range and at least the 3-pip break rule.
   - In STP's records that buffer is 3.0–6.3 pips, median 3.9.
   - It absorbs ordinary overshoots and the spread. It also limits the loss when price runs through within the
     hour.

What the records suggest this does, using the median 3.9 buffer:
- **False stops:** of the 14 touches that were not breaks, about 11 would not have reached the protective stop.
- **Losses on breaks:** of the 21 breaks, about 19 would have hit the protective stop before the hourly close; 2
  would have been closed by the bot at the close.
- **Size of a loss on a break:** about the zone-break distance plus the buffer, around 17 pips from the zone's near
  edge at the median, plus slippage. A stop exactly at the zone-break price would lose about 13 pips, but stops
  more often.

**Decision D-4.**
- **(B) Recommended:** the two layers above.
- **(A):** the broker stop at the zone-break price (touch), with no hourly-close exit. Simpler, but stricter than
  STP: 14 of 35 touches were not breaks.
- **(C):** the hourly close only, with a far protective stop at the 4-hour structure-break price (47–75 pips from
  the zone in the three examples). Rejected: the loss within the hour is too large.

**Note:** option B uses a technical-forecaster setting that is still marked PROVISIONAL. Approving B approves that
setting's use here.

---

## 3. How the confirmed rejection changes risk and reward

### 3.1 How it works

- **The stop is fixed by the structure:** the zone-break price plus the buffer (§2). The **primary destination** is
  fixed too.
- **Only the entry moves.** Every pip the entry moves towards the destination is one pip less reward and one pip
  more risk. Every pip it moves the other way works the opposite way.
- **Where the confirmed entry lands depends on two things:**
  - how deep the pierce went into the zone: the deepest point;
  - how far price must come back from that point before the rule triggers: the reversal candle, then a close beyond
    it, then a break of that candle's extreme.

  If the pierce went deep, the entry can still be inside the zone, which is better than entering at the near edge.
  If the pierce was shallow (the rule counts coming within 3 pips of the zone), the entry lands past the near edge,
  which is worse.

### 3.2 The three examples

These were traced with a simplified copy of the bounce-version rejection rule, on the chart price. They are an
illustration, not a test.

| Example | Pierce | Trigger (entry) | Entry vs near edge | At near edge: risk / reward | Confirmed: risk / reward |
|---|---|---|---|---|---|
| 1. Corrective SELL | 13094.3, the whole zone | 13089.1 | 5.0 pips **inside** | 11.9 / 34.1 | 6.9 / 39.1 |
| 2. Countertrend BUY | 12996.0, 4.5 pips in | 12999.1 | 1.4 pips inside | 14.2 / 7.1 | 12.8 / 8.5 |
| 3. Pullback SELL | 12983.1, 1.9 pips in | 12977.8 | 3.4 pips **beyond** | 13.6 / 24.5 | 17.0 / 21.1 |

Risk is measured to the zone-break price, and reward to the primary destination. The broker stop under D-4 B adds
about 4 pips of risk to every row.

### 3.3 What this means

- **Typical position.** At the medians from the near edge (primary 18.7 pips; zone break 13 plus a buffer of about
  4), an entry at the near edge risks about 17 to gain about 19. Each pip of entry past the near edge moves one pip
  from reward to risk: at 3.4 pips past (example 3), it is about 20 risked for 15.
- **Close destinations.** STP's primary destination is sometimes close: 1.6 pips from the near edge at the
  smallest, and in example 2 the intermediate and primary are the same, 7.1 pips away. In such cases reward is
  below risk wherever the entry is. That comes from STP's destination rule, not from the confirmation.
- **What the confirmation buys.** It does not tend to improve the ratio. It stops trades on zones that break
  without a reversal pattern (STP recorded 21 confirmed breaks after a touch). It costs entry price after a shallow
  pierce.
- **Intermediate already passed.** If the entry is already past the intermediate destination, which is 5.5 pips
  from the near edge at the median, that destination cannot trigger break-even. Break-even then comes with the half
  close at the primary destination (§7).

**Decision D-3.**
- **(a) Recommended:** the confirmed rejection, with no minimum reward-to-risk ratio.
- **(b):** entry at the zone with no confirmation: a resting order at the near edge.
- **(c):** (a), but no trade when the reward to the primary destination is less than the risk. This adds a new
  threshold; a ratio of 1.0 is the plain choice, not a tuned one.

There is no evidence for or against (c), and the brief rules out speculative restrictions, so it is offered only
as the owner's choice.

**Revision 3:** (a) was approved, and the owner then made the entry zone a mandatory boundary (§10). A confirmed
entry that lands past the near edge, as in example 3, is no longer taken. Every STP entry is now inside its zone,
which bounds the worst case set out above (§10.4).

---

## 4. The daily close at 20:30 UK (owner's instruction, adopted)

- **Every STP trade is closed at 20:30 UK on the day it opened.** This is the existing mandatory end-of-day closure
  (`strategies.common.forced_close_at`), which every strategy but the breakout already uses.
- **No new code is needed:** the new strategy simply takes the default.
- **The Friday-only option is withdrawn.**

What follows from this:
- **New entries:** between `NEW_TRADES_FROM` (06:00) and `NEW_TRADES_UNTIL` (20:30) UK, as for every other
  strategy. An entry late in the day has little time to reach its destination. No cut-off earlier than 20:30 is
  proposed, because that would be a new restriction. The owner may want to set one (D-11b).
- **No overnight exposure:** no STP trade is open across the 22:00 rollover or at STP's 00:00 UK level change. The
  old D-7 is withdrawn.
- **STP is not touched:** the 20:30 close does not end the opportunity in STP, which keeps its own lifecycle and
  has no time expiry.
  - Under D-8 (one trade per test), the next day's trade needs a new test of the zone: price must leave and
    return.
  - A trade closed at 20:30 does not reopen the next morning on the same test.
- **A destination reached after 20:30 is not traded.** Example 3's primary was reached at 22:05, so that trade
  would have been closed at 20:30 at whatever the price was then.
- **Big news (D-11a):** close 15 minutes before big news, as the reversal strategies do, or not.
  - Recommended: close before big news. Overnight holding is gone, so the remaining exposure is the news window
    during the day.

---

## 5. Existing strategies are unaffected

Every point where an STP trade could touch an existing strategy was checked against the code. Each is isolated
as follows.

| Shared point | What happens without care | Design (no existing behaviour changes) |
|---|---|---|
| Safety rule 5: at most 5 open trades in total | STP trades would use up places and could refuse an existing strategy's entry | STP trades are **not counted** in the total, as already done for the EMA pullback (`counts_towards_most_at_once`). STP has its own limit (D-10) |
| Rule 11: one signal, one trade (off today) | If an STP idea carried the shared rejection "signal", it would block a level reversal on the same candle, or the reverse | STP ideas carry **only** their own key, `<lineage>#t<n>`, in a separate namespace, never the shared signal. Rule 11 never links the two |
| Rule 12: opposite position (off today) | If switched on later, an open STP trade would refuse existing strategies' entries the other way | STP trades are **left out of rule 12 both ways**: they do not block others, and others do not block STP |
| Rule 9 (one view) and the analyser's governance (`ANALYSER_GOVERNS_ALL`) | These apply to named strategies by market state | STP is not in either. Nothing changes for the strategies they cover |
| The bounce's "close trades the other way" (`trading/engine.py _close_against`) | A bounce opening with price moving slowly would close an STP trade (this affects STP, not the others) | **D-9:** STP trades are skipped. The bounce still closes every existing strategy's trades exactly as now |
| STP authorisation (Stage B) and alignment | If shared, STP could regain authority over others | Both stay **off and untouched**. The new strategy calls the read-only checks for its own ideas only. STP's zones are added to other strategies' levels only while `STP_AUTHORISES_ENTRIES` is on, as today |
| The rejection watcher | Shared state would mix setups between strategies | The STP strategy runs **its own watcher instance**, with STP's zones as its levels. The level reversal's and the bounce's watchers are not changed |
| Positions at IG | On a netting account, an opposite STP order could reduce another strategy's position | Every order is sent with `forceOpen: true` (`orders/sender.py`), so each trade is its own position. No netting |
| Funds (rule 8) and total risk (rule 7) | One more trade uses £5,000 of margin and adds risk | Available funds were £87,448.7 at 13:15 UTC today, against the £5,000 needed per trade, and total risk is capped at £100,000, which is never reached. The only remaining link: an existing entry would be refused only if the funds fell below £5,000. Stated for completeness |
| Order sender | The half-close list | STP structural is added to the list (`HALF_CLOSED`). Each strategy's membership is separate; nothing changes for the others |
| Trade manager | Exit rules | A separate exit table chosen by strategy name. The other strategies' exits are not changed |
| Records, dashboard, daily summary | Results mixed together | STP trades are recorded and reported under the name "STP structural", with the opportunity, lineage, key and frozen plan. The existing strategies' figures are unaffected; the bot's overall total includes STP, shown on its own line |

**How this will be proved when built:**
- The full existing test suite must pass unchanged.
- New tests will show, with the STP strategy switched on and holding open trades:
  - every existing strategy's ideas, refusals, entries and exits are identical to a run with it off, over the same
    candles;
  - the five isolation points above hold: the total of 5, rule 11, rule 12, close-against and the separate watcher.

---

## 6. Correction to revision 1: range and breakout

Revision 1 said STP has no range or breakout opportunities. Its **lifecycle** opportunities do not (§1). However,
STP's **observe-only technical forecaster** (`planner/technical.py`, issue #3) names five kinds:
- PULLBACK;
- REVERSAL;
- RANGE_REVERSAL;
- BREAKOUT (the retest of a confirmed break);
- FAILED_BREAKOUT.

Each has its own stop and destinations. It is observe-only, every number in it is PROVISIONAL, and the validation of
20 November found no measurable out-of-sample advantage.

**D-1:** trade only the three lifecycle types. Leave the forecaster's range and breakout kinds out until the owner
decides to promote it.

---

## 7. The methodology in full (revision 2)

| Element | Rule |
|---|---|
| Opportunities | Live STP lifecycle opportunities (WAITING or Watch & Wait), in both directions, of the types approved under D-2 |
| Entry | **D-3, amended (§10).** The executable price (ask for a BUY, bid for a SELL) must be inside the entry zone, checked again just before the order is sent; outside it, no trade. The confirmed rejection at the zone, using the existing bounce-version rejection rule on STP's zone. At the trigger, Stage B's read-only checks must pass for STP's own idea: the file is fresh and current, the rejection candle interacts with the zone, the catch-up shows no zone break, structure break or primary destination, and the entry is not at or beyond the zone-break price. When several opportunities qualify, the oldest lineage binds |
| Stop | **D-4 B.** The bot closes on an hourly close at or beyond the zone-break price; the broker stop sits at the zone-break price plus STP's stop buffer |
| Targets | **D-5 (clarified in revision 3.1).** With an extended destination: the broker take profit is at the extended destination; AutoBot closes half the position at the primary destination, and the rest runs to the extended destination with its stop moved to the entry price. Without one: the broker take profit is at the primary destination and everything closes there. The half close happens once only. Before sending it, AutoBot reads the broker's position, so a half close the broker carried out late, or one sent just before a restart, is never sent again. After it, AutoBot reads the rest's broker stop and take profit, puts back either one if missing, and alerts the owner |
| Break-even | **D-6.** Moved to the entry price when price reaches the intermediate destination. If the entry is already past it, or it equals the primary, break-even comes with the half close |
| After entry | Plan frozen at entry. Closed by the bot on: a confirmed zone break (D-4), a 4-hour structure break, 20:30 UK, and big news if D-11a is chosen. SUPERSEDED or a later re-plan changes nothing. STP's levels changing at 00:00 UK cannot arise (§4) |
| Duplicates | **D-8.** One trade per key `<lineage>#t<n>`: one per test of the zone. The key is kept in the order record and survives a restart. The order sender's integrity rules apply: an unsettled order blocks a repeat, a trade counts only on IG's confirmation, and orphans are reconciled |
| Limits | **D-10.** At most one open STP trade each way. Not counted in the total of 5. Not governed by the analyser state. Rules 1, 3, 4 (hours and news), 6, 7 and 8 apply unchanged |
| Identity | Strategy "STP structural", switch `STRATEGY_STP_STRUCTURAL` (off if left out), its own records and dashboard line |

---

## 8. Decisions (approved by the owner, 7 December 2026: the recommended option in each row)

| # | Decision | Recommendation (approved) |
|---|---|---|
| D-1 | Scope: STP's three lifecycle types only. The technical forecaster's range and breakout kinds stay out | Approve |
| D-2 | Which types trade: all three, or treat the countertrend reversal differently (it includes with-trend trades in an INDETERMINATE condition) | All three, no extra filter |
| D-3 | Entry: (a) confirmed rejection; (b) a resting order at the zone; (c) (a) plus a minimum reward-to-risk ratio of 1.0 | (a), amended: the entry zone is a mandatory execution boundary (§10) |
| D-4 | Stop: (B) bot closes on STP's hourly close, broker stop at the zone-break price plus STP's stop buffer; (A) touch stop at the zone-break price; (C) close only, with a far stop | (B), which approves the use of the provisional buffer setting |
| D-5 | Targets: half at the primary destination and the rest to the extended one with its stop at entry, or all at the primary | Half and rest; all at the primary when there is no extended destination. **Clarified (revision 3.1):** the broker take profit is at the extended destination, and AutoBot manages the 50% close at the primary |
| D-6 | Break-even at the intermediate destination | Approve |
| D-8 | One trade per test of a lineage, or one per lineage | Per test |
| D-9 | STP trades skipped by the bounce's "close trades the other way" | Approve |
| D-10 | Limits and isolation as in §5 and §7 | Approve |
| D-11a | Close 15 minutes before big news | Close before big news |
| D-11b | A cut-off for new entries earlier than 20:30 UK (a new restriction) | None |
| D-12 | Rollout: built behind `STRATEGY_STP_STRUCTURAL` (off), the isolation tests of §5, a review, then switched on on the demo account. The live demo is the judge | Approve |

These points are settled:
- **The 20:30 UK close every day:** the owner's instruction (§4).
- **D-7:** withdrawn.
- **The entry zone is a mandatory execution boundary:** the owner's amendment (§10).

The amendment raised one new question, **D-13**: a fill outside the zone after a valid check (§10.5). The owner approved option (a) on 7 December 2026.

---

## 9. What does not change

- STP's methodology, zones, destinations, lifecycle and files.
- Stage B and the alignment check: off, unchanged.
- Every existing strategy's entries, filters, admission, limits, stops, targets and trade management (§5).
- The order sender's and trade manager's execution-integrity rules.

---

## 10. The entry zone is a mandatory execution boundary (owner's amendment, 7 December 2026)

### 10.1 The rule

1. **A confirmed rejection is still required.** The existing bounce-version rejection rule must trigger at the
   zone, as in D-3 (a).
2. **The executable price must be inside the approved entry zone:**
   - a **BUY** only when the **ask** (offer) is within the zone, low ≤ ask ≤ high;
   - a **SELL** only when the **bid** is within the zone, low ≤ bid ≤ high.

   Both edges count as inside.
3. **The price is checked again immediately before the order goes out.** The order sender takes a fresh quote
   inside its send lock, after the safety rules and before the order is recorded as "sending" and sent to IG.
4. **If price is outside the zone, the trade is not opened.** The refusal is recorded with the price, the zone and
   the side. Nothing is sent to IG.
5. **No extending the zone and no chasing price:**
   - The zone used is the bound opportunity's `entry_zone`, low to high, as STP published it at the trigger. It is
     copied into the idea, and nothing widens it: no near-level allowance, no spread allowance and no buffer.
   - A refused setup is finished. The bot does not wait for price to come back and does not send a later order
     for the same setup.
   - A trade can follow only from a **new, complete** confirmed rejection, while the opportunity is still live and
     its key (D-8) is unused. A refusal does not use up the key, because no trade was opened.

### 10.2 Where the check happens

| Step | Check | Why there |
|---|---|---|
| Strategy, at the trigger | The trigger price is inside the zone on the executable side; if not, no idea is made (the reason is recorded) | So late confirmations are not offered at all |
| Order sender, just before sending | The live quote (`quote()`: the newest streamed price, `None` if older than 60 seconds) is inside the zone: the ask for a BUY, the bid for a SELL. Without a quote the order is refused | The binding check. It catches price moving between the trigger and the send |

How the check fits the existing path:
- **Who it applies to.** It reads the zone from the idea's own context (`entry_zone`). Only STP ideas carry it, so
  no existing strategy's orders are checked or changed.
- **The stop distance.** The sender converts the structural stop price into a distance (`_stop_distance`) from the
  **same quote** as the boundary check. The stop and the boundary therefore refer to the same price.

### 10.3 The two sides of the price

STP draws its zones on the chart price, which is the bid. That means:
- **For a SELL,** the bid is the price checked, and it is also the price STP draws the zone on.
- **For a BUY,** the ask is the price checked, and it sits one spread (about 1–1.5 pips) above the bid. A BUY can
  therefore only open while the bid is at least one spread below the zone top. The zone is not moved or widened to
  allow for this, as the amendment requires.

### 10.4 What changes for the examples and for risk

| Example | Confirmed trigger | Inside the zone on the executable side? | Result |
|---|---|---|---|
| 1. Corrective SELL, zone 13084.1–13093 | bid 13089.1 | Yes | Order may go out |
| 2. Countertrend BUY, zone 12989.3–13000.5 | bid 12999.1, so ask about 13000.1–13000.6 | Only just. It depends on the spread at that moment | Opens only if the ask at sending is at or below 13000.5 |
| 3. Pullback SELL, zone 12981.2–12991.8 | bid 12977.8, 3.4 pips below the zone | No | No trade: a late confirmation, not chased |

Because every entry is inside the zone:
- **Risk is bounded.** The most it can be is the zone width (at most 11.9 pips in STP's records), plus the 3-pip
  break rule, plus the stop buffer (§2.3).
- **Reward is at least** the distance from the near edge to the primary destination.
- The case §3.3 warned about, risk growing pip for pip as a late entry runs past the near edge, can no longer
  happen.

### 10.5 After the check: slippage at IG (decision D-13)

- Orders stay `MARKET` orders, sent exactly as the other strategies' orders are (no change to the order body).
- IG may fill a market order a little away from the checked quote. A fill can therefore land just outside the zone
  even though the check passed.
- The amendment governs submission, so the trade is opened. The sender records IG's fill level and how far it is
  outside the zone.

**D-13 (approved by the owner as (a), 7 December 2026).**
- **(a) Approved:** keep the trade and record the fill's distance outside the zone, for review on the live demo.
- **(b):** close it at once. This costs the spread a second time.

An order that IG fills only at the zone's price or better (a limit order) would close the gap. That would change the
order body, which the other strategies share, so it is not proposed.

---

## 11. Acceptance tests for the entry boundary

These are added to the tests of §5. The full existing suite must still pass unchanged.

### 11.1 Technical tests (the order sender and the strategy, with a pretend IG; nobody is contacted)

1. **A SELL with the bid inside the zone is sent:** at the low edge, in the middle and at the high edge (both edges
   count).
2. **A SELL with the bid outside the zone is refused, on either side:**
   - nothing is sent to IG, and no "sending" record is written;
   - a "safety refused" record gives the bid, the zone and the side.
3. **A BUY is checked on the ask, not the bid.**
   - Bid inside but ask above the top: refused.
   - Ask at the top: sent.
   - Ask below the bottom: refused.
4. **The price is checked again at sending.** The quote is inside at the trigger and outside when `place()` runs:
   the order is refused. The opposite case (outside at the trigger, back inside at sending) produces no idea,
   because the strategy refuses at the trigger first. The sender reads the quote inside its lock after the safety
   rules (shown by a counter on `quote()` calls).
5. **No quote means no order.** When `quote()` returns `None` (no price for 60 seconds), the order is refused.
6. **The zone is never extended:**
   - an idea at 0.1 pips outside, and at the 3-pip near-level allowance outside, is refused;
   - the zone used is the one copied into the idea, even if STP's file later widens or moves it.
7. **No chasing:**
   - after a refusal, later candles that come back into the zone send no order for the same setup;
   - only a new, complete confirmed rejection makes a new idea;
   - the refusal does not use up the opportunity's key (D-8).
8. **The stop uses the same price:** the stop distance is computed from the same quote as the boundary check.
9. **Other strategies are unaffected:** ideas without `entry_zone` in their context (every existing strategy) are
   never checked by the boundary. Their orders are byte-for-byte the same as before.
10. **A fill outside the zone (D-13 a):** IG fills a checked order outside the zone. The trade is kept, and the
    record shows the fill level and its distance outside the zone.

### 11.2 Functional tests (the real strategy, order sender and trade manager on recorded 5-minute candles, with a pretend IG whose quote follows each candle)

1. **Example 1, STP-GBPUSD-20261125-0400-27 (SELL):**
   - the confirmed rejection triggers at 13089.1, inside the zone, so one order goes out;
   - its stop is at the zone-break price plus the buffer;
   - its broker take profit is at the extended destination, 13037.3;
   - AutoBot closes half at the primary destination, 13050, once only, and the rest keeps its broker stop and its
     take profit at 13037.3 (revision 3.1).
2. **Example 3, STP-GBPUSD-20261203-1000-95 (SELL):**
   - the confirmed rejection triggers at 12977.8, below the zone, so no order is sent;
   - the refusal is recorded "outside the entry zone", and no later order follows from that setup.
3. **Example 2, STP-GBPUSD-20261207-1000-110 (BUY), run twice with different quotes at the trigger:**
   - with an ask of 13000.5, the order is sent;
   - with an ask of 13000.6, it is refused;
   - the bid and the zone are the same in both runs.
4. **Price moves away during sending:** in example 1, the pretend IG's quote is moved out of the zone between the
   trigger and the send. No order is sent and nothing is opened at IG.
5. **Reconciliation:** in every run, the bot's records, IG's positions and the order journal agree. There is no
   order IG does not know about and no position the bot does not know about.

## 12. Amendment, 15 December 2026: observed-extreme structural reference (Bi)

Approved by the owner on 15 Dec 2026 (`stp_recommendation_generation_investigation_20261215.md`, `76f370f`). Built
behind `STP_OBSERVED_EXTREME_REFERENCE`, off if left out (branch `stp-observed-extreme-20261215` `3480bdb`;
`stp_observed_extreme_implementation_20261215.md`). Not deployed.

1. **The case.** Price has moved beyond the last confirmed 4-hour swing on the plan's side: for a BUY, below the last
   swing low; for a SELL, above the last swing high.
2. **The reference.** In that case, the planner uses the **observed extreme** since that swing instead of the swing.
   This is the lowest low (BUY) or highest high (SELL) of the finished 4-hour candles from the swing's candle, the
   finished hourly candles after them, and the price.
3. **What the reference decides:**
   - which entry zones are UNLIKELY (reachability);
   - the 4-hour structure-break close (the extreme ∓ 3 pips).
4. **What stays with the confirmed swing:**
   - it is still recorded;
   - it still decides direction, structure and condition;
   - swing confirmation is unchanged;
   - the observed extreme is never treated as a confirmed swing.
5. **Fixed after publication.** Once a recommendation is published, its structure-break level stays where it was
   published. Re-plans that see further extension do not move it.
6. **Unchanged:** every other validation (zone classes, minimum entry class, ranking, Major primary destination, D-1,
   zone break, lifecycle), STP's independence, the zone-entry executor and trade management. Trade management reads
   the published structure break, as before.

