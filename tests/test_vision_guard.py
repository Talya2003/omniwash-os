"""Tests for pre-wash vision guards and post-fold reconciliation."""

from omniwash.stages.vision_guard import ObjectType, VisionGuard, VisionObject


def test_foreign_object_scan_requires_keys_extraction() -> None:
    scan = VisionGuard().scan_pre_wash(
        (
            VisionObject(ObjectType.KEYS, "key-001", 0.96),
            VisionObject(ObjectType.COIN, "coin-001", 0.91),
            VisionObject(ObjectType.GARMENT, "shirt-001", 0.99),
        )
    )

    assert scan.extraction_required is True
    assert len(scan.objects) == 2
    assert "keys" in scan.reason
    assert "coin" in scan.reason


def test_low_confidence_foreign_object_does_not_stop_cycle() -> None:
    scan = VisionGuard().scan_pre_wash((VisionObject(ObjectType.KEYS, "key-002", 0.45),))

    assert scan.extraction_required is False


def test_lost_sock_reconciliation_alert() -> None:
    incoming = (
        VisionObject(ObjectType.SOCK, "sock-blue-left", 0.98),
        VisionObject(ObjectType.SOCK, "sock-blue-right", 0.98),
        VisionObject(ObjectType.GARMENT, "shirt-001", 0.99),
    )
    folded = (
        VisionObject(ObjectType.SOCK, "sock-blue-left", 0.97),
        VisionObject(ObjectType.GARMENT, "shirt-001", 0.99),
    )

    result = VisionGuard().reconcile_post_fold(incoming, folded)

    assert result.missing_item_ids == ("sock-blue-right",)
    assert result.single_socks == ("sock-blue-right",)
    assert result.alert_required is True


def test_complete_reconciliation_has_no_alert() -> None:
    incoming = (
        VisionObject(ObjectType.SOCK, "sock-a", 0.98),
        VisionObject(ObjectType.SOCK, "sock-b", 0.98),
    )
    result = VisionGuard().reconcile_post_fold(incoming, incoming)

    assert result.alert_required is False
    assert result.missing_item_ids == ()
