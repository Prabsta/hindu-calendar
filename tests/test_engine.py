"""Run: python3 -W ignore -m pytest tests -q   (needs skyfield, skyfield-data, pyswisseph3)"""
import csv, os
from datetime import date

import pytest
import swisseph3 as swe

from engine import PLACE, compute, get_backend

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dms = lambda d, m, s: float(d) + float(m) / 60 + float(s) / 3600
wrap = lambda x: (x + 180) % 360 - 180


@pytest.fixture(scope="module")
def jpl():
    return get_backend("jpl")


@pytest.fixture(scope="module")
def swiss():
    return get_backend("swiss")


def test_backends_agree_on_limbs(jpl, swiss):
    d = date(2026, 12, 16)
    a, b = compute(d, PLACE, jpl), compute(d, PLACE, swiss)
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        assert [e["name"] for e in a[limb]] == [e["name"] for e in b[limb]]
        for x, y in zip(a[limb], b[limb]):
            assert abs(x["end_jd"] - y["end_jd"]) * 86400 < 1.0
    assert abs(a["sunrise_jd"] - b["sunrise_jd"]) * 86400 < 10  # refraction constant differs


def test_known_values(jpl):
    r = compute(date(2026, 12, 16), PLACE, jpl)
    assert r["tithi"][0]["name"] == "Saptami" and r["tithi"][0]["end"].startswith("2026-12-16 12:16")
    assert r["nakshatra"][0]["name"] == "Purva Bhadrapada"
    assert r["yoga"][0]["name"] == "Siddhi"


def test_ayanamsa_matches_swiss(jpl, swiss):
    for y in (1900, 1975, 2026, 2050):
        jd = swe.julday(y, 1, 1, 12.0)
        assert abs(jpl.ayanamsa(jd) - swiss.ayanamsa(jd)) * 3600 < 0.01


def test_imd_longitudes(jpl):
    rows = [r for r in csv.reader(l for l in open(os.path.join(ROOT, "prototype/data/imd_nirayana_2026-12.csv"))
                                  if not l.startswith("#"))][1:]
    for r in rows:
        y, mo, d = map(int, r[0].split("-"))
        jd_tt = swe.julday(y, mo, d, 0.0)
        s, m = jpl.sidereal_sun_moon(jd_tt - swe.deltat(jd_tt))
        assert abs(wrap(s - dms(*r[1:4]))) * 3600 < 0.1
        assert abs(wrap(m - dms(*r[4:7]))) * 3600 < 0.6
