# src/interface_adapters/view_models/pca_patient_sessions_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import PatientMonthDetail


@dataclass(frozen=True)
class ModeledCodeUnitViewModel:
    code: str
    units: Decimal


@dataclass(frozen=True)
class PatientSessionDetailViewModel:
    patient: PatientMonthDetail
    modeled_code_units: tuple[ModeledCodeUnitViewModel, ...]
    code_combination_label: str

    @property
    def session_duration_detail_complete(self) -> bool:
        return len(self.patient.session_minutes) == self.patient.session_count


@dataclass(frozen=True)
class PcaPatientSessionsViewModel:
    selected_trial_number: int | None
    patients: tuple[PatientSessionDetailViewModel, ...]
    detail_truncated: bool
    patient_detail_limit: int
    session_duration_detail_limit: int


@dataclass(frozen=True)
class PatientOverviewScatterChartViewModel:
    selected_trial_number: int
    patients: tuple[PatientSessionDetailViewModel, ...]


@dataclass(frozen=True)
class SessionDurationStackedBarChartViewModel:
    selected_trial_number: int
    patients: tuple[PatientSessionDetailViewModel, ...]
