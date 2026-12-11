# D-00 resolution — GBP/USD historical tick archive timezone

Settles the clock discrepancy flagged in
`lsr_momentum_integration_review_20261211.md` §3.1 (commit `2f1680c`).
Performed on host 161 (the host that holds the original archive).  Uses
only direct evidence: (a) the yearly vendor CSVs that feed the daily
cache, (b) known UTC economic-release times, (c) the broker's own 5-min
candles for 2026-03-23 onwards.  Candles derived from this same archive
are **not** used.

## Verdict

| year | rule the labels follow | add this to label to get real UTC |
|---|---|---|
| 2024 | **UK local − 5 h** (UTC-4 while UK on BST, UTC-5 while UK on GMT) | +4 h when UK=BST, +5 h otherwise |
| 2025 | **UK local − 5 h** (same as 2024) | +4 h when UK=BST, +5 h otherwise |
| 2026 | **fixed UTC-5** (consistent with vendor-advertised EST, confirmed by broker overlap) | +5 h |

The research applied **uniform +5 h** on every day, which:

- is correct for 2026 (all 5 dates in the 50-day sample)
- is correct for 2024/2025 days when UK was on GMT (21 of the remaining 45 dates)
- is **1 hour late** on 2024/2025 EU-summer days (24 of the 50 dates — UK on BST)

## What is where on 161

| artefact | path |
|---|---|
| yearly concatenated vendor CSVs | `/mnt/volume_lon1_1778405456698/ticks/GBPUSD_ticks_{2024,2025,2026}.csv` |
| per-day gzip stage | `/mnt/volume_lon1_1778405456698/gbpusd_ticks_upload/staging/{2024,2025,2026}/GBPUSD_<DATE>.csv.gz` |
| daily `.npy` cache (what the research reads) | `/mnt/volume_lon1_1778405456698/tick_cache_daily/GBPUSD/<DATE>.npy` (symlinked at `/opt/tradingbot/data/tick_cache_daily/GBPUSD/`) |
| broker's live 5-min candles (true UTC, 2026-01-01 onwards) | `/opt/tradingbot/data/candles/GBPUSD/<DATE>.csv` |
| fetcher that built the CSVs | `/opt/tradingbot/fetch_histdata_ticks.py` (git history: `97a77bd` → `28cb679`; commit msg: *"supports decimal output + legacy ig-points mode"*) |

The vendor's original monthly HistData ZIPs are not retained on disk.  The
earliest form present is the yearly CSV.

## Did any TZ conversion happen on 161?

**No.**  `fetch_histdata_ticks.py` reads each HistData ZIP line
`YYYYMMDD HHmmssSSS,bid,ask,volume`, reformats the datetime string in
place to `YYYY-MM-DD HH:MM:SS.sss`, and writes bid/ask verbatim
(sources: `/opt/tradingbot/fetch_histdata_ticks.py:103-150` and
`:203-228`).  No `tzinfo`, `astimezone`, `+timedelta(hours=…)` or similar
shift is applied.  Both committed versions (97a77bd, 28cb679) are byte-
equivalent for the datetime-parsing path.

The `.npy` daily cache stores timestamps as nanoseconds since epoch
interpreted as UTC.  The first tick of `2024-07-05.npy` is nanosecond
`1720137600112999936` which `pandas` prints as `2024-07-05
00:00:00.113 UTC` — byte-equal to the CSV's first label for that day
(`2024-07-05 00:00:00.113,1.27711,…`).  So the cache preserves the CSV
label bytes verbatim; it does not apply any shift of its own.

Conclusion: whatever TZ rule is observed in the yearly CSVs is the rule
of the vendor files themselves.  No transformation happened on 161.

## Evidence 1 — label at known-UTC economic-release times

US BLS data (NFP, CPI, retail-sales-equivalent) is released at 08:30 ET
local, which is 13:30 UTC in winter and 12:30 UTC in summer (US on EDT).
The release minute shows the largest 1-minute bid range across the
morning.  `evidence/physical_events_table.txt` runs this across 12
dates; condensed table below.

| date | season context | physical UTC | spike label | label − phys | fits |
|---|---|---|---|---|---|
| 2024-01-05 | winter (both) | 13:30 UTC | 08:30 | −5 h | UK-5 ≡ fixed-EST |
| 2024-03-08 | US pre-DST (both winter) | 13:30 UTC | 08:30 | −5 h | UK-5 ≡ fixed-EST |
| 2024-03-12 | **gap** (US EDT, UK GMT) | 12:30 UTC | **07:30** | −5 h | UK-5 ≡ fixed-EST |
| 2024-03-14 | **gap** | 12:30 UTC | **07:30** | −5 h | UK-5 ≡ fixed-EST |
| 2024-07-05 | **both DST** | 12:30 UTC | **08:30** | **−4 h** | **UK-5 only** |
| 2024-11-01 | gap (US EDT, UK GMT) | 12:30 UTC | 07:30 | −5 h | UK-5 ≡ fixed-EST |
| 2024-12-06 | winter | 13:30 UTC | 08:30 | −5 h | UK-5 ≡ fixed-EST |
| 2025-01-10 | winter | 13:30 UTC | 08:30 | −5 h | UK-5 ≡ fixed-EST |
| 2025-03-12 | gap | 12:30 UTC | 07:30 | −5 h | UK-5 ≡ fixed-EST |
| 2025-07-03 | **both DST** | 12:30 UTC | **08:30** | **−4 h** | **UK-5 only** |
| 2026-03-06 | winter | 13:30 UTC | 08:30 | −5 h | UK-5 ≡ fixed-EST |
| 2026-03-13 | gap | 12:30 UTC | 07:30 | −5 h | UK-5 ≡ fixed-EST |

The two **both-DST** rows (2024-07-05 and 2025-07-03) are decisive:
fixed EST would predict the spike at label 07:30; UK-5 predicts 08:30;
spike is at 08:30.  Fixed EST is ruled out for 2024-2025.

## Evidence 2 — weekly open / close labels

The FX week opens Sunday 21:00 UTC (both on DST), 22:00 UTC (both on
winter), 21:00 UTC (US on DST, UK on winter; UK chooses to anchor to
NY).  First-tick labels on Sunday openings:

| date | season context | physical open UTC | first tick label | fits |
|---|---|---|---|---|
| 2024-01-07 | both winter | 22:00 | 17:04 | both rules |
| 2024-03-17 | gap | 21:00 | 16:00 | both rules |
| 2024-06-30 | both summer | 21:00 | **17:00** | **UK-5 only** (fixed-EST predicts 16:00) |
| 2024-10-27 | UK fell-back same day | 21:00 | 16:00 | both rules |
| 2025-01-05 | both winter | 22:00 | 17:03 | both rules |
| 2025-03-16 | gap | 21:00 | 16:04 | both rules |
| 2025-06-29 | both summer | 21:00 | **17:03** | **UK-5 only** |
| 2025-10-26 | UK fell-back same day | 21:00 | 16:00 | both rules |
| 2026-01-04 | both winter | 22:00 | 17:00 | both rules |
| 2026-03-15 | gap | 21:00 | 16:04 | both rules |
| 2026-03-29 | UK sprang-forward same day | 21:00 | **17:00** | fixed-EST **with first hour missing** |

The 2024-06-30 and 2025-06-29 rows agree with Evidence 1: in the "both
summer" season, 2024 and 2025 labels follow UK-5.

The 2026-03-29 Sunday label at 17:00 for a physical 21:00 UTC open is
reconcilable with fixed UTC-5 **only if the first archive hour is
missing**.  Direct check: 2026-03-29 has zero ticks at label 16:xx
(`evidence/physical_events_table.txt`).  Independent confirmation comes
from the broker overlap (evidence 3).

## Evidence 3 — broker's own 2026 5-min candles (true UTC)

The broker feed `/opt/tradingbot/data/candles/GBPUSD/` is the production
bot's UTC-timestamped record of IG's live prices (UTM timestamps, true
UTC).  It overlaps the archive only from 2026-03-23 onwards.  Candles
built from the archive are excluded (per operator constraint).

For each row, the hypothesis is "archive bid range at `label`
corresponds to broker's bar at `broker UTC`".  `Δmid` is
`archive_mid − broker_mid` in pips.

```
date         label    broker UTC      archive bid                 broker OHLC                           Δmid     verdict
2026-03-23   10:00    15:00 UTC       [1.34403..1.34443]          (1.34430,1.34594,1.34404,1.34570)    −7.3 p   MATCH
2026-03-25   10:00    15:00 UTC       [1.33836..1.33887]          (1.33849,1.33915,1.33838,1.33891)    −0.8 p   MATCH
2026-03-26   10:00    15:00 UTC       [1.33598..1.33629]          (1.33615,1.33636,1.33570,1.33583)    +1.7 p   MATCH
2026-03-27   07:30    12:30 UTC       [1.32790..1.32813]          (1.32822,1.32824,1.32729,1.32740)    +2.7 p   MATCH  (PCE release)
2026-03-27   10:00    15:00 UTC       [1.33111..1.33149]          (1.33110,1.33180,1.33110,1.33157)    −0.6 p   MATCH
2026-03-30   10:00    14:00 UTC       [1.31813..1.31859]          (1.32285,1.32356,1.32265,1.32272)   −45.5 p   miss   ← UK-5 candidate
2026-03-30   10:00    15:00 UTC       [1.31813..1.31859]          (1.31848,1.31898,1.31814,1.31870)    −1.8 p   MATCH  ← fixed-EST candidate
2026-03-31   10:00    14:00 UTC       [1.32591..1.32638]          (1.32363,1.32403,1.32286,1.32305)   +28.1 p   miss   ← UK-5 candidate
2026-03-31   10:00    15:00 UTC       [1.32591..1.32638]          (1.32615,1.32654,1.32560,1.32573)   +1.9 p    MATCH  ← fixed-EST candidate
```

Interpretation:

- Gap-week rows (2026-03-23 to 27) match `label + 5 h = UTC`; both
  fixed-EST and UK-5 predict this (UK was still GMT).
- **Post-UK-DST rows (2026-03-30 Mon and 2026-03-31 Tue) distinguish**:
  the archive matches broker at label + 5 h (fixed-EST), not at
  label + 4 h (UK-5).

**2026 = fixed UTC-5, confirmed.**

## Why the two rules coexist

The vendor documents all HistData ticks as fixed EST (UTC-5, no DST).
The 2026 files on this host fit that documentation.  The 2024 and 2025
files do not — they fit a UK-anchored rule instead.  `fetch_histdata_ticks.py`
applies no conversion, so the UK-anchored labels on the 2024/2025 files
must have been in the HistData ZIPs for those years as distributed by
the vendor (or the vendor's download pipeline changed between the two
periods).  Either way, the empirical rule above is what the stored
bytes do, and that is what the research code sees.

## The research applied uniform +5 h

Across the 50 research dates:

```
  24 dates: 2024/2025 UK on BST  → research +5 h is 1 hour LATE vs true UTC
  21 dates: 2024/2025 UK on GMT  → research +5 h is correct
   5 dates: 2026                 → research +5 h is correct (fixed UTC-5)
```

See `evidence/dates_by_tz_bucket.txt` for the per-date classification.

## Rerun on corrected timestamps — LSR and Momentum only

Code: `port.py` from `2f1680c` (the review's attached parity port),
patched only to make the IG-spread CSV optional (lines 311-320).  No
strategy parameters, no production configuration touched.  Both
strategies run with their original parameters and their original
trade-management (I-profile 18/20/10/35).  Driver line:

    python3 port.py <tickdir> dates_50.txt {parity|true} <out.csv>

`parity` is the research as published (uniform +5 h).  `true` applies
the measured rule (+5 h for 2026 and 2024/2025 UK=GMT, +4 h for
2024/2025 UK=BST).

### 50-day totals

| strategy | parity (uniform +5 h) | true (measured rule) | Δ |
|---|---|---|---|
| LSR | 148 trades / **+742.80** | 159 trades / **+261.80** | **−481.00** |
| Momentum | 135 trades / **+348.50** | 134 trades / **+287.20** | **−61.30** |

(Parity row reproduces the published +742.80 / +348.50 figures exactly
— byte-for-byte on the per-day log.)

### Per sample

| sample | strat | parity n / pips | true n / pips | Δ |
|---|---|---|---|---|
| dev-10 | LSR | 32 / +367.50 | 31 / +221.40 | **−146.10** |
| OOS-20 | LSR | 61 / +288.80 | 72 / **−23.80** | **−312.60** |
| FRESH-20 | LSR | 55 / +86.50 | 56 / +64.20 | −22.30 |
| dev-10 | M | 35 / +269.00 | 35 / +281.80 | +12.80 |
| OOS-20 | M | 55 / +46.70 | 55 / +3.40 | −43.30 |
| FRESH-20 | M | 45 / +32.80 | 44 / +2.00 | −30.80 |

### By direction (50 days)

| strat | side | parity n / pips | true n / pips |
|---|---|---|---|
| LSR | LONG | 77 / +791.00 | 80 / +538.10 |
| LSR | SHORT | 71 / −48.20 | 79 / **−276.30** |
| M | LONG | 78 / +317.90 | 77 / +251.60 |
| M | SHORT | 57 / +30.60 | 57 / +35.60 |

LSR loses on both sides; SHORT loses more (−228.10) than LONG (−252.90
but on 3 more trades).  Momentum is net slightly worse mostly through
LONG attrition in OOS-20 and FRESH-20.  The dev-10 figure for Momentum
is unchanged in magnitude (actually slightly better at +281.8), which
is not surprising: dev-10 is in-sample and 3 of the 10 days fall in
2026 (unchanged) with the other 7 in 2025 July-October (half BST-ish).

### Per-day output

`results/parity_50.csv`, `results/true_50.csv` — one row per trade with
columns `mode,strategy,date,side,sig_ns,entry_ns,exit_ns,entry_px,exit_px,pips,reason,mfe,mae,amb`.

## Constraints honoured

- No modification to any file in `/mnt/volume_lon1_1778405456698/ticks/`
  or `/mnt/volume_lon1_1778405456698/tick_cache_daily/`.
- No strategy-parameter change.  Both detectors are the review's parity
  ports with identical defaults (LSR 30/15/4/15/0.5/1800 hours 7-18 UTC;
  Momentum entries_and_exits with 10-min cooldown, 19:55 UK deadline,
  I-profile 18/20/10/35).
- No production configuration touched.  No `.env` edits.  No service
  started or stopped.
- Rerun is on the same 50 dates (`dev-10` TEN_DAYS + `OOS-20`
  `validation_dates.txt` + `FRESH-20` `fresh_validation_dates.txt`).
- Port-code change is a single two-line patch to make the IG-spread CSV
  optional in modes that don't use it (parity and true); the lookup
  table itself is unchanged.
- No new research, no new restrictions, no parameter tuning.

## Reading

- D-00 is settled: the research clock is **wrong for 24 of the 50
  dates** (EU-summer 2024/2025 days).  The research is right for the
  other 26 dates.
- The +742.80 LSR and +348.50 Momentum reference totals depend on the
  wrong-clock reading.  With the measured rule and the same vendor
  prices the totals are +261.80 and +287.20 respectively — Momentum
  survives (−17.5 %); LSR falls by about two-thirds.
- Per the review's D-01 ("Proceed once D-00 is settled?") the next step
  is an operator decision.  This report provides the settled clock and
  the measured numbers; it does not propose a strategy change.

## Files added

```
tz_audit_d00/
├── D00_TICK_CLOCK_RESOLUTION.md       (this report)
├── port.py                             (review's port.py, 2-line patch for optional spread CSV)
├── dates_50.txt                        (the 50 research dates in order)
├── evidence/
│   ├── physical_events_table.txt      (release spikes + Sunday-open first-tick labels)
│   ├── broker_overlap_verification.txt (2026-03-23 to 31 broker OHLC vs archive bid)
│   └── dates_by_tz_bucket.txt         (per-date TZ classification across the 50 dates)
└── results/
    ├── parity_50.csv                  (uniform +5 h; reproduces +742.80 / +348.50)
    └── true_50.csv                    (measured rule; +261.80 / +287.20)
```
