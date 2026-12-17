def main() -> None:
    import pandas as pd
    from openpyxl import load_workbook

    from quantum_industry_intelligence.config import PROJECT_PATHS

    DATA_PATH = PROJECT_PATHS.raw_news_workbook

    news_df = pd.read_excel(
        DATA_PATH, sheet_name="News_Dataset"
    )

    verification_df = pd.read_excel(
        DATA_PATH, sheet_name="Verification_Log"
    )

    category_df = pd.read_excel(
        DATA_PATH, sheet_name="Category_Guide"
    )

    print("Datasets loaded successfully.")

    print("\nDataset dimensions:")

    print(f"News_Dataset: {news_df.shape}")
    print(f"Verification_Log: {verification_df.shape}")
    print(f"Category_Guide: {category_df.shape}")
    # Data completeness validation
    print("\nMissing value assessment:")

    print("\nNews_Dataset:")
    print(news_df.isna().sum())

    print("\nVerification_Log:")
    print(verification_df.isna().sum())

    print("\nCategory_Guide:")
    print(category_df.isna().sum())

    # Total missing values
    print("\nTotal missing values:")

    print(
        f"News_Dataset: "
        f"{news_df.isna().sum().sum()}"
    )

    print(
        f"Verification_Log: "
        f"{verification_df.isna().sum().sum()}"
    )

    print(
        f"Category_Guide: "
        f"{category_df.isna().sum().sum()}"
    )

    # Investigate missing values
    print("\nMissing value investigation:")

    # Identify records with missing publication dates
    print("\nRecords with missing Publication Date:")

    print(
        news_df.loc[
            news_df["Publication Date"].isna(),
            ["Record ID", "Company", "Headline", "Publication Date"]
        ].to_string(index=False)
    )

    # Inspect the Record ID pattern
    print("\nVerification Log - First 15 rows:")

    print(
        verification_df.head(15).to_string(index=False)
    )

    # Identify missing assessments
    print("\nVerification entries with missing Assessment:")

    print(
        verification_df.loc[
            verification_df["Assessment"].isna()
        ].to_string(index=False)
    )

    # Record ID consistency investigation
    print("\nRecord ID consistency investigation:")

    # Extract expected Record IDs from Claim IDs
    expected_record_ids = verification_df[
        "Claim ID"
    ].str.extract(
        r"^(QNT-\d{3})-C\d{2}$",
        expand=False
    )

    # Identify invalid Claim ID formats
    invalid_claim_ids = verification_df.loc[
        expected_record_ids.isna()
    ]

    print("\nInvalid Claim ID formats:")
    print(invalid_claim_ids.to_string(index=False))

    # Identify inconsistent populated Record IDs
    inconsistent_ids = verification_df.loc[
        verification_df["Record ID"].notna()
        & expected_record_ids.notna()
        & (
            verification_df["Record ID"]
            != expected_record_ids
        )
    ].copy()

    inconsistent_ids["Expected Record ID"] = (
        expected_record_ids.loc[inconsistent_ids.index]
    )

    print("\nInconsistent Record IDs:")

    print(
        inconsistent_ids[
            ["Record ID", "Claim ID", "Expected Record ID"]
        ].to_string(index=False)
    )

    # Check whether extracted Record IDs exist in News_Dataset
    unmatched_ids = verification_df.loc[
        expected_record_ids.notna()
        & ~expected_record_ids.isin(news_df["Record ID"])
    ]

    print("\nUnmatched extracted Record IDs:")
    print(unmatched_ids.to_string(index=False))

    # Summary
    print("\nRecord ID investigation summary:")

    print(f"Invalid Claim IDs: {len(invalid_claim_ids)}")
    print(f"Inconsistent Record IDs: {len(inconsistent_ids)}")
    print(f"Unmatched Record IDs: {len(unmatched_ids)}")
    # Empty string and whitespace validation
    print("\nEmpty string and whitespace assessment:")

    datasets = {
        "News_Dataset": news_df,
        "Verification_Log": verification_df,
        "Category_Guide": category_df
    }

    for dataset_name, df in datasets.items():

        print(f"\n{dataset_name}:")

        empty_count = 0
        whitespace_count = 0

        for column in df.columns:

            empty_total = 0
            whitespace_total = 0

            for value in df[column]:

                # Skip non-string values
                if not isinstance(value, str):
                    continue

                # Detect empty or whitespace-only strings
                if value.strip() == "":
                    empty_total += 1

                # Detect leading and trailing whitespace
                elif value != value.strip():
                    whitespace_total += 1

            empty_count += empty_total
            whitespace_count += whitespace_total

            if empty_total > 0 or whitespace_total > 0:
                print(
                    f"{column}: "
                    f"Empty strings = {empty_total}, "
                    f"Surrounding whitespace = {whitespace_total}"
                )

        print(f"Total empty strings: {empty_count}")

        print(
            f"Total surrounding whitespace issues: "
            f"{whitespace_count}"
        )


    # Whitespace issue investigation
    print("\nWhitespace issue investigation:")

    for dataset_name, df in datasets.items():

        print(f"\n{dataset_name}:")

        for column in df.columns:

            for index, value in df[column].items():

                if not isinstance(value, str):
                    continue

                if value.strip() and value != value.strip():

                    print(f"\nExcel row: {index + 2}")
                    print(f"Column: {column}")

                    if "Record ID" in df.columns:
                        print(f"Record ID: {df.at[index, 'Record ID']}")

                    if "Claim ID" in df.columns:
                        print(f"Claim ID: {df.at[index, 'Claim ID']}")

                    print(f"Original value: {repr(value)}")
                    print(f"Expected value: {repr(value.strip())}")


    # Exact duplicate row assessment
    print("\nExact duplicate row assessment:")

    for dataset_name, df in datasets.items():

        print(f"\n{dataset_name}:")

        duplicate_count = df.duplicated().sum()

        duplicate_rows = df[df.duplicated(keep=False)]

        print(f"Total rows: {len(df)}")
        print(f"Redundant duplicate rows: {duplicate_count}")
        print(f"Rows involved in duplication: {len(duplicate_rows)}")

        if not duplicate_rows.empty:

            print("\nDuplicate row details:")
            print(duplicate_rows.to_string(index=False))

        else:

            print("No exact duplicate rows detected.")


    # Unique identifier validation
    print("\nUnique identifier assessment:")

    identifier_columns = {
        "News_Dataset": "Record ID",
        "Verification_Log": "Claim ID",
        "Category_Guide": "Category ID"
    }

    for dataset_name, identifier in identifier_columns.items():

        df = datasets[dataset_name]

        print(f"\n{dataset_name}:")
        print(f"Identifier column: {identifier}")

        identifier_values = df[identifier]

        # Count missing identifiers
        missing_ids = identifier_values.isna().sum()

        # Exclude missing values from uniqueness checks
        populated_ids = identifier_values.dropna()

        # Count distinct identifiers
        unique_ids = populated_ids.nunique()

        # Count redundant identifier occurrences
        duplicate_ids = populated_ids.duplicated().sum()

        # Identify all rows with repeated identifiers
        duplicate_id_rows = df.loc[
            identifier_values.notna()
            & identifier_values.duplicated(keep=False)
        ]

        print(f"Total rows: {len(df)}")
        print(f"Unique identifiers: {unique_ids}")
        print(f"Missing identifiers: {missing_ids}")
        print(f"Redundant identifier occurrences: {duplicate_ids}")
        print(f"Rows with repeated identifiers: {len(duplicate_id_rows)}")

        if not duplicate_id_rows.empty:

            print("\nDuplicate identifier details:")
            print(duplicate_id_rows.to_string(index=False))

        if missing_ids == 0 and duplicate_ids == 0:

            print("Identifier validation: PASS")

        else:

            print("Identifier validation: FAIL")


    # Duplicate Claim ID investigation
    print("\nDuplicate Claim ID investigation:")

    target_record_id = "QNT-004"

    # Retrieve the associated news record
    print("\nAssociated news record:")

    related_news = news_df.loc[
        news_df["Record ID"] == target_record_id
    ]

    print(related_news.to_string(index=False))

    # Retrieve all claims associated with QNT-004
    print("\nAll associated verification claims:")

    related_claims = verification_df.loc[
        expected_record_ids == target_record_id
    ].copy()

    # Preserve original Excel row numbers
    related_claims.insert(
        0,
        "Excel Row",
        related_claims.index + 2
    )

    print(related_claims.to_string(index=False))

    # Identify duplicated Claim IDs
    duplicate_claims = verification_df.loc[
        verification_df["Claim ID"].duplicated(keep=False)
    ].copy()

    duplicate_claims.insert(
        0,
        "Excel Row",
        duplicate_claims.index + 2
    )

    print("\nDuplicate Claim ID details:")
    print(duplicate_claims.to_string(index=False))

    # Investigate surrounding verification entries
    print("\nSurrounding verification entries:")

    for index in duplicate_claims.index:

        start = max(0, index - 3)
        end = min(len(verification_df), index + 4)

        surrounding_rows = verification_df.iloc[
            start:end
        ].copy()

        surrounding_rows.insert(
            0,
            "Excel Row",
            surrounding_rows.index + 2
        )

        print(f"\nEntries surrounding Excel row {index + 2}:")
        print(surrounding_rows.to_string(index=False))

    # Display all Claim IDs associated with QNT-004
    print("\nExisting Claim IDs for QNT-004:")

    print(related_claims["Claim ID"].tolist())


    # Investigate questionable claim ownership
    print("\nClaim ownership investigation:")

    keywords = (
        r"cohort|participant|spring\s+2027|"
        r"training|fellowship|mentorship|"
        r"accelerator|programme|program"
    )

    # Search relevant news columns
    search_columns = [
        "Headline",
        "Development Status",
        "Verification Notes"
    ]

    # Combine relevant columns into searchable text
    searchable_text = (
        news_df[search_columns]
        .fillna("")
        .astype(str)
        .agg(" ".join, axis=1)
    )

    # Identify potentially related news records
    matching_news = news_df.loc[
        searchable_text.str.contains(
            keywords,
            case=False,
            na=False,
            regex=True
        )
    ]

    print("\nPotentially related news records:")
    print(f"Matching records: {len(matching_news)}")

    print(
        matching_news[
            [
                "Record ID",
                "Company",
                "Headline",
                "Development Status",
                "Verification Notes"
            ]
        ].to_string(index=False)
    )

    # Search verification claims for related keywords
    matching_claims = verification_df.loc[
        verification_df["What was Checked"]
        .str.contains(
            keywords,
            case=False,
            na=False,
            regex=True
        )
    ].copy()

    matching_claims.insert(
        0,
        "Excel Row",
        matching_claims.index + 2
    )

    print("\nPotentially related verification claims:")
    print(f"Matching claims: {len(matching_claims)}")

    print(matching_claims.to_string(index=False))


    # Proposed Claim ID correction investigation
    print("\nProposed Claim ID correction investigation:")

    target_record_id = "QNT-003"
    proposed_claim_id = "QNT-003-C05"

    # Retrieve existing claims for QNT-003
    existing_claims = verification_df.loc[
        expected_record_ids == target_record_id
    ].copy()

    existing_claims.insert(
        0,
        "Excel Row",
        existing_claims.index + 2
    )

    print("\nExisting claims for QNT-003:")
    print(existing_claims.to_string(index=False))

    # Check availability of proposed Claim ID
    claim_id_exists = (
        verification_df["Claim ID"] == proposed_claim_id
    ).any()

    print(f"\nProposed Claim ID: {proposed_claim_id}")

    if claim_id_exists:
        print("Claim ID availability: UNAVAILABLE")
    else:
        print("Claim ID availability: AVAILABLE")


    # Source hyperlink investigation
    print("\nSource hyperlink investigation:")

    workbook = load_workbook(DATA_PATH)

    worksheet = workbook["News_Dataset"]

    headers = {
        cell.value: cell.column
        for cell in worksheet[1]
    }

    for row in worksheet.iter_rows(min_row=2):

        record_cell = row[headers["Record ID"] - 1]

        if record_cell.value == "QNT-003":

            print(f"\nRecord ID: {record_cell.value}")
            print(f"Excel row: {record_cell.row}")

            for column_name in [
                "Primary Source URL",
                "Supporting Source URL"
            ]:

                source_cell = row[headers[column_name] - 1]

                print(f"\nColumn: {column_name}")
                print(f"Display value: {source_cell.value}")

                if source_cell.hyperlink:

                    print(
                        f"Hyperlink target: "
                        f"{source_cell.hyperlink.target}"
                    )

                else:

                    print("No embedded hyperlink detected.")

    workbook.close()




if __name__ == '__main__':
    main()
