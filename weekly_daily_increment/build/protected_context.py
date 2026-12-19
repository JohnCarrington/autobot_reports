"""Offline provider integration. No executor, gates, indicators or new numbers.

Daily uses AutoBot's existing planner.structure.swings and structure.
Weekly uses the original Williams W1 swings with planner.structure's existing
sequence and confirmed-close rules. Weekly application is a research candidate,
not an approved live rule. One selected structural source per frame.
"""
from dataclasses import dataclass
from datetime import datetime
from types import SimpleNamespace
from decimal import Decimal
from movement import Structure, Reference
from recognition_context import RecognitionContext, utc

@dataclass(frozen=True)
class Decision:
    direction: str
    observed: str
    source: str
    asof: datetime
    protected: Reference | None
    origin: Reference | None
    established: datetime | None
    confirmation: datetime | None
    change: str
    break_level: Reference | None = None

class ProtectedSequence:
    def __init__(self, tf, settings, planner):
        if tf not in ("1w", "1d"):
            raise ValueError("weekly/daily provider only")
        self.tf, self.settings, self.planner = tf, settings, planner
        self.source = "planner/D1" if tf=="1d" else "Williams-W1/planner-sequence (research)"
        self.active=None
        self.origin=None
        self.protecting=None
        self.established=None
        self.confirmation=None
        self.previous_direction=None
        self.invalidated_at=None
        self.break_ref=None
        self.last=None
        self.candles=[]
        self.runs=[]
        self.sequence=None

    def ref(self, swing, availability):
        return Reference(swing.price, availability[next(i for i,b in enumerate(self.candles) if b.end==swing.known_utc)],
                         self.source+"/"+swing.kind, swing.candle_utc)

    def update(self, engine, availability):
        # Use original planner objects / calculations, with the chart side set
        # by existing settings. Historical mid-only data is explicitly a proxy.
        bar=engine.bars[-1]
        side=self.settings.chart.price
        fields={f"{side}_{k}":getattr(bar,k) for k in ("open","high","low","close")}
        # End used as identity for source archives; no fabricated start/receipt.
        self.candles.append(SimpleNamespace(start=bar.end,end=bar.end,**fields))
        at=availability[-1]
        if self.tf=="1d":
            found=self.planner.swings(self.settings,self.candles,self.tf)
        else:
            found=sorted([self.planner.Swing(s.side,s.value,self.tf,
                             engine.bars[s.formation].end,engine.bars[s.confirmed[1]].end,s.formation)
                            for k in ("high","low") for s in engine.ladders[k][1]],
                           key=lambda x:(x.candle_utc,x.kind))
        st=self.planner.structure(self.settings,self.candles,self.tf,found=found)
        self.sequence=st
        observed=st.sequence if len(st.highs)==len(st.lows)==2 else "unknown"
        change="unchanged"
        prior=self.active
        broken=None
        # Previously established protection governs mixed or temporarily
        # opposing swing orders. Only same-frame completed closes count.
        if self.active:
            opposite="down" if self.active=="up" else "up"
            broken=self.planner.broke(self.settings,self.candles,self.protecting,opposite)
            if broken:
                self.break_ref=self.ref(self.protecting,availability)
                self.previous_direction=self.active
                self.active=None
                self.origin=None
                self.protecting=None
                self.established=None
                self.confirmation=None
                self.invalidated_at=at
                change="confirmed_protection_break"
        if observed in ("up","down") and st.broken is None:
            protective=st.lows[-1] if observed=="up" else st.highs[-1]
            # Confirmation occurs when all four required swings are available,
            # not when an old swing's formation is subsequently inspected.
            known=max(self.ref(s,availability).known for s in st.highs+st.lows)
            if self.active is None and (self.invalidated_at is None or
                (broken is not None and observed!=prior) or known>self.invalidated_at):
                self.active=observed
                self.origin=protective
                self.protecting=protective
                self.established=at
                self.confirmation=max(known,at) if broken is not None else known
                change=("prior_direction_reestablished" if self.previous_direction==observed else
                        "opposing_sequence_established" if self.previous_direction else "sequence_established")
            elif self.active==observed:
                old=self.protecting
                if ((observed=="up" and protective.price>old.price) or
                    (observed=="down" and protective.price<old.price)):
                    self.protecting=protective
                    change="protection_advanced"
        decision=Decision(self.active or "unresolved",observed,self.source,at,
                          self.ref(self.protecting,availability) if self.active else None,
                          self.ref(self.origin,availability) if self.active else None,
                          self.established,self.confirmation,change,self.break_ref)
        self.last=decision
        self.runs.append(decision)
        return decision

class ProviderContext(RecognitionContext):
    """Replace the W/D fact source; reuse the existing movement watcher.
    C1/C2 raw events remain explanatory research evidence, not a second vote.
    """
    def __init__(self, points_per_pip, settings, planner, *, chart_side="sell",timeframes=("1w","1d","4h","1h","5m")):
        super().__init__(points_per_pip,chart_side,timeframes=timeframes)
        self.providers={tf:ProtectedSequence(tf,settings,planner) for tf in timeframes if tf in ("1w","1d")}

    def _structural_fact(self, tf, at, engine, bar, before):
        if tf not in self.providers:
            return super()._structural_fact(tf,at,engine,bar,before)
        p=self.providers[tf];d=p.update(engine,self.availability[tf])
        s=p.sequence
        hi=p.ref(s.highs[-1],self.availability[tf]) if s.highs else None
        lo=p.ref(s.lows[-1],self.availability[tf]) if s.lows else None
        if d.direction=="unresolved":
            return Structure(tf,at,"mixed" if d.observed!="unknown" else "unknown",d.source,
                  invalidates_previous=d.change=="confirmed_protection_break",swing_high=hi,swing_low=lo)
        return Structure(tf,at,d.direction,d.source,d.origin,d.protected,swing_high=hi,swing_low=lo,
                         confirmed_at=d.confirmation)

    def _seed_extreme(self,tf,bar,before):
        if tf not in self.providers:
            return super()._seed_extreme(tf,bar,before)
        frame=self.movement.frames[tf];e=self.engines[tf];d=self.providers[tf].last
        if d.direction=="unresolved" or not frame.leg or frame.leg.invalidated:return
        leg=frame.leg
        side="high" if d.direction=="up" else "low"
        # Observed OHLC only, with actual bar availability; no intra-bar order.
        first=next(i for i,b in enumerate(e.bars) if b.end==d.origin.pivot)
        ix=(max if side=="high" else min)(range(first,len(e.bars)),key=lambda i:getattr(e.bars[i],side))
        v=getattr(e.bars[ix],side)
        if leg.extreme is None or (v>leg.extreme if side=="high" else v<leg.extreme):
            leg.extreme=v;leg.extreme_known=self.availability[tf][ix];leg.retrace_to=bar.close

    def snapshot(self):
        result=super().snapshot()
        for tf,s in result.items():
            d=self.providers[tf].last if tf in self.providers else None
            if d is not None:
                # Raw native C1 campaign and warnings never set this direction.
                s["research_confirmation"]=s.pop("campaign")
                s["research_warnings"]=s.pop("warnings")
                s["research_warning_anchor_exceeded_intrabar"]=s.pop("warning_anchor_exceeded_intrabar")
                # The native engine's warning applicability cannot be inferred
                # from a differently seeded selected-provider running extreme.
                for warning in s["research_warnings"]:
                    warning["applicable_now"]=None
                s["research_warning_anchor_exceeded_intrabar"]=None
                s["provider_decision"]=d
                s["dominant_direction"]=d.direction
                s["selected_source"]=d.source
                # Native C1 phase describes a different campaign and must not
                # be presented as current selected-provider evidence.
                s["research_phase_evidence"]=s["phase_evidence"]
                phase=[]
                if s["consolidation"] and s["consolidation"]["inside"]:phase.append("established_range_inside")
                if d.direction!="unresolved" and s["local_position"]=="protection_breached":phase.append("protection_breach_observed")
                if d.direction!="unresolved" and s["local_position"]=="at_extreme":phase.append("at_observed_extreme")
                if d.direction!="unresolved" and s["local_position"]=="retracing":phase.append("retracing")
                s["phase_evidence"]=phase
            else:
                s["dominant_direction"]=s["last_established"] or "unresolved"
                s["selected_source"]="C1-confirmed/C2-warning"
        for i,tf in enumerate(result):
            s=result[tf];d=s["dominant_direction"]
            s["relative_to_parents"]={p:("unknown" if "unresolved" in (d,result[p]["dominant_direction"])
                      else "aligned" if d==result[p]["dominant_direction"] else "opposed") for p in list(result)[:i]}
            child=list(result)[i+1] if i+1<len(result) else None
            if tf in self.providers and child and d!="unresolved" and result[child]["dominant_direction"] not in ("unresolved",d):
                s["phase_evidence"].append("opposed_child_movement")
            if not s["phase_evidence"]:s["phase_evidence"].append("unresolved")
        return result
