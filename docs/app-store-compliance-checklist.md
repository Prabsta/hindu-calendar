# App Store compliance check for the iPhone and iPad design

Date: 2026-12-16. Companion to `docs/ios-app-architecture.md`. It checks the **proposed design** (SwiftUI app, hosted service, local cache, widgets, local notifications, StoreKit subscription, later an on-device core) against Apple's rules, and ends with a pre-submission checklist.

How to read the status column:
- **Pass**: the design as written meets the rule as I read it. It is a design check, not proof; the app does not exist yet, so each item also says how to test it when it does.
- **Fail**: the design as written conflicts with the rule, or the requirement is missing. Each says the fix.
- **Unknown**: I could not verify the rule, or it depends on a decision Prab has not made.

Tags: **[V]** read today on Apple's page (named below). **[U]** from memory, not verified. This is not legal advice and Apple changes these rules; re-read the guidelines the week you submit.

## What I read, and what I did not

Read today [V]: App Review Guidelines (the first 100,000 characters of 120,000, then the remainder from character 100,000, including 5.1.5 and 5.6; the page text I received did **not** contain 5.2 in full, only a summary, and no text on open-source licences or on astrology); App privacy details on the App Store; Privacy manifest files; Using background tasks to update your app; Keeping a widget up to date; Accessing location information in widgets; Displaying live data with Live Activities; TestFlight overview; the `NSLocationWhenInUseUsageDescription` key page; the age ratings page (its first 100,000 characters, which listed the questionnaire categories but not the rating values or deadlines).

Not read: 3.1.1's other bullets and the restore-purchases wording, App Review Guidelines 2.x on beta features and 4.x on extensions and widgets, StoreKit External Purchase pages, "Testing subscriptions and In-App Purchases in TestFlight", the encryption export compliance pages, the third-party SDK requirements list, age rating values and the deadline to update answers, the required-reason API list, Apple's Developer Program License Agreement. Anything that depends on those is marked Unknown.

## 1. Pre-submission checklist

### A. Payments and subscriptions

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| A1 | Features, premium content and subscriptions that unlock functionality in the app must use in-app purchase; no own licence keys or QR codes to unlock | 3.1.1 [V] | **Pass**: StoreKit 2 auto-renewable subscriptions are the only way to unlock app premium | Search the code for any other unlock path (promo codes, web tokens). In review notes list each product id |
| A2 | Auto-renewable subscription gives ongoing value, lasts at least 7 days, works on all the user's devices | 3.1.2(a) [V] | **Pass** if premium data (more cities, widgets, notifications) is tied to the Apple ID entitlement and is the same on iPhone and iPad | Sandbox test: buy on the iPhone simulator or device, then check entitlement on an iPad signed into the same sandbox Apple ID |
| A3 | Seamless upgrade/downgrade, no accidental duplicate subscriptions | 3.1.2(b) [V] | **Pass** if monthly and yearly are in one subscription group [U for the group mechanics] | Sandbox: switch monthly to yearly and back; confirm only one is active |
| A4 | Clearly describe what the user gets for the price before asking them to subscribe | 3.1.2(c) [V] | **Unknown**: paywall not designed yet | Review the paywall against this line; screenshot for reviewers |
| A5 | Restore purchases control | 3.1.1 [U], not read in the text I received | **Unknown** | Delete and reinstall, tap Restore, confirm entitlement returns |
| A6 | Free trial uses an introductory offer on the subscription | StoreKit [U] | **Unknown**, depends on decision 6 in the architecture doc | Sandbox: trial starts, converts, cancels |
| A7 | Web-bought subscriptions that unlock features in the app require the same item as an in-app purchase | 3.1.3(b) [V] | **Pass** if the app never unlocks premium from a web purchase. **Fail** if the API portal and the app share one paid account without an in-app product | Review account linking: with a web-only subscriber logged in, premium must stay locked in the app unless the app also offers an in-app purchase |
| A8 | Selling API or MCP access to other developers outside the app | 3.1.1, 3.1.3(b), 3.1.3(c) [V quotes in the architecture doc, section 5]; no sentence about developer API keys found | **Unknown**. Safest design: separate web portal and billing, the iPhone app neither unlocks anything from it nor links to buy it. 3.1.3(c) says enterprise sales "directly by you to organizations" may unlock previously purchased access but "consumer, single user, or family sales must use in-app purchase" [V]. If the app and the API are ever sold as one plan, ask Apple | Write down in the review notes that the API is a separate B2B product with no connection to the app's login |
| A9 | External purchase links | 3.1.1(a) [V]: the text says entitlements are "not required" for buttons or links in United States storefront apps, and links are otherwise prohibited except in specific regions with an entitlement | **Pass** by default: the app has no external purchase link | Search the UI for any "buy on the web" text or link; check once more before submission, since this area has been changing |
| A10 | Do not use the subscription as a gate on a permission | 5.1.1(ii) [V]: "Paid functionality must not be dependent on or require a user to grant access to this data" | **Pass** if premium never requires location, notifications or tracking consent | Deny every permission and check that purchase and premium use still work |

### B. Location, privacy and data

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| B1 | Location purpose string in `Info.plist` | `NSLocationWhenInUseUsageDescription` page [V]: "This key is required if your iOS app uses APIs that access the user's location information while the app is in use" | **Pass** if only When In Use is requested | Build and run: the prompt shows a specific reason ("to pick your city for sunrise and tithi times"). Missing key crashes the app on request [U] |
| B2 | Use Location Services only when directly relevant; notify and obtain consent first | 5.1.5 [V] | **Pass**: location is used only on the user's tap, with city search always available | Fresh install, deny location, confirm the app works with a manually chosen city |
| B3 | If the user declines location, allow manual entry | 5.1.1(iv) [V] | **Pass** (city search and custom city) | Same test as B2 |
| B4 | Request only data relevant to core functionality; do not trick users into consent | 5.1.1(iii), (iv) [V] | **Pass**, and the architecture doc forbids background location, so no "Always" request | Check there is no `NSLocationAlways...` key and no location background mode |
| B5 | Privacy policy link in App Store Connect and inside the app | 5.1.1(i) [V] and App privacy details: "Privacy Policy (Required)" [V] | **Fail until written**: no policy exists | Open the link from Settings in the app and from the App Store listing |
| B6 | App privacy details ("nutrition label") must list data collected by you and by third-party partners. "Collect" means transmitting off the device so you or partners can access it for longer than needed to service the request in real time. Data processed only on device is not collected | App privacy details [V] | **Unknown** until choices are made. With a city id sent to the server and nothing retained: possibly nothing collected. With GPS coordinates sent and logged: coarse or precise location collected. With the App Store transaction sent for entitlement: purchases may need declaring [U] | Write a data-flow table from the final network calls (the simulator and Proxyman or Charles show every request) and compare it with the label |
| B7 | Precise vs coarse location | App privacy details [V]: precise means "three or more decimal places" | Design choice: send a city id, or coordinates rounded to two decimals. Two decimals is coarse by Apple's definition, but note the architecture doc recommends city ids | Confirm that no request carries three-decimal coordinates |
| B8 | No tracking, no ATT prompt | 5.1.2(i) [V], App privacy details definition of tracking [V] | **Pass** if no advertising SDK and no data broker. Set `NSPrivacyTracking` to false [V, privacy manifest page] | Network capture shows no ad or analytics domains; no `NSUserTrackingUsageDescription` key |
| B9 | Privacy manifest (`PrivacyInfo.xcprivacy`) for the app, declaring collected data and required-reason API use | Privacy manifest page [V] | **Unknown**: the list of required-reason APIs (for example UserDefaults, file timestamps) was not read; widgets and SQLite may touch them [U] | Xcode: Product > Archive > Generate Privacy Report, and fix every warning; App Store Connect also reports missing reasons after upload [U] |
| B10 | Data reuse and sharing: no repurposing without consent; no sharing personal data with third parties without permission | 5.1.2(i), (ii) [V] | **Pass** if birth details for horoscopes stay on device or are used for one calculation and not stored | Review each network payload; birth data should not appear in any request |
| B11 | Data deletion | 5.1.1(v) [V]: "If your app supports account creation, you must also offer account deletion within the app" | **Pass** if the app has no accounts. **Fail** the day an account is added without in-app deletion | If accounts exist: Settings > Delete account must work end to end, including server data |
| B12 | Health data rules | 5.1.3 [V] | Not applicable; the app does not touch health data | Check no HealthKit entitlement |

### C. Quality, completeness and offline

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| C1 | Beyond a repackaged website; useful, unique, app-like | 4.2 [V] | **Pass**: native views, offline cache, widgets, local notifications | Review against competitor apps; show reviewers the widget and notification in the notes |
| C2 | Fortune telling category: "we will not accept new submissions unless they offer a meaningfully different or improved experience" | 4.3(b) [V], lists fortune telling among crowded categories | **Unknown** and a real risk for horoscope features (see section E). Panchang and calendar alone are not described there, but I did not find explicit wording for calendars | Keep v1 to astronomical calendar content; put horoscope in a later version and reread 4.3 then |
| C3 | Back end live and demo account provided if there is a login | 2.1(a) [V] | **Pass** if no login. If there is one, **fix**: a permanent demo account and the server running during review | Reviewer path: no login needed; for the paid features, give promo or sandbox instructions in the notes |
| C4 | Works with no network | Not a guideline I read; a quality bar from the design | **Pass** if 60 days or more are cached (architecture doc 6A) | Airplane mode after first sync: month, day, widget and notification still correct. Also test a first launch with no network: the app should show a clear message, not a blank screen |
| C5 | Only public APIs, current OS | 2.5.1 [V] | **Pass** (WidgetKit, ActivityKit, StoreKit 2, BackgroundTasks are public) | Static analysis in Xcode; avoid private selectors |
| C6 | Not downloading code that changes features | 2.5.2 [V] | **Pass** if festival rules are data (JSON) interpreted by the app's own code | Check no scripting engine runs downloaded logic |
| C7 | Metadata matches the app; screenshots show the app in use | 2.3.1, 2.3.3 [V] | **Unknown**, no listing yet | Take screenshots from the real build on iPhone and iPad |
| C8 | Support contact and developer information | 1.5 [V] | **Unknown** | Support URL and email work |
| C9 | Platform focus (iPad layout) | 2.3.10 [V] | **Pass** if `NavigationSplitView` is used on iPad | Run on iPad simulators in portrait, landscape, Split View and Slide Over; test Stage Manager [U] |
| C10 | App name, icon and text do not use another developer's brand | 4.1(c) [V] | **Pass** if the name avoids "Drik" or other brands; do not copy Drik's text, images or layout | Review the name and artwork; avoid reusing any scraped content (5.2 covers licensed content; summary read only) |

### D. Religious content

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| D1 | No "offensive, insensitive, upsetting ... in exceptionally poor taste" content | 1.1 [V] | **Pass** if descriptions of festivals and rituals are neutral and sourced | Content review by someone who follows the tradition |
| D2 | No "inflammatory religious commentary or inaccurate or misleading quotations of religious texts" | 1.1.5 [V] | **Unknown**: any scripture, stotra or explanation you include must be accurate and attributed; none has been chosen | Every text item carries a source and a reviewer sign-off in the data file; spot-check against the original |
| D3 | Only include content you created or are licensed to use | 5.2 (summary only read) [V], 5.2.1 | **Unknown**: texts, translations, images and audio each need a licence or public-domain status; festival names and rules from copyrighted almanacs may carry copyright | Keep a rights register per text and image; do not copy Drik or almanac data. The source register notes the Rashtriya Panchang is all rights reserved |
| D4 | Do not state different traditions' dates as the only truth | No guideline; a product risk | **Pass** if each festival date shows the tradition and source | Show "Smarta / Vaishnava / SriVaishnava" labels and the source in the festival detail |

### E. Astrology, horoscope and accuracy claims

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| E1 | Fortune telling is a category Apple says is well established and gates new entries (4.3(b)); I found no separate astrology guideline in the text I read | 4.3(b) [V] | **Unknown**, risk for horoscope, birth-chart reading and Muhurta advice features | Do a v1 without predictions; for a later version describe what is different (computation, tradition, source) in the review notes |
| E2 | "For entertainment purposes" does not excuse false information | 1.1.6 [V]: "Stating that the app is 'for entertainment purposes' won't overcome this guideline" | **Pass** if the app never presents predictions as fact | Review all copy for claims like "this will happen"; phrase as tradition ("traditionally considered auspicious") |
| E3 | Accuracy claims in marketing must be true; misleading descriptions are grounds for removal | 2.3.1(a) [V] | **Pass** if claims are limited to what tests show (matches IMD positions to under 0.5 arcsecond for Dec 2026; matches Drik to the minute on one day) | Keep the claims list next to the validation reports |
| E4 | Health and medical advice | 1.4.1 [V] | **Pass** if no health claims (fasting is religious practice; no medical advice) | Add a line in the fasting pages that people with medical conditions should consult a doctor [advice, not a rule I read] |
| E5 | Disclaimer text | No rule requires one | **Pass**: add a short "calculated from astronomical data; traditions differ" note | Present in Settings and on each festival |

### F. Notifications

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| F1 | Push notifications must not be required for the app to function, and must not carry promotions without opt-in | 4.5.4 [V] | **Pass**: the design uses **local** notifications for Ekadashi and similar, no remote push for marketing | Deny notifications: the app still works fully, with an in-app note about turning them on |
| F2 | Local notifications are a permitted background use | 2.5.4 [V] ("local notifications" listed) | **Pass** | n/a |
| F3 | Do not send sensitive personal information in notifications | 4.5.4 [V] | **Pass**: festival names only | Review notification text |
| F4 | Limit of 64 pending local notifications | Forum threads [S] | **Pass** if the scheduler keeps the next 60 or fewer and refills | Schedule 100 and check the pending count with `getPendingNotificationRequests`; run across a time-zone change |
| F5 | Ask permission at a useful moment, not on first launch | Human Interface Guidelines [U] | **Unknown** | Review the onboarding flow |

### G. Widgets and Live Activities

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| G1 | Widget refresh budget of about 40 to 70 reloads a day for frequently viewed widgets; entries at least about 5 minutes apart | Keeping a widget up to date [V] | **Pass**: one timeline holding a week of dated entries, few reloads | Run the widget for several days on a device; use Xcode's timeline debug controls [U] |
| G2 | Widgets read location only if the app has permission and the user extends it, for a short time after the widget was visible | Accessing location information in widgets [V] | **Pass**: the widget uses the saved city, not live location | Test with location denied and with the widget on a rarely visited page |
| G3 | Live Activity: all presentations (Lock Screen, compact, minimal, expanded) must be supported; 8 hours active plus up to 4 on the Lock Screen; 4 KB data; no network or location inside the activity | Live Activities article [V] | **Pass** for the planned use (countdowns), **Unknown** until built | Test on a device with a Dynamic Island and on one without; confirm `areActivitiesEnabled` handling and error handling when starting |
| G4 | Starting a Live Activity needs the app in the foreground, or a `LiveActivityIntent` | Same article [V] | **Pass** | Start from the app; test from a control if added |
| G5 | Widgets must show correct data after the system changes locale, time zone or clock | None read; quality bar [U] | **Unknown** | Change region, time zone and 12/24-hour format and recheck |
| G6 | Widget extension memory | A 30 MB limit is commonly cited [U], not on pages I read | **Unknown** | Profile the extension in Instruments |

### H. Background tasks

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| H1 | Use background services only for their intended purposes (VoIP, audio, location, task completion, local notifications) | 2.5.4 [V] | **Pass**: background refresh only | Check enabled background modes in the target |
| H2 | `BGAppRefreshTask`: enable the "Background fetch" mode, list identifiers in `BGTaskSchedulerPermittedIdentifiers`, register before launch ends, set an expiration handler, resubmit | Using background tasks article [V] | **Unknown** until built | Use the Xcode debugger command to simulate a task launch [U]; check expiry handling |
| H3 | The system decides when it runs; earliest date is only a lower bound | Same article [V] (the sample says "Fetch no earlier than 15 minutes") | **Pass**: design keeps 60 or more days of cache so a missed refresh is harmless | Do not open the app for 2 weeks on a test device: widgets and notifications must remain right |
| H4 | No background location | 2.5.4, 5.1.1(iii), 5.1.5 [V] | **Pass** (rule in the architecture doc) | No location background mode |

### I. Kids and age rating

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| I1 | Do not imply children are the main audience unless in the Kids Category | 2.3.8 reminder [V] | **Pass**: no "for kids" wording | Search metadata |
| I2 | Kids Category forbids third-party analytics and advertising, and external links or purchases outside a parental gate | 1.3 [V] | Not applicable if not in the Kids Category | Do not choose that category |
| I3 | Age rating questionnaire (the categories listed include Medical or Wellness, Chance-Based Activities, User-Generated Content, Advertising, Unrestricted Web Access, age assurance) | Age ratings page [V], values and deadline not read | **Unknown**: likely low if no UGC, ads, gambling or web access, but I did not read the rating values; the answers must be accurate | Fill the questionnaire honestly in App Store Connect; re-check if a feature such as in-app web, sharing or community notes is added |
| I4 | User-generated content rules (filtering, reporting, blocking, contact info) | 1.2 [V] | Not applicable unless personal notes become shared | Personal notes stay private on the device |

### J. Third-party SDKs and licences

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| J1 | Third-party SDKs that use required-reason APIs or collect data must bring their own privacy manifest, and some listed SDKs also need a signature; you must declare partner practices | Privacy manifest page, App privacy details [V]; the list of SDKs was not read | **Pass** if the app uses no third-party SDK (StoreKit, WidgetKit, SwiftData are Apple's). **Unknown** if a Swiss C library or analytics SDK is added | Generate the privacy report; list every Swift package in the project |
| J2 | Open-source licence notices | I found no text in the guidelines pages I read; the licences themselves require it | **Pass** if an Acknowledgements screen lists MIT/Apache notices; xalen is Apache-2.0 and Skyfield and jyotisha are MIT per `docs/jpl-backup-engine.md` | Review the licence of every shipped dependency; Apache needs a NOTICE if the project has one |
| J3 | Swiss Ephemeris in the binary | Swiss LICENSE and Astrodienst page [V, in the architecture doc 4.2] | **Fail if the AGPL option is used in a closed app**; **Unknown** under the Professional licence until the contract is read | Keep Swiss only on the server and in tests unless the contract is read and bought. Do not name Astrodienst in marketing without permission |
| J4 | No GPL or AGPL code in the app | Product decision, plus [U] that these licences conflict with App Store terms | **Pass** while the engine is JPL-based and the Swift code is original | Run a licence scan of the dependency list |

### K. Accounts and sign-in

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| K1 | If you use a third-party or social login you must also offer an equivalent privacy-preserving login (Sign in with Apple style) | 4.8 [V] | **Pass** by default: no account in the app (entitlement proven by the App Store transaction) | If a login is ever added: offer Sign in with Apple |
| K2 | Account deletion in app | 5.1.1(v) [V] | See B11 | See B11 |
| K3 | Entitlement check by App Store transaction (JWS) | StoreKit docs [U] | **Unknown**, not designed yet | Send a sandbox transaction to the server and confirm access, expiry and refund handling |

### L. Submission, TestFlight, review notes

| # | Requirement | Source | Design status | How to test |
|---|---|---|---|---|
| L1 | New features must be described specifically in Notes for Review | 2.3.1(a) [V] | **Pass** if the notes explain the city selection, the offline cache, widgets, that there is no login, and how the subscription is tested | Write the notes before submission; include a short video of widgets and notifications [advice] |
| L2 | Everything a reviewer needs works without special access | 2.1(a) [V] | **Unknown** | Do a clean install on a device that has never had the app and walk the review path |
| L3 | TestFlight: up to 100 internal and 10,000 external testers; builds last 90 days; the first build for external testers goes through beta review | TestFlight overview [V] | **Pass** | Invite 3 or 4 people who follow the tradition, in different time zones (India, US East, US West, Europe) |
| L4 | Subscription testing in TestFlight and sandbox | Linked article not read [U] | **Unknown** | Follow Apple's testing article when building the paywall |
| L5 | Encryption export compliance question when uploading a build | [U], not read | **Unknown**: the app uses HTTPS only, which usually is exempt, but confirm | Answer the question in App Store Connect per Apple's page |
| L6 | Repeated rejections for the same issue lengthen review; fixes to live apps are not delayed for guideline issues except legal or safety | After You Submit [V] | n/a | Fix the first rejection fully before resubmitting |
| L7 | Developer identity must be truthful | 5.6.2 summary [V] | **Unknown**: decide whether to publish under an individual or organization name | Decide before creating the listing |

## 2. Failures and unknowns to close first

1. **B5**: write the privacy policy and publish it at a stable URL.
2. **A8**: confirm with Apple (or keep the API fully separate) before anything about API sales appears in the app.
3. **E1/C2**: decide whether v1 contains horoscope or birth-chart features; I recommend leaving them out of v1.
4. **B6, B9**: finish the data-flow table and the privacy manifest once the network calls exist.
5. **D2, D3**: pick any scripture or explanatory text only with a licence and a reviewer.
6. **J3**: read the Swiss contract before putting Swiss code into the app, or keep Swiss out of the binary.
7. **I3, L4, L5**: read the three Apple pages I could not read.

## 3. Test plan (how we would run it)

- **Simulator checks (no cost)**: deny location and notifications on first launch; run airplane mode after sync; change the time zone and region; rotate and split on iPad; widget timeline preview; privacy report; 64-notification test.
- **Device checks**: widgets on Home and Lock Screen for several days; Live Activity on devices with and without Dynamic Island; background refresh simulation.
- **Network audit**: capture every request with a proxy; assert no coordinates with three decimals, no advertising domains, no birth data; compare to the privacy label.
- **Subscription checks**: sandbox purchase, trial, upgrade, restore, expiry, refund; entitlement on iPhone and iPad.
- **Content review**: each festival rule and each text item has a source and a named reviewer; a table of tradition differences.
- **Reviewer package**: a notes document stating no login is needed, how the subscription is tested, what the widgets do, that the API is a separate product, and a one-minute video.
- **TestFlight**: internal testers first, then an external group across time zones; ask them to compare against their own family panchang on 10 chosen dates and report differences.
