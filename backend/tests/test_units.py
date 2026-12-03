from decimal import Decimal as D

import pytest

from app.providers.units import unit_price


@pytest.mark.parametrize(
    ("title", "price", "unit", "per_unit"),
    [
        ("Chicken Breast, 3 lb", D("9.00"), "lb", D("3.0000")),
        ("Whole Milk 1/2 gal", D("2.50"), "gal", D("5.0000")),
        ("Organic Milk, 64 fl oz", D("4.00"), "gal", D("8.0000")),
        ("Ground beef 16 oz", D("5.00"), "lb", D("5.0000")),
        ("Large Eggs 12 ct", D("3.60"), "each", D("0.3000")),
    ],
)
def test_unit_price(title, price, unit, per_unit):
    assert unit_price(title, price) == (unit, per_unit)


def test_no_size_returns_none():
    assert unit_price("Fresh bananas", D("1.00")) == (None, None)
