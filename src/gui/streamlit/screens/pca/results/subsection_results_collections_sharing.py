# src/gui/streamlit/screens/pca/results/subsection_results_collections_sharing.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)

from src.gui.streamlit.screens.pca.pca_shared import (
    REIMBURSEMENT_METRICS,
    metric_summaries_to_tables_rows,
    format_metric_value,
    extract_metric_value,
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_results_collections_share
)
from src.gui.streamlit.screens.pca.results.subsection_results_collection_splits import (
    render_component_collection_splits,
)
from src.interface_adapters.view_models.pca_device_service_view_model import (
    PcaDeviceServiceViewModel,
)


def _lookup_activity_metrics(
        rows: list[dict[str, str | int]],
) -> tuple[str, str, str, str]:
    practitioner_mean: str = extract_metric_value(
        rows=rows,
        metric_name="Practitioner receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )

    ccc_mean: str = extract_metric_value(
        rows=rows,
        metric_name="CCC percentage-share receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )
    af_mean: str = extract_metric_value(
        rows=rows,
        metric_name="Alerta Family receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )

    net_total: str = extract_metric_value(
        rows=rows,
        metric_name="Expected RTM management collections",
        metric_value_label="Mean",
        # key_name="Measure",
    )

    return practitioner_mean, ccc_mean, af_mean, net_total


def _render_collections_metrics(
        practitioner: str,
        ccc: str,
        af: str,
        total_net_collected: str,
):
    cpt_cols = st.columns(4)
    cpt_cols[0].metric(
        "Net Management Collections",
        format_metric_value(
            total_net_collected,
            decimal_places=2,
        ),
    )
    cpt_cols[1].metric(
        "Management Practitioner Share",
        format_metric_value(
            practitioner,
            decimal_places=2,
        ),
    )
    cpt_cols[2].metric(
        "Management CCC Share",
        format_metric_value(
            ccc,
            decimal_places=2,
        ),
    )
    cpt_cols[3].metric(
        "Management Alerta Share",
        format_metric_value(
            af,
            decimal_places=2,
        ),
    )


def render_rtm_collections_sharing(
        result: PcaAnalysisResponse,
        device_service: PcaDeviceServiceViewModel,
):
    rows: list[dict[str, str | int]] = (metric_summaries_to_tables_rows(
        summaries=dict(result.summaries),
        labels=REIMBURSEMENT_METRICS,
        money_fields=set(REIMBURSEMENT_METRICS),
    ))

    metrics_results: tuple[str, str, str, str] = _lookup_activity_metrics(
        rows=rows,
    )

    # --- RENDER DATA

    _format_expander_pca_results_collections_share()
    with st.expander(
            "Monthly Collections Splits",
            expanded=False,
            key="pca_results_collections_sharing_expander",
    ):
        st.write("")

        _render_collections_metrics(
            practitioner=metrics_results[0],
            ccc=metrics_results[1],
            af=metrics_results[2],
            total_net_collected=metrics_results[3],
        )

        st.write("")
        st.write("")

        st.markdown("**Management and device-service component receipts**")
        render_component_collection_splits(result, device_service)
