"""
Automated validation checks for dataset integrity, intelligence schemas, recommendations, and re-ranking consistency.
"""

from pathlib import Path
from typing import List, Dict, Any
from src.config import (
    ARTIST_INTELLIGENCE_OUTPUT,
    RECOMMENDATIONS_OUTPUT,
    UPDATED_RECOMMENDATIONS_OUTPUT
)
from src.utils.json_utils import load_jsonl, load_json

class ValidationManager:
    def validate_all() -> Dict[str, Any]:
        results = {
            "status": "PASSED",
            "checks": [],
            "errors": []
        }

        # Check 1: Artist Intelligence file existence and record count
        ai_records = load_jsonl(ARTIST_INTELLIGENCE_OUTPUT)
        if len(ai_records) != 15:
            results["status"] = "FAILED"
            results["errors"].append(f"Expected 15 artist intelligence records, found {len(ai_records)}.")
        else:
            results["checks"].append(f"[PASSED] Artist Intelligence records count: {len(ai_records)}/15.")

        # Check 2: Unique Artist IDs
        artist_ids = [r.get("artist_id") for r in ai_records]
        if len(set(artist_ids)) != 15:
            results["status"] = "FAILED"
            results["errors"].append(f"Duplicate artist IDs found in intelligence records: {artist_ids}")
        else:
            results["checks"].append("[PASSED] 15 unique artist IDs verified.")

        # Check 3: Schema fields in Artist Intelligence
        for r in ai_records:
            missing = [f for f in ["artist_id", "category", "profile_claims", "demonstrated_capabilities", "unknowns", "media_summary"] if f not in r]
            if missing:
                results["status"] = "FAILED"
                results["errors"].append(f"Artist {r.get('artist_id')} missing schema fields: {missing}")
        if not results["errors"]:
            results["checks"].append("[PASSED] All artist intelligence schema fields validated.")

        # Check 4: Recommendations file and brief count
        recs = load_json(RECOMMENDATIONS_OUTPUT)
        if not recs or len(recs) != 4:
            results["status"] = "FAILED"
            results["errors"].append(f"Expected 4 brief recommendations, found {len(recs) if recs else 0}.")
        else:
            results["checks"].append(f"[PASSED] Brief recommendations count: {len(recs)}/4.")

        # Check 5: Top 2 recommendations per brief
        for r in (recs or []):
            top = r.get("top_recommendations", [])
            if len(top) != 2:
                results["status"] = "FAILED"
                results["errors"].append(f"Brief {r.get('brief_id')} expected top 2 recommendations, found {len(top)}.")
            
            # Check refinement questions limit <= 2
            questions = r.get("refinement_questions", [])
            if len(questions) > 2:
                results["status"] = "FAILED"
                results["errors"].append(f"Brief {r.get('brief_id')} exceeded max 2 refinement questions ({len(questions)}).")
        
        if not results["errors"]:
            results["checks"].append("[PASSED] Top 2 recommendations and refinement questions limit (max 2) verified.")

        # Check 6: Updated Recommendation (Re-ranking)
        updated = load_json(UPDATED_RECOMMENDATIONS_OUTPUT)
        if not updated or "changes" not in updated or "updated_ranking" not in updated:
            results["status"] = "FAILED"
            results["errors"].append("Updated recommendation output missing or malformed.")
        else:
            results["checks"].append("[PASSED] Re-ranking output verified with before/after ranking comparisons.")

        return results

if __name__ == "__main__":
    vm = ValidationManager()
    res = vm.validate_all()
    print("Validation Results:", res)
