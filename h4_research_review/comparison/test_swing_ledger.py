import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
from decimal import Decimal
import unittest
from swing_ledger import Bar,SwingLedger
ROOT=Path(__file__).resolve().parent
EPOCH=datetime(2026,1,1,tzinfo=timezone.utc)
def B(i,h,l,delay=0):
    t=EPOCH+timedelta(hours=i)
    return Bar(t,h,l,t+timedelta(minutes=delay))
class Tests(unittest.TestCase):
    def test_containment_equal_boundary_and_delayed_known(self):
        e=SwingLedger('H1')
        # 1 is a mother high; 2 and 3 are inside it. 4 retains low equality,
        # and only its availability can confirm the earlier high.
        for b in [B(0,10,4),B(1,12,5),B(2,11,6),B(3,10,7)]:
            self.assertEqual(e.update(b),())
        p=e.update(B(4,11,5,5))
        self.assertEqual(len(p),1)
        self.assertEqual((p[0].ref.formation,p[0].known_at,p[0].rank),(B(1,12,5).end,B(4,11,5,5).known_at,1))
        self.assertEqual(e.references_asof(B(4,11,5).end),())
    def test_w2_promotion_immutable_identity(self):
        e=SwingLedger('H1')
        for i,(h,l) in enumerate([(10,5),(12,6),(11,4),(15,6),(11,4),(13,6),(11,4)]):
            e.update(B(i,h,l))
        p=[p for p in e.history if p.ref.side=='high' and p.ref.formation==B(3,15,6).end]
        self.assertEqual([x.rank for x in p],[1,2])
        self.assertEqual(p[0].ref,p[1].ref)
        self.assertLess(p[0].known_at,p[1].known_at)
        q=[x for x in e.references_asof(p[0].known_at) if x.ref==p[0].ref][0]
        self.assertEqual(q.rank,1)
    def test_idempotency_and_order(self):
        e=SwingLedger('M5')
        b=B(2,10,4);e.update(b);self.assertEqual(e.update(b),())
        with self.assertRaises(ValueError):e.update(B(2,11,4))
        with self.assertRaises(ValueError):e.update(B(1,10,4))
    def test_bad_bars(self):
        with self.assertRaises(ValueError):B(3,4,5)
        with self.assertRaises(ValueError):B(3,4,3,-1)
    def test_h4_every_promotion_matches_existing_C1_fixtures(self):
        fix=ROOT.parent/'GBPUSD_H4_C1_Recognition_Engine_v1_20261218'/'fixtures'
        for block in ('development','later'):
            e=SwingLedger('H4')
            with (fix/(block+'_h4.csv')).open() as f:
                for r in csv.DictReader(f):
                    t=datetime.fromisoformat(r['end'])
                    e.update(Bar(t,r['high'],r['low'],t))
            def key(p):
                return (p.ref.side,p.rank,p.ref.formation,p.ref.price,p.known_at,p.left,p.right)
            with (fix/(block+'_expected_pivots.csv')).open() as f:
                exp=[(r['side'],int(r['level']),datetime.fromisoformat(r['formation']),Decimal(r['price']),datetime.fromisoformat(r['known']),datetime.fromisoformat(r['left']),datetime.fromisoformat(r['right'])) for r in csv.DictReader(f)]
            self.assertEqual(sorted(map(key,e.history)),sorted(exp))
    def test_all_horizon_comparison_known_time_parity(self):
        # Check the actual generic adapter against independently calculated
        # research hierarchy observations on every data horizon.
        from compare import load_h4,coarse,ticks,ladder
        series=[]
        for block in ('development','later'):
            h=load_h4(block)
            series += [('H4',h),('D1',coarse(h,'daily')),('W1w',coarse(h,'weekly'))]
        m,h,_=ticks();series += [('H1',h),('M5',m)]
        for tf,rows in series:
            e=SwingLedger(tf)
            for b in rows:e.update(Bar(b['end'],b['high'],b['low'],b['end']))
            actual={}
            for p in e.history:actual.setdefault((p.ref.side,p.ref.formation),{})[p.rank]=p.known_at
            self.assertEqual(actual,ladder(rows)[0],tf)
if __name__=='__main__':unittest.main(verbosity=2)
