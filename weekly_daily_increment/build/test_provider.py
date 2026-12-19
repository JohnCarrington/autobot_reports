from datetime import timedelta,datetime,timezone
from pathlib import Path
from decimal import Decimal as D
import unittest
from protected_context import ProviderContext
from recognition_context import RecognitionContext
from validate_providers import inputs,run
from broker_feed import BrokerFeed
from planner import structure
from diagnose import cfg
from prices.calendar import Boundaries,MarketHours
from prices.model import Candle,Tick

T=datetime(2026,1,5,0,tzinfo=timezone.utc)

class TestProvider(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seq,_,_=inputs()
        cls.rows,cls.ctx=run(cls.seq)
    def test_original_daily_source_matches_planner(self):
        p=self.ctx.providers["1d"]
        st=structure.structure(p.settings,p.candles,"1d")
        self.assertEqual(p.sequence,st)
    def test_weekly_native_no_direction_but_candidate_available(self):
        w=[r for r in self.rows if r["tf"]=="1w"]
        self.assertTrue(all(r["native_c1"]=="unresolved" for r in w))
        self.assertTrue(any(r["direction"]=="up" for r in w))
        self.assertTrue(any(r["direction"]=="down" for r in w))
    def test_weekly_not_changed_by_daily(self):
        weekly="unresolved"
        for r in self.rows:
            if r["tf"]=="1w":weekly=r["direction"]
            else:self.assertEqual(r["parent"],weekly)
        self.assertTrue(any(r["daily"]!=r["parent"] and "unresolved" not in (r["daily"],r["parent"]) for r in self.rows))
    def test_current_unresolved_after_confirmed_break(self):
        for r in self.rows:
            if r["change"]=="confirmed_protection_break":self.assertEqual(r["direction"],"unresolved")
        self.assertTrue(any(r["change"]=="confirmed_protection_break" for r in self.rows))
    def test_mixed_not_automatically_reversal(self):
        candidates=[r for r in self.rows if r["sequence"]=="mixed" and r["direction"] in ("up","down")]
        self.assertTrue(candidates)
    def test_protection_only_advance_for_same_direction(self):
        p={}
        for r in self.rows:
            old=p.get(r["tf"]);p[r["tf"]]=r
            if r["change"]=="protection_advanced":
                self.assertEqual(old["direction"],r["direction"])
                self.assertTrue(D(r["protected"])>D(old["protected"]) if r["direction"]=="up" else D(r["protected"])<D(old["protected"]))
    def test_no_future_confirmation(self):
        for r in self.rows:
            self.assertTrue(r["confirmed"] is None or r["confirmed"]<=r["time"])
            self.assertTrue(r["protection_known"] is None or r["protection_known"]<=r["time"])
    def test_quote_breach_does_not_change_selected_sources(self):
        c=self.ctx; before={f:v["dominant_direction"] for f,v in c.snapshot().items()}
        at=c.movement.clock+timedelta(seconds=1)
        c.quote(at,buy=10001,sell=10000)
        self.assertEqual(before,{f:v["dominant_direction"] for f,v in c.snapshot().items()})

class TestBrokerFeed(unittest.TestCase):
    def setUp(self):
        s,_=cfg();self.bounds=Boundaries(s.candles,MarketHours(s.market_hours))
        self.ctx=ProviderContext(s.market.points_per_pip,s,structure);self.f=BrokerFeed(self.ctx,self.bounds)
    def make(self,tf,at,partial=False):
        start,end=self.bounds.bucket(tf,at);n=self.bounds.expected_parts(start,end)
        return Candle(tf,start,end,*[D(13001),D(13004),D(12999),D(13002)],*[D(13000),D(13003),D(12998),D(13001)],parts=n-1 if partial else n,expected_parts=n)
    def test_actual_summer_h4_boundary(self):
        c=self.make("4h",datetime(2026,7,6,10,tzinfo=timezone.utc))
        self.assertNotEqual(c.end.hour%4,0)
        self.f.completed_candle(c,c.end)
        self.assertEqual(self.ctx.engines["4h"].bars[0].end,c.end)
    def test_actual_friday_weekly_boundary(self):
        c=self.make("1w",T)
        self.assertEqual(c.end.weekday(),4)
        self.f.completed_candle(c,c.end+timedelta(seconds=1))
        self.assertEqual(self.ctx.availability["1w"][-1],c.end+timedelta(seconds=1))
    def test_late_partial_is_explicit_not_synthetic(self):
        c=self.make("1d",T,True)
        self.f.completed_candle(c,c.end+timedelta(minutes=5))
        self.assertFalse(self.f.metadata[("1d",c.end)]["complete_parts"])
        self.assertIsNone(self.ctx.last_observation)
        self.assertEqual(self.f.completed_candle(c,c.end+timedelta(minutes=6)),())
    def test_actual_tick_single_path(self):
        c=self.make("1h",T);self.f.completed_candle(c,c.end)
        t=Tick(c.end+timedelta(seconds=1),D(13002),D(13001))
        self.f.tick(t)
        self.assertEqual(self.ctx.last_observation,(t.time,t.sell,"quote"))
        self.assertEqual(len(self.ctx.engines["1h"].bars),1)
    def test_reject_forming_candle(self):
        c=self.make("1d",T)
        with self.assertRaises(ValueError):self.f.completed_candle(c,c.end-timedelta(microseconds=1))


class TestHourlyRange(unittest.TestCase):
    def test_range_publication_and_clear(self):
        from hourly_range import HourlyRangeProvider
        from structure_watch.classify import RANGING,EST_UP
        from types import SimpleNamespace
        s,_=cfg();c=ProviderContext(1,s,structure);provider=HourlyRangeProvider(c,s)
        # Reuse unchanged HourlyClassifier step interface; deterministic
        # contract fixture for publication, then actual archive replay checks
        # the real provider's behaviour.
        rows=iter([SimpleNamespace(state=RANGING,lower=D(90),upper=D(110)),
                   SimpleNamespace(state=EST_UP,lower=D(90),upper=D(110))])
        provider.classifier.step_hourly=lambda *a:next(rows)
        for i,want in enumerate((True,False)):
            t=T+timedelta(minutes=5*i)
            bar=Candle("5m",t,t+timedelta(minutes=5),*[D(100)]*8)
            self.assertEqual(provider.received_m5(bar,bar.end),want)
            self.assertEqual("1h" in c.ranges,want)
            self.assertEqual(c.engines["1h"].direction,"UNKNOWN")

if __name__=="__main__":unittest.main()
