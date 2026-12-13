# Source Data Correction Log

## Purpose

This document records factual corrections made to the
original source dataset outside the automated data
cleaning pipeline.

Source-level corrections are documented to maintain
data accuracy, transparency, traceability and
reproducibility.

## Correction COR-001 and COR-002

### Record Information

- Record ID: QNT-010
- Company: Qubit Pharmaceuticals, Sorbonne Université,
  and Q-CTRL
- Correction Date: 2026-12-13
- Quality Dimension: Accuracy and Temporal Consistency

### Issue Identified

The publication date preceded the announcement date
by 61 days.

The discrepancy was detected during the independent
date consistency validation performed by
src/validate_cleaned.py.

### Original Values

- Announcement Date: 2026-11-21
- Publication Date: 2026-09-21

### Corrected Values

- Announcement Date: 2026-09-21
- Publication Date: 2026-11-21

### Supporting Evidence

- Announcement source: [Insert verified source URL]
- Publication source: [Insert verified source URL]

### Corrective Action

The affected dates were corrected directly in the
original Google Sheets dataset rather than hardcoded
into the automated cleaning script.

The updated dataset was exported and the cleaning
and validation pipelines were executed again.

### Rationale

The discrepancy represented a source-data accuracy
issue rather than a systematic formatting or
standardisation problem.

Correcting the upstream dataset prevents the
incorrect values from propagating into subsequent
processed datasets.

### Validation Results

- Workbook structure: PASS
- Missing values: PASS
- Identifier and referential integrity: PASS
- Category and assessment: PASS
- Date consistency: PASS

### Outcome

No remaining chronological inconsistencies were
detected by the validation script.

### Correction Method

Manual upstream source correction followed by
automated downstream validation.