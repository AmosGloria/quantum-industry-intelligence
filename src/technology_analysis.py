def main() -> None:
    # Quantum technology classification and analysis

    import pandas as pd

    from quantum_industry_intelligence.config import PROJECT_PATHS

    DATA_PATH = PROJECT_PATHS.cleaned_news_workbook

    # Validate workbook availability

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned workbook not found: {DATA_PATH}"
        )

    # Load required worksheets

    news_df = pd.read_excel(
        DATA_PATH,
        sheet_name="News_Dataset"
    )

    category_df = pd.read_excel(
        DATA_PATH,
        sheet_name="Category_Guide"
    )

    print("Required worksheets loaded successfully.")

    # Technology label inspection

    print("\nTECHNOLOGY LABEL INSPECTION")
    print("-" * 50)

    technology_labels = news_df[
        [
            "Record ID",
            "Company",
            "Primary Category",
            "Technology Type"
        ]
    ]

    print(
        technology_labels.to_string(index=False)
    )

    print(
        "\nTotal news records:",
        len(news_df)
    )

    print(
        "Unique technology labels:",
        news_df["Technology Type"].nunique()
    )

    print(
        "Missing technology labels:",
        news_df["Technology Type"].isna().sum()
    )

    print(
        "Technology label cardinality:",
        f"{news_df['Technology Type'].nunique() / len(news_df) * 100:.2f}%"
    )

    # Technology contextual inspection

    print("\nTECHNOLOGY CONTEXTUAL INSPECTION")
    print("-" * 50)

    for _, record in news_df.iterrows():

        print(f"\nRecord ID: {record['Record ID']}")

        print(f"Organisation: {record['Company']}")

        print(f"Category: {record['Primary Category']}")

        print(f"Technology: {record['Technology Type']}")

        print(f"Headline: {record['Headline']}")

        print(f"Development Status: {record['Development Status']}")

        print("-" * 50)

        # Technology taxonomy reference path

    TAXONOMY_PATH = PROJECT_PATHS.technology_taxonomy

    if not TAXONOMY_PATH.exists():
        raise FileNotFoundError(
            f"Technology taxonomy not found: {TAXONOMY_PATH}"
        )

    # Load technology taxonomy

    technology_taxonomy_df = pd.read_csv(
        TAXONOMY_PATH
    )

    print("\nTECHNOLOGY TAXONOMY OVERVIEW")
    print("-" * 50)

    print(
        technology_taxonomy_df[
            [
                "Technology ID",
                "Dimension",
                "Technology Label"
            ]
        ].to_string(index=False)
    )

    print(
        "\nTotal taxonomy labels:",
        len(technology_taxonomy_df)
    )

    print(
        "Total taxonomy dimensions:",
        technology_taxonomy_df["Dimension"].nunique()
    )

    # Taxonomy dimension distribution

    print("\nTAXONOMY DIMENSION DISTRIBUTION")
    print("-" * 50)

    taxonomy_dimension_distribution = (
        technology_taxonomy_df["Dimension"]
        .value_counts()
        .to_frame(name="Label Count")
    )

    print(
        taxonomy_dimension_distribution.to_string()
    )

    # Technology taxonomy validation

    print("\nTECHNOLOGY TAXONOMY VALIDATION")
    print("-" * 50)

    required_columns = [
        "Technology ID",
        "Dimension",
        "Technology Label",
        "Definition",
        "Inclusion Criteria",
        "Exclusion Criteria"
    ]

    dimension_prefixes = {
        "Technology Domain": "TD",
        "Physical Modality": "PM",
        "Technology Capability": "TC",
        "Application Area": "AA",
        "Computing Paradigm": "CP"
    }

    assert (
        list(technology_taxonomy_df.columns)
        == required_columns
    ), "Invalid taxonomy schema"

    assert (
        technology_taxonomy_df["Technology ID"].is_unique
    ), "Duplicate technology identifiers"

    assert (
        technology_taxonomy_df.notna().all().all()
    ), "Missing taxonomy values"

    assert (
        not technology_taxonomy_df.duplicated(
            subset=["Dimension", "Technology Label"]
        ).any()
    ), "Duplicate technology labels within dimensions"

    assert (
        set(technology_taxonomy_df["Dimension"])
        == set(dimension_prefixes)
    ), "Invalid taxonomy dimensions"

    assert (
        technology_taxonomy_df["Technology ID"]
        .str.fullmatch(r"(TD|PM|TC|AA|CP)-\d{3}")
        .all()
    ), "Invalid technology identifier format"

    actual_prefixes = (
        technology_taxonomy_df["Technology ID"]
        .str.split("-")
        .str[0]
    )

    expected_prefixes = (
        technology_taxonomy_df["Dimension"]
        .map(dimension_prefixes)
    )

    assert (
        actual_prefixes == expected_prefixes
    ).all(), "Technology identifier and dimension mismatch"

    assert (
        technology_taxonomy_df
        .apply(lambda column: column.str.strip().ne(""))
        .all()
        .all()
    ), "Empty taxonomy values"

    print("PASS: Required taxonomy schema validated")
    print("PASS: Technology identifiers are unique")
    print("PASS: No missing taxonomy values")
    print("PASS: No duplicate labels within dimensions")
    print("PASS: All taxonomy dimensions are valid")
    print("PASS: Technology identifier formats validated")
    print("PASS: Identifier and dimension consistency validated")
    print("PASS: No empty taxonomy values")

    # Technology mapping reference path

    MAPPING_PATH = PROJECT_PATHS.technology_mappings

    if not MAPPING_PATH.exists():
        raise FileNotFoundError(
            f"Technology mapping not found: {MAPPING_PATH}"
        )

    # Load technology mappings

    technology_mappings_df = pd.read_csv(
        MAPPING_PATH
    )

    print("\nTECHNOLOGY MAPPING OVERVIEW")
    print("-" * 50)

    print(
        technology_mappings_df.to_string(index=False)
    )

    print(
        "\nTotal technology assignments:",
        len(technology_mappings_df)
    )

    print(
        "Unique mapped news records:",
        technology_mappings_df["Record ID"].nunique()
    )

    print(
        "Unique assigned technology labels:",
        technology_mappings_df["Technology ID"].nunique()
    )

    print(
        "Average technology assignments per record:",
        round(
            len(technology_mappings_df) / len(news_df),
            2
        )
    )

    # Technology mapping validation

    print("\nTECHNOLOGY MAPPING VALIDATION")
    print("-" * 50)

    mapping_required_columns = [
        "Record ID",
        "Technology ID",
        "Evidence",
        "Assignment Basis"
    ]

    valid_assignment_bases = {
        "Explicit",
        "Contextual"
    }

    assert (
        list(technology_mappings_df.columns)
        == mapping_required_columns
    ), "Invalid technology mapping schema"

    assert (
        technology_mappings_df.notna().all().all()
    ), "Missing technology mapping values"

    assert (
        technology_mappings_df
        .apply(lambda column: column.str.strip().ne(""))
        .all()
        .all()
    ), "Empty technology mapping values"

    assert (
        set(technology_mappings_df["Record ID"])
        == set(news_df["Record ID"])
    ), "Incomplete news record coverage"

    assert (
        technology_mappings_df["Technology ID"]
        .isin(technology_taxonomy_df["Technology ID"])
        .all()
    ), "Unknown technology identifiers"

    assert (
        not technology_mappings_df.duplicated(
            subset=["Record ID", "Technology ID"]
        ).any()
    ), "Duplicate record-technology assignments"

    assert (
        technology_mappings_df["Assignment Basis"]
        .isin(valid_assignment_bases)
        .all()
    ), "Invalid assignment basis"

    assert (
        news_df["Record ID"].is_unique
    ), "Duplicate news record identifiers"

    print("PASS: Technology mapping schema validated")
    print("PASS: No missing mapping values")
    print("PASS: No empty mapping values")
    print("PASS: Complete news record coverage")
    print("PASS: Technology foreign keys validated")
    print("PASS: No duplicate record-technology assignments")
    print("PASS: Assignment basis values validated")
    print("PASS: Original news record uniqueness preserved")

    # Assignment basis distribution

    print("\nTECHNOLOGY ASSIGNMENT BASIS DISTRIBUTION")
    print("-" * 50)

    assignment_basis_distribution = (
        technology_mappings_df["Assignment Basis"]
        .value_counts()
        .to_frame(name="Assignment Count")
    )

    assignment_basis_distribution["Percentage (%)"] = (
        assignment_basis_distribution["Assignment Count"]
        / len(technology_mappings_df)
        * 100
    ).round(2)

    print(
        assignment_basis_distribution.to_string()
    )

    # Technology taxonomy integration

    print("\nTECHNOLOGY TAXONOMY INTEGRATION")
    print("-" * 50)

    technology_integrated_df = (
        technology_mappings_df.merge(
            technology_taxonomy_df,
            on="Technology ID",
            how="left",
            validate="many_to_one"
        )
    )

    print(
        technology_integrated_df[
            [
                "Record ID",
                "Technology ID",
                "Dimension",
                "Technology Label",
                "Assignment Basis"
            ]
        ].to_string(index=False)
    )

    print(
        "\nIntegrated technology assignments:",
        len(technology_integrated_df)
    )

    print(
        "Integrated dataset shape:",
        technology_integrated_df.shape
    )

    # Technology and news dataset integration

    print("\nTECHNOLOGY NEWS INTEGRATION")
    print("-" * 50)

    technology_news_df = (
        technology_integrated_df.merge(
            news_df,
            on="Record ID",
            how="left",
            validate="many_to_one"
        )
    )

    print(
        technology_news_df[
            [
                "Record ID",
                "Company",
                "Primary Category",
                "Dimension",
                "Technology Label",
                "Assignment Basis"
            ]
        ].to_string(index=False)
    )

    print(
        "\nIntegrated news-technology relationships:",
        len(technology_news_df)
    )

    print(
        "Integrated analytical dataset shape:",
        technology_news_df.shape
    )

    # Technology evidence traceability

    print("\nTECHNOLOGY EVIDENCE TRACEABILITY")
    print("-" * 50)

    evidence_columns = [
        "Technology Type",
        "Headline",
        "Development Status"
    ]

    technology_news_df["Evidence Located"] = (
        technology_news_df.apply(
            lambda record: any(
                str(record["Evidence"]).strip().casefold()
                in str(record[column]).casefold()
                for column in evidence_columns
            ),
            axis=1
        )
    )

    evidence_traceability = (
        technology_news_df["Evidence Located"]
        .value_counts()
        .to_frame(name="Assignment Count")
    )

    print(
        evidence_traceability.to_string()
    )

    unmatched_evidence = technology_news_df[
        ~technology_news_df["Evidence Located"]
    ]

    print(
        "\nUnmatched evidence assignments:",
        len(unmatched_evidence)
    )

    if not unmatched_evidence.empty:

        print(
            unmatched_evidence[
                [
                    "Record ID",
                    "Technology ID",
                    "Technology Label",
                    "Evidence"
                ]
            ].to_string(index=False)
        )

        # Technology integration validation

    print("\nTECHNOLOGY INTEGRATION VALIDATION")
    print("-" * 50)

    assert (
        len(technology_integrated_df)
        == len(technology_mappings_df)
    ), "Taxonomy integration count mismatch"

    assert (
        len(technology_news_df)
        == len(technology_mappings_df)
    ), "News integration count mismatch"

    assert (
        technology_news_df["Technology Label"]
        .notna()
        .all()
    ), "Missing integrated technology labels"

    assert (
        technology_news_df["Dimension"]
        .notna()
        .all()
    ), "Missing integrated technology dimensions"

    assert (
        technology_news_df["Primary Category"]
        .notna()
        .all()
    ), "Missing integrated industry categories"

    assert (
        technology_news_df["Company"]
        .notna()
        .all()
    ), "Missing integrated organisation labels"

    assert (
        technology_news_df["Record ID"].nunique()
        == len(news_df)
    ), "Integrated news record coverage mismatch"

    assert (
        not technology_news_df.duplicated(
            subset=["Record ID", "Technology ID"]
        ).any()
    ), "Duplicate integrated technology relationships"

    assert (
        news_df["Record ID"].is_unique
    ), "Original news record uniqueness compromised"

    print("PASS: Taxonomy integration reconciled")
    print("PASS: News integration reconciled")
    print("PASS: No missing technology labels")
    print("PASS: No missing technology dimensions")
    print("PASS: No missing industry categories")
    print("PASS: No missing organisation labels")
    print("PASS: Complete integrated record coverage")
    print("PASS: No duplicate integrated relationships")
    print("PASS: Original news record uniqueness preserved")

    # Technology dimension coverage

    print("\nTECHNOLOGY DIMENSION COVERAGE")
    print("-" * 50)

    dimension_coverage = (
        technology_news_df.groupby("Dimension")
        .agg(
            Assignments=("Technology ID", "count"),
            Associated_Records=("Record ID", "nunique"),
            Assigned_Labels=("Technology ID", "nunique")
        )
    )

    dimension_coverage["Record Coverage (%)"] = (
        dimension_coverage["Associated_Records"]
        / len(news_df)
        * 100
    ).round(2)

    dimension_coverage["Assignment Share (%)"] = (
        dimension_coverage["Assignments"]
        / len(technology_news_df)
        * 100
    ).round(2)

    dimension_coverage = dimension_coverage.sort_values(
        by="Assignments",
        ascending=False
    )

    print(dimension_coverage.to_string())

    # Individual technology label distribution

    print("\nTECHNOLOGY LABEL DISTRIBUTION")
    print("-" * 50)

    technology_distribution = (
        technology_news_df.groupby(
            [
                "Technology ID",
                "Dimension",
                "Technology Label"
            ]
        )["Record ID"]
        .nunique()
        .reset_index(name="Associated Records")
    )

    technology_distribution["Record Coverage (%)"] = (
        technology_distribution["Associated Records"]
        / len(news_df)
        * 100
    ).round(2)

    technology_distribution = (
        technology_distribution.sort_values(
            by=["Dimension", "Associated Records", "Technology Label"],
            ascending=[True, False, True]
        )
    )

    print(
        technology_distribution.to_string(index=False)
    )

    # Independent technology dimension distributions

    technology_dimension_distributions = {}

    for dimension in technology_taxonomy_df["Dimension"].unique():

        print(f"\n{dimension.upper()} DISTRIBUTION")
        print("-" * 50)

        dimension_distribution = (
            technology_distribution[
                technology_distribution["Dimension"] == dimension
            ][
                [
                    "Technology ID",
                    "Technology Label",
                    "Associated Records",
                    "Record Coverage (%)"
                ]
            ].copy()
        )

        technology_dimension_distributions[dimension] = (
            dimension_distribution
        )

        print(
            dimension_distribution.to_string(index=False)
        )

        # Physical modality coverage analysis

    print("\nPHYSICAL MODALITY COVERAGE")
    print("-" * 50)

    modality_records = technology_news_df[
        technology_news_df["Dimension"] == "Physical Modality"
    ]

    identified_modality_ids = set(
        modality_records["Record ID"]
    )

    unidentified_modality_records = news_df[
        ~news_df["Record ID"].isin(identified_modality_ids)
    ]

    identified_count = len(identified_modality_ids)

    unidentified_count = len(
        unidentified_modality_records
    )

    print(
        "Records with identified modality:",
        identified_count
    )

    print(
        "Records without identified modality:",
        unidentified_count
    )

    print(
        "Identified modality coverage:",
        f"{identified_count / len(news_df) * 100:.2f}%"
    )

    print(
        "Unspecified modality coverage:",
        f"{unidentified_count / len(news_df) * 100:.2f}%"
    )

    print("\nRECORDS WITHOUT IDENTIFIED MODALITY")
    print("-" * 50)

    print(
        unidentified_modality_records[
            [
                "Record ID",
                "Company",
                "Technology Type"
            ]
        ].to_string(index=False)
    )

    # Technology classification sensitivity analysis

    print("\nTECHNOLOGY CLASSIFICATION SENSITIVITY")
    print("-" * 50)

    classification_sensitivity = pd.crosstab(
        index=[
            technology_news_df["Dimension"],
            technology_news_df["Technology Label"]
        ],
        columns=technology_news_df["Assignment Basis"]
    )

    classification_sensitivity = (
        classification_sensitivity.reindex(
            columns=["Explicit", "Contextual"],
            fill_value=0
        )
    )

    classification_sensitivity["Total"] = (
        classification_sensitivity["Explicit"]
        + classification_sensitivity["Contextual"]
    )

    classification_sensitivity["Contextual Share (%)"] = (
        classification_sensitivity["Contextual"]
        / classification_sensitivity["Total"]
        * 100
    ).round(2)

    print(
        classification_sensitivity.to_string()
    )

    # Technology distribution validation

    print("\nTECHNOLOGY DISTRIBUTION VALIDATION")
    print("-" * 50)

    assert (
        dimension_coverage["Assignments"].sum()
        == len(technology_news_df)
    ), "Dimension assignment count mismatch"

    assert (
        technology_distribution["Associated Records"].sum()
        == len(technology_news_df)
    ), "Technology distribution count mismatch"

    assert (
        technology_distribution["Associated Records"]
        .le(len(news_df))
        .all()
    ), "Technology record coverage exceeds dataset size"

    assert (
        identified_count + unidentified_count
        == len(news_df)
    ), "Physical modality coverage mismatch"

    assert (
        classification_sensitivity["Total"].sum()
        == len(technology_news_df)
    ), "Classification sensitivity count mismatch"

    assert (
        classification_sensitivity["Explicit"].sum()
        == (
            technology_news_df["Assignment Basis"]
            == "Explicit"
        ).sum()
    ), "Explicit assignment count mismatch"

    assert (
        classification_sensitivity["Contextual"].sum()
        == (
            technology_news_df["Assignment Basis"]
            == "Contextual"
        ).sum()
    ), "Contextual assignment count mismatch"

    print("PASS: Dimension assignment counts reconciled")
    print("PASS: Technology distribution counts reconciled")
    print("PASS: Technology record coverage validated")
    print("PASS: Physical modality coverage reconciled")
    print("PASS: Classification sensitivity counts reconciled")
    print("PASS: Explicit assignment counts reconciled")
    print("PASS: Contextual assignment counts reconciled")

    # Technology and industry category analysis

    print("\nTECHNOLOGY CATEGORY DISTRIBUTION")
    print("-" * 50)

    defined_categories = (
        category_df["Primary Category"].tolist()
    )

    technology_category_distribution = pd.crosstab(
        index=[
            technology_news_df["Dimension"],
            technology_news_df["Technology Label"]
        ],
        columns=technology_news_df["Primary Category"]
    )

    technology_category_distribution = (
        technology_category_distribution.reindex(
            columns=defined_categories,
            fill_value=0
        )
    )

    technology_category_distribution["Total"] = (
        technology_category_distribution.sum(axis=1)
    )

    print(
        technology_category_distribution.to_string()
    )

    # Technology domain and industry category

    print("\nTECHNOLOGY DOMAIN BY INDUSTRY CATEGORY")
    print("-" * 50)

    domain_category_distribution = (
        technology_category_distribution.loc[
            "Technology Domain"
        ]
    )

    print(
        domain_category_distribution.to_string()
    )

    # Geographical standardisation

    country_mapping = {
        "France (multinational research)": "France"
    }

    technology_news_df["Standardised Country"] = (
        technology_news_df["Country"].replace(
            country_mapping
        )
    )

    # Technology geographical distribution

    print("\nTECHNOLOGY GEOGRAPHICAL DISTRIBUTION")
    print("-" * 50)

    technology_country_distribution = pd.crosstab(
        index=[
            technology_news_df["Dimension"],
            technology_news_df["Technology Label"]
        ],
        columns=technology_news_df["Standardised Country"]
    )

    technology_country_distribution["Total"] = (
        technology_country_distribution.sum(axis=1)
    )

    print(
        technology_country_distribution.to_string()
    )

    # Physical modality geographical distribution

    print("\nPHYSICAL MODALITY BY COUNTRY")
    print("-" * 50)

    modality_country_distribution = (
        technology_country_distribution.loc[
            "Physical Modality"
        ]
    )

    print(
        modality_country_distribution.to_string()
    )

    # Physical modality and capability integration

    modality_df = (
        technology_news_df.loc[
            technology_news_df["Dimension"]
            == "Physical Modality",
            ["Record ID", "Technology Label"]
        ]
        .rename(
            columns={
                "Technology Label": "Physical Modality"
            }
        )
    )

    capability_df = (
        technology_news_df.loc[
            technology_news_df["Dimension"]
            == "Technology Capability",
            ["Record ID", "Technology Label"]
        ]
        .rename(
            columns={
                "Technology Label": "Technology Capability"
            }
        )
    )

    modality_capability_df = modality_df.merge(
        capability_df,
        on="Record ID",
        how="inner",
        validate="many_to_many"
    )

    print("\nMODALITY-CAPABILITY RELATIONSHIPS")
    print("-" * 50)

    print(
        modality_capability_df.to_string(index=False)
    )

    print(
        "\nTotal modality-capability relationships:",
        len(modality_capability_df)
    )

    # Physical modality and capability distribution

    print("\nPHYSICAL MODALITY BY TECHNOLOGY CAPABILITY")
    print("-" * 50)

    modality_capability_distribution = pd.crosstab(
        modality_capability_df["Physical Modality"],
        modality_capability_df["Technology Capability"]
    )

    modality_capability_distribution["Total"] = (
        modality_capability_distribution.sum(axis=1)
    )

    print(
        modality_capability_distribution.to_string()
    )

    # Cross-dimensional analysis validation

    print("\nCROSS-DIMENSIONAL VALIDATION")
    print("-" * 50)

    assert (
        technology_category_distribution["Total"].sum()
        == len(technology_news_df)
    ), "Technology-category distribution mismatch"

    assert (
        technology_country_distribution["Total"].sum()
        == len(technology_news_df)
    ), "Technology-country distribution mismatch"

    assert (
        technology_news_df["Standardised Country"]
        .notna()
        .all()
    ), "Missing standardised country values"

    assert (
        modality_capability_distribution["Total"].sum()
        == len(modality_capability_df)
    ), "Modality-capability distribution mismatch"

    assert (
        not modality_capability_df.duplicated(
            subset=[
                "Record ID",
                "Physical Modality",
                "Technology Capability"
            ]
        ).any()
    ), "Duplicate modality-capability relationships"

    assert (
        news_df["Record ID"].is_unique
    ), "Original news record uniqueness compromised"

    print("PASS: Technology-category counts reconciled")
    print("PASS: Technology-country counts reconciled")
    print("PASS: Geographical coverage validated")
    print("PASS: Modality-capability counts reconciled")
    print("PASS: No duplicate modality-capability relationships")
    print("PASS: Original news record uniqueness preserved")

if __name__ == '__main__':
    main()
