#!/usr/bin/env python3
"""Compare Swiss Ephemeris Lahiri longitudes with the IMD Rashtriya Panchang
daily Nirayana longitude tables (Dec 2026 excerpt in data/).
The tables do not say which clock time the daily value is for, so the script
also searches for the time of day that fits best."""
import csv, os
import swisseph3 as swe
import panchang as pc

pc.init()
here = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.reader(l for l in open(os.path.join(here, "data/imd_nirayana_2026-12.csv")) if not l.startswith("#"))][1:]
dms = lambda d, m, s: float(d) + float(m) / 60 + float(s) / 3600
data = [(r[0], dms(*r[1:4]), dms(*r[4:7])) for r in rows]


def wrap(x):
    return (x + 180) % 360 - 180


def errs(hour_ut):
    out = []
    for ds, s_ref, m_ref in data:
        y, mo, d = map(int, ds.split("-"))
        jd = swe.julday(y, mo, d, hour_ut)
        s, m = pc.sun_moon(jd)
        out.append((wrap(s - s_ref) * 3600, wrap(m - m_ref) * 3600))
    return out

best = None
for minute in range(-12 * 60, 12 * 60 + 1):
    h = 0 + minute / 60
    e = errs(h)
    rms = (sum(x * x for _, x in e) / len(e)) ** 0.5
    if best is None or rms < best[0]:
        best = (rms, minute)
print(f"Best-fit time of day for the Moon column: {best[1] / 60:+.2f} h from 0h UT (RMS {best[0]:.2f} arcsec)")
for label, h in (("0h UT", 0.0), ("0h IST (18:30 UT previous day)", -5.5), ("best fit", best[1] / 60)):
    e = errs(h)
    print(f"{label:34} Sun max|err| {max(abs(a) for a, _ in e):7.2f}\"  Moon max|err| {max(abs(b) for _, b in e):8.2f}\"")

# The best fit is about -1 minute from 0h UT, which is what 0h Terrestrial Time
# (TT) looks like in UT because TT - UT = delta T (about 69 s in 2026).
e = []
for ds, s_ref, m_ref in data:
    y, mo, d = map(int, ds.split("-"))
    jd_tt = swe.julday(y, mo, d, 0.0)
    jd = jd_tt - swe.deltat(jd_tt)
    s, m = pc.sun_moon(jd)
    e.append((wrap(s - s_ref) * 3600, wrap(m - m_ref) * 3600))
print(f"{'0h TT (UT = TT - deltaT)':34} Sun max|err| {max(abs(a) for a, _ in e):7.2f}\"  Moon max|err| {max(abs(b) for _, b in e):8.2f}\"")
print(f"  mean error: Sun {sum(a for a, _ in e)/len(e):+.2f}\"  Moon {sum(b for _, b in e)/len(e):+.2f}\"  (1 arcsec of Moon = {1/0.5444:.1f} s of clock time)")

# Tithi / nakshatra / yoga implied by the IMD longitudes vs ours, at 0h TT each day.
mism = 0
for (ds, s_ref, m_ref), _ in zip(data, e):
    y, mo, d = map(int, ds.split("-"))
    jd_tt = swe.julday(y, mo, d, 0.0)
    s, m = pc.sun_moon(jd_tt - swe.deltat(jd_tt))
    f = lambda s_, m_: (int(((m_ - s_) % 360) // 12) + 1, int(m_ // pc.NAK), int(((s_ + m_) % 360) // pc.NAK))
    if f(s, m) != f(s_ref, m_ref):
        mism += 1
        print("MISMATCH", ds, f(s, m), f(s_ref, m_ref))
print(f"tithi/nakshatra/yoga index mismatches over {len(data)} days: {mism}")
