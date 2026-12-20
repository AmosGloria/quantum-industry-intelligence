import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.layout import (
    get_filters,
    render_empty_state,
    render_kpis,
    render_page_header,
)
from dashboard.services.data_service import (
    filter_news_records,
    load_dashboard_data,
)


def render() -> None:
    render_page_header(
        "Executive Intelligence Overview",
        "Evidence-linked overview of the current quantum industry pilot dataset.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    news, associations = filter_news_records(
        data["news"],
        data["associations"],
        filters,
    )

    if render_empty_state(news):
        return

    if "intelligence_synthesis" in data:
        st.subheader("Intelligence synthesis")
        synthesis = data["intelligence_synthesis"]
        for _, row in synthesis.iterrows():
            st.markdown(
                f"**{row['Domain']}:** {row['Signal']} "
                f"*({row['Confidence']} confidence)*"
            )

    render_kpis(
        {
            "News records": int(news["Record ID"].nunique()),
            "Organizations": int(
                associations["Organisation ID"].nunique()
            ),
            "Technology assignments": int(
                associations["Technology ID"].nunique()
            ),
            "Organization-technology associations": len(associations),
        }
    )

    st.subheader("Industry activity")
    category = (
        news.groupby("Primary Category", as_index=False)
        .agg(Records=("Record ID", "nunique"))
        .sort_values("Records", ascending=False)
    )
    st.bar_chart(category.set_index("Primary Category"))

    st.subheader("Technology dimensions")
    dimensions = (
        associations.groupby("Dimension", as_index=False)
        .agg(Associations=("Technology ID", "size"))
        .sort_values("Associations", ascending=False)
    )
    if not dimensions.empty:
        st.bar_chart(dimensions.set_index("Dimension"))

    st.caption(
        "All figures are calculated from the current pipeline outputs. "
        "The dataset is a pilot and is not comprehensive global coverage."
    )


render()
