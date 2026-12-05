"""Computer-vision quality guard and item reconciliation."""

from dataclasses import dataclass
from enum import Enum


class ObjectType(str, Enum):
    KEYS = "keys"
    COIN = "coin"
    TISSUE = "tissue"
    SOCK = "sock"
    GARMENT = "garment"


@dataclass(frozen=True, slots=True)
class VisionObject:
    object_type: ObjectType
    item_id: str
    confidence: float


@dataclass(frozen=True, slots=True)
class ForeignObjectAlert:
    objects: tuple[VisionObject, ...]
    extraction_required: bool
    reason: str


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    matched_item_ids: tuple[str, ...]
    missing_item_ids: tuple[str, ...]
    single_socks: tuple[str, ...]
    alert_required: bool


class VisionGuard:
    """Detect prohibited pocket objects and reconcile folded output items."""

    def scan_pre_wash(self, detected: tuple[VisionObject, ...]) -> ForeignObjectAlert:
        hazardous = tuple(
            item
            for item in detected
            if item.object_type in (ObjectType.KEYS, ObjectType.COIN, ObjectType.TISSUE)
            and item.confidence >= 0.60
        )
        if hazardous:
            names = ", ".join(sorted({item.object_type.value for item in hazardous}))
            return ForeignObjectAlert(
                hazardous,
                True,
                f"Foreign object extraction required: {names}",
            )
        return ForeignObjectAlert((), False, "No prohibited foreign objects detected")

    def reconcile_post_fold(
        self,
        incoming_items: tuple[VisionObject, ...],
        folded_items: tuple[VisionObject, ...],
    ) -> ReconciliationResult:
        incoming_ids = {item.item_id for item in incoming_items}
        folded_ids = {item.item_id for item in folded_items}
        matched = tuple(sorted(incoming_ids & folded_ids))
        missing = tuple(sorted(incoming_ids - folded_ids))

        sock_ids = {item.item_id for item in incoming_items if item.object_type is ObjectType.SOCK}
        folded_sock_ids = {
            item.item_id for item in folded_items if item.object_type is ObjectType.SOCK
        }
        single_socks = tuple(sorted(sock_ids - folded_sock_ids))

        return ReconciliationResult(
            matched_item_ids=matched,
            missing_item_ids=missing,
            single_socks=single_socks,
            alert_required=bool(missing or single_socks),
        )
