# US market and ML research plan

English and US employment are the initial supported scope. Discovery view defaults to explicitly US-labeled records. Unknown and outside-market records remain accessible in a separate review filter; no data is deleted. Location classification is intentionally conservative and does not establish work authorization. Manual capture and CLI feeds still accept records for review, including legacy records. State-only locations require further normalization work.

ScamShield (https://github.com/dasouvik122005/ScamShield, MIT, copyright 2026 Souvik Das) inspired contact and descriptive language indicators. Independently implemented; no model files or source copied. Never load external pickle files. No geographic or remote-work risk penalties, corporate-suffix verification, or percentage trust claims.

ML gates: establish dataset license and lineage; identify US-only rows from explicit metadata; audit duplicates and label conflicts; split by employer or duplicate cluster before vectorizer fit; keep a frozen test set; compare rule-only and model-only precision/recall; validate calibration and modern examples. Export only versioned numeric weights and vocabulary in bounded JSON if evaluation supports deployment. No model trained or deployed in this batch.

## Offline dataset audit

Run `python scripts/audit_us_dataset.py /path/to/raw_emscad.csv`. This deliberately accepts only raw EMSCAD columns with explicit US-prefixed location metadata; it reports aggregate counts, exact normalized duplicates and conflicting labels. No row text or dataset is uploaded or committed. It is not a semantic duplicate detector, employer-group split or license verification. ScamShield's cleaned dataset is not assumed equivalent. A real dataset audit remains required before training.
