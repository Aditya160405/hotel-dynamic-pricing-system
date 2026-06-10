from pydantic import BaseModel


class PricingConfig(BaseModel):
    min_rate_multiplier: float = 0.75
    max_rate_multiplier: float = 1.75
    max_daily_move: float = 0.18
    low_demand_threshold: float = 0.45
    high_demand_threshold: float = 0.75
    sellout_threshold: float = 0.9


DEFAULT_PRICING_CONFIG = PricingConfig()

