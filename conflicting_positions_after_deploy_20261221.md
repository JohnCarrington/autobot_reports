# Conflicting BUY and SELL positions after the 12:27 deployment, 21 December 2026

Read-only investigation from the live records (`data/records/GBPUSD/decisions.jsonl`, `trades.jsonl`) and the stored candles, 12:27–14:56 UTC. No code changes, no replays, no new restrictions.

## Price

- The day's low was 12758, in the 08:00 hour. From there GBPUSD rose to 12800.2 at 14:05.
- After the deployment, price rotated between 12779 and 12800.
  - The hourly lows were 12781.7, 12779 and about 12784.
  - The hourly highs were 12796.7, 12798 and 12800.2.
- At 14:50 two 5-minute closes above 12793.1, the top of the hourly range, confirmed a breakout upwards.

## Trades opened since 12:27: four, all SELL

| Opened | Strategy | Entry | Market Analyser (5-minute state) | Market Intelligence: hourly regime, then journey | STP movement it belongs to (PMA reading) | Admission | How it closed |
|---|---|---|---|---|---|---|---|
| 12:30 | Range Trade sell | 12792.7 | trend up (slow grind) | REVERSAL RISK, down, since 12:00. Journey **up**, ARRIVED at its destination (weekly pivot 12800) | SELL 210 (zone 12794.2–12803.2, open since 00:00): **awaiting arrival, unresolved** | **PMA validation (new).** The regime is not RANGING, so the PMA step replaces the Analyser's state table. Unresolved admits (RC-5) | Closed by the bot at 13:38, at 12779.1 |
| 13:15 | Slow Grind sell | 12783.1 | trend up (slow grind) | RANGING 12756.5–12793.1 (since 12:50). Journey up, REJECTED at the destination | SELL 210: **awaiting arrival, unresolved** | **PMA validation (new).** SLOW_GRIND_RANGING_REFUSAL is off (RC-21). Unresolved admits | **Stop** at 14:02 (12798.1) |
| 14:10 | Range Trade sell | 12790.2 | emerging trend up | RANGING. Journey up, ARRIVED, three tests, rejected | SELL 221 (zone 12791.6–12803.2, issued 14:00): **materialising, supported** | **RT-1**, the existing range permission. The PMA step does not apply in RANGING | Closed by the bot at 14:55 (range top gave way) |
| 14:24 | Level Reversal sell | 12786.7 | emerging trend down | RANGING. Journey up, ARRIVED, rejected | SELL 221: **materialising, supported** | Level Reversal hourly structure (RC-7). PMA_VALIDATION_LEVEL_REVERSAL is off | Closed by the bot at 14:55 (same reason) |

## BUY ideas since 12:27: two were admitted, both refused by a safety control

| Time | Strategy | Strategy layer | PMA | Order |
|---|---|---|---|---|
| 14:20:00 | Slow Grind buy | – | BUY 220: **failing, contradicted** | refused by PMA validation |
| 14:20:11 | Slow Grind buy, 12794.5 | admitted | BUY 220 (issued 12:30, zone 12791.6–12803.2): **materialising, supported** | **refused: opposite an open position, 2 sell trades open (LSR, Range Trade)** |
| 14:55:48 | EMA Pullback buy | admitted | (not validated) | **refused: opposite an open position, 1 sell trade open (LSR)** |

## Why SELL exposure grew while price rose

1. **The first sells kept the buys out.**
   - `OPPOSITE_POSITION_RULE=all` is an existing safety control, and it is unchanged.
   - It refuses a new trade that is opposite any open non-STP trade. It does not refuse another trade on the same side.
   - The LSR sell opened at 11:08, before the deployment, and is still open. It and the Range Trade sell at 14:10 refused the two BUYs that the strategies and the PMA had admitted.
   - Over the same period, three more sells could join. The rule does not count STP trades, so the STP buy from 10:03 did not refuse sells.
2. **Market Intelligence read the up move as finished, not continuing.**
   - It identified the up journey from 12777.7, and at 12:30 classed it as ARRIVED at its destination, the weekly pivot 12800.
   - From 12:50 the hourly regime was RANGING, 12756.5–12793.1, and at 13:15 the journey was REJECTED.
   - That classification is what lets the range and reversal sells work near the top of the range.
3. **STP anticipated a SELL from the same area all day.**
   - SELL 210 had its zone at 12794.2–12803.2 from 00:00.
   - From 14:00, BUY 220 and SELL 221 were **both active on the same zone**, 12791.6–12803.2.
   - Each sell belonged to an active STP SELL movement.
4. **The PMA read each scenario on its own.**
   - At 12:30 and 13:15, SELL 210 was "awaiting arrival": price was below the zone, so the movement had not started. That is unresolved, and unresolved admits.
     - The 13:15 sell was 11 pips below the zone and still counted as belonging to it.
   - At 14:10 and 14:24, SELL 221 read "materialising". At 14:20:11, BUY 220 read "materialising" too. In the same minute, at 14:20:00, it had read "failing".
   - With price inside a zone shared by a BUY and a SELL plan, the PMA supported both directions within minutes of each other.

## Did the new machinery recognise the upward movement?

| Layer | Recognised the up move? |
|---|---|
| Market Analyser (5-minute) | **Yes.** It read trend up (slow grind) from 10:15, then emerging trend up. |
| Market Intelligence journey | **It saw the up journey, but as arrived at its destination and then rejected.** It did not read it as continuing until 14:55, when the breakout above 12793.1 was confirmed ("the up journey resumed"). |
| STP | **Both ways.** BUY 220 from 12:30, alongside SELL 210 and later SELL 221 on the same zone. |
| PMA | **Both ways.** BUY 220 materialising (supported a Slow Grind buy at 14:20:11), and SELL 221 materialising at the same time. |
| Regime management | **Yes, at 14:55.** "Range top gave way … hourly emerging trend (up)". It closed the 14:10 and 14:24 sells. |

**Why the sells were still permitted:**
- **12:30 and 13:15, the two admissions that depend on the new configuration.** Before the deployment, both would have been refused:
  - the Range Trade sell by the state table ("trend" does not allow range trade);
  - the Slow Grind sell by the state table (Slow Grind only in the trend's direction) and by correction A (RANGING).
  - With RC-20/RC-21, the PMA step decided instead. Its verdict was unresolved, and RC-5 makes unresolved admit.
- **14:10 and 14:24.** These came through the existing range permission (RT-1) and the Level Reversal hourly structure (RC-7). Each was supported by an active STP SELL movement.

## What this shows (observations, no new rules)

- **Unresolved admitted the two sells against the trend.** Both rested on "awaiting arrival": the STP SELL movement had not begun.
- **The PMA supports opposite directions at once.** When STP keeps a BUY and a SELL on the same zone, the PMA supports both, so it does not settle which way is current.
- **An open sell blocks buys but not more sells.** The opposite-position rule, with an open sell from before the deployment (LSR, 11:08), refused both of today's admitted buys and left the sell side open.

## Open now (14:56)

- **BUY:**
  - STP structural, from 10:03, at 12773.8.
- **SELL:**
  - STP structural, from 10:54, at 12794.3, £5.79/pip;
  - LSR, from 11:08, at 12784.0, stop 12802.0.
