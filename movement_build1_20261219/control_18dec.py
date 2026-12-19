"""18 Dec control case: five scales side by side at the STP walkthrough moments (stp_sequential_movement design:
SELL 06:12, BUY 09:01, SELL 14:00:14, BUY 15:00:14) plus the non-raw evidence between them, with provenance.
Actual stored ticks (bid = chart side). Research only."""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import htf_context as H  # noqa: E402

T = lambda h, m, s=0: datetime(2026, 12, 18, h, m, s, tzinfo=timezone.utc)  # noqa: E731
MOMENTS = [("STP SELL", T(6, 12)), ("STP BUY", T(9, 1)), ("STP SELL (failed passage)", T(14, 0, 14)), ("STP BUY (terminal)", T(15, 0, 14))]
KEEP = {"structure_established", "structural_invalidation", "breach_episode_open", "breach_held_at_m5_close",
        "failed_breach_closed_inside", "episode_superseded", "lower_high", "higher_low", "higher_high", "lower_low",
        "protection_updated", "structure_range", "wick_beyond_close_inside"}


def main():
    out = HERE / "out" / "build1" / "control_18dec"
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# 18 Dec control case: five scales at the STP walkthrough moments (actual ticks)\n",
             "Phase = latest defining evidence on that frame relative to its own last established leg (htf_context.py). "
             "No permission is implied.\n"]
    snaps = {}
    for name, t in MOMENTS:
        ob, _ = H.run(T(6, 0), t, warm=timedelta(days=7), ticks=True)
        snaps[name] = ob.side_by_side()
        lines.append(f"\n## {name} at {t.strftime('%H:%M:%S')} UTC (state from everything known before this moment)\n")
        lines.append("| frame | structure | last established leg | phase | origin | protected | observed extreme | retrace pips | quality |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for tf, v in snaps[name].items():
            lines.append(f"| {tf} | {v['structure']} | {v['leg']} | {v['phase']} | {v['origin']} | {v['protected']} | "
                         f"{v['extreme']} | {v['retrace_pips']} | {v['quality']} |")
        for tf in ("1h", "5m"):
            for d in ("buy", "sell"):
                r = H.premise_evidence(ob, tf, "up" if d == "buy" else "down")
                ev = r["evidence"] or {}
                lines.append(f"- premise {d.upper()} on {tf}: **{r['verdict']}** (phase {r['phase']}; "
                             f"{ev.get('kind')} {ev.get('t', '')[11:19]} {ev.get('price') or ''})")
    ob, _ = H.run(T(6, 0), T(16, 0), warm=timedelta(days=7), ticks=True)
    lines.append("\n## Evidence 06:00–16:00 (no raw tick crossings, no per-tick extensions)\n")
    lines.append("| time UTC | frame | event | price | reference (price, known, source) | via | detail |")
    lines.append("|---|---|---|---|---|---|---|")
    n = 0
    for e in ob.trace:
        if e["t"] < T(6, 0).isoformat() or e["kind"] not in KEEP or e["tf"] == "5m" and e["kind"] in (
                "lower_high", "higher_low", "higher_high", "lower_low", "protection_updated"):
            continue
        r = e.get("ref") or {}
        lines.append(f"| {e['t'][11:19]} | {e['tf']} | {e['kind']} | {e['price'] or ''} | "
                     f"{r.get('price', '')} {r.get('known', '')[5:16]} {r.get('source', '')} | {e['via']} | {e['detail'][:60]} |")
        n += 1
    (out / "control_18dec.md").write_text("\n".join(lines) + "\n")
    (out / "snapshots.json").write_text(json.dumps(snaps, indent=1, default=str))
    print(n, "evidence rows")


if __name__ == "__main__":
    main()
