# Paninian research notes

Three kinds of statement are kept apart:

1. **Grammar**: what the Aṣṭādhyāyī and its tradition say.
2. **Interpretation**: modern computational readings.
3. **Design**: choices made for this language (see LANGUAGE_SPEC.md).

## Verification status
**Checked** means the number and wording were matched against an online secondary
source in December 2026. **Unchecked** means recalled and not matched. Nothing here
has yet been compared with a printed critical edition.

## 1. Grammar

| Concept | Sutra | Text | Status |
|---|---|---|---|
| Dhātu | 1.3.1 | भूवादयो धातवः | Checked [1] |
| It marker | 1.3.2 | उपदेशेऽजनुनासिक इत् | Checked [1] |
| It marker | 1.3.3 | हलन्त्यम् | Checked [1] |
| Removal of it | 1.3.9 | तस्य लोपः | Checked [1] |
| Lopa | 1.1.60 | अदर्शनं लोपः | Checked [1] |
| Pratyāhāra | 1.1.71 | आदिरन्त्येन सहेता | Checked [1] |
| Sandhi | 6.1.77 | इको यणचि | Checked [2] |
| Sandhi | 6.1.87 | आद्गुणः | Checked [2] |
| Sandhi | 6.1.88 | वृद्धिरेचि | Checked [2] |
| Sandhi | 6.1.101 | अकः सवर्णे दीर्घः | Checked [2] |
| Samāsa | 2.1.1 | समर्थः पदविधिः | Checked [3] |
| Samāsa heading | 2.1.3 | प्राक्कडारात् समासः | Checked [4] |
| Rule conflict | 1.4.2 | विप्रतिषेधे परं कार्यम् | Checked [5]; meaning disputed |
| Asiddha | 8.2.1 | पूर्वत्रासिद्धम् | Checked [6] |
| Adhikāra marking | 1.3.11 | स्वरितेनाधिकारः | Checked [8] |
| Pratyaya heading | 3.1.1 | प्रत्ययः | Checked [8] |
| Pratyaya placement | 3.1.2 | परश्च | Checked [8] |

- **Adhikāra** is a heading rule whose force extends over following rules.
- **Anuvṛtti** is the carrying forward of words from earlier rules into later ones.
- **Utsarga / apavāda**: a general rule and its exception. The tradition treats
  the exception as stronger.
- **1.4.2** is traditionally read as "the later rule in the text wins" between rules
  of equal strength. Rishi Rajpopat (Cambridge thesis, 2021) argues instead that
  *para* means the right-hand operation [5]. This is debated; see Kiparsky [7].

Sources:
[1] https://learnsanskrit.org/vyakarana/sounds/it-letters
[2] https://learnsanskrit.org/vyakarana/sounds/ac-sandhi
[3] https://list.indology.info/pipermail/indology/attachments/20160915/8fa2cc5a/attachment.pdf
[4] https://revistas.ucr.ac.cr/index.php/filyling/article/download/15154/14468/27713
[5] https://www.repository.cam.ac.uk/handle/1810/332654
[6] https://learnsanskrit.org/vyakarana/sounds/the-asiddha-section
[7] https://web.stanford.edu/~kiparsky/Papers/panini-2026.rev.pdf
[8] https://sanskritdocuments.org/doc_z_misc_major_works/aShTAdhyAyI.html?lang=iast

## 2. Interpretation (analogies, not equivalences)

| Grammar idea | Possible computing analogy | Where the analogy is weak |
|---|---|---|
| Pratyāhāra | named character class | relies on one fixed sound ordering |
| It marker | metadata tag on a definition | tags trigger specific grammatical operations |
| Adhikāra | scoped heading | it scopes rules, not variables |
| Anuvṛtti | inherited defaults | continuation is decided by interpretation |
| Apavāda | specialised override | deciding which rule is more specific can be hard |
| Asiddha | staged rewriting with restricted visibility | much subtler than compiler passes |

## 3. Design

Version 0.1 implements **none** of the mechanisms above. Its structure is that of a
conventional imperative language. Sanskrit keywords are a naming choice.

## Open questions
- Compare all rows with a critical edition.
- Choose one mechanism to model faithfully first (pratyāhāra is the smallest).
