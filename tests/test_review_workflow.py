import pytest
from models import Order
from services import OrderService
from evaluate import run


def setup_review():
    service = OrderService()
    order = Order('O', 'C', 'GW-LAUNCH-BOX', 3, 2)
    return service, order, service.analyze_order(order)


def test_review_status_preserves_original():
    service, _, result = setup_review()
    service.review_order(result, 'REJECT')
    assert service.current_status('O') == 'REJECTED'
    assert result.status == 'REVIEW_REQUIRED' and result.score == 2


def test_duplicate_review_rejected():
    service, _, result = setup_review()
    service.review_order(result, 'ESCALATE')
    with pytest.raises(ValueError):
        service.review_order(result, 'APPROVE')
    assert service.current_status('O') == 'ESCALATED'


def test_duplicate_order_rejected():
    service, order, _ = setup_review()
    with pytest.raises(ValueError):
        service.analyze_order(order)


def test_correction_requires_reason():
    service, _, result = setup_review()
    with pytest.raises(ValueError):
        service.review_order(result, 'CORRECT')


def test_tampered_result_rejected():
    service, _, result = setup_review()
    result.score = 0
    with pytest.raises(ValueError):
        service.review_order(result, 'APPROVE')


def test_evaluation_scenarios():
    assert all(row['passed'] for row in run())
