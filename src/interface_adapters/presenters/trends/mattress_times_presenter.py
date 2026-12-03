# path_file: src/interface_adapters/presenters/trends/mattress_times_presenter.py

from src.application.services.calculations.clustering.clustering_dtos import (
    CandidateTimeCluster,
)
from src.application.use_cases.analysis.mattress.start_end_times_dtos import (
    AnalyzeMattressPadStartEndTimesResult,
)
from src.interface_adapters.view_models.trends.mattress_times_view_model import (
    CandidateTimeClusterViewModel,
    SensorCandidateTimesViewModel,
)


class CandidateTimesPresenter:
    def present(
            self,
            result: AnalyzeMattressPadStartEndTimesResult,
    ) -> tuple[SensorCandidateTimesViewModel, ...]:
        return tuple(
            SensorCandidateTimesViewModel(
                gateway_id=sensor.gateway_id,
                sensor_id=sensor.sensor_id,
                timezone_label=sensor.timezone_name,
                start_clusters=_present_clusters(
                    sensor.start_clusters, sensor.analyzed_window_count
                ),
                end_clusters=_present_clusters(
                    sensor.end_clusters, sensor.analyzed_window_count
                ),
            )
            for sensor in result.sensors
        )


def _present_clusters(
        clusters: tuple[CandidateTimeCluster, ...],
        analyzed_window_count: int,
) -> tuple[CandidateTimeClusterViewModel, ...]:
    rows: list[CandidateTimeClusterViewModel] = []

    for cluster in clusters:
        center = cluster.center_local_time
        time_text = (
            center.strftime("%I:%M %p").lstrip("0")
            if center is not None
            else "No clear typical time"
        )
        rows.append(
            CandidateTimeClusterViewModel(
                time_text=time_text,
                coverage_text=(
                    f"{cluster.contributing_window_count:,} of "
                    f"{analyzed_window_count:,} windows"
                ),
            )
        )

    return tuple(rows)
