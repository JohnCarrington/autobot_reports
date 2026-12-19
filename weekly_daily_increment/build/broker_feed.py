"""Actual AutoBot Candle/Tick read contract, tested outside the service.

A caller must supply receipt / publication timestamps and existing Boundaries.
No order API, service threads, admission, changes to switches or extra latency
rules. Calendar validation concerns data correctness, not market permissions.
"""
from datetime import timedelta
from recognition_context import utc
from movement import Reference

class BrokerFeed:
    def __init__(self, context, boundaries):
        self.context=context
        self.boundaries=boundaries
        if any(e.bars for e in context.engines.values()):
            raise ValueError("attach broker calendar before feeding bars")
        context.broker_calendar=True
        self.metadata={}

    def completed_candle(self, candle, received_at):
        tf=candle.timeframe;end=utc(candle.end);start=utc(candle.start);known=utc(received_at)
        if end>known or end<=start:
            raise ValueError("not a completed candle")
        if tf not in self.context.engines:
            raise ValueError("unexpected candle timeframe")
        # Locate a genuine market slot in the supplied candle (Sunday may have
        # a nominal label earlier than the first actual open).
        first=self.boundaries.hours.next_open(start)
        if first>=end or self.boundaries.bucket(tf,first)!=(start,end):
            raise ValueError("candle boundary disagrees with existing calendar")
        expected=self.boundaries.expected_parts(start,end)
        if candle.expected_parts!=expected or not 0<candle.parts<=expected:
            raise ValueError("candle counts disagree with existing calendar")
        k=(tf,end)
        if k in self.metadata:
            previous=self.metadata[k]
            if not previous["candle"].same_values(candle):
                raise ValueError("conflicting stored candle")
            return ()
        side=self.context.movement.chart_side
        vals={n:getattr(candle,f"{side}_{n}") for n in ("open","high","low","close")}
        rows=self.context.completed(tf,end=end,known_at=known,**vals)
        self.metadata[k]=dict(candle=candle,received_at=known,parts=candle.parts,
                            expected=expected,complete_parts=candle.parts==expected)
        return rows

    def tick(self,tick,*,usable=True):
        return self.context.quote(tick.time,buy=tick.buy,sell=tick.sell,usable=usable)

    def gap(self,known_at):
        self.context.quote_gap(known_at)

    def closed_price_observation(self,candle,received_at):
        """Use only if there is no genuine tick path. Does not feed a second
        price path when quotes already provide it."""
        side=self.context.movement.chart_side
        return self.context.observed_bar(known_at=received_at,high=getattr(candle,f"{side}_high"),
                       low=getattr(candle,f"{side}_low"),close=getattr(candle,f"{side}_close"))

    def range_fact(self,tf,lower,upper,provider,known_at):
        return self.context.range_fact(tf,lower=lower,upper=upper,source=provider,known_at=known_at)
