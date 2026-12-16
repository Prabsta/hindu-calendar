# 08. Evaluation: Vāgdhenu and Vāgbodhinī for the AI Vadhyar's recitation

Date: 2026-12-16. Status: **evaluation for Prab to react to. Nothing is decided and nothing is built.**
Tags as in the README: **[V]** read on a primary page or run in this task, **[U]** unverified, **[D]** my judgement.

## 1. Plain-language verdict

Language point first (Prab's question, details in 4b): **Vāgdhenu always speaks Sanskrit in one voice. Tamil, Kannada, Telugu, Hindi and English only change the script the text is typed in, and it does not model regional ways of pronouncing Sanskrit.** Tamil script cannot tell several Sanskrit consonants apart, so it is lossy as input.

**Vāgdhenu cannot be the Vadhyar's voice for Vedic mantras, and its authors say so.** It chants *classical* Sanskrit verse (stotras, Gita, Bhagavatam, the kind with a fixed poetic metre). It does not do *Vedic* recitation, where each syllable carries a pitch accent (svara). The model card says "No Vedic svaras" [V], and the Vāgbodhinī page says it is "not intended for Vedic texts (svara/accented recitation)" [V]. Most of what a vadhyar says in a sankalpam, a shraddha or a homam is Vedic, so the tool does not cover the core of the Vadhyar's recitation.

That is consistent with Prab's decision that mantras are scholar-recorded only. It also means Vāgdhenu would not change that decision. It could help at the edges, for the classical verses (stotras; Divya Prabandham is **not** one of them, see item 10 in section 8) and for learning aids.

| Use case | Verdict | One-line reason |
|---|---|---|
| Vedic mantras in the app (Rigveda, Krishna Yajurveda Taittiriya, Samaveda) | **No-go** | No svara; single speaker; authors exclude it [V] |
| Pronunciation teaching and repeat-after-me scoring for Vedic mantras | **No-go** | Scoring checks syllables against text, not pitch [V]; page excludes Vedic [V] |
| Pronunciation practice for classical stotras and shlokas | **Conditional go (prototype only)** | Works on text, any script [V], but see licence, hosting and privacy gaps in 3 and 6 |
| Authoring or QA of scholar recordings | **Conditional go, small** | The ASR (Su-śrotā) can flag syllable mismatches between a recording and its text; it cannot judge svara or correctness of the tradition [D]. Scholar review stays the gate |
| Text-to-chant for verses with no recording | **No-go for ritual; go for study aids** | Violates the "scholar-recorded only" rule if used inside a ritual; fine as a labelled learning aid for classical verses |
| Metre checks on classical verses | **Go (cheap, offline)** | Plain Python, no GPU, Apache-2.0 [V]. Useful for catching typos in stored verse text; irrelevant to Vedic |

Recommended next step: keep it off the critical path. If wanted later, spend an afternoon having a scholar listen to ten stotras the model chants and the ASR scoring ten scholar recordings, before any product commitment [D].

## 2. What it is [V unless tagged]

- **Vāgdhenu**: a single-speaker Sanskrit chant text-to-speech system by Prof. Prathosh A P, IISc Bengaluru. It is built on IndicF5 (a flow-matching transformer, about 337M parameters) plus an NVIDIA BigVGAN-v2 vocoder. Sanskrit is converted to Kannada script before going into the model, because Devanagari triggers Hindi-style dropped schwas [V, README and tech report].
- **Trained on** about 5 hours of one reciter's classical chant (the author's own voice, per the model card) [V].
- **Vāgbodhinī**: a practice website. You paste a verse, hear the reference chant, chant along, and a Sanskrit speech recogniser (Su-śrotā, about 129M parameters) marks each syllable correct, to-fix or unclear [V, prathosh.in/vagbodhini].
- **Reach**: 212-point Hacker News thread with 60 comments, about 4.5 thousand model downloads a month [V].
- **Maturity**: one author, active; last commit I saw was 2026-11-07, adding an Apple-silicon (MLX) backend [V, git log]. Author calls the tech report an "experience report", not a new model, and says formal listening studies are limited to expert evaluation [V, HN comment quoting the paper]. The headline "MOS about 4.6" is one expert listener's score reported by the author, not an independent test [V, tech report]. I cannot hear audio, so I make no quality judgement of my own.

## 3. Licences and App Store implications

| Item | What I verified | Gap |
|---|---|---|
| Vāgdhenu code | Apache-2.0 [V, LICENSE file] | none |
| Vāgdhenu weights | Model card says "our contribution under Apache-2.0", built on IndicF5 (MIT) and BigVGAN-v2, and says to observe NVIDIA's terms [V] | The IndicF5 Hub page is gated and states its own terms: only clone voices you have permission for [V]. I did not see a licence field on that page [U]. A lawyer should read the chain before any commercial use |
| BigVGAN code | MIT [V, raw LICENSE on GitHub] | The licence of the pretrained BigVGAN-v2 weights was not checked [U]; the Vāgdhenu vocoder is a fine-tune of them |
| Voice | The voice is the author's own; "do not impersonate" [V] | Ask the author for written permission before shipping their voice inside a commercial app [D] |
| Generated audio redistribution | No statement found about the rights in generated audio [V: not stated] | Needs a written answer from the author |
| Su-śrotā ASR | Card says only "observe the base model's licence" (AI4Bharat IndicConformer) [V]; no licence field read | Unknown commercial terms [U] |
| Training data | Su-śrotā was trained partly on user recordings from the practice tools, and the Vāgbodhinī page says "Your recordings are stored ... you consent to their use for improving the model" [V] | **Do not send our users' voices to the hosted Vāgbodhinī.** Apple 5.1.2(i) needs explicit consent for sharing personal data with a third party (doc 05), and a voice recording of someone's prayer is sensitive [D] |

App Store points from doc 05: Apple's 1.1.5 on misquoted religious texts applies to anything the app chants, which is another reason not to synthesise mantras [V per doc 05]. Synthetic chant needs an "AI-generated" label wherever it appears [D].

## 4. Can it run, and where?

- **In this container: no.** The container's network blocks huggingface.co (HTTP 403 [V]), so the 5 GB of weights cannot be downloaded, and there is no GPU. The tech report says CPU inference takes about 22 minutes for half a verse [V, report §sizing]. **I did not hear or generate any audio.**
- **What I did run:** the text front end and metre scanner, with `indic-transliteration` installed from PyPI [V, see 5]. These are plain Python.
- **Server**: needs a CUDA GPU (README: Python 3.10, CUDA 12.1) [V]. Reported speed: real-time factor 0.63 at 32 steps on an A6000 [V, report]. Peak inference memory about 2.5 GB [V, report].
- **Apple silicon**: an MLX backend exists, about 2.8 s to render a 9.7 s verse on an M5 Max with about 3.8 GB peak memory [V, README, author's figures]. That is a Mac, not an iPhone. An on-iPhone port (Core ML) does not exist [U]; model size is roughly 900 MB at half precision [V, report], so it is not impossible but is a project in itself [D].
- **Hosted demo**: limited to one verse per request and 10 renders per IP per day [V, `limits.py`]. It is a demo, not a service.
- **Integration**: Python scripts and a Gradio demo only; no REST API or SDK [V]. We would host it ourselves.

## 4b. Languages and scripts: what "Tamil, Kannada, Telugu, Hindi, English" means here

Prab's question: users of different languages all pronounce Sanskrit through their own language, so how can one tool serve them?

**Short answer: it does not translate or localise anything. The audio is always Sanskrit, in one voice, with one pronunciation. The user's language only changes the *script the text is typed in*.** [V from `prep_text.py` and runs in this task]

- **What the tool accepts**: Sanskrit text in Devanagari, Bengali, Gurmukhi, Gujarati, Odia, Tamil, Telugu, Kannada, Malayalam or Grantha script. The front end spots the script by Unicode block, converts it to Devanagari, then to Kannada script for the model [V]. I ran the same verse (Vasudevasutam) in Kannada, Telugu, Malayalam and Tamil script, and Kannada, Telugu and Malayalam all came out as identical Kannada text for the model [V]. So a Kannada, Telugu or Malayalam reader gets exactly the same chant as a Hindi reader.
- **"Hindi" and "English"**: Hindi users read Devanagari, which is the native input [V]. English is not a language the tool speaks: Roman letters (IAST) are **not auto-detected** and must be converted first [V, code comment]. When I fed IAST in directly, it came out as a half-converted mix with stray Roman marks (`ವಸುದೇವಸುತṃ ...`) [V]. (The Vāgbodhinī page does say Roman input is supported, so its website must convert first [V page, U how].)
- **Tamil script is the weak point.** Tamil script has one letter for ka/kha/ga/gha and so on, so it cannot say which Sanskrit consonant is meant. The code says so itself: "Tamil-script Sanskrit is inherently lossy; Grantha is the faithful Tamil-region script for Sanskrit and IS supported" [V, code comment]. My run confirms it: Tamil-script "deva" (தேவம்) was read as "teva", so *vasudeva* became *vasuteva*; and Krishna (கிருஷ்ணம்) became *kirushnam* with an extra vowel [V]. Grantha letters are supported as an input script [V comment]; I did not run Grantha [U].
- **Regional pronunciation habits are not modelled.** There is one voice, one reciter's pronunciation, and no setting for "Tamil-style", "Telugu-style" or "Kannada-style" Sanskrit [V: none found in the code or cards]. How a Tamil Iyengar family pronounces a mantra (for example, which sound a letter gets) is a tradition-and-teacher matter that this tool cannot represent [D]. This is another reason for per-tradition scholar recordings.
- **Does the user's language matter to the ritual?** For the app, the user's language should only affect (a) the script of the *displayed* text, (b) the language of the explanations, and (c) which recording is played. It should never change the Sanskrit [D].

**What the app should store, versus what a tool like this can generate** [D]:

| Store (authoritative, scholar-reviewed) | Generate or transform (low risk, label it) |
|---|---|
| Canonical mantra text in **one** reviewed form per tradition and shakha, **with svara marks where they apply**, plus a citation | The same text shown in Devanagari, Grantha, Tamil, Kannada, Telugu, Roman: a deterministic, tested transliteration, reviewed by a scholar for each script. Tamil needs Grantha or Tamil-with-diacritic-numbers conventions, so Tamil display needs the most review |
| Scholar recordings, **one per tradition and shakha** (and per teacher if lineages differ), with rights recorded | Translations and meanings (approved ones from the store; AI paraphrase only around them) |
| Sankalpam templates with named slots (doc 03), reviewed | Filled-in sankalpam text on device from the profile |
| Word-by-word timing for "follow along" highlighting | Metre check and ASR triage on classical text (section 6) |

The mantra audio is never generated, and the displayed script is never the source of truth: if a Tamil-script rendering differs from the canonical text, the canonical text wins.

## 5. The key question: Vedic accents (svara)

Plain-language background, [U] until a scholar confirms: Vedic recitation marks every syllable as high (udātta), low (anudātta) or falling (svarita). Reciting the same words with the wrong pitch is treated as an error in the tradition, not a style difference. Each shakha has its own rules, and Samaveda is sung to melodies rather than recited. Classical Sanskrit chant (pārāyaṇa) of poems and stotras has no such accent marks; it follows a fixed metre of long and short syllables and a melody tradition.

What Vāgdhenu does:

1. **Authors state it does not handle svara.** Model card: "No Vedic svaras" [V]. Tech report: "classical śāstra chant, no Vedic svaras (udātta/anudātta)" [V]. Page for Vāgbodhinī and the Vāgdhenu demo page: use "only for non-Vedic chants" [V]. The demo's Space description still says "Sanskrit/Vedic chant" [V, `demo/README.md`], which contradicts the above; I would trust the warnings.
2. **The pitch of the output copies a reference clip, it is not designed.** The report says prosody is "text-driven, not designable", and that attempts to add a pitch control (swara conditioner) were a "definitive negative" result and "never re-attempt" [V, report E68]. Arbitrary designed pitch "would need a different architecture ... currently unbuilt" [V, report §14]. So there is no switch to turn on Vedic accents later.
3. **Test I ran on the front end.** I fed a Rigveda line with accent marks (RV 1.1.1, "अ॒ग्निमी॑ळे पु॒रोहि॑तं ...") into `prep_text.model_text`. The accent marks (U+0951 and U+0952) came out unchanged and mixed into the Kannada text: `ಅ॒ಗ್ನಿಮೀ॑ಳೇ ಪು॒ರೋಹಿ॑ತಂ ...` [V, run in this task]. The pipeline neither converts nor uses them. What the model does with those stray marks I could not test [U]. Also, the metre scanner returns one flat syllable list with every syllable in pāda 0 when no metre is given, so it has no idea how to scan Vedic metres [V, run in this task; I did not exercise `detect_meter`].
4. **Training evidence points the same way.** The TTS corpus is the author's classical chant. The ASR's training mix includes about 3 hours labelled "Gītā / Ṛgveda" recitation [V, ASR card], but the scoring is syllable-versus-text matching and the page excludes Vedic [V]. I found no evidence that either model was evaluated on svara.

By Veda, the state of the art for this tool is the same answer three times, all from the sources above:

| Tradition | Handled? | What goes wrong (from the sources) |
|---|---|---|
| Krishna Yajurveda, Taittiriya | **No** [V: no svara] | No pitch accent; accent marks pass through unchanged (my test, Rigveda sample, same code path). Shakha-specific rules untested [U] |
| Rigveda (Shakala) | **No** [V] | Same. A related point I only have as a search snippet: Rigveda and Yajurveda treat svarita differently [U, Hinduism StackExchange result, not opened] |
| Samaveda | **No** [V: not claimed] | Samaveda is sung to melodies (sāman); nothing in the repo addresses it [V: no mention found by search of the repo and report for "Sama"] |

Vedic accent recognition does exist as academic work (for example a paper titled "Vedic Swara Recognition System: A Move towards Vedic Chanting" on ResearchGate) but I only saw its title and a snippet, not the method or accuracy [U]. If Prab wants automated feedback on svara later, this is the research area to commission, not Vāgdhenu.

## 5b. If we used it anyway: how it would differ from a human vadhyar

Prab's question. This section separates what I **verified** (code, model card, tech report, my runs) from what I **infer** (reasoning about the tradition, tagged [U]) and from what only a scholar can settle. Terms: *svara* is the pitch accent; *pada*, *krama* and *ghana* are the memorisation styles in which Vedic text is recited (word by word, in linked pairs, in elaborate interwoven patterns) [U].

### What is verified about how it speaks

| Fact | Source |
|---|---|
| One reciter's voice, one fixed pace (speed 0.90 locked), a fixed pause between quarter-verses (0.55 s), about 5 hours of classical chant training | tech report, model card [V] |
| Pitch and rhythm are copied from a reference clip of the right metre, not designed; a verse is "text-driven" in prosody | tech report §14 [V] |
| Long vowels, conjuncts and retroflex letters: author reports all conjuncts correct (expert listener, not independent) | README, report [V, author's claim] |
| Visarga (the final "h" breath): after a short vowel the code adds an echo ("aha", "ihi", "uhu"); after a long vowel it is left bare and "can garble to haha on rare verses" | `prep_text`, report [V] |
| Anusvara (the nasal dot) is rewritten to the nasal of the next consonant (ङ, ञ, ण, न, म) | `_anusvara_m`, report [V] |
| Sandhi (sound joining) is applied inside the tool to visarga by default; input must already be joined text (samhita) | report [V] |
| Accent marks in the input pass through unchanged and are not used | my run on RV 1.1.1 [V] |
| The authors exclude Vedic texts | model card, Vāgbodhinī page [V] |

### Differences I would expect, and what each could do to a user [U unless shown]

1. **Missing svara (the biggest one).** In Vedic recitation the pitch pattern is part of the correctness of the mantra [U, tradition; to be confirmed by a scholar]. The tool would produce a pleasant chant melody that follows the verse's *metre*, not the *accents*. For a Krishna Yajurveda (Taittiriya), Rigveda or Samaveda mantra, a vadhyar would hear this as wrong pitch on most syllables, and for Samaveda as not the sāman melody at all [U]. Verified part: the tool has no pitch control and copies a reference clip [V]. Inferred part: what the accent errors mean in practice.
2. **Recitation style.** Vedic recitation has fixed patterns of repetition and pause (pada, krama, ghana), which the tool has no concept of [V: no mention in code or report; U: how these apply to a given sankalpam or homam mantra]. A householder's ritual mostly uses the straight (samhita) recitation, but the pauses and breaks fall by Vedic rules, not by verse metre [U]. The tool places pauses at quarter-verse boundaries of a classical metre [V].
3. **Vowel length and conjuncts.** The tool is strong here, by the authors' account [V]. Where it could still diverge: Vedic text has extra rules, such as a special treatment of certain consonants and of nasalised sounds and an accent-dependent lengthening of some vowels [U]. Whether a scholar finds these acceptable is a listening question.
4. **Visarga and anusvara.** The echo after short vowels ("aha") is a *classical chant convention chosen by the author* [V: described in the report as a choice]. Many Vedic traditions pronounce final visarga differently, and anusvara rules vary by shakha [U]. A home ritual learner could pick up the echo as if it were the rule.
5. **Sandhi.** Applied by the tool to visarga (rules built for classical verse) [V]. Vedic samhita has its own sandhi exceptions, such as the pada text that keeps words separate [U]. If the stored text is already the correct Vedic samhita, the tool's extra rewriting could change it [D, risk to test].
6. **Regional and family style.** One voice, one pronunciation [V]. A Tamil Taittiriya Smarta family, a SriVaishnava household and a Madhva household may each have a different local way of saying the same mantra and a different teacher's tradition [U]. The tool cannot represent any of them, and a user would hear a style that is nobody's.
7. **Voice and pacing for repeat-after-me.** The pace is fixed and chant-like [V]. A real vadhyar slows down, repeats a phrase on request and says it in short pieces that a beginner can echo [U]. The tool can render one quarter-verse at a time (Vāgbodhinī does so [V]) but not at a speed the learner chooses, other than re-rendering [D].

### Risks to the user and the family [U, to be judged by a scholar]

- **Wrong habits.** A learner who repeats the tool every day may fix wrong pitch, an added visarga echo and wrong pauses, and a human vadhyar later has to undo it. Unlearning is harder than learning [U, general teaching experience; not tested here].
- **Ritual considered defective or disrespectful.** Some priests and elders hold that a mantra said with the wrong accent is not effective or is harmful, and that mantras come only through a teacher by ear [U]. Whether and how strongly the family's priest holds that is a scholar-and-family matter. The risk is greatest for Vedic mantras in a shraddha, a wedding or an upanayanam, where a priest hears the user.
- **Misleading authority.** An AI voice that sounds like a vadhyar may be believed. Doc 07 already requires an "AI" label and no AI mantra voice; this risk is why.
- **Where it matters less.** A classical stotra or a Tamil or Sanskrit hymn that the family would sing as a song is far less sensitive than a Vedic mantra [U].

### What a scholar must judge, and a listening test that would settle it

Judgements only a scholar can make: whether lack of svara makes each mantra class unacceptable for home use; whether the visarga echo, pause placement and vowel length are acceptable for the target sampradaya; whether a learner should ever practise with a synthetic voice; and where the line is between a study aid and a ritual voice.

A fair test needs a GPU machine with huggingface.co reachable, which this container lacked:

1. 20 short items: 8 Vedic mantras (including 2 each from Rigveda, Krishna Yajurveda Taittiriya and Samaveda, plus one sankalpam line), 8 classical stotras, 4 Tamil Prabandham or Sanskrit verses the family sings.
2. Render each with Vāgdhenu (with and without the accent marks in the input), and have a scholar of the target tradition record the same items.
3. Blind listening by 2 or more scholars per tradition, rating each item: accent, pronunciation, pauses, acceptable for practice (yes/no), acceptable for a ritual (yes/no), and the exact syllables that are wrong.
4. Run Su-śrotā on the scholar recordings to see how often the ASR flags correct Vedic recitation, which shows how it would score a good learner [D].
5. Pre-agree the pass mark: for example zero "acceptable for ritual" for Vedic items would confirm the verdict above.

## 5c. Could it be extended to learn svara, and what else makes Vedic recitation complete?

Prab's question: suppose we get the rights to, or commission, recordings by a live vadhyar for each sect, and train on them. Can Vāgdhenu be extended to svara, and once svara works, is anything else missing?

**Short answer: possible in principle, but it is a new research and data project, not a small extension. The authors already tried the obvious route and it failed. Svara would then be one item on a long list, and a scholar, not an engineer, decides when the list is done.**

### What the authors' own report says about adding pitch [V, tech report]

- **Tried and failed:** a text-side pitch or "swara" token fed into the model. Result: "DEFINITIVE NEGATIVE ... never re-attempt". The reason given: the model fills in missing audio using the reference clip's own pitch, so a pitch token gives it nothing new to learn from (E68, §14) [V].
- **Tried and failed:** a second route that trains a conditioner but "cannot control" pitch: "DEAD END" (E78) [V].
- **What works:** supply a reference clip that already has the pitch pattern you want, and the output copies it roughly one for one [V]. For Vedic text this does not help us: we would need a reference for every mantra, and the model would copy that clip's pitch only for text of the same shape [D].
- **What the authors say would be needed:** "a different architecture" with an explicit duration predictor and length regulator, designed on paper (`vrutta_conditioning_arch.md`) but "currently unbuilt" and gated behind a go/no-go test [V]. That design is for poetic metre, not svara [V: stated purpose; U: whether it would carry over].
- **Earlier attempts, also dropped:** StyleTTS2, VITS2 and Matcha-TTS lines hit a ceiling on conjuncts and prosody before IndicF5 [V, report]; CosyVoice3 and Indic-Parler were tried and dropped [V, report list].

### What extending it would involve [D unless marked]

1. **Architecture.** Replace "copy the reference" with explicit controls: per-syllable duration and pitch (accent class: high, low, falling, plus the Vedic melodic variants) as inputs the model must obey. Either rebuild the Vāgdhenu model with the unbuilt design above, or use a model family that is built for explicit pitch and duration control (for example FastSpeech-style or VITS-style models). I have not tested any of these on Sanskrit [U].
2. **Data.** Recordings by a qualified reciter of each target tradition, with the text marked with accents by a scholar, force-aligned to the audio, and the pitch contour extracted. The report's own experience: about 5 hours of one voice gave classical chant at the author's quality, and a 25-hour plan was left unfinished at about 3 hours recorded [V, report]. Vedic svara is a harder target, so my guess is tens of hours per tradition with accent marks checked line by line [U guess]. Scholars rather than engineers set the real number.
3. **Fine-tune or retrain?** The authors fine-tuned IndicF5 on 5 hours of classical chant [V]. Fine-tuning the existing model can teach a new voice and a new style, but the report shows it will not give pitch control [V]. So real svara control means retraining with a new input design, not another fine-tune [D].
4. **Compute.** The authors trained on two 48 GB RTX A6000 GPUs [V, report]. A retrain of this scale is within a few GPU-weeks on similar hardware [U guess]. Cost is small next to scholar time.
5. **Rights.** Code is Apache-2.0 [V]; the weights' chain (IndicF5 gated page, NVIDIA vocoder terms) is unclear (section 3) [V]. A new model trained on a vadhyar's recordings needs a **written licence from the reciter** covering model training, the synthetic voice, and commercial use in the app, plus a decision about their name and credit. A copyright transfer is stronger than a licence but is a legal matter, and the vadhyar's community may have views on a recitation tradition being turned into a synthetic voice [U; legal and scholar advice needed].
6. **A different route that fits the existing rule.** Scholar recordings played back as recordings (Prab's current decision) need none of the above. Synthesis only adds value for mantras that are not recorded, and the doc 04 rule already says no AI-written mantras [V, doc 04]. So the real question for svara synthesis is whether the product needs it at all [D].

### Beyond svara: what else completes Vedic recitation [U until a scholar confirms each]

| # | Item | Why it is on the list |
|---|---|---|
| 1 | **Svara itself**, shakha by shakha | Different shakhas and Vedas treat accents differently (a search snippet says Rigveda and Yajurveda differ on svarita [U]) |
| 2 | **Recitation modes**: samhita (continuous), pada (word by word), krama, jata, ghana and others | Home rituals mostly use samhita, but the pada and krama habits shape the pauses [U] |
| 3 | **Sandhi and Vedic-specific joining rules** | The Vedic text has its own exceptions; the tool's classical visarga rewriting (section 5b) may change them [V: tool rewrites; U: exceptions] |
| 4 | **Rules in the Prātiśākhya** (the shakha's own pronunciation manual; Taittirīya Prātiśākhya for Taittiriya) | Defines letter-by-letter pronunciation, nasalisation and lengthening [U] |
| 5 | **Special sounds**: jihvāmūlīya and upadhmānīya (breath sounds before k and p), the Vedic retroflex ḷ, nasalised vowels, anusvara and visarga variants | The tool has a convention for some of them [V] but it is the classical one [U] |
| 6 | **Special rules of the Taittirīya Saṃhitā text** (marks, repeats, pauses) | Must be listed by a scholar of that text; I cannot name them reliably [U] |
| 7 | **Tempo and breath**: slow, even pace, where to breathe, pause lengths | A vadhyar varies pace by ritual step [U]; the tool has one fixed pace [V] |
| 8 | **Tamil-region and family habits** | Local accent, teacher lineage, and which version of a mantra the family uses [U] |
| 9 | **Hand and body practice** where traditions use it (for example hand gestures with Samaveda singing) | Not audio, but part of the tradition [U] |
| 10 | **Text edition**: the exact version and accent marks of each mantra in the sutra the family follows | A recording is only right against a named text (doc 03) [D] |
| 11 | **Sankalpam slots**: names, gotra, date and place said inside the mantra rhythm | Needs the recording design question in doc 06 (open) [V] |
| 12 | **Transmission**: tradition often requires learning from a teacher by ear | Whether an app may teach it at all is the family's and scholars' decision [U] |

### Who validates, and what only a scholar can judge

- Each mantra and each recording, **per shakha and per sampradaya**, by a named scholar who holds that tradition, not one general reviewer.
- Whether a synthetic voice is acceptable at all for Vedic mantras, even if the sound is perfect. This is a religious judgement, not an engineering result.
- The sign-off should be recorded per item, with the scholar's name, the date and the text edition (doc 03's review fields) [D].

### Infographics and the Ahobila Mutt

I have **not** produced the Vadakalai and Thenkalai infographics in this PR. One caution I can give now [U, to be confirmed by a scholar]: as far as I understand, the Ahobila Mutt is a Vadakalai institution, so it would be an authority for the Vadakalai tilak and not for Thenkalai. A Thenkalai infographic needs its own authority, which a scholar must name. Whichever mutt is used, the source for each marking must be a document I have read, not my memory.

## 6. Where it could help, ranked

1. **Metre check on classical verse text** (`chandas_labeler.py`, `tts_meter.py`): offline, free, catches a wrong or missing syllable in a stored stotra. I ran the labeler on the Gita 4.7 verse and on Vasudevasutam and got the expected 32-syllable scans [V]; I did not verify the detected metre names [U]. Use only for classical verse, with a scholar spot-check.
2. **Script routing**: `prep_text.py` handles Devanagari, Kannada, Telugu, Tamil, Malayalam, Grantha and Roman input [V, Vāgbodhinī page]. Tamil and Grantha matter for SriVaishnava texts. Not tested by me [U].
3. **QA of scholar recordings**: run Su-śrotā offline on each scholar recording and compare to the approved text; large mismatch means the text or recording needs a look. About 4.4% character error on in-the-wild audio and about 6% on Bhagavata chant [V, ASR card], so it will also false-alarm. Treat as a triage list for humans [D]. Self-host only; licence of the ASR unknown (3).
4. **Practice for classical stotras for users**: possible later as a separate "Chant practice" feature, self-hosted, with explicit consent. Not for Vedic mantras.

## 7. The three alternatives, briefly

Competitor pages I could read are marketing pages; I did not install or use the apps.

| App | What I verified | Sankalpam and chanting |
|---|---|---|
| **I-Purohith (AI Purohith)** | The Play Store URL Prab pasted returned 404 [V]. Searching found other apps named Purohit but I could not confirm which is meant [U] | Prab's text says it generates sankalpam from location, panchang, gotra and family names with audio playback. **Unverified**; I could not find the page |
| **Hindu AI** (Spirituality Labs, Singapore) | Site FAQ: Gita answers, panchang (tithi, nakshatra, yoga, "North Indian Hindu calendar conventions"), Kundli, aartis, bhajans [V] | No sankalpam feature listed. Audio is Gita chapters 1 to 9 "recited in Sanskrit, then explained in simple Hindi" [V]. Whether recorded or synthesised is not stated [U]. North Indian conventions are a poor fit for Tamil SriVaishnava |
| **DharmaChat** (Bengaluru) | Scripture Q&A, shloka finder (173 verses), trivia, "personalised stotras and prayers"; mobile app "coming soon" [V] | No chanting audio or sankalpam listed. It offers to *create* stotras with AI, the opposite of our store-only rule [V] |

So among the three, I could not find any that does the Vadhyar's job (personalised sankalpam from gotra, sutra and panchang, with scholar-recorded Vedic audio). The only one that claims it (I-Purohith) is the one I could not verify.

## 8. Scholar checklist additions (all unverified; Prab's pasted Gemini text)

These are **claims to confirm or correct**, not facts for the app. They also go on the checklist in doc 06.

**Tilak and attire**
1. Smarta: tripundra of three horizontal vibhuti lines, often with a central kumkum or chandan dot; white unstitched veshti in panchakacham style with angavastram, bare chest.
2. SriVaishnava: urdhva pundra (tiruman) with a central srichurnam line; Vadakalai U-shape and Thenkalai Y-shape reaching the nose bridge; white veshti and angavastram; saffron only for ascetics (jeeyars).
3. Madhva: gopichandana lines with a thin black angara line and an akshate dot; white or natural silk dhoti; saffron reserved for ordained swamis (Ashta Mathas).
4. Does the avatar (doc 07) need different clothing per sampradaya and per occasion, and who approves the art?

**Veda and shakha splits**
5. Rigveda: Shakala shakha, Ashvalayana sutra; claimed common among certain Smarta, SriVaishnava and especially Madhva families.
6. Krishna Yajurveda: Taittiriya shakha with Apastamba or Bodhayana sutra; claimed most common in South India across all three sampradayas.
7. Shukla Yajurveda: Kanva or Madhyandina with Katyayana sutra; claimed rare in the South.
8. Samaveda: Kauthuma or Jaiminiya shakhas, sutras given as "Drahyayana or Gobhila" in the text; the Gobhila link in particular should be checked. Claimed in some Smarta and SriVaishnava lineages.
9. The Gemini text says shakha governs "exact pronunciation, pitch (svara)". Confirm, and ask the scholar how svara differences are taught, so that recordings are made per shakha.

**Recitation questions raised by this evaluation**
10. Which parts of the SriVaishnava home ritual are Vedic (svara required) and which are classical or Tamil Prabandham (no svara)? Recitation of Divya Prabandham follows Tamil melodic conventions, not Sanskrit pārāyaṇa, so Vāgdhenu should not be assumed to fit it either [U].
11. Would a scholar accept an AI-chanted classical stotra as a practice aid if labelled? Where is the line?
12. Who owns the rights to scholar recordings, and may we run them through an ASR for QA?

## 9. Open decisions for Prab

1. Confirm the verdict: Vāgdhenu stays out of ritual recitation. (Recommended.)
2. Should I ask the Vāgdhenu author for a licence statement on weights, generated audio and voice, and an opinion on a Vedic roadmap? Costs one email, commits us to nothing. Needs Prab to send or approve it.
3. Do you want a one-day prototype later on a GPU machine you control (huggingface.co must be reachable): chant ten classical stotras and score ten scholar recordings, with a scholar listening?
4. If svara synthesis is wanted at all: commission a scoped research feasibility study first (a few hours of one reciter, one tradition, scholar-annotated), before any larger recording or legal commitment.
5. Is Divya Prabandham (Tamil) in scope for the Vadhyar's recitation, and if so who records it?

## Sources read in this task

Repo, LICENSE, README, `docs/TECH_REPORT.md`, `src/prep_text.py`, `src/chandas_labeler.py`, `src/limits.py`, `demo/README.md` (github.com/prathoshap/vagdhenu, commit 8bd7733); Hub cards for prathoshap/vagdhenu, prathoshap/sushrota-sanskrit-asr and ai4bharat/IndicF5; prathosh.in/vagbodhini; NVIDIA/BigVGAN README and LICENSE; Hacker News item 48896149 (first part of the thread only, the rest was not read); hinduai.app (site data), dharmachat.in. Not read: the PDF paper, the sushrota-sanskrit-asr GitHub repo, the full HN thread, the competitor apps themselves.
