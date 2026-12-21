# PMA continuous directional assessment: build report (P1–P6)

21 December 2026. Branch `pma-directional-20261221` at **0693300**, built from production 120e3cd and pushed. **Not deployed.** No replay was run, and the full suite was not run: per the process rules, it runs only on the final release candidate.

Approved proposal: `pma_directional_assessment_proposal_20261221.md` (60f9272). Owner decisions: D1 keep refusing when unresolved; D2 the 5-minute structure is approved; D3 display only; D4 publish the common assessment for all eight strategies, with operational validation for Slow Grind and Range Trade only and Breakout/Level Reversal validation kept off.

## What was built

| | Change | Where |
|---|---|---|
| P1 | The directional assessment. It composes existing readings and calculates no structure of its own. **Prevailing**: the 4-hour layer from Market Intelligence (direction, condition, invalidation). **Hourly**: the hourly classifier's state, direction and range. **Immediate**: the shared 5-minute structure (leg, protected swing, phase, breach episodes). Each layer is named by the existing rule that defines it. A leg against the hourly trend is a *temporary correction*, never a reversal. | `pma/direction.py` (new) |
| P2 | Every live broker price goes to the shared structure as it arrives (`Live.tick`). A breach of a protected swing opens on the tick and is resolved at the completed 5-minute close. The bar's prices are not counted again at the close. | `market_structure/htf.py`, `trading/prospective_recording.py`, `trading/engine.py` |
| P3 | `PMA_DIRECTIONAL_VALIDATION`: for strategies whose `PMA_VALIDATION_<STRATEGY>` is on (Slow Grind and Range Trade), the validation verdict comes from the assessment. **Supported** means the confirmed 5-minute movement is in the idea's direction. **Contradicted** means the confirmed movement is opposite, and the idea is refused. Anything else is **unresolved** and admits, as today. | `trading/prospective_recording.py` |
| P4 | An anticipated STP movement neither supports nor refuses. STP membership is recorded as context only. STP's entry zone and each strategy's own setup rules are unchanged. | same |
| P5 | `pma.json` gains the assessment, each STP record read against it, and **every open position** read against it, including trades taken over at a restart. This is display only: no exit or management change. | same |
| P6 | `OPPOSITE_POSITION_RULE=pma`: behaves as `all`, **except** an entry whose direction the assessment **supports**. Unresolved, developing, contradicted, or no assessment: refused as `all`, with the PMA's reason in the refusal. STP structural stays excluded both ways. Safety imports nothing new: the engine passes it one callable. | `safety/rules.py`, `orders/sender.py`, `trading/engine.py`, `config/switches.py` |

The verdict is **supported** or **contradicted** only when the 5-minute movement is **confirmed**. Confirmed means:

- an established leg;
- the structure still reading in that direction;
- the protected swing not breached;
- no failed-extension swing since.

A tick breach, a held breach or a failed extension makes the movement *developing*. Mixed structure or no leg makes it *unresolved*. Higher-timeframe direction is published and related ("with" or "against"), but it never decides a verdict.

New switches `PMA_DIRECTIONAL_ASSESSMENT` and `PMA_DIRECTIONAL_VALIDATION` are **off if left out**. With them off, the recorder calls exactly what it called before (tested).

## Today's acceptance cases (stored candles and logged broker ticks, 12:25–15:00 UTC)

Only the shared structure and the assessment were stepped. No strategy, order or P&L was involved, so this is not a replay.

| Moment | Immediate (5-minute) | Hourly | 4-hour | Buy / Sell verdict | Under `pma` |
|---|---|---|---|---|---|
| 12:30:06 RT sell | unknown | developing reversal up | down, correction active | unresolved / unresolved | P3 admits (unresolved), as today |
| 13:15:13 SG sell | unknown | ranging | down, correction active | unresolved / unresolved | P3 admits, as today |
| 14:10:05 RT sell | unknown | ranging | same | unresolved / unresolved | P3 admits |
| **14:20:11 SG buy** | unknown (mixed by 14:25) | ranging | same | unresolved | **refused** (opposite open sells; PMA unresolved), as the owner required |
| 14:24:54 LR sell | mixed | ranging | same | unresolved | not checked by P3 (LR validation off) |
| 14:50 close | **up, established, protected 12782.5** | ranging | same | **supported / contradicted** | |
| **14:55:48 EMA pullback buy** | up, confirmed | emerging trend up | down (relation: against) | **supported** / contradicted | **admitted** despite the open sells |

At 14:55 the movement is labelled "up, with the hourly, against the 4-hour", and the 4-hour category is "temporary correction". The movement is not called a reversal.

**Cost:** 8,776 ticks; tick plus assessment took 0.044 ms each on average.

## Finding for the owner: no 5-minute warm-up after a restart

`Live.prime()` rebuilds only the hourly layer. The shared 5-minute structure starts empty at every restart. That was already the case in production and is not new in this build. After today's 12:27 restart the 5-minute reading stayed *unknown* until 14:25 and first confirmed at 14:50.

During that window:

- P6 behaves exactly like today's `all`;
- P3 admits as unresolved;
- so nothing is looser than now.

But the assessment is blind for that period. Warming the 5-minute frame from stored candles at start-up would be new functionality. **Decision needed: build it or leave it as is.**

## Tests

- **New:** `tests/technical/test_pma_direction_20261221.py` (48) and `tests/functional/test_pma_structure_ticks_20261221.py` (3). The latter checks that ticks given one by one trace identically to the same ticks given at the close.
- **Changed guards:** the architecture guards now name a second read path, `P6_DECISION_USE`. The guard requires it to sit under its own switch check, and safety/ must not import the recorder or pma.
- **Scoped pre-commit:** 1,542 passed. Before the commit, all other touched test files passed too, including the shared-structure (12) and HTF (10) files.
- **Fixed during the build:** with the switch off, the recorder was passing a new argument to the structure's close. The code was fixed, not the test.

## Proposed deployment switch lines (for approval; nothing applied)

```
PMA_DIRECTIONAL_ASSESSMENT=on
PMA_DIRECTIONAL_VALIDATION=on
OPPOSITE_POSITION_RULE=pma        # currently: all
```

`PMA_VALIDATION_SLOW_GRIND=on` and `PMA_VALIDATION_RANGE_TRADE=on` stay as deployed. `PMA_VALIDATION_BREAKOUT` and `PMA_VALIDATION_LEVEL_REVERSAL` stay off. Before deployment the branch goes into a release candidate and the full suite runs once there.
