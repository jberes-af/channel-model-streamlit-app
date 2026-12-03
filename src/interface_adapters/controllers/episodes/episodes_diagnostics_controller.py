# path-file: src/interface_adapters/controllers/episodes/episodes_diagnostics_controller.py

from collections import defaultdict

from src.domain.entities.device_entities import SensorTypeEnum

# --- APPLICATION SERVICES

# --- APPLICATION USE CASES

from src.application.use_cases.startup.load_data_dtos import (
    SessionConfig,
    Dataset,
)
from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    RawEpisodeDiagnosticsResponse,
    SensorDiagnosticsSummary,
    BuildEpisodeDiagnosticsRequest,
    BuildEpisodeDiagnosticsResult,
)
from src.application.use_cases.episodes.diagnostics.build_episode_diagnostics_use_case import (
    BuildEpisodeDiagnosticsUseCase
)

# --- INTERFACE ADAPTERS

from src.interface_adapters.controllers.shared.episodes_controller_dtos import (
    RawEpisodesAttributes,
)
from src.interface_adapters.view_models.data_quality.data_quality_view_models import (
    DiagnosticsDataQualityGuiViewModel,
)
from src.interface_adapters.view_models.data_quality.zero_events_view_models import (
    ZeroEventCalendarViewModel,
)
from src.interface_adapters.presenters.data_quality.data_quality_presenter import (
    DiagnosticsDataQualityGuiPresenter
)
from src.interface_adapters.presenters.data_quality \
    .zero_events_calendar_presenter import (
    ZeroSensorEventsCalendarGuiPresenter
)


class EpisodesDiagnosticsController:

    def __init__(
            self,
            use_case: BuildEpisodeDiagnosticsUseCase,
            diagnostics_data_quality_presenter: DiagnosticsDataQualityGuiPresenter,
            zero_sensor_events_calendar_presenter: ZeroSensorEventsCalendarGuiPresenter,
    ):
        self._use_case = use_case
        self._data_quality_presenter = diagnostics_data_quality_presenter
        self._zero_events_calendar_presenter = zero_sensor_events_calendar_presenter

    def run_episodes_diagnostics_app(
            self,
            raw_dataset: Dataset,
            session_config: SessionConfig,
    ) -> tuple[
        BuildEpisodeDiagnosticsResult,
        RawEpisodesAttributes,
        DiagnosticsDataQualityGuiViewModel
    ]:

        diagnostics_request = BuildEpisodeDiagnosticsRequest(
            gateway_id=session_config.gateway_id,
            gateway_timezone=session_config.gateway_timezone,
            dataset=raw_dataset,
        )

        diagnostics_result: BuildEpisodeDiagnosticsResult = (
            self._run_episode_diagnostics_use_case(
                request=diagnostics_request,
                use_case=self._use_case,
            ))

        episode_attributes: RawEpisodesAttributes = (
            self._build_raw_episodes_attributes(
                gateway_id=session_config.gateway_id,
                episode_diagnostics_result=diagnostics_result,
            ))

        summaries: tuple[SensorDiagnosticsSummary, ...] = (
            diagnostics_result.sensor_diagnostics_summaries)

        diagnostic_responses: tuple[RawEpisodeDiagnosticsResponse, ...] = tuple(
            summary.diagnostics_response for summary in summaries
        )

        calendars: tuple[ZeroEventCalendarViewModel, ...] = tuple(
            self._zero_events_calendar_presenter.present(
                summary.diagnostics_response,
                requested_dates=tuple(
                    window.start_date_local
                    for window in summary.reporting_windows
                ),
            )
            for summary in summaries
        )

        diagnostics_vm: DiagnosticsDataQualityGuiViewModel = (
            self._data_quality_presenter.present(
                responses=diagnostic_responses,
                zero_events_calendars=calendars,
            )
        )

        return diagnostics_result, episode_attributes, diagnostics_vm

    @staticmethod
    def _run_episode_diagnostics_use_case(
            request: BuildEpisodeDiagnosticsRequest,
            use_case: BuildEpisodeDiagnosticsUseCase,
    ) -> BuildEpisodeDiagnosticsResult:
        result = use_case.execute(
            request=request,
        )
        for rejected in result.rejected_source_events:
            print(
                f"Rejected source event [{rejected.reason}] at "
                f"{rejected.source_record_locator}: {rejected.detail}"
            )
        return result

    def _build_raw_episodes_attributes(
            self,
            gateway_id: str,
            episode_diagnostics_result: BuildEpisodeDiagnosticsResult,
    ) -> RawEpisodesAttributes:

        diagnostics_by_sensor: dict[str, SensorDiagnosticsSummary] = (
            self._index_diagnostics(
                gateway_id,
                episode_diagnostics_result,
            )
        )

        sensors_by_type: defaultdict[SensorTypeEnum, list[str]] = defaultdict(list)
        for sensor_id in diagnostics_by_sensor:
            sensor_type = episode_diagnostics_result.sensor_by_type.get(sensor_id)
            if sensor_type is None:
                raise ValueError(f"Missing sensor type for diagnostics sensor {sensor_id!r}.")
            sensors_by_type[sensor_type].append(sensor_id)

        mattress_pad_ids = tuple(sensors_by_type.get(SensorTypeEnum.MATTRESS_PAD, ()))

        return RawEpisodesAttributes(
            diagnostics_by_sensor=diagnostics_by_sensor,
            sensors_by_type=dict(sensors_by_type),
            mattress_pad_ids=mattress_pad_ids,
            multiple_mattress_pads=len(mattress_pad_ids) > 1,
        )

    @staticmethod
    def _index_diagnostics(
            gateway_id: str,
            result: BuildEpisodeDiagnosticsResult,
    ) -> dict[str, SensorDiagnosticsSummary]:
        diagnostics_by_sensor: dict[str, SensorDiagnosticsSummary] = {}
        for summary in result.sensor_diagnostics_summaries:
            if summary.sensor_id in diagnostics_by_sensor:
                raise ValueError(
                    f"Duplicate diagnostics summaries for sensor {summary.sensor_id!r}."
                )
            if summary.gateway_id != gateway_id:
                raise ValueError(
                    f"Diagnostics for sensor {summary.sensor_id!r} belong to a different gateway."
                )
            diagnostics_by_sensor[summary.sensor_id] = summary
        return diagnostics_by_sensor
