"""Standalone C2, incremental completed-H4 structural recognition.
Standard library only. No broker, historical reference labels or trading logic.
All prices use Decimal; caller must supply completed bars in one consistent unit.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from bisect import bisect_left, bisect_right
from typing import Optional
import csv

VERSION = "C2-1.0-research"
D = Decimal
SIDES = ("high", "low")

def parse_time(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if not isinstance(t, datetime) or t.tzinfo is None:
        raise ValueError("Bar timestamp must be timezone-aware")
    t = t.astimezone(timezone.utc)
    if t.hour % 4 or t.minute or t.second or t.microsecond:
        raise ValueError("Bar timestamp must be a UTC H4 closing boundary")
    return t

def price(value):
    try:
        v = D(str(value))
    except (InvalidOperation, ValueError) as e:
        raise ValueError("Invalid price") from e
    if not v.is_finite() or v <= 0:
        raise ValueError("Price must be finite and positive")
    return v

def time_str(bar):
    return bar.end.isoformat(sep=" ")

@dataclass(frozen=True)
class Bar:
    end: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    observed_count: Optional[int] = None
    completed: bool = True

    def __post_init__(self):
        object.__setattr__(self, "end", parse_time(self.end))
        for k in ("open", "high", "low", "close"):
            object.__setattr__(self, k, price(getattr(self, k)))
        if self.completed is not True:
            raise ValueError("Unfinished H4 bar is not eligible")
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close):
            raise ValueError("Invalid OHLC ordering")
        if self.observed_count is not None:
            if type(self.observed_count) is not int or not 1 <= self.observed_count <= 48:
                raise ValueError("Invalid observed M5 count for H4")
    
    def as_dict(self):
        return {"end": time_str(self), "open": str(self.open), "high": str(self.high),
                "low": str(self.low), "close": str(self.close),
                "observed_count": self.observed_count, "completed": self.completed}

    @classmethod
    def from_csv_row(cls, row):
        return cls(row["end"], row["open"], row["high"], row["low"], row["close"],
                   int(row["bars"]) if row.get("bars") else None)

def load_bars(path):
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            yield Bar.from_csv_row(row)

@dataclass
class Swing:
    side: str
    formation: int
    value: Decimal
    confirmed: dict[int, int] = field(default_factory=dict)
    
    @property
    def rank(self):
        return max(self.confirmed, default=0)

@dataclass(frozen=True)
class Break:
    time: int
    close: Decimal
    reaction: Swing
    retest: Swing

@dataclass
class Anchor:
    swing: Swing
    first_pairs: list[tuple[Swing,Swing]] = field(default_factory=list)
    second_pairs: list[tuple[Swing,Swing]] = field(default_factory=list)
    f1: Optional[Break] = None
    f2: Optional[Break] = None

@dataclass(frozen=True)
class Campaign:
    direction: str
    origin: Swing
    established: int

    @property
    def side(self):
        return "high" if self.direction == "UP" else "low"

def above_on_side(side, lhs, rhs):
    return lhs > rhs if side == "high" else lhs < rhs

def beyond_opposite(side, lhs, rhs):
    return lhs < rhs if side == "high" else lhs > rhs

class Engine:
    """One bar in, zero or more observations out. One state change at most."""
    def __init__(self):
        self.bars: list[Bar] = []
        self.bar_index = {}
        self.retained: list[int] = []
        self.ladders = {s: {l: [] for l in (1, 2, 3)} for s in SIDES}
        self.w1_indices = {s: [] for s in SIDES}
        self.active = {s: {} for s in SIDES}
        self.f1_history: list[dict] = []
        self.f2_history: list[dict] = []
        self.promotions: list[dict] = []
        self.ledger: list[dict] = []
        self.states: list[dict] = []
        self.bar_states: list[dict] = []
        self.campaign: Optional[Campaign] = None
        self.running: Optional[int] = None
        self.stack: list[Campaign] = []

    def _time(self, index):
        return time_str(self.bars[index]) if index is not None else ""
    
    def _id(self, s: Swing):
        return f"{s.side}@{self._time(s.formation)}"

    def _swing_evidence(self, s: Swing):
        return {"id": self._id(s), "side": s.side, "formation": self._time(s.formation),
                "price": str(s.value), "rank": s.rank,
                "confirmation": {str(k): self._time(v) for k,v in s.confirmed.items()}}

    def _push_promotion(self, swing, level, left, right, i):
        assert level not in swing.confirmed
        swing.confirmed[level] = i
        self.ladders[swing.side][level].append(swing)
        row = {"kind": "pivot", "time": self._time(i), "side": swing.side,
               "formation": self._time(swing.formation), "price": str(swing.value),
               "level": level, "left": self._time(left), "right": self._time(right),
               "swing_id": self._id(swing)}
        self.promotions.append(row)
        self.ledger.append(row)
        # Every higher-level pivot must be the middle of three confirmed
        # same-side pivots at the immediately preceding level.
        if level < 3:
            ladder = self.ladders[swing.side][level]
            if len(ladder) >= 3:
                a,b,c = ladder[-3:]
                if above_on_side(swing.side,b.value,a.value) and above_on_side(swing.side,b.value,c.value):
                    self._push_promotion(b,level+1,a.formation,c.formation,i)

    def _hierarchy(self, i):
        bar = self.bars[i]
        enclosure = self.retained[-1] if self.retained else None
        mother = self.bars[enclosure] if enclosure is not None else None
        contained = mother is not None and bar.high < mother.high and bar.low > mother.low
        new = []
        if not contained:
            self.retained.append(i)
            if len(self.retained) >= 3:
                a,b,c = self.retained[-3:]
                for side in SIDES:
                    v = getattr(self.bars[b],side)
                    if above_on_side(side,v,getattr(self.bars[a],side)) and above_on_side(side,v,getattr(self.bars[c],side)):
                        sw=Swing(side,b,v)
                        self.w1_indices[side].append(b)
                        self._push_promotion(sw,1,a,c,i)
                        new.append(sw)
        return new, not contained, enclosure

    def _invalidate(self,i):
        for side in SIDES:
            v=getattr(self.bars[i],side)
            for k, anchor in list(self.active[side].items()):
                if i > k and above_on_side(side,v,anchor.swing.value):
                    self.ledger.append({"kind":"anchor_lifetime_ended","time":self._time(i),
                        "anchor_id":self._id(anchor.swing),"reason":"raw extreme exceeded",
                        "had_f1":anchor.f1 is not None,"had_f2":anchor.f2 is not None})
                    del self.active[side][k]

    def _reaction_between(self,side,start,end,*,inclusive=False,level=None):
        opp="low" if side=="high" else "high"
        ix=self.w1_indices[opp]
        lo=(bisect_left if inclusive else bisect_right)(ix,start)
        hi=bisect_left(ix,end)
        best=None
        for sw in self.ladders[opp][1][lo:hi]:
            if level is not None and not beyond_opposite(side,sw.value,level):
                continue
            # Strict comparison preserves earliest formation on a price tie.
            if best is None or beyond_opposite(side,sw.value,best.value):
                best=sw
        return best

    def _pairs(self,new,i):
        # All W1 promotions on this bar have already been processed. Therefore
        # earlier-formed intervening pivots are known, even on dual-pivot bars.
        for sw in new:
            side=sw.side
            # Register each actual W1 anchor, provided the raw lifetime survived
            # until the confirmation. There is no future-lifetime lookup.
            if not any(above_on_side(side,getattr(b,side),sw.value)
                       for b in self.bars[sw.formation+1:i+1]):
                self.active[side][sw.formation]=Anchor(sw)
            for a in self.active[side].values():
                if a.swing.formation >= sw.formation or a.f2 is not None:
                    continue
                if a.f1 is None:
                    if beyond_opposite(side,sw.value,a.swing.value):
                        b=self._reaction_between(side,a.swing.formation,sw.formation)
                        if b is not None:
                            a.first_pairs.append((b,sw))
                elif sw.formation > a.f1.time and beyond_opposite(side,sw.value,a.f1.reaction.value):
                    d=self._reaction_between(side,a.f1.time,sw.formation,inclusive=True,level=a.f1.reaction.value)
                    if d is not None:
                        a.second_pairs.append((d,sw))

    def _observe_break(self,a,i,stage):
        side=a.swing.side; close=self.bars[i].close
        pairs=a.first_pairs if stage==1 else a.second_pairs
        if stage==1 and a.swing.rank<2:
            return None
        minimum=1  # C2: W1 reaction is enough after F1; W2 promotion is context, not a gate.
        # All pairs are recorded when their W1 retest is known. Rank on
        # the reaction may promote later. Test the actual current raw close.
        eligible=[(b,c) for b,c in pairs if b.rank>=minimum and beyond_opposite(side,close,b.value)]
        if not eligible:
            return None
        b,c=min(eligible,key=lambda z:(z[1].formation,z[0].formation))
        value=Break(i,close,b,c)
        if stage==1:
            a.f1=value
            a.first_pairs.clear()
        else:
            a.f2=value
            a.second_pairs.clear()
        row={"kind":f"F{stage}","time":self._time(i),"side":side,
             "anchor_time":self._time(a.swing.formation),
             "anchor_price":str(a.swing.value),
             "reaction_time":self._time(b.formation),"reaction_price":str(b.value),
             "retest_time":self._time(c.formation),"retest_price":str(c.value),
             "close":str(close),"A":self._swing_evidence(a.swing),
             "reaction":self._swing_evidence(b),"retest":self._swing_evidence(c)}
        if stage==2:
            row.update(first_time=self._time(a.f1.time),first_close=str(a.f1.close),
                       B=self._swing_evidence(a.f1.reaction),C=self._swing_evidence(a.f1.retest))
        (self.f1_history if stage==1 else self.f2_history).append(row)
        self.ledger.append(row)
        return value
    
    def _patterns(self,new,i):
        self._pairs(new,i)
        incoming=[]
        for side in SIDES:
            for a in self.active[side].values():
                if a.f1 is None:
                    self._observe_break(a,i,1)
                elif a.f2 is None:
                    if self._observe_break(a,i,2) is not None:
                        incoming.append(a)
        return incoming

    def _running_from_origin(self,i):
        c=self.campaign
        # Exclude origin bar: intrabar extreme order is unknowable.
        j=c.origin.formation+1
        if j>i:
            raise AssertionError("Origin must precede confirmation")
        for k in range(j+1,i+1):
            if above_on_side(c.side,getattr(self.bars[k],c.side),getattr(self.bars[j],c.side)):
                j=k
        self.running=j

    def _state_row(self,i,previous,reason,anchor,base_time,level,**extra):
        row={"time":self._time(i),"previous":previous or "",
             "new_direction":self.campaign.direction,"reason":reason,
             "anchor_time":self._time(anchor),
             "close":str(self.bars[i].close),"base_time":self._time(base_time),
             "break_level":str(level),"campaign_origin":self._time(self.campaign.origin.formation),
             "campaign_origin_id":self._id(self.campaign.origin),
             "origin_value":str(self.campaign.origin.value),
             "established":self._time(self.campaign.established),
             "running_extreme":self._time(self.running),
             "running_extreme_price":str(getattr(self.bars[self.running],self.campaign.side)),
             "stack_depth":len(self.stack),**extra}
        self.states.append(row)
        self.ledger.append({"kind":"state",**row})

    def _establish(self,i,a,previous):
        if previous is not None:
            self.stack.append(self.campaign)
        self.campaign=Campaign("DOWN" if a.swing.side=="high" else "UP",a.swing,i)
        self._running_from_origin(i)
        self._state_row(i,previous,"initial observation" if previous is None else "opposite structure",
                        a.swing.formation,a.f2.time,a.f2.reaction.value,
                        f1_time=self._time(a.f1.time),f2_time=self._time(a.f2.time),
                        A=self._swing_evidence(a.swing),B=self._swing_evidence(a.f1.reaction),
                        C=self._swing_evidence(a.f1.retest),D=self._swing_evidence(a.f2.reaction),
                        E=self._swing_evidence(a.f2.retest))

    def _state(self,i,incoming):
        if self.campaign is None:
            if incoming:
                a=min(incoming,key=lambda x:(x.swing.formation,x.swing.side))
                self._establish(i,a,None)
            return
        c=self.campaign
        if above_on_side(c.side,getattr(self.bars[i],c.side),getattr(self.bars[self.running],c.side)):
            old=self.running
            self.running=i
            self.ledger.append({"kind":"running_extreme_superseded","time":self._time(i),
                                "side":c.side,"old":self._time(old),"new":self._time(i)})
        # The current campaign's original A is the opposite side of its running
        # extreme. A raw close through A on its own side invalidates the turn.
        if self.stack and above_on_side(c.origin.side,self.bars[i].close,c.origin.value):
            old_running=self.running
            self.campaign=self.stack.pop()
            self._running_from_origin(i)
            self._state_row(i,c.direction,"origin invalidation: restore prior trend",
                            old_running,None,c.origin.value,
                            invalidated_origin=self._time(c.origin.formation),
                            invalidated_origin_id=self._id(c.origin),
                            invalidated_origin_price=str(c.origin.value),
                            restored_origin=self._time(self.campaign.origin.formation))
            return
        # Only a current-bar F2 at the running extreme identity flips state.
        for a in incoming:
            if a.swing.side==c.side and a.swing.formation==self.running:
                self._establish(i,a,c.direction)
                return

    def update(self,bar:Bar):
        """Process a closed bar exactly once. Identical duplicates are no-op."""
        if not isinstance(bar,Bar):
            raise TypeError("Expected Bar")
        if bar.end in self.bar_index:
            if self.bars[self.bar_index[bar.end]]!=bar:
                raise ValueError("Conflicting duplicate H4 bar")
            return []
        if self.bars and bar.end <= self.bars[-1].end:
            raise ValueError("Out-of-order H4 bar")
        start=len(self.ledger)
        prev=self.bars[-1] if self.bars else None
        i=len(self.bars)
        self.bars.append(bar);self.bar_index[bar.end]=i
        self._invalidate(i)
        new,retained,enclosing=self._hierarchy(i)
        incoming=self._patterns(new,i)
        self._state(i,incoming)
        gap=int((bar.end-prev.end).total_seconds()/3600) if prev else None
        row={"time":self._time(i),"direction":self.campaign.direction if self.campaign else "",
             "running_extreme":self._time(self.running),
             "running_extreme_price":str(getattr(self.bars[self.running],self.campaign.side)) if self.campaign else "",
             "campaign_origin":self._time(self.campaign.origin.formation) if self.campaign else "",
             "origin_value":str(self.campaign.origin.value) if self.campaign else "",
             "retained":retained,"preceding_enclosing_bar":self._time(enclosing),
             "enclosing_bar":self._time(self.retained[-1]),
             "gap_hours":gap,"missing_intervals":max(gap//4-1,0) if gap is not None else 0,
             "partial_observation":bar.observed_count is not None and bar.observed_count<48,
             **bar.as_dict()}
        self.bar_states.append(row)
        return self.ledger[start:]

    def checkpoint(self):
        """Portable lossless checkpoint of known inputs; replay to reconstruct."""
        return {"engine_version":VERSION,"bars":[b.as_dict() for b in self.bars]}

    @classmethod
    def from_checkpoint(cls, checkpoint):
        if checkpoint.get("engine_version") != VERSION:
            raise ValueError("Checkpoint engine version mismatch")
        engine=cls()
        for row in checkpoint["bars"]:
            engine.update(Bar(**row))
        return engine
    
    @property
    def direction(self):
        return self.campaign.direction if self.campaign else "UNKNOWN"
