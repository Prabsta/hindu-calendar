# Spike: can Swiss Ephemeris 3 power the panchangam?

Date of spike: 2026-12-16. Code: `prototype/panchang.py` (compute) and `prototype/validate.py` (cross-check).

## Verdict

**Go, with one decision to make first: the licence.** Swiss Ephemeris 3 through `pyswisseph3` computes a full daily panchang for Cumming, GA in about 6 ms, and its Moon and Sun positions agree with NASA/JPL DE421 to under half a second of clock time on every tithi, nakshatra, yoga and karana boundary tested. Every item also matched Drik Panchang's page for Cumming, GA to the minute, with one exception (tithi/karana end, about 1 minute earlier on Drik, see below).

## Licence (read from the repo files)

`LICENSE` in pyswisseph3 and in the `libswe` submodule say Swiss Ephemeris is dual licensed. A developer must choose either (a) the GNU Affero General Public License or (b) the Swiss Ephemeris Professional License, and the choice must be made before distributing software containing it to others and before any public service using it goes live. Under AGPL the whole software project must be placed under the AGPL or a compatible licence. Under the Professional licence you purchase the Professional Edition from Astrodienst and sign their contract (terms at astro.com/swisseph, which I did not read). The `LICENSE` text also forbids using the authors' names to promote your product. Nothing here is legal advice.

What this means for the plan (my reading, to confirm with the licence texts or a lawyer):
- Hosted service / MCP server running Swiss Ephemeris: "before any public service ... is activated" applies, so the choice is needed before launch, even if the iOS app itself contains no ephemeris code.
- Embedding the C library in the iOS app and shipping it through the App Store is distribution, so the same choice applies; the AGPL option requires the whole app project to be AGPL-compatible.

## What was computed (Cumming, GA 30041, Wed 2026-12-16)

Inputs: 34.20694 N, 84.13917 W, 371 m, America/New_York. Source: Wikipedia "Cumming, Georgia"; GeoNames agrees (N 34°12′26″, W 84°08′25″, elevation 371 m, same time zone). Ayanamsha: Lahiri, 24.2337°. (A ZIP code needs a geocoder; the prototype uses the city centre.)

| Item | Swiss Ephemeris 3 | Drik Panchang (Cumming, GA) |
|---|---|---|
| Sunrise / Sunset | 07:35:40 / 17:28:49 | 07:36 AM / 05:29 PM |
| Vara | Wednesday (Budhavara) | Budhawara |
| Tithi | Saptami until 12:16:21 PM, then Ashtami | Saptami upto 12:15 PM |
| Nakshatra | Purva Bhadrapada until 05:00:55 AM Dec 17, then Uttara Bhadrapada | upto 05:00 AM, Dec 17 |
| Yoga | Siddhi until 02:51:49 AM Dec 17, then Vyatipata | upto 02:52 AM, Dec 17 |
| Karana | Vanija until 12:16:21 PM, Vishti (Bhadra) until 12:42:39 AM Dec 17, then Bava | Vanija 12:15 PM, Vishti 12:42 AM Dec 17, then Bava |
| Vedic clock of tithi end | 14:11.8 (ghati:pala) | not compared |

Drik times read in the Claude desktop browser from the Drik day page for Cumming (GeoNames id 4190396). The cloud container cannot reach Drik directly.

## How accuracy was checked

1. **JPL DE421** (NASA/JPL numerical ephemeris, valid 1900 to 2053), through Skyfield (light time, aberration, precession, nutation), on 3 dates (16 Dec 2026, 21 Jun 2026, 14 Mar 2027). The same Lahiri offset was fed to both so this tests positions and boundary finding. Result: worst difference on any limb end time was 0.4 s.
2. **PyEphem** (independent, lower precision series): within 40 s on limb ends.
3. **Sunrise/sunset**: within 4 to 7 s of Skyfield using the same -0.8333° horizon. PyEphem differs by about 80 s probably because it also applies a horizon dip for the 371 m elevation (not confirmed). Whether to apply elevation is a product decision (Drik shows 07:36, which matches either way after rounding).
4. **Rashtriya Panchang (IMD Positional Astronomy Centre, Kolkata)**, the official Indian government almanac, Lahiri ayanamsha. Its portal currently lists English editions 2022-23 to 2026-27 (so the 2026-27 edition exists) and a daily Nirayana longitude table for Sun and Moon with data from 20/12/2025 to 31/12/2026 (`packolkata.imd.gov.in/download/nirlon/nlongitude.htm`). I read the Sun and Moon tables for December 2026 (31 days; excerpt in `prototype/data/imd_nirayana_2026-12.csv`) and ran `prototype/compare_imd.py`. The tables do not state their time of day; the best fit is 0h Terrestrial Time (about 1 minute before 0h UT, since delta T is about 69 s). Result at 0h TT: Sun longitude within 0.02 arcseconds on every day, Moon within 0.28 arcseconds (about half a second of clock time). Tithi, nakshatra and yoga computed from the IMD longitudes match ours on all 31 days (0 mismatches). At 0h UT the Moon error is up to 44 arcseconds, and at 0h IST it is far off, which is how I identified the time convention.
5. **Drik Panchang** page for the same city and day, table above.

Limits of the IMD check: it validates positions and the Lahiri ayanamsha value, which is what tithi, nakshatra and yoga are derived from. I did **not** compare the printed tithi/nakshatra/yoga end times in the Rashtriya Panchang book itself, because those are in a downloadable zip (`EnglishRP2627.zip`) that I did not download without your say-so. The IMD sunrise/sunset tables are also not compared.

Not yet tested: the Rashtriya Panchang printed end-time tables, other ayanamsha variants, dates far from 2026, Drik comparison on more than one day, the month-level data (masa, adhika masa, festivals), and a Drik comparison of Vedic clock output.

## Risks and edge cases

- **Licence**: see above. This is the main non-technical risk.
- **Tithi/karana end differs by about 1 minute from Drik** on the one day compared (12:16:21 vs 12:15). DE421 agrees with us to 0.2 s, so this is probably Drik's own conventions (their stated method was not checked). Matters only when a boundary falls within a minute of sunrise or a muhurat edge.
- **A limb changing near sunrise**: the limb "at sunrise" decides the day's name for vrats and festivals; if a tithi ends within a minute of sunrise, sources can disagree. The app needs an explicit rule (sunrise tithi, or the tithi prevailing at a specific kala such as aparahna for shraddha) and should show end times.
- **High latitudes**: no sunrise/sunset on some dates (Tromsø 69.65 N on 21 Jun and 21 Dec returns "no rise/set" in the prototype; Reykjavik on 21 Jun works). The app needs a fallback rule.
- **Ephemeris range**: data for 1200 to 2400 is compiled into the library per its docstring; other years need `.se3` files.
- **Sunrise definition**: default is upper limb with refraction (what almanacs and Drik-style pages show). The classical Hindu rule (disc centre, no refraction) is available with `--hindu-rising` and moves sunrise on 16 Dec from 07:35:40 to 07:40:21 (about 5 minutes later) and sunset 5 minutes earlier, so the choice matters.
- **Boundary at midnight / DST**: local-date to UT conversion uses Python `zoneinfo`; in the iOS client use the IANA zone for the place, not the device zone.
- **Not built**: lunar month names (masa), adhika/kshaya masa, festivals, muhurat, eclipses, planetary transits. Swiss Ephemeris supplies the positions; the rules are application logic.

## Pseudo-logic

```
panchang(date, lat, lon, elev, tz):
    set_sidereal_mode(LAHIRI)
    t0       = local midnight of date in tz, as Julian Day (UT)
    sunrise  = rise_trans(t0, SUN, RISE, (lon, lat, elev))
    sunset   = rise_trans(sunrise, SUN, SET, ...)
    next_sr  = rise_trans(sunrise + 0.5, SUN, RISE, ...)

    sun(t), moon(t) = sidereal longitudes via calc_ut(t, body, SIDEREAL)

    tithi(t)     = floor(((moon - sun) mod 360) / 12) + 1     # 1..30
    nakshatra(t) = floor(moon / 13.3333)                       # 0..26
    yoga(t)      = floor(((moon + sun) mod 360) / 13.3333)     # 0..26
    karana(t)    = floor(((moon - sun) mod 360) / 6)           # 0..59 -> name table
    vara         = weekday at sunrise

    for each limb:
        value_at_sunrise = limb(sunrise)
        end_time         = first t after sunrise where the angle reaches the next
                           boundary (bracket in 0.05 day steps, then bisect)
        repeat from end_time until next_sunrise (covers a second tithi, etc.)

    vedic_clock(t):  # Ishtakal
        if t <= sunset: ghati = 30 * (t - sunrise) / (sunset - sunrise)
        else:           ghati = 30 + 30 * (t - sunset) / (next_sr - sunset)
        return ghati : (fraction * 60) pala
```

## iOS app and Swiss Ephemeris: sequence (hosted service)

```mermaid
sequenceDiagram
    participant U as User
    participant App as iOS app
    participant API as Panchang service (REST / MCP)
    participant SE as pyswisseph3 (Swiss Ephemeris 3)
    U->>App: choose city (or use location)
    App->>App: resolve city to lat, lon, elevation, IANA tz
    App->>API: GET /panchang?date=2026-12-16&lat=34.207&lon=-84.139&elev=371&tz=America/New_York
    API->>SE: set_sid_mode(LAHIRI)
    API->>SE: rise_trans(sun rise / set / next rise)
    API->>SE: calc_ut(sun, moon) repeatedly, root-find limb boundaries
    SE-->>API: longitudes, rise/set Julian days
    API->>API: build names, end times, Vedic clock, JSON
    API-->>App: JSON (sunrise, sunset, vara, tithi[], nakshatra[], yoga[], karana[], vedic clock)
    App->>App: cache by (date, place), render, schedule local notifications
    App-->>U: show day panchang
```

The service can cache by (date, rounded lat/lon, tz) and the app can prefetch a month at a time. The same service can sit behind an MCP server tool such as `get_panchang(date, lat, lon, tz)` so other apps reuse it.

## Alternative: embed the C library in the app

Swiss Ephemeris is plain C (`libswe/`). It can be compiled into the app as a static library with a thin Swift wrapper that calls `swe_rise_trans` and `swe_calc_ut`, so the app works offline and has no server cost. Consequences:
- Shipping it inside the app is distribution, so the AGPL or Professional licence choice applies to the app itself; under AGPL the app source would have to be made available under the AGPL or a compatible licence.
- Algorithm updates ship with app releases. The ephemeris data for 1200 to 2400 is compiled in per the pyswisseph3 docs, which keeps the app size small.
- A hosted service keeps the code on your servers (the licence still applies to a public service) and lets you fix rules centrally.

Suggested path: build the service first (it also feeds the other apps and MCP), keep the algorithm in one place, and decide the licence before launch. Revisit offline embedding once the licence route is chosen.

## Reproduce

```
python3 -m venv .venv && .venv/bin/pip install pyswisseph3 skyfield de421 ephem
.venv/bin/python prototype/panchang.py 2026-12-16        # add --json for the service payload
.venv/bin/python prototype/validate.py                   # cross-check against DE421 and PyEphem
(cd prototype && ../.venv/bin/python compare_imd.py)     # compare with IMD Rashtriya Panchang Dec 2026
```
