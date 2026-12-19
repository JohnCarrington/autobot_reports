from datetime import datetime,timezone,timedelta
from decimal import Decimal as D
import unittest
from recognition_context import RecognitionContext
from movement import Reference
from expectation import ExpectedMovement,inspect

T=datetime(2026,1,5,12,tzinfo=timezone.utc)
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=RecognitionContext(1,timeframes=("1d","1h"))
        self.c.quote(T,buy=101,sell=100)
    def test_actual_price_progress_not_permission(self):
        s=ExpectedMovement("plan-1","1h","up",T,Reference(100,T,"STP"),Reference(120,T,"STP"),Reference(90,T,"STP"))
        self.c.quote(T+timedelta(seconds=1),buy=106,sell=105)
        a=inspect(self.c,s)
        self.assertEqual(a["progress_pips"],D(5));self.assertEqual(a["remaining_pips"],D(15))
        self.assertEqual(a["relative_to_expected"]["1d"],"unresolved");self.assertFalse(a["observed_beyond_invalidation"])
        self.assertNotIn("authorised",a)
    def test_down_and_gap(self):
        s=ExpectedMovement("plan-2","1h","down",T,Reference(100,T,"STP"),Reference(80,T,"STP"),Reference(110,T,"STP"))
        self.c.quote(T+timedelta(seconds=1),buy=112,sell=111)
        self.assertTrue(inspect(self.c,s)["observed_beyond_invalidation"])
        self.c.quote_gap(T+timedelta(seconds=2))
        self.assertIsNone(inspect(self.c,s)["observed_beyond_invalidation"])
    def test_future_source_reference(self):
        with self.assertRaises(ValueError):
            ExpectedMovement("p","1h","up",T,Reference(100,T+timedelta(seconds=1),"future"))
