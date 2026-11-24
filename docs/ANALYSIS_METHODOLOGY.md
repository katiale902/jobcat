# Analysis methodology

## Current job-to-resume comparison

Jobcat currently tokenizes the job title and description and compares distinct
terms with terms in the selected resume. Its reported score is keyword
coverage, not a hiring probability or a determination that a person has or
lacks a qualification. Missing terms are explicitly described as terms not
found in the resume.

The default rule set is `keyword-coverage-v1` in `jobcat.matching`. Callers can
provide an `AnalysisRules` value with a distinct version and stop-word set.
Existing callers use the unchanged default rule set. Relevant resume excerpts
are selected from matching terms.

## Evidence and confidence

The new domain model and schema are foundations; the repository does not yet
generate Career DNA findings or perform automated skill extraction. When
findings are added, they must store a rule version, source reference,
supporting evidence links, creation time, explanation, confidence class, and
user correction status.

Confidence describes evidence quality only. It must not be interpreted as a
chance of hiring or used to assert a qualification without supporting evidence
and user review. Inferred skills must remain unconfirmed until the user accepts
them.

## Future methods

Future rule-based analyses must document inputs, normalization, classification
rules, uncertainty, limitations, and source provenance. Every result must be
reproducible from its recorded algorithm version and inputs. Unknown or
ambiguous information must remain unknown or ambiguous rather than being
silently treated as positive or negative evidence.
