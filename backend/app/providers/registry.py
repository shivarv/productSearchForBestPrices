import logging

from app.core.config import Settings
from app.providers.base import PriceProvider, ProviderError
from app.providers.kroger_provider import KrogerProvider
from app.providers.mock_provider import MockProvider
from app.providers.serpapi_provider import SerpApiGoogleShoppingProvider

log = logging.getLogger(__name__)


def build_providers(settings: Settings) -> dict[str, PriceProvider]:
    """Instantiate enabled providers; skip (and log) any that are misconfigured."""
    factories = {
        "mock": lambda: MockProvider(),
        "serpapi_google_shopping": lambda: SerpApiGoogleShoppingProvider(settings.serpapi_key),
        "kroger": lambda: KrogerProvider(
            settings.kroger_client_id, settings.kroger_client_secret, settings.default_zip_code
        ),
    }
    providers: dict[str, PriceProvider] = {}
    for name in settings.provider_list:
        factory = factories.get(name)
        if factory is None:
            log.warning("Unknown provider %r in ENABLED_PROVIDERS", name)
            continue
        try:
            providers[name] = factory()
        except ProviderError as exc:
            log.warning("Provider %s disabled: %s", name, exc)
    if not providers:
        log.warning("No providers available; falling back to mock")
        providers["mock"] = MockProvider()
    return providers
