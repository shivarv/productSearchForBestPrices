from app.providers.mock_provider import MockProvider


def test_mock_returns_sorted_offers_with_unit_prices():
    offers = MockProvider().search("chicken", limit=5)
    assert 0 < len(offers) <= 5
    prices = [o.comparable_price for o in offers]
    assert prices == sorted(prices)
    assert all(o.unit == "lb" for o in offers)
