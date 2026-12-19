import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

from movement import Bar, HistoricM5Structure, MovementContext, Reference, Structure

T = datetime(2026,12,18,6,tzinfo=timezone.utc)

def at(minute):
    return T + timedelta(minutes=minute)

def ref(price, minute=0, source="fixture"):
    return Reference(D(str(price)), at(minute), source)

def st(tf, minute, direction, origin=None, protection=None, **kw):
    return Structure(tf, at(minute), direction, "fixture structural provider",
                     ref(origin, minute) if origin is not None else None,
                     ref(protection, minute) if protection is not None else None, **kw)

class TestMovement(unittest.TestCase):
    def setUp(self):
        self.c = MovementContext(1)
        self.c.structure(st("4h",0,"up",100,110))
        self.c.structure(st("1h",0,"down",140,135))
        self.c.structure(st("5m",0,"down",132,129))

    def q(self, minute, p, usable=True):
        return self.c.quote(at(minute),sell=p,buy=D(str(p))+D("0.5"),usable=usable)

    def event(self, events, tf, kind):
        return any(e.timeframe == tf and e.kind == kind for e in events)

    def test_three_structures_can_disagree(self):
        self.q(1,120)
        x = self.c.snapshot()
        self.assertEqual([x[k]["last_established"] for k in ("4h","1h","5m")], ["up","down","down"])

    def test_local_turn_not_htf_turn(self):
        self.q(1,120)
        self.c.structure(st("5m",2,"up",120,121))
        self.q(3,126)
        x = self.c.snapshot()
        self.assertEqual([x[k]["last_established"] for k in ("4h","1h","5m")], ["up","down","up"])
        self.assertEqual(x["5m"]["history_count"],1)

    def test_extension_and_retracement_retain_origin(self):
        self.q(1,120)
        self.q(2,124)
        self.q(3,127)
        self.q(4,125)
        x = self.c.snapshot()["4h"]
        self.assertEqual(x["origin"].price,100)
        self.assertEqual(x["observed_extreme"],127)
        self.assertEqual(x["retracement_pips"],2)
        self.assertEqual(x["local_position"],"retracing")

    def test_tick_breach_not_structural_reversal(self):
        self.q(1,120)
        e = self.q(2,130)
        self.assertTrue(self.event(e,"5m","protection_breach_observed"))
        self.assertEqual(self.c.snapshot()["5m"]["last_established"],"down")
        self.assertEqual(self.c.snapshot()["1h"]["last_established"],"down")

    def test_reclaim_does_not_change_leg(self):
        self.q(1,120)
        self.q(2,130)
        self.assertTrue(self.event(self.q(3,128),"5m","protection_reclaim_observed"))
        self.assertEqual(self.c.snapshot()["5m"]["history_count"],0)

    def test_repeated_beyond_not_repeated_flip_or_event(self):
        self.q(1,120)
        self.q(2,130)
        e=self.q(3,131)
        self.assertFalse(self.event(e,"5m","protection_breach_observed"))
        self.assertEqual(self.c.snapshot()["5m"]["last_established"],"down")

    def test_mixed_structure_is_reported_not_invented_direction(self):
        self.c.structure(st("5m",1,"mixed"))
        self.assertEqual(self.c.snapshot()["5m"]["structure"],"mixed")
        self.assertEqual(self.c.snapshot()["5m"]["last_established"],"down")

    def test_invalidation_is_not_opposite_movement(self):
        self.c.structure(st("5m",1,"mixed",invalidates_previous=True))
        x=self.c.snapshot()["5m"]
        self.assertEqual(x["last_established"],"down")
        self.assertEqual(x["local_position"],"invalidated")

    def test_confirmed_opposite_and_invalidation_same_source_update(self):
        e=self.c.structure(st("5m",1,"up",120,121,invalidates_previous=True))
        self.assertTrue(self.event(e,"5m","structural_invalidation"))
        self.assertTrue(self.event(e,"5m","structure_established"))
        self.assertEqual(self.c.snapshot()["5m"]["last_established"],"up")
        self.assertEqual(self.c.snapshot()["5m"]["history_count"],1)

    def test_stale_refs_do_not_renew_invalidated_movement(self):
        old=self.c.frames["5m"].structure
        self.c.structure(st("5m",1,"mixed",invalidates_previous=True))
        self.c.structure(Structure("5m",at(2),old.direction,old.source,old.origin,old.protected))
        self.assertEqual(self.c.snapshot()["5m"]["local_position"],"invalidated")
        self.c.structure(st("5m",3,"up",120,122))
        self.assertEqual(self.c.snapshot()["5m"]["last_established"],"up")

    def test_duplicate_snapshot_does_not_restart_movement(self):
        old=self.c.frames["5m"].structure
        self.q(1,120)
        n=Structure("5m",at(2),old.direction,old.source,old.origin,old.protected)
        self.assertEqual(self.c.structure(n),[])
        self.assertEqual(self.c.snapshot()["5m"]["established"],at(0))
        self.assertEqual(self.c.snapshot()["5m"]["observed_extreme"],120)

    def test_new_protection_does_not_claim_crossing(self):
        self.q(1,128)
        self.c.structure(st("5m",2,"down",132,127))
        e = self.q(3,128)
        self.assertTrue(self.event(e,"5m","beyond_protection_at_observation"))
        self.assertEqual(self.c.snapshot()["5m"]["origin"].price,132)

    def test_range_edges_not_directions(self):
        self.c.structure(st("1h",1,"range",upper=ref(135,1),lower=ref(115,1)))
        self.q(2,125)
        e=self.q(3,138)
        self.assertTrue(self.event(e,"1h","range_position_above"))
        self.assertEqual(self.c.snapshot()["1h"]["structure"],"range")
        self.q(4,129)
        self.assertEqual(self.c.snapshot()["1h"]["range_position"],"inside")

    def test_wick_without_inventing_intrabar_order(self):
        self.q(1,120)
        e=self.c.closed_bar(at(5),high=131,low=119,close=128)
        self.assertTrue(self.event(e,"5m","wick_beyond_close_inside"))
        self.assertFalse(self.event(e,"5m","protection_reclaim_observed"))
        self.assertEqual(self.c.snapshot()["5m"]["quality"],"bar_close")

    def test_ohlc_retracement_uses_close(self):
        self.c.closed_bar(at(5),high=128,low=112,close=126)
        x=self.c.snapshot()["4h"]
        self.assertEqual(x["observed_extreme"],128)
        self.assertEqual(x["retracement_pips"],2)
        self.assertEqual(self.c.frames["4h"].leg.retrace_to,126)

    def test_gap_marks_unknown_crossing_time(self):
        self.q(1,120)
        self.q(2,121,usable=False)
        self.assertEqual(self.c.snapshot()["5m"]["quality"],"gap")
        self.assertTrue(self.event(self.q(3,130),"5m","beyond_protection_at_observation"))
        self.assertFalse(self.c.snapshot()["5m"]["path_complete"])

    def test_chart_side_is_explicit(self):
        c=MovementContext(1,"buy")
        c.structure(st("5m",0,"down",132,129))
        e=c.quote(at(1),buy=130,sell=128)
        self.assertTrue(self.event(e,"5m","beyond_protection_at_observation"))

    def test_chronology(self):
        self.q(2,120)
        with self.assertRaises(ValueError):
            self.q(1,121)

    def test_point_in_time_references(self):
        with self.assertRaises(ValueError):
            Structure("4h",at(0),"up","fixture",ref(100,1),ref(110,0))

    def test_crossed_quote_rejected(self):
        with self.assertRaises(ValueError):
            self.c.quote(at(1),buy=120,sell=121)

    def test_confirmed_lower_high_is_fact_not_reversal(self):
        self.c.structure(Structure("4h",at(1),"up","source",ref(100),ref(110),
                                   swing_high=ref(130,1)))
        e=self.c.structure(Structure("4h",at(2),"mixed","source",
                                     swing_high=ref(128,2)))
        self.assertTrue(self.event(e,"4h","lower_high"))
        self.assertEqual(self.c.snapshot()["4h"]["last_established"],"up")
        self.assertEqual(self.c.snapshot()["4h"]["structure"],"mixed")

    def test_ppp_used(self):
        c=MovementContext(10)
        c.structure(st("4h",0,"up",100,110))
        c.quote(at(1),sell=120,buy=121)
        self.assertEqual(c.snapshot()["4h"]["observed_extreme_from_origin_pips"],2)

class TestHistoricM5(unittest.TestCase):
    def series(self,mid,vals):
        for i, v in enumerate(vals):
            start=at(mid+i*5)
            yield Bar(start,start+timedelta(minutes=5),D(v)+1,D(v)-1,v)

    def test_pivot_cannot_be_confirmed_before_right_shoulder(self):
        m=HistoricM5Structure()
        bars=list(self.series(0,[10,11,12,15,13,12,11]))
        for b in bars[:6]:
            m.advance(b)
            self.assertFalse(m.highs)
        m.advance(bars[6])
        self.assertEqual(m.highs[0].pivot,at(15))
        self.assertEqual(m.highs[0].known,at(35))

    def test_confirmed_hh_hl(self):
        m=HistoricM5Structure()
        # Two lower pivots and two upper pivots, separated enough to confirm.
        vals=[12,11,10,8,10,12,14,16,14,12,11,10,11,14,16,19,17,15,14]
        for b in self.series(0,vals):
            last=m.advance(b)
        self.assertEqual(last.direction,"up")
        self.assertEqual(last.protected.price,9)
        self.assertLess(last.protected.pivot,last.protected.known)

    def test_no_swing_across_missing_bars(self):
        m=HistoricM5Structure()
        for b in self.series(0,[10,11,12,15,13,12]):
            m.advance(b)
        m.advance(next(self.series(60,[11])))
        self.assertFalse(m.highs)
        self.assertEqual(len(m.bars),1)

    def test_repeated_high_not_strict_swing(self):
        m=HistoricM5Structure()
        for b in self.series(0,[10,11,12,15,15,12,11]):
            m.advance(b)
        self.assertFalse(m.highs)

if __name__ == "__main__":
    unittest.main()
