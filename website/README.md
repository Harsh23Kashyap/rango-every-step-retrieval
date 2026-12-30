# Rango re-scored: the study site

A static Vite + TypeScript page that shows the paper's question and method, our re-scoring of its released outputs, the first-step-only comparison, and a theorem sheet where a reader picks any of the 500 Table IV theorems, reads both runs' outcomes and downloads a case file.

Build and check, from this folder:

```
npm ci
npm run build            # build/project_data.py writes public/data.json from validated results, then vite builds dist/
npm run check            # build/check_projection.py compares every field of dist/data.json back to its sources
python3 tools/check_export.py <downloaded case file>
```

`build/project_data.py` reads the released per-theorem files from the shared cache (`../../cache/src/coq-modeling/results`, or `RANGO_CACHE_DIR` / `RANGO_RESULTS_DIR`) and refuses to run if a validation record did not pass or any input hash changed.

Deployment variables: `SITE_BASE` (the path the host serves under, default `./`) and `SITE_URL` (the public address for the canonical link and og:image; default `https://rango-every-step-retrieval.pages.dev/`, the intended Cloudflare Pages project). Rebuild with `SITE_URL` set if the host gives another address. The page carries `noindex` until it is published, and the build writes no sitemap.

Design contract: `UI-SPEC.md`. Reviews: `TASTE_REVIEW.md`, `UNSLOP_REVIEW.md`. Third-party parts: `../THIRD_PARTY_NOTICES.md`.

## Public viewer build

See [PUBLIC_BUILD.md](PUBLIC_BUILD.md) for the saved-viewer build and the separate research regeneration commands.
