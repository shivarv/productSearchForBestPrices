"""Google Shopping via SerpApi (https://serpapi.com/google-shopping-api).

Covers listings from Walmart, Target, Amazon, Instacart storefronts and more
without scraping Google directly. Requires SERPAPI_KEY.
"""

import re
from decimal import Decimal, InvalidOperation

import httpx

from app.providers.base import PriceProvider, ProviderError
from app.providers.units import unit_price
from app.schemas.offer import Offer

_ENDPOINT = "https://serpapi.com/search.json"


class SerpApiGoogleShoppingProvider(PriceProvider):
    name = "serpapi_google_shopping"

    def __init__(self, api_key: str, timeout: float = 15.0) -> None:
        if not api_key:
            raise ProviderError("SERPAPI_KEY is not set")
        self._api_key = api_key
        self._timeout = timeout

    def search(self, query: str, zip_code: str | None = None, limit: int = 10) -> list[Offer]:
        params = {"engine": "google_shopping", "q": query, "api_key": self._api_key, "gl": "us"}
        if zip_code:
            params["location"] = f"{zip_code}, United States"
        try:
            resp = httpx.get(_ENDPOINT, params=params, timeout=self._timeout)
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderError(f"SerpApi request failed: {exc}") from exc

        offers: list[Offer] = []
        for row in resp.json().get("shopping_results", [])[:limit]:
            price = _to_decimal(row.get("extracted_price") or row.get("price"))
            if price is None:
                continue
            title = row.get("title", "")
            unit, per_unit = unit_price(title, price)
            offers.append(
                Offer(
                    source=self.name,
                    retailer=row.get("source"),
                    title=title,
                    url=row.get("product_link") or row.get("link"),
                    image_url=row.get("thumbnail"),
                    price=price,
                    unit=unit,
                    unit_price=per_unit,
                )
            )
        return offers


def _to_decimal(value: object) -> Decimal | None:
    if value is None:
        return None
    cleaned = re.sub(r"[^\d.]", "", str(value))
    try:
        return Decimal(cleaned) if cleaned else None
    except InvalidOperation:
        return None
