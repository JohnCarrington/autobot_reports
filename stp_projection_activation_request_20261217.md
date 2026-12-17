# STP projection R1–R6: activation request (17 Dec 2026)

**Owner, 17 Dec:** "Prepare the activation request as soon as the functional acceptance criteria are satisfied. Do not impose an artificial delay until tomorrow if everything is ready today."

They are satisfied. **Nothing is deployed or switched on.** This asks for approval.

## 1. The build

- **`411f1b7`** = production `a81e9ce` plus the STP projection R1–R6 only. It implements:
  - design 082760d A–I;
  - the R6 q90 clarification;
  - the S1 swing-flip correction, which applies everywhere (owner, 17 Dec: "option A");
  - production stored candle history only (owner, 17 Dec: "option A").
- **Full suite at commit:** 4128 passed, 6 skipped (17 Dec 11:54 UTC).

## 2. Functional acceptance (design 082760d §3; no profitability condition)

| # | Criterion | Result |
|---|---|---|
| 1 | Switch-off identity against `a81e9ce` | **Identical.** Production's switch settings with every projection switch off, replayed offline over the three Stage 1 reference weeks (15–20 Nov, 6–11 Dec, 13–15 Dec). Trades (88, 82, 22), issued plans (76, 76, 20) and zone-entry events (1222, 997, 253) match `a81e9ce` exactly (`research/stp_projection_parity_20261217/parity.txt`). Unit tests also check each switch alone. |
| 2 | Equivalence | **0 mismatches.** TD port: 30,258 events against the frozen reference. S1 and Fibonacci: 238 swing and 113 level records against the live recorder, 6–16 Dec. Trees: bit-identical to scikit-learn. Reversal model: 91 records end to end (`research/stp_projection/EQUIVALENCE.md` in the build). |
| 3 | Causality | Closed candles only. One-candle look-ahead trap test passes. |
| 4 | Mechanics | Tests cover: <br>• R1 thirds, break-even at PI, protection after an hourly close; every step once across restarts; broker size rounding <br>• R2 C1–C3 refusals and C4-b <br>• R3 routes behind their switches <br>• R5 shared ranking both ways <br>• R6 ranks and the q90 rule |
| 5 | Golden cases | Pass, including 1 Dec 1600-83 and the C4-b case: 6 and 15 pips → £4/pt at the same money risk. |
| 6 | Boundary, settings, matrix and documentation tests | Pass. |
| 7 | Full suite | Pass (above). |

## 3. What would be switched on

Six switches, each `on` in `.env`:

| Switch | Use (082760d) |
|---|---|
| `STP_PROJECTED_INTERMEDIATE` | R1: thirds at PI / primary / extended; break-even at PI; protection after an hourly close beyond PI |
| `STP_TDST_STOP` | R2-b: invalidation moves to TDST, controls C1–C3, **C4-b constant money risk** |
| `STP_DEMARK_EVIDENCE` | R3-1: DeMark evidence through R5 zones |
| `STP_DEMARK_RISK_EXIT` | R3-4: an hourly close beyond the DeMark risk level closes the trade |
| `STP_PROJECTION_ZONES` | R5: projection zones in the one shared ranking (F7-c0) |
| `STP_PROJECTED_DESTINATIONS` | R6 (R4 folded in): credibility rank, then distance; corrective plans within q90 first |

- **Stay off:** `STP_DEMARK_CORRECTIVE_AUTHORISATION` (R3-2) and `STP_DEMARK_TURN_CONFIRMATION` (R3-3). Q2 is undecided.
- **Stake, unchanged (owner, 17 Dec):** £10/pt, `min_stake_gbp_per_pip = 0.5`, `stake_step_gbp_per_pip = 0.01`. The broker's DEMO minimum (0.03 £/pt, read 17 Dec) is recorded for information.

## 4. Deployment steps (on approval)

1. Tag `pre-deploy-stp-projection-20261217` at `a81e9ce` (undo point).
2. Back up `.env`.
3. Detach `/opt/autobot` at `411f1b7`.
4. Append the six lines to `.env`.
5. **Owner restart** of `autobot-prices` from your terminal.
6. Health checks; the first projection records on the STP tab.

**Undo:** switch the six off and restart (identical to production, criterion 1), or check out the tag.

Not included, as separate builds:
- the immediate EMA21 cancel and EMA Pullback intrabar;
- Q4-B (frozen reclaim edge, `stp-q4b-on-projection-20261217`, suite queued);
- Q1 (awaits your decision).

## 5. One reading to confirm (it does not block activation)

- **The case:** the 08:35 SELL this morning (`stp_sell_0835_findings_20261217.md`). The latest reversal-extent model was for the **up** leg (q90 12818.8).
- **What the build does:** it uses the latest model, whichever leg it describes (`planner/projection/stp.py:161-170`).
  - A q90 from the other leg always lies behind the price. A SELL plan's destinations are all below an up-leg q90, and a BUY plan's all above a down-leg q90.
  - So it marks **every** destination "beyond q90". The order then falls back to credibility rank and distance, exactly as if the q90 rule did not apply.
  - **Trading is unaffected.** Only the record's `beyond_reversal_q90` labels are misleading in that case.
- **Options:**
  - **(a) Confirm the reading** that the q90 applies only when the model describes the corrective move the plan anticipates. A small record-only follow-up would then skip the q90 and its labels otherwise. Decisions are unchanged. Recommended: it follows "The q90 estimate is contextual to the anticipated corrective movement".
  - **(b)** Keep it as built.

## 6. Not a condition

The projection validation (V) and its held-back test are research. Under 082760d §3, activation has no profitability condition. The held-back test stays untouched until its verification passes.

## Decisions requested

1. Approve deployment of `411f1b7` with the six switches on, by the steps in section 4.
2. R6 reading: (a) or (b). Either way, activation can proceed.
