# Taste review (tasteskill 2.5.1 finish gate)

Gate runs on 9 December 2026 (site-stage restart), each on a fresh build, checked with `--root dist`, kind tech, category "Rango reproduction study", primary "Compare the two runs", armed with one round each:

- Round ending 14:00: the gate ran on the build with all three SVG label fixes (the first-step-only box, the "retrieved proofs" boxes, the "tactic" box): `GATE: OPEN 24 (rounds used up)`.
- Round ending 14:26, every step on that same build: `GATE: OPEN 24 (rounds used up)`. Open kinds: cta, hero-fold, neighbour, no-visual, one-section, screen-height, screen-short, section-gaps, section-height, section-tile, text-only; every one is in the table below.
- Final build (`dist/index.html` sha256 9ebbc6a2..., built 15:26): the axis fix (the last tick label of the interval plot ends on the scale's right edge instead of overhanging the container by 11px at 768 and 820 wide) and the page render split into chunks that hand the main thread back between them (mobile TBT under load). Round ending 17:29: taste check `SUMMARY dist/index.html: 0 FAIL, 1 WARN -> WARN` (layout and consistency findings are the kinds in the table below), then `GATE: OPEN 24 (rounds used up)`. Open kinds and counts: section-height 5, neighbour 4, no-visual 3, one-section 3, screen-short 3, cta 1, hero-fold 1, screen-height 1, section-gaps 1, section-tile 1, text-only 1; every one is in the table below. Shots read: `shots/1440.png`, `shots/390.png` and `shots/layout/*` from that round.

Earlier history: three rounds (FAIL 31, FAIL 24, OPEN 23), then one round per later build. After the last of those rounds the page changed (type sizes, hover scoping, a transform-only hero entrance, font preloads, a narrow-phone table rule, zero-length bars, tap-to-case on stacked layouts, the metric-matched font fallbacks, the SVG label and axis fixes). No waiver was filed: every open item is a house rule that conflicts with what a research study page must carry, named here with its reason.

## What was taken from the guide

- Kind tech, declared on the page (`data-type`, `page-type`, `site-kind` metas); the hero enters once on load (`data-enter`, `html.m-enter`).
- Copy rules: the h1 names the object (Rango's per-step proof retrieval), one hard fact on the first screen (150 and 111 of 500, 7.8 points, 95% interval 4.73 to 11.0), buttons as a verb and an object ("Compare the two runs", "See the paper's method", "Download the case file", "Replay the project tally"), the main action worded the same in the nav and the hero, no question or colon headings, no exclamation marks, no invented proof; copy-lint 0 FAIL.
- One system: one wrap (1280, 80px gutters, 24 on phones), a 12-column grid with one split line at column 7, text left and the figure right on every split, one button pair, one frame recipe, one link look, a fixed opaque header with one hairline.
- Equal edges and real UI on every screen: the theorem sheet, the Table II bars, the interval plot, the per-project bars and the case panel are the study's own data (`data-ui`); no stock photographs, effects or shader grounds (the kind allows one; the page does not need one).
- One dealt moment: `pinned-chapters` on "How Rango writes a proof" (dealt after `marquee-row`, which had no real word row to carry, was dealt again).
- Quiet micro-interactions: buttons lift 1px and press, links draw their underline, cells outline on hover, all only on fine pointers.
- Layout check (`check.mjs`, five sizes): no findings. perf.mjs: no FAIL.

## Not taken, and why

The dealt palette (stone-blueprint) and type pairing (IBM Plex) were not used: the toolkit's design registry already holds this site's accent (#47945e) and pairing (Martian Mono / Literata), claimed so that no two study sites look alike, and the registry check is a gate of the site stage.

## Open items, each a house rule against a research-site requirement

| Check | Where | Why it stays |
|---|---|---|
| section-height, screen-short, screen-height, one-section, neighbour, section-tile, section-gaps | #paper, #reproduction, #study, #weaker, #headline, #sheet, #methods, #method on phones, the footer | House rule 3 fixes every section at exactly one or two screens. This page's sections hold registered results whose length is set by the evidence (the interval plot has 10 rows under 4 setting headings; the theorem sheet holds 500 cells; the disclosures hold methods, limits, every claim and the licences). Fixed heights would cut or overlap text at the 200% and 250% text sizes the toolkit QA requires; sections size to content with even padding instead. |
| text-only, cta | #methods | The standard requires disclosures for methods, limits, evidence, sources and licences. They are text by nature and carry no action. |
| no-visual | #reproduction | The re-scoring result is a match table (Tables II to VIII exact, validator 341 of 341, clean rerun); a chart of identical paper and replay bars would add a picture without information. |
| no-visual | #paper at 1440 | The section's visual is the Table II bar chart (three bars, claim C16); the checker counts it under the share it wants. |
| no-visual, hero-fold | #top at 390 | The first screen must hold the question, the finding with its denominator, the control, one saved case and one action. On a phone those exceed one screen, so the hero sheet moves to the application section instead of pushing them further down. |
| copy-footer-signoff (WARN) | footer | the former development credit was required by the historical standard and has been omitted from this release. |
| tap-size (WARN) | the application sheet's cells | 500 theorem cells at 24px with 4px gaps; the sheet is one tab stop with arrow keys, and the case panel and filters are the 44px targets. |

## Screenshots read

`shots/1440.png`, `1024.png`, `820.png`, `768.png`, `390.png` and `shots/layout/*` against GUIDE.md section 5: first screen says what was studied with a hard fact and its action inside it at 1440; no block off the wrap lines; no tilt, stagger, overlap or sideways scroll (320px pass clean after the tally-table fix); every visual draws in light and dark.

## Fix round 1 (15 and 16 December 2026): the 30-claim rebuild

The page was rebuilt for the amendment's claims and then reworked to the guide's one-section-per-screen rule (layout-v4 section 2), which the first version had left open as 24 items. Every section after the hero is now exactly one or two screens at 1440x900 and at 390x844 (`--h`, `--hm`; `min-height`, so larger text grows a section instead of overlapping the next); the interval plot has its own screen; the methods disclosures come before the application; the close and the footer are one screen; the hero sheet stands on a lit stage; the study section shows the paired 2 by 2 table; ten contrast frames in the copy were rewritten. Each gate run was freshly armed (`--rounds 3 --new`), kind tech, category "Rango reproduction study", primary "Compare the two runs", `--root dist`:

- 23:29, first build of the rework: `GATE: FAIL 13 (round 1 of 3)`.
- 23:37, after the paired table, the close panel, the copy rewrites and the heading renames: `GATE: FAIL 9 (round 1 of 3)`.
- 00:14 (16 Dec), round f1 on the build with the nesting fix: `GATE: FAIL 6 (round 1 of 3)`.

The six open items on that build, each with why it stays:

| Check | Where | Why it stays |
|---|---|---|
| screen-height | #sheet at 390 | The application holds the 500 theorem cells at 24px (the WCAG 2.2 target size), the case panel, the project tally and the export; on a phone that is 5.48 screens. Splitting it would break the one sheet the filters, arrow keys and case panel work on. |
| neighbour | #sheet at 1440 and 390 | The checker sees 102px of the methods section in the application's tile; at the default size both sections measure exactly their screens (methods 900 at 1440, 844 at 390), so this comes from the methods disclosures the checker opens. The disclosures (methods, limits, evidence, sources, licences) are a requirement of the study page. |
| no-visual | #top at 390 | The phone's first screen must hold the question, the finding with its denominator, the control, the saved case and the main action; they fill the 844px screen, so the theorem sheet appears in the application section instead. |
| section-gaps | #top / #paper at 1440 | The hero fills its screen to 26px above the fold with the same required first-screen content, so its gap to the next heading (124px) is shorter than the page median (358px). |
| section-gaps | #length / #weaker and #weaker / #headline at 390 | On a phone these sections hold their claims under the heading that names their theorem set; their text lengths differ, so the space under their last block differs. Cutting phone copy would drop claims from the phone page. |

The 820 and 768 tablet widths, which the gate does not run, still show section-height findings in `taste.sh check` (consistency at 820x1180: sections there grow past their screens rather than overlap); the phone and desktop rhythm above is the part the gate judges.

Round f2 (16 Dec, 00:16 to 00:39), the final build after two invisible fixes (an `aria-labelledby` in place of a hidden table caption, a shorter meta description): `taste.sh check` `SUMMARY dist/index.html: 0 FAIL, 4 WARN -> WARN`; gate freshly armed: `GATE: FAIL 6 (round 1 of 3)`, the same six items as the table above. That is one more than the five the brief allows for a research-site OPEN; the two phone section-gaps items are the ones a further round could close (by evening out the phone text lengths of #length, #weaker and #headline). Shots read: `shots/1440.png` and the .site-verify section shots of desktop light, desktop dark and phone light.

## Fix round 1, third site pass (16 December 2026): the six open items closed

The final verifier's round on the f2 build (`GATE: FAIL 6 (round 2 of 3)`) named six items. What changed for each, on the build of 16 Dec 01:52 (`dist/index.html` fe5d4535..., `dist/data.json` 39bff845..., unchanged):

| Item | Change |
|---|---|
| neighbour, #sheet at 1440 and 390 | Closed disclosures now lay out nothing (`details:not([open]) > .details__body { display: none }`). The layout check had counted the closed bodies of the methods disclosures as ink below the methods section, inside the sheet's screens. |
| section-gaps, #top / #paper at 1440 | The paper section's heading sits 40px lower from 1280px up: the gap is 164px against the median 346px (WARN, was FAIL at 124 against 358). |
| no-visual, #top at 390 | The phone's first screen gains a framed strip of the 61 theorems only one run proved, from the released records, one-sentence wins dotted; its caption carries the control result (the 0.2564 share and its interval), which replaces the control paragraph on phones only. The question, the finding, the saved case and the action stay on the screen; the hero is exactly 844px. Cover 17% (WARN, was FAIL). |
| section-gaps, #length / #weaker and #weaker / #headline at 390 | The length section gains a bar of the 7.8-point gap split into its one-sentence part (+2.0) and its longer part (+5.8), with the share's interval under it (claims C22 to C24), at every width; on phones the length and project figures sit at their section's foot like the other two-screen sections. Both gaps are now within the page's rhythm (no finding). |
| sparse (new once the closed bodies stopped counting), #methods at 1440 | One line under the methods heading says where every number comes from and how the claim ids work; the section is filled to more than half its screen. |
| screen-height, #sheet at 390 | Waived, the only waiver (`.taste-skill/waivers.json`): the application holds 500 theorem cells at the 24px minimum target size in 12 project blocks, plus the case panel and the tally they drive; the cell grid alone needs about 1,700px at 390px, so two phone screens would mean dropping theorems or shrinking targets. At 1440 the section is exactly two screens. |

Gate run (round f3, `private/scratch/final-round-fix3.sh`, not re-armed, so it counts against the build armed on 15 Dec): `gate: no open FAIL`, the waiver printed with its reason, 31 WARN, `GATE: PASS`. A quick look before it (`gate.mjs --quick`, not a round) gave `GATE: QUICK 0`. The remaining spacing WARNs are section-gaps #top / #paper (164 against 346, at 1440 and 390), #method / #reproduction (524, the pinned method moment's held screen), #reproduction / #study (435) and #intervals / #length (246).

Shots read: phone first screen, phone length, weaker and methods sections, desktop length section (`private/site-tools/shots-fix4b`, `shots-fix4d`).
