"""
Confidence scoring and uncertainty model.
"""

from typing import List
from src.utils.json_utils import EvidenceItem

class ConfidenceEvaluator:
    def calculate_confidence(self, evidence_items: List[EvidenceItem], is_profile_claim: bool = False) -> str:
        """
        Calculate transparent confidence rating (high, medium, low, unknown).
        Rules:
        - HIGH: Multiple direct pieces of strong evidence (>=2 strong/moderate items).
        - MEDIUM: At least 1 piece of direct or moderate evidence.
        - LOW: Primarily profile claims with weak or zero media evidence.
        - UNKNOWN: Zero media evidence available.
        """
        if not evidence_items:
            if is_profile_claim:
                return "low"
            return "unknown"

        strong_count = sum(1 for e in evidence_items if e.evidence_strength == "strong")
        mod_count = sum(1 for e in evidence_items if e.evidence_strength in ["strong", "moderate"])

        if strong_count >= 2 or mod_count >= 3:
            return "high"
        elif mod_count >= 1:
            return "medium"
        else:
            return "low"

    def get_confidence_score(self, confidence_label: str) -> float:
        mapping = {
            "high": 1.0,
            "medium": 0.7,
            "low": 0.35,
            "unknown": 0.0
        }
        return mapping.get(confidence_label.lower(), 0.0)
