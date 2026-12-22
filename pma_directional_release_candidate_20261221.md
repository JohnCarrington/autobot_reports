# PMA directional assessment: final release candidate for deployment approval

21 December 2026. Release candidate **`rc/pma-directional-20261221`** at **7992647** (pushed 22 December 03:51 UTC), built on production 120e3cd. **Not deployed.**

Full regression suite: **4,650 passed, 6 skipped, 1 failed (test-side, corrected and rerun: passed)**; committed with `--no-verify` as a one-off exception approved by the owner (section 4).

It contains:

- the P1–P6 build: 0693300 (report `pma_directional_build_20261221.md`);
- the owner's three further instructions of 21 December:
  1. initialise the shared 5-minute structure from completed historical candles at startup;
  2. make PMA interpret movements *within* the H4/H1 structure;
  3. repeat today's acceptance checks.

No strategy, indicator, restriction or stake changed. No historical replay was run.

## 1. 5-minute warm-up at startup

- **The period has no number of its own.**
  - It starts at the anchor the hourly layer of Market Context already rebuilds from: the open of the previous trading week (`ContextEngine.anchor_for`).
  - From there it steps every completed stored 5-minute candle up to the clock.
  - The result is the structure a run that never stopped would hold.
- **Today's restart, 12:25:**
  - before: the 5-minute frame was empty, and stayed "unknown" until 14:25;
  - now: it holds the down leg established at 12:10, protected 12788.5, with a breach held.
- **Cost: about 2–2½ minutes** (130–160 s measured, at low priority).
  - About 80% of the time is the existing hourly layer being recalculated at each past candle. That production code is unchanged.
  - So startup is **not delayed**: the warm-up runs on its own thread.
  - Until it finishes, the startup structure serves, with readings as before the warm-up existed.
  - The warmed structure is then caught up to the current candle and takes over at a finished candle.
- **Visibility and failure:**
  - `pma.json` shows `structure_warm_up`: warming, ready, or failed.
  - If the warm-up fails, the startup structure continues and a warning is logged.
  - In a replay it is built before the first candle.
- **Only built while `PMA_DIRECTIONAL_ASSESSMENT` is on.**

## 2. Movements interpreted within the H4/H1 structure

The 5-minute structure says **whether** a movement is confirmed. Market Intelligence's hourly and 4-hour structure say **what** it is. These rules come from the approved proposal's category table, use existing published facts only, and introduce no new number.

| Hourly context | Confirmed 5-minute leg is | Notes |
|---|---|---|
| Ranging (box) | **Range rotation** toward the opposite edge (the edge is its destination); after a rejection at an edge (RB-1), the rotation away from it | |
| Ranging, but price **beyond** the box | **Breakout not yet confirmed**: developing, verdict unresolved | The hourly classifier's breakout rule decides it; there is no 5-minute break rule |
| Established trend / temporary correction | With the hourly dominant direction: **continuation**, or **resumption** after a correction. Against it: **temporary correction** | Never a reversal |
| Developing reversal | In its direction: the **structural break** developing, not yet a reversal | |
| Emerging trend | With it: **development of a new trend**. Against it: a correction of it | |
| 4-hour | The relation is stated, e.g. "within a 4-hour temporary correction of the down trend" | Never decides |

- The verdict reads this interpreted movement, and two opposed movements can never both be supported.
- Arrival at a journey destination is shown as arrival, never as support.
- The context never confirms a movement the 5-minute structure does not.

## 3. Today's acceptance checks, warmed structure (12:25–15:00 UTC)

Only the shared structure and the assessment were stepped, over stored candles and the logged broker ticks. No strategies, orders or P&L were involved.

| Time | Price | 5-minute | Hourly / regime | Interpreted movement | Buy / Sell |
|---|---|---|---|---|---|
| 12:30:06 RT sell | 12792.9 | down leg, protected 12788.5 breached (held) | developing reversal up | structural break **developing** | unresolved / unresolved |
| 12:55–13:50 | 12779–12788 | down leg not confirmed (structure unknown) | **ranging 12756.5–12793.1**; top tested 13:00, **rejected 13:05** | **range rotation**, unconfirmed | unresolved / unresolved |
| 13:15:13 SG sell | 12783.4 | same | ranging, after the top rejection | range rotation, unconfirmed | unresolved / unresolved |
| **14:02 failed breakout** | **12795.5** (above the top) | protected 12788.5 breached again | ranging; top test 2 | breach **developing**; *not* read as an up movement | unresolved / unresolved |
| 14:10:05 RT sell | 12790.0 | same | same | developing | unresolved / unresolved |
| **14:20:11 SG buy** | 12795.3 | same | same | developing | **unresolved: refused under `pma`** (opposite open sells) |
| 14:24:54 LR sell | 12786.8 | same | same | developing | unresolved / unresolved |
| 14:25–14:35 | 12786–12788 | **mixed** | **top rejected (test 2, 14:25)**: the failed breakout | range rotation, unconfirmed | unresolved / unresolved |
| 14:50 close | 12796+ | **up leg established**, protected 12782.5 | still ranging | price beyond the range top while the hourly still ranges: **breakout not yet confirmed** | unresolved / unresolved |
| 14:55 close | 12795.6 | up leg intact | **emerging trend up** | **development of a new trend**, with the hourly, within a 4-hour temporary correction of the down trend | supported / contradicted |
| **14:55:48 EMA buy** | 12798.9 | same | same | same | **supported: admitted under `pma`** despite the open sells |

**What this shows.**

- **The range rotation (12:55–14:45)** is read as rotation inside the hourly box. Because the 5-minute structure never confirmed a leg in that period, no sell and no buy was supported.
  - The 12:30, 13:15 and 14:10 sells read **unresolved**. Under P3, Slow Grind and Range Trade still admit them, as today ("unresolved ordinary opportunities continue to admit").
  - Level Reversal has no PMA validation, by decision 4.
- **The failed breakout (14:00–14:25)** went above the range top (12795–12797) and was rejected at 14:25. It is read as a developing breach, never as a confirmed up movement. Nothing was supported by it, and the opposite-position rule kept refusing buys against the open sells.
- **The real breakout** reads as unconfirmed at the 14:50 close and is confirmed at 14:55 when the hourly layer reads the emerging trend. It is labelled a new hourly trend within a 4-hour correction, **not a reversal** of the 4-hour down trend.
- In the whole period, the **only supported direction was the buy, from 14:55**. Two opposite movements were never both supported.
- **Cost:** tick plus assessment, about 0.05 ms per price (8,776 prices).

## 4. Tests

- **New and updated:**
  - `tests/technical/test_pma_direction_20261221.py` (56), covering:
    - rotation, the unconfirmed breakout, and rotation after a rejection;
    - a correction is never a reversal;
    - resumption, and the developing reversal;
    - the 4-hour relation never decides;
    - rule 12 `pma`, P3, P4, P5;
    - the module calculates no structure of its own.
  - `tests/functional/test_pma_structure_ticks_20261221.py` (7), covering:
    - one-by-one ticks give the identical trace to the same ticks at the close;
    - the warm-up starts at the anchor and uses completed candles only;
    - the hand-over and catch-up;
    - a failure keeps the startup structure;
    - a replay warms synchronously.
- **Scoped suite** on the 0693300 build: 1,542 passed.
- **Full suite on this candidate** (hook, serial, 21 Dec 19:27–23:15 UTC): 4,650 passed, 6 skipped, 1 failed.
  - The failure: `test_regime_admission.py::test_only_the_admission_path_reads_the_regime_and_the_context`, an import
    allowlist. It did not list `analyser.context.ContextEngine` in `market_structure/htf.py`, which the approved warm-up
    uses only for `anchor_for` (htf.py:976). Nothing that admits or refuses a trade reads it.
  - Correction: the allowlist names that import. The test file reran 38 passed.
  - Product code identical to the first run: the staged diff, excluding that test file, is byte-identical
    (sha256 613287e4…) to the staged patch captured during the first run.
  - A second full run after the correction was interrupted at 01:03 UTC 22 Dec when the session ended: 43 of 171
    files (about 14%) done, no failures.
  - Committed with `git commit --no-verify` as a **one-off exception** approved by the owner on 22 December
    ("Approve option 1"). The pre-commit hook is unchanged and still forces the full suite on release candidates.

## 5. Deployment switch lines (for approval; nothing applied)

```
PMA_DIRECTIONAL_ASSESSMENT=on
PMA_DIRECTIONAL_VALIDATION=on
OPPOSITE_POSITION_RULE=pma        # currently: all
```

- Unchanged:
  - `PMA_VALIDATION_SLOW_GRIND=on` and `PMA_VALIDATION_RANGE_TRADE=on`;
  - `PMA_VALIDATION_BREAKOUT=off` and `PMA_VALIDATION_LEVEL_REVERSAL=off`;
  - every other switch.
- Steps on approval:
  1. back up `.env`;
  2. tag the undo point at 120e3cd (`pre-deploy-pma-directional-20261222`);
  3. check out the candidate detached in /opt/autobot;
  4. change the three lines;
  5. you restart autobot-prices and the dashboard;
  6. health checks, including the warm-up reaching "ready" in `pma.json` about 2–3 minutes after the restart.
