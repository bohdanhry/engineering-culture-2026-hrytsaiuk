"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

MEDIUM_ORDER_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000

WELCOME_PROMO_RATE = 0.05
SPRING_PROMO_THRESHOLD = 300
SPRING_PROMO_DISCOUNT = 50

DELIVERY_DISCOUNT_THRESHOLD = 800
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_DELIVERY_COST_ABOVE_THRESHOLD = 100
INTERNATIONAL_DELIVERY_COST_BELOW_THRESHOLD = 150

# Кортеж (знижка для суми понад 500, знижка для суми понад 1000)
CUSTOMER_DISCOUNT_RATES: dict[str, tuple[float, float]] = {
    "regular": (0.05, 0.1),
    "vip": (0.1, 0.15),
    "staff": (0.15, 0.2),
}


def _calculate_items_subtotal(items) -> float:
    total = 0
    for item in items:
        if item["quantity"] <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_MIN_QUANTITY:
            line = line - line * BULK_DISCOUNT_RATE
        total = total + line
    return total


def _apply_customer_discount(total: float, customer_type: str) -> float:
    rates = CUSTOMER_DISCOUNT_RATES.get(customer_type)
    if rates is None:
        return total
    medium_rate, large_rate = rates
    if total > LARGE_ORDER_THRESHOLD:
        return total - total * large_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo_code(total: float, promo_code: str) -> float:
    if promo_code == "WELCOME":
        total = total - total * WELCOME_PROMO_RATE
    if promo_code == "SPRING" and total > SPRING_PROMO_THRESHOLD:
        total = total - SPRING_PROMO_DISCOUNT
    return total


def _calculate_delivery_cost(total: float, region: str) -> int:
    if region == "local":
        return 0
    if region == "national":
        if total > DELIVERY_DISCOUNT_THRESHOLD:
            return 0
        return NATIONAL_DELIVERY_COST
    if total > DELIVERY_DISCOUNT_THRESHOLD:
        return INTERNATIONAL_DELIVERY_COST_ABOVE_THRESHOLD
    return INTERNATIONAL_DELIVERY_COST_BELOW_THRESHOLD


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    delivery = _calculate_delivery_cost(total, region)
    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
