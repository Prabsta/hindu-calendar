"""python -m engine [YYYY-MM-DD] [--backend jpl|swiss] [--hindu-rising] [--json]"""
import argparse
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from . import PLACE, compute, get_backend

ap = argparse.ArgumentParser()
ap.add_argument("date", nargs="?")
ap.add_argument("--backend", default="jpl", choices=["jpl", "swiss"])
ap.add_argument("--hindu-rising", action="store_true")
ap.add_argument("--json", action="store_true")
a = ap.parse_args()
date = (datetime.strptime(a.date, "%Y-%m-%d").date() if a.date
        else datetime.now(ZoneInfo(PLACE["tz"])).date())
r = compute(date, PLACE, get_backend(a.backend), a.hindu_rising)
if a.json:
    print(json.dumps(r, indent=2, ensure_ascii=False))
else:
    print(f"[{r['backend']}] {r['place']['name']} {r['date']}  ayanamsha {r['ayanamsha_deg']:.5f}")
    print(f"Sunrise {r['sunrise']}  Sunset {r['sunset']}  Vara {r['vara']}  {r['paksha']}")
    for limb in ("tithi", "nakshatra", "yoga", "karana"):
        print(limb.capitalize() + ":")
        for e in r[limb]:
            print(f"  {e['name']:<18} until {e['end']}  Vedic {e['ends_vedic'] or 'after next sunrise'}")
