"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

DISCOUNT_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000
REGULAR_RATES = (0.05, 0.10)
VIP_RATES = (0.10, 0.15)
STAFF_RATES = (0.15, 0.20)

WELCOME_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT_AMOUNT = 50

DELIVERY_THRESHOLD = 800
NATIONAL_FEE = 60
INTERNATIONAL_FEE = 150
REDUCED_INTERNATIONAL_FEE = 100

PRICE_DECIMALS = 2


def _calculate_subtotal(items):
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
    if customer_type == "regular":
        standard_rate, large_rate = REGULAR_RATES
    elif customer_type == "vip":
        standard_rate, large_rate = VIP_RATES
    elif customer_type == "staff":
        standard_rate, large_rate = STAFF_RATES
    else:
        return total

    if total > LARGE_ORDER_THRESHOLD:
        rate = large_rate
    elif total > DISCOUNT_THRESHOLD:
        rate = standard_rate
    else:
        return total

    return total - total * rate


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_RATE
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total = total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_FEE
    if total > DELIVERY_THRESHOLD:
        return REDUCED_INTERNATIONAL_FEE
    return INTERNATIONAL_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_fee(total, region)

    if total < 0:
        total = 0
    return round(total, PRICE_DECIMALS)
