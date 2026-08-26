"""
Configuration file for Sekeron Artist Intelligence & Recommendation System.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset discovery paths
DATASET_SEARCH_PATHS = [
    BASE_DIR / "data" / "dataset",
    BASE_DIR / "Data set-20260824T115447Z-1-001" / "Data set",
    BASE_DIR / "Data set",
]

def find_dataset_dir() -> Path:
    for path in DATASET_SEARCH_PATHS:
        if path.exists() and (path / "artist_profiles").exists():
            return path
    # Fallback to default
    return BASE_DIR / "Data set-20260824T115447Z-1-001" / "Data set"

DATASET_DIR = find_dataset_dir()
ARTIST_PROFILES_DIR = DATASET_DIR / "artist_profiles"
HIRER_CONVERSATIONS_DIR = DATASET_DIR / "hirer_conversations"
FOLLOW_UP_UPDATE_DIR = DATASET_DIR / "follow_up_update"

# Output paths
OUTPUTS_DIR = BASE_DIR / "outputs"
ARTIST_INTELLIGENCE_OUTPUT = OUTPUTS_DIR / "artist_intelligence.jsonl"
RECOMMENDATIONS_OUTPUT = OUTPUTS_DIR / "recommendations.json"
UPDATED_RECOMMENDATIONS_OUTPUT = OUTPUTS_DIR / "updated_recommendation.json"

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

# Category Taxonomies (Empirically selected from dataset analysis)
PHOTOGRAPHER_DIMENSIONS = [
    "portrait",
    "wedding_event",
    "product_skincare",
    "hospitality_cafe",
    "architecture_interiors",
    "travel_nature",
    "coworking_team",
    "commercial_retouching",
    "lighting_indoor_outdoor",
    "composition_style"
]

MUSICIAN_DIMENSIONS = [
    "acoustic_duo",
    "live_electronic_act",
    "solo_acoustic_guitar_vocal",
    "live_acoustic_band",
    "background_low_volume",
    "headline_lively_set",
    "pop_indie_ballad",
    "chill_downtempo_electronic",
    "hindi_english_vocals",
    "compact_setup"
]

VIDEO_EDITOR_DIMENSIONS = [
    "short_form_reels_9_16",
    "long_form_widescreen_16_9",
    "food_culinary_video",
    "event_recap_aftermath",
    "interview_explainer_corporate",
    "cinematic_travel_wedding",
    "music_led_pacing",
    "clean_narrative_storytelling",
    "captions_subtitles",
    "color_grading_motion_graphics"
]

# Media Analysis Config
VIDEO_FRAME_SAMPLE_COUNT = 5  # Start, 25%, 50%, 75%, End
AUDIO_FEATURE_MAX_SECONDS = 60

# Scoring Weight Constants
REQUIREMENT_MATCH_WEIGHT = 0.45
EVIDENCE_STRENGTH_WEIGHT = 0.35
CONFIDENCE_WEIGHT = 0.20
CONTRADICTION_PENALTY = 0.50
UNPROVEN_CLAIM_PENALTY = 0.15
