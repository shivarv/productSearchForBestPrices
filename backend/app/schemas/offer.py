from decimal import Decimal

from pydantic import BaseModel


class Offer(BaseModel):
    """A normalized product offer returned by any PriceProvider."""

    source: str
    retailer: str | None = None
    title: str
    url: str | None = None
    image_url: str | None = None
    price: Decimal
    unit: str | None = None
    unit_price: Decimal | None = None

    @property
    def comparable_price(self) -> Decimal:
        return self.unit_price if self.unit_price is not None else self.price


class SearchResponse(BaseModel):
    query: str
    offers: list[Offer]
    errors: dict[str, str] = {}
