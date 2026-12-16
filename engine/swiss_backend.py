"""Swiss Ephemeris 3 backend (pyswisseph3, imports as swisseph3).

LICENCE: Swiss Ephemeris is AGPL-3.0 or the paid Swiss Ephemeris Professional
License. This module is the only file in the engine that touches it, so a
deployment that only uses the JPL backend never loads it.
"""
import swisseph3 as swe

FLAGS = swe.SEFLG_SWIEPH | swe.SEFLG_SIDEREAL | swe.SEFLG_SPEED


class SwissBackend:
    name = "swiss"
    description = "Swiss Ephemeris 3 (Moshier/SE data compiled in), AGPL-3.0 or commercial licence"

    def __init__(self):
        swe.set_sid_mode(swe.SE_SIDM_LAHIRI, 0, 0)

    def ayanamsa(self, jd_ut):
        return swe.get_ayanamsa_ut(jd_ut)

    def sidereal_sun_moon(self, jd_ut):
        return (swe.calc_ut(jd_ut, swe.SE_SUN, FLAGS)[0][0] % 360.0,
                swe.calc_ut(jd_ut, swe.SE_MOON, FLAGS)[0][0] % 360.0)

    def _event(self, jd, kind, lat, lon, elev, hindu):
        flag = swe.SE_CALC_RISE if kind == "rise" else swe.SE_CALC_SET
        if hindu:
            flag |= swe.SE_BIT_HINDU_RISING
        res, tret = swe.rise_trans(jd, swe.SE_SUN, flag, (lon, lat, elev))
        if res != 0:
            raise RuntimeError("sun does not rise/set here")
        return tret[0]

    def next_rise(self, jd_ut, lat, lon, elev, hindu=False):
        return self._event(jd_ut, "rise", lat, lon, elev, hindu)

    def next_set(self, jd_ut, lat, lon, elev, hindu=False):
        return self._event(jd_ut, "set", lat, lon, elev, hindu)
