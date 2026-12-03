"""Pure deal-detection rules (no DB, no I/O) — see PLAN.md §5."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from statistics import median

BASELINE_MIN_DAYS = 5
ALL_TIME_LOW_MIN_DAYS = 7
REALERT_IMPROVEMENT = Decimal("0.02")  # re-alert during cooldown only if 2% lower


class DealReason(StrEnum):
    TARGET_HIT = "TARGET_HIT"
    BELOW_BASELINE = "BELOW_BASELINE"
    ALL_TIME_LOW = "ALL_TIME_LOW"


@dataclass(frozen=True)
class DealInput:
    best_price: Decimal
    target_price: Decimal | None
    drop_percent: Decimal
    recent_daily_bests: list[Decimal]  # last ~30 days, excluding the current check
    all_daily_bests: list[Decimal]  # full history, excluding the current check
    last_alerted_price: Decimal | None
    last_alerted_at: datetime | None
    now: datetime
    cooldown: timedelta


@dataclass(frozen=True)
class DealResult:
    reasons: list[DealReason]
    baseline: Decimal | None
    previous_low: Decimal | None

    @property
    def primary(self) -> DealReason:
        return self.reasons[0]


def detect_deal(inp: DealInput) -> DealResult | None:
    reasons: list[DealReason] = []
    best = inp.best_price

    baseline = (
        Decimal(median(inp.recent_daily_bests))
        if len(inp.recent_daily_bests) >= BASELINE_MIN_DAYS
        else None
    )
    previous_low = (
        min(inp.all_daily_bests) if len(inp.all_daily_bests) >= ALL_TIME_LOW_MIN_DAYS else None
    )

    if inp.target_price is not None and best <= inp.target_price:
        reasons.append(DealReason.TARGET_HIT)
    if previous_low is not None and best < previous_low:
        reasons.append(DealReason.ALL_TIME_LOW)
    if baseline is not None and best <= baseline * (1 - inp.drop_percent / 100):
        reasons.append(DealReason.BELOW_BASELINE)

    if not reasons or _suppressed(inp):
        return None
    return DealResult(reasons=reasons, baseline=baseline, previous_low=previous_low)


def _suppressed(inp: DealInput) -> bool:
    if inp.last_alerted_at is None or inp.last_alerted_price is None:
        return False
    in_cooldown = inp.now - inp.last_alerted_at < inp.cooldown
    much_lower = inp.best_price <= inp.last_alerted_price * (1 - REALERT_IMPROVEMENT)
    return in_cooldown and not much_lower
