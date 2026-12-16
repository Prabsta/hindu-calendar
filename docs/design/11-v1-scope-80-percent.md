# 11. Version 1 scope: serve the 80%, defer the rest

Date: 2026-12-16. Status: **proposal for Prab. Nothing is decided and nothing is built.**
Tags: [V] verified on a page I read, [U] unverified (general knowledge, a scholar must confirm), [D] my design proposal, [A] an assumption we should test.

Prab's direction: remove complications, serve the 80% of users instead of the 100%, focus on the traditional Rig and Yajur Veda with an AI Vadhyar, and teach a beginner to perform sandhyavandanam with animation (doc 12).

## 11.1 The short version

1. **Veda first: Krishna Yajurveda, Taittiriya shakha** [A]. This is the one set of mantras and procedures to get right first.
2. **Sampradaya first: SriVaishnava, then Tamil Smartha** (Prab's earlier decision, unchanged). The two share the Taittiriya sandhya core and differ mostly in wording of the sankalpam and a few omitted verses, per one source I read (11.3).
3. **Rig Veda: defer to a "wave 1b"**, only once a Rig scholar is found. The text of sandhya differs between the Vedas [V: srimatham pamphlet], so Rig is a second content set, not a variant.
4. **Rituals first: sandhyavandanam (morning, midday, evening), then Amavasya tarpanam, then Ekadashi.** Everything else waits.
5. **The AI Vadhyar in v1 explains and answers; it does not decide the procedure.** The step lists are written by a scholar. The avatar demonstrates them (doc 12).
6. **"Vagdhenu" does not meet the need, even for Rig and Yajur.** Doc 08: its authors state "No Vedic svaras". Mantras are scholar recordings only (Prab decided this already). The AI voice speaks guidance only.

## 11.2 What data supports "80%"? Honest answer: none that I verified

I did not find, and did not verify, any survey of how many Tamil SriVaishnava and Smartha families follow which Veda, shakha or sutra. So the 80% figure is **an assumption [A]**, not a finding. Reasons it is plausible, all [U]:

- Tamil-speaking SriVaishnava and Smartha households are largely Yajurvedi, mostly Taittiriya (Krishna Yajurveda), with minorities who follow Rig or Sama [U]. Prab's own direction (Rig and Yajur) points the same way.
- The srimatham pamphlet says the Krishna Yajur sandhya "is basically the same for all those who follow the Krishna Yajur Veda, be they Vaishnavas, Smartas or Shaivas", with the main difference in the sankalpam [V that the pamphlet says it; it is one author's statement, not a survey].

Why the number may be wrong:

- "80% of whom"? If the target is Tamil SriVaishnava and Smartha households, Taittiriya may cover most. If users include Telugu, Kannada, Marathi, North Indian or Madhwa families, it will not.
- Within Taittiriya there are several sutras (Apastamba, Baudhayana, Hiranyakesi are the ones I know of [U]) and family practices differ even inside one sutra. One source, Hinduism Today, shows a family choosing 108, 64 and 32 japa counts for the three sandhyas [V that this one family does it].

**How to validate cheaply [D]:**

| Test | Who | Result |
|---|---|---|
| Ask the first scholar and 2 or 3 more: "of Tamil SriVaishnava and Smartha families you serve, what share follow Taittiriya, which sutra?" | Scholars | A range with named sources |
| Put "Veda, shakha, sutra" as optional questions on a waitlist page (with "I don't know") | Prab's network | Real counts, with the bias that it is Prab's circle |
| Count "I don't know" answers | Waitlist | If many do not know, the app must help them find out (doc 07 7.4) |
| Review after the first 200 onboardings | App | Decide wave 1b |

Treat 80% as a **hypothesis to test before committing to deferring Rig**, not as settled.

## 11.3 What is in and out of v1

### Veda, shakha, sutra, sampradaya

| Item | v1 | Later | Note |
|---|---|---|---|
| Krishna Yajurveda, Taittiriya | **In** | | Core content |
| Sutra | **In: one sutra chosen by the first scholar** (Apastamba is my guess [U]) | Baudhayana and others as variants | Ask the scholar which sutra the SriVaishnava and Smartha families you target actually follow |
| Rig Veda (Asvalayana, Sankhayana [U]) | | **Wave 1b**, needs a Rig scholar | Separate text and audio set |
| Sama, Atharva, Shukla Yajur (Madhyandina, Kanva) | | Deferred | srimatham gives a Shukla Yajur form too [V], but it is a different content set |
| SriVaishnava (Vadakalai, Thenkalai) | **In** | | Prab: ask at onboarding; "I'm not sure" allowed |
| Tamil Smartha | **In, second** | | After the SriVaishnava pipeline works |
| Madhwa, Shaiva, regional Smartha, other | | Deferred | Doc 07 7.14 |

### Rituals (in order)

1. **Sandhyavandanam, morning, midday, evening** (doc 12). Highest frequency, daily, single biggest learning need.
2. **Amavasya tarpanam** (monthly).
3. **Ekadashi vrata and parana** (twice a month; mostly calendar logic and a short checklist).
4. Then, in order, from doc 03 3.8: Thiruvaradhanam, annual thithi, Mahalaya, Thirunakshatram, Janmashtami and Deepavali pooja. **Deferred.** Annual thithi is the highest-consequence ritual and the one most likely to need a human priest; leave it for after trust is built [D].

### Cut from the profile for v1 [D]

Keep: place, sampradaya, sub-tradition, experience level, language and script, Veda/shakha/sutra (optional), gotra (optional).

| Cut or postpone | Why |
|---|---|
| Full family graph, ancestors, death dates, tithi conversion (doc 02) | Needed only by thithi and tarpanam of named ancestors. Amavasya tarpanam can use "father / grandfather / mother's side" slots without a graph [D] |
| Pravara lookup from gotra | Wrong values are costly; ask user to enter or skip [D] |
| Mutt or guru lineage field | Not needed until a mutt is the authority (decision 3) |
| Spouse, adoption, multiple lineages | Real, but a v2 topic; the sankalpam for sandhya uses the performer's own gotra only (Wikipedia, abhivadanam) [V] |
| Horoscope, muhurta (decision 17) | Already out |
| Streaks, gamification | Already out |

Sandhyavandanam itself needs: **sampradaya, sub-tradition, Veda, shakha, sutra, gotra, pravara (for abhivadanam), the family's japa count, place (for sunrise-based timing).** All optional; the app says what it cannot show without them.

### Avatar and content pipeline

- **Avatar:** one illustrated avatar per sampradaya, scholar-approved (decided). v1 ships with **SriVaishnava art first, Smartha second**; hand and body poses in doc 12 are the main art cost. Others use the neutral avatar (doc 07).
- **Pipeline:** scholar writes the step list and records the mantras; a second scholar reviews (two-reviewer rule, doc 03). **New in v1:** each step also carries an *action script* (what the hands do, which direction, how many times) that the scholar signs off on (doc 12 section 12.4). The pose art is drawn from that script, then the scholar reviews the art, then the recording is paired to the step.
- **AI:** guided mode before AI (decided). For v1 the AI answers questions about the step the user is on, with citations to the reviewed content, and never writes or voices a mantra.

## 11.4 Revised roadmap

Replaces the phase table in doc 06 for planning. Gates are unchanged unless noted. No dates.

| Phase | Goal | Gate |
|---|---|---|
| 0. Decide and recruit | Answer decisions 11.6. Find one Taittiriya scholar (author and reciter) and ideally one more reviewer | Scholar agrees the sandhya step list (doc 12 12.3) is the right shape |
| 1. Calendar core | Panchang, sunrise, widgets (architecture phases 1 to 3) | Engine validated for the first tradition |
| 2. **Sandhyavandanam pilot** (new first content) | One sandhya (morning), SriVaishnava, text plus recorded audio plus illustrated step cards, **no animation yet** | Scholar approves the step list and recordings; 5 beginners can follow it |
| 3. **Animated walkthrough** | Avatar demonstrates each step (doc 12) for the pilot ritual | Scholar approves every pose and count; accessibility pass |
| 4. Midday and evening sandhya, Smartha variant | Reuse the shared steps, add variants | Second sampradaya reviewed |
| 5. Amavasya tarpanam, Ekadashi | The calendar-driven rituals | Resolver agrees with a published almanac |
| 6. AI Vadhyar v1 (explain and answer) | Grounded in reviewed sandhya, tarpanam, Ekadashi content | Gold-set gates (doc 04) |
| 7. Wave 1b: Rig; later: thithi, family graph, other traditions, MCP and API | | Separate scholars and evals |

Differences from doc 06: sandhyavandanam becomes the first ritual (it was one of ten); the profile and ancestor work (old phase 5) moves later; Rig is its own wave.

## 11.5 Risks specific to narrowing

| Risk | Mitigation |
|---|---|
| The 80% is really 50% and the app feels wrong to many families | Make onboarding say plainly "this version covers Krishna Yajurveda, Taittiriya", show "not yet supported" instead of a wrong default, and collect the choices |
| One scholar's version is taken as "the" version | Label whose version it is; keep a "my family does it differently" override (doc 03 variants) |
| Sandhyavandanam is restricted by initiation in many traditions (12.9) | Ask the scholar and Prab how the app presents it; app does not infer eligibility |
| Rig users feel excluded | Waitlist with email by shakha, scholar search |

## 11.6 Decisions for Prab

1. **Veda order: decided by Prab on 2026-12-16: Taittiriya Krishna Yajurveda first, Rig as wave 1b after a Rig scholar is found.** (The alternative, both at once, would roughly double scholar work.)
2. **Sutra for v1:** let the first scholar choose; my guess is Apastamba [U].
3. **First ritual:** sandhyavandanam, morning first. **Recommended.**
4. **Defer thithi and the family graph** until after the three first rituals. **Recommended.**
5. **Validate the 80%** with scholars and a waitlist question before locking the deferral of Rig.
6. Decisions about the sandhya animation are in doc 12 section 12.10.

## 11.7 What this doc did not check

- No population data on Veda, shakha or sutra shares.
- No scholar has reviewed any tradition statement.
- I read parts of Wikipedia (secondary, flagged by its own maintainers as containing excessive detail and uncited religious texts), a Hinduism Today article, and the first 8 of 29 pages of one pamphlet (srimatham.com, Pandit Sri Rama, 2015).

Sources: [Wikipedia: Sandhyavandanam](https://en.wikipedia.org/wiki/Sandhyavandanam); [Hinduism Today, Performing Sandhya Vandanam (2022)](https://www.hinduismtoday.com/magazine/apr-may-jun-2022/performing-sandhya-vandanam/); [srimatham.com pamphlet](http://www.srimatham.com/uploads/5/5/4/9/5549439/sandhya.pdf).
