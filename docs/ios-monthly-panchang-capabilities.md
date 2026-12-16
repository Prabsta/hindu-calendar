# iOS app: monthly panchang capabilities

Source studied: Drik Panchang "Month Panchang" page
(https://www.drikpanchang.com/panchang/month-panchang.html), read on 2026-12-16 for
New Delhi, with its Settings page and the linked Dainik (daily) Panchang page.
The page is public; no sign-in was needed. Drik also ships its own iOS and Android apps,
which is the direct benchmark. Names below follow Drik's labels.

## 1. Centerpiece: the Vedic clock

### What it is, in plain language
The everyday (modern) clock cuts the 24 hours from midnight into 24 equal hours.
The Vedic clock, which Drik calls Ishtakal, instead measures time **from sunrise**, because
in the Hindu calendar a day starts at local sunrise, not at midnight.

- Units: 1 day = 60 **Ghati**; 1 Ghati = 60 **Pala**; 1 Pala = 60 **Vipala**.
  (Traditional reckoning: 1 Ghati = 24 minutes, 1 Pala = 24 seconds, 1 Vipala = 0.4 second.)
- Drik's version: sunrise is always **00:00** and sunset is always **30:00**.
  The next sunrise is **60:00**, where the clock resets to 00:00.
  So the daylight half is stretched or squeezed to exactly 30 Ghati, and the night half is
  also exactly 30 Ghati. A Ghati is therefore not a fixed length; it changes every day and
  by location, and day and night Ghatis differ.
- Checked against the page for 16 Dec 2026, New Delhi (day 10h19m49s, night 13h40m46s):
  one daytime Ghati is about 20.7 minutes and one night Ghati about 27.4 minutes.
  Rahu Kalam 12:17 PM to 01:34 PM (midday) shows as 15:00 to 18:45 Ghati; Tithi end
  10:45 PM shows as 41 Ghati 39 Pala. These match the proportional rule.

### Same day, both clocks (16 Dec 2026, New Delhi, from the page)
| Item | Modern 12-hour | Vedic |
|---|---|---|
| Sunrise | 07:07 AM | 00 Ghati 00 Pala |
| Sunset | 05:27 PM | 30 Ghati 00 Pala |
| Moonrise | 11:51 AM | 13 Ghati 47 Pala |
| Moonset | 11:48 PM | 43 Ghati 56 Pala |
| Tithi Saptami upto | 10:45 PM | 41 Ghati 39 Pala |
| Nakshatra Shatabhisha upto | 02:02 PM | 20 Ghati 06 Pala |
| Rahu Kalam | 12:17 PM to 01:34 PM | 15:00 to 18:45 Ghati |
| Amrit Kalam | 07:01 AM Dec 17 to 08:43 AM Dec 17 | 59 Ghati 46 Pala to 74 Ghati 20 Pala |

Note the last row: a time after the next sunrise exceeds 60 (here 74). Drik does not wrap it.
We must decide whether to copy that or show "next day, 14:20".

### How the page switches to it
- A control in the page's settings toolbar reads **Switch to Vedic Clock** (it turns into
  **Switch to Modern Clock**). It reloads the page in Vedic mode and the choice is remembered.
- It is also a global setting (Settings > Advanced > Time System: Modern Clock / Vedic Clock).
- It changes every time on the page, not just one panel:
  - the top summary (sunrise, sunset, moonrise, moonset, every "upto" end time, Rahu Kalam,
    Gulikai, Yamaganda, Abhijit, Dur Muhurtam, Amrit Kalam, Varjyam);
  - every cell of the month grid (sunrise and sunset labels become 00:00 and 30:00, and
    nakshatra and rashi change times become Ghati:Pala, e.g. "Shatabhisha 20:06");
  - an explanatory note appears under the panel.
- The 12 Hour / 24 Hour / 24 Plus format choice does **not** apply in Vedic mode.
- Drik says only its daily Muhurat and Panchangam pages support Vedic time, so it is a
  per-feature capability there.

### What the iOS app must support
1. **Clock system setting:** Modern vs Vedic, global, persisted, switchable from the month
   screen itself (not buried in settings). Vedic is the user's headline requirement.
2. **A single time-formatting layer** that turns any instant into either a clock string or
   Ghati:Pala (optionally Vipala). Every screen, widget and notification uses it.
3. **Compute from the day's actual sunrise and sunset** for the chosen location, with the
   Drik proportional rule (day = 30 Ghati, night = 30 Ghati). Offer the classic fixed
   24-minute Ghati as an option, since the two differ. Decision needed (see open questions).
4. **Sunrise-anchored day:** the "day" for panchang is sunrise to next sunrise, and times
   after midnight but before sunrise belong to the previous panchang day.
5. **Values over 60** and "next day" handling (see above); 24 Plus in modern mode
   (hours past midnight shown as 25:47+).
6. **Explainer** for first-time users: what Ghati and Pala are, plus a live "now" readout in
   Ghati:Pala and a modern-to-Vedic converter. Prab is new to this, so many users will be.
7. **Accessibility/localization:** VoiceOver strings like "thirty Ghati", numerals and
   month names in other languages.
8. **Display-only for an MCP/API:** the hosted service should return ISO timestamps and
   also pre-computed Ghati values, with day and night Ghati lengths, so clients need no math.

## 2. Month screen: data fields

### Header
Month and year (Gregorian), lunar month pair and Vikram Samvat year ("Margashirsha - Pausha
2083"), previous and next month arrows, a 2027 Hindu Calendar year link, location name, and
current time zone offset (+05:30).

### Per-day cell (Drik grid)
- Gregorian date and short weekday; lunar tithi number shown as the small date (e.g. 22)
- Sunrise and sunset times (with sun icons)
- Tithi name and paksha ("Saptami Shukla"); when a tithi changes mid-day the grid shows
  two rows with the change time, and a skipped or repeated tithi shows two dates
  (e.g. "29,30" for a skipped lunar day, "16" twice for a repeated one)
- Moon sign (rashi) and its change time when it changes that day
- Nakshatra with its end time
- Festival and vrat names, plus a marker icon, with vrat icon types: Ekadashi, Pradosha,
  Sankashti Chaturthi, Sankranti, and a generic festival marker
- Tap or hover tooltip with festival image and date
- Highlight styles: today (focused), holiday, and days outside the month (inert)

### Per-day detail (the summary panel, and Drik's Dainik page)
- **Sun and moon:** sunrise, sunset, moonrise, moonset
- **Calendar year names:** Shaka Samvat, Vikram Samvat, Gujarati Samvat, Samvatsara,
  Amanta month, Purnimanta month, Paksha, weekday
- **Panchang five limbs:** Tithi, Nakshatra, Yoga, Karana (two per day), Vara, each with
  an end time ("upto"), plus nakshatra pada
- **Signs:** Sunsign (solar rashi) with change time, Moonsign
- **Pravishte/Gate** (solar day count)
- **Inauspicious:** Rahu Kalam, Gulikai Kalam, Yamaganda, Dur Muhurtam, Varjyam, Bhadra
  (Vishti), Panchaka
- **Auspicious:** Abhijit, Amrit Kalam, Brahma Muhurta, Vijaya, Godhuli, Nishita,
  Pratah, Madhyahna and Sayahna Sandhya, Ravi Yoga
- **Other (Dainik page):** Dinamana and Ratrimana (day and night length), Ritu, Ayana,
  Anandadi and Tamil Yoga, Nivas and Shool (Disha Shool, Chandra Vasa, Rahu Vasa, Agnivasa,
  Shivavasa), Mantri Mandala (year's king, ministers), Chandrabalam and Tarabalam, Udaya
  Lagna table, Panchaka Rahita Muhurta, epoch numbers (Kali Ahargana, Julian Day,
  Lahiri Ayanamsha)
- **Festivals and vrats** for the day with links to their own pages

### Month festival list
Below the grid: "December 2026 Festivals" as date, weekday, names (multiple per day),
e.g. Utpanna Ekadashi, Ravi Pradosh Vrat, Darsha Amavasya, Anvadhan, Dhanu Sankranti,
Gita Jayanti, Mokshada Ekadashi, Dattatreya Jayanti, Akhuratha Sankashti.

## 2a. City selection and location resolution (core capability)

Every panchang value depends on place: sunrise, sunset, moonrise and moonset differ by
city, and because the Hindu day runs sunrise to sunrise, the tithi, nakshatra and festival
dates themselves can shift between cities. Drik states that a calendar made for one city is
not valid for another. So choosing a city is the main input of the whole product.

### How the Drik page does it
- A city search box ("Enter City Name", autocomplete) in the header; the chosen city name is
  shown on the month page and the day panel ("New Delhi, India", "Current Timezone: +05:30").
- Choosing a city loads a **Geographic Details** record, for New Delhi:
  latitude 28.63576 N, longitude 77.22445 E, elevation 212 m, Olson timezone Asia/Kolkata,
  UTC offset +05:30, current abbreviation IST. All panchang is then computed from it.
- Timings note: "local time of the city with DST adjustment (if applicable)", so the app
  must apply the city's daylight-saving rules for each date, not just a fixed offset.
- **Add City / custom city** for places not in the database or to correct a city's data:
  city, state, country (2 to 50 characters), elevation, latitude and longitude (degrees,
  minutes, seconds plus N/S and E/W), Olson timezone name (for DST rules) and timezone
  offset. Saved to the account if signed in, otherwise only in the browser.
- A Location Search page, a Geographic Details page, and per-country sitemaps.
- Elevation can be switched on or off in calculations (a few minutes' difference in
  sunrise and sunset), and sunrise can be top-edge or middle-limb of the sun.

### What the iOS app must support
1. City search with autocomplete over a worldwide places database, returning name, state,
   country, latitude, longitude, elevation, and IANA timezone.
2. "Use my current location" via Core Location, reverse-geocoded to a city, with permission
   handling and a manual fallback.
3. Resolve and store, per city: coordinates, elevation, IANA timezone id (not just an
   offset), and display name. Timezone rules (DST, historical changes) come from the
   system tz database so past and future dates are right.
4. Custom city: manual entry of name, latitude, longitude, elevation and timezone, for
   unlisted places and corrections.
5. Multiple saved cities (home, parents, temple, travel) with a quick switcher, and a
   per-city default; a "date in another city" comparison view is a useful extra.
6. Recompute and re-render the month, day, widgets and all scheduled notifications when
   the city changes (notifications use that city's local times).
7. Show the active city and timezone prominently on every panchang screen, and handle
   locations at high latitudes where the sun may not rise or set.
8. Persist offline; ship a compact city index or cache recent lookups so the app works
   without network.

### Service and MCP API
Every call takes a **location** as input, in either form:
- `city` (name or id from a city search endpoint), or
- explicit `latitude`, `longitude`, `elevation`, `timezone` (IANA id).
The service should offer a city search tool that returns candidates with id, display name,
coordinates, elevation and timezone, and a tool to resolve a city id to full details. All
panchang tools (month, day, festivals, Ghati conversion) accept the location plus options
and return the resolved location and the timezone offset used for each date in the response,
so the client can verify what was computed.

## 3. Controls and settings on the page

| Control | What it does | iOS equivalent |
|---|---|---|
| Month arrows | previous or next month | swipe between months, month picker |
| Change Date | pick by Gregorian (day, month, year) or by Lunar (day, lunar month, Vikram year) | date picker with a Gregorian/Lunar toggle |
| Goto Today (T) | jump to today | Today button |
| Switch to Amanta / Purnimanta | lunar month starts after new moon or after full moon | setting; matters for SriVaishnava and regional practice |
| Switch to Lunar Base | grid follows lunar days instead of Gregorian | optional lunar-base month view |
| Week Days at Top | rotate grid (default shows weekdays down the side) | standard top-row weekday grid; also a list view |
| Switch to Vedic / Modern Clock | see section 1 | top-level control |
| Modern / Classic Theme | visual theme | light, dark, app themes |
| 12 / 24 / 24 Plus Hour | clock format | setting |
| Location | city search resolving coordinates, elevation, timezone; "Add New Location" with lat, long, tz | see section 2a |
| Language | English, Hindi, Assamese, Bengali, Gujarati, Kannada, Malayalam, Marathi, Nepali, Odia, Sanskrit (beta), Tamil, Telugu; localized numerals option | localization with a language and numeral setting |
| Sunrise type | Edges (top of sun) vs Middle limb | advanced setting, affects every timing |
| Elevation | include or ignore location elevation | advanced setting |
| Panchang arithmetic | Thiru Ganita / Vakyam (Tamil), Bisuddha / Surya Siddhanta (Bengali) | regional calculation option |
| Send to Google Calendar | needs Google sign-in; exports full month | export to Apple Calendar via EventKit |
| Download ICS | iCalendar file of the panchang | ICS export and a calendar subscription URL |
| Add Events / Personal Notes | user events and notes on days (sign-in) | personal notes and own events per day |
| Tell-a-friend / share | WhatsApp, Facebook, X | share sheet, share a day as image |
| Hindu Calendar PDF | yearly location-based PDF, all festivals | PDF export |
| Voice dictation and site search | search the site | search festivals and dates |

## 4. Related regional and detail views linked from the page
Dainik (daily) Panchang; regional month panchangs (Tamil, Malayalam, Bengali, Odia,
Assamese, Marathi, Gujarati, Kannada, Telugu, Nepali Patro); ISKCON Panchang; Chandrabalam;
Hindu Calendar and Indian Calendar (adds other religions' holidays); Sankranti, Diwali,
Navratri and Durga Puja calendars; Choghadiya, Hora, Lagna table, Rahu Kala; Vivah, Griha
Pravesh and vehicle-purchase Muhurat; Vrat pages (Ekadashi, Pradosham, Sankashti, Purnima,
Amavasya, Masik Shivaratri, Shraddha and more); Eclipses; planetary positions, transits,
retrograde and combustion; Ravi Pushya, Ganda Mool, Dwipushkar, Ravi Yoga, Panchak, Bhadra.

## 5. Notifications (from Drik Settings)
- **Upavasa:** Vinayaka Chaturthi, Ekadashi, Sankashti Chaturthi, Pradosha, Purnima Vrata,
  Darsha Amavasya, Durgashtami, Shivaratri, Skanda Shashthi, Rohini Vrata, Sankranti,
  Kalashtami, Krishna Janmashtami, ISKCON Ekadashi
- **Hindu Events:** Top Hindu Festivals, Ekadashi Parana (fast-breaking window), Sankashti
  Moonrise, ISKCON Ekadashi Parana
- **Rashifal:** daily, weekly, monthly, yearly, for a chosen rashi
- **Day Panchangam:** Brahma Muhurta, Pratah, Madhyahna and Sayahna Sandhya, Rahu Kala,
  and sunrise, sunset, moonrise, moonset
- **Weekday fasting:** one toggle per weekday
- Notification times should render in the selected clock system (a Vedic user sees Ghati).

## 6. Suggested iOS screens and interactions
1. **Month** (home): grid with cells above, swipe months, Today, location chip, clock toggle,
   festival marker colors per vrat type, list/agenda mode, festival list below.
2. **Day detail**: sheet or page from a cell tap with all fields in section 2, grouped
   (Panchang, Sun and Moon, Auspicious, Inauspicious, Calendar, Festivals), and share and
   add-note actions.
3. **Date jump**: Gregorian or Lunar picker.
4. **Settings**: location, language and numerals, clock system, clock format, lunar month
   type, sunrise type, elevation, theme, regional calculation options.
5. **Notifications**: the categories in section 5, per-item toggle and lead time.
6. **Export**: ICS, Calendar sync, PDF year, share.
7. **Widgets and Lock Screen**: today's tithi, nakshatra, next event, current Ghati.
8. **Vedic clock explainer and live Ghati readout.**
9. Offline by default: panchang for a year ahead computed or cached on device.

## 7. Implications for the hosted service (MCP and subscription)
- Endpoints: month grid, day detail, festivals by range, conversions (modern to Ghati).
- Every request takes a city id or location (lat, long, tz, elevation); see section 2a; and options (amanta or purnimanta,
  sunrise type, ayanamsha, clock system, regional arithmetic).
- Return structured transitions (tithi, nakshatra, yoga, karana change instants) so the
  client formats them; do not return pre-formatted strings only.

## 8. Open questions for Prab
1. **Ghati definition:** use Drik's rule (sunrise 0, sunset 30, sunrise 60, Ghati length
   varies) or the classic fixed 24-minute Ghati from sunrise? Or both?
2. **SriVaishnava specifics:** Drik's grid is general Hindu and ISKCON. Which SriVaishnava
   observances should be first-class (e.g. Ekadashi parana, Thirunakshatram of acharyas and
   Azhwars, Vaikunta Ekadasi, Sri Jayanti, Tamil-calendar solar months)? These need a
   curated data source Drik does not provide.
3. **Regional school:** Purnimanta (Drik default) or Amanta, and Tamil (solar, Vakyam or
   Thiru Ganita) as the default for the user's practice.
4. **Calculation source:** Swiss Ephemeris (licensing, AGPL or paid) vs an open library for
   on-device astronomy; Lahiri ayanamsha default. Drik's data is copyrighted; we must
   compute our own and cannot copy or scrape it.
5. **Languages** in v1 (English, Hindi, Tamil, Telugu, Sanskrit?).
6. **Scope of v1:** month and day views, notifications and ICS first; Kundali, Muhurat
   finders and the Dainik extras later?
7. **Subscription gating:** which of these are free (month grid) versus paid (notifications,
   multiple locations, Vedic clock, ICS subscription, API access)?
8. **Wrap rule** for times past the next sunrise in Vedic mode (show 74:20 or "next day 14:20").

## 9. Caveats on this research
Observed on a single location (New Delhi) and one month; Amanta, Lunar Base, regional
months and non-English languages were identified from the controls but not each rendered.
