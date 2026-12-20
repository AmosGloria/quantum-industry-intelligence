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
    render_source_link,
)
from dashboard.services.data_service import (
    filter_news_records,
    load_dashboard_data,
)


def render() -> None:
    render_page_header(
        "Data Explorer",
        "Inspect source records and evidence-linked analytical relationships.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    news, associations = filter_news_records(
        data["news"],
        data["associations"],
        filters,
    )

    st.subheader("Source records")
    if render_empty_state(news):
        return

    selected_record = st.selectbox(
        "Record",
        sorted(news["Record ID"].unique().tolist()),
    )
    record = news[news["Record ID"] == selected_record].iloc[0]
    st.dataframe(
        record.to_frame(name="Value"),
        width="stretch",
    )
    render_source_link("Primary source", record["Primary Source URL"])
    render_source_link(
        "Supporting source",
        record["Supporting Source URL"],
    )

    st.subheader("Organization-technology associations")
    evidence = associations[
        associations["Record ID"] == selected_record
    ]
    if not render_empty_state(evidence):
        st.dataframe(
            evidence[
                [
                    "Record ID",
                    "Organisation ID",
                    "Organisation Name",
                    "Technology ID",
                    "Dimension",
                    "Technology Label",
                    "Evidence",
                    "Assignment Basis",
                    "Attribution Type",
                ]
            ],
            width="stretch",
            hide_index=True,
        )


render()
