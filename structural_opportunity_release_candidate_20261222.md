# Structural opportunity assessment (O1, record only): release candidate for deployment approval

22 December 2026. Release candidate **`rc/structural-opportunity-20261222`** at **bd9e90e**, built on production 7992647 (the PMA directional assessment, live since 22 December 03:53:40 UTC). **Not deployed.**

Full regression suite (four parallel groups, on this candidate, 22 Dec 05:09–06:20 UTC): **4,664 passed, 7 skipped, 0 failed** (4,671 tests).

Owner decision (21 December, proposal 1377a18): "Record only first at 0.5, Major zones only, all strategies". Follow-up release: "Separate follow-up release".

## 1. What it records

One switch, `STRUCTURAL_OPPORTUNITY_RECORD` (`on`/`off`, off if left out).

Each recorded strategy's prospective record gains `structural_opportunity`, at the idea and again at the open. A strategy is recorded when its `PROSPECTIVE_RECORD_<STRATEGY>` is on, which all eight are in production.

| Item | Meaning |
|---|---|
| `obstacle` | The first Market Intelligence **Major** zone strictly ahead of the entry (above a buy, below a sell) |
| `room_pips` | Entry to that zone's near edge |
| `available_reward_pips`, `reward_to` | The room, or the strategy's own target if that is nearer |
| `risk_pips` | The strategy's own stop |
| `available_rr` | Reward / risk by the planner's formula (rounded to 0.1) |
| `below_reference` | `available_rr` < 0.5, the owner's reference. **Recorded only** |
| `own_target_beyond_obstacle` | Whether the strategy's target lies beyond the obstacle |

For information only (never in the reward):
- a Major zone the entry sits inside (its far edge, and the ratio to it);
- the opposing trend's protected levels:
  - the hourly classifier's boundary when the hourly trend opposes the trade;
  - the 4-hour invalidation when the 4-hour direction opposes it;
- the journey's destination;
- the STP plan's destination when the idea belongs to a plan;
- the PMA's interpreted movement.

**Stops and targets:**
- **At the idea:** the strategy's own distances (Slow Grind 15/20, EMA pullback 12/30, …).
- **Stops set as prices at the order** (level reversal, session sweep, STP structural, Momentum): not known at the idea, so its ratio is blank there. The open records the trade's own prices.
- **LSR and Momentum** have no fixed target. They are recorded with the room to the obstacle as the reward.

It is a composition of existing machinery. No level is calculated, and no number other than the approved 0.5 reference is used.

**Record only:** nothing reads it to admit, refuse, size or exit. A test checks that:
- only `trading/prospective_recording.py` imports it;
- the safety rules, the order sender, the engine and the strategies never name it.

A failure is logged once and never reaches trading.

## 2. Today's examples (from the recorded barrier map)

| Entry | Obstacle | Room | Risk | Available R:R | Below 0.5 |
|---|---|---|---|---|---|
| 21 Dec 01:45 Slow Grind buy 12790.7 | Major 12791.6–12803.2 | 0.9 | 15.0 | 0.1 | yes |
| 21 Dec 14:55 EMA pullback buy 12800.4 (inside 12791.6–12803.2) | Major 12809.2 | 8.8 | 12.0 | 0.7 | no |

The 01:45 record also shows:
- the opposing protected levels 12809.2 (hourly) and 12820.7 (4-hour);
- the STP buy plan's destination 12791.6, 0.9 pip ahead.

## 3. Tests

- **New:** `tests/technical/test_structural_opportunity_20261221.py`, 14 tests:
  - the two cases above;
  - Moderate zones are not obstacles;
  - a sell looks down;
  - protected levels are only the opposing trend's;
  - unknown stop or no structure → blank;
  - the switch: off if left out, read from the settings;
  - the module imports only `decimal` and `typing`;
  - record only (nothing deciding names it);
  - the wiring through the recorder's `fields()`:
    - idea with the plan destination when it belongs to a plan;
    - none when it does not;
    - the open uses the trade's prices;
    - STP structural's idea has no stop yet;
    - off leaves the record unchanged.
- **Found and fixed while writing the wiring tests** (before commit):
  - the plan membership was compared with the wrong string;
  - STP structural's idea took a generic stop distance.
- **Scoped hook** on bd9e90e (17 core files plus this build's neighbours): 1,557 passed.
- **Full suite on this candidate:** 4,664 passed, 7 skipped, 0 failed: groups of 1,130, 921, 878 (+7 skipped) and 1,735, run as four parallel groups at the lowest priority on copies of bd9e90e, 05:09–06:20 UTC. No test was amended.

## 4. Deployment line (for approval; nothing applied)

```
STRUCTURAL_OPPORTUNITY_RECORD=on
```

Every other switch is unchanged.

Steps on approval:
1. Back up `.env`.
2. Tag the undo point `pre-deploy-structural-opportunity-20261222` at 7992647.
3. Check out bd9e90e detached in /opt/autobot.
4. Add the line.
5. You restart autobot-prices and the dashboard.
6. Health checks, including the first idea or open record carrying `structural_opportunity`.
