from typing import List
from copy import deepcopy
from models import Order, RiskResult, ReviewDecision, AuditRecord
from analyzer import RiskAnalyzer
from policy_repository import PolicyRepository


VALID_REVIEW_ACTIONS = {"APPROVE", "CORRECT", "REJECT", "ESCALATE"}


class OrderService:
    def __init__(self):
        self.analyzer = RiskAnalyzer()
        self.policy_repository = PolicyRepository()
        self.audit_log: List[AuditRecord] = []
        self.results = {}
        self.decisions = {}

    def validate_order(self, order: Order) -> None:
        if not order.order_id.strip():
            raise ValueError("order_id is required")
        if not order.customer_id.strip():
            raise ValueError("customer_id is required")
        if not order.product_id.strip():
            raise ValueError("product_id is required")
        if order.quantity <= 0:
            raise ValueError("quantity must be greater than 0")
        if order.purchase_limit <= 0:
            raise ValueError("purchase_limit must be greater than 0")
        if order.recent_attempts < 0 or order.similar_order_count < 0:
            raise ValueError("attempt/order counts cannot be negative")
        if order.checkout_seconds is not None and order.checkout_seconds < 0:
            raise ValueError("checkout_seconds cannot be negative")

    def analyze_order(self, order: Order) -> RiskResult:
        self.validate_order(order)
        if order.order_id in self.results:
            raise ValueError("Order ID already analyzed; use a new synthetic order ID.")

        self.audit_log.append(
            AuditRecord(
                order_id=order.order_id,
                event="ORDER_VALIDATED",
                status="VALIDATED",
                details="Order passed required-field validation.",
            )
        )

        policy = self.policy_repository.get_policy(order.product_id)

        if policy is None:
            result = RiskResult(
                order_id=order.order_id,
                score=0.0,
                status="POLICY_REVIEW_REQUIRED",
                indicators=[],
                explanation=(
                    "No approved synthetic policy source was found for this product. "
                    "The prototype will not invent a purchase limit; human review is required."
                ),
                review_required=True,
                grounded=False,
            )
            self.audit_log.append(
                AuditRecord(
                    order_id=order.order_id,
                    event="POLICY_LOOKUP",
                    status=result.status,
                    details="No approved policy source found; analysis abstained.",
                )
            )
            self.results[order.order_id] = deepcopy(result)
            return result

        # Ground the purchase-limit check in the approved synthetic policy source.
        grounded_order = Order(
            order_id=order.order_id,
            customer_id=order.customer_id,
            product_id=order.product_id,
            quantity=order.quantity,
            purchase_limit=policy.purchase_limit,
            recent_attempts=order.recent_attempts,
            similar_order_count=order.similar_order_count,
            checkout_seconds=order.checkout_seconds,
        )

        self.audit_log.append(
            AuditRecord(
                order_id=order.order_id,
                event="POLICY_LOOKUP",
                status="POLICY_FOUND",
                details=(
                    f"source={policy.source_id}; version={policy.version}; "
                    f"purchase_limit={policy.purchase_limit}"
                ),
            )
        )

        result = self.analyzer.evaluate_risk(grounded_order)
        result.policy_source_id = policy.source_id
        result.policy_source_title = policy.source_title
        result.policy_version = policy.version
        result.grounded = True

        self.audit_log.append(
            AuditRecord(
                order_id=order.order_id,
                event="RISK_ANALYZED",
                status=result.status,
                details=(
                    f"score={result.score}; {result.explanation}; "
                    f"policy_source={policy.source_id}"
                ),
            )
        )
        self.results[order.order_id] = deepcopy(result)
        return result

    def current_status(self, order_id):
        decision = self.decisions.get(order_id)
        return decision.new_status if decision else self.results[order_id].status

    def review_order(
        self,
        result: RiskResult,
        action: str,
        comment: str = "",
        reviewer: str = "Authorized Reviewer",
    ) -> ReviewDecision:
        action = action.upper().strip()

        if action not in VALID_REVIEW_ACTIONS:
            raise ValueError(
                f"action must be one of: {', '.join(sorted(VALID_REVIEW_ACTIONS))}"
            )

        if self.results.get(result.order_id) != result:
            raise ValueError("Review requires an original recorded analysis.")
        if result.order_id in self.decisions:
            raise ValueError("Review already recorded; escalation follow-up is outside this prototype.")
        if not reviewer.strip():
            raise ValueError("Reviewer name is required (simulated identity).")
        if action == "CORRECT" and not comment.strip():
            raise ValueError("A correction requires a reason.")
        if not result.review_required:
            raise ValueError("Normal orders do not require a human review action.")

        new_status_map = {
            "APPROVE": "APPROVED",
            "CORRECT": "CORRECTED",
            "REJECT": "REJECTED",
            "ESCALATE": "ESCALATED",
        }

        decision = ReviewDecision(
            order_id=result.order_id,
            action=action,
            previous_status=result.status,
            new_status=new_status_map[action],
            comment=comment,
            reviewer=reviewer,
        )

        self.audit_log.append(
            AuditRecord(
                order_id=result.order_id,
                event="HUMAN_REVIEW",
                status=decision.new_status,
                details=(
                    f"reviewer={reviewer}; action={action}; previous={decision.previous_status}; "
                    f"comment={comment or 'None'}"
                ),
            )
        )

        self.decisions[result.order_id] = decision
        return decision

    def get_audit_records(self, order_id: str):
        return [r for r in self.audit_log if r.order_id == order_id]
