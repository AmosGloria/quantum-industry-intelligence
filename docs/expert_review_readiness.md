# Expert Review Readiness

## Purpose

This document packages the project for independent expert review of
classification quality, evidence interpretation, coverage limitations, and
unsupported-claim boundaries.

## Review Package

1. Use `reports/validation_report.json` for machine-checked input quality.
2. Use `data/analytical/pipeline_manifest.json` for provenance and run metrics.
3. Use `data/analytical/intelligence_synthesis.json` for the current synthesis.
4. Use `data/analytical/news_records.csv` for record-level source evidence.
5. Use `data/analytical/evidence_and_sensitivity.csv` for assignment sensitivity.
6. Use `docs/data_dictionary.md` for field and entity semantics.
7. Use `docs/source_data_correction_log.md` for known source corrections.

## Expert Review Questions

- Are primary and supporting classifications consistent with the evidence?
- Is each organization-technology association supported by the stated basis?
- Should any technology assignment be changed, downgraded, or removed?
- Are development status values interpreted consistently?
- Is the geography standardization semantically correct?
- Are funding and investment records evidence-linked and clearly limited?
- Does any synthesis statement exceed the available evidence?

## Required Boundaries

Experts must not convert:

- association into direct organization attribution;
- category counts into comprehensive global market share;
- country reporting context into operational location;
- funding records into known transaction amounts; or
- a pilot baseline into a forecast.

## Review Record

Each expert decision should record the record or entity identifier, reviewer,
review date, original classification, proposed classification, evidence
location, rationale, and disposition. Unsupported decisions remain pending
rather than silently changing source data.
