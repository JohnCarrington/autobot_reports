"""Build 1 tests: five-scale context + price observation on the REAL copied store (worktree data/), plus synthetic
contract fixtures for the episode layer. Research only; nothing here touches /opt/autobot or the broker."""
from __future__ import annotations

import sys
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import htf_context as H  # noqa: E402
from movement import ALL_TF, MovementContext, Reference, Structure  # noqa: E402

UTC = timezone.utc
T = lambda *a: datetime(*a, tzinfo=UTC)  # noqa: E731


def key(e):
    return (e["t"], e["tf"], e["kind"], e["price"], str(e["ref"]), e["via"])


class RealStore(unittest.TestCase):
    """Wed 16 Dec 18:00 -> Fri 18 Dec 22:00 with ticks; covers a daily close (17, 18 Dec 00:00), 4h closes and the
    weekly close (Fri 22:00)."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.e1, cls.e2 = T(2026, 12, 17, 6), T(2026, 12, 18, 9), T(2026, 12, 18, 22)
        cls.ob1, cls.rows1 = H.run(cls.a, cls.e1, warm=timedelta(days=1), ticks=True)
        cls.ob2, cls.rows2 = H.run(cls.a, cls.e2, warm=timedelta(days=1), ticks=True)

    def test_prefix_is_point_in_time(self):
        """Everything known by e1 is identical whether the run stops at e1 or goes on: no later candle is read early."""
        p1 = [key(e) for e in self.ob1.trace if e["t"] <= self.e1.isoformat()]
        p2 = [key(e) for e in self.ob2.trace if e["t"] <= self.e1.isoformat()]
        self.assertEqual(p1, p2)
        self.assertGreater(len(p1), 1000)

    def test_rebuild_is_deterministic(self):
        ob3, _ = H.run(self.a, self.e1, warm=timedelta(days=1), ticks=True)
        self.assertEqual([key(e) for e in ob3.trace], [key(e) for e in self.ob1.trace])
        self.assertEqual(ob3.side_by_side(), self.ob1.side_by_side())

    def test_all_five_scales_side_by_side(self):
        t, row = self.rows2[-1]
        self.assertEqual(tuple(row), ALL_TF)
        for v in row.values():
            self.assertIn("phase", v)

    def test_references_never_after_their_reading(self):
        for e in self.ob2.trace:
            r = e.get("ref") or {}
            if "known" in r:
                self.assertLessEqual(r["known"], e["t"], e)

    def test_daily_read_when_the_builder_stores_it(self):
        """17 Dec daily has 285 of 288 parts: prices/builder stores it when the 00:00-00:05 candle arrives (00:05)."""
        d = {e["t"] for e in self.ob2.trace if e["via"] == "1d close"}
        self.assertEqual(d, {"2026-12-18T00:05:00+00:00"})
        # Friday 18 Dec's daily and the week's weekly candle are not in the store before the Sunday open
        # (prices/builder.build_due waits for a later 5-minute candle): never read here.
        self.assertFalse([e for e in self.ob2.trace if e["via"] == "1w close"])

    def test_ticks_used_and_no_synthetic_bar_ticks(self):
        self.assertGreater(self.ob2.tick_bars, 300)
        bar_obs = [e for e in self.ob2.trace if e["via"] == "bar" and e["t"] > T(2026, 12, 17, 6).isoformat()]
        # bars are used ONLY where the store holds no tick for that bar
        for e in bar_obs:
            t = datetime.fromisoformat(e["t"])
            self.assertFalse(H.A.ticks_between(t - timedelta(minutes=5), t), e)

    def test_episodes_fewer_than_raw_crossings(self):
        eps = len(self.ob2.episodes.closed) + len(self.ob2.episodes.open)
        self.assertGreater(self.ob2.episodes.raw, 2 * eps)

    def test_restart_mid_week_same_higher_frames(self):
        """A run started later (restart) rebuilt from the store agrees on the 1d/4h/1w legs and protections at a
        common time; lower frames may differ only by their own warm-up (reported, not asserted)."""
        ob4, _ = H.run(T(2026, 12, 18, 6), self.e2, warm=timedelta(hours=12), ticks=True)
        a, b = ob4.side_by_side(), self.ob2.side_by_side()
        for tf in ("1w", "1d", "4h"):
            self.assertEqual((a[tf]["structure"], a[tf]["leg"], a[tf]["protected"], a[tf]["origin"]),
                             (b[tf]["structure"], b[tf]["leg"], b[tf]["protected"], b[tf]["origin"]), tf)

    def test_last_established_leg_independent_of_start(self):
        """Defect found 19 Dec: the weekly reading is 'mixed' (contraction) since November; the last ESTABLISHED
        weekly leg must be the same from any start, not 'none' for a start inside the mixed period."""
        legs = []
        for warm in (timedelta(hours=6), timedelta(days=9)):
            ob, _ = H.run(T(2026, 12, 18, 6), T(2026, 12, 18, 7), warm=warm, ticks=False)
            v = ob.side_by_side()
            legs.append({tf: (v[tf]["structure"], v[tf]["leg"], v[tf]["origin"], v[tf]["protected"])
                         for tf in ("1w", "1d", "4h")})
        self.assertEqual(legs[0], legs[1])
        self.assertEqual(legs[0]["1w"][0], "mixed")
        self.assertIsNotNone(legs[0]["1w"][1])


class Weekend(unittest.TestCase):
    """Fri 11 Dec close -> Sun 13 Dec open (21:00 UTC) -> Mon 14 Dec."""

    @classmethod
    def setUpClass(cls):
        cls.ob, _ = H.run(T(2026, 12, 13, 21), T(2026, 12, 14, 2), warm=timedelta(days=3), ticks=False)

    def test_weekend_gap_marks_every_frame(self):
        gaps = [e for e in self.ob.trace if e["kind"] == "gap"]
        self.assertTrue(any(e["detail"].startswith("no M5 bars 2026-12-11T22:00") for e in gaps), gaps)

    def test_friday_daily_and_weekly_read_at_sunday_open_as_the_builder_stores_them(self):
        """Weekly 6-11 Dec had 1440 of 1452 parts: stored only when the first Sunday 5-minute candle arrived."""
        w = [e for e in self.ob.trace if e["via"] == "1w close"]
        self.assertTrue(w)
        self.assertTrue(all(e["t"] == "2026-12-13T21:05:00+00:00" for e in w), w)
        late = {(tf, str(end)) for tf, end, rp, *_ in self.ob.late_candles}
        self.assertIn(("1w", "2026-12-11 22:00:00+00:00"), late)
        # the first Sunday prices are observed BEFORE the weekly structure is read
        first_bar = next(i for i, e in enumerate(self.ob.trace) if e["via"] in ("bar", "tick")
                         and e["t"] >= "2026-12-13T21:00")
        first_w = next(i for i, e in enumerate(self.ob.trace) if e["via"] == "1w close")
        self.assertLess(first_bar, first_w)


class EpisodeContract(unittest.TestCase):
    """Synthetic fixtures: flicker across a protected reference is one episode; the completed M5 close decides."""

    def setUp(self):
        self.ctx = MovementContext(1, timeframes=("1h",))
        self.ep = H.Episodes(self.ctx)
        t0 = T(2026, 1, 5, 8)
        o, p = Reference(100, t0, "x"), Reference(110, t0, "x")
        self.ctx.structure(Structure("1h", t0, "up", "fixture", o, p))
        self.t0 = t0

    def feed(self, sec, price):
        out = []
        for e in self.ctx.quote(self.t0 + timedelta(seconds=sec), buy=D(price) + D("0.5"), sell=D(price)):
            out += self.ep.on_raw(e)
        return out

    def test_flicker_is_one_episode_and_failed_at_close_inside(self):
        self.feed(1, 115)
        kinds = []
        for i, p in enumerate((109, 111, 109.5, 110.5, 108, 112)):
            kinds += [e.kind for e in self.feed(2 + i, p)]
        self.assertEqual(kinds.count("breach_episode_open"), 1)
        self.assertEqual(self.ep.open["1h"]["crossings"], 3)
        out = self.ep.at_m5_close(self.t0 + timedelta(minutes=5), D(112))
        self.assertEqual([e.kind for e in out], ["failed_breach_closed_inside"])
        self.assertFalse(self.ep.open)

    def test_held_reported_once_then_superseded_by_structure(self):
        self.feed(1, 115)
        self.feed(2, 108)
        self.assertEqual([e.kind for e in self.ep.at_m5_close(self.t0 + timedelta(minutes=5), D(107))],
                         ["breach_held_at_m5_close"])
        self.assertEqual(self.ep.at_m5_close(self.t0 + timedelta(minutes=10), D(106)), [])
        t = self.t0 + timedelta(minutes=11)
        evs = self.ctx.structure(Structure("1h", t, "mixed", "fixture", invalidates_previous=True))
        out = [k for e in evs for k in self.ep.on_raw(e)]
        self.assertEqual([e.kind for e in out], ["episode_superseded"])

    def test_duplicate_and_equal_time_ticks_add_nothing(self):
        self.feed(1, 115)
        n = len(self.ctx.quote(self.t0 + timedelta(seconds=1), buy=D("115.5"), sell=D(115)))
        self.assertEqual(n, 0)


class PremiseContract(unittest.TestCase):
    def test_premise_reads_own_frame_only(self):
        ob, _ = H.run(T(2026, 12, 18, 6), T(2026, 12, 18, 8), warm=timedelta(days=1), ticks=False)
        for tf in ALL_TF:
            for d in ("up", "down"):
                r = H.premise_evidence(ob, tf, d)
                self.assertIn(r["verdict"], ("support", "contradict", "unresolved"))
                self.assertEqual(r["timeframe"], tf)
        up, dn = H.premise_evidence(ob, "1d", "up"), H.premise_evidence(ob, "1d", "down")
        if up["verdict"] != "unresolved":
            self.assertNotEqual(up["verdict"], dn["verdict"])


if __name__ == "__main__":
    unittest.main()
