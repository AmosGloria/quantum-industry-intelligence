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