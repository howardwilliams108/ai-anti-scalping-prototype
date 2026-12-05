from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Order:
    order_id: str
    customer_id: str
    product_id: str
    quantity: int
    purchase_limit: int
    recent_attempts: int = 0
    similar_order_count: int = 0
    checkout_seconds: Optional[float] = None


@dataclass
class RiskIndicator:
    name: str
    triggered: bool
    weight: float
    explanation: str


@dataclass
class RiskResult:
    order_id: str
    score: float
    status: str
    indicators: List[RiskIndicator]
    explanation: str
    review_required: bool
    policy_source_id: Optional[str] = None
    policy_source_title: Optional[str] = None
    policy_version: Optional[str] = None
    grounded: bool = True


@dataclass
class ReviewDecision:
    order_id: str
    action: str
    previous_status: str
    new_status: str
    comment: str = ""
    reviewer: str = "Authorized Reviewer"
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AuditRecord:
    order_id: str
    event: str
    status: str
    details: str
    timestamp: datetime = field(default_factory=datetime.now)
