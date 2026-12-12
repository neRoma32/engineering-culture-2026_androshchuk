import pytest

from legacy.pricing import calculate_order_total


@pytest.mark.parametrize(("region", "expected"), [("local", 0), ("national", 60)])
def test_empty_order_only_costs_delivery(region, expected):
    assert calculate_order_total([], "regular", None, region) == expected


@pytest.mark.parametrize("quantity", [0, -1])
def test_nonpositive_quantity_is_ignored(quantity):
    items = [{"price": 20, "quantity": 1}, {"price": 5, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == 20


@pytest.mark.parametrize("price", [0, -5])
def test_nonpositive_price_is_ignored(price):
    items = [{"price": price, "quantity": 2}, {"price": 20, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 20


def test_one_item_costs_its_unit_price():
    items = [{"price": 25, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 25


@pytest.mark.parametrize(("quantity", "expected"), [(9, 90), (10, 95), (11, 104.5)])
def test_bulk_discount_starts_at_ten_units(quantity, expected):
    items = [{"price": 10, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == expected


def test_bulk_discount_applies_only_to_the_qualifying_line():
    items = [{"price": 10, "quantity": 10}, {"price": 20, "quantity": 2}]
    # Знижка 5% діє лише на першу позицію. Разом 95 + 40.
    assert calculate_order_total(items, "regular", None, "local") == 135


def test_quantities_from_different_lines_do_not_combine_for_bulk_discount():
    items = [{"price": 10, "quantity": 6}, {"price": 20, "quantity": 4}]
    assert calculate_order_total(items, "regular", None, "local") == 140


# До 500 включно знижки немає. Понад 1000 діє вища ставка замість нижчої.
@pytest.mark.parametrize(
    ("customer", "subtotal", "expected"),
    [
        ("regular", 499, 499),
        ("regular", 500, 500),
        ("regular", 501, 475.95),
        ("regular", 999, 949.05),
        ("regular", 1000, 950),
        ("regular", 1001, 900.90),
        ("vip", 499, 499),
        ("vip", 500, 500),
        ("vip", 501, 450.90),
        ("vip", 999, 899.10),
        ("vip", 1000, 900),
        ("vip", 1001, 850.85),
        ("staff", 499, 499),
        ("staff", 500, 500),
        ("staff", 501, 425.85),
        ("staff", 999, 849.15),
        ("staff", 1000, 850),
        ("staff", 1001, 800.80),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount_thresholds(customer, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, customer, None, "local") == expected


def test_customer_discount_uses_the_sum_of_all_lines():
    items = [{"price": 400, "quantity": 1}, {"price": 200, "quantity": 1}]
    # Кожна позиція дешевша за 500, але на суму 600 діє знижка VIP 10%.
    assert calculate_order_total(items, "vip", None, "local") == 540


def test_bulk_discount_can_remove_eligibility_for_customer_discount():
    items = [{"price": 52, "quantity": 10}]
    # Після оптової знижки лишається 520 − 26 = 494, тобто менше за 500.
    assert calculate_order_total(items, "staff", None, "local") == 494


@pytest.mark.parametrize(
    ("amount", "promo", "expected"),
    [
        (100, "WELCOME", 95),
        (299, "SPRING", 299),
        (300, "SPRING", 300),
        (301, "SPRING", 251),
        (400, "UNKNOWN", 400),
    ],
)
def test_promo_code_rules(amount, promo, expected):
    items = [{"price": amount, "quantity": 1}]
    assert calculate_order_total(items, "regular", promo, "local") == expected


@pytest.mark.parametrize(("promo", "expected"), [("WELCOME", 513), ("SPRING", 490)])
def test_promo_is_applied_after_customer_discount(promo, expected):
    items = [{"price": 600, "quantity": 1}]
    # VIP залишає 540. WELCOME віднімає 27, а SPRING віднімає 50.
    assert calculate_order_total(items, "vip", promo, "local") == expected
