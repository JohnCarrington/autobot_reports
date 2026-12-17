# The 16:25 "PROBLEM" alert on the STP buy (17 Dec 2026): findings

**Owner, 17 Dec:** "Alongside the approved EMA Pullback integration and false-alert investigation…". This is read-only. No code or settings were changed.

## What happened
- **Trade:** STP structural BUY `AB261217150101-35049f02`, from recommendation 1500-186.
  - Opened 15:01:01 at 12727.8. The quote checked before sending was 12728.1 ask, so the fill was 0.3 better.
  - Half closed at 12741.1 at 15:50.
  - The rest was closed by **the broker's own take-profit order** at 16:25:02.
- **The broker's record:** channel SYSTEM, level 12775.4, which equals the position's limit level of 12775.4 (orders journal: `opened` limit_level 12775.4, and again at `rest protection`).
- **What the bot recorded:** "gone at IG", from its after-candle check at 16:25:04. It sent the Telegram alert "AutoBot PROBLEM … the bot did not close it".
- **What it should have recorded:** "closed at IG" by its take-profit, with no alert. **The result is unaffected.** The level, time and pips (+47.6 on the rest, +30.45 overall, +£304.50) are the broker's own.

## Why
1. **The broker's limit and the bot's take-profit differ by 0.3 pips.**
   - The take-profit is sent as a **distance**, measured from the checked quote: 12775.7 − 12728.1 = 47.6 pips (`orders/sender.py:963-972`, `_stp_take_profit`).
   - The broker applies that distance from the **fill**: 12727.8 + 47.6 = **12775.4**.
   - The bot's own record keeps the plan level, **12775.7** (trades.jsonl `take_profit_price` 12775.7, `take_profit_pips` 47.9 from the open).
   - The difference equals the fill improvement, 12728.1 − 12727.8 = 0.3.
2. **The broker filled before the bot's prices reached the bot's own level.**
   - Logged ticks: the bid first reached 12775.4 at 16:25:02.610, when the broker filled.
   - It first reached 12775.7 at 16:25:05.550, three seconds later.
   - The trade manager therefore had no "expected at the broker" mark on the trade (`trading/engine.py:915-926`, `_sync_ig`).
3. **The after-candle check ran 2 seconds after the fill.**
   - `sender.reconcile("after the candle")` (`trading/engine.py:362`) found the position missing and called `_gone` (`orders/sender.py:462-492`).
   - `_gone` names only two cases: the owner's close (`closed_by_owner`, `orders/sender.py:185`, for a close **not** at the stop or limit), or "gone at IG" with a PROBLEM alert.
   - Here the broker's level **was** the limit, so it was not the owner's close. No branch records it as the broker's own take-profit or stop, so it fell through to PROBLEM.

## Scope
- **Can recur:** any trade whose fill differs from the checked quote, so that its broker stop or limit is offset from the bot's level, and whose stop or limit fills before the bot's own price reaches its level and before the next per-second check notices. It applies to the stop as well as the take-profit.
- **Other trades today:** the 14:25, 15:50, 16:08 and 17:24 stops were all recognised normally ("stopped by IG").
- The cause was present before this deployment. The 411f1b7 projection changes do not touch it (R1–R6 are not involved in this trade's take-profit).

## Possible corrections (not built; for your decision)
- **(a)** In `_gone`, record a close at the broker's own limit or stop level as "closed at IG" by take-profit or stop, with no PROBLEM alert. Keep the alert for anything else. This is a recording and alert change only.
- **(b)** Also send the STP take-profit as a broker **level**, not a distance, so the broker's limit equals the plan's destination. This changes what is sent to the broker.
- **(c)** Leave as is. The alert is wrong, but the recorded result is correct.
