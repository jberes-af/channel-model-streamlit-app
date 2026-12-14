# src/interface_adapters/presenters/pca_payment_arrangement_scatter_presenter.py

from decimal import Decimal

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentArrangementResult,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonRequest,
)
from src.interface_adapters.view_models.pca_payment_arrangement_scatter_view_model import (
    PcaPaymentArrangementGroupOption,
    PcaPaymentArrangementScatterGroup,
    PcaPaymentArrangementScatterPoint,
    PcaPaymentArrangementScatterViewModel,
)

X_PATIENT_MINUTES = "Mean patient-session minutes per patient-month"
X_PCA_MINUTES = "Mean total patient-session minutes per PCA-month"
X_PRODUCT_OF_MEANS = "Product of mean patient and PCA session minutes"

X_AXIS_CHOICES = (X_PATIENT_MINUTES, X_PCA_MINUTES, X_PRODUCT_OF_MEANS)
MARKER_SYMBOLS = (
    "circle",
    "square",
    "diamond",
    "triangle-up",
    "triangle-down",
    "hexagon",
)


def payment_group_id(item: PcaPaymentArrangementResult) -> str:
    device = (
        ("na", "na", "na")
        if item.device_monitoring == "Off"
        else (
            _decimal_token(item.device_practitioner_share),
            _decimal_token(item.device_ccc_share),
            _decimal_token(item.device_alerta_share),
        )
    )
    values = (
        _decimal_token(item.fixed_fee),
        _decimal_token(item.management_practitioner_share),
        _decimal_token(item.management_ccc_share),
        _decimal_token(item.management_alerta_share),
        item.device_monitoring.lower(),
        *device,
    )
    return "fee=" + "|".join(values)


def payment_group_label(item: PcaPaymentArrangementResult) -> str:
    management = (
        f"P {item.management_practitioner_share:.0%} / "
        f"CCC {item.management_ccc_share:.0%} / "
        f"Alerta {item.management_alerta_share:.0%}"
    )
    device = (
        "Not applicable"
        if item.device_monitoring == "Off"
        else (
            f"P {item.device_practitioner_share:.0%} / "
            f"CCC {item.device_ccc_share:.0%} / "
            f"Alerta {item.device_alerta_share:.0%}"
        )
    )
    return (
        f"${item.fixed_fee:,.2f} fee | Management {management} | "
        f"Device {item.device_monitoring}: {device}"
    )


class PcaPaymentArrangementScatterPresenter:
    def available_groups(
        self,
        arrangements: tuple[PcaPaymentArrangementResult, ...],
    ) -> tuple[PcaPaymentArrangementGroupOption, ...]:
        grouped: dict[str, PcaPaymentArrangementResult] = {}
        for item in sorted(arrangements, key=_arrangement_sort_key):
            grouped.setdefault(payment_group_id(item), item)
        return tuple(
            PcaPaymentArrangementGroupOption(
                group_id=group_id,
                label=payment_group_label(item),
            )
            for group_id, item in grouped.items()
        )

    def present(
        self,
        *,
        candidate_arrangements: tuple[PcaPaymentArrangementResult, ...],
        benchmark_arrangements: tuple[PcaPaymentArrangementResult, ...],
        selected_group_ids: tuple[str, ...],
        marker_symbols: dict[str, str],
        x_axis_choice: str,
        include_benchmarks: bool,
        submitted_request: PcaScenarioComparisonRequest,
    ) -> PcaPaymentArrangementScatterViewModel:
        available_groups = self.available_groups(candidate_arrangements)
        group_by_id = {item.group_id: item for item in available_groups}
        selected_groups = tuple(
            PcaPaymentArrangementScatterGroup(
                group_id=group_by_id[group_id].group_id,
                label=group_by_id[group_id].label,
                marker_symbol=marker_symbols.get(
                    group_id, MARKER_SYMBOLS[index]
                ),
            )
            for index, group_id in enumerate(selected_group_ids[:len(MARKER_SYMBOLS)])
            if group_id in group_by_id
        )
        group_ids = {item.group_id for item in selected_groups}
        label_by_group = {group.group_id: group.label for group in selected_groups}

        points: list[PcaPaymentArrangementScatterPoint] = []
        selected_candidates = tuple(
            item for item in candidate_arrangements
            if payment_group_id(item) in group_ids
        )
        included_arrangement_ids = {
            item.arrangement_id for item in selected_candidates
        }
        for item in selected_candidates:
            points.extend(
                self._arrangement_points(
                    item,
                    payment_group_id(item),
                    label_by_group[payment_group_id(item)],
                    x_axis_choice,
                    submitted_request,
                    is_benchmark=item.is_benchmark,
                )
            )

        if include_benchmarks:
            benchmark_by_id = {
                item.arrangement_id: item for item in benchmark_arrangements
            }
            paired_to_group: dict[str, str] = {}
            for item in selected_candidates:
                paired_to_group.setdefault(item.benchmark_id, payment_group_id(item))
            selected_ids = {item.arrangement_id for item in selected_candidates}
            for benchmark_id, group_id in paired_to_group.items():
                benchmark = benchmark_by_id.get(benchmark_id)
                if benchmark is None or benchmark_id in selected_ids:
                    continue
                included_arrangement_ids.add(benchmark_id)
                points.extend(
                    self._arrangement_points(
                        benchmark,
                        group_id,
                        f"Benchmark paired with {label_by_group[group_id]}",
                        x_axis_choice,
                        submitted_request,
                        is_benchmark=True,
                    )
                )

        x_axis_label = {
            X_PATIENT_MINUTES: X_PATIENT_MINUTES,
            X_PCA_MINUTES: X_PCA_MINUTES,
            X_PRODUCT_OF_MEANS: (
                "Product of mean patient and PCA session minutes (minutes²)"
            ),
        }.get(x_axis_choice, X_PATIENT_MINUTES)
        omitted = max(0, len(included_arrangement_ids) * 2 - len(points))
        return PcaPaymentArrangementScatterViewModel(
            x_axis_choice=x_axis_choice,
            x_axis_label=x_axis_label,
            groups=selected_groups,
            points=tuple(points),
            available_group_count=len(available_groups),
            plotted_point_count=len(points),
            omitted_point_count=omitted,
        )

    @staticmethod
    def _arrangement_points(
        item: PcaPaymentArrangementResult,
        group_id: str,
        group_label: str,
        x_axis_choice: str,
        request: PcaScenarioComparisonRequest,
        *,
        is_benchmark: bool,
    ) -> tuple[PcaPaymentArrangementScatterPoint, ...]:
        patient_minutes = item.mean_patient_session_minutes_per_patient_month
        pca_minutes = item.mean_total_patient_session_minutes_per_pca_month
        mean_patients = item.mean_patients_served
        if patient_minutes is None or pca_minutes is None or mean_patients is None:
            return ()
        x_value = _x_value(x_axis_choice, patient_minutes, pca_minutes)
        if x_value is None:
            return ()
        ccc_summary = item.ccc_total_payment_per_patient_summary
        alerta_summary = item.alerta_available_per_patient_summary
        if ccc_summary is None or alerta_summary is None:
            return ()
        shared = dict(
            arrangement_id=item.arrangement_id,
            payment_group_id=group_id,
            payment_group_label=group_label,
            fixed_fee=item.fixed_fee,
            management_practitioner_share=item.management_practitioner_share,
            management_ccc_share=item.management_ccc_share,
            management_alerta_share=item.management_alerta_share,
            device_monitoring=item.device_monitoring,
            device_practitioner_share=(
                item.device_practitioner_share
                if item.device_monitoring == "On" else None
            ),
            device_ccc_share=(
                item.device_ccc_share if item.device_monitoring == "On" else None
            ),
            device_alerta_share=(
                item.device_alerta_share if item.device_monitoring == "On" else None
            ),
            session_count_mode=item.session_count_mode,
            session_duration_mode=item.session_duration_mode,
            mean_patient_session_minutes_per_patient_month=patient_minutes,
            mean_total_patient_session_minutes_per_pca_month=pca_minutes,
            mean_patients_served=mean_patients,
            random_seed=request.base_request.random_seed,
            submitted_trial_count=request.trials_per_scenario,
            is_benchmark=is_benchmark,
            product_factor_patient_minutes=patient_minutes,
            product_factor_pca_minutes=pca_minutes,
        )
        return (
            PcaPaymentArrangementScatterPoint(
                **shared,
                recipient="CCC total receipts.",
                y_value=ccc_summary.mean,
                x_value=x_value,
            ),
            PcaPaymentArrangementScatterPoint(
                **shared,
                recipient="Alerta available before costs.",
                y_value=alerta_summary.mean,
                x_value=x_value,
            ),
        )


def _x_value(
    choice: str,
    patient_minutes: Decimal | None,
    pca_minutes: Decimal | None,
) -> Decimal | None:
    if patient_minutes is None or pca_minutes is None:
        return None
    if choice == X_PATIENT_MINUTES:
        return patient_minutes
    if choice == X_PCA_MINUTES:
        return pca_minutes
    if choice == X_PRODUCT_OF_MEANS:
        return patient_minutes * pca_minutes
    return patient_minutes


def _decimal_token(value: Decimal) -> str:
    if value == Decimal(0):
        return "0"
    return format(value.normalize(), "f")


def _arrangement_sort_key(item: PcaPaymentArrangementResult) -> tuple:
    return (
        item.session_count_mode,
        item.session_duration_mode,
        item.device_monitoring,
        item.management_practitioner_share,
        item.management_ccc_share,
        item.device_practitioner_share,
        item.device_ccc_share,
        item.fixed_fee,
        item.arrangement_id,
    )
