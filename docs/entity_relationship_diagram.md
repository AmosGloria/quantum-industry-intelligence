# Entity Relationship Diagram

The diagram reflects the current persisted model and the derived datasets that
are required by the analytical architecture.

```mermaid
erDiagram
    NEWS_RECORDS ||--o{ VERIFICATION_RECORDS : "has claims"
    CATEGORY_GUIDE ||--o{ NEWS_RECORDS : "classifies"
    NEWS_RECORDS ||--o{ RECORD_ORGANIZATION_MAPPINGS : "names"
    ORGANIZATIONS ||--o{ RECORD_ORGANIZATION_MAPPINGS : "is named in"
    NEWS_RECORDS ||--o{ RECORD_TECHNOLOGY_MAPPINGS : "assigns"
    TECHNOLOGY_TAXONOMY ||--o{ RECORD_TECHNOLOGY_MAPPINGS : "defines"
    NEWS_RECORDS ||--o{ GEOGRAPHICAL_ATTRIBUTES : "has geography"
    NEWS_RECORDS ||--o{ EVIDENCE_REFERENCES : "cites"
    NEWS_RECORDS ||--o{ ORGANIZATION_CO_OCCURRENCE : "co-occurs within"
    ORGANIZATIONS ||--o{ ORGANIZATION_CO_OCCURRENCE : "participant A"
    ORGANIZATIONS ||--o{ ORGANIZATION_CO_OCCURRENCE : "participant B"
    NEWS_RECORDS ||--o{ ORGANIZATION_TECHNOLOGY_ASSOCIATIONS : "contextualizes"
    ORGANIZATIONS ||--o{ ORGANIZATION_TECHNOLOGY_ASSOCIATIONS : "is associated with"
    TECHNOLOGY_TAXONOMY ||--o{ ORGANIZATION_TECHNOLOGY_ASSOCIATIONS : "is assigned to"
    NEWS_RECORDS ||--o{ MODALITY_CAPABILITY_RELATIONSHIPS : "co-occurs within"
    TECHNOLOGY_TAXONOMY ||--o{ MODALITY_CAPABILITY_RELATIONSHIPS : "modality"
    TECHNOLOGY_TAXONOMY ||--o{ MODALITY_CAPABILITY_RELATIONSHIPS : "capability"
    RECORD_TECHNOLOGY_MAPPINGS ||--o| CLASSIFICATION_METADATA : "has basis"

    NEWS_RECORDS {
        string Record_ID PK
        string Primary_Category FK
        date Announcement_Date
        date Publication_Date
        string Country
        string Primary_Source_URL
        string Supporting_Source_URL
    }

    VERIFICATION_RECORDS {
        string Claim_ID PK
        string Record_ID FK
        string Assessment
    }

    CATEGORY_GUIDE {
        string Category_ID PK
        string Primary_Category
    }

    ORGANIZATIONS {
        string Organisation_ID PK
        string Organisation_Name
    }

    RECORD_ORGANIZATION_MAPPINGS {
        string Record_ID PK_FK
        string Organisation_ID PK_FK
    }

    TECHNOLOGY_TAXONOMY {
        string Technology_ID PK
        string Dimension
        string Technology_Label
    }

    RECORD_TECHNOLOGY_MAPPINGS {
        string Record_ID PK_FK
        string Technology_ID PK_FK
        string Evidence
        string Assignment_Basis
    }

    GEOGRAPHICAL_ATTRIBUTES {
        string Record_ID PK_FK
        string Country
        string Standardised_Country
    }

    EVIDENCE_REFERENCES {
        string Record_ID PK_FK
        string Source_Role PK
        string Source_URL PK
    }

    ORGANIZATION_CO_OCCURRENCE {
        string Record_ID PK_FK
        string Organisation_A_ID PK_FK
        string Organisation_B_ID PK_FK
    }

    ORGANIZATION_TECHNOLOGY_ASSOCIATIONS {
        string Record_ID PK_FK
        string Organisation_ID PK_FK
        string Technology_ID PK_FK
        string Attribution_Type PK
        string Evidence
    }

    MODALITY_CAPABILITY_RELATIONSHIPS {
        string Record_ID PK_FK
        string Physical_Modality_ID PK_FK
        string Technology_Capability_ID PK_FK
    }

    CLASSIFICATION_METADATA {
        string Record_ID PK_FK
        string Technology_ID PK_FK
        string Assignment_Basis
        string Evidence
    }
```

## Relationship Semantics

- `Record-Organization Mappings` is a source-context association.
- `Organization Co-occurrence` is derived and does not imply a partnership.
- `Organization-Technology Associations` preserves attribution type and is not
  yet materialized.
- `Direct Organization-Specific Attribution` requires organization-specific
  supporting evidence.
- `Modality-Capability Relationships` is a record-level co-occurrence.
- `Evidence References` records source availability, not source verification.
- `Classification Metadata` records assignment methodology, not factual
  correctness.
