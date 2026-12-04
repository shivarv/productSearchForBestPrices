from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://pricewatch:pricewatch@localhost:5432/pricewatch"
    demo_user_email: str = "you@example.com"
    cors_origins: str = "http://localhost:5173"
    enabled_providers: str = "mock"
    check_interval_minutes: int = 360
    alert_cooldown_hours: int = 24

    serpapi_key: str = ""
    kroger_client_id: str = ""
    kroger_client_secret: str = ""
    default_zip_code: str = ""

    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_use_tls: bool = False
    email_from: str = "PriceWatch <alerts@pricewatch.local>"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def provider_list(self) -> list[str]:
        return [p.strip() for p in self.enabled_providers.split(",") if p.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
