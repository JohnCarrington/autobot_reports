"""Build 1 (delivery roadmap 19 Dec 2026): five-scale higher-timeframe context + price-movement observation.

Research only. Reads the worktree's copied candle/tick store; never the broker, /opt/autobot or production settings.

One clock, one price stream, five independent records (1w, 1d, 4h, 1h, 5m) in the foundation's MovementContext.
Structural facts come from EXISTING AutoBot providers, read point in time (only candles finished by the moment):

  1d  planner.structure.swings + structure on the store's daily candles, exactly as analyser/context.py and
      planner/assess.py read them (turning rule [planner] daily_swing_* 3/110/6; break P-B10/P-B11).
  4h  planner.structure.dominant_structure on 4h made from hourly (adapters.h4_facts; candidate C, D-20).
  1h  Market Context hourly layer (adapters.H1Provider: HourlyView/HourlyClassifier; its ranging box is the range).
  5m  original NMS strict 3-left/3-right swing shape (foundation HistoricM5Structure), no break rule, no tuning.
  1w  NO APPROVED WEEKLY SWING OR BREAK RULE EXISTS. Research reading only: Williams W1 formations
      (swing_ledger.SwingLedger, the roadmap's causal reference source) arranged by the existing P-B12 sequence rule
      (last two highs, last two lows). No confirmed-break event is sent for 1w: a weekly direction changes only when
      the weekly swing sequence itself changes. Flagged as a missing rule (owner decision), not a new threshold.

Williams W1/W2/W3 formations and promotions are recorded beside every frame as reference facts (never direction).

Phases (relative to each frame's own last established leg; never a global permission). Every phase is the latest
foundation event that defines it, with its provenance; no number is added:
  established / opposite_established / restored (same direction re-established after a confirmed invalidation)
  continuation   (new observed extreme of the leg)
  correction     (price away from the extreme, protection intact)
  failed_extension_swing  (confirmed lower high in an up leg / higher low in a down leg: a fact, not a reversal)
  breach_unconfirmed      (price beyond the protected reference, no confirmed invalidation by the frame's own rule)
  reclaimed      (back inside after a breach: failed breach)
  invalidated    (the frame's own confirmed break; next direction NOT assumed)
  range / mixed / unknown (structure reading), gap_unresolved
"""
from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import adapters as A
from movement import ALL_TF, Bar as MBar, HistoricM5Structure, MovementContext, Reference, Structure
from swing_ledger import Bar as LBar, SwingLedger

from analyser.indicators import last_candles
from planner.structure import structure as p_structure, swings as p_swings

UTC = timezone.utc
FRAMES = ALL_TF                      # ("1w", "1d", "4h", "1h", "5m")
MISSING_RULES = {
    "1w": "no approved weekly swing/break rule: research reading from Williams W1 + P-B12 sequence; no break event",
    "1d": "no approved daily range rule (range never asserted on 1d)",
    "4h": "no approved 4h range rule (range never asserted on 4h)",
    "5m": "no approved M5 range or break rule in the strict 3/3 comparator",
}


# ---- point-in-time providers -------------------------------------------------------------------------------------

def _r(sw, src):
    return Reference(sw.price, sw.known_utc, src, sw.candle_utc)


class D1Provider:
    """The planner's daily structure at each daily close (analyser/context.py, planner/assess.py read)."""
    SRC = "planner.structure.structure 1d"

    def __init__(self, s, store):
        self.s, self.store, self._last_break = s, store, None
        self.late: dict = {}                 # candle end -> read point, for candles the builder stored late

    def fact(self, t, candles=None) -> tuple[Structure, object]:
        cs = candles if candles is not None else \
            [c for c in last_candles(self.store, "1d", t, self.s.indicators.history_candles)
             if self.late.get(c.end, c.end) <= t]
        found = p_swings(self.s, cs, "1d")
        st = p_structure(self.s, cs, "1d", found)
        hs, ls = st.highs, st.lows
        kw = dict(swing_high=_r(hs[-1], "1d swing high") if hs else None,
                  swing_low=_r(ls[-1], "1d swing low") if ls else None)
        b = None if st.broken is None else (st.broken[0], st.broken[2].candle_utc)
        first_break = b is not None and b != self._last_break
        self._last_break = b
        if st.sequence in ("up", "down") and len(hs) >= 2 and len(ls) >= 2:
            o, p = (ls[0], ls[-1]) if st.sequence == "up" else (hs[0], hs[-1])
            return Structure("1d", t, st.sequence, self.SRC, _r(o, "1d origin swing"), _r(p, "1d protecting swing"),
                             invalidates_previous=first_break, **kw), st
        return Structure("1d", t, "mixed" if len(hs) >= 2 and len(ls) >= 2 else "unknown", self.SRC, **kw), st


class W1Provider:
    """Research reading (see module text): Williams W1 formations on weekly candles + P-B12 sequence."""
    SRC = "williams W1 weekly + P-B12 sequence (research; no approved weekly rule)"

    def __init__(self, s, ledger: SwingLedger):
        self.s, self.ledger = s, ledger

    def fact(self, t) -> Structure:
        refs = sorted((p.ref for p in self.ledger.references_asof(t)), key=lambda r: r.formation)
        known = {p.ref.id: p.known_at for p in self.ledger.history if p.rank == 1}
        hs = [r for r in refs if r.side == "high"][-2:]
        ls = [r for r in refs if r.side == "low"][-2:]
        R = lambda r, src: Reference(r.price, known[r.id], src, None)   # ledger keeps candle END identity only
        kw = dict(swing_high=R(hs[-1], "1w W1 high") if hs else None, swing_low=R(ls[-1], "1w W1 low") if ls else None)
        if len(hs) < 2 or len(ls) < 2:
            return Structure("1w", t, "unknown", self.SRC, **kw)
        if hs[1].price > hs[0].price and ls[1].price > ls[0].price:
            return Structure("1w", t, "up", self.SRC, R(ls[0], "1w origin W1 low"), R(ls[1], "1w protecting W1 low"), **kw)
        if hs[1].price < hs[0].price and ls[1].price < ls[0].price:
            return Structure("1w", t, "down", self.SRC, R(hs[0], "1w origin W1 high"), R(hs[1], "1w protecting W1 high"), **kw)
        return Structure("1w", t, "mixed", self.SRC, **kw)


# ---- phases --------------------------------------------------------------------------------------------------------

DEFINING = {
    "first_observed_extreme": "continuation", "extension": "continuation",
    # raw crossings (tick or bar) define nothing on their own: only breach EPISODES do (see Episodes)
    "breach_episode_open": "breach_unconfirmed", "breach_held_at_m5_close": "breach_held",
    "failed_breach_closed_inside": "reclaimed",
    "structural_invalidation": "invalidated",
    "structure_range": "range", "structure_mixed": "mixed", "structure_unknown": "unknown",
}


class Phases:
    """Latest defining event per frame -> phase, with provenance. Reads foundation events only."""

    def __init__(self, ctx: MovementContext):
        self.ctx = ctx
        self.cur = {tf: ("unknown", None) for tf in ctx.frames}
        self.prev_leg = {tf: None for tf in ctx.frames}       # (direction, invalidated) before each establishment

    def before_structure(self, tf):
        leg = self.ctx.frames[tf].leg
        self.prev_leg[tf] = None if leg is None else (leg.direction, leg.invalidated)

    def on(self, ev) -> str | None:
        tf, k = ev.timeframe, ev.kind
        leg = self.ctx.frames[tf].leg
        ph = None
        if k == "structure_established":
            prev = self.prev_leg[tf]
            ph = ("established" if prev is None else "restored" if prev == (leg.direction, True)
                  else "opposite_established" if prev[0] != leg.direction else "established")
        elif k in ("lower_high", "higher_low") and leg and not leg.invalidated and \
                ((leg.direction == "up") == (k == "lower_high")):
            ph = "failed_extension_swing"
        elif k in DEFINING:
            ph = DEFINING[k]
            if ph in ("range", "mixed", "unknown") and leg and not leg.invalidated:
                ph = None              # a mixed/range READING never deletes the last established leg's phase
        if ph is None:
            return None
        self.cur[tf] = (ph, ev)
        return ph

    def now(self, tf) -> str:
        f = self.ctx.frames[tf]
        ph, ev = self.cur[tf]
        if f.quality == "gap" and f.leg is not None and not f.leg.invalidated:
            return "gap_unresolved"
        if ph == "continuation" and f.leg and f.last_price is not None and f.leg.extreme is not None \
                and f.last_price != f.leg.extreme and not f.leg.breach:
            return "correction"
        return ph


# ---- premise read contract (for the research strategy runner) ------------------------------------------------------

SUPPORT = {"continuation", "established", "restored", "opposite_established", "correction", "reclaimed"}
AGAINST = {"breach_unconfirmed", "breach_held", "invalidated", "failed_extension_swing"}


class Episodes:
    """Groups raw crossings of a frame's protected reference into one breach EPISODE (no number added):
    opens at the first observation beyond (tick time, or bar end without ticks); every later raw breach/reclaim inside
    it only updates the furthest excursion; it is resolved by
      * the completed M5 close back inside   -> failed_breach_closed_inside (wick/tick visit only)
      * the completed M5 close still beyond  -> breach_held_at_m5_close (stays open; once per episode)
      * the frame's own structure (invalidation, new leg, new protection) -> episode_superseded
    The M5 close is price evidence relative to the frame's reference, never the frame's structural rule."""

    RAW_OUT = ("protection_breach_observed", "beyond_protection_at_observation")

    def __init__(self, ctx):
        self.ctx = ctx
        self.open: dict = {}
        self.closed: list[dict] = []
        self.raw = 0

    def on_raw(self, e):
        from movement import Event
        out = []
        if e.kind in self.RAW_OUT + ("protection_reclaim_observed", "inside_after_gap"):
            self.raw += 1
        if e.kind in self.RAW_OUT:
            ep = self.open.get(e.timeframe)
            if ep is None:
                leg = self.ctx.frames[e.timeframe].leg
                ep = dict(tf=e.timeframe, opened=e.known, open_price=e.price, ref=e.reference, leg=leg.direction,
                          furthest=e.price, crossings=1, held_reported=False)
                self.open[e.timeframe] = ep
                out.append(Event(e.timeframe, e.known, "breach_episode_open", e.price, e.reference, e.detail))
            else:
                ep["crossings"] += 1
        elif e.kind in ("structural_invalidation", "structure_established", "protection_updated"):
            ep = self.open.pop(e.timeframe, None)
            if ep:
                ep.update(resolved=e.known, how="superseded:" + e.kind)
                self.closed.append(ep)
                out.append(Event(e.timeframe, e.known, "episode_superseded", ep["open_price"], ep["ref"], e.kind))
        return out

    def track(self, tf, price):
        ep = self.open.get(tf)
        if ep is not None and price is not None:
            far = price < ep["furthest"] if ep["leg"] == "up" else price > ep["furthest"]
            if far:
                ep["furthest"] = price

    def at_m5_close(self, t, close):
        from movement import Event
        out = []
        for tf, ep in list(self.open.items()):
            f = self.ctx.frames[tf]
            beyond = f.leg is not None and not f.leg.invalidated and (
                close < ep["ref"].price if ep["leg"] == "up" else close > ep["ref"].price)
            if not beyond:
                ep.update(resolved=t, how="m5_close_inside", close=close)
                self.closed.append(self.open.pop(tf))
                out.append(Event(tf, t, "failed_breach_closed_inside", close, ep["ref"],
                                 f"opened {ep['opened'].isoformat()}, raw crossings {ep['crossings']}"))
            elif not ep["held_reported"]:
                ep["held_reported"] = True
                ep["held_at"] = t
                out.append(Event(tf, t, "breach_held_at_m5_close", close, ep["ref"],
                                 f"opened {ep['opened'].isoformat()}, raw crossings {ep['crossings']}"))
        return out


def premise_evidence(observer, tf: str, direction: str) -> dict:
    """What the frame's references and observed price events say about ONE premise (tf, up/down).
    Returns support / contradict / unresolved with the defining event; never a permission."""
    f = observer.ctx.frames[tf]
    ph = observer.phases.now(tf)
    _, ev = observer.phases.cur[tf]
    leg = f.leg
    if leg is None or ph in ("unknown", "mixed", "gap_unresolved") or (leg.invalidated and ph == "invalidated"):
        verdict = "unresolved"
    elif ph == "range":
        verdict = "unresolved"
    else:
        same = leg.direction == direction
        verdict = ("support" if ph in SUPPORT else "contradict") if same else \
            ("contradict" if ph in SUPPORT and ph != "reclaimed" else "support" if ph in AGAINST else "unresolved")
    return dict(timeframe=tf, premise=direction, verdict=verdict, phase=ph,
                leg=None if leg is None else leg.direction, protected=None if leg is None else leg.protected,
                evidence=None if ev is None else _ev(ev))


# ---- the observer -------------------------------------------------------------------------------------------------

def _ev(e):
    r = e.reference
    return dict(t=e.known.isoformat(), tf=e.timeframe, kind=e.kind,
                price=None if e.price is None else str(e.price),
                ref=None if r is None else dict(price=str(r.price), known=r.known.isoformat(),
                                                pivot=None if r.pivot is None else r.pivot.isoformat(), source=r.source),
                detail=e.detail)


class FiveScaleObserver:
    """Feeds the same price stream (ticks where recorded, else completed bars) and the providers' structure to one
    MovementContext. Deterministic: the same inputs give the same trace."""

    def __init__(self, s, store, h1, h4):
        self.s, self.store = s, store
        self.ctx = MovementContext(Decimal(s.market.points_per_pip), s.chart.price, timeframes=FRAMES)
        self.phases = Phases(self.ctx)
        self.episodes = Episodes(self.ctx)
        self.trace: list[dict] = []
        self.ledgers = {tf: SwingLedger(tf) for tf in FRAMES}
        self.m5src = HistoricM5Structure()
        self.h1p = A.H1Provider(s, h1)
        self.h4f = {}
        self.h4_key = object()
        self.d1p = D1Provider(s, store)
        self.w1p = W1Provider(s, self.ledgers["1w"])
        self.h1_by_end = {c.end: c for c in h1}
        self.h4_by_end = {c.end: c for c in h4}
        self.d1_by_end: dict = {}
        self.w1_by_end: dict = {}
        self.prev5 = None

    def _emit(self, events, source="price"):
        for e in events:
            ph = self.phases.on(e)
            d = _ev(e)
            d["phase"] = ph
            d["via"] = source
            self.trace.append(d)
            if source != "episode":
                self._emit(self.episodes.on_raw(e), "episode")

    def _ledger(self, tf, c, known=None):
        side = self.s.chart.price
        for p in self.ledgers[tf].update(LBar(c.end, getattr(c, f"{side}_high"), getattr(c, f"{side}_low"),
                                              known or c.end)):
            self.trace.append(dict(t=p.known_at.isoformat(), tf=tf, kind=f"williams_W{p.rank}_{p.ref.side}",
                                   price=str(p.ref.price), ref=dict(formation=p.ref.formation.isoformat()),
                                   detail="reference fact (rank promotion, not direction)", phase=None, via="ledger"))

    def _structure(self, fact, via):
        if fact.timeframe in ("1w", "1d", "4h"):
            self.trace.append(dict(t=fact.asof.isoformat(), tf=fact.timeframe, kind="structure_read",
                                   price=None, ref=None if fact.protected is None else dict(
                                       price=str(fact.protected.price), known=fact.protected.known.isoformat(),
                                       pivot=None, source=fact.protected.source),
                                   detail=f"{fact.direction} | {fact.source}", phase=None, via=via))
        self.phases.before_structure(fact.timeframe)
        self._emit(self.ctx.structure(fact), via)

    def preload_weekly(self, until):
        """Completed weekly candles before the run start: Williams ledger warm-up (point in time by candle end)."""
        for c in last_candles(self.store, "1w", until, 10_000):
            self._ledger("1w", c)

    def quote(self, t, bid, offer):
        if offer < bid:
            return
        self._emit(self.ctx.quote(t, buy=offer, sell=bid), "tick")

    def five_minute_close(self, c, ticks):
        """One completed M5 bar: price first (its ticks, or the bar at its end), then structure known at c.end."""
        if self.prev5 is not None and c.start != self.prev5.end:
            self.ctx.mark_gap(c.start)
            self.trace.append(dict(t=c.start.isoformat(), tf="*", kind="gap", price=None, ref=None,
                                   detail=f"no M5 bars {self.prev5.end.isoformat()}..{c.start.isoformat()}",
                                   phase=None, via="store"))
        if ticks:
            for t, bid, offer in ticks:
                self.quote(t, bid, offer)
        else:
            self._emit(self.ctx.closed_bar(c.end, high=c.sell_high if self.s.chart.price == "sell" else c.buy_high,
                                           low=c.sell_low if self.s.chart.price == "sell" else c.buy_low,
                                           close=c.sell_close if self.s.chart.price == "sell" else c.buy_close),
                       "bar")
        t = c.end
        close = getattr(c, f"{self.s.chart.price}_close")
        for tf in list(self.episodes.open):
            self.episodes.track(tf, getattr(c, f"{self.s.chart.price}_low") if self.episodes.open[tf]["leg"] == "up"
                                else getattr(c, f"{self.s.chart.price}_high"))
        self._emit(self.episodes.at_m5_close(t, close), "episode")
        # 5m
        self._ledger("5m", c)
        self._structure(self.m5src.advance(MBar(c.start, c.end, c.sell_high, c.sell_low, c.sell_close)), "5m close")
        # 1h (Market Context hourly layer steps on every M5 close, as in production)
        st, _ = self.h1p.step(c)
        if t in self.h1_by_end:
            self._ledger("1h", self.h1_by_end[t])
        self._structure(self.h1p.structure(t, st), "1h provider")
        # 4h at its close
        if t in self.h4_by_end:
            self._ledger("4h", self.h4_by_end[t])
            ds = self.h4f.get(t)
            if ds is not None:
                self._structure(A.h4_structure(t, ds, key=self.h4_key), "4h close")
        # 1d / 1w at their closes (store candles; end <= t)
        if t in self.d1_by_end:
            self._ledger("1d", self.d1_by_end[t], t)
            fact, _ = self.d1p.fact(t)
            self._structure(fact, "1d close")
        if t in self.w1_by_end:
            self._ledger("1w", self.w1_by_end[t], t)
            self._structure(self.w1p.fact(t), "1w close")
        self.prev5 = c

    def side_by_side(self) -> dict:
        snap = self.ctx.snapshot()
        out = {}
        for tf in FRAMES:
            v = snap[tf]
            out[tf] = dict(structure=v["structure"], leg=v["last_established"], phase=self.phases.now(tf),
                           protected=None if v["protected"] is None else str(v["protected"].price),
                           origin=None if v["origin"] is None else str(v["origin"].price),
                           extreme=None if v["observed_extreme"] is None else str(v["observed_extreme"]),
                           retrace_pips=None if v["retracement_pips"] is None else str(round(v["retracement_pips"], 1)),
                           quality=v["quality"])
        return out


def available_at(s, c, m5_starts) -> datetime:
    """When prices/builder.build_due would have stored candle c: at its end if it has every expected part, else at the
    first later 5-minute candle (moved on) or wait_for_late_candle_seconds after its end, whichever comes first.
    m5_starts: sorted starts of the stored 5-minute candles. The moment is then read at the first M5 close >= it."""
    if c.parts >= c.expected_parts:
        return c.end
    from bisect import bisect_left
    i = bisect_left(m5_starts, c.end)
    moved = m5_starts[i] + timedelta(minutes=5) if i < len(m5_starts) else None
    late = c.end + timedelta(seconds=s.candles.wait_for_late_candle_seconds)
    return min(x for x in (moved, late) if x is not None)


def warm_start(s, store, observer, start, h4=None, h4_replay=timedelta(weeks=4)):
    """Rebuild the higher frames' records at `start` by replaying, in time order, every structure reading the
    providers would have published from the stored completed candles (no price observation in the warm-up past):
    1w at every weekly close in the store, 1d at every daily close in the store, 4h at every 4-hour close in the
    last h4_replay (its 8-week swing window is complete there). So the LAST ESTABLISHED leg of each frame is the
    same whatever the start (defect found 19 Dec: reading only the latest fact lost a leg carried through 'mixed')."""
    W = last_candles(store, "1w", start, 10_000)
    Dl = last_candles(store, "1d", start, 10_000)
    pts = [(c.end, 0, "1w", c) for c in W] + [(c.end, 1, "1d", i) for i, c in enumerate(Dl)]
    if h4:
        pts += [(t, 2, "4h", ds) for t, ds, _, _ in A.h4_facts(s, h4, start - h4_replay, start)
                if t < start]
    hist = s.indicators.history_candles
    for t, _, tf, x in sorted(pts, key=lambda p: (p[0], p[1])):
        if tf == "1w":
            observer._ledger("1w", x)
            observer._structure(observer.w1p.fact(t), "1w warm")
        elif tf == "1d":
            observer._ledger("1d", Dl[x])
            fact, _ = observer.d1p.fact(t, Dl[max(0, x + 1 - hist):x + 1])
            observer._structure(fact, "1d warm")
        else:
            observer._structure(A.h4_structure(t, x, key=observer.h4_key), "4h warm")
    seed_extremes(s, store, observer, start)


def seed_extremes(s, store, observer, start):
    """Position within the parent move: each established leg's extreme so far, from COMPLETED hourly candles
    (chart side) between the time its origin became known and `start`; time = end of the hourly candle holding it.
    OHLC never gives an intrabar time, so retrace_to is left unknown. Recorded in the trace as 'extreme_seeded'."""
    side = s.chart.price
    for tf, f in observer.ctx.frames.items():
        leg = f.leg
        if leg is None or leg.invalidated or tf == "5m" or leg.origin.known >= start:
            continue
        hs = store.read_range("1h", leg.origin.known, start)
        hs = [c for c in hs if c.start >= leg.origin.known and c.end <= start]
        if not hs:
            continue
        up = leg.direction == "up"
        c = max(hs, key=lambda c: getattr(c, f"{side}_high")) if up else min(hs, key=lambda c: getattr(c, f"{side}_low"))
        leg.extreme = getattr(c, f"{side}_high" if up else f"{side}_low")
        leg.extreme_known = c.end
        observer.trace.append(dict(t=start.isoformat(), tf=tf, kind="extreme_seeded", price=str(leg.extreme),
                                   ref=dict(price=str(leg.origin.price), known=leg.origin.known.isoformat(),
                                            pivot=None, source=leg.origin.source),
                                   detail=f"from {len(hs)} completed 1h candles since the origin was known; "
                                          f"extreme candle ended {c.end.isoformat()}", phase=None, via="warm"))


def run(start: datetime, end: datetime, warm: timedelta = timedelta(days=7), ticks: bool = False,
        snapshot_every: timedelta = timedelta(hours=1), local: bool = False):
    """The observer over [start - warm, end]. Returns (observer, rows) where rows are side-by-side snapshots."""
    s = A.settings()
    st = A.store(s)
    w0 = start - warm
    m5, h1, h4 = A.load(s, st, w0, end)
    ob = FiveScaleObserver(s, st, h1, h4)
    if local:
        attach_local(ob)
    ob.h4f = {t: ds for t, ds, _, _ in A.h4_facts(s, h4, w0, end)}
    starts = [c.start for c in m5]
    ends = [c.end for c in m5]
    from bisect import bisect_left

    def read_point(c):                  # the first M5 close at or after the builder's availability
        av = available_at(s, c, starts)
        i = bisect_left(ends, av)
        return ends[i] if i < len(ends) else None
    ob.d1_by_end, ob.w1_by_end, ob.late_candles = {}, {}, []
    for tf, dst, back in (("1d", ob.d1_by_end, timedelta(0)), ("1w", ob.w1_by_end, timedelta(days=7))):
        for c in st.read_range(tf, w0 - back, end):
            if w0 < c.end <= end:
                rp = read_point(c)
                if rp is not None:
                    dst[rp] = c
                    if rp != c.end:
                        ob.late_candles.append((tf, c.end, rp, c.parts, c.expected_parts))
                        if tf == "1d":
                            ob.d1p.late[c.end] = rp
    warm_start(s, st, ob, w0, h4)
    rows = []
    nxt = start
    ob.readings = {tf: A.Recorder() for tf in FRAMES}
    ob.m5 = m5
    ob.tick_bars = 0
    for c in m5:
        tk = A.ticks_between(c.start, c.end) if ticks else []
        ob.tick_bars += bool(tk)
        ob.five_minute_close(c, tk)
        for tf in FRAMES:
            ob.readings[tf].put(c.end, A.readings_of(ob.ctx, tf))
        if c.end >= nxt and c.end >= start:
            rows.append((c.end, ob.side_by_side()))
            while nxt <= c.end:
                nxt += snapshot_every
    return ob, rows


def jsonable(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, datetime):
        return o.isoformat()
    if is_dataclass(o):
        return asdict(o)
    raise TypeError(type(o))


def dump(path, obj):
    path.write_text(json.dumps(obj, default=jsonable, indent=1))


# ---- Build 1b: episodes on the frame's latest Williams W1 reference against its leg (PREREGISTRATION_BUILD1B) ------

class LocalEpisodes:
    """Same episode rules as Episodes, but the reference is the latest W1 formation AGAINST the frame's established
    leg known at the moment (W1 low for an up leg, W1 high for a down leg). Bar-only: close beyond -> held episode;
    wick beyond, close inside -> failed visit."""

    def __init__(self, ctx, ledgers):
        self.ctx, self.ledgers = ctx, ledgers
        self.open: dict = {}
        self.closed: list[dict] = []
        self.raw = 0

    def ref(self, tf):
        leg = self.ctx.frames[tf].leg
        if leg is None or leg.invalidated:
            return None, None
        side = "low" if leg.direction == "up" else "high"
        w1 = [p for p in self.ledgers[tf].history if p.rank == 1 and p.ref.side == side]
        return (w1[-1], leg.direction) if w1 else (None, leg.direction)

    def _beyond(self, d, price, ref):
        return price < ref if d == "up" else price > ref

    def _close(self, tf, t, how):
        ep = self.open.pop(tf)
        ep.update(resolved=t, how=how)
        self.closed.append(ep)

    def observe(self, t, price):
        """A tick (chart-side price)."""
        for tf in self.ctx.frames:
            p, d = self.ref(tf)
            ep = self.open.get(tf)
            if ep is not None and (p is None or ep["ref_id"] != p.ref.id or ep["leg"] != d):
                self._close(tf, t, "superseded:reference_or_leg")
                ep = None
            if p is None:
                continue
            b = self._beyond(d, price, p.ref.price)
            if ep is None and b:
                self.raw += 1
                self.open[tf] = dict(tf=tf, opened=t, open_price=price, ref=p.ref, ref_id=p.ref.id, leg=d,
                                     crossings=1, held_reported=False, mode="tick", inside=False)
            elif ep is not None:
                if b and ep["inside"]:
                    ep["crossings"] += 1
                    self.raw += 1
                ep["inside"] = not b

    def m5_close(self, t, close, high, low, bar_mode):
        for tf in self.ctx.frames:
            p, d = self.ref(tf)
            ep = self.open.get(tf)
            if ep is not None and (p is None or ep["ref_id"] != p.ref.id or ep["leg"] != d):
                self._close(tf, t, "superseded:reference_or_leg")
                ep = None
            if p is None:
                continue
            if bar_mode and ep is None:
                if self._beyond(d, close, p.ref.price):
                    self.open[tf] = dict(tf=tf, opened=t, open_price=close, ref=p.ref, ref_id=p.ref.id, leg=d,
                                         crossings=1, held_reported=True, held_at=t, mode="bar", inside=False)
                elif self._beyond(d, low if d == "up" else high, p.ref.price):
                    self.closed.append(dict(tf=tf, opened=t, open_price=low if d == "up" else high, ref=p.ref,
                                            ref_id=p.ref.id, leg=d, crossings=1, held_reported=False, mode="bar",
                                            resolved=t, how="m5_close_inside"))
                continue
            if ep is None:
                continue
            if not self._beyond(d, close, p.ref.price):
                self._close(tf, t, "m5_close_inside")
            elif not ep["held_reported"]:
                ep["held_reported"], ep["held_at"] = True, t


def attach_local(ob):
    ob.local = LocalEpisodes(ob.ctx, ob.ledgers)
    q, f = ob.quote, ob.five_minute_close

    def quote(t, bid, offer):
        q(t, bid, offer)
        if offer >= bid:
            ob.local.observe(t, bid if ob.s.chart.price == "sell" else offer)

    def five(c, ticks):
        f(c, ticks)
        side = ob.s.chart.price
        ob.local.m5_close(c.end, getattr(c, f"{side}_close"), getattr(c, f"{side}_high"), getattr(c, f"{side}_low"),
                          bar_mode=not ticks)
    ob.quote, ob.five_minute_close = quote, five
    return ob
