# D-00 follow-up — reproducing +742.80 / +348.50 on corrected timestamps

Supersedes nothing.  D-00 (TZ) is settled; this report answers the
follow-up: *keep the corrected timestamps and the original strategies,
and adjust the trading hours / session locks / closing deadlines to
reproduce the actual market hours the original profitable research
effectively traded on.*  Preserve price precision, parameters and trade
management.

## What the research actually traded

The research applied uniform **+5 h** to the archive on every day.  The
settled clock (D-00) shows the archive follows UK local −5 h in 2024-25
and fixed UTC-5 in 2026.  So on 2024/2025 UK=BST days the research's
tick stream was 1 h ahead of true UTC; on the other 26 dates the
stream was correct.

LSR and Momentum have different gate shapes, but both suffered the same
labelling error.  On a BST day (true shift = +4 h, research applied +5
h → research's "UTC" = real UTC + 1 h) the effective market-hour window
seen by each strategy was:

| strategy | gate in code | research-UTC window | **real-UTC window on BST days** | real-UTC window on GMT / 2026 days |
|---|---|---|---|---|
| LSR | `hours_start=7, hours_end=18` on UTC hour of the tick | 07:00–18:00 "UTC" | **06:00–17:00 UTC** | 07:00–18:00 UTC |
| Momentum session start | `uk_ns(d, 6)` | 06:00 UK | **04:00 UTC = 05:00 UK (BST)** | 06:00 UK (GMT) |
| Momentum deadline | `uk_ns(d, 20) − 5 min` | 19:55 UK | **17:55 UTC = 18:55 UK (BST)** | 19:55 UK (GMT) |

In UK wall-clock terms: LSR always ran 07:00–18:00 UK wall-clock; on
BST days Momentum effectively ran **05:00–18:55 UK local** instead of
the declared 06:00–19:55 UK — an hour earlier at both ends.

## The reproduction rule

On corrected (true-UTC) timestamps, shift the gates earlier by
`(5 − true_shift_h)` on each date — 1 h on 2024/2025 BST days, 0 h
elsewhere:

```python
shift_h = 5 - true_shift_h(d)              # 1 on 2024/25 BST, 0 otherwise
s_ns = uk_ns(d, 6 - shift_h)               # Momentum session start
e_ns = uk_ns(d, 20 - shift_h)              # Momentum session end anchor
dl   = e_ns - 5 * 60 * NS                  # 5-minute pre-close deadline
lsr_signals(..., hours_start=7 - shift_h,  # LSR UTC-hour gate
                 hours_end=18   - shift_h)
```

This is the only change relative to the D-00 `true` rerun.  Price
precision (f32, as in parity), LSR and Momentum parameters, I-profile
trade management, 10-minute Momentum cooldown — all unchanged.

## Results (recovered = corrected TZ + shifted market hours)

Driver:

```
python3 port.py <tickdir> dates_50.txt recovered results/recovered_50.csv
```

### 50-day totals vs original benchmarks

| strategy | parity (research, uniform +5 h) | **recovered** (corrected TZ + shifted hours) | Δ vs benchmark |
|---|---|---|---|
| LSR | 148 trades / **+742.80 pips** | 148 trades / **+742.80 pips** | **0.00** |
| Momentum | 135 trades / **+348.50 pips** | 135 trades / **+348.50 pips** | **0.00** |

Both benchmarks reproduced exactly.

### Per sample

| sample | LSR parity | LSR recovered | M parity | M recovered |
|---|---|---|---|---|
| dev-10 | 32 / +367.50 | **32 / +367.50** | 35 / +269.00 | **35 / +269.00** |
| OOS-20 | 61 / +288.80 | **61 / +288.80** | 55 / +46.70 | **55 / +46.70** |
| FRESH-20 | 55 / +86.50 | **55 / +86.50** | 45 / +32.80 | **45 / +32.80** |
| 50-day | 148 / +742.80 | **148 / +742.80** | 135 / +348.50 | **135 / +348.50** |

### By direction (50 days)

| strat | side | parity n / pips | recovered n / pips |
|---|---|---|---|
| LSR | LONG | 77 / +791.00 | **77 / +791.00** |
| LSR | SHORT | 71 / −48.20 | **71 / −48.20** |
| M | LONG | 78 / +317.90 | **78 / +317.90** |
| M | SHORT | 57 / +30.60 | **57 / +30.60** |

### Trade-by-trade identity

Normalising the parity `sig_ns` to physical real-UTC (subtracting
`(5 − true_shift_h) × 3600s`) and comparing against recovered `sig_ns`:
**283/283 trades identical** on `(strategy, date, side, physical-UTC
signal instant, pips, reason)`.  See the inline check in
`scripts/parity_vs_recovered_check.py`.

This confirms recovered is byte-equivalent to parity, differing only in
how the same physical instants are labelled.

## Why this is the correct interpretation of the original research

The research's +742.80 / +348.50 numbers come from a strategy pipeline
that saw ticks shifted by +5 h relative to the archive's own labels.
Whether we call those tick labels "UTC" or "UK wall-clock" does not
change what the strategies actually did.  What they actually did was:

- LSR: trade during 07:00–18:00 **UK wall-clock time** on every day.
- Momentum: open the session at 06:00 UK wall-clock, close 5 min
  before 20:00 UK wall-clock — except on BST days where the UK anchor
  itself was fetched against a mis-labelled timestamp and the window
  slid an hour earlier (05:00–18:55 UK wall-clock).

Point by point, those are exactly the effective windows the
recovered-mode run restores on the corrected (true-UTC) tick stream.

The D-00 `true` mode, by contrast, kept the hour constants fixed
(`hours_start=7, hours_end=18`, `uk_ns(d, 6)`, `uk_ns(d, 20)`) and
simply fed correct timestamps in.  That makes the strategies trade
**one hour later in UK wall-clock on BST days** than the research
actually traded — which is a different experiment, not the research's
real behaviour.  The −481 p LSR and −61 p Momentum deltas reported
under D-00 belong to that different experiment.

## Constraints honoured

- No modification to the tick archive, the `.npy` daily cache, or any
  file under `/mnt/volume_lon1_1778405456698/`.
- Corrected timestamps retained (convention='true' inside the port).
- LSR parameters unchanged: `compress_min=30, compress_rng_pip=15,
  retreat_pip=4, watch_min=15, touch_tol_pip=0.5, cooldown_s=1800`
  and I-profile trade management `init_sl=18, protect_at=20,
  protect_lock=10, trail_pip=35`.
- Momentum parameters unchanged: 30-pip trigger, 60-min window, 30-min
  lock, 10-minute cooldown, non-latching ratchet (`R=30→10 at +20 p`).
- Price precision unchanged: f32 (same as parity).
- Strategy code unchanged.  Only driver constants (hour limits and
  session anchors) differ per date by `(5 − true_shift_h)`, which is 0
  on 26 of the 50 dates and 1 on the other 24 (2024/2025 UK=BST).
- No new restrictions, no new research, no parameter tuning.
- No production configuration touched.

## Files

```
tz_audit_d00/
├── D00_MARKET_HOURS_RECOVERED.md      (this report)
├── port.py                            (adds mode='recovered'; from upstream bed0597 + run_lsr signature)
├── results/
│   └── recovered_50.csv               (per-trade; byte-matches parity_50.csv after TZ normalisation)
└── scripts/
    └── parity_vs_recovered_check.py   (TZ-normalised identity verifier)
```
