# Rango re-scored: the study site

A static Vite + TypeScript page that shows the paper's question and method, our re-scoring of its released outputs, the first-step-only comparison, and a theorem sheet where a reader picks any of the 500 Table IV theorems, reads both runs' outcomes and downloads a case file.

Build and check, from this folder:

```
npm ci
npm run build            # build dist/ from the saved public projection
npm run check            # check the saved viewer inputs against the release inventory
python3 tools/check_export.py <downloaded case file>
```

Research regeneration uses `npm run build:research` and `npm run check:research`. The projection script needs the released per-theorem files from the shared cache (`../../cache/src/coq-modeling/results`, or `RANGO_CACHE_DIR` / `RANGO_RESULTS_DIR`) and checks the validation records and input hashes.

For a production build, set `SITE_URL=https://harsh-rango-proof-retrieval.dhruv249983.chatgpt.site/` for the canonical link and share image. `SITE_BASE` defaults to `/`. Set both for the target host when publishing elsewhere.

Design contract: `UI-SPEC.md`. Reviews: `TASTE_REVIEW.md`, `UNSLOP_REVIEW.md`. Third-party parts: `../THIRD_PARTY_NOTICES.md`.

## Public viewer build

See [PUBLIC_BUILD.md](PUBLIC_BUILD.md) for the saved-viewer build and the separate research regeneration commands.
