# US market and ML research plan

English and US employment are the initial supported scope. Discovery view defaults to explicitly US-labeled records. Unknown and outside-market records remain accessible in a separate review filter; no data is deleted. Location classification is intentionally conservative and does not establish work authorization. Manual capture and CLI feeds still accept records for review, including legacy records. State-only locations require further normalization work.

ScamShield (https://github.com/dasouvik122005/ScamShield, MIT, copyright 2026 Souvik Das) inspired contact and descriptive language indicators. Independently implemented; no model files or source copied. Never load external pickle files. No geographic or remote-work risk penalties, corporate-suffix verification, or percentage trust claims.

ML gates: establish dataset license and lineage; identify US-only rows from explicit metadata; audit duplicates and label conflicts; split by employer or duplicate cluster before vectorizer fit; keep a frozen test set; compare rule-only and model-only precision/recall; validate calibration and modern examples. Export only versioned numeric weights and vocabulary in bounded JSON if evaluation supports deployment. No model trained or deployed in this batch.

## Offline dataset audit

Run `python scripts/audit_us_dataset.py /path/to/raw_emscad.csv`. This deliberately accepts only raw EMSCAD columns with explicit US-prefixed location metadata; it reports aggregate counts, exact normalized duplicates and conflicting labels. No row text or dataset is uploaded or committed. It is not a semantic duplicate detector, employer-group split or license verification. ScamShield's cleaned dataset is not assumed equivalent. A real dataset audit remains required before training.

## Experimental training baseline

With Jobcat installed, run `python scripts/train_us_model.py /path/to/raw_emscad.csv`. The standard-library binary-feature multinomial Naive Bayes baseline filters explicit US locations, drops conflicting exact duplicates, splits deterministically by normalized company-profile hash (or text hash where missing), learns vocabulary only on training data, selects an F1 threshold on validation, and compares rules, model, and either flag on held-out data. All three folds must contain both labels. No artifact is exported, no network calls are made and no runtime classifier is enabled. Profile hashes are only a grouping proxy; employer identity and semantic duplicates remain unresolved. The historical test is not modern independent validation. Tokens can contain personal information even after simple contact removal; do not publish weights without a privacy review. Report counts and metrics only.
