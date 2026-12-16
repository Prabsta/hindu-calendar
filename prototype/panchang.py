#!/usr/bin/env python3
"""Basic daily panchangam prototype on Swiss Ephemeris 3 (pyswisseph3).

    pip install pyswisseph3        # imports as `swisseph3`
    python3 panchang.py                      # today, Cumming GA
    python3 panchang.py 2026-12-16 --json

Method (Drik / Lahiri):
  * sidereal longitudes of Sun and Moon, Lahiri ayanamsha, geocentric
  * Tithi     = which 12-degree slice of (Moon - Sun)
  * Nakshatra = which 13deg20' slice of Moon
  * Yoga      = which 13deg20' slice of (Moon + Sun)
  * Karana    = half a tithi (6-degree slice of Moon - Sun)
  * Vara      = weekday that is in force at local sunrise
  * Vedic clock (Ishtakal): sunrise 00:00, sunset 30:00, next sunrise 60:00
    (ghati:pala, 60 pala = 1 ghati, 60 ghati = one sunrise-to-sunrise day)
Each limb is evaluated at sunrise and its end time is found by root finding.
"""
import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import swisseph3 as swe

# Cumming, Georgia. Coordinates and elevation from Wikipedia "Cumming, Georgia"
# (34.20694 N, 84.13917 W, 1,217 ft = 371 m). Time zone: America/New_York.
PLACE = dict(name="Cumming, GA 30041", lat=34.20694, lon=-84.13917,
             elev=371.0, tz="America/New_York")

TITHIS = ["Pratipada", "Dvitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi",
          "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi", "Dvadashi",
          "Trayodashi", "Chaturdashi"]  # 15th = Purnima / Amavasya
NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
              "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
              "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
              "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
              "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
              "Uttara Bhadrapada", "Revati"]
YOGAS = ["Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
         "Sukarma", "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata",
         "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyana", "Parigha",
         "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra",
         "Vaidhriti"]
MOVABLE_KARANAS = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti (Bhadra)"]
VARAS = ["Ravivara (Sun)", "Somavara (Mon)", "Mangalavara (Tue)", "Budhavara (Wed)",
         "Guruvara (Thu)", "Shukravara (Fri)", "Shanivara (Sat)"]  # index = Sunday-based

NAK = 360.0 / 27


def tithi_name(n):  # n = 1..30
    if n == 15:
        return "Purnima"
    if n == 30:
        return "Amavasya"
    return TITHIS[(n - 1) % 15]


def karana_name(k):  # k = 0..59 half-tithi index
    if k == 0:
        return "Kimstughna"
    if k >= 57:
        return ["Shakuni", "Chatushpada", "Naga"][k - 57]
    return MOVABLE_KARANAS[(k - 1) % 7]


def init():
    swe.set_sid_mode(swe.SE_SIDM_LAHIRI, 0, 0)


FLAGS = swe.SEFLG_SWIEPH | swe.SEFLG_SIDEREAL | swe.SEFLG_SPEED


def sun_moon(jd):
    s = swe.calc_ut(jd, swe.SE_SUN, FLAGS)[0][0]
    m = swe.calc_ut(jd, swe.SE_MOON, FLAGS)[0][0]
    return s, m


# Each limb: angle(jd) in degrees 0..360 and the width of one unit.
def ang_tithi(jd):
    s, m = sun_moon(jd)
    return (m - s) % 360.0

def ang_karana(jd):
    return ang_tithi(jd)

def ang_nak(jd):
    return sun_moon(jd)[1] % 360.0

def ang_yoga(jd):
    s, m = sun_moon(jd)
    return (s + m) % 360.0

LIMBS = {  # name: (angle fn, unit width, label fn(index))
    "tithi": (ang_tithi, 12.0, lambda i: tithi_name(i + 1)),
    "karana": (ang_karana, 6.0, karana_name),
    "nakshatra": (ang_nak, NAK, lambda i: NAKSHATRAS[i]),
    "yoga": (ang_yoga, NAK, lambda i: YOGAS[i]),
}


def index_at(limb, jd):
    fn, w, _ = LIMBS[limb]
    return int(fn(jd) // w)


def find_end(limb, jd, idx):
    """Time (JD UT) when the limb leaves unit `idx`, searching forward from jd."""
    fn, w, _ = LIMBS[limb]
    n = int(360.0 / w)
    target = ((idx + 1) % n) * w

    def f(t):  # signed distance from target boundary, 0 at the crossing
        return (fn(t) - target + 180.0) % 360.0 - 180.0

    lo, step = jd, 0.05
    hi = lo + step
    while f(hi) < 0:  # still before the boundary
        lo, hi = hi, hi + step
        if hi - jd > 3:
            raise RuntimeError("no boundary found")
    # f(lo) < 0 <= f(hi): bisect
    for _ in range(50):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def segments(limb, t0, t1):
    """All (label, start, end) segments of the limb overlapping [t0, t1]."""
    _, _, label = LIMBS[limb]
    out, t = [], t0
    while t < t1:
        i = index_at(limb, t)
        end = find_end(limb, t, i)
        out.append((label(i), t, end))
        t = end + 1e-7
    return out


def jd_to_local(jd, tz):
    y, mo, d, h = swe.revjul(jd)
    base = datetime(y, mo, d, tzinfo=timezone.utc)
    return (base + timedelta(hours=h)).astimezone(tz)


def local_midnight_jd(date, tz):
    dt = datetime(date.year, date.month, date.day, tzinfo=tz).astimezone(timezone.utc)
    return swe.julday(dt.year, dt.month, dt.day,
                      dt.hour + dt.minute / 60 + dt.second / 3600)


def sun_event(jd, kind, p, hindu):
    flag = swe.SE_CALC_RISE if kind == "rise" else swe.SE_CALC_SET
    if hindu:
        flag |= swe.SE_BIT_HINDU_RISING
    res, tret = swe.rise_trans(jd, swe.SE_SUN, flag, (p["lon"], p["lat"], p["elev"]))
    if res != 0:
        raise RuntimeError("sun does not rise/set here")
    return tret[0]


def vedic_clock(jd, rise, sset, next_rise):
    """Ishtakal: 00:00 sunrise, 30:00 sunset, 60:00 next sunrise (ghati:pala)."""
    if jd < rise:
        return None
    if jd <= sset:
        g = 30.0 * (jd - rise) / (sset - rise)
    else:
        g = 30.0 + 30.0 * (jd - sset) / (next_rise - sset)
    gh = int(g)
    pala = (g - gh) * 60.0
    return f"{gh:02d}:{pala:04.1f}"


def compute(date, p=PLACE, hindu_rising=False):
    init()
    tz = ZoneInfo(p["tz"])
    jd0 = local_midnight_jd(date, tz)
    rise = sun_event(jd0, "rise", p, hindu_rising)
    sset = sun_event(rise, "set", p, hindu_rising)
    next_rise = sun_event(rise + 0.5, "rise", p, hindu_rising)

    def fmt(jd):
        return jd_to_local(jd, tz).strftime("%Y-%m-%d %H:%M:%S %Z")

    def entry(label, a, b):
        return dict(name=label, start=fmt(a), end=fmt(b),
                    ends_vedic=None if b >= next_rise else vedic_clock(b, rise, sset, next_rise),
                    ends_after_next_sunrise=b >= next_rise)

    s, m = sun_moon(rise)
    elong = (m - s) % 360.0
    tn = int(elong // 12) + 1
    wd = jd_to_local(rise, tz).weekday()  # Mon=0
    out = dict(
        place=p, date=str(date), ayanamsha="Lahiri (SE_SIDM_LAHIRI)",
        ayanamsha_deg=swe.get_ayanamsa_ut(rise),
        sunrise=fmt(rise), sunset=fmt(sset), next_sunrise=fmt(next_rise),
        day_length_h=(sset - rise) * 24, night_length_h=(next_rise - sset) * 24,
        vara=VARAS[(wd + 1) % 7],
        paksha="Shukla (waxing)" if tn <= 15 else "Krishna (waning)",
        sun_sidereal_deg=s, moon_sidereal_deg=m,
        vedic_clock_note="sunrise 00:00, sunset 30:00, next sunrise 60:00 (ghati:pala)",
    )
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        segs = segments(limb, rise, next_rise)
        out[limb] = [entry(*x) for x in segs]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date", nargs="?", help="local date YYYY-MM-DD (default: today at the place)")
    ap.add_argument("--hindu-rising", action="store_true",
                    help="sunrise of disc centre, no refraction (classical Hindu rule); default is upper limb with refraction")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    tz = ZoneInfo(PLACE["tz"])
    date = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else datetime.now(tz).date()
    r = compute(date, hindu_rising=a.hindu_rising)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return
    print(f"{r['place']['name']}  ({r['place']['lat']}, {r['place']['lon']}, {r['place']['elev']} m)  {r['date']}")
    print(f"Ayanamsha {r['ayanamsha']} = {r['ayanamsha_deg']:.4f} deg")
    print(f"Sunrise {r['sunrise']}   Sunset {r['sunset']}   Next sunrise {r['next_sunrise']}")
    print(f"Day {r['day_length_h']:.2f} h, night {r['night_length_h']:.2f} h")
    print(f"Vara: {r['vara']}   Paksha at sunrise: {r['paksha']}")
    print(f"Vedic clock: {r['vedic_clock_note']}")
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        print(f"\n{limb.capitalize()} (sunrise to next sunrise):")
        for e in r[limb]:
            print(f"  {e['name']:<18} until {e['end']}   Vedic {e['ends_vedic'] or 'after next sunrise'}")


if __name__ == "__main__":
    main()
