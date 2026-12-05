"""Predictive maintenance and consumables tracker tests."""

import pytest

from omniwash.core.maintenance import AlertSeverity, PredictiveMaintenance


def test_low_consumables_generate_warnings() -> None:
    maintenance = PredictiveMaintenance(
        detergent_percent=10.0,
        softener_percent=12.0,
        lint_filter_percent=100.0,
    )

    status = maintenance.evaluate()

    assert len(status.alerts) == 2
    assert all(alert.severity is AlertSeverity.WARNING for alert in status.alerts)


def test_critical_lint_filter_and_bearing_alerts() -> None:
    maintenance = PredictiveMaintenance(
        lint_filter_percent=8.0,
        drum_bearing_wear_percent=92.0,
    )

    status = maintenance.evaluate()

    assert len(status.alerts) == 2
    assert all(alert.severity is AlertSeverity.CRITICAL for alert in status.alerts)


def test_consumable_usage_and_bearing_cycle_are_bounded() -> None:
    maintenance = PredictiveMaintenance(detergent_percent=20.0)

    maintenance.consume(detergent_ml=250.0)
    maintenance.record_bearing_cycle(95.0)

    assert maintenance.detergent_percent == 17.5
    assert maintenance.drum_bearing_wear_percent == 95.0


def test_invalid_consumable_level_is_rejected() -> None:
    with pytest.raises(ValueError):
        PredictiveMaintenance(detergent_percent=-1.0)
