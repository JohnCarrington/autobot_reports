# 18 Dec 2026 follow-up investigations R2–R5: summary and decisions for the owner

**What the owner asked for (18 Dec):**
- R2 portfolio coordination;
- R3 architectural coherence;
- R4 STP opposing zones;
- R5 trade management;
- verify the UK retail sales classification;
- update the matrix.

**Constraints observed:**
- All work is read-only or design-only.
- No implementation, filters, configuration changes or profitability replays.
- The approved build queue was not touched.

**Reports:**

| Item | Report |
|---|---|
| R2 | `r2_portfolio_coordination_design_20261218.md` |
| R3 | `r3_architectural_coherence_20261218.md` |
| R4 | `r4_stp_opposing_zone_20261218.md` |
| R5 | `r5_trade_management_20261218.md` |
| Retail sales | `news_classification_uk_retail_sales_20261218.md` |
| Matrix | `autobot_functional_configuration_matrix.md`, reconciled to production `efc7754` / PID 88452 |
| Starting point | the day report, `day_investigation_20261218.md` |

## Findings in one line each

- **R2: same-movement exposure is routine.**
  - 48 of 99 live trades since 9 Dec opened while another strategy already held the same direction.
  - Stacked trades are no worse one by one; they fail together.
  - Today: six sells at once and £1,180 at risk to their stops.
  - Nothing measures combined risk. The total-risk cap is set so it is never reached.
- **R3: the three components mostly have clear, approved roles, by timeframe and by user.** The conflicts come from three places:
  - **Routing:** the regime's arrival and rejection facts are computed and recorded on every idea, but never reach breakout, slow grind, LSR or Momentum.
  - **Two regime self-contradictions:**
    - a destination high already rejected at 07:20 was counted as a "higher high" at 09:55;
    - two-close breaks of a swing level inside a Major zone caused six flips.
  - **The analyser's one-leg trend proof.**
  - The existing architecture coherence branch would fix none of these. It works only by making STP an authority over other strategies, which the owner has ruled out.
- **R4: STP's opposing plans on one zone are approved behaviour (OD-33), but the selector OD-33 relied on is gone.**
  - That selector was a strategy confirmation. STP has had none since zone entry on 14 Dec.
  - Which side trades is now decided by spread suspension, by "already open", and by the one-trade-each-way rule.
  - Since 14 Dec there have been 13 overlapping pairs. STP held a BUY and a SELL on the same zone at once four times.
  - Every side that entered more than 8 pips from its own edge lost: 185, 190 and 198. This is too few cases to prove a rule.
  - 201 #t2 followed the visit rules; plans have no age limit.
  - No code defect was found.
- **R5: Momentum and LSR held for hours by design, not by defect.**
  - Their exits are fixed pip distances. Live hold times match the approved research (median holds of 166 and 74 minutes, against 146 and 106 in the research), and that research depends on the long holds.
  - STP management follows its rules but uses only the four levels frozen in its plan at entry. It ignores later opposite STP zones.
  - It has no step when the intermediate equals the primary: #12 fell 1.3 pips short of an 18.2-pip break-even.
- **Retail sales: correctly classified by the approved rules.**
  - The calendar's "high" only admits a release to AutoBot's table, which places retail sales as medium (the owner's 161 table).
  - AutoBot's approved design ignores medium releases. On AutoBot 161, medium caused a blackout.
  - Three options for the owner: keep, re-tier GBP retail sales as big, or restore the medium blackout.
- **Record point (R2):** the bot's trade records total −£1,487.50 for today, against the broker's −£1,358.50. The difference is #15's half close (+£129): it is booked by the broker but has no "closed" event until the rest closes. The broker figure is the right one, and is the one the day report uses.

## Decisions requested (nothing is built or changed until approved)

| # | Recommendation | Changes an approved rule? |
|---|---|---|
| R2-1 | Approve **recording only**, with no trading effect: each trade's movement key (regime journey event, or STP zone visit) and the combined risk-to-stops ladder | No |
| R2-2 | After R3: design the movement-level allocation. Combined stop risk per movement stays within one strategy's stop at the current stake. When ideas compete, the better-placed one wins on room and on distance already travelled, not on arrival order. Plus "no repeat of a view that has already failed" as the daily stop, with the owner choosing any count or money cap. Six open questions in R2 §8 | New design |
| R3-1 | Design study O-1: the regime's location facts reach every strategy that opens trades (open question: the tick strategies too?) | Yes. It narrows the P-TREND-IND exemption and the tick strategies' independence |
| R3-2 | Design study O-2: regime self-consistency. A rejected destination high is not a higher high until it is broken again; swing levels inside a Major zone are not broken by two 5-minute closes alone | Yes. Reopens the 6 Dec two-closes decision for in-zone levels |
| R3-3 | Record the architecture coherence branch (`a038d84`+) as superseded. Its useful ideas are already live in the regime layer | Formal status change |
| R4-1 | Option O2: when an opposite STP plan shares the zone, each side enters only near its own edge. Width open: 3 pips, or the near half of the zone | **Yes. Needs the owner's agreement (OD-33 / zone-entry rules)** |
| R4-2 | Decide separately, after R3: may STP open a plan into its own open trade's remaining target path (O4)? Should a re-plan that turns an open trade's zone into an opposing pair be alerted? | Yes |
| R5-1 | Option S2: when the intermediate equals the primary, use an existing structural level, the zone's far edge, as STP's break-even step | **Yes. Amends D-5/D-6** |
| R5-2 | Option S1, after R4: a later opposite STP zone becomes a management step for an open STP trade | Yes |
| R5-3 | Keep Momentum and LSR exits as researched (T0) until R3 settles which levels they may use. T1, a protection step at structural levels, would reopen D-17/D-19 and has not been researched | No, for now |
| N-1 | UK retail sales: keep, re-tier as big for GBP, or restore 161's medium-tier blackout | Options 2 and 3 do |

**Suggested order:**
1. R2-1 and R3-3 (no trading change).
2. R5-1 and R4-1 (small, contained rule changes, if agreed).
3. Then the R3 design studies, which R2-2, R4-2, R5-2 and R5-3 depend on.
