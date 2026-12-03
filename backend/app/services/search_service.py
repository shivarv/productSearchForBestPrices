import logging

from app.providers.base import PriceProvider, ProviderError
from app.schemas.offer import Offer, SearchResponse

log = logging.getLogger(__name__)


class SearchService:
    def __init__(self, providers: dict[str, PriceProvider]) -> None:
        self._providers = providers

    def search(
        self,
        query: str,
        zip_code: str | None = None,
        sources: list[str] | None = None,
        limit_per_source: int = 10,
    ) -> SearchResponse:
        selected = {
            name: p for name, p in self._providers.items() if not sources or name in sources
        }
        offers: list[Offer] = []
        errors: dict[str, str] = {}
        # TODO: run providers concurrently once there are several real ones.
        for name, provider in selected.items():
            try:
                offers.extend(provider.search(query, zip_code=zip_code, limit=limit_per_source))
            except ProviderError as exc:
                log.warning("Provider %s failed for %r: %s", name, query, exc)
                errors[name] = str(exc)
        offers.sort(key=lambda o: o.comparable_price)
        return SearchResponse(query=query, offers=offers, errors=errors)
