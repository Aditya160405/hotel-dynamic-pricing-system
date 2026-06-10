from dataclasses import dataclass

from revenue_engine.config import PricingConfig


@dataclass(frozen=True)
class PriceRecommendation:
    rate: float
    reason: str


def recommend_rate(
    base_rate: float,
    predicted_occupancy: float,
    current_occupancy: float,
    competitor_rate: float | None,
    config: PricingConfig,
) -> PriceRecommendation:
    demand_pressure = (predicted_occupancy * 0.7) + (current_occupancy * 0.3)
    multiplier = 1.0
    reason = "Balanced demand"

    if demand_pressure >= config.sellout_threshold:
        multiplier = 1.35
        reason = "Very high expected demand"
    elif demand_pressure >= config.high_demand_threshold:
        multiplier = 1.19
        reason = "High expected demand"
    elif demand_pressure <= config.low_demand_threshold:
        multiplier = 0.9
        reason = "Soft expected demand"

    if competitor_rate:
        competitor_gap = competitor_rate / base_rate
        if competitor_gap >= 1.08 and demand_pressure >= config.high_demand_threshold:
            multiplier += 0.08
            reason += " with competitor support"
        elif competitor_gap <= 0.92:
            multiplier -= 0.05
            reason += " with lower competitor pricing"

    raw_rate = base_rate * multiplier
    guarded_rate = min(
        base_rate * config.max_rate_multiplier,
        max(base_rate * config.min_rate_multiplier, raw_rate),
    )

    max_up = base_rate * (1 + config.max_daily_move)
    max_down = base_rate * (1 - config.max_daily_move)
    final_rate = min(max_up, max(max_down, guarded_rate))

    return PriceRecommendation(rate=round(final_rate, 2), reason=reason)

