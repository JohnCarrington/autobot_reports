"""Isolated integration of the supplied C1/C2/C3 recognition research.

One established campaign per timeframe; C3's independent W1 warning stream
does not confer permission or consume native C1 confirmation. Same quote feeds
the existing five-frame MovementContext. No strategy, orders, indicator gate,
fixed pip threshold or live provider selection. Non-H4 application is exploratory.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal as D
import c1
import c3
from movement import ALL_TF, MovementContext, Reference, Structure, px


def utc(t):
    if isinstance(t, str):
        t = datetime.fromisoformat(t.replace("Z", "+00:00"))
    if not isinstance(t, datetime) or t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("timezone-aware actual timestamp required")
    return t.astimezone(timezone.utc)


class ScaleBar(c1.Bar):
    """Use the existing engine on caller-certified completed non-H4 bars.

    Calendar/availability is the provider's responsibility. Do not reinterpret
    the H4-specific 48-M5 count or UTC four-hour boundary on another timeframe.
    The H4 path still uses the exact original Bar class.
    """
    def __post_init__(self):
        object.__setattr__(self, "end", utc(self.end))
        for k in ("open", "high", "low", "close"):
            object.__setattr__(self, k, c1.price(getattr(self, k)))
        if self.completed is not True or self.observed_count is not None:
            raise ValueError("non-H4 observations must be completed; supply counts separately")
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close):
            raise ValueError("invalid OHLC ordering")


class EvidenceEngine(c3.Engine):
    """Use C3's unchanged joint evidence stream, C1's unchanged state route.

    The C3-S/E/M early acceptance variants are compared separately in validation.
    No C3 policy is silently chosen for the authoritative direction.
    """
    def _state(self, i, incoming):
        return c1.Engine._state(self, i, incoming)


@dataclass(frozen=True)
class RangeFact:
    lower: Reference
    upper: Reference
    source: str
    asof: datetime


class RecognitionContext:
    def __init__(self, points_per_pip, chart_side="sell",
                 *, timeframes=ALL_TF):
        self.movement = MovementContext(points_per_pip, chart_side,
                                        timeframes=timeframes)
        self.engines = {tf: EvidenceEngine() for tf in self.movement.frames}
        self.availability = {tf: [] for tf in self.engines}
        self.ranges = {}
        self.epoch = 0
        self.trace = []  # structural events, not a second trading journal
        self.last_observation = None

    def _clock(self, at):
        at = utc(at)
        if self.movement.clock is not None and at < self.movement.clock:
            raise ValueError("out-of-order input")
        return at

    def _reference(self, tf, swing, rank=1):
        e = self.engines[tf]
        return Reference(swing.value,
                         self.availability[tf][swing.confirmed[rank]],
                         f"research/W{rank}/{swing.side}",
                         e.bars[swing.formation].end)

    def completed(self, tf, *, end, known_at, open, high, low, close,
                  observed_count=None, completed=True):
        """Only trusted completed bars. Return causal source events.

        A vendor bar end and the actual receipt/availability are distinct.
        Late bars do not backdate decisions. Exact repeat is idempotent.
        No quote / smaller-timeframe observation is generated from this bar.
        """
        if tf not in self.engines:
            raise ValueError("unknown timeframe")
        if completed is not True:
            raise ValueError("forming candle is not structural input")
        end, known_at = utc(end), utc(known_at)
        if end > known_at:
            raise ValueError("bar not yet closed")
        bar_type = c1.Bar if tf == "4h" else ScaleBar
        bar = bar_type(end, open, high, low, close, observed_count, True)
        e = self.engines[tf]
        if end in e.bar_index:
            if e.bars[e.bar_index[end]] != bar:
                raise ValueError("conflicting duplicate")
            return ()
        self._clock(known_at)
        before = len(e.states)
        events = e.update(bar)
        self.availability[tf].append(known_at)
        rows = tuple({"timeframe": tf, "available_at": known_at.isoformat(),
                      "epoch": self.epoch, **r} for r in events)
        self.trace.extend(rows)
        campaign = e.campaign
        if campaign is None:
            f = Structure(tf, known_at, "unknown", "C1-confirmed/C2-warning")
        else:
            # The native C1 protected origin, not the newest W1 or arbitrary
            # tighter level. Phase evidence / prior swing levels are separate.
            origin = self._reference(tf, campaign.origin)
            f = Structure(tf, known_at, campaign.direction.lower(),
                          "C1-confirmed/C2-warning", origin, origin,
                          swing_high=(self._reference(tf, e.ladders["high"][1][-1])
                                      if e.ladders["high"][1] else None),
                          swing_low=(self._reference(tf, e.ladders["low"][1][-1])
                                     if e.ladders["low"][1] else None))
        self.movement.structure(f)
        # Seed the existing watcher from the confirmed campaign's already
        # observed extreme. Restoration recomputes that extreme in native C1.
        # On same campaign, never overwrite a more extreme already seen tick.
        frame = self.movement.frames[tf]
        if campaign and frame.leg:
            leg = frame.leg
            extreme = getattr(e.bars[e.running], campaign.side)
            better = (leg.extreme is None or
                      c1.above_on_side(campaign.side, extreme, leg.extreme))
            if len(e.states) != before or better:
                leg.extreme = extreme
                leg.extreme_known = self.availability[tf][e.running]
                leg.retrace_to = bar.close
        return rows

    def range_fact(self, tf, *, lower, upper, source, known_at):
        """Accept an already established range from AutoBot's existing provider.

        This is a factual overlay, not an independent directional classifier.
        Call clear_range when that provider ceases to establish the range.
        """
        if tf not in self.engines or not source:
            raise ValueError("range provider/timeframe required")
        at = self._clock(known_at)
        if lower.known > at or upper.known > at or lower.price >= upper.price:
            raise ValueError("invalid or future range")
        self.movement._advance(at)
        self.ranges[tf] = RangeFact(lower, upper, source, at)

    def clear_range(self, tf, at):
        at = self._clock(at)
        self.movement._advance(at)
        self.ranges.pop(tf, None)

    def quote(self, at, *, buy, sell, usable=True):
        at = self._clock(at)
        events = self.movement.quote(at, buy=buy, sell=sell, usable=usable)
        if not usable:
            self.ranges.clear()
            self.last_observation = None
        else:
            self.last_observation = (at, px(sell if self.movement.chart_side=="sell" else buy), "quote")
        return events

    def observed_bar(self, *, known_at, high, low, close):
        """Actual finished lowest-resolution OHLC when no tick path exists."""
        at = self._clock(known_at)
        events = self.movement.closed_bar(at, high=high, low=low, close=close)
        self.last_observation = (at, px(close), "bar_close")
        return events

    def quote_gap(self, at):
        """Clear only quote continuity; do not reverse or erase structure."""
        at = self._clock(at)
        self.movement.mark_gap(at)
        self.last_observation = None
        self.ranges.clear()

    def _swing_order(self, tf):
        """Same strict HH/HL and LH/LL observation as planner.structure.

        Not the planner's swing-selection or break rule: the Williams ladders
        supply three separate structural scales. No selected rank is promoted
        to dominant direction, particularly when native C1 is UNKNOWN.
        """
        e = self.engines[tf]
        out = {}
        for rank in (1,2,3):
            highs = e.ladders["high"][rank][-2:]
            lows = e.ladders["low"][rank][-2:]
            seq = "unknown"
            if len(highs)==len(lows)==2:
                if highs[1].value > highs[0].value and lows[1].value > lows[0].value:
                    seq = "up"
                elif highs[1].value < highs[0].value and lows[1].value < lows[0].value:
                    seq = "down"
                else:
                    seq = "mixed"
            out[f"W{rank}"] = dict(sequence=seq,
                highs=[self._reference(tf,x,rank) for x in highs],
                lows=[self._reference(tf,x,rank) for x in lows])
        return out

    def snapshot(self):
        """Established direction, evidence of movement and unresolved facts.

        'correction' is an opposed established child movement, not a one-tick
        retrace. 'exhaustion_evidence' is a native failed-continuation sequence,
        not a prediction. No forced single phase or inferred range.
        """
        out = self.movement.snapshot()
        current = self.last_observation
        for tf, e in self.engines.items():
            s = out[tf]
            c = e.campaign
            price = current[1] if current else None
            s["price_observed"] = price
            s["price_known_at"] = current[0] if current else None
            s["price_quality"] = current[2] if current else "unobserved"
            s["campaign"] = None
            s["swing_order"] = self._swing_order(tf)
            s["warnings"] = []
            s["warning_anchor_exceeded_intrabar"] = False
            s["phase_evidence"] = []
            s["consolidation"] = None
            if c is not None:
                s["campaign"] = dict(direction=c.direction,
                    origin=self._reference(tf,c.origin),
                    established_at=self.availability[tf][c.established],
                    running_extreme=getattr(e.bars[e.running], c.side),
                    running_extreme_formed=e.bars[e.running].end,
                    running_extreme_known=self.availability[tf][e.running],
                    last_state={**e.states[-1], "available_at": self.availability[tf][e.bar_index[utc(e.states[-1]["time"])]]},
                    prior_campaign_count=len(e.stack))
                a = e.active[c.side].get(e.running)
                # Retain only currently eligible native candidate, never an
                # old warning from a superseded running extreme.
                if a is not None and a.f1 is not None and a.f2 is None:
                    observed = s["observed_extreme"]
                    anchor_exceeded = (observed is not None and
                        c1.above_on_side(c.side, observed, a.swing.value))
                    s["warning_anchor_exceeded_intrabar"] = anchor_exceeded
                    if not anchor_exceeded:
                        s["phase_evidence"].append("exhaustion_evidence")
                    for kind, w in (("F1", a.f1),
                                   ("C2_warning", e.weak.get((c.side, e.running)))):
                        if w is None:
                            continue
                        level = self._reference(tf, w.reaction)
                        beyond = (None if price is None else
                                  c1.beyond_opposite(c.side,price,level.price))
                        s["warnings"].append(dict(kind=kind,
                            known_at=self.availability[tf][w.time],
                            anchor=self._reference(tf,a.swing),
                            reaction=level, currently_beyond=beyond,
                            applicable_now=not anchor_exceeded and price is not None))
                    if any(w["currently_beyond"] and w["applicable_now"] for w in s["warnings"]):
                        s["phase_evidence"].append("reversal_developing")
                if price is not None and c1.above_on_side(c.side,price,getattr(e.bars[e.running],c.side)):
                    s["phase_evidence"].append("trend_extension")

            rf = self.ranges.get(tf)
            if rf and price is not None:
                inside = rf.lower.price <= price <= rf.upper.price
                s["consolidation"] = dict(source=rf.source, lower=rf.lower, upper=rf.upper, inside=inside)
                if inside:
                    s["phase_evidence"].append("established_range_inside")
        # Explicit independent hierarchy; never vote or inherit direction.
        frames = list(self.engines)
        for i, tf in enumerate(frames):
            s = out[tf]
            d = s["last_established"]
            s["relative_to_parents"] = {
                parent: ("unknown" if not d or not out[parent]["last_established"]
                         else "aligned" if d==out[parent]["last_established"] else "opposed")
                for parent in frames[:i]}
            child = frames[i+1] if i+1<len(frames) else None
            if child and d and out[child]["last_established"] and d!=out[child]["last_established"]:
                s["phase_evidence"].append("opposed_child_movement")
            if not s["phase_evidence"]:
                s["phase_evidence"].append("unresolved")
        return out
