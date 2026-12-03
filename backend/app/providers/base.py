from abc import ABC, abstractmethod

from app.schemas.offer import Offer


class ProviderError(Exception):
    pass


class PriceProvider(ABC):
    """Every price source implements this. Keep providers stateless and side-effect free."""

    name: str

    @abstractmethod
    def search(self, query: str, zip_code: str | None = None, limit: int = 10) -> list[Offer]:
        """Return normalized offers for a free-text query."""
