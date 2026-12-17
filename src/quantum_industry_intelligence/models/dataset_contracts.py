from dataclasses import dataclass

@dataclass(frozen=True)
class ColumnContract:
    name: str
    data_type: str
    nullable: bool = False

@dataclass(frozen=True)
class DatasetContract:
    name: str
    source: str
    grain: str
    primary_key: tuple[str, ...]
    columns: tuple[ColumnContract, ...]
    foreign_keys: tuple[tuple[str, str, str], ...] = ()


def _columns(
    *columns: tuple[str, str, bool],
) -> tuple[ColumnContract, ...]:
    return tuple(
        ColumnContract(name, data_type, nullable)
        for name, data_type, nullable in columns
    )


DATASET_CONTRACTS: dict[str, DatasetContract] = {
    "news_records": DatasetContract(
        name="News Records",
        source="data/processed/quantum_news_cleaned.xlsx::News_Dataset",
        grain="One row per verified quantum-industry news record.",
        primary_key=("Record ID",),
        columns=_columns(
            ("Record ID", "string", False),
            ("Company", "string", False),
            ("Headline", "string", False),
            ("Announcement Date", "date", False),
            ("Publication Date", "date", False),
            ("Country", "string", False),
            ("Primary Category", "string", False),
            ("Technology Type", "string", False),
            ("Development Status", "string", False),
            ("Primary Source URL", "string", False),
            ("Supporting Source URL", "string", True),
            ("Verification Status", "string", False),
            ("Verification Notes", "string", True),
        ),
    ),
    "verification_records": DatasetContract(
        name="Verification Records",
        source=(
            "data/processed/quantum_news_cleaned.xlsx::Verification_Log"
        ),
        grain="One row per evidence-backed verification claim.",
        primary_key=("Claim ID",),
        columns=_columns(
            ("Record ID", "string", False),
            ("Claim ID", "string", False),
            ("What was Checked", "string", False),
            ("Assessment", "string", False),
        ),
        foreign_keys=(("Record ID", "news_records", "Record ID"),),
    ),
    "industry_categories": DatasetContract(
        name="Industry Categories",
        source=(
            "data/processed/quantum_news_cleaned.xlsx::Category_Guide"
        ),
        grain="One row per controlled industry category.",
        primary_key=("Category ID",),
        columns=_columns(
            ("Category ID", "string", False),
            ("Primary Category", "string", False),
            ("Definition", "string", False),
            ("Inclusion Criteria", "string", False),
            ("Exclusion / Boundary Rule", "string", False),
            ("Example", "string", False),
        ),
    ),
    "data_quality_audit": DatasetContract(
        name="Data Quality Audit",
        source=(
            "data/processed/quantum_news_cleaned.xlsx::Data_Quality_Audit"
        ),
        grain="One row per executed data-quality audit check.",
        primary_key=("Audit ID",),
        columns=_columns(
            ("Audit ID", "string", False),
            ("Quality Dimension", "string", False),
            ("Audit Check", "string", False),
            ("Expected Result", "string", False),
            ("Actual Result", "string", False),
            ("Audit Status", "string", False),
            ("Issues Identified", "string", False),
            ("Corrective Action", "string", False),
            ("Audit Date", "date", False),
        ),
    ),
    "technology_taxonomy": DatasetContract(
        name="Technology Taxonomy",
        source="data/reference/technology_taxonomy.csv",
        grain="One row per controlled technology taxonomy label.",
        primary_key=("Technology ID",),
        columns=_columns(
            ("Technology ID", "string", False),
            ("Dimension", "string", False),
            ("Technology Label", "string", False),
            ("Definition", "string", False),
            ("Inclusion Criteria", "string", False),
            ("Exclusion Criteria", "string", False),
        ),
    ),
    "record_technology_mappings": DatasetContract(
        name="Record-Technology Mappings",
        source="data/reference/technology_mappings.csv",
        grain="One row per record and technology assignment.",
        primary_key=("Record ID", "Technology ID"),
        columns=_columns(
            ("Record ID", "string", False),
            ("Technology ID", "string", False),
            ("Evidence", "string", False),
            ("Assignment Basis", "string", False),
        ),
        foreign_keys=(
            ("Record ID", "news_records", "Record ID"),
            ("Technology ID", "technology_taxonomy", "Technology ID"),
        ),
    ),
    "organizations": DatasetContract(
        name="Organizations",
        source="data/reference/organizations.csv",
        grain="One row per canonical organization entity.",
        primary_key=("Organisation ID",),
        columns=_columns(
            ("Organisation ID", "string", False),
            ("Organisation Name", "string", False),
        ),
    ),
    "record_organization_mappings": DatasetContract(
        name="Record-Organization Mappings",
        source="data/reference/record_organization_mappings.csv",
        grain="One row per record and organization association.",
        primary_key=("Record ID", "Organisation ID"),
        columns=_columns(
            ("Record ID", "string", False),
            ("Organisation ID", "string", False),
        ),
        foreign_keys=(
            ("Record ID", "news_records", "Record ID"),
            (
                "Organisation ID",
                "organizations",
                "Organisation ID",
            ),
        ),
    ),
}
