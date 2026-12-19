from datetime import datetime, timezone, timedelta
import unittest
from decimal import Decimal as D
from recognition_context import RecognitionContext, ScaleBar, EvidenceEngine, Reference
from c1 import Bar, Engine

T=datetime(2026,1,5,12,tzinfo=timezone.utc)


class TestContract(unittest.TestCase):
    def bar(self,c,tf="4h",end=T,known=None,**kw):
        return c.completed(tf,end=end,known_at=known or end,open=100,high=110,
                           low=90,close=104,**kw)

    def test_original_h4_bar_guard(self):
        c=RecognitionContext(1)
        with self.assertRaises(ValueError):
            self.bar(c,end=T+timedelta(hours=1))
        self.assertIsNone(c.movement.clock)

    def test_non_h4_accepted_on_actual_own_end(self):
        c=RecognitionContext(1)
        for tf in ("1w","1d","1h","5m"):
            self.bar(c,tf,end=T+timedelta(minutes=5))
        self.assertTrue(all(len(c.engines[tf].bars)==1 for tf in ("1w","1d","1h","5m")))
        self.assertEqual(len(c.engines["4h"].bars),0)

    def test_late_bar_uses_receipt_timing(self):
        c=RecognitionContext(1)
        received=T+timedelta(minutes=5)
        self.bar(c,"1d",known=received)
        self.assertEqual(c.availability["1d"],[received])
        self.assertEqual(c.movement.clock,received)
        self.assertEqual(c.engines["1d"].bars[0].end,T)

    def test_future_or_forming_rejected(self):
        c=RecognitionContext(1)
        with self.assertRaises(ValueError):
            self.bar(c,known=T-timedelta(seconds=1))
        with self.assertRaises(ValueError):
            self.bar(c,completed=False)
        self.assertEqual(len(c.engines["4h"].bars),0)

    def test_duplicate_old_bar_no_clock_advance(self):
        c=RecognitionContext(1)
        self.bar(c)
        c.quote(T+timedelta(seconds=1),buy=106,sell=105)
        self.assertEqual(self.bar(c),())
        self.assertEqual(c.movement.clock,T+timedelta(seconds=1))
        with self.assertRaises(ValueError):
            c.completed("4h",end=T,known_at=T,open=100,high=100,low=90,close=99)

    def test_out_of_order_new_bar_rejected(self):
        c=RecognitionContext(1)
        c.quote(T,buy=106,sell=105)
        with self.assertRaises(ValueError):
            self.bar(c,"1h",end=T-timedelta(hours=1))
        self.assertFalse(c.engines["1h"].bars)

    def test_tick_not_structural_event(self):
        c=RecognitionContext(1)
        self.bar(c)
        c.quote(T+timedelta(seconds=1),buy=111,sell=110)
        self.assertEqual(len(c.engines["4h"].bars),1)
        self.assertEqual(c.engines["4h"].direction,"UNKNOWN")
        self.assertEqual(c.snapshot()["4h"]["price_observed"],D(110))

    def test_range_provider_and_gap(self):
        c=RecognitionContext(1)
        c.range_fact("1h",lower=Reference(90,T,"existing"),upper=Reference(110,T,"existing"),
                     source="existing",known_at=T)
        c.quote(T+timedelta(seconds=1),buy=106,sell=105)
        self.assertIn("established_range_inside",c.snapshot()["1h"]["phase_evidence"])
        c.quote_gap(T+timedelta(seconds=2))
        self.assertIsNone(c.snapshot()["1h"]["consolidation"])
        self.assertEqual(c.snapshot()["1h"]["price_quality"],"unobserved")

    def test_unknown_not_manufactured_consolidation(self):
        c=RecognitionContext(1)
        self.bar(c)
        self.assertIsNone(c.snapshot()["4h"]["consolidation"])
        self.assertIn("unresolved",c.snapshot()["4h"]["phase_evidence"])

    def test_large_frame_bar_does_not_replay_other_timeframes(self):
        c=RecognitionContext(1)
        self.bar(c)
        self.assertIsNone(c.snapshot()["1h"]["price_observed"])
        self.assertFalse(c.engines["1h"].bars)

    def test_daily_up_hourly_down_stays_independent(self):
        c=RecognitionContext(1,timeframes=("1d","1h"))
        points=[6,8,5,12,7,10,6,6.5,4,5.8,4.5,5.5,3.4]
        for tf, step, start, sign in (("1d",timedelta(days=1),T-timedelta(days=13),-1),
                                      ("1h",timedelta(hours=1),T,1)):
            for i,v in enumerate(points):
                v=D(str(20+sign*v)); at=start+i*step
                c.completed(tf,end=at,known_at=at,open=v,high=v+D(".1"),low=v-D(".1"),close=v)
        self.assertEqual(c.engines["1d"].direction,"UP")
        self.assertEqual(c.engines["1h"].direction,"DOWN")
        s=c.snapshot()
        self.assertEqual(s["1h"]["relative_to_parents"]["1d"],"opposed")
        self.assertIn("opposed_child_movement",s["1d"]["phase_evidence"])
        c.quote(T+timedelta(hours=13),buy=2,sell=1)
        self.assertEqual(c.engines["1d"].direction,"UP")
        self.assertEqual(c.engines["1h"].direction,"DOWN")
        self.assertEqual(c.snapshot()["1d"]["campaign"]["last_state"]["available_at"],
                         c.availability["1d"][c.engines["1d"].campaign.established])

if __name__=="__main__": unittest.main()
