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

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_STANDARD_DELIVERY_COST = 100
INTERNATIONAL_BASE_DELIVERY_COST = 150

CUSTOMER_DISCOUNT_RATES = {
    "regular": (0.05, 0.1),
    "vip": (0.1, 0.15),
    "staff": (0.15, 0.2),
}


def _calculate_items_subtotal(items):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_MIN_QUANTITY:
                    line = line - line * BULK_DISCOUNT_RATE
                total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNT_RATES.get(customer_type)
    if rates is not None:
        medium_rate, large_rate = rates
        if total > LARGE_ORDER_THRESHOLD:
            total = total - total * large_rate
        elif total > MEDIUM_ORDER_THRESHOLD:
            total = total - total * medium_rate
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_PROMO_RATE
    if promo_code == "SPRING":
        if total > SPRING_PROMO_THRESHOLD:
            total = total - SPRING_PROMO_DISCOUNT
    return total


def _calculate_delivery_cost(total, region):
    if region == "local":
        delivery = 0
    elif region == "national":
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY_COST
    else:
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = INTERNATIONAL_STANDARD_DELIVERY_COST
        else:
            delivery = INTERNATIONAL_BASE_DELIVERY_COST
    return delivery


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    delivery = _calculate_delivery_cost(total, region)
    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
