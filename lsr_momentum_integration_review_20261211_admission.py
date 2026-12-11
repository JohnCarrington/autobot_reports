"""Read-only: production's own analyser (5-minute state), Market Context regime, regime admission (Phase 4 + RT-3 +
Phase 6 X-1) and direction rule at each researched LSR / Momentum signal, on tick_store candles (the same vendor ticks,
true UTC, broker-like prices). Never writes production files; switches as production .env except STP structural off
(no planner files for 2024-26). Run from /opt/autobot with its venv."""
import csv
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, "/opt/autobot")
from analyser.context import ContextBefore                     # noqa: E402
from analyser.direction import BUY_SIDE, decide               # noqa: E402
from analyser.market_state import MemoStore, StateTracker      # noqa: E402
from analyser.regime import CONTINUATION, admission            # noqa: E402
from config.settings_loader import load_settings               # noqa: E402
from prices.indicators import ema                              # noqa: E402
from prices.store import CandleStore                           # noqa: E402
from strategies.common import range_admission                  # noqa: E402
from strategies.replay import StrategyRunner                   # noqa: E402
from tests.technical.test_trade_manager import Over            # noqa: E402
from news.calendar import big_news_windows                     # noqa: E402
import json                                                    # noqa: E402
CAL = json.load(open("/opt/autobot/data/research/news/finnhub_calendar.json"))
CAL = CAL[next(iter(CAL))] if isinstance(CAL, dict) else CAL

UTC = timezone.utc
NS = 10**9
base = load_settings(switches_from=Path("/opt/autobot/.env")).for_pair("GBPUSD")
S = Over(base, switches={**{k: v for k, v in vars(base.switches).items() if not k.startswith("_")},
                         "stp_structural": False, "stp_authorises_entries": False},
         news={**{k: v for k, v in vars(base.news).items() if not k.startswith("_")}, "folder": "/tmp/lsr_mom_news_scratch"})
store = CandleStore(Path("/opt/autobot/data/research/tick_store/GBPUSD"), base.candles.compress_after_days)


def floor5(t):
    return t - timedelta(minutes=t.minute % 5, seconds=t.second, microseconds=t.microsecond)


def main():
    trades = list(csv.DictReader(open(sys.argv[1])))
    out = csv.writer(open(sys.argv[2], "w", newline=""))
    out.writerow(["strategy", "date", "side", "sig_utc", "pips", "reason", "state", "state_dir", "regime", "regime_dir",
                  "rej_why", "cont_why", "direction_rule", "news_no_open", "news_close_utc", "exit_utc"])
    for d in sorted({r["date"] for r in trades}):
        day = [r for r in trades if r["date"] == d]
        end = datetime.fromisoformat(d).replace(tzinfo=UTC) + timedelta(days=1)
        memo = MemoStore(store)
        tracker = StateTracker(S, memo)
        tracker.replay(end)
        runner = StrategyRunner(S, store, tracker, hourly_end=end)
        runner.step()
        allc = runner.warm + runner.week
        e100 = ema(allc, S.chart.price, S.analyser.direction_ema_periods)
        idx = {c.start: i for i, c in enumerate(runner.week)}
        before = ContextBefore(S, store)
        dstart = end - timedelta(days=1)
        lo_s, hi_s = (dstart - timedelta(days=1)).isoformat()[:10], (end + timedelta(days=1)).isoformat()[:10]
        cal = [e for e in CAL if lo_s <= e["time_utc"][:10] <= hi_s]
        wins = big_news_windows(S, "GBPUSD", dstart - timedelta(hours=2), end + timedelta(hours=2), cal)
        for r in sorted(day, key=lambda r: int(r["sig_ns"])):
            t = datetime.fromtimestamp(int(r["sig_ns"]) / NS, UTC)
            c0 = floor5(t)
            i = idx.get(c0 - timedelta(minutes=5))
            st = runner.state_after(i) if i is not None else None
            ctx = before(c0)
            price = D(str(round(float(r["entry_px"]) * 10000, 1)))
            direction = "buy" if r["side"] == "LONG" else "sell"
            name = "LSR" if r["strategy"] == "LSR" else "Momentum"
            rej, _ = range_admission(S, name, direction, price, ctx)       # default group for an unlisted name
            cont, _ = admission(ctx, CONTINUATION, direction, price, S.rejection.near_level_within_pips,
                                exhaustion=True)                           # CONTINUATION without TSI
            piv = runner.pivot_at(c0)
            e = e100.get(c0 - timedelta(minutes=5))
            rule = decide(price, "the price", piv, e, "5m 100 EMA", e is not None)
            need = BUY_SIDE if direction == "buy" else "sell side"
            reg = getattr(ctx, "regime", None) if ctx is not None else None
            xt = datetime.fromtimestamp(int(r["exit_ns"]) / NS, UTC)
            no_open = "; ".join(w.event for w in wins if w.no_new_trades_from <= t <= w.no_new_trades_until)
            closes = [w.close_open_trades_at for w in wins if t < w.close_open_trades_at < xt]
            news_close = min(closes).isoformat() if closes else ""
            out.writerow([r["strategy"], d, r["side"], t.isoformat(), r["pips"], r["reason"],
                          st.state if st else "", st.direction if st else "",
                          getattr(reg, "regime", ""), getattr(reg, "direction", ""),
                          rej or "", cont or "", "ok" if rule.side == need else f"refused ({rule.side})",
                          no_open, news_close, xt.isoformat()])
        print(d, len(day), flush=True)


if __name__ == "__main__":
    main()
