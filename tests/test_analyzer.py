from analyzer import RiskAnalyzer
from models import Order


def test_normal_purchase():
    analyzer = RiskAnalyzer()
    order = Order(
        order_id="ORD-1",
        customer_id="C1",
        product_id="P1",
        quantity=1,
        purchase_limit=2,
        recent_attempts=0,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = analyzer.evaluate_risk(order)

    assert result.score == 0
    assert result.status == "NORMAL"
    assert result.review_required is False


def test_purchase_limit_violation_requires_review():
    analyzer = RiskAnalyzer()
    order = Order(
        order_id="ORD-2",
        customer_id="C2",
        product_id="P1",
        quantity=3,
        purchase_limit=2,
        recent_attempts=0,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = analyzer.evaluate_risk(order)

    assert result.score == 2.0
    assert result.status == "REVIEW_REQUIRED"
    assert result.review_required is True


def test_repeated_attempts_is_uncertain():
    analyzer = RiskAnalyzer()
    order = Order(
        order_id="ORD-3",
        customer_id="C3",
        product_id="P1",
        quantity=1,
        purchase_limit=2,
        recent_attempts=3,
        similar_order_count=0,
        checkout_seconds=20,
    )

    result = analyzer.evaluate_risk(order)

    assert result.score == 1.5
    assert result.status == "UNCERTAIN"
    assert result.review_required is True


def test_weighted_indicators_combine():
    analyzer = RiskAnalyzer()
    order = Order(
        order_id="ORD-4",
        customer_id="C4",
        product_id="P1",
        quantity=3,
        purchase_limit=2,
        recent_attempts=3,
        similar_order_count=2,
        checkout_seconds=4,
    )

    result = analyzer.evaluate_risk(order)

    assert result.score == 5.0
    assert result.status == "REVIEW_REQUIRED"
    assert len([i for i in result.indicators if i.triggered]) == 4
