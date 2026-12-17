# Completed M5 candles as STP's local direction: research and design (17 Dec 2026)

**Owner, 17 Dec:** "investigate whether completed M5 candles provide a more meaningful directional assessment… H4: broader structural context. H1: STP structural planning. M5: immediate directional assessment. Ticks: execution… Establish what could reasonably have been recognised at each completed M5 candle, without hindsight… This is research and design only."

**Scope:** read-only. Nothing was built or changed.

**Method:**
- Bid-side M5 candles plus STP's zone edges only. No Market Analyser, no indicators.
- A fixed rule was written before any outcome was looked at:
  - swings: 2 candles left / 2 right, known 10 minutes after the swing candle;
  - direction changes only on a close beyond the latest opposite swing;
  - "stalling" after 3 candles without a new extreme;
  - "failed extension": a re-test within 2 pips that does not exceed the extreme, closing in the far half;
  - RANGE: the last 6 candles within 3× the median candle range of the 24 before them;
  - RESOLVED: a close beyond that range;
  - zone rejection: a wick beyond the edge with a close back inside;
  - zone acceptance: 2 closes beyond the edge.
- **Caveat:** the tick findings were known beforehand. The two "visit" variants below were defined afterwards and are labelled post hoc.
- **Files:** `/tmp/claude-1000/s/536116664223/scratchpad/m5_direction/`. Candle values and the 15:45 quote were checked against the stored data.

## 1. The 185/186 visit, candle by candle
Zone 12726.7–12734.8; 185 and 186 published 15:00:07. Times are candle **close** times.

| Close | Low / close | Reading at that close (rule) | Bid / ask at the close | Inside the zone? |
|---|---|---|---|---|
| 14:45 | 25.9 / 28.2 | range resolved down | 28.2 / 29.7 | both |
| 14:50 | **20.2** / 31.4 | rejection below the bottom edge | 31.4 / 32.9 | both |
| **15:00** | 27.7 / 30.1 | **RANGE 12720.2–12738.3: unresolved** | 30.1 / 31.6 | both |
| 15:10 | 21.2 / 26.8 | (post hoc) the visit low 12720.2 held | 26.8 / 28.3 | both |
| 15:15 | 26.1 / 38.9 | rule: reversal up, **premature** (back to 12723.3 by 15:25) | 38.9 / 40.4 | neither |
| 15:30 | 24.1 / 26.5 | rule: "accepted below", **false** (second close only 0.2 below) | 26.5 / 28.0 | buy only |
| **15:45** | **20.4** / 26.5 | (post hoc) **visit low 12720.2 re-tested and held**, close in the top 13% | 26.5 / **28.0** | **buy (ask) inside**; sell bid 0.2 below |
| 15:50 | 25.2 / 37.0 | close above the zone | 37.0 / 38.5 | neither |
| 15:55 | 36.7 / 46.5 | resolved up (2 closes above) | 46.5 / 48.0 | neither |

Prices are 127xx.x.

- **At 15:00/15:01, M5 read what ticks read: unresolved.** It showed a range of 12720.2–12738.3 with one earlier rejection below the zone.
- **The SELL scenario was never confirmed on M5.**
- **The BUY scenario was confirmed by the fixed rule only outside the zone:** at 15:15 (premature) and 15:55 (genuine). Inside the zone it showed only through the post-hoc "visit low held" reference, at 15:45. That was 3m49s after the 15:41:11 tick, 1m16s before LSR's tick BUY (15:46:16), and about 4 minutes before price left the zone (15:48:56).

## 2. All ten STP trades
| Trade | M5 at the last close before entry | When the plan's scenario became distinguishable on M5 | Executable price in the zone then? | Result |
|---|---|---|---|---|
| 08:03 176 BUY | down, pressing into the zone | 08:15 outside-up candle; rule 08:40 | **No** (ask 12766.2 / 12782.0). Ticks: LSR BUY 08:11:52 **inside** | +20.35 |
| 08:35 177 SELL (2-pip zone) | down, stalling | not assessable; stopped within one candle | – | −8.0 |
| 10:52 177 SELL | range | 11:30 break down, reverted next candle; then the 12:00 news | yes, but premature | −1.7 (news close) |
| 12:30 173 BUY (0.8-pip zone) | stale "down" (see 3) | not assessable | – | −0.1 |
| 14:01 173 BUY | resolved down ×3, stalling | none (3 minutes) | – | −8.9 |
| 14:05 184 BUY | down, stalling | 14:15 rejection below the edge, **false**; then 14:25–14:30 accepted below | rejection in zone, but false | −11.1 |
| 15:01 186 BUY | range | post hoc 15:45 (also premature 15:10); rule 15:55 | 15:45: **yes**; rule: no | +30.45 |
| 15:01 185 SELL | range | never | – | −16.7 |
| 16:00 187 SELL | resolved up (pressing into resistance) | never; 16:05 close above the zone | – | −10.1 |
| 17:00 188 BUY | range, rejection below the edge | 17:05 resolved up, premature; 17:20 break down against the plan | no | −11.6 |

## 3. Over the whole day (07:05–18:00, 131 candles)
"Followed through" means 10 pips the right way before 10 pips against, within 2 hours. Hindsight is used only for this check.

| Event | Count | Followed through |
|---|---|---|
| Direction breaks | 8 | 2 |
| Range resolutions | 17 | 5 |
| Failed extensions (rule) | 2 | 0 |
| Post hoc "visit extreme held" | 4 | 4 (two visits only; one was the 12:00 news) |

**Problems seen:**
- **Calm, but often premature.** Direction changed only 8 times, never within 35 minutes of the previous change, but most changes were premature. RANGE covered 45% of candles.
- **Stale state.** The straight rally after the 12:05 news candle formed no confirmed swing high. The rule therefore read "down, stalling" for about 3 hours (12:20–15:15) against a 12711.6 reference. This is NMS's sticky Watch & Wait in structural form.
- **Range threshold inflation.** After the volatile afternoon, "3× median candle" became 24–27 pips, about 3× the width of an 8-pip zone.
- **Single-candle readings were often wrong:** the 14:15 and 17:00 rejections, and the 15:30 acceptance with no pip buffer.

## 4. M5 compared with ticks
| | M5 (completed candles) | Ticks (Momentum/LSR machinery) |
|---|---|---|
| At the 15:01 entries | unresolved | unresolved |
| The 15:41 failed re-test | at the 15:45 close, ask inside the zone | LSR at 15:46:16, bid inside the zone |
| Fast turns inside one candle (08:11) | missed in the zone (the candle closed above) | caught in the zone |
| Narrow zones (0.8–2 pips) | not assessable | not assessable |
| Flipping | calmer (one premature break in the visit; otherwise RANGE) | retreat flags flipped buy→sell→both→buy |
| Pressure into the zone | visible (13:45–13:55, 15:55–16:00) | visible |
| Main weakness | stale references and wide ranges after volatility; up to 5 minutes of latency | short-term noise |

**Both timeframes needed the same missing piece:** a reference scoped to the visit. That is the zone visit's own extreme (the low since price entered a BUY zone, or the high for a SELL zone), re-tested and held. Neither the fixed M5 swing rule nor the tick strategies' rolling windows use it.

## 5. Assessment
1. **M5 is calmer than ticks, but not more informative at the moment STP enters.** At the 15:00/15:01 entries both said "unresolved", correctly. Neither could have told 185 from 186 then.
2. **Neither timeframe is better overall.**
   - M5 removes tick flipping but adds latency, loses turns inside a candle, and suffers stale references and inflated ranges.
   - Ticks catch fast in-zone turns (08:11) but flip in contested zones.
   - A plausible split is **M5 for the frame and ticks for the timing:**
     - M5 supplies the visit's extreme, the opposite swing and the range from completed candles;
     - ticks only time the execution, in keeping with your layering.
   - This is an inference from one day.
3. **The useful assessment is local to the zone visit, not to the session or the day.** Anchoring to the visit removes the stale 12:05–15:15 state, and it means opposing plans on one zone read one shared visit state as mirror images.
4. **Recognition, when it came, came well after the hour's entry.** In the 15:00 visit it came 44 minutes in, still inside the zone (buy side), about 4 minutes before price left it. Using it for *entry* would mean entering on resolution rather than on arrival. As in the tick report, that resembles the confirmation step you've said not to reintroduce. **That boundary is yours to set.**
5. **Small and narrow zones cannot be assessed on either timeframe.**

## 6. Design sketch (research only; not proposed for build)
- **Layers:**
  - H4: the planner's own context label;
  - H1: the STP plan (zone, primary, invalidation);
  - M5: the visit state, from completed candles;
  - ticks: execution only.
- **Scope:** one assessment per zone visit. It starts when a completed candle first touches a live plan's zone (possibly before the plan is published), and ends when the visit or the plan ends. No session or day anchoring.
- **States:**
  - APPROACHING (pressure into the zone)
  - UNRESOLVED
  - EXTENSION FAILED (the visit extreme re-tested and held)
  - RESOLVED FOR the plan (close beyond the visit's opposite swing or range edge)
  - RESOLVED AGAINST (a close beyond the visit extreme, or 2 closes beyond the far edge, with a buffer)
  - RESUMED
  - EXPIRED (hard timeout)
  - NOT ASSESSABLE (zone narrower than the typical candle range or the re-test tolerance)
- **How it avoids NMS's weaknesses:**
  - one structural ladder, with no indicator voting and no competing components;
  - event-based hysteresis: a state is left only by an opposing event, never because a flag switches off;
  - a hard timeout, so nothing like a sticky Watch & Wait;
  - one-candle latency, with no 3-close confirmation;
  - no session classification;
  - it publishes only and gates nothing; STP stays the planner.
- **Open values:**
  - the acceptance buffer (0 pips was too tight);
  - the re-test tolerance relative to zone width;
  - the handling of news candles;
  - the timeout.

## 7. Limits
One day, ten trades. Only two independent visits for the post-hoc visit reference, one of them affected by the news. Descriptive only. This is not evidence of an edge, and opposing-entry rules were not examined.

One correction: the tick report said the bid entered the 15:00 zone at 14:40:04. The candles and the tick log show the bid in the zone from about 14:24:25, after the 14:20:14–14:24:01 gap in the tick log. The visit therefore began earlier than that report stated.

## Questions for you
1. Should the local assessment be per zone visit (M5 frame, tick timing), as sketched?
2. Its intended use: entry timing within a visit, choosing between opposing plans, or management of open STP trades only? Each relates differently to your instruction not to reintroduce bounce confirmation.
3. If either is pursued: an observational look at more visits (live records only, no profit replay) to measure how often each state occurs and how often it was premature.
