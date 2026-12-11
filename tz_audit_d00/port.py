"""Pure-Python port of the two researched strategies (no numpy/numba/pandas), for the integration review of
11 December 2026. Read-only research: never used by the live bot.

Ports, line for line in behaviour:
  * LSR  = trend_focus/scripts/local_swing_reversal_v1_fix.py (b97a1a0) signals
           + trend_focus/scripts/exp_F_original_ml.py:manage_trade with I_MGMT (18 / 20 / 10 / 35)
           + the one-at-a-time "busy" admission of eval_lsr_v1_fix.run_vf
  * M    = strategy_research/scripts/entries_and_exits.py:tf_momentum(R=30, K=60, lock=30)
           + run_system + common.execute + ratchet_trail(30, 10, 20)

Rolling max/min use monotonic deques (O(n)) with the same earliest-index tie rule as the research loops.

Modes:
  parity : vendor bid/ask as stored, cast to float32 like the research parquet cache, SLIP 0.3, DELAY 2 ticks.
  ig     : broker-like quotes: mid of the vendor tick +/- half of the broker's typical spread for that UK half hour
           (data/research/ig_spread/GBPUSD_spread_by_half_hour.csv), floor 1.5 points during 07-21 UTC as measured
           on the broker DEMO candles Nov-Dec 2026; everything else identical.
"""
from __future__ import annotations

import ast
import csv
import struct
import sys
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PIP = 1e-4
NS = 1_000_000_000
SLIP = 0.3
DELAY = 2
LONDON = ZoneInfo("Europe/London")


# ------------------------------------------------------------------ data
def read_npy(path: Path):
    raw = path.read_bytes()
    assert raw[:6] == b"\x93NUMPY"
    major = raw[6]
    if major == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]; off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]; off = 12
    hdr = ast.literal_eval(raw[off:off + hlen].decode("latin1"))
    assert hdr["descr"] == "<f8" and not hdr["fortran_order"] and len(hdr["shape"]) == 2 and hdr["shape"][1] == 3
    n = hdr["shape"][0]
    vals = struct.unpack(f"<{3 * n}d", raw[off + hlen: off + hlen + 24 * n])
    ts = [int(round(vals[3 * k] / 1e6)) * 1_000_000 for k in range(n)]   # vendor stamps are whole milliseconds
    return ts, list(vals[1::3]), list(vals[2::3])


TZ_PERIODS = (("2024-01-01", 5), ("2024-03-10", 4), ("2024-11-03", 5), ("2025-03-09", 4), ("2025-11-02", 5))


def _last_sunday(y: int, m: int):
    from datetime import date, timedelta
    d = date(y, m, 31)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def true_shift_h(file_date: str) -> int:
    """Measured 11 Dec 2026 (weekly open/close labels, US release spikes, the broker's own 2026 prices):
    2024-2025 labels = UK local time - 5 h (+4 h to UTC from the last Sunday of March to the last Sunday of
    October, else +5 h); 2026 labels = fixed UTC-5 (+5 h). Supersedes the US-date TZ_PERIODS table."""
    from datetime import date
    d = date.fromisoformat(file_date)
    if d.year >= 2026: return 5
    return 4 if _last_sunday(d.year, 3) <= d < _last_sunday(d.year, 10) else 5


def load_utc_day(tickdir: Path, d: str, convention: str):
    """Ticks for UTC date d. convention 'research' = uniform +5h on the archive clock (as the research cache);
    'true' = the offsets measured against the broker (research/ticks.py TZ_PERIODS: New York local time)."""
    from datetime import date, timedelta
    prev = (date.fromisoformat(d) - timedelta(days=1)).isoformat()
    ts, bid, ask = [], [], []
    for fd in (prev, d):
        f = tickdir / f"{fd}.npy"
        if not f.exists(): continue
        sh = 5 if convention == "research" else true_shift_h(fd)
        t, b, a = read_npy(f)
        ts += [x + sh * 3600 * NS for x in t]; bid += b; ask += a
    y, m, dd = map(int, d.split("-"))
    lo = int(datetime(y, m, dd, tzinfo=timezone.utc).timestamp()) * NS; hi = lo + 86400 * NS
    keep = [k for k in range(len(ts)) if lo <= ts[k] < hi]
    keep.sort(key=lambda k: ts[k])            # stable: preserves file order on equal stamps
    return [ts[k] for k in keep], [bid[k] for k in keep], [ask[k] for k in keep]


def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def load_spread_table(path: Path) -> dict:
    out = {}
    for r in csv.DictReader(open(path)):
        out[r["uk_half_hour_normal_week"]] = float(r["typical_points"])
    return out


def ig_quotes(ts, bid, ask, table):
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    b2, a2 = [], []
    cache = {}
    for t, b, a in zip(ts, bid, ask):
        key30 = t // (1800 * NS)
        if key30 not in cache:
            uk = datetime.fromtimestamp(t / NS, LONDON)
            k = f"{days[uk.weekday()]} {uk.hour:02d}:{'30' if uk.minute >= 30 else '00'}"
            s = table.get(k, 1.5)
            utc_h = datetime.fromtimestamp(t / NS, timezone.utc).hour
            if 7 <= utc_h < 21:
                s = max(s, 1.5)
            cache[key30] = s * PIP
        s = cache[key30]
        mid = 0.5 * (b + a)
        b2.append(mid - s / 2); a2.append(mid + s / 2)
    return b2, a2


def uk_ns(date: str, hour: int) -> int:
    y, m, d = map(int, date.split("-"))
    return int(datetime(y, m, d, hour, 0, tzinfo=LONDON).timestamp()) * NS


def searchsorted_left(ts, x, lo=0):
    hi = len(ts)
    while lo < hi:
        mid = (lo + hi) // 2
        if ts[mid] < x: lo = mid + 1
        else: hi = mid
    return lo


# ------------------------------------------------------------------ LSR signals (v1_fix)
def lsr_signals(bid, ts, compress_min=30.0, compress_rng_pip=15.0, retreat_pip=4.0, watch_min=15.0,
                cooldown_s=1800.0, hours_start=7, hours_end=18):
    out = []
    n = len(ts)
    if n < 2: return out
    T_ns = int(compress_min * 60 * NS); cd_ns = int(cooldown_s * NS); watch_ns = int(watch_min * 60 * NS)
    R_px = compress_rng_pip * PIP; K_px = retreat_pip * PIP
    min_span = int(0.8 * T_ns)
    last_fire = -10**18
    k = 0
    dmax: deque = deque(); dmin: deque = deque()
    for i in range(1, n):
        j = i - 1                                   # window is [k, i-1]
        while dmax and bid[dmax[-1]] < bid[j]: dmax.pop()
        dmax.append(j)
        while dmin and bid[dmin[-1]] > bid[j]: dmin.pop()
        dmin.append(j)
        cutoff = ts[i] - T_ns
        # k = largest index <= i-1 with ts[k] <= cutoff, else 0 (research: while k>0 and ts[k]>cutoff: k-=1)
        while k + 1 <= i - 1 and ts[k + 1] <= cutoff: k += 1
        while dmax[0] < k: dmax.popleft()
        while dmin[0] < k: dmin.popleft()
        h = (ts[i] % (86400 * NS)) // (3600 * NS)
        if h < hours_start or h >= hours_end: continue
        if ts[i] - last_fire < cd_ns: continue
        if ts[i - 1] - ts[k] < min_span: continue
        hi_idx = dmax[0]; lo_idx = dmin[0]; hi = bid[hi_idx]; lo = bid[lo_idx]
        if hi - lo > R_px: continue
        b = bid[i]
        se = (ts[i] - ts[hi_idx] <= watch_ns) and (hi - b >= K_px)
        le = (ts[i] - ts[lo_idx] <= watch_ns) and (b - lo >= K_px)
        if se and le:
            out.append((i, -1 if ts[hi_idx] > ts[lo_idx] else +1, hi, lo, 1)); last_fire = ts[i]
        elif se:
            out.append((i, -1, hi, lo, 0)); last_fire = ts[i]
        elif le:
            out.append((i, +1, hi, lo, 0)); last_fire = ts[i]
    return out


def manage_trade(ts, bid, ask, entry_idx, side, deadline_ns, init_sl=18, protect_at=20, protect_lock=10,
                 trail_pip=35, broker_min_stop=4, delay=DELAY):
    n = len(ts)
    if entry_idx + delay >= n: return None
    e = entry_idx + delay
    if ts[e] >= deadline_ns: return None
    entry_px = ask[e] if side == +1 else bid[e]
    peak = bid[e]
    stop_px = entry_px - init_sl * PIP if side == +1 else entry_px + init_sl * PIP
    protected = False
    mfe = 0.0; mae = 0.0
    for i in range(e + 1, n):
        if ts[i] >= deadline_ns:
            x = i - 1
            px = bid[x] if side == +1 else ask[x]
            pips = ((px - entry_px) / PIP if side == +1 else (entry_px - px) / PIP) - SLIP
            return dict(side=side, entry_ns=ts[e], entry_px=entry_px, exit_ns=ts[x], exit_px=px,
                        pips=round(pips, 2), reason="deadline", mfe=mfe, mae=mae, sig_ns=ts[entry_idx])
        if side == +1 and bid[i] > peak: peak = bid[i]
        if side == -1 and bid[i] < peak: peak = bid[i]
        pnl = (bid[i] - entry_px) / PIP if side == +1 else (entry_px - ask[i]) / PIP
        mfe = max(mfe, pnl); mae = min(mae, pnl)
        if not protected and pnl >= protect_at:
            if pnl - protect_lock >= broker_min_stop:
                protected = True
                stop_px = entry_px + protect_lock * PIP if side == +1 else entry_px - protect_lock * PIP
        reason = None
        if not protected:
            if pnl <= -init_sl: reason = "initial_stop"
        else:
            if side == +1 and bid[i] <= stop_px: reason = "protect_hit"
            elif side == -1 and ask[i] >= stop_px: reason = "protect_hit"
        if reason is None:
            if side == +1 and (peak - bid[i]) / PIP >= trail_pip: reason = "trail_hit"
            elif side == -1 and (ask[i] - peak) / PIP >= trail_pip: reason = "trail_hit"
        if reason is not None:
            x = min(i + delay, n - 1)
            px = bid[x] if side == +1 else ask[x]
            pips = ((px - entry_px) / PIP if side == +1 else (entry_px - px) / PIP) - SLIP
            return dict(side=side, entry_ns=ts[e], entry_px=entry_px, exit_ns=ts[x], exit_px=px,
                        pips=round(pips, 2), reason=reason, mfe=mfe, mae=mae, sig_ns=ts[entry_idx],
                        trigger_ns=ts[i])
    x = n - 1
    px = bid[x] if side == +1 else ask[x]
    pips = ((px - entry_px) / PIP if side == +1 else (entry_px - px) / PIP) - SLIP
    return dict(side=side, entry_ns=ts[e], entry_px=entry_px, exit_ns=ts[x], exit_px=px, pips=round(pips, 2),
                reason="end-of-ticks", mfe=mfe, mae=mae, sig_ns=ts[entry_idx])


def run_lsr(ts, bid, ask, dl, hours_start=7, hours_end=18):
    trades = []; busy = -1; raw = lsr_signals(bid, ts, hours_start=hours_start, hours_end=hours_end)
    for (si, sd, hi, lo, amb) in raw:
        if ts[si] < busy: continue
        tr = manage_trade(ts, bid, ask, si, sd, dl)
        if tr is None: continue
        tr["amb"] = amb; tr["hi"] = hi; tr["lo"] = lo
        trades.append(tr); busy = tr["exit_ns"]
    return trades, raw


# ------------------------------------------------------------------ Momentum
def tf_momentum(ts, bid, s_ns, e_ns, R_pip=30, K_min=60, lock_min=30):
    s_lock = s_ns + lock_min * 60 * NS
    k_ns = K_min * 60 * NS
    signals = []; last = -10**18
    n = len(ts)
    lo_idx = 0
    dmax: deque = deque(); dmin: deque = deque()
    pushed = 0                              # indices [0, pushed) have been pushed into the deques
    for i in range(n):
        if not (ts[i] >= s_lock and ts[i] <= e_ns): continue
        if ts[i] - last < 60 * NS: continue
        while lo_idx < n and ts[lo_idx] < ts[i] - k_ns: lo_idx += 1   # searchsorted left
        if lo_idx >= i: continue
        while pushed < i:
            j = pushed
            while dmax and bid[dmax[-1]] < bid[j]: dmax.pop()
            dmax.append(j)
            while dmin and bid[dmin[-1]] > bid[j]: dmin.pop()
            dmin.append(j)
            pushed += 1
        while dmax[0] < lo_idx: dmax.popleft()
        while dmin[0] < lo_idx: dmin.popleft()
        mn = bid[dmin[0]]; mx = bid[dmax[0]]
        if (bid[i] - mn) / PIP >= R_pip:
            signals.append((i, +1)); last = ts[i]
        elif (mx - bid[i]) / PIP >= R_pip:
            signals.append((i, -1)); last = ts[i]
    return signals


def execute_ratchet(ts, bid, ask, si, side, deadline_ns, initial_R=30, tight_R=10, ratchet_at=20, latching=False):
    n = len(ts)
    e = si + DELAY
    if e >= n or ts[e] >= deadline_ns: return None
    last = min(searchsorted_left(ts, deadline_ns), n - 1)
    if last <= e: return None
    entry_px = ask[e] if side == +1 else bid[e]
    peak = bid[e]; trough = bid[e]
    mfe = 0.0; mae = 0.0; latched = False
    for i in range(e + 1, last + 1):
        if ts[i] >= deadline_ns: break
        if bid[i] > peak: peak = bid[i]
        if bid[i] < trough: trough = bid[i]
        pnl = (bid[i] - entry_px) / PIP if side == +1 else (entry_px - ask[i]) / PIP
        mfe = max(mfe, pnl); mae = min(mae, pnl)
        if pnl >= ratchet_at: latched = True
        R = tight_R if (latched if latching else pnl >= ratchet_at) else initial_R
        hit = ((peak - bid[i]) / PIP >= R) if side == +1 else ((ask[i] - trough) / PIP >= R)
        if hit:
            x = min(i + DELAY, n - 1)
            px = bid[x] if side == +1 else ask[x]
            pips = ((px - entry_px) / PIP if side == +1 else (entry_px - px) / PIP) - SLIP
            return dict(side=side, entry_ns=ts[e], entry_px=entry_px, exit_ns=ts[x], exit_px=px,
                        pips=round(pips, 2), reason="ratchet_trail", mfe=mfe, mae=mae, sig_ns=ts[si],
                        trigger_ns=ts[i])
    x = last
    px = bid[x] if side == +1 else ask[x]
    pips = ((px - entry_px) / PIP if side == +1 else (entry_px - px) / PIP) - SLIP
    return dict(side=side, entry_ns=ts[e], entry_px=entry_px, exit_ns=ts[x], exit_px=px, pips=round(pips, 2),
                reason="window-end", mfe=mfe, mae=mae, sig_ns=ts[si])


def run_m(ts, bid, ask, s_ns, e_ns, dl, latching=False):
    trades = []; occ = -1
    for (si, sd) in tf_momentum(ts, bid, s_ns, e_ns):
        if ts[si] < occ: continue
        tr = execute_ratchet(ts, bid, ask, si, sd, dl, latching=latching)
        if tr is None: continue
        trades.append(tr); occ = tr["exit_ns"]
    return trades


# ------------------------------------------------------------------ driver
def main():
    tickdir = Path(sys.argv[1]); dates = Path(sys.argv[2]).read_text().split(); mode = sys.argv[3]
    out = Path(sys.argv[4])
    # Spread table is required only for 'ig' mode; parity and true-clock vendor-price runs don't use it.
    table = None
    if mode.startswith("ig"):
        spread_csv = Path(sys.argv[5]) if len(sys.argv) > 5 else Path(
            "/opt/autobot/data/research/ig_spread/GBPUSD_spread_by_half_hour.csv")
        table = load_spread_table(spread_csv)
    w = csv.writer(open(out, "w", newline=""))
    w.writerow(["mode", "strategy", "date", "side", "sig_ns", "entry_ns", "exit_ns", "entry_px", "exit_px", "pips",
                "reason", "mfe", "mae", "amb"])
    for d in dates:
        ts, bid, ask = load_utc_day(tickdir, d, "research" if mode.startswith("parity") else "true")
        if mode.startswith("parity") or mode == "recovered":
            bid = [f32(x) for x in bid]; ask = [f32(x) for x in ask]
        elif mode.startswith("ig"):
            bid, ask = ig_quotes(ts, bid, ask, table)
        s_ns = uk_ns(d, 6); e_ns = uk_ns(d, 20); dl = e_ns - 5 * 60 * NS
        # Historical reproduction on measured UTC ticks. Shift only the session boundaries.
        earlier_h = 5 - true_shift_h(d) if mode == "recovered" else 0
        advance = earlier_h * 3600 * NS
        s_ns -= advance
        e_ns -= advance
        dl -= advance
        lsr, _ = run_lsr(ts, bid, ask, dl, 7 - earlier_h, 18 - earlier_h)
        m = run_m(ts, bid, ask, s_ns, e_ns, dl, latching=mode.endswith("latch"))
        for name, trs in (("LSR", lsr), ("M", m)):
            for t in trs:
                w.writerow([mode, name, d, "LONG" if t["side"] == 1 else "SHORT", t["sig_ns"], t["entry_ns"],
                            t["exit_ns"], repr(t["entry_px"]), repr(t["exit_px"]), t["pips"], t["reason"],
                            round(t["mfe"], 2), round(t["mae"], 2), t.get("amb", "")])
        print(d, mode, "LSR", len(lsr), round(sum(t["pips"] for t in lsr), 1), "M", len(m),
              round(sum(t["pips"] for t in m), 1), flush=True)


if __name__ == "__main__":
    main()
