"""Kroger Products API (https://developer.kroger.com). Real per-store grocery prices.

TODO (Phase 2):
  - cache the OAuth token until it expires
  - resolve zip_code -> locationId via /v1/locations and cache it
  - map /v1/products response to Offer (items[0].price.regular / .promo, items[0].size)
"""

from app.providers.base import PriceProvider, ProviderError
from app.schemas.offer import Offer


class KrogerProvider(PriceProvider):
    name = "kroger"

    def __init__(self, client_id: str, client_secret: str) -> None:
        if not client_id or not client_secret:
            raise ProviderError("KROGER_CLIENT_ID / KROGER_CLIENT_SECRET are not set")
        self._client_id = client_id
        self._client_secret = client_secret

    def search(self, query: str, zip_code: str | None = None, limit: int = 10) -> list[Offer]:
        raise ProviderError("Kroger provider not implemented yet (Phase 2)")
