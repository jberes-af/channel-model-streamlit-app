# path-file: src/interface_adapters/controllers/episodes/episodes_controller_dtos.py

from dataclasses import dataclass
from typing import Mapping

from src.domain.entities.device_entities import SensorTypeEnum

from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)
from src.interface_adapters.view_models.episodes.raw_episode_timeline_view_models import (
    RawEpisodeTimelineViewModel
)


@dataclass(frozen=True)
class RawEpisodesAttributes:
    diagnostics_by_sensor: dict[str, SensorDiagnosticsSummary]
    sensors_by_type: Mapping[SensorTypeEnum, list[str]]
    mattress_pad_ids: tuple[str, ...]
    multiple_mattress_pads: bool


@dataclass(frozen=True)
class MattressEpisodesControllerResult:
    mattress_pad_episode_analyses: tuple[AnalyzeMattressPadEpisodesResult, ...]
    episode_timelines_view_model: tuple[RawEpisodeTimelineViewModel, ...]
