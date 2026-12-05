"""Predictive maintenance and consumable tracking."""

from dataclasses import dataclass
from enum import Enum


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass(frozen=True, slots=True)
class MaintenanceAlert:
    component: str
    severity: AlertSeverity
    message: str
    remaining_percent: float


@dataclass(frozen=True, slots=True)
class FleetMaintenanceStatus:
    detergent_percent: float
    softener_percent: float
    lint_filter_percent: float
    drum_bearing_wear_percent: float
    alerts: tuple[MaintenanceAlert, ...]


class PredictiveMaintenance:
    """Track consumables and wear, producing actionable fleet alerts."""

    def __init__(
        self,
        *,
        detergent_percent: float = 100.0,
        softener_percent: float = 100.0,
        lint_filter_percent: float = 100.0,
        drum_bearing_wear_percent: float = 0.0,
    ) -> None:
        for name, value in (
            ("detergent", detergent_percent),
            ("softener", softener_percent),
            ("lint_filter", lint_filter_percent),
        ):
            if not 0.0 <= value <= 100.0:
                raise ValueError(f"{name} percentage must be between 0 and 100")
        if not 0.0 <= drum_bearing_wear_percent <= 100.0:
            raise ValueError("drum bearing wear must be between 0 and 100")

        self.detergent_percent = detergent_percent
        self.softener_percent = softener_percent
        self.lint_filter_percent = lint_filter_percent
        self.drum_bearing_wear_percent = drum_bearing_wear_percent

    def consume(self, *, detergent_ml: float, softener_ml: float = 0.0) -> None:
        if detergent_ml < 0.0 or softener_ml < 0.0:
            raise ValueError("Consumable usage cannot be negative")
        self.detergent_percent = max(0.0, self.detergent_percent - detergent_ml * 0.01)
        self.softener_percent = max(0.0, self.softener_percent - softener_ml * 0.01)

    def record_lint_filter_cleaning(self) -> None:
        self.lint_filter_percent = 100.0

    def record_bearing_cycle(self, wear_increment_percent: float = 0.05) -> None:
        if wear_increment_percent < 0.0:
            raise ValueError("Wear increment cannot be negative")
        self.drum_bearing_wear_percent = min(
            100.0,
            self.drum_bearing_wear_percent + wear_increment_percent,
        )

    def evaluate(self) -> FleetMaintenanceStatus:
        alerts: list[MaintenanceAlert] = []
        if self.detergent_percent <= 15.0:
            alerts.append(
                MaintenanceAlert(
                    "detergent",
                    AlertSeverity.CRITICAL
                    if self.detergent_percent <= 5.0
                    else AlertSeverity.WARNING,
                    "Detergent reserve below threshold",
                    self.detergent_percent,
                )
            )
        if self.softener_percent <= 15.0:
            alerts.append(
                MaintenanceAlert(
                    "softener",
                    AlertSeverity.CRITICAL
                    if self.softener_percent <= 5.0
                    else AlertSeverity.WARNING,
                    "Softener reserve below threshold",
                    self.softener_percent,
                )
            )
        if self.lint_filter_percent <= 20.0:
            alerts.append(
                MaintenanceAlert(
                    "lint_filter",
                    AlertSeverity.CRITICAL
                    if self.lint_filter_percent <= 10.0
                    else AlertSeverity.WARNING,
                    "Lint filter requires cleaning",
                    self.lint_filter_percent,
                )
            )
        if self.drum_bearing_wear_percent >= 70.0:
            alerts.append(
                MaintenanceAlert(
                    "drum_bearing",
                    AlertSeverity.CRITICAL
                    if self.drum_bearing_wear_percent >= 90.0
                    else AlertSeverity.WARNING,
                    "Predicted drum bearing service threshold reached",
                    100.0 - self.drum_bearing_wear_percent,
                )
            )

        return FleetMaintenanceStatus(
            detergent_percent=self.detergent_percent,
            softener_percent=self.softener_percent,
            lint_filter_percent=self.lint_filter_percent,
            drum_bearing_wear_percent=self.drum_bearing_wear_percent,
            alerts=tuple(alerts),
        )
