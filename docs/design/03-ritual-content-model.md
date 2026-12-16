# 3. Ritual content model

Tags: [V] verified, [U] unverified from memory, [D] design proposal. **Nothing in this document is ritual content.** The examples show the *shape* of the data. Step names, mantra references and rules in them are placeholders and must not be shown to users until scholars author and approve the real thing.

## 3.1 Why a structured format

The AI Vadhyar (doc 04) must not invent procedure or mantra text. So the procedure lives in **data written and approved by people**, and the app and the AI both read that data. The format must be rich enough to drive a step-by-step guided mode, to fill the sankalpam from panchang and genealogy, and to carry the **source and the reviewer** for every claim.

## 3.2 Entities

```
Source          a text or authority we may cite (book, mutt almanac, scholar's guidance)
Mantra          the exact text, in Devanagari / Tamil Grantha / IAST, with metadata, audio, source
Ritual          one procedure with versions and variants
Step            one action in a ritual, ordered, with materials, timing, mantras, notes
Variant         a deviation by sampradaya, sutra, shakha or region
Rule pack       when the ritual is due (doc 01), links to Ritual
Review record   who reviewed what, when, what they approved
Glossary term   short, sourced explanations used in the UI
```

## 3.3 The Ritual record (shape)

```yaml
# ILLUSTRATIVE SHAPE ONLY. Not scholar-reviewed. Do not ship.
id: ritual:amavasya-tarpanam
version: 0.0.0-draft            # semantic version of the *content*, see 3.7
status: draft                   # draft | in_review | approved | deprecated | withdrawn
titles: {en: "Amavasya tarpanam", sa: "...", ta: "..."}
summary: {en: "..."}
applies_to:                     # who this version is for
  sutra: [apastamba]            # empty means any
  veda_shakha: [...]
  sampradaya: [...]
  eligibility_note: {en: "..."} # shown to user, not enforced
when:                           # link to doc 01 rule pack
  rule: amavasya
  window: aparahna              # kala name from the engine
prerequisites:                  # decided by the *source*, not by us
  - {id: bath, text: {en: "..."}, source: src:xyz#p12}
materials:
  - {id: sesame, name: {en: "Sesame seeds"}, quantity: "...", optional: false, substitutes: [...]}
variables:                      # what the sankalpam and steps need from panchang and profile
  - {name: masa, from: panchang.month.amanta}
  - {name: paksha, from: panchang.limbs.tithi[0].paksha}
  - {name: tithi, from: panchang.limbs.tithi[0].name}
  - {name: vasara, from: panchang.vara}
  - {name: nakshatra, from: panchang.limbs.nakshatra[0].name}
  - {name: gotra, from: profile.self.gotra}
  - {name: pravara, from: profile.self.pravara}
  - {name: pitru_1, from: profile.relation(father).ritual_name}
steps:
  - id: s1
    order: 1
    title: {en: "..."}
    instruction: {en: "..."}
    kind: action | recitation | offering | wait | choice | note
    mantras: [{ref: mantra:abc123, repeat: 1, mode: "recite | listen | optional"}]
    materials: [sesame]
    duration_hint_s: 120
    timing: {not_before: "...", not_after: "..."}   # absolute or window-relative
    choices: [...]              # e.g. "if the father is living, skip this step"
    why: {en: "Short explanation for learners."}
    source: src:xyz#p14
    variants: [{when: {sutra: bodhayana}, replace_with: step:s1-bodhayana}]
sankalpam:
  template_ref: mantra:sankalpam-template-7
  required_variables: [masa, paksha, tithi, vasara, gotra, pravara]
  fallbacks: {pravara: "ask_user_or_skip_with_note"}
sources: [src:xyz, src:abc]
reviews: [review:2027-01-05-scholar-A]
```

## 3.4 Mantras are first-class, immutable data

A mantra is the highest-risk content in the app: a small error is a wrong recitation. Treat each as a **reviewed, hashed asset** [D]:

- Stored as exact Unicode text in the scripts the audience uses, plus a transliteration, with the **source reference** (text, chapter, verse) and **recension** (which shakha's reading).
- A content hash and a signed review record. The app verifies the hash before display; any mismatch shows nothing rather than a corrupted mantra.
- **Audio** recorded by named scholars, with metadata (speaker, tradition, tempo, licence), because text-to-speech is unreliable for Sanskrit and Vedic accents (svara) [U]. The Vedic pitch accent marks in text may not render in every font; test.
- **Licensing register**: for every text, translation and recording, who owns it and on what terms (Apple 5.2 on third-party content is only partly read, see `docs/app-store-compliance-checklist.md` D3 [V in that doc]). Public-domain texts still need a clean edition with a citable source.
- **The AI never edits or generates mantra text.** It refers to a `mantra:` id; the renderer inserts the stored text (doc 04, section 4.5).

## 3.5 Sankalpam templates

The sankalpam is a long formulaic sentence with slots for place, date, performer, lineage and purpose [U]. We store it as a **template with typed variables**, each variable carrying its **source** (from the panchang day record or from the profile). The renderer fills it deterministically; missing variables follow an explicit fallback (ask the user, or show the template with a visible gap), never an AI guess. Variants by sutra, region and sampradaya are separate template versions. The panchang values used (samvatsara name, ayana, ritu, month, paksha, tithi, weekday, nakshatra) are what the engine already produces or will produce in phase 2 (`docs/ios-app-architecture.md`). Place phrases (the cosmological place formula and the local geography) [U] are a **place dictionary** reviewed by scholars, keyed by city id.

## 3.6 Variants: how traditions differ

Never fork the whole ritual for a small difference. A step has an optional **variants** list keyed by `sampradaya`, `sub_tradition`, `mutt_authority`, `veda`, `shakha`, `sutra`, `region` or `family_override` (the first three added after the Gemini comparison, doc 07 section 7.14). Resolution order [D]:

1. The user's **family override** (set by the user or their priest, "we do it this way").
2. Matching variant for the user's sutra, shakha and sampradaya.
3. The ritual's default, if the source allows a default.
4. If no variant matches and the source says the step differs by tradition: **the app shows "your tradition's version is not yet available" and recommends consulting the family priest**, instead of falling back silently.

SriVaishnava Vadakalai and Thenkalai are separate variant keys, because some observances and recitations differ [U]. The same ritual may need Smartha versions in the library without crowding SriVaishnava users, since onboarding filters by sampradaya (doc 01 1.4).

## 3.7 Authoring, review, and versioning

**Roles** [D]:

| Role | Does |
|---|---|
| **Author** (scholar, practising vadhyar, or editor under scholar guidance) | Writes the ritual in the structured format with sources |
| **Reviewer 1: tradition scholar** | Verifies steps, order, variants and mantras against sources. Approves only for the sampradaya and sutra they are qualified in |
| **Reviewer 2: language and mantra proofreader** | Verifies text accuracy character by character, audio against text |
| **Editor** | Format, readability, translation, glossary, accessibility |
| **Release manager** | Merges approved content into a bundle, signs it |
| **Advisory council** (later) | Resolves disputes between sources and sets house policy ("we follow Ahobila Mutt on Ekadashi unless the user chooses otherwise") |

**Workflow**: draft → in review → approved (two sign-offs minimum, one per reviewer role) → scheduled → published. Withdrawal is as fast as publishing: a content error can be pulled from the bundle without an app release because content is data (Apple 2.5.2 forbids downloaded code that changes features, not downloaded data [V, see doc 05]).

**Versioning** [D]:

- Content versions follow semantic rules: *patch* = typo or translation fix (no change to recitation), *minor* = new variant or added optional step, *major* = changed order, changed mantra, changed eligibility or timing. Major changes are labelled in the app ("this ritual was updated, here is what changed").
- Each approved version is **immutable and hashed**. A user's completed log entries record the ritual id and version they followed.
- A **changelog** and an **errata process**: any user can tap "report a problem" on a step; the report goes to the review queue. Reports are not auto-applied.
- **Sources and disagreement**: each claim cites a `Source` id. When two approved sources disagree on a step, both are stored as variants labelled by authority, not merged.

**Repository layout** (proposal) [D]: content lives in a separate content repository (data and audio), versioned in git, built into a signed bundle that the service serves and the app caches. JSON Schema validates every record in CI, and a linter fails the build if a step has no source, a mantra has no hash, or a variant refers to a missing id.

## 3.8 What content is needed first (a v1 proposal)

Prab's first sampradaya is undecided (doc 06). If SriVaishnava Vadakalai or Thenkalai is chosen [U to confirm] a plausible first 10:

1. Sandhyavandanam (morning, midday, evening) for one sutra and shakha.
2. Daily home worship (Thiruvaradhanam).
3. Ekadashi vrata and parana day.
4. Amavasya tarpanam.
5. Annual Shraddha (thithi) at one level of detail (the steps, not every optional rite).
6. Mahalaya paksha tarpanam.
7. A Thirunakshatram celebration (for example of one acharya).
8. Janmashtami or Sri Jayanthi home worship.
9. Deepavali or other major festival pooja.
10. Sankalpam and the sankalpam variables for all of the above.

Scholars may choose differently. The order should be by frequency, then by consequence of error.

## 3.9 Content cost and risk

Authoring and scholar review is likely the biggest cost and the biggest schedule risk in the project, larger than engineering [D, judgment]. Start by agreeing the schema and 2 to 3 rituals with one scholar, to find out how long a ritual takes to author and review. Use that to size the library (decision in doc 06).
