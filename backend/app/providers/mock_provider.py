"""Deterministic fake grocery data so the app works with no API keys.

Prices wobble per day (seeded by query + date) and occasionally dip, so the
worker produces real-looking alerts during development.
"""

import hashlib
import random
from datetime import date
from decimal import Decimal

from app.providers.base import PriceProvider
from app.providers.units import unit_price
from app.schemas.offer import Offer

_CATALOG: dict[str, list[tuple[str, float]]] = {
    # keyword: [(title template, base price), ...]
    "beef": [("Ground Beef 80/20, 1 lb", 5.49), ("Ground Beef 85/15, 3 lb", 15.99),
             ("Beef Chuck Roast, 2.5 lb", 17.49), ("Ribeye Steak, 1 lb", 13.99)],
    "chicken": [("Boneless Skinless Chicken Breast, 3 lb", 11.97),
                ("Chicken Thighs Family Pack, 5 lb", 12.45),
                ("Whole Chicken, 4.5 lb", 8.95), ("Chicken Drumsticks, 2 lb", 4.38)],
    "milk": [("Whole Milk, 1 gal", 3.89), ("2% Reduced Fat Milk, 1/2 gal", 2.49),
             ("Organic Whole Milk, 64 fl oz", 5.79), ("Lactose Free Milk, 1/2 gal", 4.29)],
    "eggs": [("Large White Eggs, 12 ct", 3.29), ("Cage Free Brown Eggs, 18 ct", 5.99)],
}
_RETAILERS = ["Walmart", "Target", "Kroger", "Costco", "Whole Foods", "Aldi"]


class MockProvider(PriceProvider):
    name = "mock"

    def search(self, query: str, zip_code: str | None = None, limit: int = 10) -> list[Offer]:
        q = query.lower().strip()
        items = next((v for k, v in _CATALOG.items() if k in q or q in k), None)
        if items is not None:
            words = q.split()
            exact = [it for it in items if all(w in it[0].lower() for w in words)]
            items = exact or items
        else:
            items = [(f"{query.title()}, 1 ct", 4.99), (f"{query.title()} Value Pack, 3 ct", 12.49)]

        seed = int(hashlib.sha256(f"{q}|{zip_code}|{date.today()}".encode()).hexdigest(), 16)
        rng = random.Random(seed)
        sale_day = rng.random() < 0.2  # ~1 in 5 days has a sale

        offers: list[Offer] = []
        for title, base in items:
            for retailer in rng.sample(_RETAILERS, k=2):
                factor = rng.uniform(0.9, 1.12) * (rng.uniform(0.65, 0.8) if sale_day else 1)
                price = Decimal(str(round(base * factor, 2)))
                unit, per_unit = unit_price(title, price)
                offers.append(
                    Offer(
                        source=self.name,
                        retailer=retailer,
                        title=title,
                        url=f"https://example.com/{retailer.lower().replace(' ', '-')}/{q}",
                        price=price,
                        unit=unit,
                        unit_price=per_unit,
                    )
                )
        offers.sort(key=lambda o: o.comparable_price)
        return offers[:limit]
