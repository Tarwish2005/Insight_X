from typing import List, Dict, Optional, Union, Literal
from pydantic import BaseModel, Field

IntentType = Literal[
    "descriptive",
    "comparison",
    "temporal",
    "segmentation",
    "correlation",
    "risk_analysis"
]

MetricType = Literal[
    "transaction_volume",
    "average_transaction_amount",
    "failure_rate",
    "fraud_flag_rate"
]

DimensionType = Literal[
    "transaction_type",
    "merchant_category",
    "device_type",
    "network_type",
    "sender_age_group",
    "receiver_age_group",
    "sender_state",
    "sender_bank",
    "receiver_bank",
    "hour_of_day",
    "day_of_week",
    "is_weekend"
]

class RangeFilter(BaseModel):
    between: List[int] = Field(
        ..., description="Inclusive numeric range [start, end]"
    )

FilterValue = Union[
    str,
    int,
    List[str],
    List[int],
    RangeFilter
]

class OrderBy(BaseModel):
    metric: MetricType
    direction: Literal["asc", "desc"]

class QueryPlan(BaseModel):
    intent: IntentType
    metric: Optional[MetricType] = None
    dimensions: List[DimensionType] = []
    filters: Dict[str, FilterValue] = {}
    order_by: Optional[OrderBy] = None
    limit: Optional[int] = None
    unsupported: bool = False
    reason: Optional[str] = None