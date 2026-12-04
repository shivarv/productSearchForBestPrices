import logging


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    # httpx logs full request URLs at INFO, which would expose API keys passed as
    # query params (e.g. SerpApi). Keep only its warnings/errors.
    logging.getLogger("httpx").setLevel(logging.WARNING)
