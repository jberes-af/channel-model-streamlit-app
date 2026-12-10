# src/gui/streamlit/screens/pca/utils_pca_format.py

import streamlit as st

from src.gui.streamlit.screens.pca.shared.pca_state_keys import (
    PCA_SERVICE_FEE_ASSESS_BUTTON_KEY,
    PCA_DEVICE_SERVICE_SCENARIO_EXPANDER,
    PCA_COMPARE_SCENARIOS_BUTTON_KEY,
)

DARK_ORANGE: str = "#D4861E"
WHITE: str = "#FFFFFF"


# --- BUTTONS

def format_button_pca_run_model():
    st.html(
        """
        <style>
        .st-key-pca_run_model button p {
            font-size: 1.25rem;
            font-weight: 600;
        }
        </style>
        """
    )


def format_button_pca_assess_fee() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_SERVICE_FEE_ASSESS_BUTTON_KEY} button {{
            background-color: {DARK_ORANGE};
            color: {WHITE};
            border-color: {DARK_ORANGE};
        }}

        .st-key-{PCA_SERVICE_FEE_ASSESS_BUTTON_KEY} button p {{
            font-size: 1.25rem;
            font-weight: 600;
            color: {WHITE};
        }}
        </style>
        """
    )


def format_button_compare_scenarios() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_COMPARE_SCENARIOS_BUTTON_KEY} button {{
            background-color: {DARK_ORANGE};
            color: {WHITE};
            border-color: {DARK_ORANGE};
        }}

        .st-key-{PCA_COMPARE_SCENARIOS_BUTTON_KEY} button p {{
            font-size: 1.25rem;
            font-weight: 600;
            color: {WHITE};
        }}
        </style>
        """
    )


# --- METRIC CARD

def format_metric_card_white() -> None:
    st.html(
        """
        <style>
        .st-key-pca-white-metrics [data-testid="stMetric"] {
            background-color: #FFFFFF;
        }
        </style>
        """
    )


def format_metric_card_peach() -> None:
    st.html(
        """
        <style>
        .st-key-pca-peach-metrics [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_peach2() -> None:
    st.html(
        """
        <style>
        .st-key-pca-peach-metrics-pca-performance [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_peach3() -> None:
    st.html(
        """
        <style>
        .st-key-pca-peach-metrics-pca-sessions-per-patient [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_lavender() -> None:
    st.html(
        """
        <style>
        .st-key-pca-lavender-metrics [data-testid="stMetric"] {
            background-color: #F2EEFA;
        }
        </style>
        """
    )


def format_metric_card_gray() -> None:
    st.html(
        """
        <style>
        .st-key-pca-gray-metrics [data-testid="stMetric"] {
            background-color: #F2F4F7;
        }
        </style>
        """
    )


def format_metric_card_pink() -> None:
    st.html(
        """
        <style>
        .st-key-pca-pink-metrics [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_green() -> None:
    st.html(
        """
        <style>
        .st-key-pca-green-metrics [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_green_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca-green-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_pink_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca-pink-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_white_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca-white-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FFFFFF;
        }
        </style>
        """
    )


def format_metric_card_peach_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca-peach-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


# --- EXPANDERS

def _format_expander_pca_availability() -> None:
    st.html(
        """
        <style>
        .st-key-pca_time_availability_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_time_availability_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_distribution() -> None:
    st.html(
        """
        <style>
        .st-key-pca_time_distribution_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_time_distribution_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_revenue_sharing() -> None:
    st.html(
        """
        <style>
        .st-key-rtm_allocation_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-rtm_allocation_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_rtm_reimbursement() -> None:
    st.html(
        """
        <style>
        .st-key-rtm_reimbursement_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-rtm_reimbursement_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_simulation() -> None:
    st.html(
        """
        <style>
        .st-key-simulation_inputs_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-simulation_inputs_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_results_rtm_activity() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_patient_rtm_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_patient_rtm_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_results_pca_workload() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_pca_performance_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_pca_performance_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_results_pca_workload2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_workload-details_expander details {
            border: none;
        }
        .st-key-pca_results_workload-details_expander details summary p {
            font-size: 1.1rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_results_collections_share() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_collections_sharing_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_collections_sharing_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_results_ccc_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_ccc_fee_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_ccc_fee_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_wage_fee_section() -> None:
    st.html(
        """
        <style>
        .st-key-pca_wage_fee_section_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_wage_fee_section_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_ccc_fee_funding() -> None:
    st.html(
        """
        <style>
        .st-key-pca_ccc_fee_funding_analysis_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_ccc_fee_funding_analysis_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander_pca_device_monitoring_included() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_DEVICE_SERVICE_SCENARIO_EXPANDER} details {{
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
            background-color: #FFF8DB;
        }}
        .st-key-{PCA_DEVICE_SERVICE_SCENARIO_EXPANDER} details summary p {{
            font-size: 1.25rem;
            font-weight: 500;
        }}
        </style>
        """
    )
