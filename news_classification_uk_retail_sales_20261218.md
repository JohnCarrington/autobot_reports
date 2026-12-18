# UK retail sales, 18 Dec 2026: why the calendar says "high" and AutoBot said "medium"

**Scope:** read-only, as the owner asked on 18 Dec 2026. Nothing was changed.

## Verdict

AutoBot classified the release exactly as its approved rules say. The two labels measure different things:
- **"high"** is the external calendar feed's own impact rating.
- **"medium"** is AutoBot's tier from the owner's news table, carried over from AutoBot 161.

**The real point for the owner:** the approved AutoBot design *ignores* medium-tier releases. AutoBot 161 did not: there, a medium-tier release triggered a news blackout. This difference was approved as stated, and nothing in today's evidence suggests it was misapplied. Whether it is still wanted is the owner's decision.

## Evidence

**1. What the calendar feed said** (`data/news/calendar.json`, 18 Dec):

| Release (GB, 07:00 UTC) | Feed impact |
|---|---|
| Retail Sales MoM | **high** (actual +0.3 %, expected −0.2 %) |
| Retail Sales YoY | medium |
| Retail Sales ex Fuel MoM | low |
| Retail Sales ex Fuel YoY | low |

**2. How AutoBot uses the feed's rating.**
- **Input gate:** only feed-**high** releases are classified at all (`config/settings.toml` `news.table_impacts = ["high"]`). Every other release counts as small.
- **Tier:** a feed-high release is then tiered by AutoBot's news table, `config/news_table.toml`. That table is the owner's AutoBot 161 table, copied as data (`news_impact_table_161.csv`, version 2026-08-14.v1).
- **Matching:**
  - the overrides for its currency are tried first, then the "big" rows, then the "middle" rows;
  - "Retail Sales MoM" contains "retail sales", so it matches `[[middle]] rule = "retail_sales"` (lines 331–333): tier **MEDIUM**;
  - no GBP override places retail sales as big.
- **Source of the tier:** the 161 table is `MIDDLE_RULES,retail_sales,MIDDLE,ANY,retail sales`. Its README says the operator set these tiers from their own research into how far GBPUSD moved around each release.

**3. What a tier does in AutoBot.**
- Only **big** releases open the no-new-trades window (15 minutes before to 30 after) and close trades 15 minutes before.
- Medium and small releases are ignored: `news.ignore_medium_and_small_news = true`, `news/calendar.py` (`if m.tier != BIG: continue`).
- Source: the agreed design (`c803d53`, line 200: "Medium and small news ignored"). It is recorded in `docs/DESIGN.md` section 6 and in the rule-provenance research `df049a6` §9.11 ("Owner's words, unchanged").
- Momentum's news no-opens rule (`MOMENTUM_NEWS_NO_OPENS`, D-18 (b)) uses the same big-news window, so it did not act at 07:00 either.

**4. The difference from AutoBot 161.**
- The 161 README maps tiers to behaviour: `BIG → would_blackout = True, would_be_extended_eligible = True`; **`MIDDLE → would_blackout = True`**; `SMALL → would_allow_impulse = True`.
- So on 161, UK retail sales **would have blacked out trading**.
- AutoBot copied 161's tier *assignments*, but by its own approved design not the *consequence* of the medium tier.

## What it meant today

At 07:00 no window opened. These trades were open through the release or taken after it:
- #1 breakout BUY;
- #2 level reversal BUY;
- #3 STP SELL;
- #4 STP BUY 198, opened at 07:05;
- the 07:00 LSR signal, refused for another reason.

A big-tier window would have (exemptions from `strategies/common.py` `NEWS_ALLOWED` = EMA Pullback, breakout, slow grind, LSR, Momentum):
- refused #4, because STP structural is not news-exempt;
- closed #2 and #3 at 06:45 (`closed_before_big_news`);
- left #1 and the LSR signal unchanged.

The money involved is the recorded results of those trades, not a replay: #4 lost £168, #2 lost £99, and #3 made £43.50.

## Options for the owner (none taken)

1. **Keep as approved.** Retail sales stays medium, and medium stays ignored.
2. **Re-tier UK retail sales as big for GBP**, with a GBP override row, as was done for the GBP interest rate and unemployment rate on 7 Nov.
3. **Restore 161's medium-tier blackout** for some or all strategies. This is a wider design change, affecting every MIDDLE rule (13 rule groups).

Options 2 and 3 change approved rules and need the owner's decision.
