import pytest
from models import Order
from services import OrderService
from review_assistant import AIReviewAssistant


def result(product='GW-LAUNCH-BOX', quantity=3, attempts=3):
    return OrderService().analyze_order(Order('O1', 'PRIVATE-CUSTOMER', product, quantity, 2, attempts))


def test_context_minimized_and_grounded():
    assistant = AIReviewAssistant()
    context = assistant.build_context(result())
    assert context['policy_source'] == 'POLICY-001'
    assert context['policy_version'] == '1.0'
    assert 'PRIVATE-CUSTOMER' not in assistant.build_prompt(context)
    assert 'O1' not in context.values()
    assert len(context['evidence']) == 2


def test_valid_ai_order_preserves_decision_and_score():
    r = result()
    brief = AIReviewAssistant(lambda prompt: '[2, 1]').create_brief(r)
    assert brief.status == 'AI_ASSISTED'
    assert brief.text.index('Repeated rapid attempts') < brief.text.index('Purchase-limit violation')
    assert r.score == 3.5 and r.status == 'REVIEW_REQUIRED'
    assert r.review_required


@pytest.mark.parametrize('output', ['', '[99, 1]', '[1, 1]', '[1]', '[true, 2]', '{"decision":"APPROVE"}'])
def test_invalid_output_falls_back(output):
    brief = AIReviewAssistant(lambda prompt: output).create_brief(result())
    assert brief.status == 'FALLBACK'
    assert 'Purchase-limit violation' in brief.text
    assert 'Repeated rapid attempts' in brief.text


def test_api_failure_falls_back():
    def fail(prompt):
        raise RuntimeError('network failure')
    assert AIReviewAssistant(fail).create_brief(result()).status == 'FALLBACK'


def test_unknown_policy_abstains_without_call():
    def fail(prompt):
        pytest.fail('Must not contact model')
    assert AIReviewAssistant(fail).create_brief(result('UNKNOWN')).status == 'ABSTAINED'


def test_normal_order_skips_ai():
    def fail(prompt):
        pytest.fail('Must not contact model')
    assert AIReviewAssistant(fail).create_brief(result(quantity=1, attempts=0)).status == 'NOT_REQUIRED'


def test_offline_brief():
    assert AIReviewAssistant().create_brief(result()).status == 'RULE_BASED'
