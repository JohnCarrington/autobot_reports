"""Research-only extraction of C1's mother-bar swing hierarchy.

No strategy, direction, permission, level selection, zone, order or exit logic.
Callers supply completed, chronologically ordered candles from one timeframe,
in one consistent price unit, with the actual time the candle became available.
Formation identity never changes on promotion. Observations are append-only.
No calendar, gap, quote or persistence policy is imposed here.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

def utc(t):
    if not isinstance(t, datetime) or t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("timezone-aware candle timestamp required")
    return t.astimezone(timezone.utc)

@dataclass(frozen=True)
class Bar:
    end: datetime
    high: Decimal
    low: Decimal
    known_at: datetime
    def __post_init__(self):
        for k in ("end","known_at"):
            object.__setattr__(self,k,utc(getattr(self,k)))
        for k in ("high","low"):
            v=Decimal(str(getattr(self,k)))
            if not v.is_finite() or v<=0:
                raise ValueError("positive finite price required")
            object.__setattr__(self,k,v)
        if self.high<self.low or self.known_at<self.end:
            raise ValueError("invalid candle bounds or availability")

@dataclass(frozen=True)
class Ref:
    timeframe: str
    side: str
    formation: datetime
    price: Decimal
    @property
    def id(self):
        return (self.timeframe,self.side,self.formation)

@dataclass(frozen=True)
class Promotion:
    ref: Ref
    rank: int
    known_at: datetime
    left: datetime
    right: datetime

def more_extreme(side,a,b):
    return a>b if side=="high" else a<b

class SwingLedger:
    """One independent ladder per timeframe. Identical redelivery is a no-op."""
    def __init__(self,timeframe):
        if not timeframe:raise ValueError("timeframe required")
        self.timeframe=timeframe
        self._bars={}
        self._last=None
        self._retained=[]
        self._ladders={side:{rank:[] for rank in (1,2,3)} for side in ("high","low")}
        self._history=[]
    @property
    def history(self):
        return tuple(self._history)
    def _promote(self,ref,rank,left,right,known_at):
        p=Promotion(ref,rank,known_at,left,right)
        self._history.append(p)
        seq=self._ladders[ref.side][rank]
        seq.append(ref)
        if rank<3 and len(seq)>=3:
            a,b,c=seq[-3:]
            if more_extreme(ref.side,b.price,a.price) and more_extreme(ref.side,b.price,c.price):
                self._promote(b,rank+1,a.formation,c.formation,known_at)
    def update(self,bar):
        if not isinstance(bar,Bar):raise TypeError("Bar required")
        if bar.end in self._bars:
            if self._bars[bar.end]!=bar:raise ValueError("conflicting duplicate")
            return ()
        if self._last and (bar.end<=self._last.end or bar.known_at<self._last.known_at):
            raise ValueError("out-of-order candle/availability")
        self._bars[bar.end]=bar
        self._last=bar
        # Strict containment in the last retained mother; equality retained.
        if self._retained:
            mother=self._retained[-1]
            if bar.high<mother.high and bar.low>mother.low:return ()
        self._retained.append(bar)
        before=len(self._history)
        if len(self._retained)>=3:
            a,b,c=self._retained[-3:]
            for side in ("high","low"):
                v=getattr(b,side)
                if more_extreme(side,v,getattr(a,side)) and more_extreme(side,v,getattr(c,side)):
                    self._promote(Ref(self.timeframe,side,b.end,v),1,a.end,c.end,bar.known_at)
        return tuple(self._history[before:])
    def references_asof(self,at):
        """Return highest rank actually known by at, not the eventual rank."""
        at=utc(at)
        result={}
        for p in self._history:
            if p.known_at<=at:result[p.ref.id]=p
        return tuple(result.values())
