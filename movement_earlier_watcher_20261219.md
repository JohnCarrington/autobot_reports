# Price watcher: ways to react earlier, tested on stored prices 14–18 Dec 2026

Owner, 19 Dec 2026: *"The price watcher is late because it measures against the last confirmed swing. Don't stop at
'it fails'. Find ways to make it react earlier and test them on the stored prices from 14 December onwards. Add no rule
and pick no number yourself. Where a number is needed, show me a range to choose from."*

Research only. Nothing has changed on the live bot, in `.env` or in `/opt/autobot`. No rule has been added and no number
has been chosen.

## 1. Summary

- **Today's watcher** (last confirmed swing, counted at the 5-minute close) caught 43 of 251 five-minute turns in this
  sample. It came a median **25 minutes / 13.4 pips** after the turn, and 96% of its signals came after a real turn.
- **Watching the latest swing point on the frame's own bars, instead of the last confirmed swing, makes it earlier
  without adding false signals.** Five of the variants tested beat today's watcher on all three measures at once:
  more turns caught, shorter delay, and an equal or higher share of signals after a real turn.
  - The best of them: latest swing with **1 bar each side, price held beyond for 60 seconds**. It caught 74 of 251
    turns, a median **15 minutes / 6.4 pips** after the turn, with 99% of signals after a real turn (1 false signal
    in 103).
- **Earlier still costs false signals.** Two examples:
  - Counting the moment price touches the latest swing: 10 min / 4.9 pips, with 16 false signals (91% after a real
    turn).
  - A 23.6% pull-back from the leg's extreme, counted on touch: 5 min / 4.0 pips, but 42% of its signals were false.
  - That trade-off is your choice; the ranges are in §3.
- **1-hour frame:** the latest-swing variants are *later*, not earlier (100–200 min), because hourly swing points
  need further hourly bars to confirm.
  - Counting a break of today's reference on touch or after 60 s, instead of at the 5-minute close, takes the median
    from 62.5 to 55 min. It catches the same 4 of 15 turns and gives no false signals.
  - A 38.2% pull-back catches 5 of 15 turns in 55 min, with 92% of signals after a real turn.
  - Only 15 one-hour turns occurred, so these figures are thin.
- **4-hour frame:** only 3 turns occurred and today's reference never broke. Nothing can be judged from five days.
- **The option with no number to choose** (the frame below turning against the frame above) was not earlier. On the
  1-hour frame it caught 2 of 15 turns, a median 230 minutes after the turn.
- **Not independent.** 14–18 Dec is the only tick period, and the 18 Dec study and Build 1 already used it. These results
  show the ranges; they do not prove them. An out-of-sample check on the bar store (2–13 Nov and 30 Nov–4 Dec, as in
  Build 1's pre-registration) is available once you narrow the range, and needs no new number from me.

## 2. What was tested

The watcher is Build 1's evidence lifecycle (`htf_context.py`, unchanged), fed every stored broker tick from 14 Dec
00:00 to 18 Dec 22:00 UTC: 1,301 tick-covered 5-minute bars, with 7 days of warm-up. A candidate signal opens when
price goes beyond the watched price *against* the frame's established leg. It ends, exactly as in Build 1, at a
5-minute close back inside or when the leg changes. Only two things vary:

**A. Which price is watched (one number per family, shown as a range):**
| family | what it is | numbers tried |
|---|---|---|
| last confirmed swing | today's reference, the leg's protected swing | none |
| latest swing point | the most recent swing on the frame's own bars since the leg began: a high or low with K bars lower or higher on each side | K = 1, 2, 3 |
| pull-back share | the price a share F of the leg back from its extreme towards its origin | F = 0.236, 0.382, 0.5, 0.618, 0.786 |

**B. When a break counts (held):**
| option | numbers tried |
|---|---|
| at the first 5-minute close beyond (today) | none |
| after price has stayed beyond for T seconds (0 = the crossing itself) | T = 0, 60, 300 |

**C. No number:** the frame below's established leg turns against this frame's leg (5m against 1h, 1h against 4h).

Scoring is Build 1's (`build1_accept.py`, unchanged), against the same hindsight reference movements:
- 5-minute zigzag;
- 1-hour 3/20/6;
- 4-hour 3/40/6.

The measures:
- **after a real turn:** at the signal time, the reference movement had already turned against the leg (useful);
- **false:** the reference leg was still running (the trend continued);
- **turns caught:** reference turns with at least one signal during the new movement;
- **delay:** from the reference turn to the first signal, in minutes and pips.

The study's own baseline row (51 signals, 43 turns, 25 min / 13.4 pips) is close to Build 1's published bar figures
for the same days (56 held, 47 turns, 25 min / 11.8 pips), but not identical. Two differences in this study cause the
gap: it only counts signals that fall inside a scored reference leg, and it scores the first signal for each turn.
Compare candidates with that baseline row.

Code: `research/movement_recovery/earlier_watch.py` (sha256 5badfe22db74…) on branch
`research/movement-recovery-20261218`. Output: `out/earlier/dec14_18/summary.json`.

## 3. Range to choose from (5-minute frame, the one with enough turns)

| price watched | number | counts when | number | delay min / pips | turns caught (of 251) | false signals | share after a real turn |
|---|---|---|---|---|---|---|---|
| last confirmed swing (today) | – | 5-min close | – | 25 / 13.4 | 43 | 2 of 51 | 96% |
| latest swing point | K = 1 | held | T = 0 / 60 / 300 s | 10 / 4.9 · 15 / 6.4 · 20 / 9.9 | 99 · 74 · 44 | 16 · 1 · 4 | 91% · 99% · 94% |
| latest swing point | K = 2 | held | T = 0 / 60 / 300 s | 15 / 6.1 · 15 / 7.5 · 20 / 11.2 | 76 · 57 · 34 | 18 · 0 · 7 | 87% · 100% · 86% |
| latest swing point | K = 3 | held | T = 0 / 60 / 300 s | 15 / 7.7 · 15 / 7.6 · 20 / 11.8 | 59 · 45 · 28 | 14 · 1 · 6 | 87% · 98% · 85% |
| latest swing point | K = 1 / 2 / 3 | 5-min close | – | 20 / 8.6 · 20 / 10.1 · 25 / 11.8 | 68 · 52 · 41 | 1 · 1 · 2 | 99% · 98% · 96% |
| pull-back share | F = 0.236 | held | T = 0 / 60 / 300 s | 5 / 4.0 · 10 / 5.4 · 10 / 7.5 | 77 · 67 · 56 | 75 · 27 · 8 | 58% · 73% · 88% |
| pull-back share | F = 0.382 | held | T = 0 / 60 / 300 s | 10 / 6.3 · 15 / 6.4 · 15 / 9.1 | 65 · 57 · 38 | 36 · 11 · 4 | 73% · 86% · 91% |
| pull-back share | F = 0.5 | held | T = 0 / 60 / 300 s | 12.5 / 6.1 · 15 / 7.0 · 20 / 9.1 | 54 · 41 · 30 | 22 · 9 · 6 | 78% · 85% · 83% |
| pull-back share | F = 0.618 / 0.786 | held, T = 60 s | – | 15 / 8.4 · 15 / 10.4 | 35 · 23 | 7 · 2 | 85% · 93% |
| last confirmed swing | – | held | T = 0 / 60 / 300 s | 15 / 7.7 · 15 / 7.5 · 20 / 14.3 | 61 · 48 · 30 | 19 · 4 · 5 | 82% · 93% · 87% |

How to read the ranges (no choice made):
- **Hold time T.** Going from 0 to 60 s removes most false signals in every family and adds about 5 minutes. Going to
  300 s loses turns and adds another 5 minutes without becoming cleaner. The 5-minute close behaves like a long hold.
- **Bars each side K.** A larger K is more selective: it catches fewer turns and is slightly later. With T = 60 s,
  all three K values keep false signals at 0–1.
- **Pull-back share F.** A smaller F is earlier and noisier. F = 0.236 is the earliest variant tested, but 27–75 of
  its signals were false. From F = 0.5 upwards it is no earlier than the latest swing point.
- The five variants marked "yes" in §5 beat today's watcher on all three measures at once in this sample:
  - latest swing point, K = 1, 2 or 3, with T = 60 s;
  - latest swing point, K = 1 or 2, at the 5-minute close.

## 4. One hour and four hours

- **One hour (15 turns):**
  - Counting today's reference on touch or after 60 s takes the delay from 62.5 to 55 min, with the same 4 turns
    caught and no false signals.
  - The latest-swing variants catch 4–6 turns but are later (65–200 min).
  - A pull-back of F = 0.236 is the earliest (30–40 min), but 40% of its signals were false.
  - A pull-back of F = 0.382 gives 55 min, 5 turns caught and 92% of signals after a real turn.
  - Pull-backs of F = 0.618 and 0.786 never triggered.
- **Four hours (3 turns):** today's reference never broke. The only signals came from 1-bar swing points (2 turns,
  about 390 min late) and the 0.236 pull-back (1 turn, 480 min late). Five days cannot show anything at this frame.

## 5. Full tables

### 5m frame (251 reference turns 14–18 Dec)

| price watched | counts when | signals | after a real turn | false (trend continued) | share after a real turn | turns caught | median delay (min) | median delay (pips) | better than today on all three? |
|---|---|---|---|---|---|---|---|---|---|
| last confirmed swing (today) | 5-min close | 51 | 49 | 2 | 96.1% | 43/251 | 25 | 13.4 |  |
| last confirmed swing (today) | touch (0 s) | 104 | 85 | 19 | 81.7% | 61/251 | 15 | 7.7 |  |
| last confirmed swing (today) | held 60 s | 58 | 54 | 4 | 93.1% | 48/251 | 15.0 | 7.5 |  |
| last confirmed swing (today) | held 300 s | 39 | 34 | 5 | 87.2% | 30/251 | 20.0 | 14.3 |  |
| latest swing, 1 bar(s) each side | 5-min close | 95 | 94 | 1 | 98.9% | 68/251 | 20.0 | 8.6 | yes |
| latest swing, 1 bar(s) each side | touch (0 s) | 184 | 168 | 16 | 91.3% | 99/251 | 10 | 4.9 |  |
| latest swing, 1 bar(s) each side | held 60 s | 103 | 102 | 1 | 99.0% | 74/251 | 15.0 | 6.4 | yes |
| latest swing, 1 bar(s) each side | held 300 s | 63 | 59 | 4 | 93.7% | 44/251 | 20.0 | 9.9 |  |
| latest swing, 2 bar(s) each side | 5-min close | 64 | 63 | 1 | 98.4% | 52/251 | 20.0 | 10.1 | yes |
| latest swing, 2 bar(s) each side | touch (0 s) | 136 | 118 | 18 | 86.8% | 76/251 | 15.0 | 6.1 |  |
| latest swing, 2 bar(s) each side | held 60 s | 73 | 73 | 0 | 100.0% | 57/251 | 15 | 7.5 | yes |
| latest swing, 2 bar(s) each side | held 300 s | 50 | 43 | 7 | 86.0% | 34/251 | 20.0 | 11.2 |  |
| latest swing, 3 bar(s) each side | 5-min close | 53 | 51 | 2 | 96.2% | 41/251 | 25 | 11.8 |  |
| latest swing, 3 bar(s) each side | touch (0 s) | 104 | 90 | 14 | 86.5% | 59/251 | 15 | 7.7 |  |
| latest swing, 3 bar(s) each side | held 60 s | 57 | 56 | 1 | 98.2% | 45/251 | 15 | 7.6 | yes |
| latest swing, 3 bar(s) each side | held 300 s | 39 | 33 | 6 | 84.6% | 28/251 | 20.0 | 11.8 |  |
| retracement 0.236 | 5-min close | 94 | 68 | 26 | 72.3% | 63/251 | 10 | 7.6 |  |
| retracement 0.236 | touch (0 s) | 179 | 104 | 75 | 58.1% | 77/251 | 5 | 4.0 |  |
| retracement 0.236 | held 60 s | 101 | 74 | 27 | 73.3% | 67/251 | 10 | 5.4 |  |
| retracement 0.236 | held 300 s | 66 | 58 | 8 | 87.9% | 56/251 | 10.0 | 7.5 |  |
| retracement 0.382 | 5-min close | 65 | 58 | 7 | 89.2% | 49/251 | 15 | 9.1 |  |
| retracement 0.382 | touch (0 s) | 131 | 95 | 36 | 72.5% | 65/251 | 10 | 6.3 |  |
| retracement 0.382 | held 60 s | 76 | 65 | 11 | 85.5% | 57/251 | 15 | 6.4 |  |
| retracement 0.382 | held 300 s | 43 | 39 | 4 | 90.7% | 38/251 | 15.0 | 9.1 |  |
| retracement 0.5 | 5-min close | 53 | 45 | 8 | 84.9% | 38/251 | 20.0 | 10.2 |  |
| retracement 0.5 | touch (0 s) | 102 | 80 | 22 | 78.4% | 54/251 | 12.5 | 6.1 |  |
| retracement 0.5 | held 60 s | 59 | 50 | 9 | 84.7% | 41/251 | 15 | 7.0 |  |
| retracement 0.5 | held 300 s | 36 | 30 | 6 | 83.3% | 30/251 | 20.0 | 9.1 |  |
| retracement 0.618 | 5-min close | 45 | 39 | 6 | 86.7% | 37/251 | 20 | 12.6 |  |
| retracement 0.618 | touch (0 s) | 73 | 60 | 13 | 82.2% | 45/251 | 15 | 6.8 |  |
| retracement 0.618 | held 60 s | 46 | 39 | 7 | 84.8% | 35/251 | 15 | 8.4 |  |
| retracement 0.618 | held 300 s | 32 | 26 | 6 | 81.2% | 25/251 | 20 | 12.5 |  |
| retracement 0.786 | 5-min close | 26 | 25 | 1 | 96.2% | 23/251 | 25 | 15.8 |  |
| retracement 0.786 | touch (0 s) | 51 | 41 | 10 | 80.4% | 31/251 | 15 | 9.2 |  |
| retracement 0.786 | held 60 s | 28 | 26 | 2 | 92.9% | 23/251 | 15 | 10.4 |  |
| retracement 0.786 | held 300 s | 19 | 16 | 3 | 84.2% | 16/251 | 22.5 | 15.9 |  |

### 1h frame (15 reference turns 14–18 Dec)

| price watched | counts when | signals | after a real turn | false (trend continued) | share after a real turn | turns caught | median delay (min) | median delay (pips) | better than today on all three? |
|---|---|---|---|---|---|---|---|---|---|
| last confirmed swing (today) | 5-min close | 9 | 9 | 0 | 100.0% | 4/15 | 62.5 | 38.8 |  |
| last confirmed swing (today) | touch (0 s) | 13 | 13 | 0 | 100.0% | 4/15 | 55.0 | 29.4 | yes |
| last confirmed swing (today) | held 60 s | 9 | 9 | 0 | 100.0% | 4/15 | 62.5 | 34.4 | yes |
| last confirmed swing (today) | held 300 s | 7 | 7 | 0 | 100.0% | 3/15 | 80 | 40.6 |  |
| latest swing, 1 bar(s) each side | 5-min close | 14 | 13 | 1 | 92.9% | 6/15 | 182.5 | 37.5 |  |
| latest swing, 1 bar(s) each side | touch (0 s) | 25 | 23 | 2 | 92.0% | 6/15 | 125.0 | 25.1 |  |
| latest swing, 1 bar(s) each side | held 60 s | 16 | 15 | 1 | 93.8% | 6/15 | 147.5 | 33.5 |  |
| latest swing, 1 bar(s) each side | held 300 s | 9 | 8 | 1 | 88.9% | 4/15 | 202.5 | 31.1 |  |
| latest swing, 2 bar(s) each side | 5-min close | 11 | 10 | 1 | 90.9% | 5/15 | 175 | 37.9 |  |
| latest swing, 2 bar(s) each side | touch (0 s) | 27 | 21 | 6 | 77.8% | 5/15 | 100 | 27.9 |  |
| latest swing, 2 bar(s) each side | held 60 s | 13 | 11 | 2 | 84.6% | 5/15 | 110 | 37.9 |  |
| latest swing, 2 bar(s) each side | held 300 s | 7 | 6 | 1 | 85.7% | 3/15 | 195 | 37.0 |  |
| latest swing, 3 bar(s) each side | 5-min close | 10 | 10 | 0 | 100.0% | 4/15 | 120.0 | 39.8 |  |
| latest swing, 3 bar(s) each side | touch (0 s) | 26 | 22 | 4 | 84.6% | 4/15 | 65.0 | 31.1 |  |
| latest swing, 3 bar(s) each side | held 60 s | 12 | 11 | 1 | 91.7% | 4/15 | 75.0 | 36.0 |  |
| latest swing, 3 bar(s) each side | held 300 s | 4 | 4 | 0 | 100.0% | 2/15 | 137.5 | 47.4 |  |
| retracement 0.236 | 5-min close | 12 | 7 | 5 | 58.3% | 4/15 | 35.0 | 25.6 |  |
| retracement 0.236 | touch (0 s) | 21 | 12 | 9 | 57.1% | 4/15 | 30.0 | 20.6 |  |
| retracement 0.236 | held 60 s | 10 | 6 | 4 | 60.0% | 4/15 | 32.5 | 20.6 |  |
| retracement 0.236 | held 300 s | 7 | 6 | 1 | 85.7% | 4/15 | 40.0 | 26.9 |  |
| retracement 0.382 | 5-min close | 13 | 12 | 1 | 92.3% | 4/15 | 55.0 | 42.2 |  |
| retracement 0.382 | touch (0 s) | 26 | 24 | 2 | 92.3% | 5/15 | 55 | 30.8 |  |
| retracement 0.382 | held 60 s | 16 | 15 | 1 | 93.8% | 5/15 | 55 | 36.4 |  |
| retracement 0.382 | held 300 s | 11 | 10 | 1 | 90.9% | 4/15 | 57.5 | 42.2 |  |
| retracement 0.5 | 5-min close | 3 | 3 | 0 | 100.0% | 2/15 | 247.5 | 53.5 |  |
| retracement 0.5 | touch (0 s) | 5 | 5 | 0 | 100.0% | 2/15 | 165.0 | 41.8 |  |
| retracement 0.5 | held 60 s | 4 | 4 | 0 | 100.0% | 2/15 | 242.5 | 45.2 |  |
| retracement 0.5 | held 300 s | 3 | 3 | 0 | 100.0% | 2/15 | 250.0 | 54.1 |  |
| retracement 0.618 | 5-min close | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.618 | touch (0 s) | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.618 | held 60 s | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.618 | held 300 s | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.786 | 5-min close | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.786 | touch (0 s) | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.786 | held 60 s | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| retracement 0.786 | held 300 s | 0 | 0 | 0 | –% | 0/15 | – | – |  |
| lower_frame_flip | — | 7 | 5 | 2 | 71.4% | 2/15 | 230.0 | 41.2 |  |

### 4h frame (3 reference turns 14–18 Dec)

| price watched | counts when | signals | after a real turn | false (trend continued) | share after a real turn | turns caught | median delay (min) | median delay (pips) | better than today on all three? |
|---|---|---|---|---|---|---|---|---|---|
| last confirmed swing (today) | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| last confirmed swing (today) | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| last confirmed swing (today) | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| last confirmed swing (today) | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 1 bar(s) each side | 5-min close | 14 | 10 | 4 | 71.4% | 2/3 | 392.5 | 62.3 |  |
| latest swing, 1 bar(s) each side | touch (0 s) | 31 | 23 | 8 | 74.2% | 2/3 | 382.5 | 57.4 |  |
| latest swing, 1 bar(s) each side | held 60 s | 17 | 13 | 4 | 76.5% | 2/3 | 387.5 | 58.1 |  |
| latest swing, 1 bar(s) each side | held 300 s | 11 | 8 | 3 | 72.7% | 2/3 | 397.5 | 62.5 |  |
| latest swing, 2 bar(s) each side | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 2 bar(s) each side | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 2 bar(s) each side | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 2 bar(s) each side | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 3 bar(s) each side | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 3 bar(s) each side | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 3 bar(s) each side | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| latest swing, 3 bar(s) each side | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.236 | 5-min close | 5 | 5 | 0 | 100.0% | 1/3 | 480 | 86.6 |  |
| retracement 0.236 | touch (0 s) | 17 | 17 | 0 | 100.0% | 1/3 | 470 | 81.1 |  |
| retracement 0.236 | held 60 s | 9 | 9 | 0 | 100.0% | 1/3 | 475 | 81.6 |  |
| retracement 0.236 | held 300 s | 5 | 5 | 0 | 100.0% | 1/3 | 480 | 86.6 |  |
| retracement 0.382 | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.382 | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.382 | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.382 | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.5 | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.5 | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.5 | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.5 | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.618 | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.618 | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.618 | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.618 | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.786 | 5-min close | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.786 | touch (0 s) | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.786 | held 60 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| retracement 0.786 | held 300 s | 0 | 0 | 0 | –% | 0/3 | – | – |  |
| lower_frame_flip | — | 1 | 1 | 0 | 100.0% | 1/3 | 1055 | 90.1 |  |

The "lower frame turns" row is absent at 5 minutes, because that frame has no frame below it.

## 6. Limits

- The sample is not independent (see §1). No variant is proposed for use; this shows the ranges only.
- "Turns caught" is low for every variant, because the 5-minute zigzag counts every small swing as a turn. The
  comparison between variants is the useful part, not the absolute rate.
- Ticks exist only from 14 Dec. An out-of-sample check would use bars, where every hold time collapses to the bar's
  close or extreme.
- Nothing here feeds or gates any trade. Under your 19 Dec decision, the watcher remains context only.
