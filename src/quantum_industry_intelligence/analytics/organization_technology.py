import pandas as pd


ATTRIBUTION_RECORD_LEVEL = "Record-Level Association"
ATTRIBUTION_PARTNERSHIP_LEVEL = "Partnership-Level Association"
ATTRIBUTION_DIRECT = "Direct Organization-Specific Attribution"


def build_organization_technology_associations(
    record_organization_mappings: pd.DataFrame,
    record_technology_mappings: pd.DataFrame,
    news_records: pd.DataFrame,
    organizations: pd.DataFrame,
    technology_taxonomy: pd.DataFrame,
) -> pd.DataFrame:
    required_organization_columns = {
        "Record ID",
        "Organisation ID",
    }
    required_technology_columns = {
        "Record ID",
        "Technology ID",
        "Evidence",
        "Assignment Basis",
    }

    if not required_organization_columns.issubset(
        record_organization_mappings.columns
    ):
        raise ValueError(
            "Record-organization mappings are missing required columns."
        )

    if not required_technology_columns.issubset(
        record_technology_mappings.columns
    ):
        raise ValueError(
            "Record-technology mappings are missing required columns."
        )

    if not {"Record ID", "Primary Category"}.issubset(
        news_records.columns
    ):
        raise ValueError("News records are missing required columns.")

    if not {
        "Organisation ID",
        "Organisation Name",
    }.issubset(organizations.columns):
        raise ValueError("Organization entities are missing required columns.")

    if not {
        "Technology ID",
        "Dimension",
        "Technology Label",
    }.issubset(technology_taxonomy.columns):
        raise ValueError("Technology taxonomy is missing required columns.")

    associations = (
        record_organization_mappings.merge(
            record_technology_mappings,
            on="Record ID",
            how="inner",
            validate="many_to_many",
        )
        .merge(
            organizations,
            on="Organisation ID",
            how="left",
            validate="many_to_one",
        )
        .merge(
            technology_taxonomy[
                ["Technology ID", "Dimension", "Technology Label"]
            ],
            on="Technology ID",
            how="left",
            validate="many_to_one",
        )
        .merge(
            news_records[["Record ID", "Primary Category"]],
            on="Record ID",
            how="left",
            validate="many_to_one",
        )
    )

    associations["Attribution Type"] = ATTRIBUTION_RECORD_LEVEL

    partnership_ids = set(
        news_records.loc[
            news_records["Primary Category"] == "Partnerships",
            "Record ID",
        ]
    )
    associations.loc[
        associations["Record ID"].isin(partnership_ids),
        "Attribution Type",
    ] = ATTRIBUTION_PARTNERSHIP_LEVEL

    associations = associations[
        [
            "Record ID",
            "Organisation ID",
            "Organisation Name",
            "Technology ID",
            "Dimension",
            "Technology Label",
            "Evidence",
            "Assignment Basis",
            "Primary Category",
            "Attribution Type",
        ]
    ]

    return associations.sort_values(
        ["Record ID", "Organisation ID", "Technology ID"]
    ).reset_index(drop=True)


def build_partnership_technology_associations(
    associations: pd.DataFrame,
) -> pd.DataFrame:
    if "Attribution Type" not in associations.columns:
        raise ValueError("Associations are missing Attribution Type.")

    partnerships = associations[
        associations["Attribution Type"]
        == ATTRIBUTION_PARTNERSHIP_LEVEL
    ].copy()

    return partnerships[
        [
            "Record ID",
            "Organisation ID",
            "Organisation Name",
            "Technology ID",
            "Dimension",
            "Technology Label",
            "Evidence",
            "Assignment Basis",
        ]
    ].reset_index(drop=True)


def build_organization_technology_profiles(
    associations: pd.DataFrame,
) -> pd.DataFrame:
    required = {
        "Organisation ID",
        "Organisation Name",
        "Record ID",
        "Technology ID",
        "Dimension",
        "Technology Label",
        "Attribution Type",
    }

    if not required.issubset(associations.columns):
        raise ValueError("Associations are missing required profile columns.")

    profiles = (
        associations.groupby(
            ["Organisation ID", "Organisation Name"],
            as_index=False,
        )
        .agg(
            Associated_Records=("Record ID", "nunique"),
            Technology_Associations=("Technology ID", "size"),
            Unique_Technologies=("Technology ID", "nunique"),
            Dimensions=("Dimension", "nunique"),
            Explicit_Associations=(
                "Assignment Basis",
                lambda values: (values == "Explicit").sum(),
            ),
            Contextual_Associations=(
                "Assignment Basis",
                lambda values: (values == "Contextual").sum(),
            ),
            Direct_Attributions=(
                "Attribution Type",
                lambda values: (
                    values == ATTRIBUTION_DIRECT
                ).sum(),
            ),
        )
    )

    profiles["Contextual Share (%)"] = (
        profiles["Contextual_Associations"]
        / profiles["Technology_Associations"]
        * 100
    ).round(2)

    return profiles.sort_values(
        [
            "Associated_Records",
            "Technology_Associations",
            "Organisation Name",
        ],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def build_dimension_distribution(
    associations: pd.DataFrame,
    dimension: str,
) -> pd.DataFrame:
    filtered = associations[
        associations["Dimension"] == dimension
    ]

    distribution = (
        filtered.groupby(
            ["Organisation ID", "Organisation Name", "Technology Label"],
            as_index=False,
        )
        .agg(
            Associated_Records=("Record ID", "nunique"),
            Associations=("Technology ID", "size"),
        )
    )

    return distribution.sort_values(
        ["Associated_Records", "Associations", "Technology Label"],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def build_organization_type_technology_relationships(
    associations: pd.DataFrame,
    organization_types: pd.DataFrame,
) -> pd.DataFrame:
    required_association_columns = {
        "Organisation ID",
        "Technology ID",
        "Dimension",
        "Technology Label",
        "Record ID",
    }
    required_type_columns = {
        "Organisation ID",
        "Organisation Type",
    }

    if not required_association_columns.issubset(associations.columns):
        raise ValueError("Associations are missing required columns.")

    if not required_type_columns.issubset(organization_types.columns):
        raise ValueError("Organization types are missing required columns.")

    return (
        associations.merge(
            organization_types,
            on="Organisation ID",
            how="inner",
            validate="many_to_one",
        )
        .groupby(
            ["Organisation Type", "Dimension", "Technology Label"],
            as_index=False,
        )
        .agg(
            Associated_Records=("Record ID", "nunique"),
            Associations=("Technology ID", "size"),
        )
        .sort_values(
            ["Associated_Records", "Associations", "Technology Label"],
            ascending=[False, False, True],
        )
        .reset_index(drop=True)
    )


def build_sensitivity_distribution(
    associations: pd.DataFrame,
) -> pd.DataFrame:
    required = {
        "Dimension",
        "Technology Label",
        "Attribution Type",
    }

    if not required.issubset(associations.columns):
        raise ValueError("Associations are missing required columns.")

    distribution = (
        associations.groupby(
            ["Dimension", "Technology Label", "Attribution Type"],
            as_index=False,
        )
        .agg(Associations=("Record ID", "size"))
    )

    return distribution.sort_values(
        ["Dimension", "Associations", "Technology Label"],
        ascending=[True, False, True],
    ).reset_index(drop=True)


def validate_organization_technology_associations(
    associations: pd.DataFrame,
    record_organization_mappings: pd.DataFrame,
    record_technology_mappings: pd.DataFrame,
    news_records: pd.DataFrame,
) -> dict[str, int]:
    expected_count = (
        record_organization_mappings.groupby("Record ID")[
            "Organisation ID"
        ].nunique()
        * record_technology_mappings.groupby("Record ID")[
            "Technology ID"
        ].nunique()
    ).sum()

    if len(associations) != int(expected_count):
        raise ValueError(
            "Organization-technology relationship count does not match "
            "the dynamic Cartesian expansion."
        )

    if associations.duplicated(
        subset=[
            "Record ID",
            "Organisation ID",
            "Technology ID",
            "Attribution Type",
        ]
    ).any():
        raise ValueError(
            "Duplicate organization-technology associations found."
        )

    if associations["Record ID"].nunique() != news_records[
        "Record ID"
    ].nunique():
        raise ValueError(
            "Organization-technology associations do not cover every news "
            "record."
        )

    if associations["Evidence"].isna().any():
        raise ValueError("Organization-technology evidence is missing.")

    direct = associations[
        associations["Attribution Type"] == ATTRIBUTION_DIRECT
    ]

    if not direct.empty:
        raise ValueError(
            "Direct organization-specific attribution requires explicit "
            "organization-specific evidence before materialization."
        )

    return {
        "associations": len(associations),
        "unique_records": associations["Record ID"].nunique(),
        "unique_organizations": associations[
            "Organisation ID"
        ].nunique(),
        "unique_technologies": associations[
            "Technology ID"
        ].nunique(),
        "record_level": int(
            (associations["Attribution Type"] == ATTRIBUTION_RECORD_LEVEL).sum()
        ),
        "partnership_level": int(
            (
                associations["Attribution Type"]
                == ATTRIBUTION_PARTNERSHIP_LEVEL
            ).sum()
        ),
        "direct": int(len(direct)),
    }


def build_organization_technology_outputs(
    record_organization_mappings: pd.DataFrame,
    record_technology_mappings: pd.DataFrame,
    news_records: pd.DataFrame,
    organizations: pd.DataFrame,
    technology_taxonomy: pd.DataFrame,
    organization_types: pd.DataFrame | None = None,
) -> dict[str, pd.DataFrame | dict[str, int]]:
    associations = build_organization_technology_associations(
        record_organization_mappings,
        record_technology_mappings,
        news_records,
        organizations,
        technology_taxonomy,
    )
    validation = validate_organization_technology_associations(
        associations,
        record_organization_mappings,
        record_technology_mappings,
        news_records,
    )

    outputs: dict[str, pd.DataFrame | dict[str, int]] = {
        "associations": associations,
        "profiles": build_organization_technology_profiles(associations),
        "partnerships": build_partnership_technology_associations(
            associations
        ),
        "sensitivity": build_sensitivity_distribution(associations),
        "validation": validation,
    }

    for dimension in technology_taxonomy["Dimension"].dropna().unique():
        outputs[f"dimension_{dimension}"] = build_dimension_distribution(
            associations,
            dimension,
        )

    if organization_types is not None:
        outputs["organization_type"] = (
            build_organization_type_technology_relationships(
                associations,
                organization_types,
            )
        )

    return outputs
