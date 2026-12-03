# path_file: src/interface_adapters/view_models/trends/mattress_times_view_model.py

from dataclasses import dataclass


@dataclass(frozen=True)
class CandidateTimeClusterViewModel:
    time_text: str
    coverage_text: str


@dataclass(frozen=True)
class SensorCandidateTimesViewModel:
    gateway_id: str
    sensor_id: str
    timezone_label: str
    start_clusters: tuple[CandidateTimeClusterViewModel, ...]
    end_clusters: tuple[CandidateTimeClusterViewModel, ...]