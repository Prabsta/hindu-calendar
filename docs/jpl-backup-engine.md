# Backup panchangam engine from NASA/JPL data (no Swiss Ephemeris)

Date: 2026-12-16. Code: `engine/` (interface, both backends, shared calculation), `tools/compare_backends.py`, `tests/test_engine.py`.

## Verdict: GO as the licence-free backup

For Sun and Moon positions, ayanamsa, tithi, nakshatra, yoga and karana the JPL backend gives the same answers as Swiss Ephemeris: names identical on every day tested, end times within 0.3 s, sunrise within 6 s. It uses only MIT code (Skyfield) and NASA public-domain data (DE421), so there is no AGPL obligation and no licence to buy. Cost: about 1.4 s per daily panchang (Swiss: 0.05 s), so pre-compute and cache. Limits: DE421 covers 1900 to 2053 only (DE440/441 .bsp files extend that, same code); the Lahiri constant is calibrated, see below.

## Interface

`engine/ephemeris.py` defines `EphemerisBackend`: `ayanamsa`, `sidereal_sun_moon`, `next_rise`, `next_set` (all JD UT). `engine/core.py` holds all panchang logic and takes any backend; `get_backend("jpl" | "swiss")` picks one. Only `swiss_backend.py` imports Swiss Ephemeris, so a JPL-only deployment never loads AGPL code. CLI: `python3 -m engine 2026-12-16 --backend jpl`.

## How the JPL backend works

- Positions: Skyfield with DE421, apparent geocentric ecliptic longitude of date (light time, deflection, aberration, precession, nutation).
- Sidereal longitude = apparent longitude of date - nutation in longitude (IAU 2000A) - Lahiri ayanamsa. Nutation is removed because Indian almanacs and Swiss Ephemeris measure from the mean equinox; leaving it in gives a 9.8 arcsec error in Dec 2026 (found by comparing with the IMD tables).
- Lahiri ayanamsa: `A0 + (p(t) - p(t0))`, p = IAU 2006 general precession in longitude, t0 = JD 2435553.5 (22 Sep 1956). A0 = 23.2455610 deg is the Swiss/Lahiri anchor (23d15'00.658" less a 0.004658 deg nutation term = 23.2455247) plus a +0.13 arcsec calibration. The calibration was chosen so the result matches the IMD tables; I did not derive 23.2455610 from a published definition, so treat it as a fitted constant.
- Sunrise/sunset: Sun upper limb, refraction 34 arcmin, plus true semi-diameter; `hindu=True` uses the disc centre with no refraction. Swiss Ephemeris effectively uses 35.02 arcmin (I solved for it at the Swiss sunrise on 4 dates; it is constant), which is why its sunrise is 5 to 6 s earlier. Conventions differ; Drik shows minutes only.

## Results (Cumming GA 34.20694, -84.13917, 371 m, America/New_York)

Reproduce: `python3 -W ignore tools/compare_backends.py` (about 50 s).

| Check | Result |
|---|---|
| IMD Rashtriya Panchang Nirayana longitudes, 31 days of Dec 2026 (0h TT) | JPL: Sun max error 0.029", Moon 0.41". Swiss: 0.021", 0.28". (Moon 1" is about 1.8 s of clock time.) |
| Ayanamsa, JPL formula vs Swiss, 1900 to 2050 | identical to 0.001" |
| Seven dates (16 Dec, 21 Jun, 14 Mar, 23 Sep, 1 Jan, 8 Nov, 31 Dec): tithi, nakshatra, yoga, karana names | identical |
| Same dates, limb end times JPL minus Swiss | worst 0.27 s |
| Same dates, sunrise / sunset JPL minus Swiss | +4.9 to +5.7 s / -4.9 to -5.7 s |
| Every day of Dec 2026: names and end times | 0 mismatches, worst 0.22 s |

16 Dec 2026 JPL output: sunrise 07:35:46, sunset 17:28:43, Saptami until 12:16:21, Purva Bhadrapada until 05:00:55 (17 Dec), Siddhi until 02:51:50 (17 Dec), Vishti until 00:42:40 (17 Dec), Vedic clock of the tithi end 14:11.8. The Drik comparison from the spike (to the minute, tithi end 1 minute earlier on Drik) still applies, since Swiss and JPL agree to under a second.

Not done: the printed tithi/nakshatra/yoga end times in the Rashtriya Panchang book (the IMD host is blocked in this session's network, so I used the longitude tables already saved in `prototype/data`); Drik compared on one date only (from the spike); years outside 1900 to 2053; high-latitude sunrise.

## Libraries checked (LICENSE files and metadata read from the repos on 2026-12-16)

| Library | Licence found | Depends on Swiss Ephemeris? | Accuracy claim found |
|---|---|---|---|
| drik-panchanga (bdsatish) | AGPL-3.0-or-later (LICENSE) | Yes, `pyswisseph` in pyproject | none stated beyond Swiss |
| jyotisha (jyotisham) | MIT: `LICENSE.txt` is the MIT text and `setup.py` says `license='MIT'`. Not GPL as suggested earlier. | No. `ephemeris.py` says it replaced pyswisseph with astropy (BSD-3) plus jplephem | Moon longitude under 0.3" from its interpolation of astropy; rise/set uses disc centre, no refraction |
| PyJHora (naturalstupid, v5.0.6 wheel from PyPI; the GitHub repo was not reachable here so I read the wheel's metadata and LICENSE) | AGPL-3.0-or-later | Yes, `pyswisseph==2.10.3.2` pinned; `drik.py` imports swisseph | not checked |
| xalen-ephemeris (vedika-io) | Apache-2.0 (LICENSE, NOTICE, Cargo.toml, README). Not BUSL-1.1 as suggested earlier. A separate paid commercial licence exists for notice waiver, warranty, support | No (pure Rust; reads NASA DE440) | Sun about 0.21", planets up to 0.76", Moon RMS about 2.8" (max about 12") analytical, sub-arcsecond with a DE440 kernel; its own repo claims, not verified by me |
| Astronomy Engine (cosinekitty) | MIT | No | designed for +/-1 arcminute (README) |

Consequences: Astronomy Engine's 1 arcminute budget is about 2 minutes of clock time on tithi/nakshatra ends, too coarse for minute-level panchang, so it is not a suitable core. xalen's Moon without a DE440 kernel (RMS 2.8", max 12") is about 5 to 22 s of clock time, usable but behind DE421/Skyfield (0.4"); with DE440 loaded it would be equivalent. jyotisha is the only listed panchang rules library that is both permissive and Swiss-free, which makes it the best source of festival and masa rules for a licence-free stack (its data files and festival rules may carry their own terms, not checked).
