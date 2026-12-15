# AN-5: ND-01 one-way trend proof, analyser-only state assessment (15 December 2026)

**Status:** read-only assessment, approved by the owner on 15 Dec 2026 (AN-5 of
`market_analyser_simplification_investigation_20261215.md`). Nothing built, merged, deployed or activated.
ND-01 stays "implemented, not deployed".

**Run.** The analyser-only state harness from the simplification investigation, on the ND-01 worktree
(`analyser-pivot-trend-20261211` `5677682`, on `810ce30`). It used production's switches, with
`ANALYSER_PIVOT_TREND=off` and `ANALYSER_TREND_PROOF_ONE_WAY` first off, then on. The span is 7 weeks, from
2 Nov to 15 Dec 13:00 UTC. The analyser code is identical to production `5b5019e`: the only difference between
the two commits is new settings sections for other components.
- Timing: the overnight slot (20:31 UTC) was brought forward to 17:15 UTC by another session's accelerated
  schedule. It ran niced 19 for about 2 minutes.
- Scripts and outputs: `~/research/analyser_simplification_20261215/an5/` on the server.

## Findings

**Parity.** With the switch off, the harness reproduces the production baseline exactly: every state share and
transition count is the same, and there are no admission differences.

**State shares, 06:00–20:30 UTC, weekdays** (percent of 5-minute slots):

| Variant | All: EM / TR | Range days: EM / TR | Trend days: EM / TR | Trend proofs | Flips |
|---|---|---|---|---|---|
| Off (= production) | 50 / 29 | 59 / 16 | 40 / 41 | 49 | 115 |
| One-way proof on | 37 / 42 | 51 / 27 | 25 / 56 | 78 | 77 |

- On trend days it lifts trend readings, as intended. For example: 10 Dec 27→47%, 23 Nov 58→82%,
  27 Nov 30→57%.
- It lifts them on range days too: 11 Dec 10→32%, 2 Nov 14→33%, 26 Nov 0→17%, 2 Dec 0→11%. Range-day trend
  readings rise from 16% to 27%.
- Range and trend days are classified in hindsight, for evaluation only, as in the investigation.

**Admission changes** (the analyser-state gate only, for the enabled candle strategies; the live trades since
2 Nov; the other entry filters are not modelled):

- Newly refused (1): 30 Nov 12:59 slow grind sell, +20.0 (closed by the bot). Off: trend down; on: consolidation.
- Newly admitted (6):

| Opened (UTC) | Strategy | Side | Result (pips) | Closed by | State off → on |
|---|---|---|---|---|---|
| 9 Nov 05:25 | slow grind | buy | +20.0 | bot | emerging up → trend up |
| 11 Nov 17:37 | slow grind | sell | −7.5 | bot | consolidation → trend down |
| 11 Nov 18:48 | EMA pullback | sell | −12.0 | bot | consolidation → trend down |
| 23 Nov 16:15 | slow grind | sell | −6.1 | owner | emerging down → trend down |
| 27 Nov 15:47 | slow grind | sell | +4.3 | owner | emerging up → trend down |
| 1 Dec 09:03 | slow grind | buy | −15.1 | bot | emerging up → trend up |

Of the 6 admitted, 2 closed in profit and 4 at a loss. The 27 Nov 15:47 sell is admitted as "trend down"
while the off variant read "emerging up".

## Conclusion and recommendation

- The one-way proof does what the recommendation asked about on trend days (10 Dec included). It does not meet
  "without new refusals": one winning slow grind is refused.
- It also reads about a quarter more range-day time as trend. That is the failure mode the analyser
  simplification work was trying to reduce.
- The admitted trades are mostly losers. This is a small sample of state-gate changes only, so it is not a
  verdict on performance.
- **Recommendation:** do not take ND-01's one-way proof forward to deployment on this evidence. Keep ND-01
  implemented and not deployed. If the owner wants the trend-proof side pursued, the live demo is the judge, and
  any trial should be observe-only first.

## Owner decision

- **AN-5-D1.** Keep ND-01 as "implemented, not deployed" (recommended), or ask for a further design of the
  trend-proof side.
