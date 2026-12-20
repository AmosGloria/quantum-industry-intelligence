import json

import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.layout import (
    render_page_header,
)
from dashboard.services.data_service import load_dashboard_metadata


def render() -> None:
    render_page_header(
        "Methodology and Data Quality",
        "Data provenance, validation status, and analytical limitations.",
    )
    metadata = load_dashboard_metadata()
    manifest = metadata["manifest"]
    coverage = metadata["coverage"]
    validation = metadata["validation"]

    st.subheader("Pipeline provenance")
    st.json(manifest["metrics"])
    st.caption(
        f"Generated at {manifest['generated_at']}; "
        f"{len(manifest['output_files'])} outputs are hash-verified."
    )

    st.subheader("Validation")
    st.json(validation["summary"])

    st.subheader("Coverage")
    st.json(coverage["coverage"])

    st.subheader("Known limitations")
    for limitation in coverage["limitations"]:
        st.write(f"- {limitation}")

    st.subheader("Evidence policy")
    st.write(
        "Evidence availability and location are separate from source "
        "verification and classification correctness. A shared news record "
        "establishes record-level association, not direct organization "
        "technology ownership or capability."
    )


render()
