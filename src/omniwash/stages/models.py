"""Typed models for sorting and pre-wash stages."""

from dataclasses import dataclass
from enum import Enum


class ColorFamily(str, Enum):
    WHITE = "white"
    LIGHT = "light"
    DARK = "dark"
    RED = "red"
    BLACK = "black"
    UNKNOWN = "unknown"


class FabricType(str, Enum):
    COTTON = "cotton"
    SYNTHETIC = "synthetic"
    WOOL = "wool"
    SILK = "silk"
    LINEN = "linen"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class StainType(str, Enum):
    NONE = "none"
    OIL = "oil"
    BLOOD = "blood"
    WINE = "wine"
    GRASS = "grass"
    GENERAL = "general"


class SortLane(str, Enum):
    DELICATES = "delicates"
    WHITE_LIGHT = "white-light"
    DARKS = "darks"
    COLORS = "colors"
    WOOL = "wool"
    REVIEW = "review"


@dataclass(frozen=True, slots=True)
class GarmentInput:
    """Sensor and RFID evidence describing one garment."""

    rfid_tag: str | None
    weight_kg: float
    fabric: FabricType
    color: ColorFamily
    delicate_probability: float
    optical_confidence: float
    stain: StainType = StainType.NONE
    stain_x_mm: float | None = None
    stain_y_mm: float | None = None


@dataclass(frozen=True, slots=True)
class SortResult:
    """Deterministic garment-routing decision."""

    rfid_tag: str | None
    lane: SortLane
    delicate: bool
    confidence: float
    reason: str


@dataclass(frozen=True, slots=True)
class JetTarget:
    """Targeted pre-treatment spray coordinate."""

    x_mm: float
    y_mm: float
    pressure_bar: float
    duration_seconds: float


@dataclass(frozen=True, slots=True)
class StainPlan:
    """Calculated dosing and jet path for stain pre-treatment."""

    stain: StainType
    detergent_ml: float
    stain_agent_ml: float
    water_ml: float
    temperature_c: float
    jet_targets: tuple[JetTarget, ...]
