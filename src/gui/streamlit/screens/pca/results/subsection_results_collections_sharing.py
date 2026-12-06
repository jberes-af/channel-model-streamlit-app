# src/gui/streamlit/screens/pca/results/subsection_results_collections_sharing.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)
from src.gui.streamlit.screens.pca.results.subsection_results_collection_splits import (
    extract_component_collection_splits,
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_results_collections_share,
)
from src.interface_adapters.view_models.pca_device_service_view_model import (
    PcaDeviceServiceViewModel,
)


def _mean_money(response, key: str) -> str:
    summary = response.summaries.get(key)
    if summary is None:
        return "Unavailable"
    return f"${summary.mean:,.2f}"


def _render_collection_totals(response) -> None:
    columns = st.columns(3)

    columns[0].metric(
        "Combined RTM collections",
        _mean_money(response, "combined_expected_collections"),
    )
    columns[1].metric(
        "Management collections",
        _mean_money(response, "management_expected_collections"),
    )
    columns[2].metric(
        "Device-service collections",
        _mean_money(response, "device_expected_collections"),
    )


def _render_party_receipts(
        response,
        *,
        component: str,
        heading: str,
) -> None:
    st.markdown(f"**{heading}**")
    columns = st.columns(3)

    parties = (
        ("practitioner", "Practitioner receipts"),
        ("ccc", "CCC receipts"),
        ("alerta", "Alerta Family receipts"),
    )

    for column, (party_key, label) in zip(
            columns,
            parties,
            strict=True,
    ):
        column.metric(
            label,
            _mean_money(
                response,
                f"{component}_{party_key}_receipts",
            ),
        )


def render_rtm_collections_sharing(
        result: PcaAnalysisResponse,
        device_service: PcaDeviceServiceViewModel,
) -> None:
    response = device_service.response
    component_rows = extract_component_collection_splits(
        result,
        response,
    )

    _format_expander_pca_results_collections_share()

    with st.expander(
            "Monthly Collection Splits",
            expanded=False,
            key="pca_results_collections_sharing_expander",
    ):
        _render_collection_totals(response)

        _render_party_receipts(
            response,
            component="management",
            heading="Management-minute receipts",
        )
        _render_party_receipts(
            response,
            component="device",
            heading="Device-service receipts",
        )
        _render_party_receipts(
            response,
            component="combined",
            heading="Combined receipts",
        )

        st.markdown("**Collection details**")
        st.dataframe(
            component_rows,
            hide_index=True,
            width="stretch",
        )
