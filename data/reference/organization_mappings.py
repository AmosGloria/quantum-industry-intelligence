def main() -> None:
    # Organisation entity mapping

    import pandas as pd
    from itertools import combinations

    from quantum_industry_intelligence.config import PROJECT_PATHS
    from quantum_industry_intelligence.data_access import load_csv

    DATA_PATH = PROJECT_PATHS.cleaned_news_workbook

    # Validate workbook availability

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned workbook not found: {DATA_PATH}"
        )

    # Load cleaned workbook worksheets

    news_df = pd.read_excel(
        DATA_PATH,
        sheet_name="News_Dataset"
    )

    verification_df = pd.read_excel(
        DATA_PATH,
        sheet_name="Verification_Log"
    )

    category_df = pd.read_excel(
        DATA_PATH,
        sheet_name="Category_Guide"
    )

    # Preserve explicit audit responses such as "None"

    audit_df = pd.read_excel(
        DATA_PATH,
        sheet_name="Data_Quality_Audit",
        keep_default_na=False,
        na_values=[""]
    )

    print("All required worksheets loaded successfully.")
    organisation_entities_df = load_csv(PROJECT_PATHS.organizations)
    organisation_links_df = load_csv(
        PROJECT_PATHS.record_organization_mappings
    )

    organisation_lookup = organisation_entities_df.set_index(
        "Organisation ID"
    )["Organisation Name"]

    organisation_mapping = (
        organisation_links_df
        .assign(
            Organisation=organisation_links_df["Organisation ID"].map(
                organisation_lookup
            )
        )
        .groupby("Record ID")["Organisation"]
        .apply(list)
        .to_dict()
    )

    # Validate organisation mapping coverage

    assert (
        set(organisation_mapping) == set(news_df["Record ID"])
    ), "Organisation mapping coverage mismatch"

    # Create record-to-organisation table

    record_organisations_df = (
        organisation_links_df
        .merge(
            organisation_entities_df,
            on="Organisation ID",
            how="left",
            validate="many_to_one",
        )
        .rename(
            columns={"Organisation Name": "Organisation"}
        )
        [
            ["Record ID", "Organisation"]
        ]
    )

    print("\nRECORD-ORGANISATION MAPPING")
    print("-" * 50)

    print(
        record_organisations_df.to_string(index=False)
    )

    # Organisation participation analysis

    print("\nORGANISATION PARTICIPATION ANALYSIS")
    print("-" * 50)

    organisation_counts = (
        record_organisations_df
        .groupby("Organisation")["Record ID"]
        .nunique()
        .sort_values(ascending=False)
    )

    organisation_distribution = (
        organisation_counts.to_frame(
            name="Associated Records"
        )
    )

    organisation_distribution["Record Coverage (%)"] = (
        organisation_distribution["Associated Records"]
        / len(news_df)
        * 100
    ).round(2)

    print(
        organisation_distribution.to_string()
    )

    print(
        "\nUnique organisations:",
        record_organisations_df["Organisation"].nunique()
    )

    print(
        "Total record-organisation relationships:",
        len(record_organisations_df)
    )

    # Organisation participation per news record

    print("\nORGANISATIONS PER NEWS RECORD")
    print("-" * 50)

    organisations_per_record = (
        record_organisations_df
        .groupby("Record ID")["Organisation"]
        .nunique()
    )

    news_df["Organisation Count"] = (
        news_df["Record ID"]
        .map(organisations_per_record)
    )

    single_organisation_records = (
        news_df["Organisation Count"] == 1
    ).sum()

    multi_organisation_records = (
        news_df["Organisation Count"] > 1
    ).sum()

    print(
        "Single-organisation records:",
        single_organisation_records
    )

    print(
        "Multi-organisation records:",
        multi_organisation_records
    )

    print(
        "Multi-organisation record share:",
        f"{multi_organisation_records / len(news_df) * 100:.2f}%"
    )

    print(
        "Average organisations per record:",
        round(news_df["Organisation Count"].mean(), 2)
    )

    print(
        "Maximum organisations per record:",
        news_df["Organisation Count"].max()
    )

    # Organisation transformation validation

    print("\nORGANISATION TRANSFORMATION VALIDATION")
    print("-" * 50)

    assert (
        record_organisations_df["Record ID"].nunique()
        == len(news_df)
    ), "Incomplete news record coverage"

    assert (
        record_organisations_df.notna().all().all()
    ), "Missing organisation mapping values"

    assert (
        not record_organisations_df.duplicated(
            subset=["Record ID", "Organisation"]
        ).any()
    ), "Duplicate record-organisation relationships"

    assert (
        news_df["Organisation Count"].ge(1).all()
    ), "News records without organisations"

    assert (
        news_df["Organisation Count"].sum()
        == len(record_organisations_df)
    ), "Organisation relationship count mismatch"

    assert (
        news_df["Record ID"].is_unique
    ), "News record uniqueness compromised"

    print("PASS: Complete news record coverage")
    print("PASS: No missing organisation mapping values")
    print("PASS: No duplicate organisation relationships")
    print("PASS: Every record has an associated organisation")
    print("PASS: Organisation relationship counts reconciled")
    print("PASS: Original news record uniqueness preserved")

    # Organisation and news data integration

    organisation_news_df = record_organisations_df.merge(
        news_df[
            [
                "Record ID",
                "Primary Category",
                "Country",
                "Headline"
            ]
        ],
        on="Record ID",
        how="left",
        validate="many_to_one"
    )

    print("\nORGANISATION NEWS INTEGRATION")
    print("-" * 50)

    print(
        organisation_news_df[
            [
                "Record ID",
                "Organisation",
                "Primary Category"
            ]
        ].to_string(index=False)
    )

    print(
        "\nIntegrated relationships:",
        len(organisation_news_df)
    )

    # Organisation-category distribution

    print("\nORGANISATION CATEGORY DISTRIBUTION")
    print("-" * 50)

    organisation_category_distribution = pd.crosstab(
        organisation_news_df["Organisation"],
        organisation_news_df["Primary Category"]
    )

    defined_categories = category_df["Primary Category"].tolist()

    organisation_category_distribution = (
        organisation_category_distribution.reindex(
            columns=defined_categories,
            fill_value=0
        )
    )

    organisation_category_distribution["Total"] = (
        organisation_category_distribution.sum(axis=1)
    )

    organisation_category_distribution = (
        organisation_category_distribution.sort_values(
            by="Total",
            ascending=False
        )
    )

    print(
        organisation_category_distribution.to_string()
    )

    # Multi-organisation participation by category

    print("\nMULTI-ORGANISATION CATEGORY ANALYSIS")
    print("-" * 50)

    news_df["Participation Type"] = (
        news_df["Organisation Count"].apply(
            lambda count: (
                "Multiple Organisations"
                if count > 1
                else "Single Organisation"
            )
        )
    )

    participation_distribution = pd.crosstab(
        news_df["Primary Category"],
        news_df["Participation Type"]
    )

    participation_distribution = (
        participation_distribution.reindex(
            index=defined_categories,
            columns=[
                "Single Organisation",
                "Multiple Organisations"
            ],
            fill_value=0
        )
    )

    participation_distribution["Total"] = (
        participation_distribution.sum(axis=1)
    )

    print(
        participation_distribution.to_string()
    )

    # Organisation co-occurrence analysis

    cooccurrence_rows = []

    for record_id, organisations in organisation_mapping.items():

        unique_organisations = sorted(set(organisations))

        for organisation_a, organisation_b in combinations(
            unique_organisations, 2
        ):

            cooccurrence_rows.append({
                "Record ID": record_id,
                "Organisation A": organisation_a,
                "Organisation B": organisation_b
            })

    cooccurrence_df = pd.DataFrame(
        cooccurrence_rows,
        columns=[
            "Record ID",
            "Organisation A",
            "Organisation B"
        ]
    )

    print("\nORGANISATION CO-OCCURRENCE")
    print("-" * 50)

    print(cooccurrence_df.to_string(index=False))

    print(
        "\nTotal co-occurrence relationships:",
        len(cooccurrence_df)
    )

    # Organisation relationship frequency

    print("\nORGANISATION RELATIONSHIP FREQUENCY")
    print("-" * 50)

    relationship_frequency = (
        cooccurrence_df.groupby(
            ["Organisation A", "Organisation B"]
        )["Record ID"]
        .nunique()
        .reset_index(name="Frequency")
        .sort_values(
            by=["Frequency", "Organisation A", "Organisation B"],
            ascending=[False, True, True]
        )
    )

    print(
        relationship_frequency.to_string(index=False)
    )

    print(
        "\nUnique organisation pairs:",
        len(relationship_frequency)
    )

    # Partnership-specific co-occurrence

    print("\nPARTNERSHIP NETWORK ANALYSIS")
    print("-" * 50)

    partnership_ids = news_df.loc[
        news_df["Primary Category"] == "Partnerships",
        "Record ID"
    ]

    partnership_network_df = cooccurrence_df[
        cooccurrence_df["Record ID"].isin(partnership_ids)
    ].copy()

    print(
        partnership_network_df.to_string(index=False)
    )

    print(
        "\nPartnership records represented:",
        partnership_network_df["Record ID"].nunique()
    )

    print(
        "Partnership co-occurrence relationships:",
        len(partnership_network_df)
    )

    # Network transformation validation

    print("\nNETWORK TRANSFORMATION VALIDATION")
    print("-" * 50)

    assert (
        len(organisation_news_df)
        == len(record_organisations_df)
    ), "Organisation integration mismatch"

    assert (
        organisation_news_df["Primary Category"].notna().all()
    ), "Missing category after organisation integration"

    assert (
        organisation_category_distribution["Total"].sum()
        == len(record_organisations_df)
    ), "Organisation-category distribution mismatch"

    assert (
        participation_distribution["Total"].sum()
        == len(news_df)
    ), "Participation distribution mismatch"

    assert (
        cooccurrence_df["Organisation A"]
        != cooccurrence_df["Organisation B"]
    ).all(), "Self-referencing organisation pair"

    assert (
        not cooccurrence_df.duplicated(
            subset=[
                "Record ID",
                "Organisation A",
                "Organisation B"
            ]
        ).any()
    ), "Duplicate organisation pairs"

    expected_pairs = (
        news_df["Organisation Count"]
        * (news_df["Organisation Count"] - 1)
        // 2
    ).sum()

    assert (
        len(cooccurrence_df) == expected_pairs
    ), "Co-occurrence relationship count mismatch"

    assert (
        relationship_frequency["Frequency"].sum()
        == len(cooccurrence_df)
    ), "Relationship frequency mismatch"

    print("PASS: Organisation integration reconciled")
    print("PASS: No missing integrated categories")
    print("PASS: Organisation-category distribution reconciled")
    print("PASS: Participation distribution reconciled")
    print("PASS: No self-referencing organisation pairs")
    print("PASS: No duplicate organisation pairs")
    print("PASS: Co-occurrence counts reconciled")
    print("PASS: Relationship frequencies reconciled")

if __name__ == '__main__':
    main()
