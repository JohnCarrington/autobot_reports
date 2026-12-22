# What was observable before and during the three movements of 22 December 2026, and does any of it separate reversals from pullbacks?

Research only. There was no production change and no broker call. Production records and the recorder output were only read. The test was pre-registered before any result: `PREREG.md`, sha256 5c3c2aff…, pushed as ce7f50e.

## 1. Answer

1. **On 22 December the two genuine reversals looked distinctive in hindsight.**
   - Both extremes were beyond the previous day's range, on the bid: the low 12741.8 was 6.9 pips below the previous low (12748.7), and the high 12813.1 was 10.5 above the previous high (12802.6).
   - Tick activity during both counter-moves was low.
   - Every pullback's extreme was inside the previous day's range.
2. **None of this holds on unseen days.**
   - The test covers 7,343 matched-depth events (counter-moves of 10 pips) on the archived broker ticks: 3,126 in 2024 and 4,217 in 2025.
   - 11 causal features were measured. Six of them can only be seen in ticks: counter-move speed, tick rate, approach speed, spread, time to the event, and overshoot.
   - On the 2025 validation none separates a reversal from a pullback. The single-feature AUCs are 0.48–0.56 at both depths, and the 2024-fitted combination is 0.525. The pre-registered threshold was 0.60.
   - **A previous-day sweep followed by a reversal is no likelier than a pullback inside the range:** 26% against 27% in 2025.
3. **What does carry information is the depth of the counter-move itself.**
   - At 10 pips back, 48% of legs resume, 26% turn into a sustained opposite movement, and 26% turn into noise.
   - At 15 pips back, the shares are 23%, 38% and 39%.
   - Waiting longer raises the odds only by spending the pips. That is the same trade-off already measured in 5578b2a and in the 4 December exhaustion research.
4. **No trading mechanism was built.** The pre-registered condition for building one (a feature with 2025 AUC ≥ 0.60) was not met. Building one anyway would mean fitting rules to today's chart. Since nothing was built, there is no trading performance to report.

## 2. Earlier work used here and not repeated

| Earlier result | Source |
|---|---|
| Analyser end calls, 100 EMA, RSI3, MACD tiring, time and trend size do not separate pullbacks from reversals at matched depth. End calls come 18 pips and 50 minutes late | Trend exhaustion research, 4 Dec (candles, 2024–2026) |
| TD Sequential and Combo show no separation | 4 Dec |
| Failed breakouts fail at the random-price rate, and reclaim entries lose. A reclaim of the previous day's high or low was a weak lead, found after the fact only | Failed breakout research, 4 Dec |
| Clock and geometry carry the termination model. Fibonacci, levels, TD, HTF and momentum add nothing out of sample | Termination model, 6 Dec. The owner ruled out further historical runs, so it is not re-run here. Its **live** records for 22 Dec are used in section 3 |
| Swing-break stop-and-reverse fails in all 12 forms | 5578b2a |
| Directional change, Williams, ATR trail, Supertrend and Parabolic SAR | Being tested by the peer session; not touched |

**Not reachable:** the Opportunity Bot research and AutoBot_161. This host's read-only key is refused.

## 3. 22 December: what was observable

The day's reference levels came from 21 December's bid candle (high 12802.6, low 12748.7, close 12777.6):

| Level | Price |
|---|---|
| Daily pivot | 12776.3 |
| R1 | 12803.9 |
| S1 | 12750.0 |
| R2 | 12830.2 |
| S2 | 12722.4 |

The previous week's range was 12711.6–12922.9.

News (GB and US): no high-impact release. The medium and low releases were:
- 05:00: UK car registrations;
- 07:00: UK GDP final and current account;
- 13:15: US ADP weekly;
- 15:00: US consumer confidence;
- 16:30 and 18:00: US auctions.

The 12:00 hour carried 22,188 ticks, 5–7 times a normal hour, with no calendar event.

### Movement 1: down, 12778 → 12742.5 at 06:50:52 (36 pips)

**Before:**
- The 4h down leg had run since 18 Dec.
- The termination recorder's 4h exhaustion probability was 0.907 from 00:00.
- From 03:00 it projected the low at:
  - 12747.3 (classic pivots);
  - 12746.2 (Fibonacci extension);
  - 12738.1 (TD range projection).
- The actual low was 12741.8 on the bid.

**During:** one pullback event at 04:00. It came from a 12750.4 extreme, which was then already 6.8 pips below the previous low. It resumed.

**At the turn:**
- The extreme was 14.6 pips below the previous day's mid low.
- At the 10-pip counter-move (07:00):
  - tick rate was 0.2 of the leg's last 30 minutes;
  - the counter-move ran 12.7 times the leg's average speed;
  - the approach into the extreme was 9.6 times the average speed: a fast final drop.
- UK GDP was released at 07:00, 10 minutes after the low.

**AutoBot at the turn:**
- STP structural bought at 06:38, went to break-even and was stopped at 07:23.
- Range trade buy ideas at 06:55 and 06:56 were left **unresolved** ("the 5-minute structure reads unknown").
- No trade was held into the rise.

### Movement 2: up, 12742.5 → 12813.9 at 13:27:07 (71 pips)

**During:** four counter-moves of 10 pips occurred, at 08:30, 10:18, 12:11 and 12:37.
- The first three resumed. Their extremes were 4.8–20.4 pips inside the previous day's high.
- The fourth (12:37) followed the 12802.9 extreme, 0.5 inside the previous high. It confirmed a 20-pip turn that did not become sustained ("OTHER"), and the rise then resumed to a new high.

**Before the end:** at 13:00 the recorder's 1h exhaustion probability was 0.787. Its 12:00 projection of the 1h high was 12814.4; the actual was 12813.1 on the bid.

**At the turn:**
- The extreme was 10.5 pips beyond the previous high.
- At the 10-pip counter-move (13:30):
  - tick rate was 0.5;
  - the counter-move ran 2.2 times the leg's average speed;
  - the approach was 1.6 times.

**AutoBot:**
- Momentum bought at 13:27:05 at 12814.0, the high, and lost −31.5.
- A range trade sell at 13:30 was refused as "contradicted": 0.2 pips of reward left to the Major zone 12792.9–12803.9.
- Slow grind bought at 13:42 and was stopped.

### Movement 3: down, 12813.9 → 12778.5 at 17:18:47 (35 pips)

**During:** two pullbacks resumed:
- 15:08, from 12792.0;
- 16:55, from 12781.2, 1.6 pips from the pivot.

**At the end:**
- The extreme 12778.5 was 2.2 pips from the pivot 12776.3.
- The counter-move to 17:55 did not resolve before the data ended.

**AutoBot:**
- STP bought at 16:20 (break-even) and again at 17:08 (still open).
- Slow grind sold at 16:37 at the end of the fall and was stopped.

### The 22 December matched-depth events (D = 10)

| Event (UTC) | Leg | Extreme | Outcome | Counter speed ÷ leg speed | Tick rate ratio | Approach ratio | Beyond previous-day H/L | Distance to nearest pivot level |
|---|---|---|---|---|---|---|---|---|
| 04:00 | down 33.6 | 12750.4 | pullback | 1.1 | 0.8 | 2.7 | +6.8 | 5.5 |
| **07:00** | down 41.4 | **12742.5** | **reversal** | 12.7 | 0.2 | 9.6 | **+14.6** | 9.1 |
| 08:30 | up 40.4 | 12783.0 | pullback | 3.7 | 1.2 | 2.7 | −20.4 | 3.3 |
| 10:18 | up 47.4 | 12790.0 | pullback | 4.0 | 1.3 | 3.1 | −13.4 | 10.3 |
| 12:11 | up 56.0 | 12798.5 | pullback | 6.2 | 2.3 | 3.9 | −4.8 | 3.5 |
| 12:37 | up 60.3 | 12802.9 | turn, not sustained | 12.9 | 1.1 | 1.8 | −0.5 | 0.8 |
| **13:30** | up 31.4 | **12813.9** | **reversal** | 2.2 | 0.5 | 1.6 | **+10.5** | 11.8 |
| 15:08 | down 21.8 | 12792.0 | pullback | 1.1 | 1.1 | 1.2 | −34.9 | 10.0 |
| 16:55 | down 32.6 | 12781.2 | pullback | 3.3 | 0.7 | 0.6 | −24.1 | 1.6 |
| 17:55 | down 35.4 | 12778.5 | unresolved (data end) | 1.8 | 0.9 | 4.3 | −21.3 | 1.2 |

Notes on the table:
- The previous-day high and low here are from ticks (mid), so they differ slightly from the bid candle.
- The 04:00 pullback was also beyond the previous low (+6.8) and resumed.
- **Read on its own, this day suggests two rules:** "fade a sweep of the previous day's range" and "fade a quiet counter-move". Section 4 tests both on unseen days.

## 4. Unseen days: does any of it separate reversals from pullbacks?

**Events:** causal throughout, on mid ticks.
- A running 20-pip zigzag (the existing definition) marks legs.
- An event is the first moment price is D pips back from the leg's extreme, re-armed at each new extreme.

**Labels:** applied afterwards, never as inputs.
- REVERSAL: price reaches 20 pips back before a new extreme, and the following opposite leg is sustained (≥ 30 pips, ≥ 30 min).
- PULLBACK: a new extreme comes first.
- OTHER: the turn confirms but no sustained move follows.

**Data:** the same archived broker ticks and frozen manifest as 5578b2a.
- 2024 was used for development: 3,126 events at D = 10.
- 2025, excluding 14 Dec 2025–9 Jan 2026, was used for validation, run once with frozen directions: 4,217 events.
- The model file was frozen before the run: `model_2024.json`, sha256 470108d1….

**2025 validation, reversal vs pullback AUC in the 2024 direction** (full tables, with 95% CIs, in `dev_2024.md` and `val_2025.md`):

| Feature | D = 10 | D = 15 |
|---|---|---|
| Leg length | 0.511 | 0.482 |
| Leg duration | 0.537 | 0.541 |
| Seconds from the extreme to the event | 0.556 | 0.544 |
| Counter-move speed ÷ leg speed | 0.504 | 0.483 |
| Tick rate, counter-move ÷ the last 30 min of the leg | 0.530 | 0.528 |
| Approach speed into the extreme ÷ leg speed | 0.477 | 0.538 |
| Spread ÷ recent median | 0.494 | 0.515 |
| Extreme beyond the previous day's H/L (pips) | 0.502 | 0.493 |
| Back inside the previous day's range | 0.499 | 0.505 |
| Distance to the nearest daily pivot level | 0.503 | 0.498 |
| Day range so far ÷ 10-day average | 0.529 | 0.514 |
| **2024-fitted logistic, all features + hour** | **0.525** | **0.525** |

The pre-registered threshold was 0.60. No feature reaches it, and none reached it even in sample in 2024, where the best was 0.562.

**Base rates by depth, 2024 and 2025, all events** (`depth_and_pdhl.md`):

| | Leg resumes | Turn, no sustained move | Sustained reversal |
|---|---|---|---|
| 10 pips back | 48% | 25–26% | 26% |
| 15 pips back | 23–24% | 37–39% | 38–39% |

**22 December's two candidate rules, tested:**
- **Extreme beyond the previous day's high or low:** sustained reversal 27% / 26% (2024 / 2025), against 25% / 27% when the extreme is inside. There is no difference. This confirms the 4 December failed-breakout result out of sample.
- **Quiet counter-move (low tick rate):** AUC 0.53 in 2025. There is no useful separation.

## 5. The four questions

1. **Evidence that the direction would continue.** None that separates. At 10 pips back, a leg resumes about half the time whatever its length, speed, tick activity, position against the previous day's range, nearby pivot levels or the clock.
2. **Evidence of exhaustion.** None that separates in time. The recorder's live projections were close on 22 Dec: the low within 3.7–5.5 pips, nearly 4 hours ahead; the 1h high within 1.3 pips, 1 hour ahead. But its own running tally shows its exhaustion readings no better than the base rate (day: 17% at probability ≥ 0.6 against 12% overall). The 6 Dec result was that the classical families add nothing. A projected price is not a signal that the turn is happening.
3. **Pullback against eventual reversal.** On 22 Dec the reversals were the counter-moves beyond the previous day's range with low tick activity. Across 7,343 unseen events, neither, nor any other measured feature, separates them (AUC ≤ 0.56).
4. **Information at the reversal before the move became obvious.** Only the depth of the counter-move. It moves the odds of a sustained reversal from 26% (10 pips) to 38% (15 pips), and only by spending the pips that would have been captured.

## 6. What this means for a trading mechanism

- The pre-registered evidence gate failed, so no mechanism was built or replayed. That follows the brief ("do not manufacture rules to fit today's chart").
- A mechanism that acts on depth alone is a directional-change stop-and-reverse. The peer session is testing that, so it is not duplicated here.
- **What remains unresolved:**
  - At matched depth, no observable in ticks, candles, levels, momentum, volatility, clock or prior-day structure tells a turning leg from a pausing one early enough to be worth trading.
  - Separating entry from holding and exit does not escape this. Every exit faces the same pullback-or-reversal decision, and the depth odds above apply to both.
- **Not measured on unseen days:**
  - news, because there is no calendar history with arrival times for 2024–2025;
  - the termination model's probabilities, since the owner ruled out historical runs.

## 7. Reproduce

Folder `reversal_evidence_20261222/`:
- `events.py`: the events and features;
- `run_arch.py` and `run_live.py`;
- `analyse.py` (`dev`, then `val`);
- `PREREG.md`, `model_2024.json` and `model_2024.sha256`;
- `dev_2024.md`, `val_2025.md` and `depth_and_pdhl.md`;
- the event lists in `out/`.

The archive and manifest are the same as in 5578b2a. Today's ticks are the frozen copies in `dominant_movement_capture_20261222/data/SHA256SUMS`.
