# Trend strategies and the Market Intelligence programme: minimum corrective changes (for approval)

9 December 2026. Owner's brief: protect trend trading, particularly slow grind. Exempt the trend-continuation strategies from the Phase 4 and Phase 6 admission restrictions. Keep their own entry rules and the account-wide safety controls, STP Structural's independence and the range improvements. Explain the 5-minute state refusals, and say whether slow grind's own method is sufficient. List the management rules that could interfere. Nothing has been built or changed; development stays frozen until you approve. There is no profitability backtesting. The 5-minute state was re-run on the stored candles only to show which condition failed on each named candle, and it reproduces every live state change.

Code reviewed: production `f01367a` — `strategies/common.py`, `analyser/regime.py`, `analyser/states.py`, `strategies/slow_grind/strategy.py`, `trade_manager/manager.py`, `trading/engine.py`.

## 1. Where the programme touches trend trades today

Searching every production use of the programme's switches gives exactly two routes to slow grind, EMA pullback, breakout and Asian range breakout (`CONTINUATION_STRATEGIES`).

| Route | Code | What it does to a trend strategy |
|---|---|---|
| Admission | `allowed()` → `range_admission()` → `regime_admission()` → `analyser.regime.admission()` | **A-1** RANGING: "moves within the range are not a trend". **A-3** AT BARRIER / REVERSAL RISK with the journey: "continuation waits until the journey continues through". Phase 6 **X-1**: the same at the 4-hour journey's destination. |
| Management | `engine` → `trade_premise()` → `analyser.regime.premise()` and `h4_premise()`; then `manager.on_structure()` each candle | A journey premise (or a turn premise when it trades against an AT BARRIER journey). The structural half close, break-even and full closes are listed in §5. |

The other programme parts never touch trend strategies:
- **RT-1** (`range_regime_decides`) applies only to `REJECTION_STRATEGIES`.
- **RT-3** (`reach_override`) returns None for the continuation group.
- **RT-2** is the range trade's own entry.

## 2. Minimum change C-1 (proposed)

One file of behaviour, `strategies/common.py`, with the same pattern as P-STP-IND:

1. `regime_admission()`: for a strategy in `CONTINUATION_STRATEGIES`, return `(None, "not applied: trend continuation strategies are exempt from regime admission (owner, 9 December 2026)")` before any rule. This removes A-1, A-3 and X-1 for them. The text goes into the idea's steps, as STP's "not applied" does.
2. `trade_premise()`: return None for a strategy in `CONTINUATION_STRATEGIES`. The trade then has no premise, so Phases 5 and 6 never manage it. It keeps its existing exits: its own stop and take profit, profit lock, trail, the EMA pullback TP100 lock, the 20:30 close and the news handling.

**Unchanged:**
- `analyser/regime.py`, all of RT-1 to RT-3 (rejection strategies only), and the rejection strategies' admission and management;
- STP Structural (`INDEPENDENT_OF_MARKET_INTELLIGENCE`);
- the 5-minute state table, the direction rule and every strategy's own entry rules;
- the order sender, the trading hours, the risk and news controls and the trade limits;
- the engine and the trade manager;
- the saved trade state: a trade with no premise is saved exactly as before;
- the Market Context itself, which is still computed and recorded.

**Documents:**
- comments in `config/switches.py`;
- `docs/SETTINGS.md` and `docs/ANALYSER.md`;
- the decision register: a new entry, P-TREND-IND, superseding P4-D1 and the Phase 5/6 premise rules for the continuation group only.

**Tests:**
- Technical: every regime × every trend strategy × all programme and RT switches on → never refused and no premise. The rejection strategies give byte-identical answers to today. STP is unchanged.
- Functional, on real candles: the 8 Dec ideas the programme refused (12:30 slow grind sell, 14:30 breakout buy, 19:20 breakout and EMA pullback buys) are no longer refused by the programme. Any other existing check still applies.
- Existing tests that assert a trend strategy refused through `strategies/common.py` are amended. Each amendment is documented against this decision. Tests of `analyser/regime.py` itself stay as they are, because that module does not change.
- The full suite runs before any deployment request.

**Switch:** I recommend none, as with P-STP-IND, with rollback by tag. Alternatively it can sit behind its own switch (for example `TREND_STRATEGIES_INDEPENDENT`, off if left out), so you can turn it off without a code rollback. That is one more `.env` line and a test that "off" equals today.

**What the change would have done on 8 December** (the facts, from the review):

| Idea | What followed |
|---|---|
| 12:30 slow grind sell 12979.1 | −12 first (13:05) |
| 14:30 breakout buy 13000.3 | −12 first (15:00) |
| 19:20 breakout buy 13014.4 | about 0 by 20:30 |
| 19:20 EMA pullback buy 13016.1 | about 0 by 20:30 |

In that market, then, the exemption would have let through two trades that went to their stops. This is one day, and it is not a reason in either direction. It is stated so the decision is made on the facts.

**What C-1 does not fix:** the programme refused only 1 of the 16 slow grind ideas on its own. The other 15 were refused by the 5-minute state (§3). C-1 alone would not have freed slow grind on 8 December.

## 3. Why the 5-minute state refused 15 of the 16 slow grind ideas

**The rule.** Slow grind's permission is `ALLOWED_IN[SLOW_GRIND] = {TREND: "trend"}`: the 5-minute state must be **trend**, in the trade's direction. You set this on 8 November ("trend only"). "Emerging trend", consolidation and ranging all refuse it. (EMA pullback and breakout are also allowed in an emerging trend in their direction.)

**How "emerging" becomes "trend"** (`analyser/states.py`, `proof()`). All of the following must hold on the same candle:
1. a new high (for an up trend);
2. a failed bounce on an earlier candle since the last new high;
3. the candle reaches the upper Bollinger band;
4. the 7/13/21 EMAs stacked up for at least 3 candles;
5. a close above the 7, 13, 21 and 100 EMAs;
6. the upper band rising at least 0.5 pips a candle (`flat_max_pips_per_candle`), which is 6 pips an hour.

**What happened** (re-run of the 5-minute state on the stored candles; it reproduces every live state change):

| Emerging-up spell | Candles | Which condition failed | How it ended |
|---|---|---|---|
| 8 Dec 14:25–14:40 | 14:30, 14:35 | (2) no failed bounce yet; all else held (band slope 0.58, 0.82) | 14:40 a level rejection against it → emerging **down** |
| 16:45–18:15 | 16:50, 16:55 | (3) not on the band: the 15:00 rally had widened the bands to 32–34 pips; (2) no failed bounce | |
| | **17:20** | **Only (6)**: the upper band was falling at −0.99 pips/candle as the bands contracted after the rally. Every other condition held. | |
| | 17:25–17:35 | (2), because the new high resets the failed bounce; (6) the band still falling (−1.00 to −0.51) | |
| | 17:40–18:15 | no new high; band slope 0.01–0.19 | 18:15 "settled into consolidation" (bands 8.2 pips) |
| 19:15–19:30 | 19:20 | (2); (6) slope 0.27 | 19:30 rejection against → emerging down |
| 9 Dec 02:15–02:25 | 02:20 | no new high; (6) 0.29 | 02:25 rejection against → emerging down |
| 03:00–03:10 | 03:05 | (2); (6) 0.31 | 03:10 cancelled: 2 closes back inside the bands |

**Outside those spells,** the state was consolidation (narrow bands, 7–10 pips), ranging, or emerging **down**. The emerging-down spells came from strong-level rejections at the R1 zone 13010–13020. Price spent about 2¼ of the 15 hours in emerging up, and never reached trend up.

**The reason in one sentence.** The drift averaged about 3 pips an hour. Condition (6) needs the band itself to rise at 6 pips an hour, while condition (2) needs a pullback and then a new high touching the band. A grind this slow keeps the bands narrow and flat, so the proof cannot pass. Meanwhile every strong-level rejection against the drift, and every narrow-band spell, reset the emerging trend before the proof could pass. On the one candle where everything else held (17:20), the band slope failed because the bands were contracting after the 15:00 rally.

**The states at the 15 refusals:**
- emerging trend: 8 (3 of them emerging up, which is not "trend");
- consolidation: 5;
- ranging: 2.

## 4. Is slow grind's own method enough without that state check?

**No.** Its own rules (design 3.1, rules 2–4) are only an entry trigger on 5-minute candles:
1. two candles in a row without a new high, closing on the trend side of the 21 EMA;
2. then a break of the pause's high;
3. cancelled by a close back through the 21 EMA.

It has no test of whether a trend exists or which way it runs. It watches both directions all the time: during the 8 Dec up-drift it produced 5 sell ideas (12:15, 12:30, 22:30, 00:40, 04:05). It is also exempt from the direction rule (`NO_DIRECTION_RULE`). Design 3.1 rules 5–7 leave "trend only, in the trend's direction" to the analyser on purpose. Without that check, slow grind would buy and sell every small pause above or below the 21 EMA, in any market.

**Options using existing mechanisms only** (no new classification, filter or parameter change):

| Option | Change | Effect on the 16 ideas of 8–9 Dec (which would pass the state check) |
|---|---|---|
| **S-0** (C-1 alone) | none to the state table | 1 freed (the 12:30 sell, refused only by the programme) |
| **S-1** | give slow grind the permission EMA pullback and breakout already have: `{EMERGING: "trend", TREND: "trend"}`. One table entry; it reverses your 8 November "trend only". | 6 would pass: buys 16:50, 17:15, 18:00 and **sells** 12:15, 22:30, 00:40. In a slow drift the emerging state flips both ways, so half would be against the drift. |
| **S-2** | remove the state check for slow grind | all 16 both ways, no direction authority. **Not recommended.** |

- **Not proposed: changing the proof thresholds** (for example the 0.5 pips/candle band slope). That would be parameter optimisation, which the freeze excludes. It is still the precise cause in §3.
- **Not proposed: the hourly context as slow grind's direction authority.** It was the only existing reading that held the up direction through the drift (emerging up from 17:30, established up from 01:55). It is a Market Intelligence classification, which your brief takes out of trend trading.

**Recommendation:** approve C-1 as the minimum you asked for, and keep S-0 (the state table unchanged) unless you decide otherwise. S-1 would admit sells against the drift as often as buys with it. It does not solve the problem in §3, so I do not recommend it on the present evidence. The real fix for slow grind's blindness to slow trends is in how the 5-minute state recognises a trend (§3). Any change there needs your explicit approval and is not proposed here.

## 5. Programme management rules that can interfere with trend trades

Today, a trend trade opened in EMERGING, TREND or AT BARRIER in its direction gets a **journey premise**. One opened against an AT BARRIER or REVERSAL RISK journey gets a **turn premise**. Then, after each candle:

| Rule | Action | How it can hurt a profitable trend trade |
|---|---|---|
| M-2 arrival at the journey's destination | **Half close** and stop to break-even | The destination is the next Major/Moderate zone, often close: the 03:05 EMA pullback's was 2.5 pips away. Half the trade would be banked a few pips in, before its own take profit (slow grind 20, EMA pullback 30 or the TP100 lock). |
| M-3 rejection at the destination | **Full close** | A trend often tests and briefly rejects a zone before going through. |
| M-4 premise invalidated (regime turns RANGING after entry) | **Full close** | The hourly false-breakout rule flipped RANGING ↔ AT BARRIER four times on 8–9 Dec (17:30/17:40, 18:50/22:10, 23:05/00:25, 00:55). A trend trade in that drift would have been closed on a flip while the drift went on. |
| M-4 structure reversed / journey ended | **Full close** | Reasonable in principle, but it overrides the strategy's own stop. |
| Turn premise M-4 (journey continues through) | **Full close** | Applies to a trend strategy trading against a barrier journey. |
| X-1 4-hour destination (no hourly destination) | Half close on arrival, full close on rejection | The same as M-2/M-3, one level up. |
| X-2 hourly developing reversal | Break-even if in profit | A normal pullback can then stop the trade at break-even. |

None of these fired on a trend trade after the release: the one trend trade never went into profit. C-1 removes all of them for the trend strategies by giving them no premise. Their existing exits are unchanged.

## 6. For approval

1. **C-1:** exempt slow grind, EMA pullback, breakout and Asian range breakout from Phase 4 and Phase 6 admission and from Phase 5/6 management. `strategies/common.py` only, plus documents, tests and a register entry (P-TREND-IND). Without a switch (recommended) or behind its own switch.
2. **The 5-minute state table for slow grind:** keep it unchanged (S-0, recommended), or give slow grind the EMA pullback/breakout permission (S-1).

On approval it would be built on a branch, with the technical, functional and full suites run. It would then come to you as a deployment request. Nothing goes to production without your approval.
