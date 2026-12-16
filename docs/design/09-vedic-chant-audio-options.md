# 09. Options for correct Vedic chant audio (with svara)

Date: 2026-12-16. Status: **survey for Prab to react to. Nothing is decided and nothing is built.**
Tags as in the README: **[V]** read on a primary page or run in this task, **[U]** unverified (memory, a search snippet, or a page I could not open), **[D]** my judgement.
Builds on doc 07 (decision: mantras are scholar-recorded only, section 7.16) and doc 08 (Vāgdhenu is a no-go for Vedic mantras).

## 1. Plain-language answer

**There is no software today that I could verify will pronounce Vedic mantras with correct svara.** Every option that does give correct svara is a *human recording*. The realistic choices are:

1. **Commission recordings from named scholars** (ghanapathis and vadhyars) under a written licence. This is the only route that is both correct and legally clean. It is also the slowest and most expensive. **[D] Recommended for v1.**
2. **Reuse existing archives** (Vedamu, temple and mutt sites, Internet Archive). They hold hundreds of hours, but I found **no clear reuse licence on any of them** [V for Vedamu's home page, U for the rest]. Good for *research and as a reference while briefing scholars*, not for shipping inside a paid app without written permission.
3. **Academic speech datasets** (IIT Bombay's Vāksañcayaḥ, Vedavani). They help machines *recognise* Sanskrit and Vedic recitation. They do not make a machine *speak* with svara. Licences are restrictive or missing.
4. **Commercial voice cloning** copies a voice's sound, not the rules of the chant. The one vendor I read (ElevenLabs) only lets a person clone **their own** voice, even if someone else consents [V]. It also conflicts with Prab's "scholar-recorded only" rule.
5. **Pronunciation scoring**: the app can track the pitch of a learner's voice and draw it over the scholar's recording, with no new AI model, using open-licence libraries. It can plausibly show "higher / lower / falling" per syllable. It cannot judge correctness the way a teacher can. Use it as a *compare-and-listen aid*, not a grade [D].

Nobody has published, as far as I could find, a Vedic text-to-speech that is svara-aware. I searched and found none [V: absence in my searches, not proof].

## 2. Terms, briefly

- **Svara**: the pitch accent of each syllable in Vedic recitation. The tradition treats a wrong accent as an error, not a style [U, to be confirmed by a scholar].
- **Udātta**: the "raised" accent. **Anudātta**: the "not raised" (low) accent. **Svarita**: the "sounded" accent, usually a fall from high to low within or after a syllable [V for the three names, Wikipedia "Vedic accent" and an ACL 2025 paper abstract: "udātta, anudātta, svarita"; U for the exact pitch shape]. Which marks denote which accent differs by Veda and shakha [V, same ACL paper abstract notes one Veda's term differs in another].
- **Saṃhitā pāṭha**: the continuous recitation, as in daily ritual. **Pada**: word by word. **Krama**: words in overlapping pairs (1-2, 2-3, ...). **Ghana**: an elaborate interwoven pattern for memorisation. **Ghanapāṭhin**: a person trained to recite in ghana [U for the patterns; V that Vedamu lists "different modes" of recitation].
- **Śruti / tonic**: the reference pitch a chanter holds. Svara is *relative* to it, not an absolute note [U].
- **Forced alignment**: software that lines up a recording with its text to give a start and end time for each syllable.
- **F0**: the fundamental frequency, the number a pitch tracker gives for "how high is this voice right now".

## 3. Option 1: human recordings by scholars

**What exists to hire [U for all availability, rates and terms]**: I did not find a price list or a clear "commission us" page for any of these, and I did not contact anyone. Starting points to *ask*: independent ghanapāṭhins and vadhyars in Prab's own sampradaya network; veda pāṭhaśālās (traditional Veda schools) and their gurus; Sri Sathya Sai Veda Pratishtan (the Vedamu publisher, 415+ hours [V]); Sringeri Vidya Bharathi Foundation, whose newsletter describes priests demonstrating oral recitation [V from a search snippet, U for services]; Kanchi mutt's Kamakoti site, which hosts an audio gallery [V from snippet, U for reuse terms]; Arsha Bodha Center's chanting videos [V from snippet]. Commercial devotional labels also record Vedic chanting (for example Giri's Vedic chants page [V from snippet]); they own their recordings and would be a licensing, not a commissioning, conversation.

**Why this is the right v1 route [D]**: the recording is the correctness. A scholar listens, accepts or re-takes, and signs off. It matches doc 07 7.16 and Apple's 1.1.5 concern about misquoted religious texts (doc 05).

**Costs and schedule [D, no verified quotes]**: the biggest unknown in the project. Ask for quotes per finished minute, not per hour of studio time. Include re-takes and review time.

### How to structure a recording programme [D]

- **Script first**: the scholar records from a locked text that carries svara marks and a citation (doc 03). The scholar corrects the *text* before recording, not after.
- **Segments, not whole rituals**: one file per mantra, and for the sankalpam one file per fixed phrase, so the app can assemble a ritual (doc 03) and play any piece alone.
- **Takes per mantra**: (a) normal pace, (b) slow take, recorded as its own performance. Do not rely on slowing the normal take, because stretching can distort pitch (doc 07 7.12). (c) Optionally word-by-word (pada style) for learning [U whether the tradition teaches it this way for each mantra].
- **Per shakha and tradition**: Taittiriya Krishna Yajurveda recordings are separate from Rigveda or Samaveda sets; Divya Prabandham (Tamil) is a separate programme with its own reciters, since it is sung, not Vedic-accented [U]. Record per tradition the household actually follows (doc 07).
- **One fixed tonic per reciter**: record a few seconds of the reciter's tonic at the start of each session so pitch tools can normalise later [D].
- **Technical spec**: quiet room, one close microphone, 48 kHz / 24-bit WAV masters, no reverb or effects on the master, room tone captured, slate each take with its ID [D]. Keep masters; ship compressed copies.
- **Metadata per file**: mantra ID, text version, shakha, reciter, date, tempo (normal, slow), scholar sign-off, licence ID. This feeds the rights register in doc 03.
- **Syllable timings**: after recording, produce a start and end time per syllable (doc 07 "follow along" highlighting). Use forced alignment as a *draft* then have the scholar or an assistant correct it (section 8). Vedic text with accent marks may need the aligner's text normalised first; Su-śrotā's own pipeline drops Vedic accent marks for that reason [V, repo snippet] and any alignment approach needs checking on real recordings [U].
- **Sankalpam slots** (gotra, nakshatra, tithi, place): record each value as its own clip *inside a carrier phrase* so the pitch and rhythm join naturally, or show those slots as text only (the open question in doc 07 7.16) [D]. A scholar must say whether spliced audio is acceptable.

### Licence, consent and rights [D, a lawyer must review]

I am not a lawyer and did not verify Indian or US law here. Ask for:

- A written agreement that names the recording, the reciter and the scholar who approved it.
- **Who owns the recording** (assignment) or an **exclusive or non-exclusive licence**, worldwide, for use inside the app, including offline copies and the App Store. Say whether it covers future apps by Prab.
- **Credit** ("Recorded by ...") as doc 07 promises.
- **AI and cloning clause**: say explicitly whether recordings may be used to train, fine-tune or clone any model. Default: **no**, unless the reciter agrees in writing, and then only for named purposes. This protects the reciter and keeps Prab's "scholar-recorded only" promise honest.
- **Withdrawal and religious-sensitivity terms**: what happens if the reciter or their guru later objects, or if an error is found.
- **Payment**: flat fee, revenue share, or donation to a pāṭhaśāla. Ask the scholar what they prefer.
- **Third parties in the audio**: group chants, accompanists, temple venues and background voices all carry their own rights.

## 4. Option 2: existing recordings and archives

| Source | What it holds [V unless tagged] | Licence found | Verdict for the app |
|---|---|---|---|
| Vedamu.org (Sri Sathya Sai Veda Pratishtan) | "Over 415 hours" of Vedic chanting, including complete saṃhitā pāṭha of Śākala (Rigveda), **Taittirīya (Krishna Yajurveda)**, Kāṇva, Kauthuma (Sāmaveda) and Śaunaka (Atharvaveda), over 178 hours, plus other pāṭha modes "in a representative way". Offers mobile apps, downloads in zipped form [V, home page] | **None stated on the home page** [V]. Terms pages not checked [U] | Best-looking single source for Taittiriya. **Ask the Pratishtan in writing** for a licence. Until then use as a reference only |
| archive.org items (for example "Sacred Vedic Chants of India", Sandeepany students' Taittirīyopaniṣad, Taittirīya Saṃhitā uploads) | Individual uploads | Search snippet says the first is marked Public Domain Mark 1.0 [V snippet]. The Mark describes the uploader's claim, not a verified rights chain [D]. The others showed no licence in snippets [U] | Do not rely on these for shipping. Quality and shakha vary [U] |
| shaivam.org audio gallery ("Complete Krishna Yajurveda Taittirīya Śākhā chanting") | Free listening [V snippet] | Not read [U] | Reference only until written permission |
| Kanchi mutt (kamakoti.org), Sringeri (SVBF), Arsha Bodha | Audio and video galleries, mostly devotional and teaching content [V snippet] | Not read [U] | Possible partners: ask. Do not scrape |
| YouTube playlists (Taittirīya ghana, krama, "Vedamu" channel) | Large amounts of ghana and krama recitation [V snippet] | Platform licence only; the uploaders' rights unknown [U] | Useful to **hear** accepted styles. Never download for use in the app. YouTube terms and copyright apply |
| Commercial labels (Giri, Anand Audio and others) | Commercial devotional albums [V snippets] | Copyright reserved [U] | Licensing deal, not free |
| AIR (All India Radio) and Sangeet Natak Akademi archives | Not checked | Unknown | **Unverified.** I did not find or read anything on these. Ask Prab's scholar contacts |
| TTD / SVBF / SVVU teaching recordings | Not read beyond search snippets | Unknown | **Unverified.** TTD and Sri Venkateswara Vedic University are named in the Vedamu text as institutions [V], but I did not find their audio terms |

**Takeaway [D]**: archives are plentiful but their reuse terms are unclear or absent, and several are uploaded by devotees, not rightsholders. Treat each as a *request for permission*, which a friendly institution may well grant, particularly for a respectful, credited, religiously-minded use.

## 5. Option 3: academic and open work on Vedic speech

| Work | What it is [V] | Licence and access [V] | Svara-relevant? | Maturity |
|---|---|---|---|---|
| **Vedavani** (ACL 2025, Sujeet Kumar, Pawan Goyal and co-authors) | 54 hours, 30,779 labelled clips from **Rigveda and Atharvaveda**. ASR benchmark; IndicWhisper best of those tested | Hosted on Google Drive from the GitHub README. **No licence stated** in the README [V]. A related paper says it is "single-source group chants" [V: that paper says it, I did not check] | README says transcripts contain "prosodic markers aligned with audio" [V]. Not tested for pitch accuracy [U]. **No Taittirīya** | Research benchmark, 2025 |
| **Vāksañcayaḥ** (IIT Bombay, 2021) | 78+ hours, 45,953 sentences of Sanskrit read speech: "readings of various texts spanning many Śāstras", stories, radio, discourse | **CC BY-NC 4.0**, download by form [V] | Not described as Vedic chant [V]. Non-commercial licence blocks use in a paid app [D] | Established ASR corpus |
| **ShlokaDhara** (arXiv 2610.26929) | 43 hours, multi-speaker corpus of **classical metre** (chandas) verse; best TTS in their test was XTTS-v2 by an automatic quality score | Authors say they "will publicly release" it [V]; no licence yet [V]. XTTS-v2's own licence not checked [U] | **No.** The paper itself says Vedic pitch accent "differ fundamentally" from the metre it targets [V] | Preprint |
| **Vāgdhenu / Su-śrotā** (IISc) | Doc 08 | Doc 08 | No svara (authors say so) | Doc 08 |
| "Vedic Swara Recognition System: A Move towards Vedic Chanting" (ResearchGate listing) | Title and a snippet about notes "strictly bound by rules" [V snippet] | Could not open [U] | Title suggests yes; method and accuracy **unknown** [U] | Unknown |
| Other work in my searches (handwritten Vedic text recognition, brain-activity studies, a "Digital Veda" humanities paper, Prabhupadavani translation speech data) | Titles and abstracts only [V snippet] | n/a | No | n/a |

**Takeaway [D]**: data for Sanskrit *recognition* exists, with restrictive or missing licences. I found **no dataset or model that labels or generates svara for Taittirīya recitation**. If Prab wants that, it is a **research collaboration** (for example with a Sanskrit-speech group at an IIT, or the Vedavani authors) using **consented scholar recordings**. I did not contact anyone and cannot verify any group's interest.

## 6. Option 4: commercial text-to-speech and voice cloning

| Vendor | What I read [V] | Svara support | Terms that matter |
|---|---|---|---|
| **ElevenLabs** | Free plan: non-commercial use only; paid plan: commercial use allowed, subject to its Prohibited Use Policy [Terms of Service]. **Professional Voice Clone: only of your own voice, with identity verification; "even with their consent, you cannot clone someone else's voice"**. Instant clone: you must confirm you hold the rights and consent [docs] | **Not verified.** I did not check which languages and whether Sanskrit is covered [U]. No claim of Vedic accent anywhere I read | A scholar could clone their *own* voice on their own account and share it with Prab by link [V, ElevenLabs docs], but that still synthesises text the model does not understand as Vedic accent [D] |
| Google Cloud, Microsoft Azure, Amazon Polly, Apple system voices | **Not checked** in this task | Unknown [U] | Check language lists and any custom-voice terms before relying on them |
| Open models (XTTS-v2, F5-TTS/IndicF5 and others) | Doc 08 for IndicF5 and its gate; others not read | Unknown [U] | Licence per model; several restrict commercial use [U] |

**Why cloning is the wrong tool for mantras [D]**: a cloned voice reproduces *timbre*. Pitch accent comes from the text and the model's training. A model trained on scholar recordings would still not know which syllable is udātta unless the text carries svara marks and it was trained to use them. There is also a trust problem: users would hear a synthetic "scholar" chant. This contradicts decision 7.16.

**What speech technology is good for here [D]**: the **guidance voice** that explains steps (doc 07 7.12), clearly different from the chanting.

## 7. Option 5: pronunciation scoring without a new model

Question: can the app compare a learner's pitch to a scholar's recorded reference? **Yes, as a visual aid. [D, not prototyped]**

**Method**
1. At content time, run a pitch tracker over each scholar clip and store the contour, normalised to semitones above that reciter's tonic. Store syllable boundaries from section 3.
2. On device, record the learner (the audio never leaves the phone), run the same tracker, normalise to the *learner's* own tonic (a few seconds of a held note, or the median pitch), and align the learner's audio to the reference with **dynamic time warping** on audio features. No text model or training is needed.
3. Draw the two contours on one screen and mark each syllable "learner higher / lower / falling like the reference" within a tolerance.

**Library licences [V from PyPI metadata, 2026-12-16]**

| Library | Licence | Fit |
|---|---|---|
| librosa (includes pYIN pitch tracker) | ISC | Fine for prototyping. Python, not iOS |
| CREPE and torchcrepe (neural pitch tracker) | MIT | Fine. Heavier; Core ML port needed [U] |
| Montreal Forced Aligner | MIT | Offline alignment tool for content work. Sanskrit acoustic model availability **not checked** [U] |
| Praat-Parselmouth, aubio | **GPLv3** | **Avoid inside the iOS app** [D]: GPL conflicts with App Store distribution of closed code. Fine for offline content tooling |

An iOS implementation would likely use a self-written YIN or pYIN pitch tracker (the algorithms are published and simple) or a Core ML conversion of a model [U, effort not measured].

**Limits [D, to test with scholars]**
- Pitch trackers make octave jumps and fail on breathy or noisy voice.
- Accent is relative, so women, men and children need normalising; learners with no tonic control produce noisy contours.
- Svarita is a *shape* within a syllable, harder than udātta versus anudātta.
- A contour match does not prove right syllables or right text. Add a separate check for the text (Vāgbodhinī style, doc 08) only for non-Vedic verses.
- **Apple and ethics**: recording the learner's voice is personal data (doc 05). Keep it on device, delete after the session, and say so.

**Validation**: have a scholar label svara on ten mantras, run the tracker, and see how often the app agrees with the scholar. Do this before any feature ships [D].

## 8. Option 6: existing apps and how they do it

I did not install any app. Everything below comes from store listings, search snippets and the one vendor page I read.

| App | What it claims or shows | How it does audio | Verified |
|---|---|---|---|
| **Tharpanam Rituals** (ssptech.net, iOS and Android; Google Sites page) | "Complete personalized audio for given tharpanam dates"; ancestor names and gotras entered once and the audio "instantly personalized"; sankalpam computed from location and date; procedures for Saivites, Vaishnavites, Vadakalai, Thenkalai and Smarthas; Rig and Sama Veda procedures; reminders; "prepared by vedic scholars" [V, the vendor's own page]. The privacy policy says users **record their ancestors' names in their own voice**, stored locally [V] | Scholar procedures plus user-recorded name clips; looks like segmented audio with personal slots [D, inferred] | Marketing claims unverified; I did not hear the audio [U] |
| **Vedamu** (Android and iOS per its site) | Reading and listening to 415+ hours of recitations [V] | Recorded archive | Quality and svara not assessed [U] |
| **Amavasya Tharpanam & Mantras** (iOS listing) | "Ritual chants ... in Sanskrit and other Indian languages by renowned scholars" [V snippet] | Recorded | [U] |
| **Taittiriya Upanishad** (iPhone listing) | Small lessons; "practice phrases after authentic recordings" [V snippet] | Recorded; no scoring mentioned | [U] |
| **Tharpanam basic** (Android listing) | Text mantras in Tamil and English [V snippet] | Text only | [U] |
| **TTV Vedic Chanting Pro** (a Facebook post) | Learn Vishnu Sahasranama: clear pronunciation, small lessons, speed control [V snippet] | Recorded | [U] |
| **SaiVeda.net** | "Easy way to learn and chant Vedic mantras" with a pronunciation guide and audio [V snippet] | Recorded | [U] |

**Pattern [D]**: every app I could see uses *recorded audio*, not synthesis. None claims to score svara. Prab already researched the "Tharpanam app" in an earlier project; **Prab, if you can share that research, I will compare it with this table** (what the app does with ancestor-name audio is directly relevant to the sankalpam slot question).

## 9. Comparison

Accuracy for svara is the question that matters. Cost and effort are rough relative ranks, not quotes [D].

| Option | Svara accuracy | Licence and commercial use | Cost | Effort | Runs where |
|---|---|---|---|---|---|
| 1. Commission scholar recordings | **Correct** (scholar signs off) [D] | Clean if the agreement is written | High, per minute | High; long lead time | Pre-recorded audio files on device or CDN |
| 2. Reuse existing archives | Probably correct, **unchecked** [U] | **Unclear or absent** on every source I read | Low if permission is granted | Medium: ask each owner | Files |
| 3. Academic datasets | n/a for output; ASR only | Missing (Vedavani) or CC BY-NC (IIT Bombay) | Free | Research effort | Offline training |
| 4. Commercial TTS / cloning | **Unverified; no Vedic accent claim found** | Paid plans allow commercial use; own-voice cloning only (ElevenLabs) | Subscription | Low to try | Server (cloud API) |
| 5. Pitch compare with reference | Coarse hints only [D] | Library licences fine, avoid GPL in app | Low | Medium; needs scholar-labelled test set | On device (privacy) |
| 6. Copy what apps do | Same as option 1 or 2 | Same | Depends | Depends | Files |
| Vāgdhenu (doc 08) | **None** (authors: no svara) | Chain unclear (doc 08) | Free | Medium | Server GPU |

## 10. Recommendation

**v1 [D]**
1. **Scholar-recorded only**, as decided. Start with a **pilot**: one scholar, about ten Taittirīya mantras from the first ritual in scope, recorded as normal and slow takes with the full metadata in section 3. Judge the process, not just the audio: time per mantra, how many re-takes, how the scholar wants to be credited and paid.
2. **Ask Vedamu / Sri Sathya Sai Veda Pratishtan and one mutt or foundation for written permission** to use or link existing recordings. A yes shortens the schedule. A no costs one email.
3. **Written agreement from day one** with the AI/cloning clause (section 3).
4. Keep **timing data per syllable** so the app can highlight text while a recording plays. This is useful even with no scoring.

**Later [D]**
- **Pitch compare** feature, after a scholar-labelled test set shows it is reliable, framed as "compare your pitch with the recording".
- **Research collaboration** for svara-aware recognition or synthesis, with consented scholar data, if Prab wants correctness at scale.
- **Divya Prabandham programme**, with its own reciters.

**Not recommended [D]**: synthetic mantras, voice cloning of scholars, scraping archives or YouTube, or any claim of "AI-verified pronunciation".

## 11. Questions for scholars

1. Which shakha, sūtra, and recitation tradition (region, school, teacher lineage) should the first set follow? Which accent marks (the script convention) does that tradition use on the text?
2. Is the saṃhitā recitation enough for household rituals, or does any ritual need pada, krama or ghana?
3. What does **correct** mean for each accent in this tradition? How wrong is "wrong" (for example, is a flattened svarita acceptable for beginners)?
4. Is a **slow take** performed differently from the normal take (for example, extra pauses between words), and how would you record it?
5. Which mantras may be **split into segments** without breaking sandhi or rhythm, and where must the full verse be one take?
6. For the sankalpam: may fixed phrases and variable slots (gotra, nakshatra, tithi, place) be recorded separately and joined? If not, how should we do it?
7. Should the recording be by a ghanapāṭhin, a vadhyar who conducts rituals, or both?
8. Who must approve the final audio (you, your guru, a pāṭhaśāla)? How long does review usually take?
9. Are there mantras the tradition does not allow to be recorded, shared, or heard by non-initiates? Which are meant only for men, or only for the initiated?
10. Are you willing to be credited by name? Do you consent, or not, to any use of your recordings to train or build an AI voice?
11. What payment or support do you prefer (fee, share, a donation to a pāṭhaśāla)?
12. Which existing recordings do you consider **reliable references**, and who owns them?
13. Is a visual pitch display useful for students, or does it mislead them away from learning by ear?
14. Which Divya Prabandham reciters or schools should we consult for the Tamil programme?

## 12. What I could not verify

- No pricing or availability for any scholar, institution or studio.
- Reuse terms for Vedamu, the Internet Archive uploads, shaivam.org, Kanchi, Sringeri, Arsha Bodha, TTD, SVVU and AIR (none read, or none stated).
- Whether the Vedavani data is usable commercially (no licence stated).
- The content of "Vedic Swara Recognition System" (could not open).
- ElevenLabs' Sanskrit coverage, and the voice-cloning terms of every other vendor.
- arXiv was blocked from this container's shell, so I read only the abstract and related-work text of ShlokaDhara and Vedavani via a web fetch tool, not their full methods.
- All claims about the tradition (svara meaning, recitation modes, who may recite) are [U] until a scholar reviews them.
