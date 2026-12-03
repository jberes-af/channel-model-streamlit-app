# path-file: src/interface_adapters/presenters/shared_presenter.py

from collections.abc import Mapping
from datetime import datetime, UTC
from types import MappingProxyType

from src.application.services.calculations.time_dtos.time_enums import (
    TimeWindowTypes
)
from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics
)
from src.domain.entities.device_entities import SensorTypeEnum

TIMEZONE_LABEL_LOOKUP: Mapping[str, str] = MappingProxyType({
    "America/Chicago": "US Central",
    "America/Los_Angeles": "US Pacific",
    "America/New_York": "US Eastern",
})

SENSOR_TYPE_LABEL_LOOKUP: Mapping[SensorTypeEnum, str] = MappingProxyType({
    SensorTypeEnum.CHAIR_PAD: "Chair Pad",
    SensorTypeEnum.LARGE_FLOOR_MAT: "Floor Mat Large",
    SensorTypeEnum.SMALL_FLOOR_MAT: "Floor Mat Small",
    SensorTypeEnum.MATTRESS_PAD: "Mattress Pad",
    SensorTypeEnum.CALL_BUTTON: "Call Button",
})


def to_utc(value: datetime) -> datetime:
    if value.utcoffset() is None:
        raise ValueError("Timestamps must be timezone-aware.")
    return value.astimezone(UTC)


MEASURE_LABELS = {
    WindowIntervalMetrics.INTERVAL_COUNT: "Total Interval Count",
    WindowIntervalMetrics.RAW_ON_TO_OFF_COUNT: "ON→OFF Interval Count",
    WindowIntervalMetrics.RAW_OFF_TO_ON_GAP_COUNT: "OFF→ON Gap Count",
    WindowIntervalMetrics.RAW_OFF_TO_OFF_COUNT: "OFF→OFF Gap Count",
    WindowIntervalMetrics.RAW_ON_TO_ON_COUNT: "ON→ON Gap Count",
    WindowIntervalMetrics.RAW_INDETERMINATE_COUNT: "Indeterminate Count",
}


PERIOD_TYPE_BY_DAYS = {
    1: TimeWindowTypes.PREVIOUS_DAY,
    3: TimeWindowTypes.PREVIOUS_3_DAYS,
    7: TimeWindowTypes.PREVIOUS_7_DAYS,
    14: TimeWindowTypes.PREVIOUS_14_DAYS,
    30: TimeWindowTypes.PREVIOUS_30_DAYS,
    90: TimeWindowTypes.PREVIOUS_90_DAYS,
    180: TimeWindowTypes.PREVIOUS_180_DAYS,
}

DESCRIPTIVE_ROWS = (
    ("Contributing windows", "count"),
    ("Minimum", "minimum_value"),
    ("Maximum", "maximum_value"),
    ("Median", "median"),
    ("Mean", "mean"),
    ("Standard deviation", "standard_deviation"),
    ("Range", "range"),
)

COMPARISON_ROWS = (
    ("Contributing windows", "count_delta", "count_pct_change"),
    ("Minimum", "minimum_value_delta", "minimum_value_pct_change"),
    ("Maximum", "maximum_value_delta", "maximum_value_pct_change"),
    ("Median", "median_delta", "median_pct_change"),
    ("Mean", "mean_delta", "mean_pct_change"),
    (
        "Standard deviation",
        "standard_deviation_delta",
        "standard_deviation_pct_change",
    ),
)
