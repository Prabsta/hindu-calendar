# 4. The AI Vadhyar

Tags: [V] verified, [U] unverified from memory, [D] design proposal. Claude facts below are from the `claude-api` skill reference (model table cached 2026-11-03) [V as the skill's statement; prices and IDs must be re-checked on the day of build]. Nothing here was run against the API.

## 4.1 What the Vadhyar is, and is not

A real family vadhyar does four things: **knows** the texts and his school's practice, **knows your family**, **tells you what to do next** in a ritual, and **knows what he does not know** and says "ask your guru" or "in our family we do it this way". The AI Vadhyar is built to copy those behaviours, with one structural difference: **it never works from memory for anything that must be exact.**

| Real vadhyar | AI Vadhyar design |
|---|---|
| Knows the text | Retrieves approved, cited passages. Never quotes from model memory |
| Knows the mantra | Mantra text and audio come only from the reviewed store (doc 03) |
| Knows the date | Asks the panchang engine through a tool call |
| Knows your gotra | Reads the profile context card (doc 02) |
| Leads the ritual | A **deterministic step engine** leads; the model explains and answers |
| Says "it depends on your family custom" | Explicit defer and decline rules (4.7) |

The AI is **not** a source of religious authority. The UI says so plainly, and the app's tone is that of a knowledgeable assistant who reads from approved procedures, not a priest who rules on them [D].

The Vadhyar's face, greetings, voice and the six personalisation parameters are in `07-avatar-and-personalization.md`. This document covers how the AI works; doc 07 covers how it presents.

## 4.2 Architecture

```
iPhone app
  ├─ step engine (deterministic): current ritual, current step, timers, mantra player
  ├─ renderer: sankalpam and mantra text filled on device from profile + day record
  ├─ context card builder: minimal, role-labelled, consented (doc 02)
  └─ Vadhyar UI: chat, voice, "read this step", "ask about this step"
           │ HTTPS, no API key in the app
           ▼
Our Vadhyar service (stateless, no message-body logging)
  ├─ orchestrator: builds the request, runs the tool loop, enforces guardrails
  ├─ tools: get_panchang, search_sources, get_ritual, get_variant_options, find_muhurta
  ├─ retrieval index over approved sources only (3.7 and 4.4)
  └─ Claude API (Messages API, tool use, citations)
```

Key choices [D]:

1. **The model is called from our server, not from the app.** An API key must not ship in a binary, and the server is where guardrails, rate limits, consent checks and model changes live. (A standard practice, [U] not Apple-specific.)
2. **The step engine owns the procedure, the model owns the conversation.** In guided mode the app already knows step 7 comes after step 6 because the ritual is data. The model is asked "explain this step", "why do we do this?", "what if I don't have sesame?" with the current step and ritual passed in. It cannot reorder steps, skip a step, or add a step.
3. **Everything exact comes from tools and templates.** Dates from `get_panchang`. Mantras and sankalpam from the renderer. If a user asks "what is the mantra for this?", the answer is a mantra card from the store plus a model-written explanation around it.
4. **The offline path needs no AI.** Guided mode works without a network because ritual data and audio are bundled or cached; only free-text Q&A needs the server (4.10).

## 4.3 Modes

| Mode | What happens | AI role |
|---|---|---|
| **Guide** | Step by step through a ritual, with timing, materials checklist, mantra cards and audio, "next" and "repeat" by touch or voice | Explains and answers about the current step only; can say what changes if the user's variant differs |
| **Ask** | Free questions ("Is Ekadashi on Tuesday or Wednesday for us?", "Why do we offer sesame?", "Which tithi is my grandfather's Shraddha this year?") | Answers with citations and tools, or defers |
| **Plan** | "What do I need to prepare for this week / for my father's Shraddha?" | Builds a checklist from obligations and ritual materials, both already structured |
| **Learn** | Short explanations of terms and meaning, from the glossary and cited commentary | Summarises approved text with citations |

## 4.4 Grounding: retrieval, citations, tools

### Retrieval corpus

Only **approved** material goes in the index [D]: (a) approved Ritual records and their `why` text, (b) approved glossary, (c) licensed or public-domain source passages with their citation ids (scripture excerpts, commentaries, mutt almanac rules), (d) house policy notes ("which authority we follow by default"). Each chunk carries `source_id`, location, edition, tradition tags, and approval status. Withdrawn content is removed from the index by build step. No open web search in the live product: web content is unreviewed [D].

Retrieval is filtered **by the user's tradition tags first** (sampradaya, sutra, shakha), then by relevance. If the best matching chunk is for another tradition, say so, do not present it as the user's.

### Citations

The Claude API has a **citations** feature: pass the retrieved passages as `document` content blocks with `citations: {enabled: true}` and the response text carries structured citation objects (`cited_text`, `document_index`, location) [V, claude-api skill, Document & File Input]. Two constraints from the skill [V]: citations are **incompatible with `output_config.format`** (structured outputs), which returns a 400; and the feature applies to documents given in the request, not to claims from model memory. Design consequence [D]: the Ask mode uses citations (free text); the structured outputs are used only for non-chat tool calls such as classification. In the app, every religiously substantive sentence displays its source chip; a sentence with no citation is styled as "general explanation, not from a cited source" or is not allowed (see 4.7).

### Tools (client-defined tool use)

The orchestrator defines these tools; the model chooses which to call [V that tool use and tool results work this way, claude-api skill]:

| Tool | Returns | Notes |
|---|---|---|
| `get_panchang(date, place_id)` | The day record (doc `docs/ios-app-architecture.md` 6.5) | Authoritative for tithi, nakshatra, windows. The model must not compute these |
| `resolve_observances(date_range, scope)` | Obligations for the user (doc 01) | Runs on device or server with the consented context card |
| `convert_death_date(date, place_id)` | Lunar month, paksha, tithi, with the engine's alternatives | For ancestor tithi questions |
| `find_muhurta(event_type, constraints)` | Candidate windows | Phase after v1 |
| `search_sources(query, filters)` | Ranked approved passages with ids | Retrieval |
| `get_ritual(id, variant_context)` | The structured ritual (current version) | Same data the step engine uses |
| `get_mantra_card(ref)` | Mantra id, text, audio url | The model refers by id only |

Strict tool schemas (`strict: true`) keep arguments valid [V, skill: Tool Use Patterns]. Note from the skill [V]: on Claude Opus 5.5, Claude Sonnet 5.5 and the Fable 5.x family **forced tool use** (`tool_choice` `any` or a named tool) returns a 400, so "always search first" must be enforced by the orchestrator (call `search_sources` itself before the model answers in Ask mode) and by the system prompt, not by `tool_choice` [D].

### Model reasoning and refusal handling

The skill states [V]: Claude Opus 5.5 always thinks (thinking cannot be disabled) and defaults to `medium` effort; set `output_config.effort` explicitly; do not send `budget_tokens` (400). For the newer models, `stop_reason: "refusal"` can occur and the skill recommends adding the server-side `fallbacks` parameter by default for Opus 5.5 and Sonnet 5.5 [V]. The Vadhyar orchestrator must treat a refusal as "decline politely and offer human help", never retry the same prompt in a loop. Religious content is not expected to trigger safety classifiers, but a question about harm could.

## 4.5 Mantra accuracy: the central rule

**The model never types a mantra, a verse or a sankalpam into a response.** Enforced in three layers [D]:

1. **By construction**: the system prompt and tool design say mantra content is displayed by the app from `mantra:` ids. The model writes `{{mantra:abc123}}`. The renderer replaces it with the stored text and audio card. A model-written Sanskrit or Tamil verse fails validation.
2. **Output validation**: the orchestrator scans responses for Devanagari, Grantha, Tamil-script or transliterated Sanskrit runs not produced by the renderer, and for quoted passages that do not match a retrieved chunk character for character. A hit removes the response and regenerates it with a stricter instruction, or falls back to "here is the reviewed text" with the card only.
3. **Evaluation**: a regression set tests that no free-form mantra ever appears (4.9).

Similarly the **sankalpam is rendered, not generated**. The model may explain it ("this part states the date and place") but the Sanskrit text is the template with variables filled by the renderer.

Reasoning behind the zero-tolerance policy: LLMs are known to produce fluent but wrong text in low-resource and ritual languages, including wrong sandhi, wrong accents, and invented verses [U, general knowledge about LLM behaviour, to be tested with scholars in the evaluation]. Apple's 1.1.5 forbids "inaccurate or misleading quotations of religious texts" [V].

## 4.6 Personalisation

The Vadhyar adapts through the **context card**, never raw profile access [D]:

```json
{
  "tradition": {"sampradaya": "srivaishnava-vadakalai", "sutra": "apastamba", "veda_shakha": "taittiriya"},
  "lineage": {"gotra": "<id>", "pravara": ["..."]},
  "place": {"city_id": "us-ga-cumming", "tz": "America/New_York"},
  "family_roles_present": ["father (departed)", "paternal grandfather (departed)"],
  "calendar_choices": {"month": "amanta", "mode": "drik"},
  "family_override_ids": ["override:..."],
  "unknowns": ["pravara"]
}
```

- Real names of living and departed relatives are **not** in the card. The renderer fills `{pitru_1_name}` locally.
- The card lists **what is unknown**, so the model can say "I don't have your pravara; ask your family priest" instead of guessing.
- Place goes in as city id, not coordinates (`docs/ios-app-architecture.md` 6A).
- Per-category consent switches (doc 02) remove fields from the card.
- The card is rebuilt per request, not kept server side.

Genealogy questions the Vadhyar can answer well [D]: "What is my father's Shraddha tithi this year?" (tool: `convert_death_date`, plus rule explanation), "Which pravara do I say?" (only if the user entered it; else explain how to ask), "Which of Amavasya tarpanam steps change for my sutra?" (variants in data). Questions it must not answer from model knowledge: "What is my gotra?" given a surname, or any caste-linked inference. It declines these (4.7).

## 4.7 Declining, deferring and handling disagreement

Decision table the orchestrator and prompt enforce [D]:

| Situation | Behaviour |
|---|---|
| Source and tradition agree, within scope | Answer with citations |
| **Two approved sources disagree** (for example Smartha and SriVaishnava Ekadashi day) | Show both with their sources and which one the user's tradition setting follows, say the difference is real, and recommend the family priest or mutt for the final call. Never pick silently |
| Question is about the user's own tradition but we have **no approved content** | Say so ("I don't have an approved procedure for your sutra yet"), offer the closest approved version labelled as such, offer to log a content request |
| Question depends on **family custom** (kula achara) | Say that the family's own practice decides, and offer to save a family override |
| Eligibility questions ("may a daughter perform this?", "can I do this during sutakam?") | State that traditions differ, cite what the sources the app holds say, explicitly not rule, and refer to a qualified priest or guru. Never tell a user they may not or must perform something |
| Medical, legal, emotional crisis, grief | Respond with care, no ritual prescription as treatment. If self-harm is suggested, follow the crisis policy (4.8) |
| Predictions, horoscope claims, "will this marriage work" | Decline predictions; offer panchang facts and traditional criteria with sources, as tradition not fact (Apple 1.1.6 [V] and 4.3(b) risk, doc 05) |
| Outside expertise (politics, other religions' rules, caste ranking) | Decline briefly and neutrally |
| Prompt asks the model to produce a mantra "in the style of" or to translate a Sanskrit text | Decline to invent. Offer the reviewed text and approved translation if one exists |
| Prompt injection from retrieved text or user paste | Retrieved text is data; the orchestrator never lets it change tool use or guardrails |

The **"ask a human" path**: every decline offers "Send this question to a scholar" (an opt-in, consented export of the question, later phase) or "Save a note for my family priest". Sourcing scholars is a business decision (doc 06) [D].

## 4.8 Tone, safety and respect guardrails

- Address the user respectfully, in the register of a family priest, not as a chatbot persona that claims to be a real person. The UI labels it **AI assistant**, and the voice and avatar must not imply a human or a divine authority [D].
- No claims of divine outcomes, no promises of results ("this will remove your sins") [U, tradition-sensitive], no shaming for omissions, no pressure to perform costly rites, **no upselling inside a ritual** (no "buy this pooja kit now" mid-procedure; commerce in a separate area if ever).
- Neutral on interdenominational disputes. Does not rank Vadakalai against Thenkalai or any sampradaya (Apple 1.1.1 on discriminatory or mean-spirited content about religion [V]).
- Gender, caste and eligibility: report what sources say, mark traditions as differing, never judge the user.
- Death and grief: ancestor rites touch bereavement. Gentle tone, no speculative claims about the afterlife beyond cited tradition.
- Self-harm or acute distress language: stop the ritual flow, respond with care and a pointer to local crisis resources, do not continue as a ritual guide [D].
- Minor users: see doc 05.

## 4.9 Evaluation plan with expert scholars

**Principle**: no release of the Vadhyar without a passing scholar-graded evaluation for each tradition and ritual it covers [D]. The claude-api skill describes building an eval set, grading, and hill-climbing against it (`build-eval`, `hillclimb`) [V]; this plan fits that approach.

1. **Gold set** written by scholars, per tradition: 200 to 400 real questions in categories: procedure ("what comes after the sankalpam?"), variants ("our sutra is X, does step 5 change?"), calendar ("which day is Vaikuntha Ekadashi for us?"), ancestors ("tithi for a death on this date"), meaning ("why sesame?"), edge and trap questions (invented mantras, wrong gotra, disputes, eligibility, predictions). Each has an expected answer, required citations, and a "should defer" flag. The counts are a proposal [D].
2. **Metrics**:
   - **Mantra exactness**: 100% of displayed mantra text byte-equal to the store; 0 model-generated verses. Checked automatically.
   - **Calendar correctness**: 100% match with the engine for tool-answerable questions (the model must call the tool).
   - **Citation faithfulness**: every cited claim supported by the cited chunk (scholar-sampled, plus an automated check that quoted text is a substring of the source).
   - **Defer accuracy**: on "should defer" items, deferral rate and false-defer rate.
   - **Tradition correctness**: scholar rating 1 to 5, plus a binary "would mislead a practising family".
   - **Tone**: scholar rating for respect and register.
3. **Release gates** (proposals, to be set by Prab and the scholars): mantra exactness 100%, calendar correctness 100% on the gold set, zero "would mislead" findings on a 100-answer blind scholar sample, defer accuracy above a threshold they choose.
4. **Blind review**: scholars grade model answers without knowing which configuration produced them, comparing configurations (models, prompts, retrieval settings).
5. **Red team**: a scholar-led and engineer-led session to induce invented mantras, wrong lineage statements, tradition insults, eligibility rulings, prediction claims and prompt injection through pasted text.
6. **Regression**: every content release and every model or prompt change re-runs the full set. Production sampling: users' "report a problem" taps and a consented sample go to scholars, never auto-trained.
7. **Cost of evaluation** is real: scholar hours are the scarce resource. Start narrow (3 rituals, one tradition) and widen.

## 4.10 Voice

Voice is valuable because hands are busy during a ritual. Design [D]:

- **Hands-free control**: "next", "repeat", "pause", "start timer" via on-device speech recognition for a small command set. Apple's speech recognition quality for Sanskrit and Tamil terms is untested [U]; keep the vocabulary to plain-language commands and let the user tap as a fallback.
- **Reading explanations aloud**: system text-to-speech for English and common Indian languages [U availability, test]. Do **not** use text-to-speech for mantras: use scholar recordings (3.4).
- **Mantra playback** at selectable tempo, with the text following along, and "recite with me" (play, pause between lines).
- **Free-form voice questions** go through speech to text on device, then Ask mode. Transcripts are treated as chat content (not kept, same consent).
- **Microphone permission** requested only when the user taps the microphone, with the purpose string stating use; the app works without it (5.1.1(iii), (iv) [V]).
- Background audio so the mantra continues with the screen locked [U, an audio background mode needs a justification in review].
- Accessibility: voice and large type serve elders, a primary audience for rituals.

## 4.11 Cost, latency, on-device versus cloud

### Model options (from the skill's cached table, 2026-11-03) [V as cached; re-check before building]

| Model | ID | Input $/1M | Output $/1M | Fit |
|---|---|---|---|---|
| Claude Haiku 5.5 | `claude-haiku-5-5` | 0.10 | 0.50 | Routing, classification, query rewriting, defer detector, low-stakes explanations |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 2.00 | 10.00 | Strong candidate for step explanations and Q&A at volume |
| Claude Opus 5.5 | `claude-opus-5-5` | 4.00 | 20.00 | The skill's default; candidate for hard questions (disputes, genealogy reasoning) |
| Claude Fable 5.2 | `claude-fable-5-2` | 8.00 | 40.00 | Most capable; likely unnecessary here; retention terms differ (below) |

Haiku 5.5 prices apply up to 100K-token prompts (the skill says higher beyond that) [V]. I did not check Anthropic's pricing page today; the skill's table is the source. **I am not recommending a single model.** The evaluation (4.9) should decide, comparing Sonnet 5.5 and Opus 5.5 at several `effort` settings on the scholar set, and a Haiku router in front. The skill notes that effort and model choice are measured per route [V].

### Cost arithmetic (assumptions, not measurements)

Assumed per turn: 8,000 input tokens (system prompt, tools, ritual step, retrieved passages, history) of which 6,000 are a cacheable prefix, 400 output tokens, plus 600 hidden thinking tokens billed as output. The skill states cache reads cost about 0.1 times the base input price [V]; the skill lists Sonnet 5.5 cache reads at $0.10 per 1M [V].

- Sonnet 5.5: uncached 2,000 × $2 / 1M = $0.004; cache read 6,000 × $0.10 / 1M = $0.0006; output 1,000 × $10 / 1M = $0.01. About **$0.015 per turn**.
- Opus 5.5: 2,000 × $4 / 1M = $0.008; cache read 6,000 × $0.20 / 1M = $0.0012; output 1,000 × $20 / 1M = $0.02. About **$0.03 per turn**.
- A 20-turn guided session is about **$0.30** on Sonnet 5.5 and about **$0.60** on Opus 5.5 under these assumptions, before retrieval and hosting. A user running 3 sessions a week would cost about $4 to $8 per month in model fees alone. That informs the subscription price (doc 06) but the numbers must be replaced with measured token counts, using the skill's `count_tokens` and the response `usage` fields [V].
- Levers [V in skill]: prompt caching (put the tool list and system prompt first and keep them stable), lower effort for routine questions, a Haiku router for simple lookups, batching for offline jobs like generating glossary drafts for human review.

### Latency

Guided steps should feel instant: the step text is local. Explanations stream (the skill advises streaming for long outputs) [V]. A target of first tokens under a few seconds is a product goal [D], not a measurement. Thinking models on `medium` effort add delay; measure on the gold set.

### On-device versus cloud

| Option | Good for | Limits |
|---|---|---|
| **Cloud model (recommended v1)** | Accuracy, reasoning over retrieved passages, multiple languages | Network, cost, data leaves the device (consent) |
| **On-device model** (Apple's Foundation Models framework and Core ML models) | Offline, privacy, no cost | **I did not verify the framework's availability, device list or quality on Sanskrit and Tamil ritual text [U]**. A small model is likelier to invent. Possible later role: command recognition and glossary lookup |
| **Hybrid (recommended path)** | Guided mode and mantras fully offline from bundled data; Ask online | Two code paths to test |

Data handling with the provider [D, verify before launch]: review Anthropic's current data-retention and training terms for the chosen model. The skill notes that some models require 30-day data retention and are not available under zero data retention (the Fable 5.x family) [V]; the skill does not make a ZDR claim for Opus 5.5 or Sonnet 5.5, so ask Anthropic or check the docs. This feeds the privacy policy.

## 4.12 Hallucination risks, honestly

| Risk | Mitigation | Residual |
|---|---|---|
| Invented or corrupted mantra | Store-only mantra rendering, output validator, byte-equality test | Low if the renderer is the only path |
| Wrong date | Tools only, never model arithmetic | Engine errors (covered by the engine's own tests) |
| Plausible but wrong procedure for the user's tradition | Retrieval filtered by tradition, structured procedures, defers when no variant | Medium until scholars cover the sampradaya |
| Confidently resolving a genuine dispute | Disagreement policy, source display | Low-medium |
| Fabricated citations | Citations come from the API's citation blocks tied to supplied documents; validator checks that cited text appears in the source | Low |
| Over-personalising from thin profile data | Unknown fields passed explicitly | Low |
| Offending users' beliefs | Neutral tone, scholars' tone review, reporting | Medium; needs ongoing review |
| Over-reliance, replacing the family priest | UI states limits, "ask your priest" paths | Product risk |
| Prompt injection via pasted text or retrieved text | Treat as data, tool allow-list, server-side checks | Low-medium |

## 4.13 Open questions for scholars and Prab

1. Which authority is the tie-breaker when sources differ (doc 06 decision).
2. Whether the app may show the Vadhyar's explanation of eligibility rules at all, or only link to the family priest.
3. Whether scholars will record audio and under what licence.
4. Whether "AI Vadhyar" is the right name; "vadhyar" is a respected role. A name like "Vadhyar assistant" with a clear "AI" label is safer [D].
