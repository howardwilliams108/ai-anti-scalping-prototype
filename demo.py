from models import Order
from services import OrderService


def print_result(result):
    print(f"\nOrder: {result.order_id}")
    print(f"Risk score: {result.score}")
    print(f"Status: {result.status}")
    print(result.explanation)

    print("\nIndicator breakdown:")
    for indicator in result.indicators:
        state = "TRIGGERED" if indicator.triggered else "not triggered"
        contribution = indicator.weight if indicator.triggered else 0
        print(
            f"- {indicator.name}: {state} "
            f"(+{contribution})"
        )


def main():
    service = OrderService()

    samples = [
        Order(
            order_id="ORD-001",
            customer_id="CUST-001",
            product_id="GW-LAUNCH-BOX",
            quantity=1,
            purchase_limit=2,
            recent_attempts=0,
            similar_order_count=0,
            checkout_seconds=20,
        ),
        Order(
            order_id="ORD-002",
            customer_id="CUST-002",
            product_id="GW-LAUNCH-BOX",
            quantity=3,
            purchase_limit=2,
            recent_attempts=3,
            similar_order_count=0,
            checkout_seconds=12,
        ),
        Order(
            order_id="ORD-003",
            customer_id="CUST-003",
            product_id="GW-LIMITED-BOOK",
            quantity=1,
            purchase_limit=1,
            recent_attempts=2,
            similar_order_count=2,
            checkout_seconds=4,
        ),
    ]

    for order in samples:
        result = service.analyze_order(order)
        print_result(result)

        if result.review_required:
            decision = service.review_order(
                result,
                action="APPROVE",
                comment="Synthetic demo review.",
            )
            print(f"Reviewer decision: {decision.new_status}")

        print("\nAudit history:")
        for record in service.get_audit_records(order.order_id):
            print(
                f"- {record.timestamp:%Y-%m-%d %H:%M:%S} "
                f"{record.event}: {record.status}"
            )
        print("-" * 60)


if __name__ == "__main__":
    main()
