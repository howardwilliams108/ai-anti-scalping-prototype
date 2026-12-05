import pytest

from models import Order
from services import OrderService


def suspicious_order():
    return Order(
        order_id="ORD-10",
        customer_id="C10",
        product_id="P10",
        quantity=3,
        purchase_limit=2,
        recent_attempts=3,
        similar_order_count=0,
        checkout_seconds=10,
    )


def test_invalid_order_rejected():
    service = OrderService()

    order = Order(
        order_id="",
        customer_id="C1",
        product_id="P1",
        quantity=1,
        purchase_limit=2,
    )

    with pytest.raises(ValueError):
        service.analyze_order(order)


def test_review_decision_recorded():
    service = OrderService()
    result = service.analyze_order(suspicious_order())

    decision = service.review_order(
        result,
        action="CORRECT",
        comment="Legitimate customer after review.",
    )

    assert decision.new_status == "CORRECTED"

    records = service.get_audit_records("ORD-10")
    assert len(records) == 3
    assert records[-1].event == "HUMAN_REVIEW"
    assert records[-1].status == "CORRECTED"


def test_normal_order_cannot_be_manually_reviewed():
    service = OrderService()

    normal = Order(
        order_id="ORD-11",
        customer_id="C11",
        product_id="GW-LAUNCH-BOX",
        quantity=1,
        purchase_limit=2,
        recent_attempts=0,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = service.analyze_order(normal)

    with pytest.raises(ValueError):
        service.review_order(result, action="REJECT")


def test_known_product_uses_policy_source():
    service = OrderService()
    order = Order(
        order_id="ORD-POLICY",
        customer_id="C12",
        product_id="GW-LAUNCH-BOX",
        quantity=3,
        purchase_limit=999,  # ignored in favor of approved synthetic policy
        recent_attempts=0,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = service.analyze_order(order)

    assert result.grounded is True
    assert result.policy_source_id == "POLICY-001"
    assert result.score == 2.0
    assert result.status == "REVIEW_REQUIRED"


def test_unknown_product_abstains_and_routes_to_review():
    service = OrderService()
    order = Order(
        order_id="ORD-UNKNOWN",
        customer_id="C13",
        product_id="UNKNOWN-PRODUCT",
        quantity=1,
        purchase_limit=1,
        recent_attempts=0,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = service.analyze_order(order)

    assert result.grounded is False
    assert result.status == "POLICY_REVIEW_REQUIRED"
    assert result.review_required is True
    assert "will not invent" in result.explanation
