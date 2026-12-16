#!/usr/bin/env python3
"""Cross-check panchang.py (Swiss Ephemeris 3) against independent engines.

    pip install pyswisseph3 skyfield de421 ephem
    python3 validate.py [YYYY-MM-DD ...]

  * Skyfield + JPL DE421 (NASA/JPL numerical ephemeris, valid 1900-2053)
  * PyEphem (XEphem, VSOP87/ELP-style analytic series, different code lineage)
Both are fed the same Lahiri ayanamsha value, so this tests the Sun/Moon
positions, the root finding, and sunrise/sunset, not the ayanamsha choice.
"""
import sys
from datetime import date

import ephem
from skyfield import almanac
from skyfield.api import Topos, load

import panchang as pc
import swisseph3 as swe

ts = load.timescale()

# The de421 PyPI package holds JPL DE421 in jplephem's legacy .npy format (the
# naif.jpl.nasa.gov .bsp download is blocked from the cloud container), so wrap
# it as Skyfield vector functions and let Skyfield do light time, aberration,
# precession and nutation.
import de421
import numpy as np
from jplephem import Ephemeris
from skyfield.vectorlib import VectorFunction

_E = Ephemeris(de421)
_AU = _E.AU
_EMRAT = _E.EMRAT


def _pv(name, tdb):
    p, v = _E.position_and_velocity(name, tdb)
    return p / _AU, v / _AU


class _Body(VectorFunction):
    center = 0

    def __init__(self, target, fn):
        self.target, self.fn = target, fn

    def _at(self, t):
        p, v = self.fn(t.tdb)
        return p, v, None, None


def _earth(tdb):
    pe, ve = _pv("earthmoon", tdb)
    pm, vm = _pv("moon", tdb)
    return pe - pm / (1 + _EMRAT), ve - vm / (1 + _EMRAT)


def _moon(tdb):
    pe, ve = _earth(tdb)
    pm, vm = _pv("moon", tdb)
    return pe + pm, ve + vm


EARTH = _Body(399, _earth)
SUN = _Body(10, lambda t: _pv("sun", t))
MOON = _Body(301, _moon)


_JUP = _Body(599, lambda t: _pv("jupiter", t))
_SAT = _Body(699, lambda t: _pv("saturn", t))
EPH = {"earth": EARTH, "sun": SUN, "moon": MOON, 399: EARTH, 10: SUN, 301: MOON,
       599: _JUP, 699: _SAT}
for _b in (EARTH, SUN, MOON, _JUP, _SAT):
    _b.ephemeris = EPH


def sf_lons(jd_ut, ayan):
    t = ts.ut1_jd(jd_ut)
    e = EARTH.at(t)
    s = e.observe(SUN).apparent().ecliptic_latlon(epoch="date")[1].degrees
    m = e.observe(MOON).apparent().ecliptic_latlon(epoch="date")[1].degrees
    return (s - ayan) % 360, (m - ayan) % 360


def bisect_end(angle_fn, width, jd, idx):
    n = int(360 / width)
    target = ((idx + 1) % n) * width
    f = lambda t: (angle_fn(t) - target + 180) % 360 - 180
    lo, hi = jd, jd + 0.05
    while f(hi) < 0:
        lo, hi = hi, hi + 0.05
    for _ in range(45):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def pe_lons(jd_ut, ayan):
    d = ephem.Date(jd_ut - 2415020.0 + 0.5 - 0.5)  # JD -> ephem date (days since 1899-12-31 12:00)
    d = ephem.Date(jd_ut - 2415020.0)
    s, m = ephem.Sun(), ephem.Moon()
    s.compute(d, epoch=d)
    m.compute(d, epoch=d)
    sl = float(ephem.Ecliptic(s, epoch=d).lon) * 180 / 3.141592653589793
    ml = float(ephem.Ecliptic(m, epoch=d).lon) * 180 / 3.141592653589793
    return (sl - ayan) % 360, (ml - ayan) % 360


ANGLES = {
    "tithi": (lambda s, m: (m - s) % 360, 12.0),
    "karana": (lambda s, m: (m - s) % 360, 6.0),
    "nakshatra": (lambda s, m: m % 360, pc.NAK),
    "yoga": (lambda s, m: (s + m) % 360, pc.NAK),
}


def main(dates):
    pc.init()
    p = pc.PLACE
    print(f"{'date':10} {'item':22} {'swe3 (EST/EDT)':>20} {'DE421 diff s':>13} {'ephem diff s':>13}")
    worst = {"de421": 0.0, "ephem": 0.0}
    for ds in dates:
        d = date.fromisoformat(ds)
        r = pc.compute(d)
        tz = pc.ZoneInfo(p["tz"])
        jd0 = pc.local_midnight_jd(d, tz)
        rise = pc.sun_event(jd0, "rise", p, False)
        # Effective ayanamsha as Swiss Ephemeris applies it to the Sun
        # (tropical minus sidereal), so nutation conventions match.
        ayan = (swe.calc_ut(rise, swe.SE_SUN, swe.SEFLG_SWIEPH)[0][0]
                - swe.calc_ut(rise, swe.SE_SUN, pc.FLAGS)[0][0]) % 360
        for limb in ("tithi", "nakshatra", "yoga", "karana"):
            ang, w = ANGLES[limb]
            fns = {
                "de421": lambda t: ang(*sf_lons(t, ayan)),
                "ephem": lambda t: ang(*pe_lons(t, ayan)),
            }
            idx = int(pc.LIMBS[limb][0](rise) // pc.LIMBS[limb][1])
            t_swe = pc.find_end(limb, rise, idx)
            diffs = {}
            for k, fn in fns.items():
                t = bisect_end(fn, w, rise, idx)
                diffs[k] = (t - t_swe) * 86400
                worst[k] = max(worst[k], abs(diffs[k]))
            when = pc.jd_to_local(t_swe, tz).strftime("%m-%d %H:%M:%S")
            print(f"{ds} {limb + ' end':22} {when:>20} {diffs['de421']:13.1f} {diffs['ephem']:13.1f}")
        # sunrise / sunset: swe default (upper limb, refraction) vs Skyfield, PyEphem
        topos = Topos(latitude_degrees=p["lat"], longitude_degrees=p["lon"], elevation_m=p["elev"])
        t0, t1 = ts.ut1_jd(jd0), ts.ut1_jd(jd0 + 1.0)
        f = almanac.sunrise_sunset(EPH, topos)
        times, ev = almanac.find_discrete(t0, t1, f)
        sf = {("rise" if e else "set"): t.ut1 for t, e in zip(times, ev)}
        obs = ephem.Observer()
        obs.lat, obs.lon, obs.elevation = str(p["lat"]), str(p["lon"]), p["elev"]
        obs.pressure = 0  # same convention as Skyfield's fixed -0.8333 deg horizon
        obs.horizon = "-0.8333"
        obs.date = ephem.Date(jd0 - 2415020.0)
        pe = {"rise": obs.next_rising(ephem.Sun(), use_center=False).real + 2415020.0,
              "set": obs.next_setting(ephem.Sun(), use_center=False).real + 2415020.0}
        sw = {"rise": rise, "set": pc.sun_event(rise, "set", p, False)}
        for k in ("rise", "set"):
            when = pc.jd_to_local(sw[k], tz).strftime("%m-%d %H:%M:%S")
            print(f"{ds} {'sun' + k:22} {when:>20} {(sf[k] - sw[k]) * 86400:13.1f} {(pe[k] - sw[k]) * 86400:13.1f}")
    print(f"\nworst |difference| on limb end times: DE421 {worst['de421']:.1f} s, ephem {worst['ephem']:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:] or ["2026-12-16", "2026-06-21", "2027-03-14"])
