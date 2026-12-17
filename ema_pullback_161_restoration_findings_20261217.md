# EMA Pullback: 161 vs 167, broker reconciliation and restoration options (17 Dec 2026)

Owner request, 17 Dec 2026. Report only. Nothing deployed and the stake is unchanged. Sources:
- `FINDINGS.md` (the 161 recovery, reports f191694);
- `PROVENANCE.md` (why each difference exists, with citations);
- `broker/` (the broker's own records, with the script `reconcile.py` and the tables `table.txt` and `categories.txt`).

## 0. Status of the requests

| Request | Status |
|---|---|
| Immediate EMA21 cancellation build | **Built**, on branch `ema-pullback-ema21-immediate-cancel-20261217` (from production a81e9ce), behind switch `EMA_PULLBACK_CANCEL_ON_EMA21_CROSS`, off if left out. 14 new tests; 1156 related tests pass. The full-suite commit is queued behind the running STP suite (one pytest at a time). Not deployed. |
| Private repositories | **No access yet.** GitHub rejects both read-only keys (`Permission denied (publickey)`, even on the plain GitHub handshake), so the keys are not registered on GitHub. The source-code comparison therefore still rests on the 6 Nov audit of the running service. |
| Broker reconciliation | **Done.** The 161 service traded on the same broker account as 167 (deal references `EMAPB-…`). All 54 of its positions were matched one-to-one to the broker's transactions. |
| Why each difference exists | **Done** (section 2; full citations in `PROVENANCE.md`). |
| Porting assessment | Section 3; finalised once the code is readable. |

## 1. Broker-confirmed 161 results (27 Oct – 6 Nov 2026)

- **Source:** the broker's activity and transaction history, read once on 17 Dec (login, two reads, logout; production unaffected).
- **What the 161 service opened:** 54 positions, all at £2/pt, all market orders. Its last entry was 6 Nov 06:47:37 UTC; nothing after.
- **Also at the broker:**
  - 55 stop orders, 27–28 Oct, none filled;
  - 38 rejections: 32 "insufficient funds", 6 "too close to market".

| Period | Positions | At own broker stop | Closed by hand | Net pips | Net £ (broker) |
|---|---|---|---|---|---|
| 27–28 Oct | 33 | 10, all −12 (−120.0) | 23 WEB (+392.6) | +272.6 | +544.50 |
| 29 Oct – 6 Nov (the journal's 21 trades) | 21 | 11, all −12 (−132.0) | 10: 5 MOBILE, 4 SYSTEM not at stop/limit, 1 WEB (+219.4) | **+87.4** | **+174.80** |
| **Total** | **54** | **21, all −12 (−252.0)** | **33 (+612.0)** | **+360.0** | **+719.30** |

**Findings:**

1. **The 161 journal was wrong.** For the same 21 trades it records 2 wins, 19 losses and −166.8. The broker shows 9 wins, 12 losses and +87.4 pips.
   - The −12 "broker_closed" rows were assumed values, not the broker's.
   - Example: the 29 Oct 14:20 BUY is "−12 broker_sl" in the journal; the broker shows it closed at 15:31, +29.2.
2. **The 6 Nov "08:15" trade the owner remembers** is the 06:47:37 SELL at 13417.1. It was closed by hand on the WEB channel at 08:16, at 13409.2: **+7.9 pips**. The journal records it as −12.
3. **Every profit came from manual closes.** All 21 positions that reached their own broker stop lost 12. No position reached its 100-pip limit. The 33 hand closes made +612.0.
   - Classification follows the owner's 11 Nov rule: SYSTEM or WEB closes away from the stop/limit are the owner's.
   - The 5 MOBILE closes, 30 Oct 10:31–10:32, are manual. **Owner to confirm they were his.**
4. **The service never closed a position itself, and never moved a stop or limit.**
   - There is no API close, partial close or stop amendment on any of its 54 positions.
   - So the Method B exits (half at 1R, break-even, 3-candle trail, software stop) **never operated at the broker**. They appear only in the service's own journal.
5. **It was not one trade at a time at the broker.**
   - 28 Oct 01:00–01:02: 19 positions opened in about two minutes for one signal (21 open at once).
   - Repeated duplicate pairs on 27–28 Oct.
   - From 29 Oct: up to 5 open at once; 9 of 21 opened while another was open.
6. **Counted once per signal** (first position of each, 31 signals): +95.9 pips. Of that, the trades left to the broker made −115.0; hand closes made +210.9.

**Conclusion.** The broker confirms the account gained +£719.30 from 161 EMA Pullback positions. That gain comes entirely from manual closes, and most of it (+£544.50) from 27–28 Oct, chiefly the duplicate burst the owner closed at 07:29 on 28 Oct. The service's own automated exits made −252.0 pips. The broker evidence does not show a profitable automated strategy; it shows profitable entries that were managed by hand.

## 2. Why 167 differs (citations in `PROVENANCE.md`)

| # | Difference | Origin | Classification |
|---|---|---|---|
| 1 | Arms on a finished candle and enters only from the next candle | The agreed design (6 Nov, `DESIGN.md:150`) says the live price touches the 8 EMA "while a 5-minute candle is forming". The rebuild chose finished-candle arming (`015ce1a`, 7 Nov; live peek on copies `0c5ffa0`, 8 Nov) so live matches the replay. The docstring lists it as a choice "listed for the owner". It was reported as "added without the owner asking" (spec audit 13 Nov) and on 21 Nov. | **Not authorised; contrary to the design.** |
| 2 | No M5 fan | The agreed design says "No fanning rule". **161 itself had no M5 fan gate.** The 6 Nov audit records the M5 EMAs as "NOT required to fan" and the fan as an "unresolved strategy-fidelity discrepancy; do not add gate without owner confirmation". The fan exists only in the original strategy transcript. | Design-specified; the premise that 161 required a fan is not supported. Whether a fan was added to 161 after 6 Nov needs the private repository. |
| 3 | The analyser's trend state, the direction rule and the hourly test must all agree | Owner, 6 Nov: "Emerging trend should arm … the ema pullback"; "I mean arm in the sense of allow"; "the hourly check is there because ema pullback should enter into an established trend". The design's state table and direction rule ("applies to every strategy"). | Owner and design. The emerging-trend part is disputed (owner 7 Nov "ema pullback in trend only"; TREND_ONLY kept off on 14 Dec, E-2). |
| 4 | Several setups and trades at once | Owner, 7 Nov 13:33: "The strategies need to be exactly as specified. No … additions" → `325c701`. Owner, 7 Nov 15:37: "ema pullback is not limited to one trade at a time". `EMA_PULLBACK_ONE_AT_A_TIME` exists (off since the 6 Dec restoration). | **Owner-authorised.** |
| 5 | No stale-quote or slippage guard | Never in the design or the 167 code, so nothing was removed. Reported 21 Nov and 25 Nov; open as ND-07 "not built"; no instruction either way. | **Omission, not authorised.** |
| 6 | Fixed stop 12, take profit 30/100, 20:30 close, no partial/break-even/trail | Owner, 7 Nov: "12 pip sl for ema pullback … run to the 100 pips or the end of the day". 7 Nov 16:41: "is there a trailing stop that would work", then 16:52: "no it's fine 30 pip profit it is". 7 Nov "1" chose TP 100 on big-news days. 8 Nov: TP 100 on trend days. 6 Dec: the mandatory 20:30 close, and the TP100 lock approved. 15–16 Dec: PR-2. | **Owner-authorised.** Method B was never requested for 167 (reported 21 Nov). |

Note: `DESIGN.md:276` still says the trade is held overnight, but the code closes at 20:30 daily. The document is out of date.

## 3. Porting the complete 161 service

**Considered on its merits, not dismissed for its old infrastructure.** From the audit's module map, 161 splits into two layers.

**Strategy and lifecycle (portable in principle):**
- `trend.py` (H1 direction and qualification);
- `pullback.py`, `entry.py`, `intrabar.py` (intrabar touch and entry crossing);
- `state_machine.py` (setup lifecycle);
- `exit_management.py` and `exit_state_machine.py` (Method B);
- `entry_bar_guard.py`;
- `trading_hours.py`.

These are pure logic over candles and prices. They can run on AutoBot's candle store, live price stream and order sender through a thin adapter, as an alternative EMA Pullback engine behind its own switch.

**Infrastructure (replace with AutoBot's):**
- `candle_reader`, `price_source`, `h1_builder`, `ig_client`, `broker_submit`, `broker_position_tracker`;
- `nms_gate` and `watch_state_gate` (these read 161's main-bot files, so they map to AutoBot's analyser);
- `live_execution_gates`, `execution_owner`, `setup_logger`, `ownership`, `main`/`service`.

**What the broker evidence says about porting as-is:**
- 161's execution layer had serious defects:
  - duplicate positions (19 for one signal);
  - up to 5 concurrent positions despite one-at-a-time;
  - a journal that recorded assumed exits.
- Its exit machinery never closed or amended a single position at the broker.
- Porting the whole service unchanged would bring those defects in. Running it as a second process would also put a second decision-maker on the same account.

**What can be preserved:** the strategy and lifecycle logic (intrabar arming and entry, the setup states, its cancellation, the H1 qualification, the exit rules), on AutoBot's execution. AutoBot provides:
- one order per signal;
- the safety rules and records;
- a trade manager that does move stops and close parts at the broker.

The exit rules would be tested at the broker for the first time.

**Blocked on:** reading the code. Feasibility per module, the diff and the effort can only be confirmed once GitHub accepts the keys.

## 4. Restoration options for approval

Each option is behind its own switch, off by default, and is only built and deployed with approval. None changes the stake.

| Option | What | Notes |
|---|---|---|
| **R-A (recommended)** | Port 161's strategy and lifecycle modules (section 3) into AutoBot as an alternative EMA Pullback engine, switch `EMA_PULLBACK_161_ENGINE`, using AutoBot's prices, candles, order sender, safety rules, trade manager and records. Its stale-quote (>3 s) and slippage (>2 pips) refusal goes in the order sender for this engine. | Needs repository access first. Some 161 behaviours reverse owner decisions (Method B exits vs "no it's fine 30 pip profit it is"; one-at-a-time vs "not limited to one trade at a time"; holding vs the 20:30 close). Each would be a separate sub-switch for the owner to set. |
| R-B | Restore individual 161 behaviours inside the current 167 strategy, each behind its own switch: intrabar arming and entry in the touch candle; the stale-quote and slippage guards; Method B exits; an analyser-veto-only direction mode. | Smaller steps, no repository needed for most, but it is a reconstruction, not the original code. |
| R-C | Run the 161 service beside AutoBot. | **Not recommended:** a second decision-maker on the account, its own broker client, and the execution defects in section 1. |

The immediate EMA21 cancellation (built) works with R-A and R-B.

**Owner inputs needed:**
1. Register the two read-only keys on GitHub (Settings → Deploy keys, one per repository, read-only). GitHub does not currently recognise either key.
2. Confirm that the 5 MOBILE closes (30 Oct 10:31–10:32) were yours.
3. Choose R-A, R-B or R-C.
4. For each 161 behaviour that reverses an earlier decision (exits, several at once, overnight holding), say whether 161's version should be available as a switch.
