from legacy.pricing import calculate_order_total


def _item(price, quantity):
    return {"price": price, "quantity": quantity}


# 1. Поріг кількості для оптової знижки: BULK_MIN_QUANTITY = 10 (умова >= 10, знижка 5%)


def test_bulk_discount_below_threshold_9_no_discount():
    # 9 * 100 = 900 (< 10 -> без оптової знижки), regular > 500 (-5% -> 855), national > 800 (0)
    assert calculate_order_total([_item(100, 9)], "regular", None, "national") == 855.0


def test_bulk_discount_at_threshold_10_applies_5_percent():
    # 10 * 100 = 1000 (>= 10 -> -5% = 950), regular > 500 (-5% = 902.5), national > 800 (0)
    assert calculate_order_total([_item(100, 10)], "regular", None, "national") == 902.5


def test_bulk_discount_above_threshold_11_applies_5_percent():
    # 11 * 100 = 1100 (>= 10 -> -5% = 1045), regular > 1000 (-10% = 940.5), national > 800 (0)
    assert calculate_order_total([_item(100, 11)], "regular", None, "national") == 940.5


# 2. Поріг середнього замовлення: MEDIUM_ORDER_THRESHOLD = 500 (умова > 500)


def test_medium_order_threshold_500_not_exceeded_no_customer_discount():
    # 500 (не > 500 -> без знижки regular), delivery local = 0
    assert calculate_order_total([_item(500, 1)], "regular", None, "local") == 500.0


def test_medium_order_threshold_501_exceeded_applies_medium_discount():
    # 501 (> 500 -> regular -5% = 475.95), delivery local = 0
    assert calculate_order_total([_item(501, 1)], "regular", None, "local") == 475.95


def test_medium_order_threshold_499_below_threshold_no_customer_discount():
    # 499 (не > 500 -> без знижки regular), delivery local = 0
    assert calculate_order_total([_item(499, 1)], "regular", None, "local") == 499.0


# 3. Поріг великого замовлення: LARGE_ORDER_THRESHOLD = 1000 (умова > 1000)


def test_large_order_threshold_1000_not_exceeded_stays_at_medium_tier():
    # 1000 (не > 1000, але > 500 -> vip -10% = 900), delivery local = 0
    assert calculate_order_total([_item(1000, 1)], "vip", None, "local") == 900.0


def test_large_order_threshold_1001_exceeded_applies_large_tier():
    # 1001 (> 1000 -> vip -15% = 850.85), delivery local = 0
    assert calculate_order_total([_item(1001, 1)], "vip", None, "local") == 850.85


def test_large_order_threshold_999_below_threshold_stays_at_medium_tier():
    # 999 (не > 1000, але > 500 -> vip -10% = 899.1), delivery local = 0
    assert calculate_order_total([_item(999, 1)], "vip", None, "local") == 899.1


# 4. Поріг промокоду SPRING: SPRING_PROMO_THRESHOLD = 300 (умова > 300, знижка -50)


def test_spring_promo_at_threshold_300_no_discount():
    # 300 (не > 300 -> промокод SPRING не спрацьовує), delivery local = 0
    assert calculate_order_total([_item(300, 1)], "unknown", "SPRING", "local") == 300.0


def test_spring_promo_above_threshold_301_subtracts_50():
    # 301 (> 300 -> -50 = 251), delivery local = 0
    assert calculate_order_total([_item(301, 1)], "unknown", "SPRING", "local") == 251.0


def test_spring_promo_below_threshold_299_no_discount():
    # 299 (не > 300 -> промокод SPRING не спрацьовує), delivery local = 0
    assert calculate_order_total([_item(299, 1)], "unknown", "SPRING", "local") == 299.0


# 5. Поріг доставки: DELIVERY_DISCOUNT_THRESHOLD = 800 (умова > 800)


def test_delivery_threshold_800_national_charges_60():
    # 800 (не > 800 -> national доставка 60), разом 860
    assert calculate_order_total([_item(800, 1)], "unknown", None, "national") == 860.0


def test_delivery_threshold_801_national_free_delivery_0():
    # 801 (> 800 -> national доставка 0), разом 801
    assert calculate_order_total([_item(801, 1)], "unknown", None, "national") == 801.0


def test_delivery_threshold_799_national_charges_60():
    # 799 (не > 800 -> national доставка 60), разом 859
    assert calculate_order_total([_item(799, 1)], "unknown", None, "national") == 859.0


def test_delivery_threshold_800_unknown_region_charges_150():
    # 800 (не > 800 -> невідомий регіон як міжнародний: 150), разом 950
    assert calculate_order_total([_item(800, 1)], "unknown", None, "other") == 950.0


def test_delivery_threshold_801_unknown_region_charges_100():
    # 801 (> 800 -> невідомий регіон як міжнародний: 100), разом 901
    assert calculate_order_total([_item(801, 1)], "unknown", None, "other") == 901.0


def test_delivery_threshold_799_unknown_region_charges_150():
    # 799 (не > 800 -> невідомий регіон як міжнародний: 150), разом 949
    assert calculate_order_total([_item(799, 1)], "unknown", None, "other") == 949.0


# 6. Комбінації правил (знижка клієнта + промокод, вплив знижок на поріг доставки)


def test_customer_discount_plus_welcome_promo():
    # 600 -> regular -5% = 570 -> WELCOME -5% = 541.5, local = 0
    assert calculate_order_total([_item(600, 1)], "regular", "WELCOME", "local") == 541.5


def test_customer_discount_plus_spring_promo():
    # 600 -> regular -5% = 570 (> 300) -> SPRING -50 = 520, local = 0
    assert calculate_order_total([_item(600, 1)], "regular", "SPRING", "local") == 520.0


def test_discounts_push_subtotal_below_800_delivery_threshold():
    # 900 -> vip -10% = 810 -> WELCOME -5% = 769.5 (<= 800 -> national доставка 60) -> 829.5
    assert calculate_order_total([_item(900, 1)], "vip", "WELCOME", "national") == 829.5


def test_discounts_keep_subtotal_above_800_delivery_threshold():
    # 1000 -> vip -10% = 900 -> SPRING -50 = 850 (> 800 -> national доставка 0) -> 850.0
    assert calculate_order_total([_item(1000, 1)], "vip", "SPRING", "national") == 850.0


# 7. Окремі випадки: порожнє замовлення, невідомий тип клієнта, None як промокод


def test_empty_items_list_returns_delivery_only():
    # сума 0, national доставка 60 -> 60.0
    assert calculate_order_total([], "regular", None, "national") == 60.0


def test_unknown_customer_type_applies_no_discount():
    # 700, невідомий тип клієнта -> без знижки, local = 0 -> 700.0
    assert calculate_order_total([_item(700, 1)], "guest", None, "local") == 700.0


def test_none_promo_code_applies_no_promo():
    # 400, promo_code=None -> без промокоду, local = 0 -> 400.0
    assert calculate_order_total([_item(400, 1)], "regular", None, "local") == 400.0


def test_staff_medium_tier_600_applies_15_percent_discount():
    # 600 (> 500, <= 1000) -> staff -15% = 600 - 90 = 510.0, local = 0, promo = None
    assert calculate_order_total([_item(600, 1)], "staff", None, "local") == 510.0


def test_staff_large_tier_2000_applies_20_percent_discount():
    # 2000 (> 1000) -> staff -20% = 2000 - 400 = 1600.0, local = 0, promo = None
    assert calculate_order_total([_item(2000, 1)], "staff", None, "local") == 1600.0


def test_regular_large_tier_2000_applies_10_percent_discount():
    # 2000 (> 1000) -> regular -10% = 2000 - 200 = 1800.0, local = 0, promo = None
    assert calculate_order_total([_item(2000, 1)], "regular", None, "local") == 1800.0
