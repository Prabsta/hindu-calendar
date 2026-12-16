# iPhone and iPad app architecture (Apple-first, either panchang engine)

Date: 2026-12-16. Status: **proposal for Prab to decide**, nothing here is final. It builds on what is on `main`: `docs/ios-monthly-panchang-capabilities.md` (what the app must show), `docs/panchangam-source-register.md` (who publishes panchangams), `docs/ephemeris-feasibility-spike.md` (Swiss Ephemeris works), `docs/jpl-backup-engine.md` and `engine/` (a licence-free JPL/Skyfield engine behind the same interface).

Tags: **[V]** = I read it on a primary page or in code during this task. **[T]** = I tested it here (the script is described, numbers are mine). **[S]** = secondary source (a forum thread or a vendor). **[U]** = from memory, not verified, check before relying on it.

## 1. Recommendation in one page

1. **Native SwiftUI app for iPhone and iPad** (one codebase, `NavigationSplitView` for the iPad month-and-day layout). Agreed with the pasted suggestion.
2. **Put the panchang brain behind one contract: a JSON "day record".** The same record can come from a hosted service now or from code inside the app later. The app only ever reads that record from a local store, so where it came from does not matter to the screens, widgets or notifications.
3. **Phase 1 is server-first with deep prefetch.** The hosted service (REST plus MCP) is needed anyway for your other apps and subscriptions, the engine already exists in Python, and festival rules are the part most likely to need fixes, which are easier to ship from a server than through App Review. The app downloads about 13 months for each saved city and works offline from that cache.
4. **Phase 3 adds an on-device core** so any city works offline and widgets never wait on a network. For the licence-free path this is a small table of Chebyshev coefficients (explained in 4.3) plus a Swift port of the logic. I tested the table idea: about 6 KB per year, under 0.05 arcsecond error (4.3).
5. **Engine choice is separate and reversible** because of the interface already built. Recommendation: **ship on the JPL/Skyfield engine** (no licence, no purchase, matches Swiss to under 0.3 s on limb ends per `docs/jpl-backup-engine.md`), and keep Swiss as a cross-check in tests. Buy the Swiss Professional licence only if you want to use Swiss on the server or in the app. See section 4.
6. **Subscriptions inside the app use StoreKit (in-app purchase).** Selling API access to other developers on the web is a different product and can stay outside Apple's system if it does not unlock anything in the iPhone app (section 5).

The decisions Prab needs to make are listed in section 9. A full App Store check of this design, with pass/fail/unknown and a test for each item, is in `docs/app-store-compliance-checklist.md`; section 5 below is only the summary of the rules that shape the architecture.

## 2. Corrections to the pasted text

| Pasted claim | What I found |
|---|---|
| Swiss Professional licence is "CHF 700 one-time fee for unlimited commercial apps/servers under one company" | Astrodienst's page [V, astro.com/swisseph/swephinfo_e.htm and sweph_e.htm]: "The license costs CHF 700, is valid for 6 years and covers an unlimited number of their projects." So it is **6 years, not one-time**. "Under one company" is not on the pages I read, and neither page mentions app stores or servers. The price list page (swephprice.htm) shows 750.00 CHF for "Professional Edition (License plus CDROM)" [V], so the extra CHF 50 probably is the CD edition, but that is my guess. The contract itself is the document to read before paying; I did not see it. |
| jyotisha is GPL-3.0 | **MIT.** `LICENSE.txt` in the repo is the MIT text [V, raw GitHub today]; the earlier thread also saw `license='MIT'` in `setup.py`. It does not use Swiss Ephemeris (it uses astropy, per the earlier thread). Its festival data files might carry other terms, not checked. |
| xalen-ephemeris is BUSL-1.1 | **Apache-2.0.** `LICENSE` is the Apache text and the README badge says Apache-2.0 [V, raw GitHub today]. A separate paid licence exists for extras, per the earlier thread. |
| drik-panchanga is AGPL-3.0 | Agrees with the earlier thread (it also depends on pyswisseph). I could not re-read it today because this session's GitHub access is limited to your repo. |
| Swiss data files are "~50 to 100 MB of .se1 files" | **About 2.4 MB** for the planets, Moon and asteroids files covering 1800 to 2399: `sepl_18.se1` 865 KB, `semo_18.se1` 1.3 MB, `seas_18.se1` 240 KB [T, sizes from the Swiss GitHub repo]. The JPL file our engine uses (DE421, 1900 to 2053) is **16.8 MB** [T, from the `skyfield-data` wheel]. Both numbers are far from 50 to 100 MB. The spike also found that `pyswisseph3` has data for 1200 to 2400 compiled in. |
| "Verify against the official Rashtriya Panchang for Varanasi, Chennai and Atlanta" | The Rashtriya Panchang prints sunrise and sunset for **four Indian metros only** (source register [V]). It cannot validate Atlanta or Cumming. Validate US cities against Drik Panchang or a US almanac, and use the IMD tables (already in `prototype/data`) for Sun and Moon positions. |
| "Maha Shivaratri: Pradosha; Ganesha Chaturthi: Aparahna" | As I understand the common rules [U], Maha Shivaratri uses Nishita (midnight) and Ganesha Chaturthi uses Madhyahna (midday); Aparahna is for Shraddha. The festival data must come from a named source per festival, not from this list. See 6.2. |
| "Ekadashi: tithi prevailing at sunrise" | That is the Smarta-style rule. SriVaishnava practice is usually stricter about Dashami touching the dawn period [U]; confirm with the Ahobila Mutt calculator named in the source register. See 6.2. |
| Abhijit Muhurta "centered on local solar noon" | Drik-style pages centre it on the midpoint of sunrise and sunset [U], which differs from true solar noon by a few minutes. Make it a setting and say which one is used. |
| "Avoid GPL wrappers, write 400 to 600 lines" | The engine on `main` is already that, and does not touch any of those libraries. |

## 3. The two architectures, honestly compared

**A. Hosted service** (REST plus MCP). The app asks the service for day records. **B. On-device core.** The app computes panchang itself from a compact ephemeris. **C. Hybrid (recommended path).** Service is the source of truth for rules and API customers; the app prefetches, and later computes locally for cities and dates it has not cached.

| Concern | A. Hosted only | B. On-device only | C. Hybrid |
|---|---|---|---|
| Works offline | Only for what was prefetched. A new city or a date beyond the cache needs a network | Always, any city, any date in range | Prefetched data offline, anything else computed locally |
| Widgets (WidgetKit) | Widget reads the App Group cache the app wrote. If the user has not opened the app for weeks the cache runs out. A widget can also make its own network request but that spends a limited budget | Widget computes its own timeline in-process, no network | Same as B once the core exists, cache before that |
| Lock Screen widgets | Same as above | Same | Same |
| Live Activities | Cannot fetch or locate (below), so the server cannot help the activity directly except through APNs pushes, which need server and tokens | Fine, app updates it locally while running | Fine |
| Local notifications | App must have the data to schedule them, so prefetch must cover the notification horizon | Can reschedule any time | Can reschedule any time |
| iPad split view | Same UI work | Same | Same |
| Festival rule fixes | Fix on server, no App Store release | Needs an app release, or the rules come from a downloaded data file (allowed if it is data, see section 5) | Rules as downloadable data, engine code in the app |
| Serves your other apps and MCP | Yes, this is the service | No, you would still need to build a service | Yes |
| Server cost | Compute plus bandwidth plus uptime duty (6.1 below gives numbers) | None for the app; a server only if you sell API | Moderate |
| Privacy | The server sees place coordinates unless the app rounds them. Birth details for horoscopes must be sent or computed locally | Location and birth details can stay on the phone | Same as B for the core features |
| App Review risk | Low; the app is not a "repackaged website" if it has native views and cache (guideline 4.2, quoted in section 5) | Low | Low |
| App size | Small | +1 MB (JPL tables) or about 2.4 MB plus a C library (Swiss files) | Same as B |
| Build effort | Lowest: the Python engine exists | Highest: port the astronomy, rules and rise/set to Swift, then test | A first, B later |
| Lock-in | To your server | To your Swift or Rust port | Contract is the JSON, so both sides are swappable |

### 3.1 Facts about the Apple features (from Apple's pages today)

- **Widgets get a limited refresh budget** [V, developer.apple.com "Keeping a widget up to date"]: for a widget the user views often, "a daily budget typically includes from 40 to 70 refreshes", roughly one reload every 15 to 60 minutes. A timeline can hold many dated entries, entries should be "at least about 5 minutes apart", and a widget showing predictable events should "generate a timeline for as many future dates as possible". A panchang is the ideal case: tomorrow's tithi change is known today, so put a week of entries in one timeline and ask for few reloads.
- **Widgets and location** [V]: a widget can receive location only if the app has location permission and the user extends it to the widget, and only for a short time after the widget was visible. Do not depend on it: let the widget use the saved city.
- **Live Activities** [V, developer.apple.com ActivityKit page]: active for at most **8 hours**, then up to **4 more hours** on the Lock Screen, 12 hours maximum. Data is limited to **4 KB**. "A Live Activity can't access the network or receive location updates." You normally start one while the app is in the foreground (or from an App Intent). So they suit **countdowns** (Rahu Kalam, Pradosha window, Ekadashi parana time, Muhurta), not an all-day panchang display. Treat them as a later feature.
- **Local notifications**: there is a system limit of **64** pending scheduled notifications [S: Apple Developer Forums threads 811171 and 860039, which discuss it; Apple's own page for the number was not fetched]. So schedule the next 60 or so events and top up on every app launch and background refresh. This means the app must hold enough computed data to know the next 60 events, which is a strong point for prefetch or on-device compute.
- **iPad**: `NavigationSplitView` gives the month grid on the left and day detail on the right; backend choice does not affect it.

### 3.2 Server cost, with real numbers

- One uncached JPL day costs about **1.4 s of CPU** at one place; Swiss about 0.05 s (`docs/jpl-backup-engine.md`). A full year for one place is about 8.5 CPU-minutes (JPL) or 18 CPU-seconds (Swiss). 1,000 cities for one year is about 142 CPU-hours on the current JPL backend, so **do not recompute on every request**. Precompute and store, or speed up the engine (4.3).
- Payload: one day record is 3.2 KB as indented JSON and 840 bytes gzipped [T]. A compact record will be about half. A month is roughly 25 to 60 KB, a year per city roughly 300 KB gzipped. That is small enough to serve from static storage plus CDN for popular cities and from an API for custom coordinates.
- Order of magnitude I would plan for: a small container or two plus object storage. I am not quoting a monthly price because I did not check one.

## 4. Engines and architecture together

The interface is `engine/ephemeris.py` (`ayanamsa`, `sidereal_sun_moon`, `next_rise`, `next_set`). All panchang logic is above it and identical for both engines. That is what keeps this decision reversible.

### 4.1 Matrix

| | Swiss Ephemeris (Professional licence) | JPL/Skyfield engine (ours) |
|---|---|---|
| **Hosted** | Works today (`pyswisseph3`). Licence must be chosen before a public service goes live [V, LICENSE and Astrodienst page]. Fast: 0.05 s per day | Works today, MIT code plus public-domain NASA data. Slow (1.4 s per day) so precompute or use Chebyshev tables |
| **On-device** | Compile the C library into the app (a static library or xcframework with a Swift wrapper). **Distribution**, so the licence choice applies to the app (4.2). Data 2.4 MB for 1800 to 2399, or the compiled-in data in `pyswisseph3` | Not possible as is: Skyfield is Python and DE421 is 16.8 MB. Needs the precomputed table approach (4.3), then a Swift port of the logic |
| **Cost** | CHF 700 for 6 years [V], then renewal | None |
| **Accuracy vs the other** | Reference | Limb ends within 0.3 s, sunrise within 6 s, names identical on every day tested (`docs/jpl-backup-engine.md`) |
| **Main risk** | Contract wording for apps and for what happens when the 6 years end | The Lahiri constant is **fitted** (to the IMD tables), not derived from a published definition; sunrise convention differs by 5 to 6 s from Swiss; DE421 covers 1900 to 2053 |

### 4.2 What the Swiss licence means for an app binary

From the repo `LICENSE` [V, aloistr/swisseph on GitHub, read today] and Astrodienst's page [V]:
- The developer "must choose between" the AGPL and the Swiss Ephemeris Professional License, and the choice "must be made before the software developer distributes software containing parts of Swiss Ephemeris to others, and before any public service using the developed software is activated." Putting the library in an app on the App Store is distribution; running it on your server for subscribers is a public service. **Both trigger the choice.**
- AGPL path: "the obligation to place his or her whole software project under the AGPL or a compatible license." A closed, paid iPhone app cannot do that. It is also widely reported that GPL-family licences clash with App Store terms [U, I did not research this]. Treat AGPL as unavailable for the app.
- Professional path: buy the Professional Edition and sign Astrodienst's contract. Price and term are CHF 700 and 6 years [V]. The contract text is not on the pages I read, so I cannot say what it says about apps, about copies already shipped when the 6 years end, or about SaaS. **Ask Astrodienst or read the contract before buying**, and keep the answer in the repo.
- The licence also forbids using the authors' names to promote your product [V]; so do not write "powered by Swiss Ephemeris" in marketing without their written permission.
- Nothing here is legal advice.

### 4.3 What an on-device JPL path needs (tested)

Problem: Skyfield is Python, and the DE421 file is 16.8 MB. The app does not need the whole file. The panchang only needs **sidereal Sun and Moon longitude as a function of time** (plus Sun and Moon latitude and distance for sunrise, moonrise and parallax). Those smooth curves can be stored as **Chebyshev polynomial segments**: for each short stretch of time, a handful of coefficients that reproduce the curve. Evaluating them is a few multiplications.

Experiment [T]: I used `engine/jpl_backend.py` to compute sidereal longitude (apparent, nutation removed, Lahiri ayanamsa subtracted, exactly what the engine feeds to tithi and nakshatra), then fitted Chebyshev segments for 2027 and compared against the engine at 41 points per segment:

| Body | Segment length | Coefficients per segment | Segments per year | Worst error |
|---|---|---|---|---|
| Moon | 8 days | 13 (degree 12) | 46 | under 0.001 arcsec (my printout rounded to 4 decimals and showed 0.0000 to 0.0001) |
| Moon | 4 days | 9 (degree 8) | 92 | 0.0002 arcsec |
| Sun | 32 days | 9 (degree 8) | 12 | 0.038 arcsec |
| Sun | 32 days | 6 (degree 5) | 12 | 0.53 arcsec |

For scale: the Moon moves about 0.55 arcsec per second of time, so 0.001 arcsec is about 2 milliseconds. The Sun moves about 0.04 arcsec per second, and a tithi is the Moon minus the Sun, which changes at about 0.51 arcsec per second, so a Sun error of 0.038 arcsec moves a tithi end by roughly 0.07 s (my arithmetic). Use Sun degree 10 for margin.

**Size**: Moon 13 x 46 plus Sun 11 x 12 is about 730 numbers per year, about **6 KB per year as 64-bit floats**, so 1900 to 2053 is about **0.9 MB** for the two longitudes. 32-bit floats are too coarse (longitude needs about 1e-7 degrees); store as Float64 or as a Float32 residual. Adding Moon latitude, Moon distance and Sun distance (for moonrise and sunrise) would roughly triple that, still under 3 MB.

What this test does **not** show:
- Only 2027 was fitted. The ranges 1900 to 2053 need the same test (I expect the same, but I did not run it).
- Only longitudes. Sunrise needs Sun right ascension and declination and the observer's position; moonrise needs Moon parallax and latitude. Those tables and the rise/set solver still have to be built and tested. Nutation (IAU 2000A in the engine) must be ported or the nutation removed from the stored table, which is easier: store the **mean-equinox sidereal longitude** and no nutation is needed at run time for tithi and nakshatra. Sunrise needs the true obliquity (a nutation-in-obliquity term of a few arcseconds), whose effect on sunrise I estimate at under a second but did not test.
- Accuracy against the *truth* is only as good as DE421. The table reproduces our engine, which matches IMD to 0.4 arcsec on 31 days of Dec 2026 (existing doc).
- Licence of the data: JPL ephemerides are described as public domain in the earlier thread [not re-checked today]. The tables are derived data, so the same applies, but confirm with JPL's terms before you ship.

Two benefits beyond the app: (1) the **server** can use the same tables and drop from about 1.4 s per day to well under a millisecond per evaluation, which removes most of the compute cost in 3.2. (2) A Swift implementation can be checked against the Python engine with **golden files** (see 7, phase 3), so errors are caught by tests instead of by users.

Alternatives I looked at but did not test:
- A Rust or C core compiled for iOS (xcframework), Android and the server. One implementation, no Swift port. Costs: Rust toolchain on top of Swift, and more build complexity. It makes sense when Android is certain.
- `xalen-ephemeris`: pure Rust, Apache-2.0, with a WASM build, per its README [V]. Its Moon accuracy without a DE440 kernel is RMS 2.8 arcsec (max about 12) by its own claim, which I have not verified; that is about 5 to 22 seconds of clock time at the Moon's rate. Usable but behind the table approach. It would need a Swift bridge via its C API.
- Astronomy Engine (MIT) is only good to about 1 arcminute, about 2 minutes of clock time. Too coarse for tithi ends.

## 5. App Store rules that shape the design

(The full item-by-item check is in `docs/app-store-compliance-checklist.md`.)

Quoted from Apple's App Review Guidelines page [V, fetched today; I read the first 100,000 of 120,000 characters, not the rest].

- **Subscriptions must use in-app purchase.** 3.1.1: "If you want to unlock features or functionality within your app, (by way of example: subscriptions, ... access to premium content ...), you must use in-app purchase." And 3.1.2(a): an auto-renewable subscription "must provide ongoing value" and last "at least seven days and be available across all of the user's devices." So: use StoreKit 2 auto-renewable subscriptions in one subscription group, with an introductory free trial offer for the trial, monthly and yearly products.
- **Selling outside the app.** 3.1.3(b), multiplatform services: apps "may allow users to access content, subscriptions, or features they have acquired in your app on other platforms or your web site ... provided those items are also available as in-app purchases within the app." So if someone buys premium on your web site and logs into the iPhone app, you must also offer the same thing as an in-app purchase. External purchase links: for the **United States storefront** the guidelines say entitlements are "not required" to include buttons or links to buy elsewhere; in all other storefronts such links are prohibited except under a StoreKit External Purchase entitlement in specific regions. Rules in this area have been changing, so re-read this section the week you submit.
- **API access sold to other developers** is a different product from the app's consumer features. A clean design: the API portal has its own accounts and billing on the web; the iPhone app does not unlock anything from it, does not link to it, and the app's own premium is sold with StoreKit. If you want one account that works in both, you fall under 3.1.3(b) and the in-app purchase must also exist. Check with Apple's Developer support if you want a combined plan; I did not find a rule in the part I read that covers selling developer API keys.
- **Location and privacy.** 5.1.1: a privacy policy link is required in App Store Connect and inside the app; apps that collect user or usage data must get consent, and "paid functionality must not be dependent on or require a user to grant access to this data"; and "if a user declines to share Location, offer the ability to manually enter an address." So: ask for When In Use location only when the user taps "use my location", always offer city search, and never gate the subscription on location. If the hosted option sends coordinates to your server, that is data you collect: say so in the privacy policy and the App Store privacy details. A good design: send coordinates rounded to two decimals (0.01 degrees of longitude is about 2.4 seconds of time, so sunrise changes by seconds [calculation]) and do not log them. Birth details for horoscopes should be computed on-device or sent only for the one calculation and not stored.
- **Downloading logic.** 2.5.2: apps "may not ... download, install, or execute code which introduces or changes features or functionality". Festival rules should be **data** (JSON the app's own code interprets), not downloaded scripts. That is allowed in practice and I would keep the rule format declarative with no embedded code.
- **Minimum functionality.** 4.2: the app must go "beyond a repackaged website". A native month grid, offline cache, widgets and notifications meet that.
- **Accuracy claims.** 1.1.6 and 2.3.1 are about false information and misleading claims. Describe the app as "computed with NASA JPL data, Lahiri ayanamsa, matches Drik conventions" only to the extent your tests support it.
- Sign in with Apple, tax forms, and review-time demo accounts: [U] check when you build the sign-in flow. A simple path avoids accounts altogether: send the App Store transaction (JWS) to your server to prove a subscription, so the app needs no login.

## 6. Calendar logic

### 6.1 Time and place

- Keep the IANA time zone id with every place and compute with the zone database for the date asked (daylight saving, historic changes). Already in the capabilities doc.
- The "day" starts at local sunrise; the app and the API return end times as full timestamps, with the sunrise-anchored Vedic clock value beside them.
- High latitudes (no sunrise on some dates) need a fallback rule (spike doc).

### 6.2 The festival rule engine

A festival is a **rule**, not a date. The rule says which lunar day (or solar day, or star) qualifies and **when in the day** it must be present. The engine looks at every candidate civil day in the month and chooses.

**Time windows (kala) the engine must know**, each defined from sunrise, sunset and the next sunrise, so they stretch with the seasons. Definitions below are the common ones [U]; each must be pinned to a named source before release and kept as parameters, not hardcoded:
- *Sunrise* (udaya): the instant of sunrise.
- *Arunodaya*: the period before sunrise, commonly 4 ghatika (96 minutes) [U].
- *Madhyahna*: midday part of the day. *Aparahna*: afternoon part, commonly the fourth fifth of the day [U].
- *Pradosha*: begins at sunset, length by tradition [U].
- *Nishita*: the middle of the night.

**Decision kinds** (this is where regional differences live):
1. `at_kala`: the tithi (or nakshatra) must be present at the start of that window, or for some part of it, or for a minimum duration. Examples: sunrise tithi for many fasts, midnight for Maha Shivaratri [U], afternoon for Shraddha [U].
2. `viddha` (touched) rules: a tithi that is "touched" by the previous one at a defined moment is rejected. The SriVaishnava Ekadashi rule is of this kind [U]: the fast moves to Dwadashi if Dashami reaches into the pre-dawn window. Needs a source: the Ahobila Mutt "Ekadasi Calculator" in the source register is the one to read.
3. `tie-break`: if the tithi qualifies on two days, take the first or the second; if it qualifies on neither (a skipped tithi, *kshaya*), take the day on which the window touches it. If a tithi spans three sunrises, the repeated tithi (*vriddhi*) is handled by the tie-break.
4. `solar` rules: Tamil and some SriVaishnava observances are tied to **solar months** (Mesha, Vrishabha ...) and often to a **nakshatra** in that month [U], e.g. a teacher's birth-star celebration. These need rule kinds beyond lunar tithi: `solar_month + nakshatra`, `solar_month + day`, `vara + ...`. The Tamil solar month starts on a day decided by when the Sankranti falls relative to sunset or midnight, and the rule differs by region [U]. Make it a setting.
5. `derived` rules: "Ekadashi parana is on Dwadashi within the window X". Observance days can come with a second timing (parana time) as an attached window.

A rule can carry **overrides per tradition** (Smarta, Vaishnava, SriVaishnava Vadakalai or Thenkalai, ISKCON) because the same festival sometimes falls on different days. Each override cites its source in the data.

### 6.3 Lunar month design

Build the month list from two event streams that the engine can already compute:
- **New moons**: instants when tithi 30 ends and tithi 1 begins (Moon minus Sun equal to 0 degrees).
- **Sankrantis**: instants when the sidereal Sun enters a new 30-degree sign.

Algorithm (standard method, written from memory [U], to be checked against a worked year before use):
1. For each pair of consecutive new moons, count Sankrantis between them.
2. **One Sankranti**: normal month. Its name comes from the sign the Sun *enters* in it: the month containing the Mesha Sankranti is Chaitra, and so on around the 12 names.
3. **Zero Sankrantis**: an **Adhika (extra) month**, named after the month that follows it and flagged as adhika. Many festivals are not observed in an adhika month, or are observed in the next regular one; that is a per-rule flag.
4. **Two Sankrantis**: a **Kshaya (lost) month**, rare, and a special case in the naming. Keep a unit test with a known historical case before trusting it.
5. **Amanta vs Purnimanta**: Amanta months run new moon to new moon. Purnimanta months run full moon to full moon, so the **dark fortnight of an Amanta month carries the next month's name in Purnimanta usage**, with the same days. Store the Amanta month as the key, and compute the Purnimanta label from it. The user's setting changes the label, and some festival dates (a Krishna-paksha festival) are *named* in different months but fall on the same day.
6. Samvatsara (year name), Vikram and Shaka year numbers: the year number changes at a month boundary that differs by region (Chaitra for many, Kartika for Gujarat). Parameterize.

### 6.4 Vakya and Drik mode

- **Drik** is computed from astronomical positions (what both our engines do). **Vakya** is traditional table-based arithmetic. Many Tamil temples and almanacs, including the Srirangam Vakya Panchangam and Pambu Panchangam in the source register [V as publishers, method per register], are Vakya.
- Results usually agree to within a few minutes on limb ends, but the difference can move a festival by a day. Nothing in the repo can compute Vakya yet.
- Design: Vakya is **another backend behind the same interface** (it answers "where are the Sun and Moon" and "when is sunrise" from tables), with its own source tables and its own test data from a published Vakya panchangam. The engine and rules do not change. The work is getting the tables with a licence you can use, and a published almanac to validate against. Treat it as phase 5.
- The app setting is a method choice per calendar, not a toggle on every screen: "Drik (astronomical)" or "Vakya (traditional)" next to the sampradaya choice. Show which one a festival date used.

### 6.5 JSON sketch

The **day record** is the contract between the service, the cache and the screens (abridged; times in ISO 8601 with offset, also Julian day for clients that need it):

```json
{
  "schema": "panchang-day/1",
  "place": {"name":"Cumming, GA","lat":34.20694,"lon":-84.13917,"elev_m":371,"tz":"America/New_York"},
  "date": "2026-12-16",
  "method": {"mode":"drik","ayanamsa":"lahiri","sunrise":"upper_limb_refracted","engine":"jpl-chebyshev/1"},
  "sun": {"rise":"2026-12-16T07:35:46-05:00","set":"2026-12-16T17:28:43-05:00","next_rise":"2026-12-17T07:36:..."},
  "vara": "Budhavara",
  "limbs": {
    "tithi":     [{"n":7,"name":"Saptami","paksha":"shukla","start":"...","end":"2026-12-16T12:16:21-05:00","vedic_end":"14:11.8"}],
    "nakshatra": [{"n":25,"name":"Purva Bhadrapada","pada_ends":["..."],"end":"..."}],
    "yoga": [], "karana": []
  },
  "month": {"amanta":"Margashirsha","purnimanta":"Margashirsha","adhika":false,"samvat":{"vikram":2083,"shaka":1948}},
  "windows": {"rahu":["..","..."],"abhijit":["..",".."],"brahma":["..",".."]},
  "observances": [{"rule":"utpanna-ekadashi","name":"Utpanna Ekadashi","tradition":"smarta","kind":"vrat","parana":["..",".."]}]
}
```

A **festival rule** (data the app interprets; no code):

```json
{
  "id": "vaikuntha-ekadashi",
  "names": {"en": "Vaikuntha Ekadashi"},
  "category": "vrat",
  "when": {"calendar": "lunar", "masa": "margashirsha", "paksha": "shukla", "tithi": 11, "adhika": "skip"},
  "decide": {"kind": "at_kala", "kala": "sunrise", "min_overlap_min": 0,
             "viddha": {"reject_if_prev_tithi_at": "arunodaya"},
             "tiebreak": "second_day", "if_absent": "day_touching_kala"},
  "variants": {
    "srivaishnava": {"decide": {"viddha": {"reject_if_prev_tithi_at": "arunodaya"}}, "source": "ahobila-mutt-ekadasi-calculator"}
  },
  "after": [{"kind": "parana", "tithi": 12, "window": "after_sunrise_until_end_of_dwadashi_first_quarter"}],
  "source": "register#..."
}
```

(Which months and variants a real festival uses must come from the sources; the example only shows the shape.) Solar and nakshatra rules use `{"calendar":"solar","rashi":"mesha","nakshatra":"ardra"}`. Data size is small: a few hundred rules at about 1 KB each is well under 1 MB.

## 6A. Delivery to SwiftUI and widgets: the "rolling local cache plus cloud API" input

A second suggestion (pasted by Prab, from Gemini) proposes: a Python backend computes the panchang; the app syncs rolling 30 to 90 day JSON chunks into an App Group shared SQLite or SwiftData store; SwiftUI views and widgets read only from that store; a `/v1/panchang/range` endpoint returns ISO-8601 UTC timestamps for every transition; widget timeline entries are placed at each transition; a shared Swift package ("VedicCoreKit") holds models, the store reader and the notification scheduler; `BGAppRefreshTask` tops up the cache; and GPS is rounded to one decimal so a CDN can share "city grid" payloads. Evaluation:

**Consistent with the server-first recommendation, and adopted**
- Local store as the only thing screens and widgets read; batch range sync instead of one request per swipe; widgets built from dated timeline entries at each transition (this is what Apple's article recommends [V, section 3.1]); a shared Swift package used by the app, widget extension and later targets; refresh the widget timelines after each sync with `WidgetCenter`.
- A tithi, nakshatra or sunrise instant is a fixed moment in time, so UTC timestamps are right. Keep the IANA zone id in the record's metadata for display and for DST-correct day boundaries.
- Our section 6.5 day record already has the same shape. Change it to UTC timestamps (with the zone id beside them) and add a range endpoint that returns several days.
- Using the same App Group ID across your own apps lets a second app read saved cities and settings. App Groups are limited to apps from one developer team [U].

**Checked and corrected**
1. **Grid snapping to 0.1 degree: do not do it.** I measured it with our engine for Cumming, GA over 368 days (2027-01-01 to 2027-12-31, JPL backend, upper-limb sunrise with refraction) [T]:

   | Location used | Sunrise and sunset shift vs exact coordinates |
   |---|---|
   | Rounded to 0.1 degree (34.2, -84.1), 3.6 km away | 8 to 11 s earlier, every day |
   | Worst corner of a 0.1 degree cell (0.05 degree off on both axes, about 7 km) | 5 to 19 s |
   | Rounded to 1 degree (34.0, -84.0) | 0 to 65 s |

   Tithi, nakshatra, yoga and karana boundaries are **geocentric**: they do not depend on where you stand at all, only the sunrise and sunset and the windows built from them (Rahu Kalam, Abhijit, Pradosha, Brahma Muhurta, the Vedic clock) shift. So snapping cannot move a tithi end, but it moves the *sunrise it is compared with*. Over the year, 15 limb ends fell within 10 minutes after sunrise at the exact location, and **2 fell within 20 seconds** (a yoga end 2 s after sunrise on 4 May 2027 and a karana end 14 s after sunrise on 17 June 2027). A shift of 10 to 19 s in the other direction would change the name shown at sunrise on those days. No tithi end was within 77 s of sunrise in that year; by arithmetic (a tithi ends about once a day, so a 30 second window around sunrise is hit on about 0.035 percent of days) a tithi flip near sunrise is a once-in-eight-years event for one city, but a festival day can depend on it, and it would be wrong for that city with nobody able to tell. The visible cost is also real: sunrise and sunset would not match Drik's minute for the user's own city on some days, and the Vedic clock values shift by a few pala.
   - **What to do instead:** key the cache by **a place record** (a city id from your city index, with exact coordinates, elevation and zone), not by rounded GPS. When the user taps "use my location", snap to the **nearest named city** if one is within a few kilometres (this is how Drik works too, and the app tells the user which city was used); otherwise use the exact coordinates and compute for those, uncached by the CDN. The CDN then caches by city id, which gives the same high hit rate the suggestion wants for metro areas, with no precision loss.
   - Rounding does help privacy: Apple defines coarse location as "lower resolution than a latitude and longitude with three or more decimal places" [V, App privacy details], so even two decimals counts as coarse. Sending a city id instead of coordinates is better still, because the server learns only a city.
2. **Widget limits.** The suggestion says widgets have "strict 30 MB memory limits". I did not find a number on the Apple pages I read; the 30 MB figure is widely repeated [U], so measure the widget extension in Instruments rather than rely on it. What Apple says on the pages I read: a refresh budget of 40 to 70 reloads a day for a widget the user views often, timeline entries at least about 5 minutes apart, widgets render in a separate process and are not continually active [V]. The conclusion (do not run heavy astronomy in the widget) stands for the *Skyfield* path, but not for the whole idea: Swiss Ephemeris is plain C and the Chebyshev table path (4.3) is a few multiplications, so an on-device core is plausible in a widget. That keeps the phase 5 plan open.
3. **Payload size.** Claimed: about 1.2 KB per day gzipped, under 110 KB for 90 days. My measurement of our real day record is 3.2 KB pretty-printed and 840 bytes gzipped, with the four limbs and sun times but not yet the windows and observances [T]. Adding those will land near the claim, so the claim is plausible; I have not built the compact record. At about 1 KB per day a year is about 365 KB, still small.
4. **Sample JSON values.** Its numbers are illustrative and do **not** match our verified Cumming, GA output for 16 Dec 2026. Its sunrise is 12:34:12Z (07:34:12 EST) against our 07:35:46 EST; its Saptami ends 19:42:10Z (14:42 EST) against our 12:16:21 EST (17:16:21Z), which also matches Drik to the minute; its Purva Bhadrapada ends 01:12:30Z on 17 Dec (20:12 EST on the 16th) against our 05:00:55 EST on 17 Dec. Use our real output (sections 6.5 and the PR's `engine` output) for the schema and tests, never those numbers.
5. **Significant-location-change sync.** The suggestion refreshes the cache on significant location changes. That monitoring needs background location, which means "Always" permission and a background mode. Guideline 5.1.5 says to use Location Services "only when it is directly relevant to the features", and 5.1.1(iii) asks apps to request only data relevant to core functionality (both [V]). A panchang for a saved city does not need background tracking. **Do not use it**: ask for "When In Use", offer city search, and let the user switch the active city.
6. **Background refresh is not a guarantee.** `BGAppRefreshTask` is scheduled with an earliest date (Apple's example says "Fetch no earlier than 15 minutes from now") and the system decides when to launch the app [V, UIKit article]; the main app registers the task, a widget extension may schedule it, and the task identifiers must be listed in `Info.plist` [V]. So the "top up when fewer than 14 days remain" rule is the minimum, not the plan: keep **at least 60 days** of cache, top up on every foreground launch, and treat the background task as a bonus. Apple's page did not give a time limit for the task; I did not find one.
7. **Shared SQLite in an App Group** needs care when two processes (app and widget) read and write: use SwiftData or SQLite in WAL mode, keep transactions short, and have the app be the only writer [U]. A database lock held while the app is suspended can get the app terminated [U]. Test with the widget refreshing during a sync.

**Changes this input makes to the plan**
- Add `GET /v1/panchang/range?place=<id>&from=&to=` (UTC timestamps plus zone id) and cache by place id; no decimal rounding.
- Add a nearest-city step for GPS (new decision 11).
- Widgets: build the timeline from the store with one entry per transition, as proposed.
- New rule: no background location.

## 7. Phased roadmap

No dates, because the size depends on how many festivals and traditions you want in v1.

- **Phase 0, decisions** (section 9): engine, first sampradaya, v1 cities, subscription shape.
- **Phase 1, service on the existing engine.** Wrap `engine/` in an API (daily, month, year, place search) with the day-record schema above, and a cache so no request recomputes. Add golden test files (a month for 5 cities from both engines). Add the Chebyshev table build as a script in `tools/` and use it in the service to cut compute (4.3). Fix: `python -m engine --json` crashed with the JPL backend because a numpy boolean is not JSON serialisable; I fixed it in this PR (`engine/core.py`).
- **Phase 2, calendar logic.** New moons, Sankrantis, month naming, adhika and kshaya detection, Amanta and Purnimanta labels. Then the rule engine with about 20 high-value observances (Ekadashi, Pradosha, Sankashti, Purnima, Amavasya, Sankranti, Diwali, Ugadi, Janmashtami, Vaikuntha Ekadashi, the Tamil months' key days), each citing a source from the register, with a tradition switch. Validate against Drik and against the sampradaya source on the same dates, and record disagreements in a table.
- **Phase 3, iPhone and iPad app v1.** SwiftUI, local store (SwiftData or SQLite, in an App Group so widgets share it) fed by the API, prefetch 13 months per saved city (never less than 60 days), month grid and day view, iPad split view, Vedic clock toggle, city search, StoreKit 2 subscriptions with a trial, local notifications for the next 60 events, WidgetKit widgets reading the same store. Accessibility and the language setting from the capabilities doc.
- **Phase 4, MCP server and developer API.** MCP tools mirroring the API (`get_panchang`, `get_month`, `find_festival`, `search_city`), API keys, rate limits, and a separate billing on the web (section 5).
- **Phase 5, on-device core.** Swift port of the day-record logic using the tables; the unit tests load the golden files from phase 1 and fail on any difference of more than a second. Then local compute for any city, widget timelines without network, and Live Activity countdowns. Vakya mode and Android fit here or after.

## 8. Risks I could not remove

- The Swiss contract text, especially for apps and for expiry after 6 years (4.2).
- The festival rules: each rule needs a source and a person who follows the tradition to confirm. Drik, the Rashtriya Panchang and temple almanacs disagree sometimes; the app must say whose rule it used.
- The fitted Lahiri constant (4.1).
- DE421 range (1900 to 2053). For later dates use a longer JPL file with the same code.
- Apple's rules on external purchases have been changing; re-read the guideline before launch.
- Everything tagged [U] above.

## 9. Decisions for Prab

1. **Engine for launch:** JPL/Skyfield (recommended, no licence) or Swiss under the Professional licence (CHF 700 for 6 years)? Either can be added later.
2. **Architecture for v1:** server-first with prefetch (recommended), or on-device first?
3. **First tradition and calendar:** SriVaishnava (Vadakalai or Thenkalai), Tamil Smarta, or Drik-style north Indian? This sets the first 20 rules and the default Amanta or Purnimanta.
4. **Which authority is the tie-breaker** when sources disagree (a named SriVaishnava mutt almanac, or Drik)?
5. **Launch cities:** a fixed list plus custom coordinates, or any city from day one?
6. **Subscription shape:** free tier contents, trial length, monthly and yearly price points; and whether API access is sold separately on the web (recommended) or bundled.
7. **Accounts:** no sign-in (App Store transaction proof) or accounts?
8. **Android:** soon (favours a Rust or C core) or later (Swift port is fine)?
9. **Languages for v1:** English only, or English plus Tamil and Hindi?
10. **Licence for this repo:** private or open source? It decides whether the Swiss AGPL route is even discussable.
11. **GPS handling:** snap to the nearest named city within a few kilometres and say so (recommended, no rounding), or always use exact coordinates? Rounding to a decimal grid is not recommended (6A).
12. **App Store readiness:** accept the checklist in `docs/app-store-compliance-checklist.md` as the gate for submission, and decide whether v1 includes horoscope or birth-chart features (guideline 4.3(b) puts "fortune telling" among crowded categories, see that doc).

## 10. What I checked and what I did not

Read today: the Swiss Ephemeris `LICENSE` and Astrodienst pages (swephinfo_e, sweph_e, swephprice); jyotisha `LICENSE.txt` and xalen `LICENSE` and README on raw GitHub; Apple's App Review Guidelines (first 100,000 characters), WidgetKit "Keeping a widget up to date", WidgetKit location article, and ActivityKit "Displaying live data with Live Activities"; the `skyfield-data` wheel contents; file sizes of the three Swiss data files. Ran: a one-year grid-snapping comparison against our engine (368 days, throwaway script, not committed) and one Chebyshev fit experiment (2027 only, a throwaway script not committed) and the engine's day output for JSON size.

Not read: the Swiss Professional contract, 5.2 in full (only a summary came back), Apple's External Purchase and StoreKit pages, drik-panchanga and PyJHora sources (access), any Vakya table source, any SriVaishnava Ekadashi or festival rule source.
