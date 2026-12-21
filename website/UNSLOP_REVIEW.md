# Unslop review

Method: unslop by Damir Sokolovsky (heydamir.design/unslop), CC BY 4.0, read from the /ui copy (`unslop/GUIDE.md`, `references/signs.md`, `references/tokens.md`); scoring with the /ui `app/slop_check.md` tells T1 to T18. The site was built from the UI-SPEC plan, so this is polish mode on a designed screen, not a rescue.

## Audit before the passes

Signs found on the first full build (desktop light, mobile light, desktop dark, from `.site-verify` and the local shots):

- Spacing: one off-scale value, a 6px negative margin centring the interval dot (`site.css`, forest dot); slop_scan reported it.
- Color: the method figure's ground resolved to the muted text colour (dark brown) because `--ground-bg` pointed at a renamed token; empty theorem cells drawn at 42% ink measured 2.7:1 on the frame, under 3:1 for a UI mark.
- Icons: Lucide at two sizes (18 and 20) and stroke 2.
- Copy: two headings with a colon ("Our test: ...", "Theorem sheet: ..."), one figurative heading ("did not go our way"), "headline" as a figurative noun, a shell-noun sentence ("the open question is").
- Type: six sizes (13, 14, 16, 20, 32, 40) plus 25 on phones; table header cells at the browser's bold (700).
- Details: the export button was a second filled button in the application view next to the fixed header's filled button.
- Motion: hover rules applied on touch screens as well.
- None of: gradients on surfaces, gradient text, glows, emoji, tracked capitals, badges, pulse loops, glass, blobs.

## Direction

- Product: a reproduction study of the Rango paper that re-scores its released per-theorem outputs and tests whether per-step proof retrieval matters, for verification researchers.
- Character: exact, dry, inspectable.
- World: a Coq proof script beside its goals panel; the green "Qed" of a finished proof and the ochre of a pending goal.
- Moments: the theorem sheet (500 half-split cells by project) and the interval plot grouped by theorem set.
- Signature: the half-split cell, left half the every-step run, right half the first-step-only run; it is the logo mark, the legend keys, the filter chips and the sheet.

## The nine passes

1. Spacing: every margin, gap and padding on 8/16/24/32/48/64/96 (4 inside the cell grid, 2 inside the bars); the interval dot centred with `translate` instead of a negative margin; the app columns and the footer moved onto the page's one split line (column 7).
2. Color: one warm neutral ramp from palette.py (#fcfaf8 to #17130f), three text roles, one accent (#47945e, #86c295 in dark) on the primary action, focus ring, selected chip and selected cell; the two series marks (#327948, #b78436) only inside data marks; figure ground fixed to the secondary surface; empty-cell outline raised to #8b8886 (3.5:1) and #8c8985 in dark (4.65:1).
3. Icons: Lucide only, one size (18px) and one stroke (1.5), in the text colour; icons only on actions that need them (theme, replay, pause, start over, download).
4. Copy: colon headings rewritten as noun phrases; figurative heading and "headline" replaced; shell-noun sentence made plain; every number checked against claims.json display values; no exclamation marks, no hype words; humanizer fact diff: all facts preserved.
5. Type: Martian Mono for headings and Coq identifiers, Literata for text; sizes cut to 13, 16, 20, 32 and 40 (25 for the h2 on phones); weights 400 and 500 only; table headers set to 400; tabular figures in tables and values; no italic.
6. Layout: split hero (text left on five columns, the sheet right on six), every later split on the same line, text left and figure right; on phones the hero is text and actions only, and the sheet appears in the application section.
7. Details: one frame recipe (1px hairline, radius 12) for the sheet and the case panel only; controls radius 6; the export is a secondary button so the view has one filled button; table rows with hairlines; header, current project and replay row read apart.
8. Visuals: the visuals are the data itself (theorem sheet, Table II bars, interval plot, per-project bars) and three drawn figures of Rango's loop for the method moment; no decoration, no stock art.
9. Motion: one hero entrance (an 8px rise, 600ms, no fade: axe caught the fade mid-run at 1.68:1 on the first QA pass); the dealt pinned-chapters moment in the method section; a user-started, finite, pausable tally replay that stops on a hidden tab; hover changes colour or lifts a button by 1px, only on fine pointers; reduced motion shows every end state.

## slop_check (round 1, scored on the final build's screenshots)

| Tell | Score | Where and why |
|---|---|---|
| T1 concept (B) | 9 | The half-split theorem sheet and the setting-grouped interval plot exist only for this study; swapping the name breaks the page |
| T2 AI palette (B) | 9 | Warm neutral ramp, moss green and ochre; no purple, cyan, #000, cream-terracotta |
| T3 effects (B) | 10 | No hue gradients, glows, glass or gradient text |
| T4 accent sprawl | 8 | One accent; the every-step mark shares its hue family, which ties the sheet to the brand on purpose |
| T5 hierarchy (B) | 8 | The h1 and the finding sentence lead the first screen, the sheet carries the picture; later sections lead with one chart each |
| T6 card kit | 9 | Two framed surfaces in the whole page; lists are rows with hairlines |
| T7 template layout (B) | 8 | Asymmetric split hero, no centred stack, no stat tiles |
| T8 spacing drift | 8 | slop_scan: 0 off-grid values; columns on the shared split line |
| T9 type noise | 8 | Five sizes on desktop, two weights, no tracked capitals |
| T10 icon mess | 9 | One set, one size, one stroke |
| T11 shape rule | 8 | Controls 6, frames 12, cells 2; no shadows except the selection ring |
| T12 template copy | 8 | Verb-and-object buttons, numbers with denominators and references; the required footer credit line reads as a sign-off to copy-lint |
| T13 platform misses (B) | 8 | 44px controls, safe-area viewport; the 24px theorem cells are below 44px by design (500 targets, arrow-key grid, case panel as the large target) |
| T14 stock illustration | 10 | None; figures are drawn from Rango's own loop |
| T15 decorative data | 9 | Every chart answers one question and carries its claim id; one highlight row in the interval plot |
| T16 happy path only | 9 | Loading, explained error with Retry, empty project block, disabled Pause, export status |
| T17 motion for its own sake | 9 | One entrance, one dealt moment, one user-started replay |
| T18 low contrast (B) | 9 | Measured: every declared pair passes (palette.json, 27 of 27) |

Verdict: PASS (every tell 8 or more, no B tell under 8). One round was enough; the fixes listed under the passes were made before scoring.

## Self-check judgement rows

- Reading measure: prose capped at 66ch (claims list 80ch); Literata body at 1.6 line height.
- Type floor: no display text over 40px; tracking no tighter than -0.035em, only on the h1.
- Hover is a bonus: every hover rule sits in `@media (hover: hover) and (pointer: fine)`; cell titles in the overview repeat what the application sheet's labels and case panel say.
- UI states: loading (aria-busy status), explained error with Retry, empty project block under a filter, disabled Pause, export success and refusal lines, storage denied and corrupt preferences.
- Edge cases (references/edge-cases.md, the rows that apply): long Coq paths wrap (`overflow-wrap: anywhere`); one-item project (HoareTut, 1 theorem) and zero-match filters render; 200% and 250% text pass the toolkit QA without overflow or squeezed columns; keyboard only reaches every control with a visible ring, the sheet is one tab stop with arrow keys; reduced motion rests every animation; a 320px viewport no longer scrolls sideways.

## slop_check round 2 (9 December 2026, site-stage restart)

Fixes since round 1: three SVG figures in "How Rango writes a proof" had labels running into their box edges (first-step-only box widened and its note split over two lines; the three input boxes of the model figure widened to 176 units with the model box moved right; the "tactic" box widened to 86 units), and the interval plot's last axis tick now ends on the scale's right edge instead of overhanging the container. All 18 tells were re-read on the .site-verify shots of the round ending 14:26 (desktop-light, mobile-light, desktop-dark fold and section shots, contact sheet). T8 spacing drift and T15 decorative data were the tells the fixes touch; both stay at 8 and 9. Every other score is unchanged. Verdict: PASS (every tell 8 or more, no B tell under 8).

## slop_check round 3 (9 December 2026, final build)

Fix since round 2: the page render now runs in chunks that hand the main thread back between them (mobile TBT reached 1,338 ms under load on the round before); nothing on screen changed. All 18 tells were re-read on the .site-verify shots of the 17:04 round (contact sheet, desktop-light fold, desktop-light and mobile-light method sections, desktop-dark study section) and the QA enlarged-text shots (phone 250%, tablet 200%). Every score is unchanged from round 2. Verdict: PASS (every tell 8 or more, no B tell under 8).

## Final reruns (after the last fix, in this order)

Final build: `dist/index.html` sha256 9ebbc6a2fd32028a53be164175e1c3778579c60b5a9558fe5cc4940e3c7305bf, `dist/data.json` 81e546fb71e916166f990673e1176f8f9de1091bca36728c7c884bd7ea700c0f (built 15:26; the same hashes are in HANDOFF.md). Round 6, 17:04 to 17:29, one browser job at a time through the prt heavy browser lane (`private/scratch/final-round6.sh`, logs `private/scratch/logs-final/*6.log`).

1. `python3 $UI/scripts/slop_scan.py website/src website/index.html`: `0 signs (0 gating *): ` (no gating hit).
2. `node $UI/site/verify.mjs --project website --no-build --min-seo 60 --out website/.site-verify`: `[verify] PASS: 0 failures, 0 warnings` (Lighthouse mobile and desktop perf 100, a11y 100, best practices 100, CLS 0.000, TBT 0 ms; SEO 66 because of `is-crawlable`, the deliberate noindex until Harsh publishes).
3. `$UI/site/taste.sh gate dist/index.html`: `GATE: OPEN 24 (rounds used up)`; every open item is a house rule against a research-site requirement, named with its reason in TASTE_REVIEW.md.
4. `cd toolkit/qa && node qa.mjs <package>`: `QA PASS: 45 passed, 0 failed` (Lighthouse mobile perf 100, CLS 0.021; desktop perf 100, CLS 0.0005).

Earlier rounds on earlier builds (14:00, 14:26, 14:39, 15:04, 15:30) are in TASTE_REVIEW.md, CONTINUATION.md and qa/history.

## Fix round 1 (15 December 2026): the 30-claim rebuild and the one-section-per-screen pass

Direction, unchanged in five lines: a reproduction study of the Rango paper for verification researchers; exact, dry, inspectable; a Coq proof script beside its goals panel; the moments are the theorem sheet, the interval plot and the new length ledger; the signature is the half-split cell.

What changed, by pass:

1. Spacing: every section after the hero is one or two whole screens, padded 96 above and below (64 on a phone); the forest rows tightened to 2px padding inside the plot; no new off-scale value (slop_scan 0 signs).
2. Color: one new ground, the hero's lit stage (#e6ded3 light, #8a8075 dark), so the dark card reads 3:1 against what is behind it; the combined Table II rows are outline bars in the every-step hue, not a third hue.
3. Icons: none added; Lucide at 18px and stroke 1.5 only.
4. Copy: ten "X, not Y" contrast frames rewritten as positive statements (for example "no log of the released run records them"); two headings renamed to name their object ("Rango's 95% intervals on four theorem sets"); every new number checked against claims.json (gate claims scan PASS).
5. Type: no new size or weight; the close's h2 uses the page's h2 size.
6. Layout: the interval plot became its own screen; the methods disclosures moved before the application, which now closes the page; the close and the footer share one screen with the case file's provenance fields beside the action.
7. Details: two levels of boxes at most (the hero stage holds the frame, the frame holds the sheet); framed panels only for a section's own result (Table II, the match table, the paired table, the case file fields).
8. Visuals: every new visual is the study's data: the paired 2 by 2 table (100, 50, 11, 339), the outline bars for the combined rows, the length ledger.
9. Motion: unchanged; the method moment's live heading now starts at the same 96px under the section top as every other heading.

### slop_check round 4 (scored on this build's local shots: desktop light full page, desktop dark first screen, phone light full page)

| Tell | Score | Where and why |
|---|---|---|
| T1 concept (B) | 9 | The half-split cell now also carries the paired table and the length ledger; nothing would survive a swap of the paper |
| T2 AI palette (B) | 9 | Warm neutral ramp, moss green, ochre, sand and taupe stage; no purple, cyan, #000 or cream-terracotta |
| T3 effects (B) | 10 | No gradients, glows, glass or gradient text |
| T4 accent sprawl | 8 | One accent; the every-step hue repeats in the outline bars by design (they are Rango's combined rows) |
| T5 hierarchy (B) | 8 | Each screen leads with its h2 and one figure; the first screen leads with the h1 and the finding sentence |
| T6 card kit | 8 | Five framed panels across thirteen screens, each a different object (sheet, bars, match table, paired table, case fields); lists stay rows with hairlines |
| T7 template layout (B) | 8 | Asymmetric split hero on a lit stage; no centred stack, no stat tiles; the close is a statement beside a real data panel |
| T8 spacing drift | 8 | Whole-screen sections; one split line; slop_scan 0 off-grid values |
| T9 type noise | 8 | Five sizes, two weights, tabular figures; mono only for headings and file fields |
| T10 icon mess | 9 | One set, one size, one stroke |
| T11 shape rule | 8 | Controls 6, frames and stage 12, cells 2 |
| T12 template copy | 8 | Verb-and-object buttons; the required footer credit line reads as a sign-off to copy-lint |
| T13 platform misses (B) | 8 | 44px controls; the 24px theorem cells stay below 44px by design (arrow-key grid, case panel as the large target) |
| T14 stock illustration | 10 | None |
| T15 decorative data | 9 | Every chart answers one question and names its claim |
| T16 happy path only | 9 | Loading, explained error with Retry, empty project block, disabled Pause, export status |
| T17 motion for its own sake | 9 | One entrance, one dealt moment, one user-started replay |
| T18 low contrast (B) | 9 | Declared pairs unchanged; the stage carries no text |

Verdict: PASS (every tell 8 or more, no B tell under 8).

Self-check rows on this build: reading measure still 66ch; type floor unchanged; hover only on fine pointers; UI states unchanged (the loading, error, empty and disabled paths are the starter's and the QA steps test them); `min-height` sections grow instead of overlapping at the toolkit's 200% and 250% text sizes.

### Final reruns on the fix-round build (16 December 2026, round f2, 00:16 to 00:39)

Build: `dist/index.html` sha256 fbbf26214d7594c7056bd77cd08dde78459a410e1303e3e2dff447b11f77d0cc, `dist/data.json` 39bff8457b1833ca559d11fd5c758de4f827c0c87ff2d0e39a640c3af4d0a19f. One browser job through the prt heavy browser lane (`private/scratch/final-round-fix2.sh f2`, logs `private/scratch/logs-fix2/*-f2.log`). Fixes since slop_check round 4 (no visible change): the paired table's hidden caption replaced by `aria-labelledby` (QA flagged it as a squeezed column at 200% and 250% text) and the meta description cut to 157 characters.

1. `python3 $UI/scripts/slop_scan.py website/src website/index.html`: `0 signs (0 gating *): ` (no gating hit).
2. `node $UI/site/verify.mjs --project website --no-build --min-seo 60 --out website/.site-verify`: `[verify] FAIL: 1 failures, 4 warnings`. The one failure is `/sitemap.xml returns HTTP 404`: the deployment rule for these study sites is noindex and no sitemap, so it is stated, not fixed, like the SEO score of 66 (`is-crawlable`). Lighthouse mobile and desktop: perf 100, a11y 100, best practices 100, CLS 0.000, TBT 0 ms. The warnings are the full-page shots past 16,384px on tablet and phone (read from the section shots instead).
3. `$UI/site/taste.sh gate dist/index.html` (fresh arm, `--root dist`): `GATE: FAIL 6 (round 1 of 3)`; the six items and why each stays are in TASTE_REVIEW.md.
4. `cd toolkit/qa && node qa.mjs <package>`: `QA PASS: 45 passed, 0 failed` (Lighthouse lab mobile and desktop perf 100, a11y 100, CLS 0).

### Final reruns on the third-pass build (16 December 2026, round f3, 01:29 to 01:52)

On `dist/index.html` fe5d4535... (`dist/data.json` 39bff845..., unchanged): `slop_scan.py dist/index.html` `0 signs (0 gating *)`; verify.mjs `FAIL: 1 failures, 4 warnings`, the one failure the deliberate `/sitemap.xml returns HTTP 404` (Lighthouse mobile and desktop 100/100/100, SEO 66 from noindex, CLS 0.001 and 0.002); `taste.sh check` `SUMMARY dist/index.html: 0 FAIL, 4 WARN -> WARN`; taste gate `GATE: PASS` with one waiver (TASTE_REVIEW.md); toolkit `QA PASS: 45 passed, 0 failed` (`qa/qa-report.json` 9f224268...). The new phone figure and the gap bar use the page's two series colours and its cell glyph; no gradient, glow or new accent was added. slop_check is scored by the final verifier on this build.
