# Design: a calendar-centred ritual app with an AI Vadhyar

Date: 2026-12-16. Status: **design proposal for Prab to react to. Nothing is decided and nothing is built.** No app code is in this change.

## The idea in one paragraph

The app is built like MyFitnessPal: the **calendar is the home screen**, and every other feature hangs off a day. The panchang (the day's lunar day, star and so on) is not a feature in itself. It is the **input that decides what this person should observe today**: the daily duties, the fast, the ancestor rites, the festival, the teacher's birth-star day. For the rituals that have a procedure, a personalised **AI Vadhyar** (a vadhyar is a family priest) walks the user through it step by step and answers questions that depend on their family lineage and place.

## Reading order

| Doc | Answers | Prab's ask |
|---|---|---|
| [01-product-model.md](01-product-model.md) | How a day's panchang becomes a personal list of observances, the daily log and streaks, how modules plug in | (1) |
| [02-profile-and-genealogy.md](02-profile-and-genealogy.md) | What we store about the user and their family, and how it is kept private | (2) |
| [03-ritual-content-model.md](03-ritual-content-model.md) | The structured, source-cited format for a procedure; who writes and reviews it; versioning | (3) |
| [04-ai-vadhyar.md](04-ai-vadhyar.md) | How the AI Vadhyar is built so that it is useful and does not invent mantras | (4) |
| [05-app-store-and-privacy.md](05-app-store-and-privacy.md) | Apple rules for an AI assistant, religious content, sensitive data, minors | (5) |
| [06-roadmap-risks-decisions.md](06-roadmap-risks-decisions.md) | Phases, risks, and the decision list for Prab | (6) |
| [07-avatar-and-personalization.md](07-avatar-and-personalization.md) | The Vadhyar's face, voice and personalisation (sampradaya, Veda, language, experience level); critique of the Gemini suggestions | Added 2026-12-16 |
| [08-vagdhenu-evaluation.md](08-vagdhenu-evaluation.md) | Can Vāgdhenu and Vāgbodhinī serve the Vadhyar's recitation, scripts and languages, Vedic accents, licences, competitors, scholar checklist | Added 2026-12-16 |
| [09-vedic-chant-audio-options.md](09-vedic-chant-audio-options.md) | Options for correct Vedic chant audio with svara: recordings, archives, datasets, TTS and cloning, pitch scoring, apps, scholar questions | Added 2026-12-16 |
| [10-government-and-academic-vedic-resources.md](10-government-and-academic-vedic-resources.md) | Indian government and academic Vedic resources: terms, experimental projects, scholar and recording partners, shortlist, draft outreach note | Added 2026-12-16 |
| [11-v1-scope-80-percent.md](11-v1-scope-80-percent.md) | Narrow v1 to the 80%: Taittiriya Yajurveda first, SriVaishnava then Tamil Smartha, first rituals, what to cut, revised roadmap and decisions | Added 2026-12-16 |
| [12-animated-sandhyavandanam.md](12-animated-sandhyavandanam.md) | How the avatar teaches sandhyavandanam by animation: sources and where they disagree, worked step list, animation formats, accessibility, scholar sign-off | Added 2026-12-16 |

It builds on what is already in the repository: `docs/ios-monthly-panchang-capabilities.md` (what the month screen shows), `docs/panchangam-source-register.md` (who publishes panchangams), `docs/ephemeris-feasibility-spike.md` and `docs/jpl-backup-engine.md` (the calculation engines), and the open pull request #5 (`docs/ios-app-architecture.md` and `docs/app-store-compliance-checklist.md`). This design reuses that architecture's **day record** (the JSON for one day at one place) as its input.

## Evidence tags used everywhere

- **[V]** I read it on a primary page during this task (Apple's App Review Guidelines, fetched 2026-12-16; the Claude API skill's reference tables, cached 2026-11-03).
- **[U]** From memory or general knowledge, **not verified**. Every statement about Hindu tradition is [U] unless it cites a source, because no scholar has reviewed this design yet. Treat those as hypotheses for a scholar to confirm or correct.
- **[D]** A design choice or proposal of mine, not a fact.
- **[G]** (doc 07 only) A claim from the Gemini material Prab shared; unverified.

## Words you will see

- **Panchang**: the five daily elements: tithi (lunar day), vara (weekday), nakshatra (star the Moon is in), yoga, karana.
- **Nitya karma**: the daily obligatory duties [U]. **Naimittika**: duties triggered by an occasion, such as an eclipse or a death anniversary [U]. **Kamya**: optional, done for a wish [U].
- **Sandhyavandanam**: the daily prayers at dawn, midday and dusk, traditionally by initiated men [U].
- **Tarpanam**: a water offering to ancestors. **Shraddha** (or *thithi* in Tamil homes): the yearly ancestor ritual done on the lunar day of a person's death [U].
- **Gotra, pravara, sutra, shakha, sampradaya**: lineage identifiers, explained in doc 02.
- **Sankalpam**: the opening statement of intent in a ritual, which names the date, place and the performer's lineage [U].
- **Muhurta**: an auspicious time window. **Ekadashi**: the 11th lunar day, a fast. **Amavasya**: new moon day.
- **Thirunakshatram**: the birth-star day of a SriVaishnava teacher (acharya) or a deity's festival star [U].
