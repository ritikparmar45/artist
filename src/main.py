"""
Main execution pipeline for Sekeron Artist Intelligence & Recommendation System.
Runs end-to-end processing and generates outputs/ files.
"""

import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("SekeronAI")

from src.config import (
    DATASET_DIR,
    ARTIST_INTELLIGENCE_OUTPUT,
    RECOMMENDATIONS_OUTPUT,
    UPDATED_RECOMMENDATIONS_OUTPUT,
    OUTPUTS_DIR
)
from src.utils.file_utils import ensure_dir
from src.utils.json_utils import save_jsonl, save_json
from src.ingestion.artist_loader import ArtistLoader
from src.ingestion.brief_loader import BriefLoader
from src.media.media_selector import MediaSelectorManager
from src.intelligence.capability_extractor import CapabilityExtractor
from src.recommendation.brief_analyzer import BriefAnalyzer
from src.recommendation.ranking import RankingEngine
from src.recommendation.reranker import ReRanker
from src.validation.validators import ValidationManager

def run_pipeline():
    logger.info("==========================================")
    logger.info("SEKERON ARTIST INTELLIGENCE PIPELINE")
    logger.info("==========================================")

    ensure_dir(OUTPUTS_DIR)

    # 1. Dataset Discovery & Loading
    logger.info(f"Target dataset directory: {DATASET_DIR}")
    artist_loader = ArtistLoader()
    raw_artists = artist_loader.load_all_artists()
    logger.info(f"Loaded {len(raw_artists)} artist profiles.")

    brief_loader = BriefLoader()
    raw_briefs = brief_loader.load_all_briefs()
    follow_ups = brief_loader.load_follow_up_updates()
    logger.info(f"Loaded {len(raw_briefs)} client briefs and {len(follow_ups)} follow-up update(s).")

    # 2. Selective Media Analysis & Artist Intelligence Generation
    logger.info("Analyzing portfolio media assets...")
    media_manager = MediaSelectorManager()
    capability_extractor = CapabilityExtractor()

    intelligence_records = []
    total_media_processed = 0
    total_media_failed = 0

    for artist_raw in raw_artists:
        aid = artist_raw["artist_id"]
        aname = artist_raw["artist_name"]
        logger.info(f"Processing artist [{aid}] {aname} ({artist_raw['category']})...")
        
        media_res = media_manager.process_artist_media(artist_raw["media_files"])
        total_media_processed += media_res["media_summary"]["processed_count"]
        total_media_failed += media_res["media_summary"]["failed_count"]

        rec = capability_extractor.extract_intelligence(artist_raw, media_res)
        intelligence_records.append(rec)

    # Save artist_intelligence.jsonl
    save_jsonl(intelligence_records, ARTIST_INTELLIGENCE_OUTPUT)
    logger.info(f"Generated artist intelligence: {ARTIST_INTELLIGENCE_OUTPUT}")

    # 3. Hirer Brief Analysis & Recommendations
    logger.info("Analyzing client briefs and generating recommendations...")
    brief_analyzer = BriefAnalyzer()
    ranking_engine = RankingEngine()

    brief_analyses = [brief_analyzer.analyze_brief(b) for b in raw_briefs]
    recommendation_records = [
        ranking_engine.generate_recommendations_for_brief(ba, intelligence_records)
        for ba in brief_analyses
    ]

    # Save recommendations.json
    save_json(recommendation_records, RECOMMENDATIONS_OUTPUT)
    logger.info(f"Generated recommendations: {RECOMMENDATIONS_OUTPUT}")

    # 4. Processing Follow-Up Update & Re-ranking
    logger.info("Processing follow-up update and re-ranking candidates...")
    reranker = ReRanker()
    b01_rec = next(r for r in recommendation_records if r.brief_id == "BRIEF_01")
    f01_update = next(u for u in follow_ups if u["brief_id"] == "BRIEF_01")

    updated_rec_record = reranker.process_follow_up(b01_rec, f01_update, intelligence_records)
    save_json(updated_rec_record, UPDATED_RECOMMENDATIONS_OUTPUT)
    logger.info(f"Generated updated recommendation: {UPDATED_RECOMMENDATIONS_OUTPUT}")

    # 5. Automated Validation Checks
    logger.info("Running automated validation suite...")
    val_results = ValidationManager.validate_all()

    # Print Summary
    print("\n" + "=" * 50)
    print("SEKERON ARTIST INTELLIGENCE EXECUTION SUMMARY")
    print("=" * 50)
    print(f"Artists processed: {len(raw_artists)}/15")
    print(f"Briefs processed: {len(raw_briefs)}/4")
    print(f"Media assets processed: {total_media_processed}")
    print(f"Media failures: {total_media_failed}")
    print(f"Recommendations generated: {len(recommendation_records)}")
    print(f"Re-ranking completed: BRIEF_01 updated")
    print(f"Validation Status: {val_results['status']}")
    print("\nValidation Checks:")
    for chk in val_results["checks"]:
        print(f"  {chk}")
    if val_results["errors"]:
        print("\nValidation Errors:")
        for err in val_results["errors"]:
            print(f"  [ERROR] {err}")

    print("\nGenerated Output Files:")
    print(f"  * {ARTIST_INTELLIGENCE_OUTPUT}")
    print(f"  * {RECOMMENDATIONS_OUTPUT}")
    print(f"  * {UPDATED_RECOMMENDATIONS_OUTPUT}")
    print("=" * 50 + "\n")

    return val_results["status"] == "PASSED"

if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)
