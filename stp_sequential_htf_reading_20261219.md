# Sequential STP decisions against the higher-timeframe reading, 17 and 18 December 2026

Owner, 19 Dec 2026, item 2: *"Connect the sequential STP to the higher-timeframe reading (weekly, daily, 4-hour,
1-hour, 5-minute) in the research worktree. STP's approved rules stay exactly as they are. Show, moment by moment on
17 and 18 December, what the higher-timeframe reading said at each STP decision and whether it supported or
contradicted it."*

Research only. The reading is **attached alongside STP and does not feed it**. No STP rule, number or decision changed:
- the STP decisions are those of the Build 2 production code (switches on) in the demonstration runs (report
  `stp_sequential_build2_demonstration_20261219.md`);
- the reading is Build 1's five-scale observer (`htf_context.py`, unchanged), fed the same stored broker ticks;
- each decision is read on the tick **before** the decision's tick, so only what was known at that moment is used.

What a verdict means:
- Each frame gets a verdict for the decision's own direction, from Build 1's unchanged premise contract
  (`premise_evidence`):
  - **S, support:** the frame's established leg is in the decision's direction and holding (continuation,
    correction, reclaimed and so on). Also when the opposite leg is breached or has failed.
  - **C, contradict:** the frame's leg is in the decision's direction but breached or failed; or the opposite leg is
    holding.
  - **U, unresolved:** no established leg, a mixed or range structure, or an opposite leg in a neutral phase.
- In brackets, each cell shows the frame's leg, its phase (for example correction or breach held) and the event
  that defines it.
- **Weekly** is research context only. It is shown **unresolved whenever the weekly structure itself is mixed**
  (owner, 19 Dec). The weekly W1 sequence is a contraction (lower high, higher low), so it is unresolved throughout
  both days.

Code: `research/movement_recovery/stp_htf_alignment.py` on branch `research/movement-recovery-20261218`.
Output: `out/stp_htf/dec17`, `out/stp_htf/dec18` (`alignment.json` holds every frame's protected swing, extreme and
defining event).

## 1. What the reading said at each entry

| day | time | decision | 1w | 1d | 4h | 1h | 5m |
|---|---|---|---|---|---|---|---|
| 17 Dec | 08:35:11 | SELL movement started and entered (0505-1) | U | **S** | **S** | C (higher low) | C (breach held) |
| 18 Dec | 06:12:07 | SELL movement started and entered (0600-3) | U | **S** | **S** | C (extension up) | C (higher low) |
| 18 Dec | 09:01:04 | BUY movement started at terminal arrival and entered (0815-7) | U | C | C | **S** | C (extension down) |
| 18 Dec | 14:38:23 | BUY re-entry on M2's origin (0815-7#t2) | U | C | C | **S** | C (breach held) |

- **No entry had the daily, 4-hour and 1-hour frames all on its side.** The two SELLs agreed with the daily and 4-hour
  frames and went against the 1-hour. The two BUYs were the reverse.
- **The 5-minute frame contradicted all four entries.** These are zone entries against the local move, which is what
  STP's approach rule (I1–I4) requires: "UP into resistance, then DOWN". So a contradicting 5-minute reading at entry
  is what STP's own design produces, not a conflict with it.
- What happened next, without totals:
  - the 17 Dec SELL was stopped 2 min 44 s later;
  - the 06:12 SELL reached its primary;
  - the 09:01 BUY was stopped at break-even;
  - the 14:38 BUY was closed at the 20:30 UK close.
- Four entries over two days cannot show whether the reading would have helped. This shows the readings only, and
  nothing about agreement or disagreement is proposed as a rule.

## 2. 18 December, every decision
| time UTC | decision | dir | plan | 1w | 1d | 4h | 1h | 5m | detail |
|---|---|---|---|---|---|---|---|---|---|
| 12-18 06:12:07 | movement initiated (initial selection) | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/continuation) | C (down/failed_extension_swing) | zone ['12810.5', '12817.2'], primary 12800.6 |
| 12-18 06:12:07 | STP entry | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/continuation) | C (down/failed_extension_swing) | at 12810.8 |
| 12-18 07:22:47 | STP exit: half close | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/correction) | C (down/failed_extension_swing) | 12802.1 (its half-close target (the rest to its ta |
| 12-18 07:25:00 | at destination | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/correction) | C (down/failed_extension_swing) |  |
| 12-18 09:01:04 | STP exit: close | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/correction) | S (down/continuation) | 12778.7 (completion of movement STP-GBPUSD-2026121 |
| 12-18 09:01:04 | movement concluded by terminal arrival at STP-GBPUSD-20261218-0815-7 | SELL | 8-0600-3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/correction) | S (down/continuation) | the concluded movement's direction |
| 12-18 09:01:04 | completion close | SELL | 156e26e3 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (up/correction) | S (down/continuation) | 12778.7 |
| 12-18 09:01:04 | movement initiated (terminal arrival) | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | S (up/correction) | C (down/continuation) | zone ['12767.6', '12778.7'], primary 12810.5 |
| 12-18 09:01:04 | STP entry | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | S (up/correction) | C (down/continuation) | at 12778.7 |
| 12-18 10:14:11 | STP exit: stopped by IG | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | S (up/correction) | U (down/reclaimed) | 12778.6 (the stop at IG (trailed to 12778.7)) |
| 12-18 14:38:23 | STP entry | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | S (up/correction) | C (up/breach_held) | at 12778.7 |
| 12-18 20:30:00 | STP exit: forced close | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | C (down/correction) | C (up/breach_unconfirmed) | 12782.9 (20:30 UK close) |
| 12-18 21:00:00 | break pending | BUY | 8-0815-7 | U (mixed/correction) | C (down/correction) | C (down/correction) | C (down/correction) | C (up/breach_held) | 12763.6 |

Notes:
- **09:01:04.** The SELL's completion close and the start of the BUY are the same moment. The SELL rows read the daily
  and 4-hour frames as support and the 1-hour as contradict; the BUY rows read the same frames the other way round.
- **10:14:11.** When the BUY was stopped, the 5-minute frame was unresolved: its down leg had been reclaimed.
- **20:30 and 21:00.** The 1-hour frame had turned down (correction), so the daily, 4-hour and 1-hour frames all
  contradicted the BUY movement before its hourly break watch at 21:00.

## 3. 17 December, every decision
| time UTC | decision | dir | plan | 1w | 1d | 4h | 1h | 5m | detail |
|---|---|---|---|---|---|---|---|---|---|
| 12-17 08:35:11 | movement initiated (initial selection) | SELL | 7-0505-1 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (down/failed_extension_swing) | C (down/breach_held) | zone ['12774.2', '12776.2'], primary 12750.3 |
| 12-17 08:35:11 | STP entry | SELL | 7-0505-1 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (down/failed_extension_swing) | C (down/breach_held) | at 12774.2 |
| 12-17 08:37:55 | STP exit: stopped by IG | SELL | 7-0505-1 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (down/breach_unconfirmed) | C (down/breach_held) | 12783.1 (the stop at IG) |
| 12-17 09:00:00 | break pending | SELL | 7-0505-1 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (down/breach_held) | C (down/breach_held) | 12781.2 |
| 12-17 12:00:00 | invalidated | SELL | 7-0505-1 | U (mixed/correction) | S (down/correction) | S (down/correction) | C (down/failed_extension_swing) | S (up/failed_extension_swing) | 12781.3 |

Notes:
- **08:35:11.** The SELL entered with the daily and 4-hour frames supporting it. The 1-hour was against it (a higher
  low on its down leg was failing to extend), and so was the 5-minute (its down leg's protected swing was breached and
  held at the 5-minute close). It was stopped at 08:37:55.
- **12:00.** By the invalidation, the 5-minute frame had turned up and that up leg had failed to extend, which reads
  as support for the SELL premise. The 1-hour frame still contradicted it.
- No further STP decision was taken on 17 Dec (see the Build 2 report, §5).

## 4. Limits

- The 5-minute and 1-hour readings use Build 1's protected-swing references. Those are known to be late: a median
  25 min after the turn on the 5-minute frame (`movement_earlier_watcher_20261219.md`). An earlier reference would
  change some 5-minute and 1-hour cells. No reference has been chosen.
- The weekly frame has no approved rule and is shown as context only.
- Nothing here gates, delays or sizes any STP decision. Feeding the reading into STP would be a rule change and needs
  the owner's decision.
