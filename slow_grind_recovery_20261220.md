# Slow Grind recovery: build and demonstration (20 Dec 2026)

> **Superseded as a design (owner, 20 Dec):** "Slow Grind: recover the approved 8 November implementation (dc84a68). Do not introduce a blanket correction refusal or simply substitute an hourly trend gate for Market Analyser." (Roadmap section 6.)
>
> The build below (c74204f) is exactly such a hourly trend gate. It stays on its branch, off, as an intermediate increment, and it will not be proposed for activation. The owner decisions in section 4 are withdrawn.
>
> The next step is to recover dc84a68. Its detector, stop and TP, lock, hours and one-at-a-time rule are all unchanged at e6e8fad. Its "trend" premise (sustained orderly progress) will be expressed as PMA evidence at its own scale, with higher-timeframe context only. The live state table and A stay until that replacement is demonstrated and authorised.

Development only. Nothing was changed on the live bot, in `/opt/autobot` or in `.env`. There are no P&L figures; the only exit evidence is which of the trade's own stop (15) or TP (20) was touched first.

## 1. What was built

The switch **SLOW_GRIND_HOURLY_STRUCTURE** (off if left out) is commit **c74204f** on branch `slow-grind-hourly-structure-20261220`, pushed. It replaces the Market Analyser's 5-minute TREND gate for the slow grind with the direction of the Market Intelligence hourly movement:

| Hourly structure | The slow grind may trade |
|---|---|
| established up/down trend | in the trend's direction |
| temporary correction | in the direction of the trend being corrected (the `trend` field) |
| emerging trend, developing reversal | in their direction |
| ranging, not enough structure | refused (no movement) |
| no hourly layer | the 5-minute state table decides, as before |

- The change is a self-contained branch in the admission chain, and it applies to the slow grind only.
- Regime admission still runs after it, so A (SLOW_GRIND_RANGING_REFUSAL), B, C and X-1 are unchanged.
- Scoped tests passed: 2207, which is the core boundary, execution and safety set plus every test covering the affected components. That includes 112 new acceptance tests.

The unified-architecture session reviewed it against admission corrections A–C. Its five conditions are met:
- **Only the state-table branch is replaced.**
- **It composes with the Breakout branch.**
- **A's share:** A refused **0** of the 238 ideas the hourly gate let through. Wherever the regime was RANGING, the hourly layer also read ranging, so both refuse the same 419 ideas.
- **The RANGING + hourly-trend case** is still refused by A.
- **18 Dec 08:20 sell** is still refused by A in both switch states.

## 2. Demonstration, 26 Oct – 18 Dec (8 weeks, the committed code, A–C on)

The run produced the same 776 ideas as the original trace.

| Outcome with the switch on | Ideas |
|---|---|
| Refused: no hourly movement (and by A) | 419 |
| Refused by safety rules | 145 (one at a time 112, hours 36, rule 12: 2) |
| Refused: against the hourly movement | 119 |
| Entered | 91 |
| No record (week boundary) | 2 |

Against the original trace:
- **146 newly admitted.** 144 had been refused by the state table and 2 by "TREND in the other direction". Of these, 61 entered.
- **27 newly refused,** all against the hourly movement. 19 were in a temporary correction. 9 of the 27 had entered in the original.
- **Entries:** 42 before, 91 now. 26 entered in both runs, 65 are new and 16 are no longer entered.

**Which was touched first** (thin figures, description only):

| Entries | Stop first | TP first | Neither | Ambiguous |
|---|---|---|---|---|
| All 91 with the switch on | 41 | 28 | 21 | 1 |
| The 65 new ones | 32 | 19 | 13 | 1 |
| Original 42 (switch off) | 14 | 18 | 10 | 0 |

**Independent weeks** (vendor store: 3 Mar, 7 Jul and 3 Nov 2025, 4 May 2026):
- 405 ideas and 52 entries;
- first touch: stop 23, TP 22, neither 7;
- 2 of the stopped buys fell before the Monday open, probably from the engine's start-up catch-up (not verified).

**The temporary-correction admission** (admitted in the direction of the trend being corrected while price moves against it): 9 admitted ideas in the 8 weeks (7 entered), and 9 in the independent weeks (3 entered).

## 3. Assessment and deficiencies

- **The slow grind now follows the hourly movement instead of the 5-minute TREND label,** which the trace showed arriving a median of 75 minutes / 8.1 pips late. With the switch on, entries more than double.
- **The new entries touch their stop first more often than their TP:** 32 stop to 19 TP, against 14 to 18 for the original entries. The figures are thin and in-sample. Under the standing rule, the live demo is the judge, not this replay. You should see this before deciding on activation.
- **"One slow grind at a time" is now the main refusal of admitted ideas (112),** because more ideas pass the gate.

## 4. Owner decisions

1. **Activation of SLOW_GRIND_HOURLY_STRUCTURE.** This is a material change to the slow grind's admission; it goes with the integrated release.
2. **The temporary-correction admission** (above): keep it as built (the trend being corrected), or treat a temporary correction as "no movement"?

## 5. Next step

- Merge into the release candidate `rc/movement-led-20261220` with the Breakout + Slow Grind composition test.
- Add the Level Reversal build when it commits.
- Then run the full regression suite on the release candidate.

Files: `~/research/slow_grind_hourly_20261220/out/` and `out_vendor/` (`trace.md`, `trace.jsonl`, `compare.json`).
