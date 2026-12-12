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
