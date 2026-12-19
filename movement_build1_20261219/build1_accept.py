"""Build 1 acceptance per PREREGISTRATION_BUILD1.md (sha256 772ed60b...). Research only; no profit, no trades.

  python build1_accept.py <name> <start ISO> <end ISO> [--ticks] [--warm-days N]
"""
from __future__ import annotations

import json
import statistics as stx
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import htf_context as H  # noqa: E402
import study as S  # noqa: E402
from planner.structure import swings  # noqa: E402

OUT = HERE / "out" / "build1"


def med(xs):
    return round(stx.median(xs), 1) if xs else None


def episodes_vs_reference(ob, legs, clk, ppp, tf, a, b, src=None):
    src = src or ob.episodes
    eps = [e for e in src.closed + list(src.open.values()) if e["tf"] == tf and a <= e["opened"] < b]
    rows = []
    for e in eps:
        L = next((x for x in legs if x["t0"] < e["opened"] <= x["t1"]), None)
        if L is None:
            continue
        turned = L["dir"] != e["leg"]
        outcome = "held" if e.get("held_reported") else "failed" if e.get("how") == "m5_close_inside" else \
            "superseded" if str(e.get("how", "")).startswith("superseded") else "open"
        rows.append(dict(opened=e["opened"].isoformat(), leg=e["leg"], ref=str(e["ref"].price), outcome=outcome,
                         held_at=e.get("held_at").isoformat() if e.get("held_at") else None,
                         how=e.get("how"), crossings=e["crossings"], verdict="already turned" if turned else "continued",
                         lag_min=clk.minutes(L["t0"], e["opened"]) if turned else None,
                         lag_pips=float(abs(e["open_price"] - L["p0"]) / ppp) if turned else None))
    out = {}
    for k in ("failed", "held", "superseded", "open"):
        rs = [r for r in rows if r["outcome"] == k]
        at = [r for r in rs if r["verdict"] == "already turned"]
        out[k] = dict(n=len(rs), already_turned=len(at), continued=len(rs) - len(at),
                      share_already_turned=round(100 * len(at) / len(rs), 1) if rs else None,
                      lag_min_median=med([r["lag_min"] for r in at]), lag_pips_median=med([r["lag_pips"] for r in at]))
    return out, rows


def turns(ob, legs, clk, ppp, tf, a, b, series, src=None):
    rows = []
    src = src or ob.episodes
    eps = src.closed + list(src.open.values())
    for L in legs[1:]:
        if not (a <= L["t0"] < b):
            continue
        old = "down" if L["dir"] == "up" else "up"
        ep_open = min((e["opened"] for e in eps if e["tf"] == tf and e["leg"] == old and L["t0"] < e["opened"] <= L["t1"]),
                      default=None)
        held = min((e["held_at"] for e in eps if e["tf"] == tf and e["leg"] == old and e.get("held_at")
                    and L["t0"] < e["held_at"] <= L["t1"]), default=None)
        rec = next((t for t, v in series if L["t0"] < t <= L["t1"] and v == L["dir"]), None)
        f = lambda t: None if t is None else dict(t=t.isoformat(), min=clk.minutes(L["t0"], t),
                                                  pips=float((clk.price(t) - L["p0"]) * (1 if L["dir"] == "up" else -1) / ppp))
        rows.append(dict(t0=L["t0"].isoformat(), dir=L["dir"], size_pips=float(abs(L["p1"] - L["p0"]) / ppp),
                         first_episode=f(ep_open), first_held=f(held), structural=f(rec),
                         held_before_structural=None if rec is None else (held is not None and held < rec)))
    return rows


def main(argv):
    name, a, b = argv[0], datetime.fromisoformat(argv[1]), datetime.fromisoformat(argv[2])
    ticks = "--ticks" in argv
    warm = timedelta(days=int(argv[argv.index("--warm-days") + 1])) if "--warm-days" in argv else timedelta(days=7)
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    local = "--local" in argv
    ob, rows = H.run(a, b, warm=warm, ticks=ticks, local=local)
    src = ob.local if local else ob.episodes
    s, m5 = ob.s, ob.m5
    ppp = Decimal(s.market.points_per_pip)
    clk = S.Clock(m5)
    h1 = [c for c in ob.h1_by_end.values()]
    h4 = [c for c in ob.h4_by_end.values()]
    piv = S.reference_pivots(s, m5, sorted(h1, key=lambda c: c.start), sorted(h4, key=lambda c: c.start))
    alllegs = {tf: S.legs_of(p) for tf, p in piv.items()}
    legs = {tf: [L for L in v if a <= L["t0"] < b] for tf, v in alllegs.items()}
    rep = {"window": [a.isoformat(), b.isoformat()], "ticks": ticks, "local_w1": local, "tick_bars": ob.tick_bars,
           "m5_bars": sum(1 for c in m5 if c.end > a), "legs": {tf: len(v) for tf, v in legs.items()},
           "raw_crossings": src.raw, "structural": {}, "changes": {}, "episodes": {}, "turns": {},
           "decision": {}, "higher": {}}
    ep_rows = {}
    for tf in ("5m", "1h", "4h"):
        ser = S.reading_series(ob.readings[tf])
        rep["structural"][tf] = S.summarise(S.per_leg(ser, legs[tf], clk, ppp))
        ch = S.classify_changes(ser, alllegs[tf], a, b)
        rep["changes"][tf] = {k: v for k, v in ch.items() if k != "false_list"}
        rep["episodes"][tf], ep_rows[tf] = episodes_vs_reference(ob, alllegs[tf], clk, ppp, tf, a, b, src)
        rep["turns"][tf] = turns(ob, alllegs[tf], clk, ppp, tf, a, b, ser, src)
        tr = rep["turns"][tf]
        rep["episodes"][tf]["turns_without_held"] = sum(1 for r in tr if r["first_held"] is None)
        rep["episodes"][tf]["turns"] = len(tr)
        e = rep["episodes"][tf]
        ca = (e["held"]["share_already_turned"] or 0) > (e["failed"]["share_already_turned"] or 0) \
            if e["held"]["n"] and e["failed"]["n"] else False
        rec = [r for r in rep["turns"][tf] if r["structural"] is not None]
        cb = len(rec) > 0 and sum(bool(r["held_before_structural"]) for r in rec) > len(rec) / 2
        rep["decision"][tf] = dict(a_held_more_informative=ca, b_held_first_on_majority=cb,
                                   held_first=sum(bool(r["held_before_structural"]) for r in rec), recognised=len(rec),
                                   verdict="demonstrated useful" if ca and cb else "not demonstrated")
    # higher frames: direction changes vs daily reference turns
    d1 = [c for c in ob.d1_by_end.values()]
    from analyser.indicators import last_candles
    d1all = last_candles(ob.store, "1d", b, s.indicators.history_candles)
    dref = [x for x in swings(s, d1all, "1d") if a <= x.known_utc < b]
    for tf in ("1d", "1w"):
        ser = S.reading_series(ob.readings[tf])
        rep["higher"][tf] = dict(changes_in_window=[(t.isoformat(), v) for t, v in ser if a <= t < b],
                                 reading_at_start=S.at(ser, a), reading_at_end=S.at(ser, b))
    rep["higher"]["daily_reference_swings_known_in_window"] = [(x.kind, str(x.price), x.candle_utc.isoformat(),
                                                                x.known_utc.isoformat()) for x in dref]
    (out / "summary.json").write_text(json.dumps(rep, indent=1, default=str))
    (out / "episodes.json").write_text(json.dumps(ep_rows, indent=1, default=str))
    (out / "side_by_side.json").write_text(json.dumps([(t.isoformat(), r) for t, r in rows], default=str))
    with (out / "trace.jsonl").open("w") as fh:
        for e in ob.trace:
            if e["kind"] in ("extension",) and e["via"] == "tick":
                continue                                   # per-tick extensions omitted from the file (counted)
            fh.write(json.dumps(e, default=str) + "\n")
    print(json.dumps({k: rep[k] for k in ("legs", "raw_crossings", "decision", "episodes")}, default=str, indent=1))
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
