# Source Data Correction Log

## 1. Purpose

This document records manual corrections applied to the original
Google Sheets dataset outside the automated data-cleaning pipeline.
It establishes a traceable record of source-level discrepancies,
corrective actions, implementation decisions and subsequent
validation outcomes.
The objective is to maintain data accuracy, consistency,
integrity, transparency and reproducibility throughout the
Quantum Industry Intelligence project.

## 2. Correction Methodology

Manual source-level corrections are distinguished from automated
data-cleaning operations.

Where an error originates from manual data entry or an incorrectly
defined controlled vocabulary, the correction is applied directly
to the original Google Sheets dataset.

The correction workflow comprises:

1. Identification of the data-quality issue.
2. Investigation of the underlying cause.
3. Determination of the appropriate corrected value.
4. Manual correction in Google Sheets.
5. Export and replacement of the raw dataset.
6. Execution of the automated cleaning pipeline.
7. Independent validation of the processed dataset.
8. Documentation of the correction and validation outcome.

This approach maintains upstream data integrity and prevents
unnecessary hardcoded exceptions within the cleaning pipeline.

## 3. Correction Register

| Correction ID | Affected Field | Quality Dimension | Correction Method | Status |
|---|---|---|---|---|
| COR-001 | Verification Status | Validity and Consistency | Manual upstream correction | Validated |
| COR-002 | Announcement Date | Accuracy | Manual upstream correction | Chronology validated |
| COR-003 | Publication Date | Accuracy and Temporal Consistency | Manual upstream correction | Chronology validated |

## 4. Detailed Correction Records

### 4.1 COR-001: Verification Status Terminology

#### Issue Identified

A typographical error was identified in the controlled vocabulary
used to define verification status values in the original
Google Sheets dataset.

The incorrectly defined label did not conform to the intended
verification status terminology.

#### Original and Corrected Values

| Attribute | Value |
|---|---|
| Affected field | Verification Status |
| Original value | Primary souce confirmd |
| Corrected value | Primary source confirmed |
| Error type | Typographical error |
| Quality dimension | Validity and Consistency |
| Correction platform | Google Sheets |
| Correction method | Manual upstream correction |

#### Root Cause

The discrepancy originated from a typographical error introduced
during the initial definition of the verification status
controlled vocabulary in Google Sheets.
It was not introduced by the automated data-cleaning pipeline.

#### Corrective Action

The incorrect verification status label was corrected directly
in the original Google Sheets dataset.

The updated workbook was exported and used to replace the
previous raw dataset.
The existing cleaning and validation pipelines were subsequently
executed against the corrected dataset.
No typo-specific replacement logic was introduced into
the Python cleaning script for this correction.

#### Technical Rationale

Correcting the controlled vocabulary at its origin ensures
that subsequent data entries and dataset exports use the
intended verification status terminology.

This prevents the continued propagation of an incorrectly
defined categorical value and avoids unnecessary downstream
remediation.

The correction standardises the textual representation of the
verification status without changing its intended meaning
or underlying verification assessment.

#### Validation Outcome

- Records inspected: 25
- Records containing the approved verification status: 25
- Remaining non-standard verification status values: 0
- Verification status validation: PASS
- Category and assessment validation: PASS

Resolution status: Corrected and validated.

### 4.2 COR-002 and COR-003: Announcement and Publication Dates

#### Record Information

- Record ID: QNT-010
- Company: Qubit Pharmaceuticals, Sorbonne Université, and Q-CTRL
- Affected worksheet: News_Dataset
- Correction date: 2026-12-13
- Quality dimensions: Accuracy and Temporal Consistency

#### Issue Identified

Independent date consistency validation identified a
chronological discrepancy in which the publication date
preceded the announcement date by 61 days.

The discrepancy was detected during the execution of
`src/validate_cleaned.py`.

#### Original and Corrected Values

| Field | Original Value | Corrected Value |
|---|---|---|
| Announcement Date | 2026-11-21 | 2026-09-21 |
| Publication Date | 2026-09-21 | 2026-11-21 |

#### Supporting Evidence

- Announcement source: https://journals.aps.org/prresearch/abstract/10.1103/gyqr-mv1h
- Publication source: https://quantumcomputingreport.com/qubit-pharmaceuticals-sorbonne-universite-and-q-ctrl-demonstrate-3d-protein-hydration-site-prediction-on-ibm-heron-processors/

#### Root Cause

The discrepancy originated from incorrect date assignments
within the original source dataset.

The issue concerned the factual representation and chronological
relationship of the announcement and publication dates rather
than their formatting or data types.

#### Corrective Action

The affected announcement and publication dates were corrected
directly in the original Google Sheets dataset.

The corrected workbook was exported and used to replace the
previous raw dataset.

The automated cleaning and independent validation pipelines
were subsequently re-executed.

No record-specific date replacement was hardcoded into
`src/clean.py`, and the existing date consistency validation
rules were retained.

#### Technical Rationale

The discrepancy required source-level investigation and
correction rather than a generic programmatic transformation.

Automatically exchanging dates solely to satisfy chronological
validation would not establish their factual accuracy.

Correcting the upstream dataset maintains the integrity of
the original data collection process and prevents incorrect
date values from propagating into subsequent analytical outputs.

#### Validation Outcome

- Announcement date format validation: PASS
- Publication date format validation: PASS
- Future-date validation: PASS
- Chronological consistency validation: PASS
- Remaining chronological inconsistencies: 0

Resolution status: Corrected and chronologically validated.

Factual accuracy remains dependent on the supporting source
evidence retained for the corrected dates.

## 5. Post-Correction Pipeline Execution

Following the manual upstream corrections, the updated
dataset was processed using the existing Python scripts:

    python src/clean.py
    python src/validate_cleaned.py

The corrections did not require additional record-specific
transformation logic or relaxation of the existing
validation criteria.

The independent validation process was retained to confirm
that the corrected dataset satisfied the established
data-quality requirements.

## 6. Post-Correction Validation Summary

| Validation Component | Result |
|---|---|
| Workbook structure | PASS |
| Missing values | PASS |
| Identifier and referential integrity | PASS |
| Category and assessment | PASS |
| Date consistency | PASS |

### Final Dataset Metrics

| Metric | Result |
|---|---:|
| News records | 25 |
| Verification claims | 125 |
| Category definitions | 6 |
| Automated audit entries | 11 |
| Missing values in core datasets | 0 |
| Duplicate Claim IDs | 0 |
| Invalid Record IDs | 0 |
| Non-standard verification status values | 0 |
| Chronological inconsistencies | 0 |
| Preserved hyperlinks | 50 |
| Validation components passed | 5/5 |

All implemented validation components passed following
the source-level corrections and subsequent pipeline execution.

## 7. Data Governance and Traceability

The project maintains a separation of responsibilities between
source-data management, automated transformation, validation
and technical documentation.

| Component | Responsibility |
|---|---|
| Google Sheets | Source-data collection and manual upstream corrections |
| Raw dataset | Input snapshot for the cleaning pipeline |
| src/clean.py | Automated cleaning, standardisation and transformation |
| Data_Quality_Audit | Audit trail of automated cleaning operations |
| src/validate_cleaned.py | Independent data-quality validation |
| data_correction_log.md | Documentation of manual source-level corrections |
| Git | Version control and historical change traceability |

Manual source-level corrections are documented separately
from automated cleaning operations to ensure that each
intervention remains identifiable and traceable.

Historical source snapshots and supporting evidence should
be retained where available to facilitate reproducibility,
auditability and historical comparison.

## 8. Correction Policy

Future data-quality interventions should follow these principles:

- Correct factual inaccuracies at the source following
  appropriate evidence verification.

- Correct incorrectly defined controlled vocabulary at
  its point of origin.

- Address recurring and systematic data-quality issues
  through reproducible programmatic transformations.

- Avoid hardcoded exceptions where upstream correction
  provides a more sustainable resolution.

- Preserve existing validation criteria rather than
  modifying them solely to accommodate incorrect data.

- Document manual interventions and retain supporting evidence.

- Re-execute the cleaning and validation pipelines following
  changes to the source dataset.

## 9. Conclusion

The identified verification status terminology error and
announcement-publication date discrepancies were addressed
through manual upstream corrections in Google Sheets.

The corrected source dataset was subsequently exported,
processed and independently validated using the existing
Python-based data pipeline.

All five implemented validation components passed without
requiring record-specific correction logic or changes to
the established validation criteria.

This approach maintains a clear separation between source-data
remediation and automated data transformation while supporting
data integrity, traceability and reproducible analytical
workflows.