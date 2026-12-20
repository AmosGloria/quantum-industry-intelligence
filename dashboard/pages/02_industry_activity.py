import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.layout import (
    get_filters,
    render_empty_state,
    render_page_header,
)
from dashboard.services.data_service import (
    apply_filters,
    filter_news_records,
    load_dashboard_data,
)


def render() -> None:
    render_page_header(
        "Industry Activity",
        "Industry-category concentration and category-technology relationships.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    news, _ = filter_news_records(
        data["news"],
        data["associations"],
        filters,
    )
    category_technology = apply_filters(
        data["category_technology"],
        filters,
    )

    if render_empty_state(news):
        return

    category = (
        news.groupby("Primary Category", as_index=False)
        .agg(Records=("Record ID", "nunique"))
        .sort_values("Records", ascending=False)
    )
    st.bar_chart(category.set_index("Primary Category"))
    st.caption("Denominator: filtered news records.")

    st.subheader("Category-technology relationships")
    if render_empty_state(category_technology):
        return

    st.dataframe(
        category_technology,
        width="stretch",
        hide_index=True,
    )


render()
