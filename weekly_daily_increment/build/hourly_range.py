"""Reuse only the existing Market Context hourly range boundaries.

Existing HourlyClassifier has a separate MA compression input, but that input
does not drive its structural state transitions (verified source). We do not
use or report that compression condition. No independent direction authority.
"""
from analyser.context_hourly import HourlyView,HourlyClassifier
from structure_watch.classify import RANGING
from movement import Reference

class HourlyRangeProvider:
    source="MarketContext/hourly-structural-range"
    def __init__(self,context,settings):
        self.context=context;self.settings=settings
        self.classifier=HourlyClassifier(settings)
        self.hourly=[];self.view=HourlyView(settings,[])
        self.last_end=None
    def received_hourly(self,candle):
        if self.hourly and candle.end<=self.hourly[-1].end:
            raise ValueError("hourly range inputs must be chronological")
        self.hourly.append(candle)
        self.view=HourlyView(self.settings,self.hourly)
    def received_m5(self,candle,received_at):
        if candle.end>received_at or (self.last_end and candle.end<=self.last_end):
            raise ValueError("completed chronological M5 required")
        self.last_end=candle.end
        side=self.settings.chart.price
        o=self.classifier.step_hourly(candle.start,getattr(candle,f"{side}_close"),self.view,candle.end,
                     False,getattr(candle,f"{side}_high"),getattr(candle,f"{side}_low"))
        if o.state==RANGING and o.lower is not None and o.upper is not None and o.lower<o.upper:
            self.context.range_fact("1h",lower=Reference(o.lower,received_at,self.source),
                                    upper=Reference(o.upper,received_at,self.source),source=self.source,known_at=received_at)
            return True
        self.context.clear_range("1h",received_at)
        return False
