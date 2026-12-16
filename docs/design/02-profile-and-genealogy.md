# 2. User profile and genealogy model

Tags: [V] verified, [U] unverified from memory, [D] design proposal. All tradition facts are [U] until a scholar reviews them.

## 2.1 What the identifiers mean (for a non-expert)

| Term | Plain meaning [U] | Why the app needs it |
|---|---|---|
| **Gotra** | The male-line lineage traced to a sage (for example Bharadvaja, Kaushika). Passed from father to children. | Named in every sankalpam |
| **Pravara** | A fixed list of (usually 1, 3 or 5) ancestor sages attached to a gotra, recited in rituals | Named in the sankalpam and in Upanayanam and Vivaha |
| **Sutra** | Which Vedic ritual manual the family follows: Apastamba, Bodhayana, Asvalayana and others | Decides many procedure details (for example sandhyavandanam wording, Shraddha steps) |
| **Veda and Shakha** | Which Veda and which branch within it the family studies (for example Krishna Yajurveda, Taittiriya shakha) | Decides mantra text versions |
| **Sampradaya** | The religious tradition or school: SriVaishnava (with the **Vadakalai** and **Thenkalai** sub-schools), Smartha, Madhva, and so on | Decides which festivals, which Ekadashi rule, which prayers |
| **Kula devata, ishta devata** | Family deity and personal deity | Used in worship and in some ritual wording |
| **Janma nakshatra and rashi** | Birth star and sign | Birth-star birthday, some muhurta matching |
| **Pitrus** | Departed ancestors, usually named in the paternal line (father, grandfather, great-grandfather) and the maternal line for some rites | Ancestor rites |

Those are common understandings; details differ by family and region, and the app must treat the family's own practice (*kula achara*, the family custom) as the authority over any default [U].

## 2.2 The profile structure

The profile is a graph, not a form [D]: a **Person** record for each family member, plus a **Household** record.

```
Household
  place(s): home city (id from city index), previous cities, time zone
  calendar choices: amanta/purnimanta, drik/vakya, tradition authority
  kula achara notes (free text, private)
Person (self and each relative)
  names: display name, ritual name (e.g. Sanskrit/Tamil form used in sankalpam)
  relation to self: father, mother, grandfather ... (a graph edge, not a string)
  life status: living | departed | unknown
  if living: date of birth (optional), janma nakshatra and rashi (derived or entered)
  if departed: death date, death place, lunar month, paksha, tithi, nakshatra (computed from date + place; user can correct), whether they died on an adhika month [U]
  lineage: gotra, pravara, sutra, veda+shakha, sampradaya (inherit from father by default, editable)
  upanayanam status, marital status (needed to choose who may perform which rite) [U]
Relations
  parent_of, spouse_of, adopted_by, "performs rites for"
```

Design rules [D]:

1. **Lineage inherits but is overridable.** A child inherits the father's gotra and sutra, a wife keeps her natal gotra for some purposes and takes her husband's gotra for others depending on the rite and tradition [U]. Do not hard-code; store each person's gotra and add a per-ritual "which gotra to use" rule in the content (doc 03).
2. **Everything may be unknown.** Many users do not know their pravara or shakha. The app must accept "I don't know", offer "ask your family priest", and let the AI Vadhyar say what it cannot determine (doc 04) rather than guess. The app may offer a **lookup of pravara from gotra** only from a cited table and mark it "to confirm" [D, U].
3. **Adoption, remarriage, interfaith, single parents, no known father line, diaspora families, converts and families who cross traditions** are real. The model allows a person to belong to multiple lineages with a stated purpose. The app takes no position on who is eligible to perform a rite; it shows what the source says and defers to the family priest.
4. **Names of the departed** in ritual form often differ from everyday names; store both.
5. **Eligibility flags are user-set facts, never inferred** (initiated or not, who is the eldest son, who performs). The app does not infer eligibility from gender or age.

## 2.2a The six personalisation parameters (added 2026-12-16)

Prab's Gemini-derived list of six onboarding parameters maps onto this model as below (full discussion and the critique of the source in doc 07, section 7.4):

1. **Sampradaya and sub-tradition or mutt**: `sampradaya`, `sub_tradition` (Vadakalai, Thenkalai, other), optional `mutt_or_guru_lineage`. Use sampradaya names in the UI, not community names. Region (for example regional Smartha) is a separate field.
2. **Veda, shakha, sutra** as **three separate optional fields** (the Gemini list merges them). Veda is the corpus, shakha the school or recension, sutra the ritual manual [U].
3. **Gotra and pravara** per person (above).
4. **Calendar**: `calendar.mode` (drik or vakya), `calendar.authority`, and place. Vakya waits for the Vakya backend.
5. **Display script and explanation language**, kept **independent of recitation style** (which scholar's audio set is played).
6. **Experience level** (beginner or experienced), changeable per ritual; it changes presentation only, never the content of a step or mantra.

Added: `recitation_audio_set`, `avatar_mode`, `avatar_marks` (user's own choice, including none). These are preference data, not lineage facts, and are stored on the device like the rest of the profile. They are also **sensitive**: an avatar with sectarian marks, shown in a widget or notification, would disclose the user's belief to anyone who sees the screen, so the avatar stays inside the app by default.

## 2.3 Onboarding without an interrogation

The profile is built progressively [D]:

1. Place and tradition first (needed for the calendar). 30 seconds.
2. Optional: sampradaya, gotra, sutra, shakha. Each with "not sure" and a short explanation.
3. Optional: ancestors, added when the user first opens Pitru or when a Shraddha is near. Enter death date or tithi.
4. Optional: family members, added when a life-event ritual is planned.

Nothing in the free calendar requires genealogy. Every field has a visible "why we ask" line. This also satisfies Apple's rule that apps should only request data relevant to core functionality and not require personal information to function except where directly relevant (5.1.1(iii) and (v) [V]).

## 2.4 Sensitivity: this is more sensitive than it looks

The profile combines **religious belief, caste-adjacent lineage markers, family structure, the names and death details of third parties (including minors and the deceased), health-adjacent entries (sutakam pause), and precise location**. In many privacy laws religion is a special or sensitive category of personal data (GDPR Article 9; India's DPDP Act has its own rules) [U, not checked, get legal review]. A gotra or sampradaya can reveal community and caste to anyone who sees the data. Treat the genealogy profile as **high sensitivity** [D]:

| Principle | Design |
|---|---|
| **Local first** | The profile and the log live in an on-device store (SwiftData or SQLite, file protection `complete until first user authentication` or stronger, excluded from analytics) [D]. The server does not need the profile to answer "what is today's panchang". |
| **No account by default** | No sign-in. Subscription proof via the App Store transaction (`docs/ios-app-architecture.md` section 5). Apple's 5.1.1(v): apps without significant account-based features should work without login [V]. |
| **Sync is opt-in and private** | If multi-device sync is wanted, use the user's own iCloud private database (CloudKit private DB) so we do not hold the data [D]; whether it is end-to-end encrypted depends on the user's iCloud settings [U, verify with Apple documentation before promising it]. |
| **Minimum to the AI** | The AI never receives the whole profile. It receives a **context card** with only the fields the current ritual needs, with **names replaced by role labels** ("father", "paternal grandfather"). Real names are filled in on the phone by the template renderer (doc 04 section 4.5). |
| **Explicit consent for third-party AI** | Before the first Vadhyar session, show a plain screen: what is sent, to whom (our server, then Anthropic's API), why, whether it is kept, and a toggle per category (lineage, place, ancestors' tithis). Apple 5.1.2(i): "clearly disclose where personal data will be shared with third parties, including with third-party AI, and obtain explicit permission before doing so" [V]. |
| **No training, no retention by us** | Our server forwards and does not log message bodies; retention settings with the AI provider reviewed before launch (doc 04 section 4.11) [D]. |
| **Delete and export** | One tap to export the profile as a file the family can keep, one tap to erase local data and request server-side erasure. 5.1.1(i) requires the policy to explain retention and deletion [V]. |
| **Third parties in the data** | Relatives never consented. Keep only what the ritual needs, avoid contact details, avoid photos, store no health detail, and say so in the policy. 5.1.1(viii) forbids compiling personal information not directly from the user or without consent [V]; entering a relative's name yourself is the user's own family record, but do not **import** from contacts, photos or other sources without explicit selection. |
| **Minors** | Child records contain only name, birth star and birth date as needed (for Namakarana, Upanayanam, birthday). Do not collect a minor's data through the AI chat. See doc 05 section 5.5. |
| **Legal entity** | Apple 5.1.1(ix): apps requiring "sensitive user information should be submitted by a legal entity" [V, the guideline text says this in the context of highly regulated fields; whether religious data counts is ambiguous, see decision list]. |
| **App Privacy details and privacy manifest** | Declare each data type collected by us or our partners; on-device-only data is not "collected" per Apple's definition (`docs/app-store-compliance-checklist.md` B6, B9) [V in that doc]. |
| **No ad or analytics SDKs** | Keep tracking off (`docs/app-store-compliance-checklist.md` B8) [V in that doc]. Use first-party, content-free metrics only. |

## 2.5 Family sharing (later)

Families share rituals: one person performs, others read the sankalpam. Do not start with accounts. Start with **export and import of a household file** (an encrypted file the user shares by AirDrop or Messages) and later iCloud shared database with explicit invitations [D]. The household file includes ancestors but not logs.

## 2.6 What can go wrong

- A wrong gotra or pravara in a sankalpam is not a technical error, it is a religious one. The app renders from the user's entries only, and flags "entered by you, not verified".
- Wrong death tithi from a civil date conversion. Mitigation: always display the computed tithi, ask the user to confirm against family records, and keep an audit of "computed" versus "user-confirmed".
- The profile is a database of a family's most private structure. A breach is serious. Local-first storage and minimal server data are the main defence.
