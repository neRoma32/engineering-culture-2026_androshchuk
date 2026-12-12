"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

DISCOUNT_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000
REGULAR_RATE = 0.05
REGULAR_LARGE_RATE = 0.10
VIP_RATE = 0.10
VIP_LARGE_RATE = 0.15
STAFF_RATE = 0.15
STAFF_LARGE_RATE = 0.20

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


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_subtotal(items)

    if customer_type == "regular":
        if total > LARGE_ORDER_THRESHOLD:
            total = total - total * REGULAR_LARGE_RATE
        elif total > DISCOUNT_THRESHOLD:
            total = total - total * REGULAR_RATE
    elif customer_type == "vip":
        if total > LARGE_ORDER_THRESHOLD:
            total = total - total * VIP_LARGE_RATE
        elif total > DISCOUNT_THRESHOLD:
            total = total - total * VIP_RATE
    elif customer_type == "staff":
        if total > LARGE_ORDER_THRESHOLD:
            total = total - total * STAFF_LARGE_RATE
        elif total > DISCOUNT_THRESHOLD:
            total = total - total * STAFF_RATE

    if promo_code == "WELCOME":
        total = total - total * WELCOME_RATE
    if promo_code == "SPRING":
        if total > SPRING_THRESHOLD:
            total = total - SPRING_DISCOUNT_AMOUNT

    if region == "local":
        delivery = 0
    elif region == "national":
        if total > DELIVERY_THRESHOLD:
            delivery = 0
        else:
            delivery = NATIONAL_FEE
    else:
        if total > DELIVERY_THRESHOLD:
            delivery = REDUCED_INTERNATIONAL_FEE
        else:
            delivery = INTERNATIONAL_FEE

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, PRICE_DECIMALS)
