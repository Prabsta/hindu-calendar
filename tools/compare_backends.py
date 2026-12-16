#!/usr/bin/env python3
"""Compare the JPL (Skyfield/DE421) backend with Swiss Ephemeris and the IMD
Rashtriya Panchang Nirayana longitude tables.  Run from the repo root:
    python3 -W ignore tools/compare_backends.py [--days 31]
"""
import argparse, csv, os, time, warnings
from datetime import date, timedelta
warnings.filterwarnings("ignore")
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import PLACE, compute, get_backend
from engine.core import dt_to_jd
import swisseph3 as swe
from datetime import datetime
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser(); ap.add_argument("--days", type=int, default=31); a = ap.parse_args()
jpl, sw = get_backend("jpl"), get_backend("swiss")
wrap = lambda x: (x + 180) % 360 - 180
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 1. IMD Nirayana Sun/Moon longitudes, 0h TT, Dec 2026 (31 days)
rows = [r for r in csv.reader(l for l in open(os.path.join(root, "prototype/data/imd_nirayana_2026-12.csv")) if not l.startswith("#"))][1:]
dms = lambda d, m, s: float(d) + float(m) / 60 + float(s) / 3600
print("== 1. IMD Rashtriya Panchang Nirayana longitudes, Dec 2026, 0h TT (arcsec, backend minus IMD)")
for be in (jpl, sw):
    es, em = [], []
    for r in rows:
        y, mo, d = map(int, r[0].split("-"))
        jd_tt = swe.julday(y, mo, d, 0.0)
        s, m = be.sidereal_sun_moon(jd_tt - swe.deltat(jd_tt))
        es.append(wrap(s - dms(*r[1:4])) * 3600); em.append(wrap(m - dms(*r[4:7])) * 3600)
    print(f"  {be.name:6} Sun max|err| {max(map(abs, es)):.3f}\"  Moon max|err| {max(map(abs, em)):.3f}\"  (Moon 1\" = 1.8 s of clock time)")

# 2. Ayanamsa across the DE421 span
print("== 2. Lahiri ayanamsa, JPL backend formula minus Swiss Ephemeris (arcsec)")
for y in (1900, 1950, 2000, 2026, 2050):
    jd = swe.julday(y, 1, 1, 12.0)
    print(f"  {y}: {jpl.ayanamsa(jd):.6f} deg   diff {(jpl.ayanamsa(jd) - sw.ayanamsa(jd)) * 3600:+.3f}\"")

# 3. Daily panchang, Cumming GA, several dates
dates = [date(2026, 12, 16), date(2026, 6, 21), date(2027, 3, 14), date(2026, 9, 23),
         date(2026, 1, 1), date(2026, 11, 8), date(2026, 12, 31)] if a.days <= 31 else []
print("== 3. Cumming GA (34.20694, -84.13917, 371 m): JPL minus Swiss, seconds")
worst = 0.0
for d in dates:
    t0 = time.time(); rj = compute(d, PLACE, jpl); tj = time.time() - t0
    rs = compute(d, PLACE, sw)
    sr = (rj["sunrise_jd"] - rs["sunrise_jd"]) * 86400; ss = (rj["sunset_jd"] - rs["sunset_jd"]) * 86400
    line = [f"{d} sunrise {sr:+.1f} sunset {ss:+.1f}"]
    same = True
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        if [e["name"] for e in rj[limb]] != [e["name"] for e in rs[limb]]:
            same = False
        diffs = [(x["end_jd"] - y["end_jd"]) * 86400 for x, y in zip(rj[limb], rs[limb])]
        mx = max(map(abs, diffs)); worst = max(worst, mx); line.append(f"{limb[:3]} {mx:.2f}")
    print("  " + "  ".join(line) + f"  names identical: {same}  [{tj:.1f}s JPL]")
print(f"  worst limb-end difference over these dates: {worst:.2f} s")

# 4. A whole month of limb ends
print("== 4. Every day of Dec 2026, Cumming GA: limb names and end times, JPL vs Swiss")
worst, bad = 0.0, 0
for i in range(31):
    d = date(2026, 12, 1) + timedelta(days=i)
    rj, rs = compute(d, PLACE, jpl), compute(d, PLACE, sw)
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        if [e["name"] for e in rj[limb]] != [e["name"] for e in rs[limb]]:
            bad += 1
        worst = max([worst] + [abs(x["end_jd"] - y["end_jd"]) * 86400 for x, y in zip(rj[limb], rs[limb])])
print(f"  31 days: name mismatches {bad}, worst end-time difference {worst:.2f} s")
