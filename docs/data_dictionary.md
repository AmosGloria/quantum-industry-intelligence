# Analytical Data Dictionary

## 1. Purpose and Scope

This dictionary defines the grain, keys, schemas, relationships, controlled
vocabularies, validation rules, and limitations for the Quantum Industry
Intelligence analytical model. It describes both persisted datasets and
derived datasets that must be reproducibly generated from them.

The model preserves the distinction between:

- a news record;
- an organization entity;
- a record-to-organization association;
- a record-to-technology assignment;
- organization co-occurrence;
- organization-technology association;
- direct organization-specific technology attribution;
- evidence location;
- source verification; and
- classification correctness.

No derived dataset may be interpreted as a source record or as direct
organizational capability unless its attribution rules explicitly support that
interpretation.

## 2. Naming and Key Rules

- `Record ID` is the stable news-record key in the form `QNT-NNN`.
- `Claim ID` is the stable verification key in the form `QNT-NNN-CNN`.
- `Category ID` is the stable category key.
- `Technology ID` is the stable taxonomy key in the form `[TD|PM|TC|AA|CP]-NNN`.
- `Organisation ID` is the stable organization key in the form `ORG-NNN`.
- Composite keys are explicitly listed for relationship datasets.
- Stable identifiers are never derived from display labels during analysis.
- A relationship key is unique after applying its documented grain.
- Foreign keys must resolve to their parent entity.

## 3. Core Entity Datasets

### 3.1 News Records

| Attribute | Value |
|---|---|
| Purpose | Stores the source-level quantum-industry development or event. |
| Source | `data/processed/quantum_news_cleaned.xlsx::News_Dataset` |
| Grain | One row per news record. |
| Primary key | `Record ID` |
| Foreign keys | `Primary Category` references `Industry Categories.Primary Category`. |
| Required columns | All columns except `Supporting Source URL` and `Verification Notes`. |
| Nullable columns | `Supporting Source URL`, `Verification Notes` |
| Controlled vocabularies | `Primary Category`; `Verification Status`; `Development Status` is descriptive and should be standardized before use as a controlled dimension. |
| Validation rules | Unique and correctly formatted `Record ID`; no empty required values; valid dates; publication date not before announcement date; valid category; valid verification status; source URLs preserved. |
| Known limitations | The pilot dataset is not comprehensive global coverage. `Company` is a display label and is not the organization entity key. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Company` | string | No |
| `Headline` | string | No |
| `Announcement Date` | date | No |
| `Publication Date` | date | No |
| `Country` | string | No |
| `Primary Category` | string | No |
| `Technology Type` | string | No |
| `Development Status` | string | No |
| `Primary Source URL` | string | No |
| `Supporting Source URL` | string | Yes |
| `Verification Status` | string | No |
| `Verification Notes` | string | Yes |

### 3.2 Organizations

| Attribute | Value |
|---|---|
| Purpose | Defines canonical organization entities independently of source-label spelling. |
| Source | `data/reference/organizations.csv` |
| Grain | One row per organization entity. |
| Primary key | `Organisation ID` |
| Foreign keys | None. |
| Required columns | `Organisation ID`, `Organisation Name` |
| Nullable columns | None. |
| Controlled vocabularies | Organization names are controlled reference data; aliases require a separate alias dataset before being introduced. |
| Validation rules | Unique `Organisation ID`; unique organization name; identifier format `ORG-NNN`; no empty values. |
| Known limitations | Organization type, jurisdiction, and canonical web identity are not yet available and must not be inferred from names. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Organisation ID` | string | No |
| `Organisation Name` | string | No |

### 3.3 Technology Taxonomy

| Attribute | Value |
|---|---|
| Purpose | Defines controlled technology labels and inclusion/exclusion rules. |
| Source | `data/reference/technology_taxonomy.csv` |
| Grain | One row per taxonomy label. |
| Primary key | `Technology ID` |
| Foreign keys | None. |
| Required columns | All columns. |
| Nullable columns | None. |
| Controlled vocabularies | `Dimension` is one of Technology Domain, Physical Modality, Technology Capability, Application Area, and Computing Paradigm. |
| Validation rules | Unique identifier; unique `(Dimension, Technology Label)`; identifier prefix matches dimension; no empty values. |
| Known limitations | The taxonomy is a project-controlled classification scheme, not a complete external industry taxonomy. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Technology ID` | string | No |
| `Dimension` | string | No |
| `Technology Label` | string | No |
| `Definition` | string | No |
| `Inclusion Criteria` | string | No |
| `Exclusion Criteria` | string | No |

### 3.4 Industry Categories

| Attribute | Value |
|---|---|
| Purpose | Defines controlled industry-category meanings and boundaries. |
| Source | `data/processed/quantum_news_cleaned.xlsx::Category_Guide` |
| Grain | One row per category. |
| Primary key | `Category ID` |
| Foreign keys | None. |
| Required columns | All columns. |
| Nullable columns | None. |
| Controlled vocabularies | `Primary Category` is the category label used in news records. |
| Validation rules | Unique category ID and category label; no empty values; all news categories resolve to this table. |
| Known limitations | Category guidance is descriptive and may require expert review when new categories are introduced. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Category ID` | string | No |
| `Primary Category` | string | No |
| `Definition` | string | No |
| `Inclusion Criteria` | string | No |
| `Exclusion / Boundary Rule` | string | No |
| `Example` | string | No |

### 3.5 Geographical Attributes

| Attribute | Value |
|---|---|
| Purpose | Provides the source and standardized country attributes used by geographical analysis. |
| Source | `News Records.Country`; controlled mapping in `standardization.py`. |
| Grain | One row per news record and standardized country. |
| Primary key | `Record ID` |
| Foreign keys | `Record ID` references `News Records.Record ID`. |
| Required columns | `Record ID`, `Country`, `Standardised Country` |
| Nullable columns | None. |
| Controlled vocabularies | Standardized country labels are controlled through the shared country mapping. |
| Validation rules | Every record has a source country and standardized country; mappings are explicit; no country is inferred without evidence. |
| Known limitations | Country describes the source record's stated geography, not necessarily every organization's headquarters or operating jurisdiction. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Country` | string | No |
| `Standardised Country` | string | No |

## 4. Relationship Datasets

### 4.1 Verification Records

| Attribute | Value |
|---|---|
| Purpose | Records the claim-level source verification assessment. |
| Source | `data/processed/quantum_news_cleaned.xlsx::Verification_Log` |
| Grain | One row per verification claim. |
| Primary key | `Claim ID` |
| Foreign keys | `Record ID` references `News Records.Record ID`. |
| Required columns | All columns. |
| Nullable columns | None. |
| Controlled vocabularies | `Assessment` is Confirmed, Confirmed as announced, Confirmed as reported, or Not established. |
| Validation rules | Unique claim ID; claim identifier derives from its record ID; exact five claims per current news record; valid assessment. |
| Known limitations | A verification assessment confirms the claim as represented by the project; it is separate from technology classification correctness. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Claim ID` | string | No |
| `What was Checked` | string | No |
| `Assessment` | string | No |

### 4.2 Record-Organization Mappings

| Attribute | Value |
|---|---|
| Purpose | Associates a news record with organizations explicitly named in its source context. |
| Source | `data/reference/record_organization_mappings.csv` |
| Grain | One row per record and organization. |
| Primary key | `Record ID`, `Organisation ID` |
| Foreign keys | `Record ID` to News Records; `Organisation ID` to Organizations. |
| Required columns | `Record ID`, `Organisation ID` |
| Nullable columns | None. |
| Controlled vocabularies | Organization IDs are controlled by `organizations.csv`. |
| Validation rules | Unique pair; complete record coverage; every organization ID resolves; no missing values. |
| Known limitations | Association establishes source-context co-occurrence, not ownership, capability, or a partnership commitment. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Organisation ID` | string | No |

### 4.3 Record-Technology Mappings

| Attribute | Value |
|---|---|
| Purpose | Records technology assignments and their evidence basis. |
| Source | `data/reference/technology_mappings.csv` |
| Grain | One row per record and technology assignment. |
| Primary key | `Record ID`, `Technology ID` |
| Foreign keys | `Record ID` to News Records; `Technology ID` to Technology Taxonomy. |
| Required columns | All columns. |
| Nullable columns | None. |
| Controlled vocabularies | `Assignment Basis` is Explicit or Contextual. |
| Validation rules | Unique pair; complete record coverage; valid taxonomy IDs; evidence non-empty; valid assignment basis. |
| Known limitations | Evidence text location is not equivalent to independent source verification or classification correctness. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Technology ID` | string | No |
| `Evidence` | string | No |
| `Assignment Basis` | string | No |

### 4.4 Organization Co-occurrence

| Attribute | Value |
|---|---|
| Purpose | Represents organizations named together in the same news record. |
| Source | Derived from Record-Organization Mappings. |
| Grain | One row per unordered organization pair per record. |
| Primary key | `Record ID`, `Organisation A ID`, `Organisation B ID` |
| Foreign keys | `Record ID` to News Records; both organization IDs to Organizations. |
| Required columns | `Record ID`, `Organisation A ID`, `Organisation B ID` |
| Nullable columns | None. |
| Controlled vocabularies | Organization IDs are controlled; pair ordering is canonical by organization ID. |
| Validation rules | No self-pair; unique pair per record; count equals the sum of `n*(n-1)/2` for mapped organizations per record. |
| Known limitations | Co-occurrence does not establish a partnership, collaboration, or direct relationship. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Organisation A ID` | string | No |
| `Organisation B ID` | string | No |

### 4.5 Organization-Technology Associations

| Attribute | Value |
|---|---|
| Purpose | Separates record-level co-occurrence from direct organization-specific technology attribution. |
| Source | Derived from Record-Organization Mappings and Record-Technology Mappings. |
| Grain | One row per record, organization, technology, and attribution type. |
| Primary key | `Record ID`, `Organisation ID`, `Technology ID`, `Attribution Type` |
| Foreign keys | `Record ID` to News Records; `Organisation ID` to Organizations; `Technology ID` to Technology Taxonomy. |
| Required columns | `Record ID`, `Organisation ID`, `Technology ID`, `Attribution Type`, `Evidence` |
| Nullable columns | None. |
| Controlled vocabularies | `Attribution Type` is Record-Level Association, Partnership-Level Association, or Direct Organization-Specific Attribution. |
| Validation rules | Preserve source relationship counts; prohibit direct attribution without organization-specific evidence; no duplicate key; evidence retained. |
| Known limitations | Not yet materialized. A shared record establishes contextual association only; direct attribution requires organization-specific supporting evidence. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Organisation ID` | string | No |
| `Technology ID` | string | No |
| `Attribution Type` | string | No |
| `Evidence` | string | No |

### 4.6 Modality-Capability Relationships

| Attribute | Value |
|---|---|
| Purpose | Represents co-occurrence of a physical modality and technology capability within a record. |
| Source | Derived from Record-Technology Mappings and Technology Taxonomy. |
| Grain | One row per record, physical modality, and technology capability. |
| Primary key | `Record ID`, `Physical Modality ID`, `Technology Capability ID` |
| Foreign keys | `Record ID` to News Records; both technology IDs to Technology Taxonomy. |
| Required columns | `Record ID`, `Physical Modality ID`, `Technology Capability ID` |
| Nullable columns | None. |
| Controlled vocabularies | IDs must have dimensions Physical Modality and Technology Capability respectively. |
| Validation rules | Unique relationship; expected count is the Cartesian product of modality and capability assignments per record; no duplicate key. |
| Known limitations | The relationship is record-level co-occurrence, not a claim that the capability is causally enabled by the modality. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Physical Modality ID` | string | No |
| `Technology Capability ID` | string | No |

## 5. Governance Datasets

### 5.1 Data Quality Audit

| Attribute | Value |
|---|---|
| Purpose | Records the outcome and corrective action for executed data-quality checks. |
| Source | `data/processed/quantum_news_cleaned.xlsx::Data_Quality_Audit` |
| Grain | One row per audit check. |
| Primary key | `Audit ID` |
| Foreign keys | None in the current schema. |
| Required columns | All columns. |
| Nullable columns | None in the current dataset. |
| Controlled vocabularies | `Audit Status` is PASS or FAIL; explicit explanatory text such as `None` is preserved as text rather than interpreted as a missing value. |
| Validation rules | Unique audit ID; valid date; status and evidence fields populated; corrections documented. |
| Known limitations | Audit records are not linked to individual source rows in the current schema. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Audit ID` | string | No |
| `Quality Dimension` | string | No |
| `Audit Check` | string | No |
| `Expected Result` | string | No |
| `Actual Result` | string | No |
| `Audit Status` | string | No |
| `Issues Identified` | string | No |
| `Corrective Action` | string | No |
| `Audit Date` | date | No |

### 5.2 Evidence References

| Attribute | Value |
|---|---|
| Purpose | Separates source-reference availability from evidence location and source verification. |
| Source | News source URL fields and technology-mapping evidence text. |
| Grain | One row per record, source role, and URL. |
| Primary key | `Record ID`, `Source Role`, `Source URL` |
| Foreign keys | `Record ID` references News Records. |
| Required columns | `Record ID`, `Source Role`, `Source URL` |
| Nullable columns | None for a materialized reference. |
| Controlled vocabularies | `Source Role` is Primary or Supporting. |
| Validation rules | URL non-empty and valid; source role controlled; no duplicate reference; source URL retained independently of displayed text. |
| Known limitations | URL availability does not prove that the referenced content supports every claim. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Source Role` | string | No |
| `Source URL` | string | No |

### 5.3 Classification Metadata

| Attribute | Value |
|---|---|
| Purpose | Stores the methodological basis of a technology assignment independently from evidence and source verification. |
| Source | Record-Technology Mappings. |
| Grain | One row per record and technology assignment. |
| Primary key | `Record ID`, `Technology ID` |
| Foreign keys | Both keys reference their corresponding entity datasets. |
| Required columns | `Record ID`, `Technology ID`, `Assignment Basis`, `Evidence` |
| Nullable columns | None. |
| Controlled vocabularies | `Assignment Basis` is Explicit or Contextual. |
| Validation rules | Exactly one metadata row per record-technology assignment; evidence retained; basis is controlled. |
| Known limitations | Assignment basis describes classification methodology, not source verification or factual correctness. |

Schema:

| Column | Type | Nullable |
|---|---|---|
| `Record ID` | string | No |
| `Technology ID` | string | No |
| `Assignment Basis` | string | No |
| `Evidence` | string | No |

## 6. Cross-Dataset Reconciliation Rules

1. Every verification record resolves to a news record.
2. Every record-organization mapping resolves to a news record and organization.
3. Every record-technology mapping resolves to a news record and taxonomy label.
4. Every news record has at least one organization mapping.
5. Every news record has at least one technology mapping.
6. Organization co-occurrence counts are derived from organization mappings.
7. Modality-capability counts are derived from technology mappings.
8. Organization-technology associations preserve source relationship counts and
   attribution type.
9. Evidence text may be located in source fields, but location is not verification.
10. Source verification is not classification correctness.

## 7. Data Governance

- Raw and processed source datasets are immutable analytical inputs unless a
  documented source correction is approved.
- Reference data changes require schema and controlled-vocabulary validation.
- Stable identifiers are assigned once and never reused.
- Analytical datasets are regenerated from source and reference data.
- Source corrections are documented in `docs/source_data_correction_log.md`.
- Failures are explicit; invalid foreign keys or duplicate relationship keys
  must not silently pass.
