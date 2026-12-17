def main() -> None:
    import pandas as pd
    from openpyxl import load_workbook
    from datetime import date

    from quantum_industry_intelligence.config import PROJECT_PATHS

    RAW_FILE = PROJECT_PATHS.raw_news_workbook
    CLEANED_FILE = PROJECT_PATHS.cleaned_news_workbook
    workbook = load_workbook(RAW_FILE)

    news_sheet = workbook["News_Dataset"]
    verification_sheet = workbook["Verification_Log"]
    category_sheet = workbook["Category_Guide"]
    audit_sheet = workbook["Data_Quality_Audit"]

    print("Available worksheets:", workbook.sheetnames)

    for sheet in workbook.worksheets:
         print(f"{sheet.title}: {sheet.max_row} rows, {sheet.max_column} columns")

    for cell in sheet[1]:
        if cell.value is not None:
            print(f"{cell.column_letter}:{cell.value}")

    next_audit_row = 2

    for row in audit_sheet.iter_rows(min_row=2, max_col=9):
        if any(cell.value is not None for cell in row):
            next_audit_row = row[0].row + 1

    print("Next available audit row:", next_audit_row)

    def log_audit(
        quality_dimension,
        audit_check,
        expected_result,
        actual_result,
        audit_status,
        issues_identified,
        corrective_action
    ):
        global next_audit_row

        audit_id = f"AUD-{next_audit_row - 1:03d}"

        audit_values = [
            audit_id,
            quality_dimension,
            audit_check,
            expected_result,
            actual_result,
            audit_status,
            issues_identified,
            corrective_action,
            date.today()
        ]

        for column, value in enumerate(audit_values, start=1):
            audit_sheet.cell(
                row=next_audit_row,
                column=column,
                value=value
            )

        next_audit_row += 1

    log_audit(
        quality_dimension="Structural Validity",
        audit_check="Required worksheets availability",
        expected_result="All four required worksheets present",
        actual_result="All four required worksheets present",
        audit_status="PASS",
        issues_identified="None",
        corrective_action="None required"
    )

    print("\n=== First Audit Entry ===")

    for cell in audit_sheet[2][:9]:
            print(cell.value)

    print("Next available audit row:", next_audit_row)

    headers = {}

    for cell in verification_sheet[1]:
        if cell.value is not None:
            headers[cell.value] = cell.column

    claim_id_column = headers["Claim ID"]

    print("\nClaim ID column:", claim_id_column)

    target_cell = verification_sheet.cell(
        row=21,
        column=claim_id_column
    )

    old_claim_id = target_cell.value

    print("Original Claim ID:", old_claim_id)

    new_claim_id = "QNT-003-C05"

    claim_ids = [
        verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value
        for row in range(2, verification_sheet.max_row + 1)
    ]

    if (
        old_claim_id == "QNT-004-C05"
        and claim_ids.count(old_claim_id) == 2
        and new_claim_id not in claim_ids
    ):
        target_cell.value = new_claim_id

        print("Claim ID successfully corrected.")
        print("Corrected Claim ID:", target_cell.value)

    else:
        raise ValueError("Claim ID correction conditions not met.")

    log_audit(
        quality_dimension="Uniqueness",
        audit_check="Duplicate Claim ID correction",
        expected_result="Unique Claim IDs",
        actual_result="Duplicate Claim ID corrected",
        audit_status="PASS",
        issues_identified=(
            "QNT-004-C05 duplicated in Excel rows 20 and 21"
        ),
        corrective_action=(
            "Reassigned row 21 to QNT-003-C05 "
            "following source verification"
        )
    )

    print("\n=== Second Audit Entry ===")

    for cell in audit_sheet[3][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    record_id_column = headers["Record ID"]

    print("\nRecord ID column:", record_id_column)

    record_id_cell = verification_sheet.cell(
        row=21,
        column=record_id_column
    )

    old_record_id = record_id_cell.value

    print("Original Record ID:", old_record_id)

    expected_record_id = target_cell.value.rsplit("-", 1)[0]

    print("Expected Record ID:", expected_record_id)

    news_headers = {}

    for cell in news_sheet[1]:
        if cell.value is not None:
            news_headers[cell.value] = cell.column

    news_record_id_column = news_headers["Record ID"]

    valid_record_ids = set()

    for row in range(2, news_sheet.max_row + 1):
        record_id = news_sheet.cell(
            row=row,
            column=news_record_id_column
        ).value

        if record_id is not None:
            valid_record_ids.add(record_id)

    print("Total valid Record IDs:", len(valid_record_ids))

    if (
        old_record_id is None
        and expected_record_id in valid_record_ids
    ):
        record_id_cell.value = expected_record_id

        print("Missing Record ID successfully reconstructed.")
        print("Corrected Record ID:", record_id_cell.value)

    else:
        raise ValueError("Record ID reconstruction conditions not met.")

    log_audit(
        quality_dimension="Completeness",
        audit_check="Missing Record ID reconstruction - Row 21",
        expected_result="Valid Record ID associated with Claim ID",
        actual_result="QNT-003 assigned to QNT-003-C05",
        audit_status="PASS",
        issues_identified="Missing Record ID in Excel row 21",
        corrective_action=(
            "Reconstructed Record ID from corrected Claim ID "
            "and verified against News_Dataset"
        )
    )

    print("\n=== Third Audit Entry ===")

    for cell in audit_sheet[3 + 1][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    incorrect_id = "ANT-004"
    correct_id = "QNT-004"

    typo_rows = []

    for row in range(2, verification_sheet.max_row + 1):
        record_id = verification_sheet.cell(
            row=row,
            column=record_id_column
        ).value

        if record_id == incorrect_id:
            typo_rows.append(row)

    print("\nRows containing incorrect Record ID:", typo_rows)

    if len(typo_rows) != 1:
        raise ValueError("Unexpected number of ANT-004 occurrences.")

    for row in typo_rows:
        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        derived_record_id = claim_id.rsplit("-", 1)[0]

        if (
            derived_record_id == correct_id
            and correct_id in valid_record_ids
        ):
            verification_sheet.cell(
                row=row,
                column=record_id_column
            ).value = correct_id

            print(f"Row {row}: {incorrect_id} corrected to {correct_id}")

        else:
            raise ValueError("Record ID correction conditions not met.")

    log_audit(
        quality_dimension="Validity and Consistency",
        audit_check="Invalid Record ID correction",
        expected_result="Record ID matches an existing news record",
        actual_result="ANT-004 corrected to QNT-004",
        audit_status="PASS",
        issues_identified=f"Invalid Record ID ANT-004 in rows {typo_rows}",
        corrective_action=(
            "Corrected typographical error and verified "
            "against Claim ID and News_Dataset"
        )
    )

    print("\n=== Fourth Audit Entry ===")

    for cell in audit_sheet[5][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    reconstructed_rows = []
    unresolved_rows = []

    for row in range(2, verification_sheet.max_row + 1):

        record_cell = verification_sheet.cell(
            row=row,
            column=record_id_column
        )

        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        if claim_id is None:
            continue

        if record_cell.value is None:

            derived_record_id = claim_id.rsplit("-", 1)[0]

            if derived_record_id in valid_record_ids:

                record_cell.value = derived_record_id
                reconstructed_rows.append(row)

            else:
                unresolved_rows.append(row)

                print("\n=== Bulk Record ID Reconstruction ===")

    print("Successfully reconstructed:", len(reconstructed_rows))
    print("Unresolved Record IDs:", len(unresolved_rows))
    print("Corrected Excel rows:", reconstructed_rows)
    print("Unresolved Excel rows:", unresolved_rows)

    log_audit(
        quality_dimension="Completeness",
        audit_check="Bulk missing Record ID reconstruction",
        expected_result="All missing Record IDs reconstructed",
        actual_result=(
            f"{len(reconstructed_rows)} reconstructed; "
            f"{len(unresolved_rows)} unresolved"
        ),
        audit_status="PASS" if not unresolved_rows else "FAIL",
        issues_identified=(
            f"{len(reconstructed_rows) + len(unresolved_rows)} "
            "missing Record IDs in populated claim rows"
        ),
        corrective_action=(
            "Derived Record IDs from Claim IDs and verified "
            f"against News_Dataset. Corrected rows: {reconstructed_rows}"
        )
    )

    print("\n=== Fifth Audit Entry ===")

    for cell in audit_sheet[6][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    missing_record_rows = []
    invalid_record_rows = []
    mismatched_rows = []
    duplicate_claim_ids = []

    seen_claim_ids = set()

    total_claims = 0

    for row in range(2, verification_sheet.max_row + 1):

        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        record_id = verification_sheet.cell(
            row=row,
            column=record_id_column
        ).value

        if claim_id is None:
            continue

        total_claims += 1

        # Check Claim ID uniqueness
        if claim_id in seen_claim_ids:
            duplicate_claim_ids.append(claim_id)
        else:
            seen_claim_ids.add(claim_id)

        # Check Record ID completeness
        if record_id is None:
            missing_record_rows.append(row)
            continue

        # Check Record ID validity
        if record_id not in valid_record_ids:
            invalid_record_rows.append(row)

        # Check consistency between Claim ID and Record ID
        derived_record_id = claim_id.rsplit("-", 1)[0]

        if record_id != derived_record_id:
            mismatched_rows.append(row)

    print("\n=== Referential Integrity Validation ===")

    print("Total claims inspected:", total_claims)
    print("Unique Claim IDs:", len(seen_claim_ids))
    print("Missing Record IDs:", len(missing_record_rows))
    print("Invalid Record IDs:", len(invalid_record_rows))
    print("Mismatched Record IDs:", len(mismatched_rows))
    print("Duplicate Claim IDs:", len(duplicate_claim_ids))

    if (
        total_claims == 125
        and not missing_record_rows
        and not invalid_record_rows
        and not mismatched_rows
        and not duplicate_claim_ids
    ):
        integrity_status = "PASS"

    else:
        integrity_status = "FAIL"

    print("Overall integrity status:", integrity_status)

    log_audit(
        quality_dimension="Referential Integrity",
        audit_check="Post-cleaning identifier validation",
        expected_result="125 unique and correctly linked claims",
        actual_result=(
            f"Claims: {total_claims}; "
            f"Unique: {len(seen_claim_ids)}; "
            f"Missing: {len(missing_record_rows)}; "
            f"Invalid: {len(invalid_record_rows)}; "
            f"Mismatched: {len(mismatched_rows)}; "
            f"Duplicates: {len(duplicate_claim_ids)}"
        ),
        audit_status=integrity_status,
        issues_identified=(
            "None" if integrity_status == "PASS"
            else (
                f"Missing rows: {missing_record_rows}; "
                f"Invalid rows: {invalid_record_rows}; "
                f"Mismatched rows: {mismatched_rows}; "
                f"Duplicate IDs: {duplicate_claim_ids}"
            )
        ),
        corrective_action=(
            "None required" if integrity_status == "PASS"
            else "Investigate remaining identifier issues"
        )
    )

    data_sheets = [
        news_sheet,
        verification_sheet,
        category_sheet
    ]

    def get_hyperlinks():
        hyperlinks = {}

        for sheet in data_sheets:
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.hyperlink is not None:
                        hyperlinks[(sheet.title, cell.coordinate)] = (
                            cell.hyperlink.target,
                            cell.hyperlink.location
                        )

        return hyperlinks


    hyperlinks_before = get_hyperlinks()

    print("\nHyperlinks before cleaning:", len(hyperlinks_before))

    whitespace_changes = []
    skipped_cells = []

    for sheet in data_sheets:

        for row in sheet.iter_rows(min_row=2):

            for cell in row:

                if isinstance(cell.value, str) and cell.data_type != "f":

                    original_value = cell.value
                    cleaned_value = original_value.strip()

                    if original_value != cleaned_value:

                        if not cleaned_value and cell.hyperlink is not None:
                            skipped_cells.append(
                                (sheet.title, cell.coordinate)
                            )
                            continue

                        cell.value = cleaned_value if cleaned_value else None

                        whitespace_changes.append(
                            (sheet.title, cell.coordinate)
                        )

    hyperlinks_after = get_hyperlinks()

    hyperlinks_preserved = hyperlinks_before == hyperlinks_after

    print("\n=== Whitespace Cleaning Results ===")

    print("Whitespace issues corrected:", len(whitespace_changes))
    print("Corrected cells:", whitespace_changes)
    print("Skipped cells:", skipped_cells)

    print("Hyperlinks before:", len(hyperlinks_before))
    print("Hyperlinks after:", len(hyperlinks_after))
    print("Hyperlinks preserved:", hyperlinks_preserved)

    remaining_whitespace = []

    for sheet in data_sheets:

        for row in sheet.iter_rows(min_row=2):

            for cell in row:

                if isinstance(cell.value, str) and cell.data_type != "f":

                    if cell.value != cell.value.strip():

                        remaining_whitespace.append(
                            (sheet.title, cell.coordinate)
                        )

    print("\n=== Whitespace Validation ===")

    print("Remaining whitespace issues:", len(remaining_whitespace))
    print("Affected cells:", remaining_whitespace)

    if not remaining_whitespace and hyperlinks_preserved:
        whitespace_status = "PASS"
    else:
        whitespace_status = "FAIL"

    print("Whitespace cleaning status:", whitespace_status)

    log_audit(
        quality_dimension="Consistency",
        audit_check="Surrounding whitespace removal",
        expected_result=(
            "No surrounding whitespace and all hyperlinks preserved"
        ),
        actual_result=(
            f"{len(whitespace_changes)} cells corrected; "
            f"{len(remaining_whitespace)} remaining issues; "
            f"{len(hyperlinks_after)} hyperlinks retained"
        ),
        audit_status=whitespace_status,
        issues_identified=(
            f"{len(whitespace_changes) + len(remaining_whitespace)} "
            "cells containing surrounding whitespace"
        ),
        corrective_action=(
            "Removed surrounding whitespace using strip(). "
            f"Corrected cells: {whitespace_changes}. "
            f"Hyperlinks preserved: {hyperlinks_preserved}"
        )
    )

    print("\n=== Seventh Audit Entry ===")

    for cell in audit_sheet[8][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    publication_date_column = news_headers["Publication Date"]

    missing_date_rows = []

    for row in range(2, news_sheet.max_row + 1):

        record_id = news_sheet.cell(
            row=row,
            column=news_record_id_column
        ).value

        publication_date = news_sheet.cell(
            row=row,
            column=publication_date_column
        ).value

        if record_id is None:
            continue

        if publication_date is None:
            missing_date_rows.append(row)

    print("\n=== Missing Publication Date Investigation ===")

    print("Missing publication dates:", len(missing_date_rows))
    print("Affected Excel rows:", missing_date_rows)

    for row in missing_date_rows:

        print(f"\nExcel row: {row}")

        for cell in news_sheet[row]:

            if cell.value is not None:

                header = news_sheet.cell(
                    row=1,
                    column=cell.column
                ).value

                print(f"{header}: {cell.value}")

                if cell.hyperlink is not None:
                    print(f"Source URL: {cell.hyperlink.target}")

    verified_publication_date = date(2026, 11, 16)

    if len(missing_date_rows) != 1:
        raise ValueError("Unexpected number of missing publication dates.")

    for row in missing_date_rows:

        record_id = news_sheet.cell(
            row=row,
            column=news_record_id_column
        ).value

        publication_date_cell = news_sheet.cell(
            row=row,
            column=publication_date_column
        )

        if record_id == "QNT-017" and publication_date_cell.value is None:

            publication_date_cell.value = verified_publication_date

            print(f"Publication date corrected for {record_id}")
            print("Verified publication date:", publication_date_cell.value)

        else:
            raise ValueError("Publication date correction conditions not met.")

    log_audit(
        quality_dimension="Completeness and Accuracy",
        audit_check="Missing publication date resolution",
        expected_result="Publication date verified against original source",
        actual_result="QNT-017 publication date set to 2026-11-16",
        audit_status="PASS",
        issues_identified="Missing publication date for QNT-017 in row 18",
        corrective_action=(
            "Verified publication date against IBM Newsroom "
            "and Quantum Computing Report. "
            "Primary evidence: "
            "https://newsroom.ibm.com/blog-pelagos-accelerates-quantum-error-correction-decoding-at-scale"
        )
    )

    print("\n=== Eighth Audit Entry ===")

    for cell in audit_sheet[9][:9]:
        print(cell.value)

    print("Next available audit row:", next_audit_row)

    assessment_column = headers["Assessment"]

    missing_assessment_rows = []

    for row in range(2, verification_sheet.max_row + 1):

        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        assessment = verification_sheet.cell(
            row=row,
            column=assessment_column
        ).value

        if claim_id is None:
            continue

        if assessment is None:
            missing_assessment_rows.append(row)

    print("\n=== Missing Assessment Investigation ===")

    print("Missing assessments:", len(missing_assessment_rows))
    print("Affected Excel rows:", missing_assessment_rows)

    assessment_counts = {}

    for row in range(2, verification_sheet.max_row + 1):

        assessment = verification_sheet.cell(
            row=row,
            column=assessment_column
        ).value

        if assessment is not None:

            assessment_counts[assessment] = (
                assessment_counts.get(assessment, 0) + 1
            )

    print("\n=== Existing Assessment Categories ===")

    for assessment, count in assessment_counts.items():

        print(f"{assessment}: {count}")

    print("\n=== Claims with Missing Assessments ===")

    for row in missing_assessment_rows:

        print(f"\nExcel row: {row}")

        for header, column in headers.items():

            value = verification_sheet.cell(
                row=row,
                column=column
            ).value

            print(f"{header}: {value}")

    affected_record_ids = set()

    for row in missing_assessment_rows:

        record_id = verification_sheet.cell(
            row=row,
            column=record_id_column
        ).value

        affected_record_ids.add(record_id)

    print("\n=== Source Evidence for Missing Assessments ===")

    for row in range(2, news_sheet.max_row + 1):

        record_id = news_sheet.cell(
            row=row,
            column=news_record_id_column
        ).value

        if record_id in affected_record_ids:

            print(f"\nRecord ID: {record_id}")

            for cell in news_sheet[row]:

                if cell.value is not None:

                    header = news_sheet.cell(
                        row=1,
                        column=cell.column
                    ).value

                    print(f"{header}: {cell.value}")

                    if cell.hyperlink is not None:
                        print(f"Source URL: {cell.hyperlink.target}")

    verified_assessments = {
        "QNT-025-C01": "Confirmed",
        "QNT-025-C02": "Confirmed as announced",
        "QNT-025-C03": "Confirmed",
        "QNT-025-C04": "Confirmed",
        "QNT-025-C05": "Confirmed as announced"
    }

    corrected_assessment_rows = []
    unresolved_assessment_rows = []

    for row in missing_assessment_rows:

        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        assessment_cell = verification_sheet.cell(
            row=row,
            column=assessment_column
        )

        if (
            claim_id in verified_assessments
            and assessment_cell.value is None
        ):

            assessment_cell.value = verified_assessments[claim_id]

            corrected_assessment_rows.append(row)

            print(f"{claim_id}: {assessment_cell.value}")

        else:
            unresolved_assessment_rows.append(row)

    print("\n=== Assessment Correction Results ===")

    print("Assessments corrected:", len(corrected_assessment_rows))
    print("Corrected Excel rows:", corrected_assessment_rows)
    print("Unresolved assessments:", len(unresolved_assessment_rows))

    if (
        len(corrected_assessment_rows) == 5
        and not unresolved_assessment_rows
    ):
        assessment_status = "PASS"
    else:
        assessment_status = "FAIL"

    print("Assessment correction status:", assessment_status)

    log_audit(
        quality_dimension="Completeness and Accuracy",
        audit_check="Missing claim assessment resolution",
        expected_result="Five missing assessments resolved using source evidence",
        actual_result=(
            f"{len(corrected_assessment_rows)} corrected; "
            f"{len(unresolved_assessment_rows)} unresolved"
        ),
        audit_status=assessment_status,
        issues_identified="Five missing assessments associated with QNT-025",
        corrective_action=(
            f"Applied verified assessments: {verified_assessments}. "
            "Distinguished confirmed facts from funding ceilings "
            "and announced development objectives. "
            "Evidence: "
            "https://www.nist.gov/news-events/news/2026/11/department-commerce-announces-finalization-chips-rd-award-atom-computing; "
            "https://www.nist.gov/news-events/news/2026/05/department-commerce-announces-letters-intent-9-companies-2-billion"
        )
    )

    assessment_mapping = {
        "Confrmed as announced": "Confirmed as announced",
        "confirmed as announced": "Confirmed as announced"
    }

    standardised_assessment_rows = []

    for row in range(2, verification_sheet.max_row + 1):

        assessment_cell = verification_sheet.cell(
            row=row,
            column=assessment_column
        )

        original_assessment = assessment_cell.value

        if original_assessment in assessment_mapping:

            corrected_assessment = assessment_mapping[original_assessment]

            assessment_cell.value = corrected_assessment

            standardised_assessment_rows.append(row)

            print(
                f"Row {row}: {original_assessment} "
                f"-> {corrected_assessment}"
            )

    print("\nAssessments standardised:", len(standardised_assessment_rows))

    valid_assessments = {
        "Confirmed",
        "Confirmed as announced",
        "Confirmed as reported",
        "Not established"
    }

    final_assessment_counts = {}
    invalid_assessment_rows = []

    for row in range(2, verification_sheet.max_row + 1):

        claim_id = verification_sheet.cell(
            row=row,
            column=claim_id_column
        ).value

        assessment = verification_sheet.cell(
            row=row,
            column=assessment_column
        ).value

        if claim_id is None:
            continue

        if assessment not in valid_assessments:

            invalid_assessment_rows.append(row)

        else:

            final_assessment_counts[assessment] = (
                final_assessment_counts.get(assessment, 0) + 1
            )

    print("\n=== Standardised Assessment Distribution ===")

    for assessment, count in final_assessment_counts.items():

        print(f"{assessment}: {count}")

    print("Total valid assessments:", sum(final_assessment_counts.values()))
    print("Invalid assessment rows:", invalid_assessment_rows)

    if (
        not invalid_assessment_rows
        and sum(final_assessment_counts.values()) == 125
    ):
        standardisation_status = "PASS"
    else:
        standardisation_status = "FAIL"

    print("Assessment standardisation status:", standardisation_status)

    log_audit(
        quality_dimension="Consistency and Validity",
        audit_check="Assessment category standardisation",
        expected_result="All 125 assessments use valid categories",
        actual_result=(
            f"{len(standardised_assessment_rows)} standardised; "
            f"{len(invalid_assessment_rows)} invalid assessments"
        ),
        audit_status=standardisation_status,
        issues_identified="Inconsistent assessment spelling and capitalisation",
        corrective_action=(
            f"Applied standardisation mapping: {assessment_mapping}. "
            f"Corrected rows: {standardised_assessment_rows}"
        )
    )

    verification_status_column = None

    for header, column in news_headers.items():

        if header.strip() == "Verification Status":

            verification_status_column = column

            print("Original header:", repr(header))
            break

    if verification_status_column is None:
        raise ValueError("Verification Status column not found.")

    print("Verification Status column:", verification_status_column)

    verification_status_counts = {}

    for row in range(2, news_sheet.max_row + 1):

        record_id = news_sheet.cell(
            row=row,
            column=news_record_id_column
        ).value

        status = news_sheet.cell(
            row=row,
            column=verification_status_column
        ).value

        if record_id is None:
            continue

        verification_status_counts[status] = (
            verification_status_counts.get(status, 0) + 1
        )

    print("\n=== Verification Status Distribution ===")

    for status, count in verification_status_counts.items():

        print(f"{repr(status)}: {count}")

    print("Total records inspected:", sum(verification_status_counts.values()))

    status_header_cell = news_sheet.cell(
        row=1,
        column=verification_status_column
    )

    original_status_header = status_header_cell.value
    cleaned_status_header = original_status_header.strip()

    if original_status_header != cleaned_status_header:

        if cleaned_status_header in news_headers:
            raise ValueError("Column header correction would create a duplicate.")

        status_header_cell.value = cleaned_status_header

        news_headers.pop(original_status_header)
        news_headers[cleaned_status_header] = verification_status_column

    print("\n=== Column Header Standardisation ===")

    print("Original header:", repr(original_status_header))
    print("Cleaned header:", repr(status_header_cell.value))

    verification_status_check = (
        verification_status_counts == {"Primary source confirmed": 25}
        and status_header_cell.value == "Verification Status"
    )

    log_audit(
        quality_dimension="Consistency and Structural Validity",
        audit_check="Verification Status standardisation",
        expected_result="Consistent status values and standardised header",
        actual_result=(
            f"Status distribution: {verification_status_counts}; "
            f"Header: {status_header_cell.value}"
        ),
        audit_status="PASS" if verification_status_check else "FAIL",
        issues_identified=(
            "Misspelled dropdown category and trailing whitespace in header"
        ),
        corrective_action=(
            "Dropdown category corrected at the Google Sheets source. "
            "Trailing whitespace removed from the processed workbook header."
        )
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    if RAW_FILE.resolve() == CLEANED_FILE.resolve():
        raise ValueError("The cleaned output cannot overwrite the raw workbook.")

    workbook.save(CLEANED_FILE)

    print("\n=== Cleaned Workbook Export ===")

    print("Cleaned workbook saved to:", CLEANED_FILE)
    print("Output file exists:", CLEANED_FILE.exists())

    exported_workbook = load_workbook(CLEANED_FILE)

    print("\n=== Exported Workbook Validation ===")

    print("Exported worksheets:", exported_workbook.sheetnames)

    print(
        "Worksheet structure preserved:",
        exported_workbook.sheetnames == workbook.sheetnames
    )

    exported_data = pd.read_excel(
        CLEANED_FILE,
        sheet_name=None
    )

    print("\n=== Exported Dataset Dimensions ===")

    for sheet_name, dataframe in exported_data.items():

        print(f"{sheet_name}: {dataframe.shape}")

    print("\n=== Exported Missing Value Validation ===")

    total_missing_values = 0

    for sheet_name in [
        "News_Dataset",
        "Verification_Log",
        "Category_Guide"
    ]:

        dataframe = exported_data[sheet_name]

        missing_values = dataframe.isna().sum().sum()

        total_missing_values += missing_values

        print(f"{sheet_name}: {missing_values} missing values")

    print("Total remaining missing values:", total_missing_values)

    exported_hyperlinks = {}

    for sheet in exported_workbook.worksheets:

        for row in sheet.iter_rows():

            for cell in row:

                if cell.hyperlink is not None:

                    exported_hyperlinks[(sheet.title, cell.coordinate)] = (
                        cell.hyperlink.target,
                        cell.hyperlink.location
                    )

    print("\n=== Exported Hyperlink Validation ===")

    print("Original hyperlinks:", len(hyperlinks_before))
    print("Exported hyperlinks:", len(exported_hyperlinks))

    print(
        "All hyperlinks preserved:",
        hyperlinks_before == exported_hyperlinks
    )

    exported_audit = exported_data["Data_Quality_Audit"]

    print("\n=== Exported Audit Log Validation ===")

    print("Total audit entries:", len(exported_audit))

    print(
        "Unique audit IDs:",
        exported_audit["Audit ID"].nunique()
    )

    print("\nAudit status distribution:")

    print(
        exported_audit["Audit Status"].value_counts()
    )

if __name__ == '__main__':
    main()
