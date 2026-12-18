# R2 — Portfolio coordination: design for approval (18 December 2026)

**Scope:** design only.
- No code, configuration, switch or stake change.
- No replay, and no test run.
- The build queue was not touched.

**Evidence:**
- live records only: `data/records/GBPUSD/trades.jsonl` and decisions, 9–18 Dec, live trades only;
- the production code at `efc7754`;
- the day report `day_investigation_20261218.md`, for trade numbers #1–#19.

Owner's constraints, kept throughout:
- no arbitrary limits;
- no first-to-enter precedence;
- the stake stays at £10 a pip.

## 1. How exposure is controlled today

| Control | Where | What it does | What it does not do |
|---|---|---|---|
| One per strategy | `safety/rules.py:120-145`, `config/settings.toml:65` (`max_open_trades_per_strategy = 1`); STP one each way (`rules.py:128-133`) | stops one strategy stacking | nothing across strategies |
| Most at once | `rules.py:147-152`, `settings.toml:67` (`max_open_trades = 7`) | caps the count of trades | counts trades, not risk or direction. It excludes STP and EMA Pullback (`strategies/common.py:489-492`) |
| Total risk | `rules.py:159-165`, `settings.toml:144` (`max_total_risk_gbp = 100000`) | sums stop × size over open trades | the comment says it is "set so it is never reached" (owner, 8 Nov). **There is in effect no aggregate risk control** |
| Opposite position (rule 12) | `rules.py:253-267`, `OPPOSITE_POSITION_RULE=all` | blocks entries against another strategy's open trade | **same-direction stacking is untouched.** STP is exempt both ways (`rules.py:258-260`) |
| One signal, one trade (rule 11) | `rules.py:235-250`, `ONE_SIGNAL_ONE_TRADE=off` | a shared signal key across reversal strategies; the only existing "same opportunity" mechanism | off. It covers only strategies that publish a `signal` key |
| Tick strategies | `trading/engine.py:1058-1085` | LSR and Momentum go straight to the same `decide()`. The analyser is "not applied" and there is no regime | they see other strategies only through rules 5, 7 and 12 |
| Daily loss stop | – | none exists | – |

**Conclusion:** every control is per trade or per strategy. Nothing knows that two trades express the same view of the same move.

## 2. Live evidence, 9–18 Dec (99 live trades)

### 2.1 How often entries stack

- **48 of 99 entries** opened while another strategy already held the same direction.
- They fell on 7 of the 7 trading days with trades: 9 Dec 1, 10 Dec 5, 11 Dec 3, 14 Dec 12, 15 Dec 5, 17 Dec 10, 18 Dec 12.

**Most same-direction trades open at once, per day:**

| Day | Most open at once |
|---|---|
| 9 Dec | 2 |
| 10 Dec | 2 |
| 11 Dec | 3 |
| 14 Dec | 5 (sells, 14:30) |
| 15 Dec | 3 |
| 17 Dec | 3 |
| 18 Dec | **6** (sells, 09:40) |

**Combined stop risk** (opening stop × opening size; STP halves not deducted) at the largest stacks:

| Time | Entry | Stack | Combined stop risk |
|---|---|---|---|
| 18 Dec 08:35 | LSR SELL (#9) | joined STP, Momentum, level reversal, range trade and slow grind | **£1,180** |
| 18 Dec 09:40 | range trade SELL (#11) | six sells | £1,180 |
| 18 Dec 08:21 | slow grind SELL (#8) | five sells | £1,000 |
| 14 Dec 12:18 | slow grind SELL | joined 3 EMA Pullback and 1 level reversal sell | £711 |
| 14 Dec 14:53 | Momentum SELL | joined 3 EMA Pullback sells | £660 |

### 2.2 Stacked trades do no worse on their own; the damage is concentration

**Win/loss counts (live closes, owner closes excluded):**
- entries that joined a stack: 17 won, 25 lost (of 42 closed);
- entries made alone: 16 won, 32 lost (of 49 closed).

So the problem is **not** that a joining trade is worse taken alone. It is that the stacked trades **succeed or fail together**. Today's three loss clusters were each one view closed at once:
- 07:23–07:25: three longs;
- 10:00: three sells;
- 13:13–13:43: three sells.

### 2.3 Today's stop ladder at 08:35 (five sells plus the STP rest open, bid about 12785)

| If the ask reached | Stops hit | Open sells marked at that price |
|---|---|---|
| 12797.5 (+12.5 pips) | slow grind | −£590 |
| 12803.8 (+19) | + range trade, LSR | −£812 |
| 12812.4 (+27) | all six | −£987 |

- No single strategy's stop was more than £300 (Momentum, 30 pips).
- Together, a 12-pip move against the view cost twice that.
- A 27-pip move, inside the day's 54-pip range, cost over three times that.

### 2.4 The stacks share a recorded movement identity

Of the 48 joining entries, **20** carry the same regime journey origin as a trade they joined. The context field `opportunity_context.journey.origin_utc` exists on 41 of the 99 trades: it is not recorded for the tick strategies, nor before the context was added.

The data to recognise "the same movement" is mostly already recorded. It is not used for admission.

## 3. Defining "the same market movement" from existing structures

No new numbers. Each option reuses an identity that a component already publishes.

| Option | Identity | Source | Strength | Weakness |
|---|---|---|---|---|
| M1 regime journey event | (journey origin, direction, latest status event: UNDER WAY / ARRIVED / REJECTED at zone Z, test n) | Market Context (`opportunity_context.journey`, `context_changes.jsonl`) | Hourly scale; one identity for a whole leg. Today's 07:40–08:35 sells all sat in "up journey from 12720.2, REJECTED at 12810.5–12817.2 (07:20, test 1)" | Coarse. A two-way range day can sit under one journey event for hours (07:55–09:55 today) |
| M2 analyser episode | (state, direction, `since_utc`) | `analyser/GBPUSD/state_changes.jsonl` | 5-minute scale; matches the slow-grind and continuation strategies | Flips often (four times 13:10–14:00 today), so it would split one move into several |
| M3 STP zone / physical visit | (zone, visit key) | STP zone entry; the approved cadence spec's "physical visit" (`stp_planning_cadence_spec_20261218.md` §4) | Already approved as "the same visit" for STP | Covers only trades at STP zones |
| M4 hourly swing leg | from the last confirmed hourly swing high/low to now, direction | hourly structure in Market Context | Structural and slow to change | Lags. A 37-pip news leg inside one hourly candle is invisible until the swing confirms |

**Recommended definition: M1 as the movement, refined by M3 where a trade is at an STP zone.**
- M1 is the one structure that already gives every non-STP idea a leg identity, a destination and the pips travelled. The regime records `travelled_pips` and the remaining distance.
- M2 is too unstable to be an identity. M4 is too slow.
- This choice is the R3 investigation's to confirm. R2 must not create its own reading of direction: the owner asked for no new directional authority. The movement key only says *which leg*, never *which way to trade*.

## 4. A combined risk-to-stops measure

**Movement risk:** for each open movement key and direction, the sum over its open trades of (distance from the current executable price to the broker stop) × size.
- It is computed on every tick from data the bot already holds: `open_trades.json` stops and the stream quote.
- Its stop ladder, as in §2.3, shows the loss if price reaches each stop in turn. That makes clustered stops visible: today 12797.5 and 12797.7, three stops within 2 pips.

**Book risk:** the same, summed over all movement keys, both directions shown. Opposite positions do not cancel in this measure: each stop is a separate loss.

**Uses:**
- the dashboard and records, at once and with no behaviour change;
- admission (option P2 below), once the owner approves a budget.

## 5. Allocation without first-come precedence

| Option | Rule | Precedence | Cost / risk |
|---|---|---|---|
| **P1 one view, one risk unit** | A movement key in one direction may carry at most **one trade's risk unit**. Unit = the stake × the stop of the trade holding it (the existing per-strategy stops). A second strategy's idea on the same key is **compared, not refused by arrival order**: it replaces the holder only if it is materially better placed by the movement's own measures (more room to the journey's destination, less travelled since the origin, a stop at structure rather than a fixed distance). Otherwise it is recorded as "same movement already held" | the better-placed idea, by recorded facts | Replacing means closing a live trade early: one more spread, and a close decision the owner must approve. The "materially better" test needs a rule; it can be derived from the spread (the cost of switching) |
| **P2 movement risk budget** | New same-key entries are allowed while movement risk (§4) stays within a budget. Budget = the stake × the **largest approved initial stop among the strategies eligible on that key**, so one full-stop loss per movement | none; any eligible strategy while room remains | The budget is derived, not picked, but it is still the owner's choice of "one strategy-stop per movement". Allows several small-stop trades together |
| **P3 stand-aside on disagreement** | When the movement key's own facts contradict a new entry (the journey ARRIVED or REJECTED against it, or remaining room under the entry's stop), the idea is **not taken by any strategy** | none | Overlaps the approved A–C corrections and R3's coherence question. It would be a filter if built per strategy, so it should be built only as part of R3's single reading |
| P4 netting by direction | Count only net exposure | – | **Rejected.** Opposite trades do not offset stop risk (§4), and netting would hide today's STP both-ways positions |

**Recommended: P2 for admission plus P1's comparison as the tie-break,** without the replacement close at first. In plain terms:
- a second trade on the same movement is admitted only if the movement's combined stop risk stays within one strategy-stop at the current stake;
- when two eligible ideas arrive together (as at 06:10 or 15:36 today), the better-placed one is chosen on room and distance travelled, not on arrival order.

Replacement of an open trade (P1 in full) should follow only if the owner wants it, after live observation.

**STP:**
- STP's exemption from rule 12 and from the most-at-once count is an approved decision (D-10).
- The design would count STP's risk in the movement risk (M3 refines its key), but does **not** change its exemption unless the owner decides so with R4.

## 6. Daily loss-stop policy

**Options. All stop new entries only; open trades keep their own approved exits and broker stops.** Closing everything at a threshold would create a new exit, and none is proposed.

| Option | Trigger | How the threshold is derived (not picked) |
|---|---|---|
| L1 money | realised + open loss for the UK day reaches a threshold | from the stake and stops: the threshold equals **k full-stop losses at £10 a pip**, with k the owner's choice. The scale in live data, 9–18 Dec daily results from bot closes by close day: −£526, +£300, +£350, +£363, −£638, +£1,158, and −£1,358.50 today (broker) |
| L2 independent views | the number of **distinct movement keys** that hit their stops in the day reaches n | counts failed *views*, not trades, so the 10:00 cluster counts once. n is the owner's |
| L3 regime-aware pause | after a movement key's trades all stop out, no new entry on the **same key** for the rest of that key's life | no number at all. It stops repeating a view that failed: #13 and #18 today were repeats of failed views |

**Recommended:**
- **L3 first.** It needs no threshold and targets the repetition seen today (§4.4 of the day report).
- **L2** as the daily stop, with n set by the owner.
- **L1** is the simplest, but any money figure is a choice the owner must make. The data above gives only the scale.

## 7. What it would and would not have done today (qualitative, no totals)

| Trade | P2 movement budget + tie-break | L3 |
|---|---|---|
| #1 breakout BUY and #2 level reversal BUY (06:10, same second, same up journey ARRIVED) | **one of them**, the better-placed. Both had a Prior of about 17.6 and no room, so the tie-break gives no clear winner. A–C refuses both anyway | – |
| #3 STP SELL / #4 STP BUY | different directions: outside R2 (R4's question) | – |
| #5 Momentum SELL 07:40 (first on the "rejected at 12810.5–12817.2" key) | admitted | – |
| #6 LR, #7 range, #8 SG, #9 LSR sells 08:03–08:35 (same key) | **refused while #5's risk filled the budget** (Momentum's 30-pip stop = one full unit). This is not precedence: any of them could have held the unit had it arrived first, and P1 in full would compare them. #7, the one winner, would also have been refused | – |
| #11 range SELL 09:40 | refused (same key; #5 and #9 open) | – |
| #13 LR SELL 12:01 (TREND up journey, a different key) | admitted, but movement risk counts #5 and #9 still open on the older key | if the older key's view had failed, no. It had not yet |
| #14 LSR SELL 13:29 and #15 STP SELL 13:48 (journey ARRIVED / REJECTED, test 2) | #14 admitted. #15 under M3 is its own zone key, so admitted. Whether STP counts in the same budget is an owner question | – |
| #16 Momentum SELL 14:35 (same key as #14/#15) | refused if #14 and #15 filled the budget | – |
| #18 SG SELL 15:36 | journey down ARRIVED; same direction as #14 and #16 → refused while they were open | – |
| #19 STP BUY 15:36 | unaffected (STP, opposite direction) | – |

**What R2 would NOT fix:**
- late entries taken alone (#5 itself);
- wrong market readings (R3);
- STP both-ways trading (R4);
- long holds (R5).

It also **would have refused #7, the morning's only winner**. A budget cannot know which stacked trade will win.

## 8. Open questions for the owner

1. **The movement key:** M1 (the regime journey event) refined by M3 for STP, subject to R3's findings?
2. **Budget size:** one strategy-stop per movement at the current stake (P2), or one trade per movement (P1 without replacement)?
3. **Tie-break facts:** room to destination, then distance travelled since origin? And should replacement of an open trade ever be allowed?
4. **STP:** should its risk count in the movement budget, given its D-10 exemption? This links to R4.
5. **Daily stop:** L3 (no repeat of a failed view) plus L2 with your n, or an L1 money figure? New entries only?
6. **Visibility first:** record movement risk and the stop ladder (§4) on the dashboard and in records, with no behaviour change, before any admission rule?

**Recommendation:**
1. Approve item 6 (measurement only) now.
2. Decide items 1–5 after R3 confirms which component owns the movement identity, so that R2 does not become a second reading of the market.
