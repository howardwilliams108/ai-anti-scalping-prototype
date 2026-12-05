"""Optional, read-only AI assistance using approved synthetic evidence."""
import json
from dataclasses import dataclass
from typing import Callable, Optional
from models import RiskResult


@dataclass(frozen=True)
class ReviewBrief:
    status: str
    text: str
    source: str


class AIReviewAssistant:
    def __init__(self, generate: Optional[Callable[[str], str]] = None):
        self.generate = generate

    def build_context(self, result: RiskResult) -> dict:
        return {
            'policy_source': result.policy_source_id,
            'policy_version': result.policy_version,
            'score': result.score,
            'status': result.status,
            'evidence': [
                {'id': i + 1, 'name': item.name, 'fact': item.explanation,
                 'weight': item.weight}
                for i, item in enumerate(x for x in result.indicators if x.triggered)
            ],
        }

    def build_prompt(self, context: dict) -> str:
        return ('Prioritize only the triggered evidence for a human reviewer. '
                'The supplied policy, score, status, and facts are authoritative synthetic inputs. '
                'Do not infer untriggered indicators or equate a flag with proven scalping. '
                'Return only a JSON array of integer evidence IDs, each exactly once, '
                'in the order you recommend reviewing them. Do not supply new facts, '
                'change scores, determine guilt, or make order decisions.\n'
                + json.dumps(context))

    def create_brief(self, result: RiskResult) -> ReviewBrief:
        if not result.grounded or not result.policy_source_id or not result.policy_version:
            return ReviewBrief('ABSTAINED', 'No approved policy evidence; human review required.', 'None')
        context = self.build_context(result)
        evidence = context['evidence']
        source = f"{context['policy_source']} v{context['policy_version']}"
        if not result.review_required or not evidence:
            return ReviewBrief('NOT_REQUIRED', 'No additional AI review brief is needed.', source)
        ids = [item['id'] for item in evidence]
        status = 'RULE_BASED'
        if self.generate is not None:
            try:
                raw = self.generate(self.build_prompt(context))
                selected = json.loads(raw)
                if (not isinstance(selected, list) or
                        any(type(x) is not int for x in selected) or
                        sorted(selected) != ids):
                    raise ValueError('Invalid evidence IDs')
                ids = selected
                status = 'AI_ASSISTED'
            except Exception:
                status = 'FALLBACK'
        # Render only verified local facts, never arbitrary model-generated prose.
        lines = [f"Policy: {source}. Score: {result.score:g}. Status: {result.status}."]
        for key in ids:
            item = evidence[key - 1]
            lines.append(f"- {item['name']} (+{item['weight']:g}): {item['fact']}")
        lines.append('These indicators are not proof of scalping. A reviewer decides the next action.')
        return ReviewBrief(status, '\n'.join(lines), source)
