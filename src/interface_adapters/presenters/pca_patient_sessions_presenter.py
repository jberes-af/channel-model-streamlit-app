# src/interface_adapters/presenters/pca_patient_sessions_presenter.py

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
    PatientMonthDetail,
)
from src.application.use_cases.pca.pca_analysis_use_case import (
    MAX_DETAIL_PATIENTS,
    MAX_DETAIL_SESSION_DURATIONS,
)
from src.interface_adapters.view_models.pca_patient_sessions_view_model import (
    ModeledCodeUnitViewModel,
    PatientSessionDetailViewModel,
    PcaPatientSessionsViewModel,
)

_CANONICAL_CODE_ORDER = ("98979", "98980", "98981")


class PcaPatientSessionsPresenter:
    def present(self, response: PcaAnalysisResponse) -> PcaPatientSessionsViewModel:
        patients = tuple(
            self._present_patient(patient)
            for patient in response.selected_trial_patients
        )
        return PcaPatientSessionsViewModel(
            selected_trial_number=response.selected_trial_number,
            patients=patients,
            detail_truncated=response.selected_trial_detail_truncated,
            patient_detail_limit=MAX_DETAIL_PATIENTS,
            session_duration_detail_limit=MAX_DETAIL_SESSION_DURATIONS,
        )

    @staticmethod
    def _present_patient(
        patient: PatientMonthDetail,
    ) -> PatientSessionDetailViewModel:
        positive_codes = {
            code: units
            for code, units in patient.code_units.items()
            if units > 0
        }
        ordered_codes = tuple(
            code for code in _CANONICAL_CODE_ORDER if code in positive_codes
        ) + tuple(sorted(set(positive_codes) - set(_CANONICAL_CODE_ORDER)))
        code_units = tuple(
            ModeledCodeUnitViewModel(code=code, units=positive_codes[code])
            for code in ordered_codes
        )
        combination_label = (
            " + ".join(ordered_codes) if ordered_codes else "No modeled code"
        )
        return PatientSessionDetailViewModel(
            patient=patient,
            modeled_code_units=code_units,
            code_combination_label=combination_label,
        )
