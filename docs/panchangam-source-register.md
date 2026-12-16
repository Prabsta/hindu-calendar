# Panchangam source register (Tamil and SriVaishnava focus)

Researched 2026-12-16. Status tags: **[V]** verified on a primary or publisher page fetched today, **[S]** seen only on a secondary or vendor page, **[U]** from memory / not verified. Drik Panchang pages were not read for date comparisons, so the Drik-vs-SriVaishnava date differences below are rules, not checked dates.

## 1. Is there an official government panchang?

Yes, with caveats.

| Item | Detail |
|---|---|
| Publisher | Positional Astronomy Centre (PAC), Kolkata, under the India Meteorological Department / Ministry of Earth Sciences [V] |
| Product | **Rashtriya Panchang** (national panchang), published yearly since Saka 1879 (1957-58 CE). Computer-computed tithi, nakshatra, yoga, planetary transits, sun/moon rise and set for four metros, Julian date, Kali Ahargana, moon phase table [V] |
| Method | Modern drik (observational/astronomical) calculation; the page says the aim is to unify regional practice on "a modern scientific basis" [V]. The Calendar Reform Committee (1955) background is [U] |
| Languages | Hindi, English, plus Assamese, Bengali, Gujarati, Kannada, Malayalam, Marathi, Oriya, Punjabi, Sanskrit, Tamil, Telugu, Urdu [V] |
| Obtain | Print copies at IMD Mausam Bhavan (New Delhi) and PAC Salt Lake (Kolkata); the page offers zip downloads for 2017-18 to 2019-20 only [V]. Newer editions: not found, check PAC site |
| Licence | Footer says "Copyright Ministry of Earth Sciences"; no reuse terms stated [V]. Treat as all rights reserved; ask PAC before redistributing data |
| Related | Indian Astronomical Ephemeris (also PAC/IMD) [S: IMD page exists; contents not read] |

Sources: https://mausam.imd.gov.in/imd_latest/contents/rashtriy_panchang.php , https://packolkata.imd.gov.in/ , https://mausam.imd.gov.in/imd_latest/contents/indian_astronomical_ephemeris.php

**Important:** the Rashtriya Panchang is a *reference*, not a de facto authority. Tamil temples and most SriVaishnava mutts follow their own panchangams (section 3). No government source publishes festival dates that the SriVaishnava community treats as binding.

## 2. Computation / licensing for a hosted service

| Option | Licence | Risk for a hosted subscription/MCP service |
|---|---|---|
| Swiss Ephemeris | Dual: AGPL or Professional License. Astrodienst page: AGPL users "place their whole software project under the AGPL or a compatible license"; Professional License is CHF 700, "valid for 6 years", unlimited projects; choice must be made before any public service is activated [V]. A vendor blog (RoxyAPI, not neutral) claims "99 years" [S], so the term conflicts: read the contract PDF | AGPL section 13 (network use) is the trigger for SaaS: serving users over a network means offering them the source of the whole combined work (AGPL text, [U] from memory, confirm with counsel). Practical answer for a closed subscription service: buy the Professional License. Cost is small. Get the contract wording on network service in writing before launch |
| JPL DE ephemerides + Skyfield or similar | JPL data is public domain; Skyfield is MIT [U] | Lowest licence risk; more work (own sunrise, nakshatra, tithi root-finding, ayanamsa). Accuracy is excellent for modern dates |
| Astronomy Engine, Meeus algorithms | MIT / formulae [U] | Same as above; lower precision |

Recommendation: prototype on JPL + Skyfield (or Swiss Ephemeris under AGPL in a private repo) and decide on the CHF 700 licence before any paid or public launch. Keep the ephemeris behind an interface so it can be swapped.

## 3. Source register: Tamil and SriVaishnava

Method key: **Vakya** = traditional table/verse-based arithmetic (Surya Siddhanta lineage), **Thirukanitha** (Tiruganita) = modern astronomical computation (Drik-style), **Drik** = Drik Panchang's computed method.

| # | Publisher | Sampradaya | Method | Obtain | Reuse terms | Status |
|---|---|---|---|---|---|---|
| 1 | Sri Ranganathaswamy Temple, Srirangam ("Vakya Panchangam - Srirangam") | SriVaishnava (Thenkalai-leaning temple tradition, [U]) | Vakya [V: Wikipedia says the temple publishes the Vakya panchanga yearly] | Print, temple/srirangaminfo links [S] | Not stated | Partly verified |
| 2 | Sri Ahobila Mutt (ahobilamutt.org) | SriVaishnava, Vadakalai | Not stated on site [V]. Has Online Calendar, Ekadasi Calculator, printed USA/Canada calendar, Alexa skill [V] | Web, print, Alexa | "(c) ahobilamutt.org", no terms [V] | Method **unknown** |
| 3 | Srimad Andavan Ashramam (Srirangam) | SriVaishnava | [U] | [U] | [U] | **Not verified**: not found |
| 4 | Parakala Mutt (Mysore), Vanamamalai Mutt, Ahobila etc. | SriVaishnava | [U] | [U] | [U] | **Not verified** |
| 5 | Pambu Panchangam (Manonmani Vilasam Press, Chennai; since 1883) | General Tamil, widely used by Smartha and others | The 2012-13 edition is titled "Suddha Vakya Panchangam" [V]; Vakya | Print, ~300,000 copies/yr [V] | Commercial publication, copyright applies [U] | Verified |
| 6 | M. S. Pachiappa Mudaliar; Ramanathapuram Vakiya Tamil Panchangam; Hanuman, Hayagreevar, Maruthukudi, Srisailam, Raghavendra Panchangams | Tamil general | Vakya family per Wikipedia list [S] | Print | Commercial | Secondary only |
| 7 | Thirukanitha panchangams (Chennai-tradition; Tiruganita introduced by Chinthamani Ragoonatha Chary, Madras Observatory) [S]. Publisher names (e.g. Thirukkanitha Panchangam from Madras, Tamil Nadu Government almanac) | Tamil, modern | Thirukanitha | [U] | [U] | **Publishers not verified** |
| 8 | Sringeri Sharada Peetham (sringeri.net/gallery/downloadables/panchangam) | Smartha (Advaita) | Method not stated [V]; Wikipedia says Sringeri follows Vakya [S]. A 2026 Telugu filename includes "surya-siddhanta" [V] | Free PDFs: Tamil, Kannada, Telugu, 2009-2026 [V] | No terms visible [V] | Verified listing |
| 9 | Uttaradi Math (uttaradimath.org/panchanga) | Madhva (Dvaita) | Not stated | PDFs [S] | Not stated | Link only |
| 10 | Raghavendra Swamy Mutt, Mantralayam | Madhva | "Tamil Surya Siddhanta Panchangam" for Parabhava (2026-27) [V title] | PDF [S] | Not stated | Link only |
| 11 | Drik Panchang (Tamil pages) | Aggregator, Drik method | Drik / Thirukanitha | Web, app | Proprietary [U] | Pages blocked from cloud; read via Prab's browser |

Not researched (mentioned by coordinator from memory, all [U]): Telugu, Kannada and Malayalam panchangams (Kerala "Drig" panchangams), Kanchi Mutt, ISKCON. Only Madhva and Smartha mutts are listed above because they publish Tamil-language PDFs.

## 4. Vakya vs Thirukanitha, and why dates differ

- Both schools use the same rules for dates and festivals; they differ in the arithmetic used for planetary positions [V, Drik info page, a partisan source]. Drik claims Vakya positions can differ from observation by up to 12 hours [S, partisan]. Wikipedia says Vakya eclipse times can differ by over an hour [S].
- A tithi/nakshatra that ends near sunrise can fall on different civil days between the two, which moves festivals and Ekadashi by a day.
- Orthodox users value the traditional "appointed time" over observational accuracy [S].

### Where SriVaishnava dates differ from Drik (rules, not verified dates)
1. **Ekadashi:** Smartha rule: tithi must prevail at sunrise. Vaishnava rule: Ekadashi must begin at least two muhurtas (Arunodaya / Brahma muhurta) before sunrise; otherwise it is viddha and the fast shifts to the next day. Eight Mahadvadasi types (tithi- and nakshatra-based) also move the fast [V, trsiyengar.com page, which quotes ISKCON-type sources and is not SriVaishnava-specific]. Ahobila Mutt's own calculator rule could not be read [V: page gives no method].
2. **Vaikunta Ekadasi:** Srirangam page says "expected" 20 Dec 2026 [V, srirangaminfo]. Another site gives 30 Dec 2026 [S, conflicting]. **Unresolved**; test case.
3. **Sri Jayanti (Krishna Jayanti):** SriVaishnava observance follows its own tithi/nakshatra (Rohini) rules, often differing from Smartha. Specifics [U].
4. **Thirunakshatrams** (acharyas and Azhwars): defined by Tamil solar month plus nakshatra, so Vakya vs Thirukanitha shifts them [U reasoning]; no comparison data found.

## 5. Ground truth recommendation for testing computed dates

No single source is ground truth. Suggested layers:
1. Astronomy check: compute tithi/nakshatra/sunrise from JPL DE and cross-check against Rashtriya Panchang (PAC) and Drik. These should agree to minutes.
2. Tradition check: collect the Srirangam temple Vakya panchangam and the Ahobila Mutt calendar for 2026-27 as the SriVaishnava ground truth for Ekadashi, Vaikunta Ekadasi, Sri Jayanti, Thirunakshatram. Implement **both** Vakya and Thirukanitha as selectable modes, and a Vaishnava arunodaya Ekadashi rule.
3. Build a golden test set from the printed panchangams (manual entry, 1-2 years), flagging the days where sources disagree.

## 6. Open items needing Prab or a browser
- Read Ahobila Mutt online calendar pages and printed calendar to find the method and Ekadashi rule.
- Identify the Thirukanitha publishers and the Andavan Ashramam, Parakala Mutt and Vanamamalai Mutt panchangams (not found in this pass).
- Confirm Swiss Ephemeris network-use wording in the Professional License PDF (astro.com PDF would not fetch).
- Resolve the 2026 Vaikunta Ekadasi date conflict.
