import time

from models import Order
from services import OrderService


def run_benchmark():
    service = OrderService()

    total_orders = 100
    successful_orders = 0
    within_target = 0
    response_times = []

    for i in range(total_orders):
        order = Order(
            order_id=f"BENCH-{i}",
            customer_id=f"CUST-{i}",
            product_id="GW-LAUNCH-BOX",
            quantity=(i % 3) + 1,
            purchase_limit=2,
            recent_attempts=i % 5,
            similar_order_count=i % 4,
            checkout_seconds=20.0
        )

        start = time.perf_counter()

        try:
            result = service.analyze_order(order)

            elapsed = time.perf_counter() - start
            response_times.append(elapsed)

            successful_orders += 1

            if elapsed <= 2.0:
                within_target += 1

        except Exception as error:
            print(f"Order {i} failed: {type(error).__name__}")

    reliability = (successful_orders / total_orders) * 100
    response_rate = (within_target / total_orders) * 100

    print("\n--- Quality Attribute Results ---")
    print(f"Total orders: {total_orders}")
    print(f"Successful orders: {successful_orders}")
    print(f"Reliability: {reliability:.2f}%")
    print(f"Within 2 seconds: {response_rate:.2f}%")

    if response_times:
        average = sum(response_times) / len(response_times)

        print(f"Average response time: {average:.6f} seconds")
        print(f"Maximum response time: {max(response_times):.6f} seconds")

    print("\n--- Requirements Validation ---")
    print("NR-01:", "PASS" if response_rate >= 90 else "FAIL")
    print("NR-02:", "PASS" if reliability >= 99 else "FAIL")


if __name__ == "__main__":
    run_benchmark()