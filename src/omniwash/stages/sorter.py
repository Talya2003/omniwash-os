"""Rule-based garment sorter with RFID and optical evidence."""

from .models import ColorFamily, FabricType, GarmentInput, SortLane, SortResult


class GarmentSorter:
    """Classify garments into machine-compatible sorting lanes."""

    def sort(self, garment: GarmentInput) -> SortResult:
        if not 0.0 <= garment.delicate_probability <= 1.0:
            raise ValueError("Delicate probability must be between 0 and 1")
        if not 0.0 <= garment.optical_confidence <= 1.0:
            raise ValueError("Optical confidence must be between 0 and 1")
        if garment.weight_kg < 0.0:
            raise ValueError("Garment weight cannot be negative")

        evidence_confidence = garment.optical_confidence
        if garment.rfid_tag:
            evidence_confidence = min(1.0, evidence_confidence + 0.05)

        if evidence_confidence < 0.55:
            return SortResult(
                garment.rfid_tag,
                SortLane.REVIEW,
                garment.delicate_probability >= 0.65,
                evidence_confidence,
                "Low optical confidence requires operator review",
            )

        if garment.fabric in (FabricType.WOOL, FabricType.SILK):
            lane = SortLane.WOOL if garment.fabric is FabricType.WOOL else SortLane.DELICATES
        elif garment.delicate_probability >= 0.65:
            lane = SortLane.DELICATES
        elif garment.color in (ColorFamily.WHITE, ColorFamily.LIGHT):
            lane = SortLane.WHITE_LIGHT
        elif garment.color in (ColorFamily.BLACK, ColorFamily.DARK):
            lane = SortLane.DARKS
        elif garment.color is ColorFamily.RED:
            lane = SortLane.COLORS
        else:
            lane = SortLane.REVIEW

        return SortResult(
            garment.rfid_tag,
            lane,
            garment.delicate_probability >= 0.65,
            evidence_confidence,
            f"Sorted by fabric={garment.fabric.value}, color={garment.color.value}",
        )
