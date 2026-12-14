# Organisation label inspection

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "quantum_news_cleaned.xlsx"
)

# Load cleaned workbook worksheets
# Preserve explicit audit responses such as "None"
# while retaining missing-value detection for empty cells.

news_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Data_Quality_Audit"
)

verification_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Verification_Log"
)

category_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Category_Guide"
)

audit_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Data_Quality_Audit",
    keep_default_na=False,
    na_values=[""]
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

audit_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Data_Quality_Audit"
)

print("All required worksheets loaded successfully.")

print("\nORGANISATION LABEL INSPECTION")
print("-" * 50)

organisation_labels = news_df[
    [
        "Record ID",
        "Company",
        "Primary Category"
    ]
]

print(
    organisation_labels.to_string(index=False)
)

print(
    "\nTotal news records:",
    len(news_df)
)

print(
    "Unique organisation labels:",
    news_df["Company"].nunique()
)

# Geographical standardisation

country_mapping = {
    "France (multinational research)": "France"
}

news_df["Standardised Country"] = (
    news_df["Country"].replace(country_mapping)
)

# Repeated organisation label inspection

print("\nREPEATED ORGANISATION LABELS")
print("-" * 50)

organisation_label_counts = (
    news_df["Company"].value_counts()
)

repeated_organisation_labels = (
    organisation_label_counts[
        organisation_label_counts > 1
    ]
)

if repeated_organisation_labels.empty:

    print("No repeated organisation labels.")

else:

    print(
        repeated_organisation_labels.to_string()
    )

    repeated_records = news_df[
        news_df["Company"].isin(
            repeated_organisation_labels.index
        )
    ]

    print(
        repeated_records[
            [
                "Record ID",
                "Company",
                "Primary Category",
                "Headline"
            ]
        ].to_string(index=False)
    )
    
    # Partnership record inspection

print("\nPARTNERSHIP RECORD INSPECTION")
print("-" * 50)

partnership_records = news_df[
    news_df["Primary Category"] == "Partnerships"
]

print(
    partnership_records[
        [
            "Record ID",
            "Company",
            "Standardised Country",
            "Headline"
        ]
    ].to_string(index=False)
)

print(
    "\nTotal partnership records:",
    len(partnership_records)
)

print(
    "Partnership share:",
    f"{len(partnership_records) / len(news_df) * 100:.2f}%"
)

