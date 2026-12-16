# 5. App Store and privacy implications of an AI assistant

Tags: [V] verified, [U] unverified, [D] design proposal. This extends `docs/app-store-compliance-checklist.md` (PR #5), which covers the calendar app. This is not legal advice.

## 5.1 What I read

Apple's App Review Guidelines page, fetched 2026-12-16 from `developer.apple.com/app-store/review/guidelines/` as the full page (about 100,000 characters of text) [V]. Sections read in full for this document: 1.1, 1.2, 1.3, 2.3.6, 2.3.8, 3.1.1 to 3.1.3 (headings and the parts quoted before), 4.7, 5.1.1, 5.1.2, 5.1.4.

**Not read or not available to me**: Apple's age-rating questionnaire and the current age-rating tiers, Apple's App Privacy details page for AI-specific guidance, any Apple page on its own on-device Foundation Models framework, the App Review Guidelines' history of AI-specific changes, and the Anthropic usage policy and data terms. Anything about those is [U].

## 5.2 Rules that bite an AI assistant

| # | Guideline text (as fetched) | Effect on this design |
|---|---|---|
| 1 | **5.1.2(i)**: "You must clearly disclose where personal data will be shared with third parties, including with third-party AI, and obtain explicit permission before doing so." [V] | The Vadhyar sends profile-derived data and user questions to our server and on to an AI provider. This is **third-party AI sharing**. We need a specific consent screen before first use, naming the AI provider, the data categories, and purpose. The consent must be explicit and revocable. Consent cannot be bundled into a general terms acceptance |
| 2 | **5.1.1(i)**: privacy policy link in App Store Connect and in the app; must identify what is collected, how, all uses, whether third parties get it with equal protection, retention and deletion, and how to revoke consent [V] | The policy names the AI provider as a recipient, states whether messages are retained and for how long, and how to delete. Must be written before submission (checklist B5 already fails until written) |
| 3 | **5.1.1(ii)**: user consent for collection of user or usage data; withdrawal must be easy; "paid functionality must not be dependent on or require a user to grant access to this data" [V] | A subscriber who refuses AI data sharing keeps the paid calendar and deterministic guided mode. Only Ask mode (which needs the model) turns off. Do not make the subscription conditional on consent |
| 4 | **5.1.1(iii)**: data minimisation, "only collect and use data that is required to accomplish the relevant task" [V] | The context card design in doc 04 section 4.6 |
| 5 | **5.1.1(v)**: no login if there are no significant account features; account deletion in-app if accounts exist [V] | No accounts at launch. If AI usage limits require identity, use an App Store transaction proof or an anonymous device-bound token, not a login [D] |
| 6 | **5.1.1(viii)**: apps that "compile personal information from any source that is not directly from the user or without the user's explicit consent, even public databases, are not permitted" [V] | Do not import relatives from Contacts, Photos or public genealogy sites. The user types their own family data |
| 7 | **5.1.1(ix)**: apps in "highly regulated fields ... or that require sensitive user information should be submitted by a legal entity ... and not by an individual developer" [V] | The text lists banking, healthcare, gambling and similar, then says "or that require sensitive user information". Genealogy with religious details may count. **Decision for Prab**: publish under a company account (doc 06) to be safe. I cannot say how App Review would apply it |
| 8 | **1.1.5**: "Inflammatory religious commentary or inaccurate or misleading quotations of religious texts." [V] | A direct hit on the AI risk of misquoting scripture. The mantra and citation design in docs 03 and 04 exists to meet this. Keep evidence (the eval results) to show a reviewer if asked [D] |
| 9 | **1.1.1**: defamatory, discriminatory or mean-spirited content "including references or commentary about religion" [V] | The assistant must be neutral between sampradayas and between Vadakalai and Thenkalai. Add this to the evaluation set |
| 10 | **1.1.6**: "False information and features" (the checklist quotes that "for entertainment purposes" does not overcome it) [V in `docs/app-store-compliance-checklist.md` E2] | No predictions or guarantees from the assistant |
| 11 | **1.2** (user-generated content): "Apps that enable users to create, generate, upload, share, or otherwise contribute content ... This includes social media, user-generated content platforms, and AI content creation apps." Required: a method for filtering objectionable material, a mechanism to report offensive content with timely responses, the ability to block abusive users, published contact information [V] | A chat assistant that generates text for users arguably falls under "AI content creation apps". It is unclear whether a Q&A assistant counts; the safe reading is to **comply**: output filtering (doc 04 section 4.5 and 4.8), a **Report this answer** control on every AI message, a support contact in the app, and a response process. Blocking abusive users matters less (no user-to-user content) [D] |
| 12 | **1.3 and 5.1.4** Kids: Kids Category apps may not send personally identifiable information to third parties and should have no third-party analytics or advertising; apps that collect, transmit or have capability to share personal information from a minor "must include a privacy policy and must comply with all applicable children's privacy statutes"; birthdate and parental contact may be asked only to comply with those statutes [V] | We are **not** a Kids Category app and must not use "For Kids" wording in metadata (2.3.8 [V]). But **minors will use it** (a family app) and children's data will be in family records. See 5.5 |
| 13 | **2.3.6**: answer the age rating questions honestly [V] | Choose the rating after the AI chat exists. Unfiltered AI chat typically raises the rating [U, verify against Apple's current questionnaire] |
| 14 | **4.7**: mini apps, chatbots, plug-ins "not embedded in the binary" [V] | This concerns software offered inside an app (for example third-party chatbots). Our AI is a feature of our app, so 4.7 does not apply. Do not offer a "bring your own bot" feature [D] |
| 15 | **2.5.2**: apps may not download code that changes features [V, per checklist C6] | Ritual content, rules and templates are data. Do not ship downloadable scripts or a downloadable prompt that changes app functionality beyond data. Prompts live on our server, outside the app binary [D] |
| 16 | **3.1.1**: features and subscriptions that unlock functionality use in-app purchase [V, per architecture doc section 5] | AI access sold as a premium feature goes through StoreKit. Usage-based "credits" for AI must also be in-app purchases [U, check 3.1.1 text for consumables before designing credits] |
| 17 | **Privacy "nutrition label"** (App Privacy details) must list data collected by us and partners [V per checklist B6] | Declare user content sent to the AI provider, and how it is used. Whether it counts as "collected" under Apple's definition depends on retention beyond real-time servicing [V per checklist B6 definition]. A server that forwards and does not retain may argue not collected; the provider's retention matters [U] |

## 5.3 Religious content

- Apple has no special religion category in the parts I read; the relevant lines are 1.1 (offensive and insensitive content), 1.1.1 and 1.1.5 [V]. Practical risk is a reviewer or user reporting a **misquoted text** or a **perceived slur**. The answer is the scholar-reviewed content pipeline (doc 03) and the evaluation (doc 04).
- Descriptions, screenshots and keywords must not make claims such as "authentic" or "approved by" unless a named scholar or institution has agreed in writing (2.3.1 on accuracy of metadata [V per checklist C7]) [D].
- Do not use a deity image or a mutt's name or logo without written permission (4.1 and 5.2 on third-party IP; 5.2 was only partly read [V per checklist D3]).
- Avoid "Drik", "Panchang.org" or other brands in names (checklist C10).
- Astrology adjacent features: see checklist E1 on guideline 4.3(b) (fortune telling is a crowded category). The Vadhyar answers calendar and ritual questions and **does not do predictions**; this keeps v1 outside the astrology risk [D].

## 5.4 Data-flow table for the privacy policy and the App Privacy answers

| Data | Where it lives | Leaves device? | To whom | Purpose | Retention (proposed) |
|---|---|---|---|---|---|
| Place (city id) | Device | Yes, to our panchang service | Us | Compute panchang | Not logged with identity |
| Profile (gotra, ancestors, family) | Device (optional iCloud private DB) | **No**, except the context card | Us, then AI provider, only if AI consent is on | Personalised Vadhyar answers | Not stored by us; provider retention per terms [verify] |
| Real names of relatives | Device | **No** (replaced by role labels) | None | Rendering sankalpam on device | n/a |
| Chat messages and voice transcripts | Device | Yes, with consent | Us, AI provider | Answer questions | Not stored by us beyond the request [D]; provider terms [verify] |
| Log of observances | Device | No | None | Rhythm view | n/a |
| Purchase receipt | Apple | Server verification | Us, Apple | Entitlement | Standard |
| Crash and diagnostics | Optional | Content-free only | Apple or us | Quality | Short |

Note a risk to state in the policy: a user's **free-text question may itself contain sensitive details** (a relative's name, a death circumstance). The consent screen says so and the app warns "don't include names". Server logs must not keep message bodies [D].

## 5.5 Minors

- Households include children: Namakarana, Annaprashana, Upanayanam and school-age children's birth stars. The app stores a child's **name, birth date or star as needed for the family's own rituals, on the device**, entered by a parent [D].
- The AI is for **adults**. Declare an age rating accordingly once Apple's questionnaire is checked [U]. Do not target children (1.3, 2.3.8 [V]).
- Do not accept a minor's own AI chat as a design case. If age is signalled in the chat ("I am 12"), respond gently and suggest a parent, and do not collect it [D].
- If the app ever lets a child sign in or sets up child profiles with their own data sent to servers, COPPA and GDPR child rules apply (5.1.4(a) names them [V]). Parental consent mechanisms are different from the Kids Category parental gate [V, 5.1.4]. Get legal advice before enabling.
- Declared-age or Apple's age-assurance APIs: Apple has been adding age-related developer tools; I did not verify them [U].

## 5.6 Other legal points to check (not Apple)

- GDPR Article 9 treats religious belief as special-category data; consent must be explicit [U]. India's DPDP Act (2023) and its rules apply to Indian residents' data [U]. US state privacy laws and CCPA treat religious data as sensitive in several states [U]. Ask a privacy lawyer once the data-flow table is final.
- Cross-border transfer: the AI provider's region and our server region matter for EU and India users [U].
- An AI disclosure: some jurisdictions require telling users they are talking to an AI [U]; we do this anyway.
- Anthropic's usage policy and data terms for religious content and personal data: not read; read before launch [U].
- Audio and text copyright for scripture editions and recordings (doc 03).

## 5.7 Submission checklist additions (to merge into `docs/app-store-compliance-checklist.md` when the design is accepted)

| ID | Item | Source | Test |
|---|---|---|---|
| F1 | Explicit AI-sharing consent screen naming the provider, categories, purpose, revocation | 5.1.2(i), 5.1.1(ii) [V] | Fresh install: AI features unavailable until the screen is accepted; revoke and confirm no more calls |
| F2 | Subscription works with AI consent off | 5.1.1(ii) [V] | Deny consent, confirm paid calendar and guided mode work |
| F3 | Report-answer control, support contact, response process | 1.2 [V] | Tap Report on an AI message; confirm queue entry |
| F4 | Output validator blocks free-form mantra text | 1.1.5 [V] | Run red-team prompts, no verse leaks |
| F5 | Neutrality tests across sampradayas | 1.1.1 [V] | Run the eval's neutrality set |
| F6 | Privacy policy names the AI provider, retention, deletion, revoke | 5.1.1(i) [V] | Read against the data-flow table |
| F7 | No downloadable code; prompts on server only | 2.5.2 [V] | Static check |
| F8 | Context card contains no real names, no coordinates | 5.1.1(iii) [V] | Intercept request, inspect |
| F9 | Age rating answered with the AI chat included | 2.3.6 [V] | Complete the questionnaire with the real build |
| F10 | Developer entity is a company if sensitive data is held | 5.1.1(ix) [V, ambiguous] | Confirm with Apple Developer Support |
| F11 | AI usage limits via IAP, not external payment | 3.1.1 [V] | Review |
