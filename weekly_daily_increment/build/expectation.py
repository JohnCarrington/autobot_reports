"""Strategy-facing facts from the shared movement assessment, not a gate.

The caller supplies the existing strategy's expected direction and known
structural references. No arbitrary distance or agreement vote is added.
A strategy still owns its original definition of a valid opportunity.
"""
from dataclasses import dataclass
from datetime import datetime
from movement import Reference

@dataclass(frozen=True)
class ExpectedMovement:
    identity: str
    timeframe: str
    direction: str
    known_at: datetime
    origin: Reference
    destination: Reference | None = None
    invalidation: Reference | None = None

    def __post_init__(self):
        if not self.identity or self.direction not in ("up","down"):
            raise ValueError("existing scenario identity and direction required")
        if self.known_at.tzinfo is None:raise ValueError("actual availability required")
        for r in (self.origin,self.destination,self.invalidation):
            if r and r.known>self.known_at:raise ValueError("future scenario level")
        sign=1 if self.direction=="up" else -1
        if self.destination and sign*(self.destination.price-self.origin.price)<=0:
            raise ValueError("destination not in expected direction")
        if self.invalidation and sign*(self.invalidation.price-self.origin.price)>0:
            raise ValueError("invalidation ahead of origin")

def inspect(context,scenario):
    """Return exact contextual relationships and current observed position.

    Price beyond an invalidation is a price fact, never a structural close or
    cancellation. For a quote gap, do not retain a current price conclusion.
    """
    s=context.snapshot()
    if scenario.timeframe not in s:raise ValueError("scenario timeframe missing")
    if context.movement.clock is None or scenario.known_at>context.movement.clock:
        raise ValueError("scenario not available yet")
    sign=1 if scenario.direction=="up" else -1
    frame=s[scenario.timeframe];price=frame["price_observed"];scale=context.movement.ppp
    dirs={k:v.get("dominant_direction",v["last_established"] or "unresolved") for k,v in s.items()}
    relation={k:("unresolved" if v=="unresolved" else "aligned" if v==scenario.direction else "opposed") for k,v in dirs.items()}
    def distance(ref):
        return None if price is None or ref is None else sign*(price-ref.price)/scale
    return dict(identity=scenario.identity,observed_at=frame["price_known_at"],
                quality=frame["price_quality"],price=price,hierarchy=dirs,relative_to_expected=relation,
                progress_pips=distance(scenario.origin),
                remaining_pips=None if distance(scenario.destination) is None else -distance(scenario.destination),
                observed_beyond_invalidation=None if distance(scenario.invalidation) is None else distance(scenario.invalidation)<0,
                structural_phase_evidence=frame["phase_evidence"],local_position=frame["local_position"])
