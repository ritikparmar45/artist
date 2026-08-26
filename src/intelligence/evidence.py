"""
Evidence builder and evidence strength evaluator.
"""

from typing import Dict, Any, List
from src.utils.json_utils import EvidenceItem

class EvidenceBuilder:
    def create_evidence(
        self,
        capability: str,
        source_file: str,
        media_type: str,
        observation: str,
        location: str = "N/A",
        evidence_strength: str = "moderate"
    ) -> EvidenceItem:
        return EvidenceItem(
            capability=capability,
            source_file=source_file,
            media_type=media_type,
            location=location,
            observation=observation,
            evidence_strength=evidence_strength
        )

    def evaluate_strength(self, media_type: str, directness: str, count: int) -> str:
        if count >= 3 and directness == "direct":
            return "strong"
        elif count >= 1 and directness in ["direct", "supported"]:
            return "moderate"
        else:
            return "weak"
