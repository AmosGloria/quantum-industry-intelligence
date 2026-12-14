"""
Exploratory Data Analysis (EDA)

Purpose:
    Explore the cleaned quantum industry dataset,
    identify patterns, assess verification outcomes,
    and generate evidence-based analytical insights.
"""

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

# Initial dataset inspection

print("\nDATASET OVERVIEW")
print("-" * 50)

datasets = {
    "News Dataset": news_df,
    "Verification Log": verification_df,
    "Category Guide": category_df,
    "Data Quality Audit": audit_df
}

for name, df in datasets.items():
    rows, columns = df.shape

    print(f"{name}: {rows} rows, {columns} columns")
    
# Column inspection

print("\nDATASET COLUMN INSPECTION")
print("-" * 50)

for name, df in datasets.items():
    print(f"\n{name}")

    for column in df.columns:
        print(f"- {column}")
        
# Data type inspection

print("\nDATA TYPE INSPECTION")
print("-" * 50)

for name, df in datasets.items():
    print(f"\n{name}")
    print(df.dtypes)
    
# Column-level dataset profiling

print("\nCOLUMN-LEVEL DATASET PROFILING")
print("-" * 50)

for name, df in datasets.items():

    profile = pd.DataFrame({
        "Data Type": df.dtypes.astype(str),
        "Non-Null Count": df.count(),
        "Missing Values": df.isna().sum(),
        "Unique Values": df.nunique(),
        "Cardinality (%)": (
            df.nunique() / len(df) * 100
        ).round(2)
    })

    print(f"\n{name}")
    print(profile.to_string())

audit_raw_df = pd.read_excel(
    DATA_PATH,
    sheet_name="Data_Quality_Audit",
    keep_default_na=False
)
    
# Industry category distribution analysis

print("\nINDUSTRY CATEGORY DISTRIBUTION")
print("-" * 50)

category_counts = (
    news_df["Primary Category"]
    .value_counts()
)

category_distribution = pd.DataFrame({
    "Record Count": category_counts
})

category_distribution["Percentage (%)"] = (
    category_distribution["Record Count"]
    / len(news_df)
    * 100
).round(2)

print(category_distribution.to_string())

# Include all defined industry categories

defined_categories = category_df[
    "Primary Category"
].tolist()

category_distribution = (
    category_distribution.reindex(
        defined_categories,
        fill_value=0
    )
)

category_distribution = (
    category_distribution.sort_values(
        by="Record Count",
        ascending=False
    )
)

print("\nCOMPLETE INDUSTRY CATEGORY DISTRIBUTION")
print("-" * 50)

print(category_distribution.to_string())

# Identify categories with no observations

print("\nUNREPRESENTED INDUSTRY CATEGORIES")
print("-" * 50)

unrepresented = category_distribution[
    category_distribution["Record Count"] == 0
]

if unrepresented.empty:

    print("All defined categories are represented.")

else:

    for category in unrepresented.index:

        print(f"- {category}")
        
# Geographical label inspection

print("\nGEOGRAPHICAL LABEL INSPECTION")
print("-" * 50)

country_labels = sorted(
    news_df["Country"].unique()
)

for country in country_labels:
    print(f"- {country}")

print(
    f"\nTotal unique geographical labels: "
    f"{len(country_labels)}"
)

# Geographical distribution analysis

print("\nGEOGRAPHICAL DISTRIBUTION")
print("-" * 50)

country_counts = (
    news_df["Country"]
    .value_counts()
)

country_distribution = pd.DataFrame({
    "Record Count": country_counts
})

country_distribution["Percentage (%)"] = (
    country_distribution["Record Count"]
    / len(news_df)
    * 100
).round(2)

print(country_distribution.to_string())

# Geographical concentration analysis

print("\nGEOGRAPHICAL CONCENTRATION")
print("-" * 50)

top_location = country_counts.idxmax()

top_location_count = country_counts.max()

top_location_share = (
    top_location_count
    / len(news_df)
    * 100
)

top_three_count = country_counts.head(3).sum()

top_three_share = (
    top_three_count
    / len(news_df)
    * 100
)

print(f"Most represented location: {top_location}")

print(f"Record count: {top_location_count}")

print(f"Record share: {top_location_share:.2f}%")

print(f"Top three locations: {top_three_count} records")

print(f"Top three location share: {top_three_share:.2f}%")

# Geographical and industry category analysis

print("\nGEOGRAPHICAL CATEGORY DISTRIBUTION")
print("-" * 50)

country_category_distribution = pd.crosstab(
    news_df["Country"],
    news_df["Primary Category"]
)

country_category_distribution = (
    country_category_distribution.reindex(
        columns=defined_categories,
        fill_value=0
    )
)

country_category_distribution["Total"] = (
    country_category_distribution.sum(axis=1)
)

country_category_distribution = (
    country_category_distribution.sort_values(
        by="Total",
        ascending=False
    )
)

print(
    country_category_distribution.to_string()
)

# Geographical standardisation

print("\nGEOGRAPHICAL STANDARDISATION")
print("-" * 50)

country_mapping = {
    "France (multinational research)": "France"
}

news_df["Standardised Country"] = (
    news_df["Country"].replace(country_mapping)
)

geographical_mapping = news_df[
    [
        "Country",
        "Standardised Country"
    ]
].drop_duplicates()

print(
    geographical_mapping.to_string(index=False)
)

print(
    "\nOriginal geographical labels:",
    news_df["Country"].nunique()
)

print(
    "Standardised country labels:",
    news_df["Standardised Country"].nunique()
)

# Identify explicitly labelled multinational research

news_df["Multinational Research Label"] = (
    news_df["Country"].str.contains(
        "multinational research",
        case=False,
        regex=False,
        na=False
    )
)

print("\nMULTINATIONAL RESEARCH LABELS")
print("-" * 50)

print(
    news_df[
        news_df["Multinational Research Label"]
    ][
        [
            "Record ID",
            "Company",
            "Country",
            "Standardised Country"
        ]
    ].to_string(index=False)
)

# Standardised country distribution

print("\nSTANDARDISED COUNTRY DISTRIBUTION")
print("-" * 50)

standardised_country_counts = (
    news_df["Standardised Country"]
    .value_counts()
)

standardised_country_distribution = pd.DataFrame({
    "Record Count": standardised_country_counts
})

standardised_country_distribution["Percentage (%)"] = (
    standardised_country_distribution["Record Count"]
    / len(news_df)
    * 100
).round(2)

print(
    standardised_country_distribution.to_string()
)

# Standardised geographical and category analysis

print("\nSTANDARDISED GEOGRAPHICAL CATEGORY DISTRIBUTION")
print("-" * 50)

standardised_country_category = pd.crosstab(
    news_df["Standardised Country"],
    news_df["Primary Category"]
)

standardised_country_category = (
    standardised_country_category.reindex(
        columns=defined_categories,
        fill_value=0
    )
)

standardised_country_category["Total"] = (
    standardised_country_category.sum(axis=1)
)

standardised_country_category = (
    standardised_country_category.sort_values(
        by="Total",
        ascending=False
    )
)

print(
    standardised_country_category.to_string()
)

# Geographical transformation validation

print("\nGEOGRAPHICAL TRANSFORMATION VALIDATION")
print("-" * 50)

assert (
    standardised_country_counts.sum() == len(news_df)
), "Geographical record count mismatch"

assert (
    news_df["Standardised Country"].notna().all()
), "Missing standardised country values"

assert (
    standardised_country_category["Total"].sum()
    == len(news_df)
), "Geographical cross-tabulation mismatch"

assert (
    news_df["Record ID"].is_unique
), "Duplicate news records detected"

print("PASS: All news records accounted for")
print("PASS: No missing standardised country values")
print("PASS: Geographical cross-tabulation reconciled")
print("PASS: Record identifier uniqueness preserved")

# Organisation label inspection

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

