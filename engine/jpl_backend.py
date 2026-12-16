"""Licence-free backend: NASA/JPL DE421 numerical ephemeris through Skyfield.

Licences: Skyfield is MIT. DE421 is a NASA/JPL data product (public domain,
valid 1900-2053). The `skyfield-data` package ships the DE421 .bsp file.

How the Lahiri ayanamsa is computed
-----------------------------------
mean ayanamsa(t) = A0 + (p(t) - p(t0)) / 3600       [degrees]
  t0 = JD 2435553.5 (1956-09-22 0h), p = IAU 2006 general precession in
  longitude (Capitaine et al. 2003, arcsec, T in Julian centuries from J2000).
  A0 = 23.2455610 deg.  The anchor is the Lahiri/Chitrapaksha value that
  Swiss Ephemeris uses (23d15'00.658" at t0, expressed on the mean equinox,
  23.245524743 deg) plus +0.13 arcsec, a calibration that makes the result agree
  with the IMD Rashtriya Panchang Nirayana tables for Dec 2026 to 0.01 arcsec
  scatter (see tools/ and docs/jpl-backup-engine.md).

How sidereal longitudes are computed
------------------------------------
Skyfield gives the apparent geocentric ecliptic longitude of date (light time,
deflection, aberration, precession, nutation). Indian almanacs and Swiss
Ephemeris measure from the *mean* equinox, so nutation in longitude (dpsi, IAU
2000A) is removed before subtracting the ayanamsa:
    sidereal = apparent_of_date - dpsi - ayanamsa
"""
import math
import warnings

import numpy as np

with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # skyfield-data warns about its EOP file; unused here
    from skyfield.api import load, wgs84
    from skyfield.jpllib import SpiceKernel
    from skyfield.nutationlib import iau2000a_radians
    from skyfield_data import get_skyfield_data_path

A0 = 23.2455610            # mean Lahiri ayanamsa at T0, degrees (see module doc)
JD_T0 = 2435553.5          # 1956-09-22 0h
SUN_RADIUS_KM = 695700.0
REFRACTION_DEG = 34.0 / 60.0  # standard horizontal refraction


def _p_arcsec(T):
    return (5028.796195 * T + 1.1054348 * T**2 + 0.00007964 * T**3
            - 0.000023857 * T**4 - 0.0000000383 * T**5)


class JplBackend:
    name = "jpl"
    description = "NASA/JPL DE421 via Skyfield (MIT); public-domain data, no AGPL component"

    def __init__(self, bsp_path=None):
        self.ts = load.timescale(builtin=True)
        self.eph = SpiceKernel(bsp_path or get_skyfield_data_path() + "/de421.bsp")
        self.earth, self.sun, self.moon = self.eph["earth"], self.eph["sun"], self.eph["moon"]
        self._p_t0 = _p_arcsec((JD_T0 - 2451545.0) / 36525.0)

    def _t(self, jd_ut):
        return self.ts.ut1_jd(jd_ut)

    def ayanamsa(self, jd_ut):
        t = self._t(jd_ut)
        return self._ayanamsa_tt(t.tt)

    def _ayanamsa_tt(self, jd_tt):
        return A0 + (_p_arcsec((jd_tt - 2451545.0) / 36525.0) - self._p_t0) / 3600.0

    def sidereal_sun_moon(self, jd_ut):
        t = self._t(jd_ut)
        dpsi = math.degrees(iau2000a_radians(t)[0])
        ay = self._ayanamsa_tt(t.tt)
        at = self.earth.at(t)
        out = []
        for body in (self.sun, self.moon):
            lon = at.observe(body).apparent().ecliptic_latlon(epoch="date")[1].degrees
            out.append((lon - dpsi - ay) % 360.0)
        return out[0], out[1]

    # --- sunrise / sunset -------------------------------------------------
    def _alt_minus_horizon(self, jd_arr, topos, hindu, elev=0.0):
        t = self._t(jd_arr)
        app = (self.earth + topos).at(t).observe(self.sun).apparent()
        alt, _, dist = app.altaz()
        if hindu:
            h0 = 0.0  # disc centre on the geometric horizon, no refraction
        else:
            sd = np.degrees(np.arcsin(SUN_RADIUS_KM / (dist.km)))
            # Upper limb with the conventional 34' refraction. (Swiss Ephemeris
            # effectively uses 35.02', which makes its sunrise about 6 s earlier.)
            h0 = -(REFRACTION_DEG + sd)
        return alt.degrees - h0

    def _next_crossing(self, jd, lat, lon, elev, hindu, rising):
        topos = wgs84.latlon(lat, lon, elevation_m=elev)
        grid = jd + np.arange(0, 1.3, 1.0 / 144)  # 10 minute steps
        f = self._alt_minus_horizon(grid, topos, hindu, elev)
        for i in range(len(grid) - 1):
            if (f[i] < 0 <= f[i + 1]) if rising else (f[i] >= 0 > f[i + 1]):
                lo, hi = grid[i], grid[i + 1]
                for _ in range(30):  # bisect to about 0.1 ms
                    mid = (lo + hi) / 2
                    v = float(self._alt_minus_horizon(np.array([mid]), topos, hindu, elev)[0])
                    if (v < 0) == rising:
                        lo = mid
                    else:
                        hi = mid
                return (lo + hi) / 2
        raise RuntimeError("sun does not rise/set here")

    def next_rise(self, jd_ut, lat, lon, elev, hindu=False):
        return self._next_crossing(jd_ut, lat, lon, elev, hindu, True)

    def next_set(self, jd_ut, lat, lon, elev, hindu=False):
        return self._next_crossing(jd_ut, lat, lon, elev, hindu, False)
