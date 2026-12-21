# Source release scope

This release contains the Rango released-output re-scoring code, saved statistics and website source. It does not run proof search or reproduce model training. The two retrieval configurations use separate fine-tuned checkpoints; the observed gap cannot be attributed entirely to updating retrieval. The historical second-file comparison remains withdrawn as a noise estimate.

Upstream released result files are fetched separately at the pinned commit listed in README.md and environment/inputs.sha256. The benchmark projects retain their own licences. This release and its website contain theorem identifiers, counts and statistics, not upstream proof text. Set RANGO_CACHE_DIR to the directory containing src/coq-modeling/results for a saved-results website build.

Publication copies redact workstation paths and exclude private execution receipts. Original scientific files and seals remain unchanged in the private archive. Publication hash mappings, if needed, verify exact publication copies without resealing historical records.

No same-checkpoint proof-search rerun, Coq toolchain build, or new inference was performed for publication. Private contact/outreach files, installed dependencies and working design files are excluded. The complete source archive retains every released file; the compact ZIP omits only the screenshots listed on its download page. The example site URL is a predeployment placeholder, not a live-site claim.
