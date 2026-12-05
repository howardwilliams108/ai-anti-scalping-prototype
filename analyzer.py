from models import Order, RiskIndicator, RiskResult


class RiskAnalyzer:
    """
    Prototype-only risk analyzer.

    The weights and thresholds are synthetic examples for the course project.
    They are not Games Workshop production rules.
    """

    PURCHASE_LIMIT_WEIGHT = 2.0
    RAPID_ATTEMPTS_WEIGHT = 1.5
    SIMILAR_ORDERS_WEIGHT = 1.0
    FAST_CHECKOUT_WEIGHT = 0.5

    REVIEW_THRESHOLD = 2.0
    UNCERTAIN_THRESHOLD = 1.0

    def evaluate_risk(self, order: Order) -> RiskResult:
        indicators = [
            RiskIndicator(
                name="Purchase-limit violation",
                triggered=order.quantity > order.purchase_limit,
                weight=self.PURCHASE_LIMIT_WEIGHT,
                explanation=(
                    f"Requested quantity {order.quantity} exceeds "
                    f"the configured limit of {order.purchase_limit}."
                ),
            ),
            RiskIndicator(
                name="Repeated rapid attempts",
                triggered=order.recent_attempts >= 3,
                weight=self.RAPID_ATTEMPTS_WEIGHT,
                explanation=(
                    f"{order.recent_attempts} recent purchase attempts "
                    "were observed in the synthetic test window."
                ),
            ),
            RiskIndicator(
                name="Multiple similar orders",
                triggered=order.similar_order_count >= 2,
                weight=self.SIMILAR_ORDERS_WEIGHT,
                explanation=(
                    f"{order.similar_order_count} similar orders were observed "
                    "for this synthetic scenario."
                ),
            ),
            RiskIndicator(
                name="Unusual checkout speed",
                triggered=(
                    order.checkout_seconds is not None
                    and order.checkout_seconds < 5
                ),
                weight=self.FAST_CHECKOUT_WEIGHT,
                explanation=(
                    f"Checkout completed in {order.checkout_seconds:.1f} seconds."
                    if order.checkout_seconds is not None
                    else "No checkout-speed value was supplied."
                ),
            ),
        ]

        score = sum(i.weight for i in indicators if i.triggered)

        if score >= self.REVIEW_THRESHOLD:
            status = "REVIEW_REQUIRED"
            review_required = True
        elif score >= self.UNCERTAIN_THRESHOLD:
            status = "UNCERTAIN"
            review_required = True
        else:
            status = "NORMAL"
            review_required = False

        triggered = [i for i in indicators if i.triggered]

        if triggered:
            parts = [f"{i.name} (+{i.weight})" for i in triggered]
            explanation = "Triggered indicators: " + ", ".join(parts)
        else:
            explanation = "No configured risk indicators were triggered."

        return RiskResult(
            order_id=order.order_id,
            score=score,
            status=status,
            indicators=indicators,
            explanation=explanation,
            review_required=review_required,
        )
