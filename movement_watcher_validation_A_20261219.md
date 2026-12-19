# Price-watcher references: independent validation A (26–30 Oct 2026, bars)

Pre-registered in `movement_watcher_validation_preregistration_20261219.md` (0ab857d) before the run. The code is
unchanged from that file (`earlier_watch.py` sha256 8b7f9292…, checked at launch). Every candidate is reported. No
number has been chosen; the owner chooses. Research only: nothing reaches the live bot.

## Result

**5-minute frame:** three references hold up under the pre-registered test (§2 tables):
- latest swing point with K = 1;
- latest swing point with K = 2;
- Williams W1.

All three catch more turns than today's watcher with fewer false signals:

| reference | turns caught (of 244) | false signals | share after a real turn |
|---|---|---|---|
| today's watcher | 49 | 4 of 56 | 92.9% |
| latest swing, K = 1 | 69 | 3 of 105 | 97.1% |
| latest swing, K = 2 | 53 | 2 of 65 | 96.9% |
| Williams W1 | 59 | 2 of 76 | 97.4% |

They are **not earlier**:
- at the 5-minute close, the median delay is 20 minutes for all of them and for today's watcher;
- in pips, 9.7–10.2 against 10.2.

On 14–18 Dec the 5-minute-close variants were also only 5 minutes earlier than today's (20 against 25 min). Most of
the earlier reaction there came from tick timing (held 60 s). Bars cannot show tick timing, so the "earlier" part is
still unproven. It will be judged on the pre-registered tick period B (the first five trading days from 20 Dec 22:00).

**What failed:**
- **Pull-back shares (any F):** a fifth to a quarter of the 5-minute signals of F = 0.236 to 0.618 were false (20–24%),
  against 7% for today's watcher. Only F = 0.236 was earlier (10 min). This repeats the in-sample trade-off; it is not
  a free gain.
- **Williams W2 and latest swing K = 3:** no better than today's watcher.

**1-hour and 4-hour frames: too few turns to settle anything.**
- 1 hour (18 turns):
  - latest swing K = 2 and K = 3 hold up formally;
  - K = 2 catches 5 turns against 3, at the same 215 min;
  - K = 3 catches 4, about 20 min sooner.
- 4 hours (2 turns): the test is met trivially.
- The lower-frame flip on the 1-hour frame is earlier (85 min against 215) but about half of its signals were false.

**Not a trend call.** Every signal is scored only against turns of its own frame. A 5-minute signal says the 5-minute
leg has turned, not that the 1-hour or 4-hour leg has.

## What this means for the watcher

- On fresh data, the latest swing point (K = 1 or 2, or Williams W1, which needs no number) is a cleaner and more
  complete 5-minute reference than the last confirmed swing.
- It is not yet shown to be earlier. Whether tick timing makes it earlier, and by how much for each hold time, is
  question B.
- Nothing is selected. If the owner wants a reference with no number to choose, Williams W1 is the one that held up.

## 1. Run

- Period: 26 Oct 00:00 – 30 Oct 22:00 UTC, 1,404 five-minute bars, no ticks (none exist).
- Reference turns: 5-minute 244, 1-hour 18, 4-hour 2.
- Warm-up: the stored history before 26 Oct, starting from the 5-minute store's first day (25 Oct).
- Hold-time variants are not judged on bars (pre-registered), so they are not listed.

## 2. Tables

### 5m (244 reference turns)

| reference (5-minute close) | signals | false | share after a real turn | turns caught | median delay min / pips | holds up? |
|---|---|---|---|---|---|---|
| last confirmed swing (today) | 56 | 4 | 92.9% | 49 | 20 / 10.2 |  |
| latest swing, K=1 | 105 | 3 | 97.1% | 69 | 20 / 9.7 | **yes** |
| latest swing, K=2 | 65 | 2 | 96.9% | 53 | 20 / 10.2 | **yes** |
| latest swing, K=3 | 53 | 2 | 96.2% | 45 | 25 / 10.2 | no |
| pull-back F=0.236 | 103 | 25 | 75.7% | 74 | 10.0 / 7.2 | no |
| pull-back F=0.382 | 88 | 18 | 79.5% | 60 | 20.0 / 9.9 | no |
| pull-back F=0.5 | 54 | 11 | 79.6% | 40 | 22.5 / 10.5 | no |
| pull-back F=0.618 | 49 | 10 | 79.6% | 35 | 25 / 11.9 | no |
| pull-back F=0.786 | 22 | 2 | 90.9% | 18 | 22.5 / 12.1 | no |
| Williams W1 | 76 | 2 | 97.4% | 59 | 20 / 10.1 | **yes** |
| Williams W2 | 22 | 2 | 90.9% | 19 | 25 / 13.0 | no |

### 1h (18 reference turns)

| reference (5-minute close) | signals | false | share after a real turn | turns caught | median delay min / pips | holds up? |
|---|---|---|---|---|---|---|
| last confirmed swing (today) | 3 | 0 | 100.0% | 3 | 215 / 33.6 |  |
| latest swing, K=1 | 10 | 1 | 90.0% | 5 | 215 / 31.2 | no |
| latest swing, K=2 | 8 | 0 | 100.0% | 5 | 215 / 31.2 | **yes** |
| latest swing, K=3 | 7 | 0 | 100.0% | 4 | 192.5 / 32.4 | **yes** |
| pull-back F=0.236 | 24 | 9 | 62.5% | 7 | 140 / 23.7 | no |
| pull-back F=0.382 | 15 | 7 | 53.3% | 4 | 277.5 / 30.7 | no |
| pull-back F=0.5 | 2 | 0 | 100.0% | 1 | 425 / 31.1 | no |
| pull-back F=0.618 | 3 | 2 | 33.3% | 0 | – | no |
| pull-back F=0.786 | 0 | 0 | –% | 0 | – | no |
| Williams W1 | 9 | 2 | 77.8% | 3 | 170 / 31.2 | no |
| Williams W2 | 0 | 0 | –% | 0 | – | no |
| lower frame turns (no number) | 21 | 11 | 47.6% | 8 | 85.0 / 15.0 | no |

### 4h (2 reference turns)

| reference (5-minute close) | signals | false | share after a real turn | turns caught | median delay min / pips | holds up? |
|---|---|---|---|---|---|---|
| last confirmed swing (today) | 2 | 0 | 100.0% | 1 | 295 / 44.0 |  |
| latest swing, K=1 | 2 | 0 | 100.0% | 1 | 295 / 44.0 | **yes** |
| latest swing, K=2 | 2 | 0 | 100.0% | 1 | 295 / 44.0 | **yes** |
| latest swing, K=3 | 4 | 0 | 100.0% | 2 | 152.5 / 32.3 | **yes** |
| pull-back F=0.236 | 8 | 3 | 62.5% | 1 | 95 / 29.3 | no |
| pull-back F=0.382 | 2 | 1 | 50.0% | 1 | 315 / 52.7 | no |
| pull-back F=0.5 | 7 | 5 | 28.6% | 1 | 325 / 61.7 | no |
| pull-back F=0.618 | 2 | 0 | 100.0% | 1 | 345 / 76.1 | no |
| pull-back F=0.786 | 0 | 0 | –% | 0 | – | no |
| Williams W1 | 3 | 1 | 66.7% | 1 | 190 / 39.0 | no |
| Williams W2 | 0 | 0 | –% | 0 | – | no |
| lower frame turns (no number) | 1 | 1 | 0.0% | 0 | – | no |

Output: `research/movement_recovery/out/earlier/oct26_30_bars/summary.json` (branch research/movement-recovery-20261218).
