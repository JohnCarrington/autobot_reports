# Build 1b — W1 local-reference evidence: pre-registration (19 Dec 2026, before any run of it)

Follows PREREGISTRATION_BUILD1.md (772ed60b...). The first independent result (2–13 Nov, bars only) was "not
demonstrated" at 5m, 1h and 4h: the frame's protected reference is often far behind the turn (median lag 20 min /
9 pips at 5m, 117 min / 27 pips at 1h, 2617 min / 108 pips at 4h), and with bars only an episode cannot fail by
construction (an intrabar visit is a wick event, not an episode). That result stands unchanged.

## What changes (one thing, from the roadmap: "Use Williams W1 ... earlier reference supply")
Reference for the episodes: the most recent Williams W1 formation AGAINST the frame's established leg that is known
at the moment (latest W1 low for an up leg, latest W1 high for a down leg), from the frame's own SwingLedger.
Everything else unchanged: same frames/providers, same structural legs, same episode resolution at the completed M5
close. Bar-only mode: an M5 close beyond opens a held episode; a bar whose high/low went beyond but closed inside
is a failed visit (the bar-granularity form of a failed episode), stated now, before the run.

## Period (fresh)
Mon 30 Nov 2026 00:00 UTC to Sat 5 Dec 2026 00:00 UTC; warm-up from 23 Nov (warm-up is never scored). Bars only
(no ticks recorded then). Not used in the 18 Dec study, Build 1, or any look at this build.

## Decision rule — identical to Build 1
(a) share of held episodes "already turned" > share of failed ones "already turned", and
(b) a held W1-local episode before structural recognition on more than half the recognised reference turns.
Also reported: lag minutes/pips, misses (reference turns with no held episode against the old leg), false (held,
continued), time against move unchanged (same structural legs). No change after the first run.
