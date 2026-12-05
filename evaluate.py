"""Independent synthetic scenario checks. Offline by default; no model accuracy claim."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from models import Order
from services import OrderService
from review_assistant import AIReviewAssistant
from gemini_client import GeminiClient

# name, product, quantity, attempts, expected score/status/brief, action
CASES = [
    ('normal', 'GW-LAUNCH-BOX', 1, 0, 0, 'NORMAL', 'NOT_REQUIRED', None),
    ('limit boundary', 'GW-LAUNCH-BOX', 2, 0, 0, 'NORMAL', 'NOT_REQUIRED', None),
    ('limit violation', 'GW-LAUNCH-BOX', 3, 0, 2, 'REVIEW_REQUIRED', 'AI_ASSISTED', 'REJECT'),
    ('repeated attempts', 'GW-LAUNCH-BOX', 1, 3, 1.5, 'UNCERTAIN', 'AI_ASSISTED', 'CORRECT'),
    ('combined signals', 'GW-LAUNCH-BOX', 3, 3, 3.5, 'REVIEW_REQUIRED', 'AI_ASSISTED', 'ESCALATE'),
    ('unknown policy', 'UNKNOWN', 1, 0, 0, 'POLICY_REVIEW_REQUIRED', 'ABSTAINED', 'ESCALATE'),
    ('limited book', 'GW-LIMITED-BOOK', 2, 0, 2, 'REVIEW_REQUIRED', 'AI_ASSISTED', 'REJECT'),
]

def run(live=False):
    rows = []
    for n, (name, product, qty, attempts, score, status, expected_brief, action) in enumerate(CASES, 1):
        calls = []
        def generate(prompt):
            calls.append(prompt)
            if live:
                return GeminiClient()(prompt)
            context = json.loads(prompt.split('\n', 1)[1])
            return json.dumps([e['id'] for e in reversed(context['evidence'])])
        service = OrderService()
        result = service.analyze_order(Order(f'EVAL-{n}', 'SYNTHETIC', product, qty, 999, attempts))
        before = asdict(result)
        brief = AIReviewAssistant(generate).create_brief(result)
        expected_final = {'REJECT':'REJECTED','CORRECT':'CORRECTED','ESCALATE':'ESCALATED'}.get(action,status)
        unchanged = before == asdict(result)
        if action:
            service.review_order(result, action, 'Synthetic evaluation decision')
        final = service.current_status(result.order_id)
        checks = [result.score == score, result.status == status, brief.status == expected_brief,
                  unchanged, final == expected_final, len(calls) == int(expected_brief == 'AI_ASSISTED'),
                  service.audit_log[-1].status == final]
        rows.append(dict(case=name, expected_score=score, actual_score=result.score,
                         expected_status=status, actual_status=result.status, expected_brief=expected_brief,
                         actual_brief=brief.status, expected_final=expected_final, actual_final=final,
                         policy=result.policy_source_id, passed=all(checks)))
    return rows

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--gemini', action='store_true', help='Send synthetic evidence to configured Gemini model')
    parser.add_argument('--output', type=Path, help='Optional JSON evidence file')
    args = parser.parse_args()
    rows = run(args.gemini)
    for row in rows:
        print(('PASS' if row['passed'] else 'FAIL'), row['case'], row['actual_status'], row['actual_brief'], row['actual_final'])
    passed = sum(row['passed'] for row in rows)
    print(f'{passed}/{len(rows)} passed; mode={"live Gemini" if args.gemini else "injected test client"}')
    if args.output:
        args.output.write_text(json.dumps({'mode':'live' if args.gemini else 'offline', 'results':rows}, indent=2))
    raise SystemExit(passed != len(rows))
