def main() -> None:
    import pandas as pd
    from openpyxl import load_workbook

    from quantum_industry_intelligence.config import PROJECT_PATHS

    CLEANED_FILE = PROJECT_PATHS.cleaned_news_workbook

    if not CLEANED_FILE.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {CLEANED_FILE}")

    print("Cleaned dataset located successfully.")

    # Validate workbook structure

    expected_sheets = {
        "News_Dataset": (25, 13),
        "Verification_Log": (125, 4),
        "Category_Guide": (6, 6),
        "Data_Quality_Audit": (11, 9)
    }

    workbook = pd.ExcelFile(CLEANED_FILE)

    print("\nWORKBOOK STRUCTURE VALIDATION")
    print("-" * 50)

    for sheet_name, expected_shape in expected_sheets.items():

        if sheet_name not in workbook.sheet_names:
            raise ValueError(f"Missing worksheet: {sheet_name}")

        df = pd.read_excel(workbook, sheet_name=sheet_name)

        if df.shape != expected_shape:
            raise ValueError(
                f"{sheet_name}: Expected {expected_shape}, found {df.shape}"
            )

        print(f"PASS: {sheet_name} - {df.shape[0]} rows, {df.shape[1]} columns")

    print("\nWorkbook structure validation: PASS")

    # Validate missing values

    print("\nMISSING VALUES VALIDATION")
    print("-" * 50)

    core_sheets = [
        "News_Dataset",
        "Verification_Log",
        "Category_Guide"
    ]

    for sheet_name in core_sheets:

        df = pd.read_excel(workbook, sheet_name=sheet_name)

        df = df.replace(r"^\s*$", pd.NA, regex=True)

        missing_values = df.isna().sum()
        total_missing = missing_values.sum()

        if total_missing > 0:
            print(missing_values[missing_values > 0])
            raise ValueError(f"{sheet_name}: {total_missing} missing values found")

        print(f"PASS: {sheet_name} - 0 missing values")

    print("\nMissing values validation: PASS")

    # Validate identifier and referential integrity

    print("\nIDENTIFIER AND REFERENTIAL INTEGRITY VALIDATION")
    print("-" * 50)

    news_df = pd.read_excel(workbook, sheet_name="News_Dataset")
    verification_df = pd.read_excel(workbook, sheet_name="Verification_Log")

    # Check Record ID uniqueness

    if news_df["Record ID"].duplicated().any():
        raise ValueError("Duplicate Record IDs found")

    print("PASS: All 25 news Record IDs are unique")

    # Check Claim ID uniqueness

    if verification_df["Claim ID"].duplicated().any():
        raise ValueError("Duplicate Claim IDs found")

    print("PASS: All 125 Claim IDs are unique")

    # Check identifier formats

    record_pattern = r"[A-Z]{3}-\d{3}"
    claim_pattern = r"[A-Z]{3}-\d{3}-C\d{2}"

    if not news_df["Record ID"].str.fullmatch(record_pattern).all():
        raise ValueError("Invalid Record ID format found")

    if not verification_df["Claim ID"].str.fullmatch(claim_pattern).all():
        raise ValueError("Invalid Claim ID format found")

    print("PASS: All identifier formats are valid")

    # Check for unmatched Record IDs

    unmatched_ids = set(verification_df["Record ID"]) - set(news_df["Record ID"])

    if unmatched_ids:
        raise ValueError(f"Unmatched Record IDs: {unmatched_ids}")

    print("PASS: All verification records reference existing news records")

    # Check Claim ID and Record ID consistency

    extracted_ids = verification_df["Claim ID"].str.rsplit("-C", n=1).str[0]

    if not extracted_ids.eq(verification_df["Record ID"]).all():
        raise ValueError("Inconsistent Claim ID and Record ID found")

    print("PASS: All Claim IDs match their associated Record IDs")

    # Check verification claim count per news record

    claim_counts = verification_df.groupby("Record ID")["Claim ID"].count()

    claim_counts = claim_counts.reindex(news_df["Record ID"], fill_value=0)

    if not claim_counts.eq(5).all():
        print(claim_counts[claim_counts != 5])
        raise ValueError("Incorrect verification claim counts found")

    print("PASS: Every news record has exactly 5 verification claims")

    print("\nIdentifier and referential integrity validation: PASS")

    # Validate category and assessment values

    print("\nCATEGORY AND ASSESSMENT VALIDATION")
    print("-" * 50)

    category_df = pd.read_excel(workbook, sheet_name="Category_Guide")

    # Check category uniqueness

    if category_df["Category ID"].duplicated().any():
        raise ValueError("Duplicate Category IDs found")

    if category_df["Primary Category"].duplicated().any():
        raise ValueError("Duplicate category names found")

    print("PASS: All 6 category IDs and names are unique")

    # Validate news categories

    valid_categories = set(category_df["Primary Category"])
    used_categories = set(news_df["Primary Category"])

    invalid_categories = used_categories - valid_categories

    if invalid_categories:
        raise ValueError(f"Invalid categories: {invalid_categories}")

    print("PASS: All news categories match the Category Guide")

    # Validate claim assessments

    valid_assessments = {
        "Confirmed",
        "Confirmed as announced",
        "Confirmed as reported",
        "Not established"
    }

    invalid_assessments = (
        set(verification_df["Assessment"]) - valid_assessments
    )

    if invalid_assessments:
        raise ValueError(f"Invalid assessments: {invalid_assessments}")

    print("PASS: All 125 claim assessments use approved labels")

    # Validate news verification status

    invalid_status = news_df[
        news_df["Verification Status"] != "Primary source confirmed"
    ]

    if not invalid_status.empty:
        raise ValueError("Invalid or unexpected verification status found")

    print("PASS: All 25 news records use the expected verification status")

    # Display category distribution

    print("\nNews Category Distribution:")
    print(news_df["Primary Category"].value_counts().to_string())

    # Display assessment distribution

    print("\nClaim Assessment Distribution:")
    print(verification_df["Assessment"].value_counts().to_string())

    print("\nCategory and assessment validation: PASS")

    # Validate date consistency

    print("\nDATE CONSISTENCY VALIDATION")
    print("-" * 50)

    date_columns = ["Announcement Date", "Publication Date"]

    validation_date = pd.Timestamp("2026-12-13")

    for column in date_columns:

        # Check that dates were imported as datetime values

        if not pd.api.types.is_datetime64_any_dtype(news_df[column]):
            raise ValueError(f"{column} is not a datetime column")

        # Check for invalid dates

        if news_df[column].isna().any():
            raise ValueError(f"Invalid or missing dates in {column}")

        print(f"PASS: {column} contains valid dates")

        # Check for future dates

        future_dates = news_df[
            news_df[column].dt.normalize() > validation_date
        ]

        if not future_dates.empty:
            print(future_dates[["Record ID", column]])
            raise ValueError(f"Future dates detected in {column}")

        print(f"PASS: No future dates in {column}")

    # Check chronological consistency

    inconsistent_dates = news_df[
        news_df["Publication Date"].dt.normalize()
        < news_df["Announcement Date"].dt.normalize()
    ]

    if not inconsistent_dates.empty:

        print("\nREVIEW REQUIRED: Publication before announcement")

        print(inconsistent_dates[
            ["Record ID", "Company", "Announcement Date", "Publication Date"]
        ].to_string(index=False))

    else:
        print("PASS: No publication dates precede announcement dates")

    # Display date coverage

    print("\nDataset Date Coverage:")

    for column in date_columns:

        earliest_date = news_df[column].min().date()
        latest_date = news_df[column].max().date()

        print(f"{column}: {earliest_date} to {latest_date}")

    if inconsistent_dates.empty:
        print("\nDate consistency validation: PASS")
    else:
        print("\nDate consistency validation: REVIEW REQUIRED")

if __name__ == '__main__':
    main()
