
from ai_agents_lab_common.services.order_service import (
    get_all_orders,
    get_order,
    get_customer_orders,
    cancel_order,
    update_order_status,
)


# Test 1: Get all orders
print("\n--- ALL ORDERS ---")
orders = get_all_orders()
print(f"Total orders: {len(orders)}")


# Test 2: Get one order
print("\n--- GET ORDER ---")
order = get_order("ORD-1001")
print(order)


# Test 3: Search customer orders
print("\n--- CUSTOMER ORDERS ---")
customer_orders = get_customer_orders("CUS-001")
print(customer_orders)


# Test 4: Update order status
print("\n--- UPDATE STATUS ---")
result = update_order_status(
    "ORD-1002",
    "shipped",
)
print(result)


# Test 5: Cancel order
print("\n--- CANCEL ORDER ---")
result = cancel_order("ORD-1004")
print(result)


# Test 6: Find a nonexistent order
print("\n--- INVALID ORDER ---")
print(get_order("ORD-9999"))
