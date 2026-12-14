# src/interface_adapters/view_models/pca_payment_arrangement_scatter_view_model.py

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class PcaPaymentArrangementGroupOption:
    group_id: str
    label: str


@dataclass(frozen=True)
class PcaPaymentArrangementScatterGroup:
    group_id: str
    label: str
    marker_symbol: str


@dataclass(frozen=True)
class PcaPaymentArrangementScatterPoint:
    arrangement_id: str
    payment_group_id: str
    payment_group_label: str
    recipient: str
    x_value: Decimal
    y_value: Decimal
    fixed_fee: Decimal
    management_practitioner_share: Decimal
    management_ccc_share: Decimal
    management_alerta_share: Decimal
    device_monitoring: str
    device_practitioner_share: Decimal | None
    device_ccc_share: Decimal | None
    device_alerta_share: Decimal | None
    session_count_mode: int
    session_duration_mode: Decimal
    mean_patient_session_minutes_per_patient_month: Decimal
    mean_total_patient_session_minutes_per_pca_month: Decimal
    mean_patients_served: Decimal
    random_seed: int
    submitted_trial_count: int
    is_benchmark: bool
    product_factor_patient_minutes: Decimal
    product_factor_pca_minutes: Decimal


@dataclass(frozen=True)
class PcaPaymentArrangementScatterViewModel:
    x_axis_choice: str
    x_axis_label: str
    groups: tuple[PcaPaymentArrangementScatterGroup, ...]
    points: tuple[PcaPaymentArrangementScatterPoint, ...]
    available_group_count: int
    plotted_point_count: int
    omitted_point_count: int
