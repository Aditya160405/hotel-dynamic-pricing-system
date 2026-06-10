from revenue_engine.config import DEFAULT_PRICING_CONFIG
from revenue_engine.pricing import recommend_rate


def test_high_demand_increases_rate():
    recommendation = recommend_rate(
        base_rate=150,
        predicted_occupancy=0.86,
        current_occupancy=0.78,
        competitor_rate=170,
        config=DEFAULT_PRICING_CONFIG,
    )

    assert recommendation.rate > 150
    assert "High" in recommendation.reason


def test_soft_demand_reduces_rate():
    recommendation = recommend_rate(
        base_rate=150,
        predicted_occupancy=0.31,
        current_occupancy=0.35,
        competitor_rate=140,
        config=DEFAULT_PRICING_CONFIG,
    )

    assert recommendation.rate < 150
    assert "Soft" in recommendation.reason


def test_daily_move_guardrail_limits_jump():
    recommendation = recommend_rate(
        base_rate=100,
        predicted_occupancy=0.98,
        current_occupancy=0.95,
        competitor_rate=140,
        config=DEFAULT_PRICING_CONFIG,
    )

    assert recommendation.rate == 118

