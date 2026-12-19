# Williams swing references for AutoBot — comparison and integration recommendation

19 December 2026 | Research only; no strategy, account, production or deployment changes.

Companion to [movement-led architecture implementation brief](movement_led_architecture_implementation_brief_20261219.md). Treat recognition and trading separately. This extends the already approved research direction; it does not supersede any approved STP/EMA, market-context, management, entry or risk decision.

## Finding

**Keep the existing structural reference machinery. Add a timeframe-aware Williams swing observation to the isolated research layer, and use W1 as an early reference with subsequent rank promotions, not W2/W3 as additional permission or confirmation requirements.** W1 often identifies the same H1/H4 turning point earlier, whereas W2/W3 typically confirm substantially later. Both existing H4 swings and Williams W1/W2 eventually contain all 19 retrospectively selected H4 extremes across the supplied windows. Neither is demonstrated to be a better directional authority, nor does a shared swing prove that the next movement is a profitable or reliably tradeable reversal.

The standalone C1 dominant-trend engine is useful for F1/F2 evidence, protected origin and restoration semantics; its 14.7–18.3 calendar-day median dominant confirmation delay and 60–68% reference direction agreement make it unsuitable as a mandatory intraday authorisation. Do not import the long-term trading strategy or its rejected profitability results. Do not replace or re-run the failed frozen A/B/C directional comparison as though this were a pass.

## Comparison

Compared the original turning-level rule in `levels/rules.py` and known-time rule in `planner/structure.py` from accessible AutoBot ancestor **a81e9ce** (H4 3/40/6, H1 3/20/6, D1 3/110/6, paralleled by the server audit at efc7754) to the supplied mother-bar Williams hierarchy. All use the same input prices; keep early W1 identity distinct from later promotion. The existing rule was invoked directly from the archived source; the planner's known-time formula was reproduced as later of the third right candle and first qualifying excursion, within six. No settings or thresholds were tuned. Matching means exact candle identity and side, not matching a nearby price after the fact.

The current live efc7754 commit was not accessible through GitHub. The numbers match the published structural audit; the server agent must verify exact deployed provider and timing before integration.

| Input | Existing swing count | W1 count | Exact shared W1 | Shared known earlier by W1 | Median shared W1 lead | Existing-only / W1-only |
|---|---:|---:|---:|---:|---|---:|
| H4 Jan 2024–Feb 2026 (3,472 bars) | 663 | 980 | 556 | 454 | 8 hours | 107 / 424 |
| H4 Mar–Oct 2026 (813 bars) | 140 | 212 | 114 | 94 | 8 hours | 26 / 98 |
| H1 archived bid tick data (438 bars) | 82 | 137 | 75 | 70 | 2 hours | 7 / 62 |
| D1 UTC diagnostic aggregation, development (676 bars) | 115 | 186 | 107 | 88 | 2 days | 8 / 79 |
| D1 UTC diagnostic aggregation, later (160 bars) | 23 | 49 | 21 | 19 | 2 days | 2 / 28 |

H4 combined: 548 of 670 shared W1 swings known earlier (81.8%), 61 same time and 61 later. All 19 selected historical reference extremes eventually receive an original H4 swing, W1 and W2. W3 is known for only 16 of 19 by the archive ends. This is not an independent accuracy test. The extra W1 swings are not classified as false or useful by this count; their downstream relevance remains to be shown. The previous H4 confirmed levels must not be dropped, especially the 133 existing-only swing identities.

### Time to confirm each Williams rank

Medians below are calendar time from formation; these are nested counts, not additional independent swings.

| Input | W1 (count / median delay) | W2 | W3 |
|---|---|---|---|
| H4 development | 980 / 4h | 269 / 32h | 68 / 164h |
| H4 later | 212 / 4h | 59 / 40h | 11 / 200h |
| H1 archive | 137 / 1h | 36 / 8h | 9 / 41h |
| M5 archive (5,222 bars) | 1,636 / 5m | 402 / 30m | 99 / 155m |
| D1 development | 186 / 1d | 48 / 8d | 11 / 42d |
| D1 later | 49 / 1d | 11 / 11d | 3 / 32d |
| Weekly development (112 bars) | 42 / 7d | 8 / 35d | 2 / 189d |
| Weekly later (27 bars) | 11 / 7d | 2 / 35d | 0 / unavailable |

In the H4 samples, 288 of 312 shared W2 ranks were known later than the original swing rule. All 77 shared W3 ranks were later. At H1, 29 of 34 shared W2 ranks and all nine shared W3 ranks were later. No approved M5 or weekly baseline swing rule was available. These are reasons to treat a confirmed W1 as an immediate local reference and later promotions as significance context, not to wait for an advanced rank before recognizing local movement.

Data provenance: H4 development/later inputs from the saved C1 fixture package, derived from historical source JohnCarrington/autobot_reports bfe8713c131d68acd5e7e89870cd5e324bcb4a6c. The blocks are independently initialized over gaps; no synthetic candles. The archive contains incomplete H4 observations (235/3,472 and 116/813 have fewer than 48 M5 components, including session-edge stubs). D1/weekly rows were formed by UTC H4 aggregation, not actual AutoBot UK-midnight/DST daily/weekly calendars; they are exploratory only and final still-open bins omitted. The H1/M5 inputs come from the 1,338,982 real archived bid/ask ticks already used for the native strategy diagnostics (14 Dec 2025–9 Jan 2026, verified hashes, existing 2025 timestamp offset and market-hours convention). The H1/M5 comparison uses bid OHLC and assumed bar-end availability, not an exact historical service-arrival reconstruction. The earlier study's longer-term bars are single-price, not necessarily broker bid. Prices compared in same units within each series. No claim of future performance or actual fills.

## Reusable component delivered

[Research swing ledger](h4_research_review/comparison/swing_ledger.py), [test suite](h4_research_review/comparison/test_swing_ledger.py), [comparison runner](h4_research_review/comparison/compare.py), and [complete numeric results](h4_research_review/comparison/comparison.json).

The new standard-library `SwingLedger` is a direct extraction of C1's strict mother-bar W1/W2/W3 classification and promotion logic, not a new state classifier. A caller creates one instance per timeframe, feeds fully completed candles in order and includes the actual `known_at` availability timestamp. Formations have stable (timeframe, high/low, candle-end) identity and price. A promotion supplies rank and confirming neighbours; existing observations are never rewritten. `references_asof` returns only the highest rank knowable at a chosen time. Identical duplicate is a no-op; conflicting duplicates/out-of-order input fail; equal boundaries retained and contained bars do not create independent swings. Explicit delayed availability is tested. It does not choose direction, judge exhaustion, identify range state, select a destination, authorise a trade or force W3. No automatic gap, retention, price-quality, bar construction or persistence policy has been invented. These remain the responsibility of the existing adapter and documented source.

Local verification:
- Six tests pass. All 1,599 H4 rank promotions (formation, side, price, rank, confirmation and neighbours) exactly match the original deterministic C1 fixtures.
- Live incremental observer matches independent batch hierarchy on all eight test series (two H4, two UTC daily, two UTC weekly, H1 and M5).
- 31 Williams prefix checks and 20 existing-rule prefix checks passed. One quarter-prefix of the short later weekly series had fewer than ten bars and was skipped. The existing known-time comparator agrees across each applicable tested prefix.
- Prior C1's full 17 unit tests and 4,285-candle parity/65 restart checks passed separately.
- No orders, strategy replays, P&L or production settings changes.

Reproduction files refer to the original local research layout relative to repository root: C1 and Williams hierarchy ZIP contents under `h4_research_review/`; accessible ancestor source under `contextual_diagnostic_source/`; tick archives under `strategy_warm_archive/` and `strategy_tick_diagnostic_data/`, per that diagnostic's manifest. Those historical archives are not copied into this report's Git directory. To run just the four standalone behavioural tests, use `python -m unittest test_swing_ledger.Tests.test_containment_equal_boundary_and_delayed_known test_swing_ledger.Tests.test_w2_promotion_immutable_identity test_swing_ledger.Tests.test_idempotency_and_order test_swing_ledger.Tests.test_bad_bars` in the comparison directory. For the complete six-test comparison use the source/fixture data already held in the research workspace; the server will instead exercise the adapter on its real stored candles with exact provider timing.

## Integration into ongoing research — next action

1. **Structural context:** Use the isolated worktree described in the movement-led brief. Inspect existing completed weekly, daily, H4, H1 and M5 provider boundary/availability/continuity rules first; instantiate the generic observer on each. If historical context is insufficient, explicitly show unresolved instead of fabricating W2/W3. Keep original confirmed swings, zones, pivots, protected references, invalidation and state exactly as today; expose Williams formations and rank promotions beside them as shared facts in the research instance. Align identity with AutoBot's start/end timestamps and price convention; avoid duplicate identity if the same physical swing is supplied by both providers. A rank promotion changes significance, not physical identity or order entitlement.
2. **Price watcher:** use the selected movement's actual local/parent references. At a raw tick, note breach, reclaim, extension and failure against the known reference, with executable bid/ask separate from structural chart price. A lower-timeframe move/turn may be tradeable while the weekly/daily trend continues. Do not select the nearest swing blindly or count every recross as a new movement. Existing reference facts and hypothesis lineage determine which swing is relevant, not rank alone. No universal waiting period, rank veto, freshness threshold, score or permanent shadow service.
3. **F1/F2 and restoration:** reuse the existing H4 C1 evidence records in the research path, not its continuous UP/DOWN output as a trade gate. F1 is developing opposing structure, F2 stronger follow-through, and origin invalidation can invalidate the new hypothesis and restore the previous one. A local intraday hypothesis can have different valid evidence from a dominant trend turn; don't wait for H4 F2 to validate an H1/M5 reversal. C1 has no separate RANGE or exhaustion state. Its direct weekly/daily/H1/M5 F1/F2 application has not been tested or approved; only the swing ledger was compared across horizons. Do not infer exhaustion or reversal from a higher swing rank alone.
4. **Functional demonstration:** trace a healthy correction/resumption, failed extension, actual reversal, range edge rotation and news impulse vs genuine trend from context through watcher validation. Compare existing vs new reference availability, which hypothesis it supports/contradicts and time/pips already travelled, missed and false validations. Work first on existing diagnostic cases, then frozen unseen test; measure actual relevance, not just how early a pivot is detected. Confirm gap/weekend/rollover, true candle availability and duplicate handling with the exact production provider. No production connection. Do not begin redesign or replacement of the individual strategy rules until movement-validation behaviour is demonstrated and the specific change is approved.

The intended effect is earlier meaningful local structural references underneath persistent higher-timeframe context. This is a tested **observation component**, not validation of the completed movement-led trading architecture. News links from the independent research remain explanatory annotations only (retrospective association, no new news filter). Existing STP sequential / EMA builds and all order/account protections stay untouched.
