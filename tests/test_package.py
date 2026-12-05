"""Baseline package test."""

from omniwash import __version__


def test_package_version() -> None:
    assert __version__ == "3.0.0"
