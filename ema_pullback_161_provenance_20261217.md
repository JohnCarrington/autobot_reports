# EMA Pullback: why 167 differs from the 161 service, and who authorised each difference (17 Dec 2026)

**Status:** read-only provenance study. No code, config, git branch or service was changed, `.env` was not read and no tests were run. It is a companion to `FINDINGS.md` in this folder.

## Sources and how they were weighed

- **The agreed design.** The first `docs/DESIGN.md` is commit `c803d53` (6 Nov 2026 21:15 UTC). Its header says "agreed with Johnny on 6 November 2026". The owner pasted it in as the master copy (`docs/research/spec_audit_20261112.md:88`; `owner_own_words_20261106_20261111.md:1515-1518`). It also says "No code is copied from AutoBot 161. 161 was studied only to learn from it" (`DESIGN.md:5` at `c803d53`).
- **The owner's own typed words.**
  - `docs/research/owner_own_words_20261106_20261111.md` covers the claude.ai chats of 6–8 Nov, in UTC.
  - `docs/research/owner_own_words_20261108_20261113.md` covers 8–13 Nov, with the day only.
  - Claude's side of the claude.ai chats is not on this server, so the question behind a short answer (for example "8" or "No" at 6 Nov 14:04) cannot be recovered.
- **The spec audit.** `docs/research/spec_audit_20261112.md` (commits `df049a6`, `3852894` and `7342da9`, 13 Nov) traced every rule to his words or to the design. The owner commissioned it ("And so which of the other specs have you contorted…", 12 Nov, `owner_own_words_20261108_20261113.md:279`).
- **The 161 audit.** `autobot_reports/ema_pullback_audit_for_new_bot_20261106.md` was committed `9d7a21c` at 6 Nov 13:58 UTC. That is 9 minutes after the owner's "you can look at the ema pullback separate service to get the spec it is very effective" (13:49, `owner_own_words…:425`) and about 7 hours before the design was committed.
- **Claude Code transcripts** (`~/.claude/projects/-opt-autobot/*.jsonl`). On this server they begin on 17 Nov. **No Claude Code transcript from 6–16 Nov exists here**, so the build sessions of 7–8 Nov are known only from commit messages and the owner-words files.
- **Classes used below:**
  - **(A)** explicitly authorised by the owner;
  - **(B)** specified in an owner-approved design document;
  - **(C)** an implementation choice of the rebuild that the owner did not specifically authorise;
  - **(D)** undetermined.

---

## 1. Intrabar arming and entry (161: armed on the live tick, could enter inside the touch candle; 167: arms on the finished touch candle and enters only from the next candle)

**What the original design said.** The agreed design, `c803d53`, section 3.2 (blame shows these lines unchanged since `c803d53`, today's `DESIGN.md:150, 153`):

> "1. While a 5-minute candle is forming, the live price drops to the 5-minute 8 EMA. Price may cross the 8 and even the 13 EMA. … 4. The trade opens as soon as the live price reaches the entry price."

So **the design specified intrabar arming** and an immediate entry on the live price. It said nothing either way about entering inside the touch candle. 161 did both (audit :307-326, :347-410).

**The commits that introduced 167's behaviour.**

- **`015ce1a`, 7 Nov 12:51 UTC, "Stage 9: the four strategies, as trade ideas only".** The strategy was written to run on candles. A touch is a candle whose low reaches the previous finished candle's 8 EMA.
  - `325c701` (7 Nov 13:41) listed this in the docstring under "Choices section 3.2 does not make (the simplest, adding no rule; listed for the owner)" (`strategies/ema_pullback/strategy.py:30-42`):
    > "the live 8 EMA moves with the price … so a candle whose low reaches that value is a touch candle"
    > "with stored candles the entry is looked for from the candle after the touch (inside the touch candle the order of prices is unknown)"
- **`0c5ffa0`, 8 Nov 09:56 UTC, "Live entries on the trigger price".** On every live price the forming candle is given to **copies** of the strategies:
  > "an idea whose entry price is reached goes to the order sender at once. When the candle finishes the strategies take it as always (state and replay unchanged) … Functional test on the real candles: the live check gives the same ideas as the finished candle and changes nothing."
  - **This is where arming became completed-candle in live trading.** A copy that sees a touch in the forming candle is thrown away (`strategies/replay.py:198-216`), and the real setup is created only when the candle finishes.
  - The code tests existing setups before it looks for new touches (`strategy.py:158-199` before `:200-240`). So no entry is possible inside the touch candle.
  - The stated aim was that live trading should match the replay.
- **`ee3eaa6`, 19 Nov, execution-integrity fix.** The live check now waits for the broker's finished candle. It changed no strategy rule.

**Owner instruction or approval.** None found that asks for completed-candle arming or for no entry inside the touch candle.

- His words point the other way: 6 Nov 10:32, "cross the 8 ema and even the 13 ema but not close past the 21 ema. then price needs to reverse and after some other rules and confirmation the trade can be opened" (`owner_own_words_20261106_20261111.md:62`).
- His 12 Nov description has "the bot waits for rejection and subsequently confirmation of the continuation of the trend" (`owner_own_words_20261108_20261113.md:268`). That is a confirmation step, not an intrabar entry.
- One pasted brief on 25 Nov (`6fc23bfc…jsonl` L1477) asked for `EMA_PULLBACK_ENTRY_PULLBACK_CANDLE`: "once a valid touch candle has formed … the entry is when a later candle trades below that touch candle's low".
  - That is a later, different entry rule. It was reversed in the 6 Dec restoration (`restoration_plan.md` row 6).
  - Under the spec audit's convention, briefs pasted into Claude Code were mostly drafted by Claude, so they are not his typed words.

**Classification: (C).** The design (B) required the touch to be seen while the candle is forming. Arming on the finished touch candle and never entering inside it is a choice made in the rebuild, for parity between live trading and the replay. The owner did not authorise it.

**Later reported to the owner?** Yes, twice. Neither time was it put to him as a departure from design step 1.

- **13 Nov, spec audit rule 1.13:** "The entry is looked for from the candle after the touch …" was marked **"Added without the owner asking"** (`spec_audit_20261112.md:260-266`).
  - However, rule 1.7 (the touch as "candle low at or below the last finished candle's 8 EMA") was marked "Owner's words, unchanged" (`:191-199`). The audit treated the candle-low test as equivalent to the design's intrabar wording.
- **21 Nov 09:03 UTC, three-way comparison** (`91da1fc6…jsonl` L387), difference 4: "161 could enter on a tick right after the touch, within the same candle. The new bot only looks for the entry from the next candle."
  - It also said "The touch itself is equivalent" (July-fix section).
  - The owner's next briefs that day (L398, L1046) did not ask for a change to it.

---

## 2. The M5 EMA fan (premise: 161 required 8/13/21 in order; 167 has no M5 fan rule and the 13 EMA is unused)

**What the evidence says about 161.** The only description of the deployed 161 service on this server says **161 did not require an M5 fan**:

- **Audit :800**, quoting 161's own remediation register:

  | Item | Original transcript | 161 code |
  |---|---|---|
  | M5 trend fanning | "M5 EMA8/13/21 fanned in H1 direction (timestamps 03:50-04:05)" | "M5 EMAs computed but **NOT required to fan** — only EMA8 touch + close-not-past-EMA21" |

  The register's disposition: "**Unresolved strategy-fidelity discrepancy**; do not add gate without owner confirmation".
- **Audit :999-1005, §11.9:** "M5 EMA fanning requirement is **absent** vs the transcript … **CONFIRMED.**" Register defect 4 (:819-821) agrees.
- So the fan is in the **original strategy transcript** but was **not in the 161 code as deployed on 6 Nov**.
  - If the owner's review of the GitHub `ema_pullback` repository shows a fan gate, it was added after 6 Nov or sits outside the audited path. That can be settled only from the repository (FINDINGS §1.4: the deploy keys were not working at the time of FINDINGS).

**What the original design said.** `c803d53` §3.2 (today's `DESIGN.md:156`): "**EMAs: 8, 13 and 21 on the 5-minute chart. No fanning rule.**"

**Commits.**

- `015ce1a` (7 Nov) added `mid_ema_periods = 13` as a setting.
- No commit ever added or removed an M5 fan gate in 167.
- Spec audit rule 1.17: "`mid_ema_periods` … not read by any rule" (`spec_audit_20261112.md:302-309`).

**Owner instruction or approval.**

- The explicit "No fanning rule" is in the owner-agreed design. Whether he typed that phrase in claude.ai or accepted Claude's wording cannot be recovered here.
- **Inference only:** the wording matches the 161 audit, published the same afternoon, which said the deployed service did not fan and warned "do not add gate without owner confirmation".
- **Contrary words, later:**
  - 6 Nov 10:19 UTC: "EMA slope and fanning provide the view of trend" (`owner_own_words_20261106_20261111.md:42`), about the analyser in general.
  - 12 Nov: "If the market is trending as measured by the fanning out of ema lines at a diagonal slope and then price pulls back at the 5m bollinger to the ema stack…" (`owner_own_words_20261108_20261113.md:268`). It does not say which timeframe the fan is on.
  - The spec audit's second recheck read this as the **hourly** slope (`spec_audit_20261112.md:153`). Commit `f69492c` (13 Nov) then added the slope sign.
  - No M5 fan rule was built.

**Classification: (B).** The owner-agreed design of 6 Nov says "No fanning rule", consistent with the audited 161 code. Explicit typed owner wording for that line is (D). His 12 Nov words are ambiguous between the hourly and the 5-minute fan.

**Later reported?**

- Spec audit 1.17 (13 Nov) reported the 13 EMA as configured but unused, with no fan rule.
- The 21 Nov comparison did **not** list the M5 fan, because the audited 161 service did not have one.
- FINDINGS (17 Dec, §3.4) repeats it.

---

## 3. Directional authority (161: its own hourly test, with the analyser able only to veto; 167: hourly test + analyser trend state in its direction + direction rule)

**What the original design said** (`c803d53`):

- **§2.2 table:** "Emerging trend | Slow grind, EMA pullback, Bollinger band bounce in the trend's direction only" and "Trend | … the same".
- **§2.3:** "Direction rule (applies to every strategy) — Buy side: price above the daily pivot and above the 5-minute 100 EMA … This applies to every strategy".
- **§3.2 step 0:** the hourly 8/13/20 test with 161's minimums.

The agreed design therefore **specified all three authorities**.

**The owner's own words (6 Nov):**

| Time (UTC) | Words | Source |
|---|---|---|
| 10:25 | "Emerging trend should arm the trend following strategy and the ema pullback." | `owner_own_words_20261106_20261111.md:54` |
| 10:32 | "I mean arm in the sense of allow. Each strategy has its own rules … so the market tells the bot which stratgeies are enabled." | `:62` |
| 14:03 | "the hourly check is there because ema pullback should enter into an established trend" | `:433` |

The analyser-as-veto design of 161 (audit :240-252) was never asked for. No owner words found ask for veto-only semantics.

**Commits.**

- **`015ce1a`, 7 Nov 12:51:** "an idea only when the .env switch, the analyser's state after the last finished candle (2.2, trend's direction only) and the direction rule at the entry price (2.3) all allow it".
- **`93365da`, 7 Nov 16:14:** "trend only", after the owner's "ema pullback in trend only. And put it back to only opening in hours" (16:12, `:2548`).
- **`cb4735f`, 7 Nov 16:55**, "the combination profitable in both weeks": "trades in a trend and in an emerging trend". This followed the owner's "whole combination…" (16:53, `:2576`).
  - The spec audit (1.18) marks this **"Changed from the owner's words"**: his last explicit words were "trend only", and "whole combination" does not say which states (`spec_audit_20261112.md:311-320`).
- **Direction rule:** the owner exempted range and bounce (7 Nov 14:40, "it shouldnt apply to ranging strategy" / "and it shouldnt apply to the bounce reversal either obviously", `:2406-2410`).
  - Other strategies were exempted later (`strategies/common.py:86-88`, "owner, 7 and 8 November 2026").
  - The EMA pullback was never exempted. It is now **the only strategy the rule applies to** (`autobot_functional_configuration_matrix.md:334`, ENT-16).
- **Later:**
  - `TREND_STRATEGIES_INDEPENDENT` (C-1, owner-approved 9 Dec) removed the regime admission and premise management. It **kept** the state table and the direction rule (FINDINGS §3.1).
  - `EMA_PULLBACK_TREND_ONLY` (25 Nov) is kept off by the owner's decision of 14 Dec (E-2, matrix :326).

**Classification: (A) and (B).**

- The analyser's state as a permission comes from the owner's own words (6 Nov 10:25 and 10:32) and the design §2.2.
- The direction rule comes from design §2.3, "applies to every strategy", and was never lifted for this strategy.
- The hourly test comes from design §3.2 and the owner's 14:03 words.
- The single sub-point that is **(C)/disputed** is admitting *emerging* trend from 7 Nov 16:55: spec audit 1.18 marks it "Changed from the owner's words". The owner later kept TREND_ONLY off by decision (14 Dec, E-2), which is a retrospective choice.

**Later reported?** Yes.

- 21 Nov comparison, difference 2: "The new bot uses its own analyser state … plus the direction rule … 161 used its own market reading and watch-state blocks. 161 had no pivot or 100 EMA rule."
- The owner's own 21 Nov brief then described the rule and asked how well it worked (`91da1fc6…jsonl` L398, Part 2). The results are in `~/research/ema_pullback_review_20261121/REPORT.md` (direction-rule section).

---

## 4. Several setups and trades at once (161: one active setup or trade; 167: every touch is a setup, no per-strategy limit)

**What the original design said.**

- `c803d53` §6: "Trades open at once: 1 per strategy …".
- §3.2 is silent on how many setups may exist.

The first-build code had "one setup … per direction". It was removed in `325c701`.

**Commits and owner words.**

- **Setups: `325c701`, 7 Nov 13:41**, "Strategies exactly as design section 3": "Removed every rule not in section 3: one setup/pause per direction (… EMA pullback …)".
  - Owner, 7 Nov 13:33: "The strategies need to be exactly as specified. No fucking stupid additioins" (`:2296`).
  - The pasted brief (13:35:04) said "Remove every rule … including any limit of one setup or pause per direction".
  - Spec audit 1.8 marked "every touch candle starts its own setup; several may run at once" as **"Owner's words, unchanged"** (`spec_audit_20261112.md:203-211`).
- **Trades: owner, 7 Nov 15:37: "and one more, ema pullback is not limited to one trade at a time"** (`:2476`).
  - Implemented by `c2678cb` (7 Nov 16:02, "DESIGN 6: the EMA pullback is not limited to one trade at a time").
  - Implemented by `cb4735f` (16:55, "does not count towards 'most at once: 5'").
- **The one-at-a-time fix.**
  - The owner's brief of 21 Nov 11:06 ("Fix 2. Only one EMA pullback trade open at a time", `91da1fc6…jsonl` L1046) gave `57a1a9f` / `4635175` (`EMA_PULLBACK_ONE_AT_A_TIME`).
  - The owner had it switched on 21 Nov 14:05 (L1687) and restarted at 14:08 (L1732).
- **Reversed 6 Dec.**
  - The owner's Priority 1 brief asked to restore Step 3's "Position concurrency" (`ab9de632…jsonl` L2555).
  - `restoration_plan.md:48`, row 8: "EMA pullback one at a time (4635175) … +22.3 … **Reverse** (no demonstrated benefit; restore original)".
  - The owner chose configuration R: "Prepare the switch-over with R" (6 Dec 12:10:26 UTC, L4088). R is live since 12:13 UTC.
  - The matrix records ENT-15 as "Y→reversed" (`autobot_functional_configuration_matrix.md:333`). The switch is off today (FINDINGS §3.0).
  - Note: "original" in that plan means 167's Step 3 (13 Nov), **not 161**.

**Classification: (A).** The owner said several trades may be open at once (7 Nov 15:37). He ordered the removal of every rule not in §3, including the one-setup limit (7 Nov 13:33 plus the brief). He chose R, with one-at-a-time reversed, on 6 Dec.

**Later reported?** Yes.

- 21 Nov comparison, difference 5: "161 ran one setup or trade at a time."
- 21 Nov review, Part 1.2 (overlaps: 4 times, 13 trades).
- Restoration plan row 8 (6 Dec).

---

## 5. Stale-quote and slippage safeguards (161: refuse if the quote is older than 3 s or slippage is over 2 pips; 167: neither)

**What the original design said.** `c803d53` §6 (Limits) and §7 (Broker safety) contain no quote-age or slippage rule. A search of the design for slippage, stale, quote, fresh or "second" finds nothing relevant. Every order is a market order with `quoteId: None` (`orders/sender.py`, copying 161's `open_sb_now.py`, owner 8 Nov, `DESIGN.md:336`).

**Commits.** None. 167 never had these safeguards, so nothing was removed. They were simply not carried over: "No code is copied from AutoBot 161" (design header).

**Owner words.**

- 7 Nov 17:25-17:27 on **spread** spikes (not slippage): "3 pip spread limit - no", "the spikes will be blocked by the news block so get rid of it" (spec audit :52-53).
- No owner words asking for a quote-age or slippage gate in 6–13 Nov.
- **After it was reported:**
  - 21 Nov 10:23: his brief asked "5. Slippage and stale prices. For every EMA pullback trade, give the entry price the setup wanted, the price it actually opened at, the gap in pips, and how old the price was" (`91da1fc6…jsonl` L398).
  - The answer (`~/research/ema_pullback_review_20261121/REPORT.md:53-56, 484-536`): "The code checks neither". Fills ranged from 1.8 pips worse to 0.3 better against the setup entry; the price was 0 to 3 s old.
  - The build brief that followed (21 Nov 11:06) covered only hours and one-at-a-time.
  - 25 Nov, his brief asked for the status of a "slippage check" (`6fc23bfc…jsonl` L287). It was reported as not built (memory `ema-pullback-fix-status-2026-11-25.md`).
  - The matrix records "ND-07 | EMA pullback slope/news/slippage fixes (25 Nov review) | – | Not built | Owner" (`autobot_functional_configuration_matrix.md:406`).
- No owner instruction to build or to reject it was found.

**Classification: (C).** This is an omission in the rebuild, never specified in the design. It was later reported (21 Nov, 25 Nov) and left as an open item awaiting an owner decision (ND-07). It was not explicitly rejected.

---

## 6. Trade management (161: Method B; 167: fixed stop 12, TP 30/100 with lock, 20:30 close, no partial, break-even or trail)

**What the original design said.**

- **Owner, 6 Nov:**
  - 10:42: "SL is tight … Trade management should allow a large tp and then be based on observation of behaviour at the various structural levels."
  - 10:45: "all share the same trade management with the exception of ranging which has the 50% close" (`:70, :74`).
  - 10:57: "06:00 - 20:30 GMT. Trades should be closed at 20:30. no trades held overnight" (`:86`).
- **`c803d53` §4:** one shared manager; SL 6; TP 100; "once a trade is 15 pips in profit, the bot locks in 10 pips"; close on a confirmed level rejection; 20:30 close (§6).
- **Method B was never in 167's design.** The 161 audit (:525-602, §9 register :806-807) described Method B as a "hybrid" of the transcript's exits.

**The approved decisions that produced today's management, in order:**

| Date (UTC) | Owner's words (source) | Commit or switch | Effect |
|---|---|---|---|
| 7 Nov 13:29, 13:33 | "in that case we need to revist that profit lock mechanism"; "just let it run all day until the analyser got to consolidation" (`:2290, :2294`) | `325c701` | The 15/10 lock was replaced by holding until consolidation. |
| 7 Nov 14:49 | "that was meant just for that strategy but I want to get rid of it across the board now" (`:2418`) | – | The consolidation exit was removed. |
| 7 Nov 15:35 | "12 pip sl for ema pullback … ema pullback should run to the 100 pips or the end of the day" (`:2472`) | `cc8680a` 15:41 | Stop 12 (`STOP_LOSS_PIPS_EMA_PULLBACK`); its own exits; no level close. |
| 7 Nov 15:52–15:53 | "it can be held overnight"; "it should close at the end of trading on friday" (`:2484-2488`) | `c2678cb` 16:02 | Held overnight; closed Friday 20:30; no news close. |
| 7 Nov 16:41 → 16:52 | "is there a trailing stop that would work" → "no it's fine 30 pip profit it is" (`:2568, :2572`) | research `fd6260c` / `0d97dbd` (`ema_pullback_variations_20261107.md`; trails, break-even and locks tested; no 1R half close or structural stop was tested) | **The trail was explicitly declined.** |
| 7 Nov 16:53 | "whole combination and then on a big news day … tp = 100" (`:2576`) | `cb4735f` 16:55 | TP 30 (`ema_pullback.take_profit_pips`). |
| 7 Nov 17:09 | "1" (version 1, `:2604`) | `26f9e1c` 17:10 | TP 100 on a big-news day. |
| 8 Nov | Owner's decision, trend-day research v2 rank 1 (commit message; `DESIGN.md:271`) | `9596cad` | TP 100 on a trend day in its direction. |
| 19 Nov 09:49 → 18:43 | Owner switched on `LEVEL_STOPS` / `TRAIL_NO_LOSS` (memory `entries-exits-build.md`) | `d9e5d0e` | Level-based stop for the EMA pullback, live for about 9 h. Lost in the 19 Nov rollback to first-build-plus (`02f6c7e`). |
| 21 Nov | `EMERGING_LADDER` (owner, 21 Nov; `DESIGN.md:279`) | `c72499b` | +5 at +10 and +10 at +15 for trades opened in emerging trend, EMA pullback included. |
| 21 Nov 11:06 | Brief, Fix 1: "Close any open EMA pullback trade at 20:30 UK every day" (L1046) | `9c43ed6` (`EMA_PULLBACK_TRADING_HOURS`) | Daily 20:30 close (switch). |
| 6 Dec 08:11 | Priority 1 brief: "Trading hours, subject to the mandatory end-of-day closure requirement" (`ab9de632…` L2555); R chosen 12:10 | `bb7d521` / `6387850` | **Mandatory 20:30 close for every strategy, unswitched.** |
| 7 Dec 13:32 | "Retain mandatory daily trade closure at 20:30 UK to avoid overnight financing. Do not adopt Friday-only closure." (`5e35c395…` L4729) | – | Reaffirmed. |
| 6 Dec 14:57, 15:39 | "Approve 2 and 3; build the news-day lock, not deployed"; "Deployment of commit `c8617f1` is approved." (`ab9de632…` L4601, L4887) | `c8617f1` → `1f9ca5c` | `EMA_PULLBACK_TP100_LOCK` (15→10 on TP-100 trades). |
| 15 Dec / 16 Dec | PR-2 approved, then "All three Stage 1 deployment decisions are approved" (matrix MG-18, ND-13) | `a81e9ce` | The EMA pullback is excluded from the emerging ladder. |

**Classification: (A) for each row above.**

- The change away from Method B was never itself a decision. Method B was never adopted in 167: the owner's design specified shared management (B).
- He then set the EMA pullback's own exits explicitly on 7–8 Nov and on 6 Dec (A). That includes **declining a trail** (7 Nov 16:52).
- No owner words found ask for a 50% close at 1R, break-even or a structural stop at the touch-candle extreme for the EMA pullback.
- `DESIGN.md:276` still says "held overnight / closed only Friday". The code (20:30 daily, mandatory since 6 Dec) governs. The document was not updated: a stale-document defect, not an authorisation question.

**Later reported?** Yes. 21 Nov comparison, differences 8–11:

> "161 had 100 pips at [the broker] and actually exited by its own partial close and trail"
>
> (Correction, 17 Dec: the broker records show no 161 position was ever partially closed, closed or amended by the service; see ema_pullback_161_restoration_findings_20261217.md section 1.)
>
> "161 closed half at 1R, moved to break-even, then trailed 3 pips beyond the last 3 candles. The new bot has no partial close, no break-even and no trail."

No owner instruction to adopt Method B followed (L398 onward).

---

## Summary table

| # | Difference | Origin | Class | Reported to the owner |
|---|---|---|---|---|
| 1 | Completed-candle arming; no entry in the touch candle | `015ce1a` (candle-based strategy, "choices … listed for the owner") + `0c5ffa0` (live forks thrown away, for parity with the replay). Design 3.2 step 1 said "while a 5-minute candle is forming". | **C** (contrary to the B design wording) | 13 Nov spec audit 1.13 ("Added without the owner asking"); 21 Nov comparison, difference 4 |
| 2 | No M5 fan; 13 EMA unused | Design `c803d53`: "No fanning rule". **The audited 161 code also had no fan** (audit :800, :999-1005); only the original transcript had one. | **B** (typed wording D) | 13 Nov spec audit 1.17; not in the 21 Nov list |
| 3 | Analyser state + direction rule + hourly | Owner 6 Nov 10:25/10:32/14:03; design §2.2, §2.3, §3.2; `015ce1a`. Emerging admitted by `cb4735f` ("changed from owner's words", spec audit 1.18). | **A/B** (emerging part C, later kept by decision on 14 Dec) | 21 Nov comparison, difference 2; 21 Nov review Part 2 |
| 4 | Several setups and trades | Owner 7 Nov 13:33 + 15:37; `325c701`, `c2678cb`, `cb4735f`; one-at-a-time built 21 Nov, reversed in R (owner 6 Dec 12:10) | **A** | 21 Nov difference 5; restoration plan row 8 |
| 5 | No stale-quote or slippage guard | Never in the design or the code (no 161 code copied) | **C** (open item ND-07, owner) | 21 Nov review 1.5; 25 Nov status; matrix ND-07 |
| 6 | Fixed SL/TP, lock, 20:30, no Method B | Owner 7 Nov 15:35–17:09 (`cc8680a`, `c2678cb`, `cb4735f`, `26f9e1c`), trail declined 16:52; 8 Nov `9596cad`; 6 Dec mandatory 20:30 + TP100 lock; 15–16 Dec PR-2 | **A** (Method B never in 167's design: B) | 21 Nov differences 8–11 |

**Gaps.**

- Claude's side of the 6–8 Nov claude.ai chats and the 7–16 Nov Claude Code transcripts are not on this server. That is why the exact question behind "No fanning rule" and any discussion of the docstring "choices" cannot be recovered.
- Whether the 161 repository has an M5 fan gate added after 6 Nov can be settled only from the repository itself.
