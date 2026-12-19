"""Offline movement-observation foundation. No execution, storage or service hooks.

Inputs to the W1/D1/4H/1H layers are externally established, point-in-time structural
facts from existing AutoBot providers, not direction guessed from ticks.
The optional M5 comparator uses the historical strict three-bar swing rule.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Literal

D = Decimal
TF = ("4h", "1h", "5m")  # v1 default: preserve existing callers
ALL_TF = ("1w", "1d", *TF)
Direction = Literal["up", "down", "mixed", "unknown", "range"]


def dt(t):
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return t


def px(p):
    p = D(str(p))
    if not p.is_finite() or p <= 0:
        raise ValueError("invalid price")
    return p


@dataclass(frozen=True)
class Reference:
    price: Decimal
    known: datetime
    source: str
    pivot: datetime | None = None

    def __post_init__(self):
        object.__setattr__(self, "price", px(self.price))
        dt(self.known)
        if not self.source or (self.pivot is not None and dt(self.pivot) > self.known):
            raise ValueError("bad reference")


@dataclass(frozen=True)
class Structure:
    timeframe: str
    asof: datetime  # time actually available to the reader
    direction: Direction
    source: str
    origin: Reference | None = None
    protected: Reference | None = None
    upper: Reference | None = None
    lower: Reference | None = None
    invalidates_previous: bool = False
    swing_high: Reference | None = None
    swing_low: Reference | None = None
    # Source-confirmed new opposing swing sequence, not a mere price breach.
    # Can also re-establish a direction following a confirmed invalidation.

    def __post_init__(self):
        dt(self.asof)
        if self.timeframe not in ALL_TF or self.direction not in ("up","down","mixed","unknown","range") or not self.source:
            raise ValueError("invalid structure")
        for r in (self.origin, self.protected, self.upper, self.lower, self.swing_high, self.swing_low):
            if r is not None and r.known > self.asof:
                raise ValueError("future reference")
        if self.direction in ("up","down") and (self.origin is None or self.protected is None):
            raise ValueError("direction requires origin and protection")
        if self.direction == "range" and (
            self.upper is None or self.lower is None or self.lower.price >= self.upper.price
        ):
            raise ValueError("range needs ordered, established boundaries")
        if self.upper and self.lower and self.lower.price >= self.upper.price:
            raise ValueError("unordered boundaries")

    def signature(self):
        return (self.direction, self.source, self.origin, self.protected,
                self.upper, self.lower, self.invalidates_previous, self.swing_high, self.swing_low)


@dataclass(frozen=True)
class Event:
    timeframe: str
    known: datetime
    kind: str
    price: Decimal | None = None
    reference: Reference | None = None
    detail: str = ""


@dataclass
class Leg:
    direction: Literal["up", "down"]
    origin: Reference
    protected: Reference
    established: datetime
    extreme: Decimal | None = None
    extreme_known: datetime | None = None
    retrace_to: Decimal | None = None
    breach: bool = False
    invalidated: bool = False
    invalidated_at: datetime | None = None
    ended: datetime | None = None


@dataclass
class Frame:
    timeframe: str
    structure: Structure | None = None
    leg: Leg | None = None
    history: list[Leg] = field(default_factory=list)
    last_price: Decimal | None = None
    last_observed: datetime | None = None
    quality: str = "unobserved"
    range_position: str | None = None
    path_complete: bool = False  # origin may predate start of observations

    def update(self, fact: Structure) -> list[Event]:
        old = self.structure
        if old is not None and old.signature() == fact.signature():
            # A later publication of identical evidence is not another movement.
            self.structure = fact
            return []
        out = []
        # Confirmed swing observations; lower high / higher low are facts,
        # not automatic exhaustion or reverse-direction declarations.
        if old:
            for side, new, prior in (("high", fact.swing_high, old.swing_high),
                                     ("low", fact.swing_low, old.swing_low)):
                if new and prior and new != prior and new.known > prior.known:
                    relation = "higher" if new.price > prior.price else "lower" if new.price < prior.price else "equal"
                    out.append(Event(self.timeframe, fact.asof, relation+"_"+side,
                                     new.price, prior, "confirmed swing comparison"))
        if fact.invalidates_previous and self.leg and not self.leg.invalidated:
            self.leg.invalidated = True
            self.leg.invalidated_at = fact.asof
            out.append(Event(self.timeframe, fact.asof, "structural_invalidation",
                             reference=self.leg.protected, detail=fact.source))
        if fact.direction in ("up", "down"):
            if self.leg is None or self.leg.direction != fact.direction or self.leg.invalidated:
                # Do not treat an invalidation plus the old direction as a renewal.
                fresh_after_invalidation = (
                    not self.leg or not self.leg.invalidated or
                    max(fact.origin.known, fact.protected.known) > self.leg.invalidated_at
                )
                # An authoritative same-instant break AND a newly demonstrated
                # opposite structure may arrive in one source update.
                simultaneous_opposite = bool(
                    self.leg and fact.invalidates_previous and
                    self.leg.direction != fact.direction and
                    max(fact.origin.known, fact.protected.known) == fact.asof
                )
                if (not fact.invalidates_previous and fresh_after_invalidation) or simultaneous_opposite:
                    if self.leg:
                        self.leg.ended = fact.asof
                        self.history.append(self.leg)
                    self.leg = Leg(fact.direction, fact.origin, fact.protected, fact.asof)
                    self.last_price = None
                    self.path_complete = False  # no complete origin-to-now tick path claimed
                    out.append(Event(self.timeframe, fact.asof, "structure_established",
                                     reference=fact.origin, detail=fact.source))
            elif fact.protected != self.leg.protected:
                # Provider owns protection; a reference change cannot constitute
                # a price crossing or silently carry over an old breach.
                self.leg.protected = fact.protected
                self.leg.breach = False
                self.last_price = None  # next price is an observation, not a crossing
                out.append(Event(self.timeframe, fact.asof, "protection_updated",
                                 reference=fact.protected, detail=fact.source))
        if old is None or (old.upper, old.lower) != (fact.upper, fact.lower):
            self.range_position = None
        self.structure = fact
        if fact.direction in ("range", "mixed", "unknown"):
            out.append(Event(self.timeframe, fact.asof, "structure_" + fact.direction,
                             detail=fact.source))
        return out

    def gap(self):
        self.last_price = None
        self.range_position = None
        self.quality = "gap"
        self.path_complete = False

    def observe(self, at: datetime, close: Decimal, high: Decimal, low: Decimal,
                quality: str) -> list[Event]:
        # OHLC inputs are evaluated at close availability only. Their intra-bar
        # order, high/low occurrence time and exact crossing times are unknown.
        out = []
        leg = self.leg
        prev = self.last_price
        if leg and not leg.invalidated:
            up = leg.direction == "up"
            extreme = high if up else low
            if leg.extreme is None or (extreme > leg.extreme if up else extreme < leg.extreme):
                first = leg.extreme is None
                leg.extreme, leg.extreme_known = extreme, at
                # Only close after extreme is guaranteed by a completed OHLC bar;
                # do not treat its opposite extreme as a subsequent retrace.
                leg.retrace_to = close
                out.append(Event(self.timeframe, at,
                                 "first_observed_extreme" if first else "extension",
                                 extreme, detail=quality))
            elif leg.retrace_to is None or (close < leg.retrace_to if up else close > leg.retrace_to):
                leg.retrace_to = close
            boundary = leg.protected.price
            beyond = close < boundary if up else close > boundary
            bar_beyond = low < boundary if up else high > boundary
            if beyond and not leg.breach:
                kind = "beyond_protection_at_observation" if prev is None else "protection_breach_observed"
                out.append(Event(self.timeframe, at, kind, close, leg.protected, quality))
                leg.breach = True
            elif not beyond and leg.breach:
                kind = "inside_after_gap" if prev is None else "protection_reclaim_observed"
                out.append(Event(self.timeframe, at, kind, close, leg.protected, quality))
                leg.breach = False
            elif bar_beyond and not beyond and quality == "bar_close":
                out.append(Event(self.timeframe, at, "wick_beyond_close_inside",
                                 low if up else high, leg.protected, "bar order/time unknown"))
        fact = self.structure
        if fact and fact.direction == "range":
            position = "above" if close > fact.upper.price else "below" if close < fact.lower.price else "inside"
            if position != self.range_position:
                out.append(Event(self.timeframe, at, "range_position_" + position, close,
                                 fact.upper if position == "above" else fact.lower if position == "below" else None,
                                 quality))
                self.range_position = position
        self.last_price, self.last_observed, self.quality = close, at, quality
        return out

    def snapshot(self, ppp: Decimal):
        leg = self.leg
        structural = self.structure.direction if self.structure else "unknown"
        local = "unresolved"
        if leg:
            if leg.invalidated:
                local = "invalidated"
            elif self.quality == "gap":
                local = "gap_unresolved"
            elif leg.breach:
                local = "protection_breached"
            elif leg.extreme is not None and self.last_price is not None:
                local = "at_extreme" if self.last_price == leg.extreme else "retracing"
        retrace = None
        if leg and not leg.invalidated and leg.extreme is not None and self.last_price is not None:
            retrace = abs(leg.extreme - self.last_price) / ppp
        travelled = None
        if leg and leg.extreme is not None:
            travelled = (leg.extreme - leg.origin.price if leg.direction == "up"
                         else leg.origin.price - leg.extreme) / ppp
        return dict(timeframe=self.timeframe, structure=structural,
                    last_established=None if not leg else leg.direction,
                    local_position=local, origin=None if not leg else leg.origin,
                    protected=None if not leg else leg.protected,
                    established=None if not leg else leg.established,
                    observed_extreme=None if not leg else leg.extreme,
                    extreme_known=None if not leg else leg.extreme_known,
                    observed_extreme_from_origin_pips=travelled, retracement_pips=retrace,
                    path_complete=self.path_complete,
                    quality=self.quality, last_observed=self.last_observed,
                    range_position=self.range_position, history_count=len(self.history))


class MovementContext:
    """Deterministic common clock, same price events delivered to all enabled layers."""
    def __init__(self, points_per_pip, chart_side="sell", *, timeframes=TF):
        timeframes = tuple(timeframes)
        if not timeframes or any(tf not in ALL_TF for tf in timeframes) or len(set(timeframes)) != len(timeframes):
            raise ValueError("invalid or duplicate movement timeframes")
        self.ppp = px(points_per_pip)
        if chart_side not in ("buy", "sell"):
            raise ValueError("chart side must match AutoBot buy or sell reference")
        self.chart_side = chart_side
        self.frames = {tf: Frame(tf) for tf in timeframes}
        self.clock = None

    def _advance(self, at):
        dt(at)
        if self.clock is not None and at < self.clock:
            raise ValueError("out-of-order observation; do not rewrite history")
        self.clock = at

    def structure(self, fact):
        if fact.timeframe not in self.frames:
            raise ValueError("structure supplied for a disabled timeframe")
        self._advance(fact.asof)
        return self.frames[fact.timeframe].update(fact)

    def mark_gap(self, at):
        self._advance(at)
        for frame in self.frames.values():
            frame.gap()

    def quote(self, at, *, buy, sell, usable=True):
        # Existing upstream price freshness / quality rules belong to the caller.
        if not usable:
            self.mark_gap(at)
            return []
        buy, sell = px(buy), px(sell)
        if buy < sell:
            raise ValueError("crossed bid/offer")
        self._advance(at)
        p = sell if self.chart_side == "sell" else buy
        return self._observe(at, p, p, p, "quote")

    def closed_bar(self, end, *, high, low, close):
        """Use only after the bar is available; chart-side OHLC, never OHLC ticks."""
        high, low, close = px(high), px(low), px(close)
        if not low <= close <= high:
            raise ValueError("invalid OHLC")
        self._advance(end)
        return self._observe(end, close, high, low, "bar_close")

    def _observe(self, at, close, high, low, quality):
        out = []
        for f in self.frames.values():
            out.extend(f.observe(at, close, high, low, quality))
        return out

    def snapshot(self):
        return {tf: f.snapshot(self.ppp) for tf, f in self.frames.items()}


@dataclass(frozen=True)
class Bar:
    start: datetime
    end: datetime
    high: Decimal
    low: Decimal
    close: Decimal

    def __post_init__(self):
        if dt(self.end) - dt(self.start) != timedelta(minutes=5):
            raise ValueError("expected completed 5m bar")
        for key in ("high", "low", "close"):
            object.__setattr__(self, key, px(getattr(self,key)))
        if not self.low <= self.close <= self.high:
            raise ValueError("invalid OHLC")


class HistoricM5Structure:
    """Research comparator: original NMS strict three bars either side, HH/HL
    or LH/LL. This is not a tuned candidate or a replacement for the complete
    historic NMS (no indicator gating, CHoCH override, session scoring/TTL).
    """
    def __init__(self):
        self.bars = []
        self.highs = []
        self.lows = []
        self.previous = None

    def advance(self, bar: Bar):
        if self.previous is not None and bar.start < self.previous.end:
            raise ValueError("overlapping M5 bars")
        if self.previous is not None and bar.start != self.previous.end:
            self.bars.clear(); self.highs.clear(); self.lows.clear()
            # History with an unobserved gap cannot confirm a swing.
        self.previous = bar
        self.bars.append(bar)
        self.bars = self.bars[-7:]
        if len(self.bars) != 7:
            return Structure("5m", bar.end, "unknown", "historic NMS swing shape",
                             swing_high=self.highs[-1] if self.highs else None,
                             swing_low=self.lows[-1] if self.lows else None)
        c = self.bars[3]
        neighbours = self.bars[:3] + self.bars[4:]
        if all(c.high > b.high for b in neighbours):
            self.highs = (self.highs + [Reference(c.high, bar.end,"historic swing high",c.start)])[-2:]
        if all(c.low < b.low for b in neighbours):
            self.lows = (self.lows + [Reference(c.low, bar.end,"historic swing low",c.start)])[-2:]
        if len(self.highs) < 2 or len(self.lows) < 2:
            return Structure("5m", bar.end, "unknown", "historic NMS swing shape",
                             swing_high=self.highs[-1] if self.highs else None,
                             swing_low=self.lows[-1] if self.lows else None)
        h0, h1 = self.highs; l0,l1 = self.lows
        if h1.price > h0.price and l1.price > l0.price:
            return Structure("5m",bar.end,"up","historic NMS HH/HL",origin=l0,protected=l1,swing_high=h1,swing_low=l1)
        if h1.price < h0.price and l1.price < l0.price:
            return Structure("5m",bar.end,"down","historic NMS LH/LL",origin=h0,protected=h1,swing_high=h1,swing_low=l1)
        return Structure("5m",bar.end,"mixed","historic NMS swing shape",swing_high=h1,swing_low=l1)
