"""Kroger Products API (https://developer.kroger.com). Real per-store grocery prices.

Flow: client-credentials token (cached until expiry) -> nearest store for the zip
(cached per zip) -> product search at that store. Prices only exist per store, so a
zip is required; DEFAULT_ZIP_CODE is used when a search doesn't provide one.

Covers Kroger-family banners (Kroger, Ralphs, Fred Meyer, King Soopers, Harris Teeter,
Smith's, Fry's, QFC, ...). Zips with no store within the search radius return no offers.
"""

import logging
import threading
import time
from decimal import Decimal

import httpx

from app.providers.base import PriceProvider, ProviderError
from app.providers.units import unit_price
from app.schemas.offer import Offer

log = logging.getLogger(__name__)

_BASE = "https://api.kroger.com/v1"
_SITE = "https://www.kroger.com"
_SCOPE = "product.compact"
_RADIUS_MILES = 25


class KrogerProvider(PriceProvider):
    name = "kroger"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        default_zip: str = "",
        timeout: float = 15.0,
        client: httpx.Client | None = None,
    ) -> None:
        if not client_id or not client_secret:
            raise ProviderError("KROGER_CLIENT_ID / KROGER_CLIENT_SECRET are not set")
        self._auth = (client_id, client_secret)
        self._default_zip = default_zip.strip()
        self._http = client or httpx.Client(timeout=timeout)
        self._lock = threading.Lock()
        self._token: str | None = None
        self._token_expires_at = 0.0
        # zip -> (locationId, store display name) or None when no store nearby
        self._locations: dict[str, tuple[str, str] | None] = {}

    # --- public -------------------------------------------------------------

    def search(self, query: str, zip_code: str | None = None, limit: int = 10) -> list[Offer]:
        zip_code = (zip_code or self._default_zip).strip()
        if not zip_code:
            raise ProviderError("Kroger needs a zip code (set DEFAULT_ZIP_CODE or pass one)")
        term = query.strip()
        if len(term) < 3:
            return []  # Kroger rejects search terms shorter than 3 characters

        location = self._location_for(zip_code)
        if location is None:
            # Not a failure: Kroger simply doesn't operate there (e.g. New England).
            log.info("No Kroger-family store within %s miles of %s", _RADIUS_MILES, zip_code)
            return []
        location_id, store_name = location

        data = self._get(
            "/products",
            {
                "filter.term": term,
                "filter.locationId": location_id,
                "filter.limit": min(max(limit, 1), 50),
            },
        )
        offers: list[Offer] = []
        for product in data.get("data", []):
            offer = self._to_offer(product, store_name)
            if offer is not None:
                offers.append(offer)
        return offers

    # --- mapping ------------------------------------------------------------

    def _to_offer(self, product: dict, store_name: str) -> Offer | None:
        items = product.get("items") or []
        if not items:
            return None
        item = items[0]
        price_info = item.get("price") or {}
        regular = _money(price_info.get("regular"))
        promo = _money(price_info.get("promo"))
        price = promo if promo and (regular is None or promo < regular) else regular
        if price is None:
            return None  # not sold at this store / no price published

        description = product.get("description") or ""
        size = (item.get("size") or "").strip()
        title = f"{description}, {size}" if size and size.lower() not in description.lower() else description

        if (item.get("soldBy") or "").upper() == "WEIGHT":
            unit, per_unit = "lb", price  # weighted items are priced per pound
        else:
            unit, per_unit = unit_price(size or description, price)

        page = product.get("productPageURI")
        url = f"{_SITE}{page}" if page else f"{_SITE}/p/item/{product.get('productId', '')}"

        return Offer(
            source=self.name,
            retailer=store_name,
            title=title,
            url=url,
            image_url=_image(product),
            price=price,
            unit=unit,
            unit_price=per_unit,
        )

    # --- API plumbing -------------------------------------------------------

    def _location_for(self, zip_code: str) -> tuple[str, str] | None:
        with self._lock:
            if zip_code in self._locations:
                return self._locations[zip_code]
        data = self._get(
            "/locations",
            {
                "filter.zipCode.near": zip_code,
                "filter.radiusInMiles": _RADIUS_MILES,
                "filter.limit": 1,
            },
        )
        stores = data.get("data") or []
        result: tuple[str, str] | None = None
        if stores:
            store = stores[0]
            chain = (store.get("chain") or "Kroger").replace("_", " ").title()
            result = (store["locationId"], chain)
        with self._lock:
            self._locations[zip_code] = result
        return result

    def _get(self, path: str, params: dict) -> dict:
        headers = {"Authorization": f"Bearer {self._access_token()}", "Accept": "application/json"}
        try:
            resp = self._http.get(f"{_BASE}{path}", params=params, headers=headers)
            if resp.status_code == 401:  # token revoked early; refresh once
                self._token = None
                headers["Authorization"] = f"Bearer {self._access_token()}"
                resp = self._http.get(f"{_BASE}{path}", params=params, headers=headers)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ProviderError(
                f"Kroger {path} failed: HTTP {exc.response.status_code} {exc.response.text[:200]}"
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(f"Kroger {path} request failed: {exc}") from exc
        return resp.json()

    def _access_token(self) -> str:
        with self._lock:
            if self._token and time.time() < self._token_expires_at:
                return self._token
            try:
                resp = self._http.post(
                    f"{_BASE}/connect/oauth2/token",
                    data={"grant_type": "client_credentials", "scope": _SCOPE},
                    auth=self._auth,
                )
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise ProviderError(
                    f"Kroger auth failed: HTTP {exc.response.status_code} "
                    "(check KROGER_CLIENT_ID / KROGER_CLIENT_SECRET)"
                ) from exc
            except httpx.HTTPError as exc:
                raise ProviderError(f"Kroger auth request failed: {exc}") from exc
            body = resp.json()
            self._token = body["access_token"]
            # refresh a minute early to avoid using a token as it expires
            self._token_expires_at = time.time() + int(body.get("expires_in", 1800)) - 60
            return self._token


def _money(value: object) -> Decimal | None:
    if value in (None, "", 0):
        return None
    try:
        amount = Decimal(str(value))
    except ArithmeticError:
        return None
    return amount if amount > 0 else None


def _image(product: dict) -> str | None:
    images = product.get("images") or []
    preferred = next((i for i in images if i.get("featured")), None) or next(
        (i for i in images if i.get("perspective") == "front"), None
    )
    for image in [preferred, *images]:
        if not image:
            continue
        sizes = {s.get("size"): s.get("url") for s in image.get("sizes") or []}
        for size in ("medium", "large", "small", "thumbnail", "xlarge"):
            if sizes.get(size):
                return sizes[size]
    return None
