# AutoBot higher-timeframe recognition integration — 19 December 2026

**Isolated executable research increment. Not a production integration, deployment, strategy or profitability test.** This is the next increment of Build 1 of the movement-led recovery roadmap, not another independently running analyser.

## Source and reuse
Reviewed the requested functional specification, Williams hierarchy, protected-trend refinement, C1 Python engine and the combined C3 archive. The supplied combined link did not resolve; the matching Library file is GBPUSD_H4_C3_Combined_Trend_20261219.zip. `c1.py`, `c2.py`, `c3.py`, `c3_mature.py` are unmodified copies from it. C1 is byte-identical to the previously supplied standalone engine. `movement.py` and its original tests are the earlier approved five-frame foundation increment. Source copies here are for reproducibility in isolation; the server must integrate into its existing foundation and not duplicate these modules.

- W1/W2/W3 swing identities and their promotion/availability times come from the research, including mother-bar containment. Formation is not confirmation.
- The initial integrated confirmed-state route uses native C1: F1 failure, retest, F2 opposite structural confirmation; protection is the confirmed campaign's original A; a failed turn through that origin restores the prior campaign. C3's independent C2 early-warning stream does not consume the native confirmation. C3-S, E and M are compared separately and are not accepted reversal rules for AutoBot.
- Weekly, daily, H4, H1 and M5 are independent structural records with one shared watcher. Lower-scale opposition supplies correction evidence, not parent invalidation. Quotes continuously record extension, retracement, breach and reclaim without rewriting a confirmed direction. Warning price relationships, known time and confirmed state events are separate. A historical event is not a persistent current phase.
- Existing range provider can supply a known two-sided range via the range-fact interface. No range is inferred from unknown trend or a mixed swing sequence. Exhaustion and reversal-development are evidence, not declarations of a completed turn. Unresolved is a fact, not a sticky trade veto.
- Earlier DeMark/TDST, Fibonacci/AB=CD and reversal-extent research remains supporting evidence in the roadmap, not a permission mechanism. No new parameters, order rules, gates, trade management, or standalone strategy backtests adopted.

### Existing AutoBot machinery reviewed
Accessible ancestor a81e9ce: planner/structure.py and levels/rules.py already supply daily swing ordering and H4 structure; analyser/context.py, analyser/context_hourly.py and structure_watch/classify.py supply hourly structure, range boxes and invalidations; analyser/journey.py supplies origins/extremes. Weekly levels exist but a verified weekly dominant direction provider was not found. Reuse those point-in-time facts, particularly the existing daily context and hourly range provider, rather than add a new MI workstream. The current server worktree/provider wiring is not accessible here; verify exact current code, not the ancestor, before integration.

## Validation actually run
`python -m unittest discover -q`: **46 tests passed** (35 existing foundation tests + 11 adapter tests). Includes synthetic daily UP/H1 DOWN, independently confirmed; neither direction changes when a quote breaches the protection. Completed-bar boundaries, real availability, duplicate and chronological handling, source range facts and gap behaviour are tested.

### Historical H4 recognition
`python validate_history.py /path/to/combined_archive/input` — three separately initialized source blocks, 4,399 H4 bars; development and later fixtures derived from the supplied historical repo archive at bfe8713c131d68acd5e7e89870cd5e324bcb4a6c, plus supplied short November fixture. This reruns the supplied immutable H4 fixtures, not a fresh extraction of every raw GitHub price file. Exact C1 state/pivot/F1/F2 parity and C2 warning parity for all three; six causal prefix checks; exact original fixture state parity in development/later. 90 warning events; two prior-campaign restorations. No strategy/order/P&L simulation.

| Block | H4 bars | Native confirmed events | Native C1 exact reference matches | C3-M exact matches |
|---|---:|---:|---:|---:|
| Development | 3,472 | 19 | 12/13 | 12/13 |
| Later | 813 | 4 | 3/4 | 3/4 |
| November short fixture | 114 | 1 | Not labelled | Not labelled |

Recognition relative to the already-used retrospective labels (not new independent holdout):

| Variant | Development agreement / median matched delay / other noninitial events | Later agreement / median matched delay / other noninitial events |
|---|---|---|
| C1 | 60.09% / 18.33d / 6 | 68.10% / 14.67d / 1 |
| C2 | 66.33% / 10.67d / 15 | 73.05% / 9.67d / 4 |
| C3-S | 64.02% / 13.42d / 11 | 68.23% / 13.67d / 3 |
| C3-E | 65.77% / 10.67d / 11 | 76.69% / 12.17d / 3 |
| C3-M | 64.11% / 11.33d / 7 | 70.05% / 13.67d / 1 |

Other noninitial events are unmatched events, not necessarily false reversals. C2's faster warnings are useful, but unrestricted acceptance changes direction more often. C3-M is a retrospective exploratory refinement, not an independently proven improvement. Days indicate dominant multi-day recognition latency, not H1/tick entry timing.

### Important higher-timeframe limitation
Diagnostic / observed UTC aggregates of H4, not exact completed IG daily/weekly calendar, and not guaranteed gap-free. Do not use these results as validated daily/weekly trend classification.

| Block | Weekly C1 confirmed coverage | Daily C1 confirmed coverage | H4 C1 confirmed coverage |
|---|---:|---:|---:|
| Development | 0/111 | 511/675 | 3,325/3,472 |
| Later | 0/26 | 97/159 | 719/813 |
| November | 0/2 | 0/20 | 7/114 |

Weekly W1 swing order was directional on 72 of 111 development bars; W2 on 23, W3 on none. These are observable sequences, not dominant trend. Daily legacy swing ordering with the existing approved rule supplies directional sequences on 378/675 development and 72/159 later daily bars (mixed and unknown otherwise). Williams daily W1 gives 431/675 and 84/159. Compare using `python compare_daily_structure.py /path/to/combined_archive/input /path/to/contextual_diagnostic_source`; six availability-prefix checks passed. Coverage alone is not accuracy. C1 direct transfer to weekly failed; a weekly provider using the swing hierarchy requires validation against independent weekly structure labels and sufficient history. Keep the established daily source and H1 range logic as reuse candidates; integrate with exact live-broker calendar before selecting provider. Do not promote a rank or create additional thresholds without approval.

On real historical H4 observations, daily and H4 were opposed on 935/2620 both-known development and 236/495 both-known later observations. At 29 July 2024 08:00 UTC, daily UP / H4 DOWN coexist, neither overwrites the other.

### Actual tick observation
`python validate_ticks.py /path/to/reproduction_workspace` — uses the existing diagnostic archive manifest, source settings and real GBP/USD bid/ask quotes, not simulated intra-OHLC movements. December warmup; 332,584 quotes on 5–9 January 2026, 1,338,982 rows read overall. Every quote checked: no change to a confirmed structural state. H1/H4 opposed on 648 of 1,164 both-known 5M snapshots; real H1 DOWN while H4 UP at 7 January 11:00:00.038 UTC. H1 recorded 46 breaches / 45 reclaims; M5 19 /17. These observations are not trade signals or estimates of accuracy. The short warmup cannot establish weekly/daily C1 trends. The UTC quote buckets are diagnostic, actual IG calendar is still required. Price quality/gaps called out; no imputed tick path. All fixture metrics and replay outputs in validation/.

## Release boundary and remaining implementation
Reuse original source files on the *verified* server research worktree, attach actual existing D1/weekly candle availability and H1 structure/range provider, then run causal on genuinely unseen complete weekly/daily data. In particular, resolve weekly dominance and assess daily/4H/H1 quality using the owner's approved delay/miss/false-change/time-against criteria. No claim these were met. Compare C3 alternatives without selecting a better-looking retrospective result; retain C1 strong/early warning semantics. Prove expectation-versus-actual price behaviour on representative movements before rebuilding strategy interfaces. Build 2 STP and Build 3 strategy-specific restoration remain in roadmap order. Existing approval and deployment queue untouched. The intended end state is one replacement of Market Analyser, not a parallel live authority. No production deployment proposed on this evidence.
