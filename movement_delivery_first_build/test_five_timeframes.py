"""Integration contract: externally supplied structure, single shared price stream.
Synthetic event fixtures, not a trend-recognition or strategy-performance test.
"""
from datetime import timedelta
from decimal import Decimal as D
import unittest

from movement import ALL_TF, MovementContext, Structure, Reference
from test_movement import at, st


class FiveTimeframeContract(unittest.TestCase):
    def setUp(self):
        self.ctx = MovementContext(1, timeframes=ALL_TF)
        for tf, direction, origin, protection in (
            ('1w', 'up', 90, 100), ('1d', 'up', 95, 105),
            ('4h', 'up', 100, 110), ('1h', 'down', 140, 135),
            ('5m', 'down', 132, 129),
        ):
            self.ctx.structure(st(tf, 0, direction, origin, protection))

    def quote(self, minute, p):
        return self.ctx.quote(at(minute), sell=p, buy=D(str(p))+D('0.5'))

    def dirs(self):
        return [self.ctx.snapshot()[tf]['last_established'] for tf in ALL_TF]

    def test_default_contract_unchanged(self):
        self.assertEqual(tuple(MovementContext(1).snapshot()), ('4h','1h','5m'))

    def test_single_tick_stream_simultaneous_independent_context(self):
        self.quote(1,120)
        self.assertEqual(self.dirs(), ['up','up','up','down','down'])
        self.assertTrue(all(v['last_observed']==at(1) for v in self.ctx.snapshot().values()))

    def test_local_reversal_not_parent_reversal(self):
        self.quote(1,120)
        self.ctx.structure(st('5m',2,'up',120,121))
        self.quote(3,126)
        self.assertEqual(self.dirs(), ['up','up','up','down','up'])

    def test_intrabar_breach_and_reclaim_do_not_flip_higher_timeframe(self):
        self.quote(1,120)
        events=self.quote(2,104)
        self.assertTrue(any(e.timeframe=='1d' and e.kind=='protection_breach_observed' for e in events))
        events=self.quote(3,106)
        self.assertTrue(any(e.timeframe=='1d' and e.kind=='protection_reclaim_observed' for e in events))
        self.assertEqual(self.dirs(), ['up','up','up','down','down'])

    def test_confirmed_daily_break_does_not_invalidate_weekly(self):
        self.ctx.structure(st('1d',1,'mixed',invalidates_previous=True))
        self.assertEqual(self.ctx.snapshot()['1d']['local_position'],'invalidated')
        self.assertNotEqual(self.ctx.snapshot()['1w']['local_position'],'invalidated')
        self.ctx.structure(st('1d',2,'down',125,120))
        self.assertEqual(self.dirs(), ['up','down','up','down','down'])

    def test_late_daily_candle_not_usable_in_advance(self):
        known=at(5)
        reference=Reference(100,known,'daily provider',pivot=at(0)-timedelta(days=1))
        with self.assertRaises(ValueError):
            Structure('1d',at(4),'up','daily provider',reference,reference)
        self.quote(4,120)
        self.ctx.structure(Structure('1d',known,'up','daily provider',reference,reference))
        self.assertEqual(self.ctx.snapshot()['1d']['protected'].known,known)

    def test_disabled_frame_rejection_does_not_advance_clock(self):
        ctx=MovementContext(1)
        with self.assertRaises(ValueError):
            ctx.structure(st('1d',10,'up',100,105))
        self.assertIsNone(ctx.clock)
        ctx.structure(st('4h',1,'up',100,105))

    def test_invalid_timeframe_configuration(self):
        for frames in ((),('5m','5m'),('bad',)):
            with self.assertRaises(ValueError):
                MovementContext(1,timeframes=frames)

    def test_gap_clears_observation_on_all_frames(self):
        self.quote(1,120)
        self.ctx.mark_gap(at(2))
        self.assertTrue(all(v['quality']=='gap' for v in self.ctx.snapshot().values()))
        self.assertEqual(self.dirs(), ['up','up','up','down','down'])

if __name__=='__main__':
    unittest.main()
