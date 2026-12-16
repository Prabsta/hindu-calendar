# 1. Product model: the calendar is the core

Tags: [V] verified, [U] unverified from memory, [D] design proposal. See `README.md`.

## 1.1 The MyFitnessPal analogy, made precise

MyFitnessPal has one spine, the **daily diary**, and everything (foods, exercise, goals, recipes) exists to fill or explain a day. We copy that shape [D]:

| MyFitnessPal | This app |
|---|---|
| Diary for a date | **Day view** for a date and a place: panchang plus *your* obligations for that day |
| Calorie goal that adapts to you | **Observance list that adapts to you**: your sampradaya, your ancestors' tithis, your location |
| Quick add, saved meals | **Quick log** of a ritual done, saved **variants** of a ritual (your family's own way) |
| Nutrition detail behind each food | **Why is this on my day?** page: the rule, the source, the panchang values that triggered it |
| Weekly and monthly trends | **Rhythm view**: what you observed this month, quietly |
| Recipes and database | **Ritual library** (doc 03) and **AI Vadhyar** (doc 04) |

Month grid and Vedic clock from `docs/ios-monthly-panchang-capabilities.md` stay as the calendar surfaces. The new thing is the layer **between panchang and screen**: the observance resolver.

## 1.2 How a panchang day becomes a personal list

```
 day record (panchang for place+date)      user profile (doc 02)
          │                                        │
          └──────────────┬─────────────────────────┘
                         ▼
              OBSERVANCE RESOLVER  ◄── rule packs from modules (1.4)
                         │
                         ▼
        ordered list of Obligations for the day, each with:
        kind, window (start/end), why, source, status, ritual id (doc 03)
```

The resolver is a pure function: `(day record, profile, rule packs) -> obligations`. No network and no AI. That makes it testable and keeps the AI out of the question "what is today's observance". This is deliberate: a wrong date for a Shraddha is worse than a wrong answer in a chat [D].

An **Obligation** is a small record [D]:

```json
{
  "id": "2027-01-12/ekadashi-fast",
  "kind": "naimittika",
  "title": {"en": "Ekadashi fast"},
  "window": {"from": "2027-01-12T07:35:00-05:00", "to": "2027-01-13T07:36:00-05:00"},
  "why": {"rule": "ekadashi-fast", "panchang": "Shukla Ekadashi at sunrise", "tradition": "srivaishnava-vadakalai", "source": "register#..."},
  "follows_up": [{"kind": "parana", "window": ["...", "..."]}],
  "ritual": "ritual:ekadashi-vrata@2",
  "personal_for": ["self"],
  "confidence": "rule-confirmed | rule-disputed"
}
```

`confidence: rule-disputed` is how the app shows that two authorities differ (see doc 04 section 4.7 and `docs/ios-app-architecture.md` section 6.2). It never hides a disagreement.

## 1.3 The kinds of observance the calendar must produce

Classification of kinds is from the dharmashastra tradition [U]; the example rules are the user's list from the coordinator's brief. Every rule below needs a named source and a scholar's confirmation before release (doc 03).

| Kind | Examples | Panchang trigger | Personal input needed |
|---|---|---|---|
| **Nitya** (daily) | Sandhyavandanam (three times a day), Brahma Muhurta rising, daily home worship (Thiruvaradhanam in SriVaishnava homes [U]), Gayatri japa | Sunrise, midday, sunset windows from the day record | Whether the user is initiated and which routines their family keeps |
| **Tithi vrata** (fasts) | Ekadashi, Pradosham, Sankashti Chaturthi, Purnima, Shashti | Tithi at a defined time of day (rules in `docs/ios-app-architecture.md` 6.2) | Sampradaya (the Ekadashi rule differs) |
| **Amavasya** | Amavasya tarpanam (water offering to ancestors on new moon day [U]) | Tithi 30 / Amavasya at the right window | Ancestor line, gotra, sutra |
| **Ancestor rites** | Annual Shraddha / "thithi" on the lunar day of each ancestor's death; Mahalaya Paksha rites; tarpanam on Sankranti and eclipses [U] | The death tithi plus lunar month, **mapped to the current year** (the date moves yearly) | Each ancestor's death date, converted to lunar month and tithi |
| **Monthly and annual festivals** | Ugadi, Rama Navami, Janmashtami, Vinayaka Chaturthi, Navaratri, Deepavali, Pongal, Vaikuntha Ekadashi | Lunar or solar month plus tithi or star | Tradition, region, Amanta or Purnimanta setting |
| **Thirunakshatram** | Birth-star day of acharyas such as Ramanuja and Vedanta Desika [U]; deity star days | Solar or Tamil month plus nakshatra | Sampradaya (Vadakalai vs Thenkalai keep different sets [U]) |
| **Life-event rituals** | Namakarana, Annaprashana, Upanayanam, Vivaha, Griha pravesha, Sashtiabdapurti (60th birthday), Seemantham [U] | **Chosen by the user**, then the app finds muhurtas | Family details; this is a *planner*, not a daily list |
| **Personal anniversaries** | Birth-star birthday (janma nakshatra), wedding anniversary by tithi [U] | Nakshatra or tithi of the original event | Birth and marriage details (doc 02) |

Life-event rituals are different in shape: they are not triggered by the calendar, the user triggers them and the calendar **proposes dates**. Treat them as a "Plan an event" flow that reuses the muhurta windows from the engine, not as daily obligations [D].

### The tricky one: ancestor tithis

A Shraddha falls on the **lunar** day of death, so the Gregorian date changes every year and the tithi can fall on two civil days or be skipped (see the vriddhi and kshaya cases in `docs/ios-app-architecture.md` 6.2). The resolver therefore needs, per ancestor, the **lunar month and tithi of death** stored, not just the death date. At entry time the app converts the civil death date and place into lunar month, paksha and tithi using the engine, shows it back ("Krishna Dashami of Margashirsha") and lets the user or their family priest **correct** it. Many families already know their tithi from the family priest or an almanac, so the user can enter the tithi directly [D]. Also note: rules on which of two eligible days to pick are tradition-specific and the app must show its source [U].

## 1.4 Modules plug into the calendar

A **module** adds observances without touching the core [D]. Each module ships:

1. **Rule pack**: declarative festival or vrata rules (data, no code; Apple 2.5.2 forbids downloading code that changes features [V, see doc 05]).
2. **Ritual content** (doc 03) for the obligations it produces, optional.
3. **Log types** and a **detail screen**, optional.
4. **Profile requirements**: which profile fields it needs (for example Pitru needs ancestors).

| Module | Contents | Needs |
|---|---|---|
| Core panchang | Day record, month grid, Vedic clock | Place |
| Nitya | Sandhya windows, daily worship reminders | Sampradaya, initiation flag |
| Vratas | Ekadashi, Pradosham, Sankashti, Purnima | Sampradaya |
| Pitru | Amavasya tarpanam, annual Shraddha, Mahalaya | Ancestors, gotra, sutra |
| Festivals | Annual festival rules with tradition overrides | Tradition, region |
| Acharya days | Thirunakshatrams | Sampradaya (SriVaishnava first) |
| Samskaras | Life-event planner and rituals | Family |
| AI Vadhyar | Guided mode and Q&A over any ritual | Profile consent (doc 04, 05) |

Modules can be **switched on in onboarding**, so a Smarta user never sees Thirunakshatram clutter. Entitlements (free versus subscribed) attach to modules and features, via StoreKit (`docs/ios-app-architecture.md` section 5). Module boundaries map onto a Swift package per module [D].

## 1.5 The daily log and "rhythm" (streaks without gamifying the sacred)

### What the log is

Each obligation can be marked, in one tap, with a **status** [D]:

- **Done**, **Done in part** (for example only two of three sandhyas), **Deferred** (will do later today or at the next window), **Not observed**, **Not applicable today**.
- "Not applicable" has an **optional, never-required reason** list: travelling, unwell, in a period of ritual impurity (sutakam after a birth or death in the family [U]), a family-specific reason. The app must not ask why unless the user chooses to say. Treat it as private health and family data (doc 02).
- Optional note, optional "performed with: [family member]".

All log entries are stored on the device by default and are never shown to other users (doc 02).

### The rhythm view

Show **what happened**, not a score [D]:

- Month view with a small mark on each day observed, quietly. Counts like "Ekadashi observed 17 of the last 24" as a plain fact.
- **Continuity**, not a streak counter: "You have kept your morning sandhya for 12 days" appears only as a calm line in the rhythm view. No flame icons, no loss messaging ("you will lose your streak!"), no push notification that uses streak loss as the hook.

### Rules to avoid gamifying the sacred [D]

1. No points, levels, badges, leaderboards, rewards, or sharing cards for ritual completion.
2. No social comparison. No "friends who did this today".
3. No loss aversion language and no streak-recovery purchases.
4. **A missed day carries no penalty and the app says nothing about it.** Restart is silent.
5. Pausing is first-class: the user can pause nitya reminders for a period (illness, sutakam, travel) with no reminders and no summary shaming.
6. Notifications describe the observance, not the user's record: "Ekadashi tomorrow, parana after 07:41", never "Do not break your streak".
7. Lifetime counters, if any (japa count a user chooses to track), are the user's own tool and opt-in.

Whether Apple has any rule against this is moot; the reasons are product ethics and trust. Apple does restrict manipulative patterns on permissions (5.1.1(iv) [V]) and requires that paid functionality not depend on data consent (5.1.1(ii) [V]), so a streak-driven paywall would also be a review risk.

## 1.6 Screens (sketch)

1. **Today**: panchang header (tithi, nakshatra, the Vedic clock), then the list of today's obligations with time windows, one-tap done, and "Open guide" where a ritual exists.
2. **Calendar**: month grid with markers per obligation kind; iPad split view (month left, day right).
3. **Day detail**: panchang, windows, obligations, "why is this here?" for each.
4. **Rituals**: library, search, family variants.
5. **Family**: ancestors and their tithis, gotra and pravara card (doc 02).
6. **Vadhyar**: a button on every ritual and on the day screen, plus a chat tab for questions (doc 04).
7. **Rhythm**: the quiet month view.

## 1.7 What this asks of the panchang engine

Mostly already there. New needs: (a) civil date to (lunar month, paksha, tithi) conversion for any year, including adhika months (`docs/ios-app-architecture.md` 6.3); (b) kala windows (aparahna, pradosha, nishita) as named windows in the day record; (c) solar-month and nakshatra rules for Tamil and SriVaishnava observances; (d) a "next N occurrences of this tithi" query for planning. All are data and code the engine plan already lists as phase 2.
