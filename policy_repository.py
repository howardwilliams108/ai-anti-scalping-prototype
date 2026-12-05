from dataclasses import dataclass
from typing import Dict, Optional


@dataclass(frozen=True)
class ProductPolicy:
    product_id: str
    purchase_limit: int
    source_id: str
    source_title: str
    version: str


class PolicyRepository:
    """Controlled synthetic policy source for the course prototype.

    This mirrors the Week 7 DocuBot lesson: decisions should be grounded in
    approved sources rather than invented when evidence is unavailable.
    """

    def __init__(self):
        self._policies: Dict[str, ProductPolicy] = {
            "GW-LAUNCH-BOX": ProductPolicy(
                product_id="GW-LAUNCH-BOX",
                purchase_limit=2,
                source_id="POLICY-001",
                source_title="Synthetic High-Demand Launch Box Purchase Policy",
                version="1.0",
            ),
            "GW-LIMITED-BOOK": ProductPolicy(
                product_id="GW-LIMITED-BOOK",
                purchase_limit=1,
                source_id="POLICY-002",
                source_title="Synthetic Limited Book Purchase Policy",
                version="1.0",
            ),
        }

    def get_policy(self, product_id: str) -> Optional[ProductPolicy]:
        return self._policies.get(product_id.strip().upper())
