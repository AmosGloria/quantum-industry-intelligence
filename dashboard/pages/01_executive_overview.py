import streamlit as st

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
