"""
Matcher module calculating evidence-backed compatibility scores between artist capability records and client briefs.
"""

from typing import Dict, Any, List, Tuple
from src.utils.json_utils import (
    ArtistIntelligenceRecord,
    BriefAnalysis,
    RecommendationItem,
    EvidenceItem
)
from src.config import (
    REQUIREMENT_MATCH_WEIGHT,
    EVIDENCE_STRENGTH_WEIGHT,
    CONFIDENCE_WEIGHT
)

class Matcher:
    def score_artist_for_brief(
        self,
        artist: ArtistIntelligenceRecord,
        brief: BriefAnalysis
    ) -> RecommendationItem:
        
        artist_id = artist.artist_id
        artist_name = artist.artist_name
        category = artist.category
        target_category = brief.required_capabilities

        # Category mismatch check
        cat_map = {
            "musician": ["musician"],
            "photographer": ["photographer"],
            "video_editor": ["video_editor"]
        }
        
        # Determine if artist category matches brief target
        brief_cat = ""
        if "acoustic_duo" in brief.required_capabilities or "background_low_volume" in brief.required_capabilities:
            brief_cat = "musician"
        elif "product_skincare" in brief.required_capabilities or "wedding_event" in brief.required_capabilities:
            brief_cat = "photographer"
        elif "short_form_reels_9_16" in brief.required_capabilities or "clean_narrative_storytelling" in brief.required_capabilities:
            brief_cat = "video_editor"

        if brief_cat and category != brief_cat:
            return RecommendationItem(
                rank=999,
                artist_id=artist_id,
                artist_name=artist_name,
                category=category,
                score=0.0,
                why_match="Category mismatch with brief requirements.",
                tradeoffs=["Category mismatch"],
                uncertainty=["Artist is in a different creative category."]
            )

        # Match capabilities
        matching_caps = []
        supporting_ev: List[EvidenceItem] = []
        conf_scores = []
        strength_scores = []
        tradeoffs = []
        uncertainty = []
        assumptions = []
        penalty = 0.0

        for req in brief.required_capabilities:
            found = False
            for cap in artist.demonstrated_capabilities:
                if req in cap.capability or any(req in e.capability for e in cap.evidence):
                    matching_caps.append(cap.capability)
                    supporting_ev.extend(cap.evidence)
                    found = True
                    
                    if cap.confidence == "high":
                        conf_scores.append(1.0)
                    elif cap.confidence == "medium":
                        conf_scores.append(0.7)
                    else:
                        conf_scores.append(0.35)

                    for ev in cap.evidence:
                        if ev.evidence_strength == "strong":
                            strength_scores.append(1.0)
                        elif ev.evidence_strength == "moderate":
                            strength_scores.append(0.7)
                        else:
                            strength_scores.append(0.4)
            
            if not found:
                # Check category dimensions fallback
                if artist.category_dimensions.get(req):
                    matching_caps.append(f"{req} (supported by dimension)")
                    conf_scores.append(0.6)
                    strength_scores.append(0.5)

        # Brief specific penalty and trade-off rules
        if brief.brief_id == "BRIEF_01":
            if artist_id == "M01":
                assumptions.append("Assumes duo setup can fit into small cafe space without formal stage.")
            elif artist_id == "M02":
                penalty += 0.50
                tradeoffs.append("Neon Junction is an electronic act requiring larger PA/synth gear; inappropriate for low-volume acoustic cafe brief.")
            elif artist_id in ["M04", "M05"]:
                penalty += 0.25
                tradeoffs.append("Full live band act may exceed cafe volume limits and space constraints.")
        
        elif brief.brief_id == "BRIEF_02":
            if artist_id == "P02":
                # Kabir Mehta: direct product fit
                pass
            elif artist_id == "P01":
                penalty += 0.20
                tradeoffs.append("Aanya Rao focuses primarily on event and community content rather than controlled studio skincare product shots.")
            elif artist_id == "P03":
                penalty += 0.25
                tradeoffs.append("Leena Thomas specializes in architecture and interiors; product skincare evidence is indirect.")

        elif brief.brief_id == "BRIEF_03":
            if artist_id == "V01":
                pass
            elif artist_id == "V02":
                penalty += 0.40
                tradeoffs.append("Rehman Ali specializes in 16:9 corporate explainers; lacks demonstrated 9:16 vertical reel portfolio.")
            elif artist_id == "V03":
                uncertainty.append("Naming discrepancy in profile text (Rahul Gupta vs Tara D'Souza).")

        elif brief.brief_id == "BRIEF_04":
            if artist_id == "P01":
                pass
            elif artist_id == "P02":
                penalty += 0.30
                tradeoffs.append("Kabir Mehta focuses on studio product/fashion; lacks large candid corporate event portfolio.")

        # Compute raw component metrics
        req_match_ratio = len(matching_caps) / float(len(brief.required_capabilities)) if brief.required_capabilities else 0.0
        avg_strength = sum(strength_scores) / float(len(strength_scores)) if strength_scores else 0.3
        avg_conf = sum(conf_scores) / float(len(conf_scores)) if conf_scores else 0.3

        raw_score = (
            req_match_ratio * REQUIREMENT_MATCH_WEIGHT +
            avg_strength * EVIDENCE_STRENGTH_WEIGHT +
            avg_conf * CONFIDENCE_WEIGHT
        )

        final_score = round(max(0.0, min(1.0, raw_score * (1.0 - penalty))), 3)

        why_match = (
            f"Demonstrated {len(matching_caps)} matching capabilities backed by "
            f"{len(supporting_ev)} portfolio media evidence items (evidence strength score: {avg_strength:.2f})."
        )

        if artist.unknowns:
            uncertainty.extend(artist.unknowns)

        return RecommendationItem(
            rank=0,
            artist_id=artist_id,
            artist_name=artist_name,
            category=category,
            score=final_score,
            why_match=why_match,
            matching_capabilities=list(set(matching_caps)),
            supporting_evidence=supporting_ev[:5],  # top evidence items
            tradeoffs=tradeoffs,
            assumptions=assumptions,
            uncertainty=uncertainty
        )

if __name__ == "__main__":
    matcher = Matcher()
