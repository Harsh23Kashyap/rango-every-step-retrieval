# UI design contract: Rango per-step retrieval study site

## Audience and job

Readers: researchers in automated software verification (the Rango authors among them) and readers of a graduate application who know software engineering but not this study. The page has one job: in the first screen, say what question we asked of the released Rango outputs, what came out (with denominators and the 95% interval), the one-step part of the gap beside it (revised in fix round 1; the first version showed a run-to-run comparison that the study has withdrawn), and hand the reader one theorem to inspect. Further down it keeps the paper and our work apart: what the paper set out to do and how, what we re-scored and how close it came, what we added, and an application where a reader picks a theorem, reads its evidence, compares the two runs project by project and exports a case file that a bundled checker accepts.

Primary action (one wording everywhere): "Compare the two runs" (to the theorem sheet).

## Design system

| Property | Value |
|---|---|
| Tool | Vite 7 + TypeScript, the toolkit's site starter (data loading with Retry, storage-safe preferences, finite playback, provenance exports) |
| Component library | none; the /ui kit's `data/chart-states` loading, empty and error pattern and the `data/chart-heatmap` keyboard grid pattern, rewritten to the tokens below |
| Icon library | Lucide (ISC) through `resources/icon.py svg`, inlined: `download`, `play`, `pause`, `rotate-ccw`, `moon`, `sun` |
| Fonts | Martian Mono (OFL 1.1, `@fontsource-variable/martian-mono`) for headings, Coq file paths and tactic counts; Literata (OFL 1.1, `@fontsource-variable/literata`) for all reading text and labels. Self-hosted, no runtime font link. Fallbacks are metric-matched (added 9 Dec after desktop CLS 0.0648 from the Literata swap): "Literata Fallback" is local Georgia at size-adjust 108.51%, "Martian Mono Fallback" is local Menlo at 116.27%, with ascent and descent overrides from each face's hhea metrics |
| Moment | tasteskill `pinned-chapters` (MIT), mounted on the method section |

## Token plan (pass 1)

Color, five named values plus the two series marks:

| Name | Light | Dark | Job |
|---|---|---|---|
| Sheet | #fcfaf8 | #17130f | page ground (neutral-50 / neutral-950) |
| Ink | #17130f | #fcfaf8 | text, hairline base |
| Margin | #605a53 | #aaa39d | muted text: labels, provenance lines |
| Rule | #e9e5e1 | #332e29 | hairlines, empty cell outline is Ink at 45% |
| Qed | #47945e | #86c295 | accent: the primary button fill, focus ring, active filter, selected cell ring |
| Every-step mark | #327948 | #327948 | left half of a cell, every-step bar (qed-700) |
| First-step mark | #b78436 | #b78436 | right half of a cell, first-step-only bar (warning-500, ochre) |

Contrast (palette.py report in `design/tokens/contrast.txt`, all pairs pass; declared pairs in `palette.json`): body 17.75:1 both themes; muted 6.54:1 light, 7.42:1 dark; link text #327948 on Sheet 5.09:1, #86c295 on charcoal 8.94:1; the primary button label #17130f on #47945e 4.99:1, on #86c295 8.94:1; focus ring 3.56:1 light, 8.94:1 dark. The two series marks pass the dataviz validator in both themes (adjacent CVD protan dE 9.0, normal-vision 18.9, both at least 3:1 on each ground). No purple, indigo, neon cyan or #000.

Type, two families on the 1.25 scale: 13 (labels), 16 (body), 20 (lead, card titles), 25 (h3), 32 (h2), 40 (h1 at 1440, 32 at 390). Weights 400 and 500 only. Line heights: headings 1.15, body 1.6, long methods text 1.7. Measure 66ch for prose.

Spacing: 8, 16, 24, 32, 48, 64, 96 only. Heading to its content 24; between blocks 48; section padding 96 top and bottom (64 under 640px).

Layout concept: the page reads like a proof script beside its goals panel: text on the left, the thing it talks about on the right, every split on the same line (column 7 of a 12-column grid inside one 1280px wrap, 80px gutters, 24px on a phone), text always left, the figure always right, never mirrored.

```
+ header: name ...................... Paper  Study  Sheet  Methods  [Compare the two runs] +
| HERO  cols 1-5                         | cols 7-12                                      |
| h1 (category + object)                 | +-- frame: theorem sheet ---------------------+|
| the question, one line                 | | 12 project blocks, 500 half-split cells     ||
| finding: 150 vs 111 of 500, +7.8 pts   | | legend under the h3 of the frame            ||
| control: one-step share of the gap     | +---------------------------------------------+|
| [Compare the two runs]  See the paper  |                                                |
| saved case: one theorem, one line      |                                                |
+-----------------------------------------------------------------------------------------+
| THE PAPER   text | Table II bars (3 tools, 10,396 theorems)                              |
| METHOD (pinned chapters: retrieve -> write a tactic -> Coq checks it) | step frame        |
| WHAT WE RE-SCORED  text | match rows (Tables II to VIII, validator, clean rerun)          |
| OUR STUDY   text | interval plot grouped under one h3 per theorem set                     |
| WHAT FAILED text | per-project bars of the primary                                       |
| HEADLINE PROJECT BY PROJECT text | Table II rows                                           |
| THEOREM SHEET (application): filter row / sheet | case panel / compare / replay / export |
| METHODS, LIMITS, EVIDENCE, SOURCES AND LICENCES (disclosures)                            |
+ footer: two required lines, data hash, noindex note -----------------------------------+
```

Alignment: everything left-aligned on the wrap's left line or the split line (x 732 at 1440). Nothing centred except the numerals inside chart marks.

Signature: the theorem sheet. Each of the 500 Table IV theorems is one square cell, split down the middle: the left half fills in the every-step mark when every-step Rango proved it, the right half fills in the first-step mark when the first-step-only run proved it, an empty outline when neither did. Cells sit in one block per project, in the paper's project order by size, so CompCert's weight (278 of 500) is visible at a glance. Position (left or right half) carries the run, so the encoding never depends on colour alone. Every cell is a button: it opens that theorem's case.

## Critique against the defaults (pass 2) and what changed

| First idea | Why it is a default | Revised to |
|---|---|---|
| A hero number "+7.8" set huge with a small label and two stat tiles | the stock AI hero (big number, small label, supporting stats) | the number lives in a sentence with its denominators; the hero's picture is the theorem sheet itself, the real object of the study |
| Four categorical colours for both / every-step only / first-step only / neither | a four-hue legend is what any unit chart would get; it also fails CVD checks against green | two hues, one per run, placed in the left or right half of the cell; "both" is simply both halves filled |
| Martian Mono for every small label and number | look 5 of the five AI defaults (mono for small data labels) | mono only for headings and real Coq identifiers (file paths, tactic counts); labels and numbers in text stay in Literata |
| Rounded white cards with a soft grey shadow for the case panel and each section | look 4, the SaaS card kit | one hairline frame (1px Rule, radius 8) for the sheet and the case panel only; sections parted by space, never boxed |
| Off-white ground with a serif and a warm accent | close to look 1 (cream, serif display, terracotta) | the ground is near-white #fcfaf8, not cream; the serif is the text face only, the display is mono; the accent is a green from the Coq "Qed" idiom, the second hue ochre only inside marks |
| Fade-up on every section as it scrolls in | the generic motion default | one hero entrance on load, one dealt moment (method chapters), a finite user-started replay of the project tally; nothing else moves on scroll |
| A dark mode made by inverting colours | not a chosen dark theme | palette.py's dark tokens on warm charcoal, the qed-400 accent step, and the series marks re-validated against the dark ground |

One accessory removed before build: a planned dotted "proof tree" background behind the hero. It said nothing the sheet does not.

## Color (60/30/10)

| Role | Value | Usage |
|---|---|---|
| Dominant (60%) | #fcfaf8 / #17130f | page ground |
| Secondary (30%) | #f6f3f0 / #24201b | the sheet frame and the case panel fill, the disclosures' open state |
| Accent (10%) | #47945e / #86c295 | primary button, focus ring, active filter chip, selected cell ring, the primary row's interval in the plot |
| Destructive | none | no destructive action exists |
| On-accent | #17130f | button label on the accent |
| Muted fg | #605a53 / #aaa39d | provenance lines, labels |
| Border | #e9e5e1 / #332e29 | hairlines; inputs carry a fill and a visible label, so they never rely on this edge |
| Ring | #47945e / #86c295 | 3px focus outline, offset 2px |

Accent reserved for: the primary button, focus rings, the selected filter and the selected cell, the primary interval row. Links use the link token (#327948 / #86c295).

## Copywriting contract

Register: technical-dry. "We" for the work, the systems as the subject of results, the paper quoted only where its own words matter. Every number comes from claims.json and carries its denominator; every claim sits under a heading that names its theorem set (the 500-theorem ablation set, the Table V set, the full 10,396-theorem benchmark, the 1,171 post-cutoff theorems).

| Element | Copy |
|---|---|
| Primary CTA | Compare the two runs |
| Secondary | See the paper's method |
| Export | Download the case file |
| Replay | Replay the project tally / Pause / Start over |
| Empty state heading | No theorem in this group |
| Empty state body | No theorem in {project} falls in "{filter}". Choose All outcomes or another project. |
| Error state | The saved results could not be loaded. The page reads one file, data.json, from this site. Check the connection and press Retry. |
| Loading | Loading saved results |
| Export success | Case file saved as {name}. tools/check_export.py checks it against this page's data. |
| Destructive confirmation | none |

## UI states

| Surface | Loading | Empty | Error | Success | Disabled |
|---|---|---|---|---|---|
| Page | status line with aria-busy until data.json parses | n/a | explained error with Retry; corrupt and missing files take the same path | app shown, status "Saved results loaded" | n/a |
| Theorem sheet | sheet hidden until data | a filter that leaves a project with no cells prints the empty line in that block | n/a | cells drawn, count line "N of 500 shown" | n/a |
| Case panel | n/a | never empty: the saved case is selected on load | n/a | the case's two runs and the paper's two ablations | n/a |
| Replay | n/a | n/a | n/a | ends on the full tally, status "Replay finished" | Pause disabled unless playing; under reduced motion Replay jumps straight to the full tally |
| Export | n/a | n/a | download blocked: status says the browser refused the download | status line names the file | n/a |
| Preferences (theme, filter) | n/a | n/a | storage denied or corrupt: defaults, page still works | saved under the key `rango-every-step-prefs` | n/a |

Long text: Coq paths wrap with `overflow-wrap: anywhere`; the case panel stacks under the sheet below 1024px; at 200% and 250% text every split becomes one column.

## Motion

- Hero entrance once on load (an 8px rise, 600ms, ease-out, no fade so text keeps its contrast from the first frame), skipped under reduced motion.
- `pinned-chapters` on the method section: three steps of Rango's loop, the frame at the right changes to each step's drawing; static rows under reduced motion, on phones and without script.
- Replay of the project tally: user-started, 12 steps (one project each, 700ms), pausable, stops on a hidden tab, ends on the full tally; reduced motion shows the end state at once.
- Hover: buttons lift 1px and press on click; cells darken their outline; links draw their underline. Hover is a bonus; every hover fact is also on focus or in the case panel.

## References used and the decision each informed

1. Proof General and CoqIDE (script on the left, goals on the right): the one split line, text left and the object right, on every section.
2. The Rango paper's Table IV and Fig. 5 (arXiv 2412.14063v3): each result sits under the name of its theorem set, the way the paper separates its 500-theorem ablation set from the full benchmark.
3. The GitHub contribution graph's unit grid: one square per item, keyboard steps through it, a cell's detail on focus as well as on hover (the /ui kit's chart-heatmap carries the same pattern).
4. Our World in Data chart pages: the claim sentence above each chart and a provenance line under it, in place of a caption that explains the picture.
5. figma.com and x.ai, as tasteskill's bar: one wrap with equal edges, a fixed opaque header with one hairline, one button shape.

## Revision, fix round 1 (15 December 2026)

The study now carries 30 claims (an amendment added the length split of the gap, a file-level sign-flip test and a check for many intervals at once; the run-to-run yardstick of the first version is withdrawn). The page changed in these ways; tokens, type, the signature and the copy register stay as above.

- First screen: the control line is the one-step part of the gap (11 of the 50 every-step-only wins are one-sentence proofs; share 0.2564, 95% interval 0.1087 to 0.4286), claims C22 and C24.
- One section per screen (tasteskill layout-v4 section 2): every section after the hero is exactly one or two screens at 1440x900 (`--h`) and on a phone (`--hm`), padded 96 above and below (64 on a phone), set with `min-height` so a reader's larger text grows a section instead of laying it over the next. The application keeps its height on a phone, where 500 cells and the case panel need about five and a half screens.
- New and changed sections: the paper's Table II panel now carries the two combined rows (3,866 and 3,724) as outline bars; the re-scoring result sits in a framed match table; the study section shows the paired 2 by 2 table of the 500 theorems (100, 50, 11, 339) with the sign-flip test; the interval plot has its own section, "Rango's 95% intervals on four theorem sets"; a new section shows the discordant theorems split by the length of the winning proof (the same half-split cell, with a dot for a one-sentence win); the methods disclosures now come before the application, so the application closes the page.
- The close and the footer are one screen (`footer.closing`): the action repeated with its reason, beside a panel of the provenance fields every case file carries (kind, package version, data sha256, claim ids, the saved theorem, the scoring rule), then the links and the two required footer lines.
- The hero's theorem sheet stands on a lit stage, sand #e6ded3 in light and taupe #8a8075 in dark, so the dark card reads 3:1 against its ground (tasteskill dark-ground).
- No sitemap is written (the deployment rule for noindex study sites); robots.txt stays.

## Revision, fix round 1, third pass (16 December 2026)

- Phone first screen: a framed strip of the 61 discordant theorems (cell glyph at 10px, one-sentence wins dotted) with the control result as its caption; on phones it takes the control paragraph's place, so the screen still holds the question, the finding with its denominator, the control, one saved case and one action.
- Length section, every width: one bar for the 7.8-point gap, its one-sentence part in a light tint of the every-step colour with a 2px outline, its longer part solid, and the one-step share's 95% interval as a line with end ticks under it; values in a three-column key (one column on phones).
- Methods section: one line under the heading on the numbers' source and the claim ids. Closed disclosures render nothing.
- Spacing: the paper heading sits 40px lower from 1280px; on phones the length and project figures sit at their section's foot.
