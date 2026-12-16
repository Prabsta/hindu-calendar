"""Backend-independent panchangam calculation (Drik / Lahiri).

  Tithi     = 12 degree slice of (Moon - Sun)
  Nakshatra = 13d20' slice of Moon
  Yoga      = 13d20' slice of (Moon + Sun)
  Karana    = 6 degree slice of (Moon - Sun)
  Vara      = weekday in force at local sunrise
  Vedic clock (Ishtakal): sunrise 00:00, sunset 30:00, next sunrise 60:00 (ghati:pala)
Each limb is evaluated at sunrise and its end times are found by root finding.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# Cumming, Georgia (Wikipedia: 34.20694 N, 84.13917 W, 1,217 ft = 371 m).
PLACE = dict(name="Cumming, GA 30041", lat=34.20694, lon=-84.13917,
             elev=371.0, tz="America/New_York")

TITHIS = ["Pratipada", "Dvitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi",
          "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi", "Dvadashi",
          "Trayodashi", "Chaturdashi"]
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
         "Guruvara (Thu)", "Shukravara (Fri)", "Shanivara (Sat)"]  # Sunday-based
NAK = 360.0 / 27
_UNIX_JD = 2440587.5


def tithi_name(n):
    return "Purnima" if n == 15 else "Amavasya" if n == 30 else TITHIS[(n - 1) % 15]


def karana_name(k):
    if k == 0:
        return "Kimstughna"
    if k >= 57:
        return ["Shakuni", "Chatushpada", "Naga"][k - 57]
    return MOVABLE_KARANAS[(k - 1) % 7]


def dt_to_jd(dt):
    return dt.astimezone(timezone.utc).timestamp() / 86400.0 + _UNIX_JD


def jd_to_dt(jd, tz):
    return (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(days=jd - _UNIX_JD)).astimezone(tz)


class _Limbs:
    def __init__(self, be):
        self.be = be
        self.defs = {
            "tithi": (lambda s, m: (m - s) % 360.0, 12.0, lambda i: tithi_name(i + 1)),
            "karana": (lambda s, m: (m - s) % 360.0, 6.0, karana_name),
            "nakshatra": (lambda s, m: m % 360.0, NAK, lambda i: NAKSHATRAS[i]),
            "yoga": (lambda s, m: (s + m) % 360.0, NAK, lambda i: YOGAS[i]),
        }

    def angle(self, limb, jd):
        return self.defs[limb][0](*self.be.sidereal_sun_moon(jd))

    def index_at(self, limb, jd):
        return int(self.angle(limb, jd) // self.defs[limb][1])

    def find_end(self, limb, jd, idx):
        w = self.defs[limb][1]
        n = int(360.0 / w)
        target = ((idx + 1) % n) * w
        f = lambda t: (self.angle(limb, t) - target + 180.0) % 360.0 - 180.0
        lo, step = jd, 0.05
        hi = lo + step
        while f(hi) < 0:
            lo, hi = hi, hi + step
            if hi - jd > 3:
                raise RuntimeError("no boundary found")
        for _ in range(26):  # 0.05 d / 2^26 < 1 ms
            mid = (lo + hi) / 2
            if f(mid) < 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def segments(self, limb, t0, t1):
        label = self.defs[limb][2]
        out, t = [], t0
        while t < t1:
            i = self.index_at(limb, t)
            end = self.find_end(limb, t, i)
            out.append((label(i), t, end))
            t = end + 1e-7
        return out


def vedic_clock(jd, rise, sset, next_rise):
    if jd < rise:
        return None
    g = 30.0 * (jd - rise) / (sset - rise) if jd <= sset else 30.0 + 30.0 * (jd - sset) / (next_rise - sset)
    gh = int(g)
    return f"{gh:02d}:{(g - gh) * 60.0:04.1f}"


def compute(date, place, backend, hindu_rising=False):
    """Daily panchang for a local `date` (datetime.date) at `place`, using `backend`."""
    tz = ZoneInfo(place["tz"])
    jd0 = dt_to_jd(datetime(date.year, date.month, date.day, tzinfo=tz))
    args = (place["lat"], place["lon"], place["elev"], hindu_rising)
    rise = backend.next_rise(jd0, *args)
    sset = backend.next_set(rise, *args)
    next_rise = backend.next_rise(rise + 0.5, *args)
    fmt = lambda jd: jd_to_dt(jd, tz).strftime("%Y-%m-%d %H:%M:%S %Z")
    L = _Limbs(backend)

    def entry(label, a, b):
        return dict(name=label, start=fmt(a), end=fmt(b), start_jd=a, end_jd=b,
                    ends_vedic=None if b >= next_rise else vedic_clock(b, rise, sset, next_rise),
                    ends_after_next_sunrise=bool(b >= next_rise))

    s, m = backend.sidereal_sun_moon(rise)
    tn = int(((m - s) % 360.0) // 12) + 1
    out = dict(
        backend=backend.name, place=place, date=str(date),
        ayanamsha="Lahiri", ayanamsha_deg=backend.ayanamsa(rise),
        sunrise=fmt(rise), sunset=fmt(sset), next_sunrise=fmt(next_rise),
        sunrise_jd=rise, sunset_jd=sset, next_sunrise_jd=next_rise,
        day_length_h=(sset - rise) * 24, night_length_h=(next_rise - sset) * 24,
        vara=VARAS[(jd_to_dt(rise, tz).weekday() + 1) % 7],
        paksha="Shukla (waxing)" if tn <= 15 else "Krishna (waning)",
        sun_sidereal_deg=s, moon_sidereal_deg=m,
        vedic_clock_note="sunrise 00:00, sunset 30:00, next sunrise 60:00 (ghati:pala)",
    )
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        out[limb] = [entry(*x) for x in L.segments(limb, rise, next_rise)]
    return out
