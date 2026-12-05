"""Validation tests for invalid hardware configuration."""

from pathlib import Path

import pytest

from omniwash.core import load_hardware_config


def test_invalid_profile_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "hardware.yaml"
    path.write_text("active_profile: cloud\nsimulation: {}\n", encoding="utf-8")

    with pytest.raises(ValueError, match="active_profile"):
        load_hardware_config(path)


def test_missing_profile_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "hardware.yaml"
    path.write_text("active_profile: hardware\nsimulation: {}\n", encoding="utf-8")

    with pytest.raises(TypeError, match="Missing hardware"):
        load_hardware_config(path)
