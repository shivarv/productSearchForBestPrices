from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

from app.services.deal_detector import DealInput, DealReason, detect_deal

NOW = datetime(2026, 12, 3, tzinfo=timezone.utc)


def make(**overrides) -> DealInput:
    base = dict(
        best_price=D("4.00"),
        target_price=None,
        drop_percent=D("15"),
        recent_daily_bests=[],
        all_daily_bests=[],
        last_alerted_price=None,
        last_alerted_at=None,
        now=NOW,
        cooldown=timedelta(hours=24),
    )
    base.update(overrides)
    return DealInput(**base)


def test_no_history_no_target_is_not_a_deal():
    assert detect_deal(make()) is None


def test_target_hit():
    result = detect_deal(make(target_price=D("4.50")))
    assert result is not None and result.primary == DealReason.TARGET_HIT


def test_below_baseline_needs_enough_history():
    history = [D("5.00")] * 4
    assert detect_deal(make(recent_daily_bests=history, all_daily_bests=history)) is None


def test_below_baseline():
    history = [D("5.00")] * 6  # 15% below 5.00 = 4.25; 4.00 qualifies
    result = detect_deal(make(recent_daily_bests=history, all_daily_bests=history))
    assert result is not None and DealReason.BELOW_BASELINE in result.reasons


def test_small_drop_is_not_a_deal():
    history = [D("4.40")] * 6
    assert detect_deal(make(recent_daily_bests=history, all_daily_bests=history[:3])) is None


def test_all_time_low():
    history = [D("4.20"), D("4.50"), D("4.30"), D("4.40"), D("4.60"), D("4.25"), D("4.35")]
    result = detect_deal(make(best_price=D("4.10"), all_daily_bests=history))
    assert result is not None and result.reasons == [DealReason.ALL_TIME_LOW]


def test_cooldown_suppresses_same_price():
    result = detect_deal(
        make(target_price=D("5"), last_alerted_price=D("4.00"),
             last_alerted_at=NOW - timedelta(hours=2))
    )
    assert result is None


def test_cooldown_allows_much_lower_price():
    result = detect_deal(
        make(best_price=D("3.80"), target_price=D("5"), last_alerted_price=D("4.00"),
             last_alerted_at=NOW - timedelta(hours=2))
    )
    assert result is not None


def test_after_cooldown_alerts_again():
    result = detect_deal(
        make(target_price=D("5"), last_alerted_price=D("4.00"),
             last_alerted_at=NOW - timedelta(hours=30))
    )
    assert result is not None
