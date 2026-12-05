# src/gui/streamlit/screens/pca/utils_pca_format.py
import streamlit as st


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
