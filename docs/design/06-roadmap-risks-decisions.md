# 6. Roadmap, risks and decisions for Prab

> Update 2026-12-16: v1 is being narrowed to the 80% case. See [11-v1-scope-80-percent.md](11-v1-scope-80-percent.md) for the revised roadmap (sandhyavandanam first) and [12-animated-sandhyavandanam.md](12-animated-sandhyavandanam.md). The phase table below is the earlier version.

Tags: [V] verified, [U] unverified, [D] design proposal. No dates: sizes depend on how many scholars you can recruit and which tradition goes first.

## 6.1 Phased roadmap

It fits around the phases in `docs/ios-app-architecture.md` section 7 (engine service, calendar logic, app v1, MCP and API, on-device core).

| Phase | Goal | Delivers | AI? | Gate to move on |
|---|---|---|---|---|
| **0. Decide and recruit** | Fix the first tradition and find the first scholar | Decisions below; a scholar who will author and review 2 to 3 rituals; legal entity question settled | No | Scholar agrees the schema (doc 03) works on one ritual |
| **1. Calendar core (architecture phases 1 to 3)** | A useful panchang app | Service, day record, month grid, Vedic clock, widgets, notifications, subscription | No | The engine's rule data is validated for the first tradition |
| **2. Observance resolver and profile** | "What should I do today" | Resolver, rule packs for nitya, vratas, Amavasya, festivals; profile and ancestors with tithi conversion; daily log and rhythm view | No | Resolver agrees with a published almanac for a year in 3 cities for the first tradition |
| **3. Ritual library and guided mode (deterministic), SriVaishnava wave 1** | Walk through a ritual | Ritual schema, content pipeline, 5 to 10 reviewed rituals, mantra cards with audio, sankalpam renderer, voice commands, offline | **No AI yet** | Scholars approve rendering of the sankalpam for real profiles |
| **4. AI Vadhyar v1 (Ask and explain)** | Questions with citations and a presence | Experience-level pacing, recitation audio sets and (voice or abstract) avatar from doc 07; server orchestrator, retrieval, tools, consent screen, report control, evaluation harness | Yes | Gold-set gates (doc 04 4.9) pass for each covered ritual |
| **5. Personalised Plan and ancestors depth** | "Prepare me for my father's Shraddha" | Plan mode, checklist, Mahalaya, family overrides, household export | Yes | Scholar sign-off on the plan outputs |
| **6. Second tradition and reach** | Tamil Smartha wave 2 (decided sequence), then more | Tamil Smartha rule packs, rituals, audio, avatar art and eval set; then other sutras, other sutras, Tamil and Hindi, life-event muhurta planner, family sharing, optional human-scholar escalation | Yes | Each new tradition has its own scholar set and eval |
| **7. Service for your other apps** | MCP and API | Expose calendar and observance tools via MCP and API (architecture phase 4); a Vadhyar API is a separate decision because of liability and cost | Maybe | Separate billing, and the rules in `docs/ios-app-architecture.md` section 5 |

Why AI comes after guided mode [D]: guided mode is the value that does not depend on a model being correct, and it produces the structured, reviewed content the AI needs to be grounded. If you build the AI first, it has nothing safe to ground on. Phase 4 can be pulled earlier only if a scholar-reviewed corpus exists.

## 6.2 Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Scholar content takes much longer and costs more than engineering, now for two traditions in sequence | High | High | Pilot 2 to 3 rituals in SriVaishnava first; pay scholars; size the library from the pilot (doc 03 3.9); start Tamil Smartha only after the SriVaishnava pipeline works; reuse shared content (nitya, Amavasya tarpanam steps) with variants rather than rewriting |
| R2a | Recording volume, scholar availability and rights for the scholar-recorded-only mantra policy (doc 07 7.16) | High | High | Audio-coverage report per ritual; start with the first 3 rituals; text-only slots; rights register |
| R2 | A wrong mantra or procedure reaches users | Medium | Very high (trust and religious harm) | Store-only mantras, hashes, validator, two-reviewer rule, "report a problem", fast withdrawal |
| R3 | Sources disagree and users feel the app took sides | High | Medium | Show both, label authority, user-selectable tradition, family override |
| R4 | Apple review: third-party AI consent, religion content, 1.2 for AI chat, developer entity | Medium | High (delay) | Section 5.7 checklist; submit under a company |
| R5 | Privacy breach of family and religious data | Low | Very high | Local-first, minimal context card, no names to the AI, no logs |
| R6 | Privacy law gap (GDPR special category, India, US states) | Medium | High | Lawyer review before launch; consent design in doc 02 and 05 |
| R7 | AI cost exceeds subscription revenue | Medium | Medium | Model sweep, caching, router, usage limits; arithmetic in doc 04 4.11 must be replaced by measurement |
| R8 | The AI is seen as disrespectful or "replacing the priest" | Medium | Medium to high | Naming, labelling, tone review by scholars, referral to priests |
| R9 | Rule engine edge cases (adhika, kshaya, vriddhi, tradition overrides) wrong | Medium | High | Golden files, almanac comparison, scholar rule review (architecture section 6) |
| R10 | Ancestor tithi conversion wrong | Medium | High | Show and confirm with the user; allow direct tithi entry |
| R11 | Model or API changes (deprecations, behaviour, pricing) | High over years | Medium | Model-agnostic orchestrator, eval re-run on any change, pin model versions |
| R12 | Licensing of texts and audio | Medium | Medium | Rights register, public-domain or commissioned content only |
| R13 | Single-person bottleneck (no scholars or engineers to review) | Medium | High | Decide staffing early (decision 5) |
| R14 | Everything tagged [U] in these docs is wrong | Medium | Varies | A scholar reads docs 01 to 03 first and corrects them before build |
| R15 | An illustrated avatar with sacred marks is judged disrespectful or wrong, discloses belief in a widget, or art and scholar review delay the avatar | Medium | Medium to high | Doc 07 section 7.15 conditions: scholar-approved art per tradition, app-only avatar, voice-only opt-out, tradition-by-tradition release, fallback to the neutral avatar |

## 6.3 Decisions for Prab

Recommended answers are in **bold** where I have one.

1. **First tradition and sampradaya**: **decided by Prab on 2026-12-16: both, in sequence. SriVaishnava first (the stated focus), then Tamil Smartha.** SriVaishnava Vadakalai and Thenkalai are sub-traditions inside the first wave; Prab also decided (2026-12-16) to ask Vadakalai or Thenkalai at onboarding (doc 07 7.18), so Thenkalai users will arrive in wave 1; whether Thenkalai content is ready in wave 1 or follows is still open, to settle with the first scholar. This sets the first rule packs and rituals. **Effect: scholar review roughly doubles** over a single tradition (a second scholar or a scholar qualified in both, a second set of variants, audio, artwork and eval sets), and the second wave must not slow the first.
2. **Who are the scholars?** Do you have, or can you recruit, 1 to 2 qualified people to author and review, paid or volunteer? Without this, phases 3 and 4 do not start. **Recruit one for the pilot before any build**.
3. **Authority when sources disagree**: a named mutt or almanac (for example the Ahobila Mutt calculator for Ekadashi, `docs/ios-app-architecture.md` section 6.2) or Drik Panchang, with the user able to switch? **Named mutt authority for your sampradaya, switchable**.
4. **Naming**: "AI Vadhyar", "Vadhyar assistant", or something else? **Include "AI" in the visible label** and avoid implying a human or a divine authority.
5. **Staffing**: who builds the content pipeline and runs the scholar review? Solo, hired editor, or a partnership with a mutt or institution?
6. **Scope of the AI's answers on eligibility** (who may perform what): show source statements and refer, or avoid the topic? **Show cited statements and refer to a priest, never rule**.
7. **AI consent model**: opt-in per category (recommended) or all-or-nothing? **Per category**.
8. **AI provider data terms**: are you comfortable sending de-named, role-labelled context to a third-party AI provider, with consent? If no, phase 4 becomes on-device only and much weaker.
9. **Model selection**: decide by the scholar evaluation (Sonnet 5.5 versus Opus 5.5 with a Haiku 5.5 router are the starting candidates, doc 04 4.11). **Decide after the pilot eval, not now**.
10. **Pricing shape**: is the AI part of the main subscription, a higher tier, or a limited number of questions per month? Needs measured token costs first.
11. **Publisher**: individual or company developer account, given 5.1.1(ix) [V] and the sensitivity of the data? **Company**.
12. **Languages for the Vadhyar and content**: English, Tamil, Sanskrit script, Hindi, Telugu? Sets the content cost.
13. **Voice**: **decided by Prab on 2026-12-16: scholar-recorded mantras only**; the AI voice speaks guidance and explanations, never mantras (doc 07 section 7.16). Open follow-up: whether the personalised sankalpam may use recorded fixed segments with text-only slots, or needs a recording for every slot value. Who records is still open.
14. **Human escalation**: do you want a "send this to a scholar" path eventually? That is a service with response times and liability.
15. **Open or closed repo for content**: scholars may want credit and a say over reuse; the licence choice (open data, closed, attribution) affects partnerships and the Swiss AGPL question already raised in PR #5.
16. **Kids and families**: confirm that v1 is adult-only with parent-entered child records, no child accounts.
17. **Whether to include horoscope or muhurta advice** in v1 given the App Store 4.3(b) risk (PR #5 decision 12). **Leave out of v1**.
18. **Avatar default** (doc 07 sections 7.10 and 7.15): **decided by Prab on 2026-12-16: illustrated vadhyar, tilaka per sampradaya**, with scholar-approved artwork per tradition, the respect safeguards in 7.15, and a voice-only opt-out. (My earlier recommendation was voice or abstract by default; Prab chose the illustrated option.)
19. **Community words in onboarding**: **decided by Prab on 2026-12-16: both, sampradaya first.** Onboarding leads with sampradaya names (Smartha, SriVaishnava, Madhwa) and shows the familiar community name (Iyer, Iyengar) as a secondary hint only (doc 07 section 7.17). **A scholar reviews the exact wording** of all labels and hints in every language.
20. **First tradition scope for the personalisation layer**: follows decision 1: SriVaishnava first, then Tamil Smartha. Madhwa and regional Smartha traditions from the Gemini material are later waves.
21. **Sub-sect question**: **decided by Prab on 2026-12-16: ask Vadakalai or Thenkalai at onboarding for SriVaishnava users**, with "I'm not sure" so it never blocks setup (doc 07 section 7.18).

## 6.4 What I recommend doing next, in order

1. Read the docs and mark anything that looks wrong as a family or tradition correction. Your corrections to the [U] statements are the most valuable input now.
2. Answer decisions 1, 2, 3 and 11, which gate everything else.
3. Run a **one-week content pilot** with one scholar on one ritual (Amavasya tarpanam or Ekadashi, whichever is easier to source): schema, authoring time, review time.
4. In parallel, keep the engine and architecture work (PR #5 phases 1 to 3) going, because the calendar has value without the AI.
5. Only then build the AI service against the reviewed pilot content and run the first small scholar evaluation.

## 6.5 What this design did not check

- No scholar has seen it. All tradition statements are [U].
- No code was written and no model was called; the cost numbers are arithmetic from a cached price table.
- I did not read Anthropic's usage policy, retention and training terms, Apple's age-rating questionnaire, or Apple's on-device model framework documentation.
- Legal points are listed, not analysed.
