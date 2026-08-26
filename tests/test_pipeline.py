"""
Unit test suite for Sekeron Artist Intelligence & Recommendation System.
"""

import unittest
from pathlib import Path
from src.config import BASE_DIR
from src.ingestion.artist_loader import ArtistLoader, parse_artist_folder_name
from src.ingestion.brief_loader import BriefLoader
from src.media.image_analyzer import ImageAnalyzer
from src.media.audio_analyzer import AudioAnalyzer
from src.media.video_analyzer import VideoAnalyzer
from src.intelligence.confidence import ConfidenceEvaluator
from src.intelligence.evidence import EvidenceBuilder
from src.recommendation.matcher import Matcher
from src.recommendation.brief_analyzer import BriefAnalyzer
from src.utils.json_utils import EvidenceItem, DemonstratedCapability

class TestArtistIntelligencePipeline(unittest.TestCase):

    def test_parse_artist_folder_name(self):
        aid, name = parse_artist_folder_name("P01_Aanya_Rao")
        self.assertEqual(aid, "P01")
        self.assertEqual(name, "Aanya Rao")

        aid_o, name_o = parse_artist_folder_name("PO4_Drift")
        self.assertEqual(aid_o, "P04")
        self.assertEqual(name_o, "Drift")

    def test_artist_loader(self):
        loader = ArtistLoader()
        artists = loader.load_all_artists()
        self.assertEqual(len(artists), 15)
        categories = set(a["category"] for a in artists)
        self.assertTrue({"musician", "photographer", "video_editor"}.issubset(categories))

    def test_brief_loader(self):
        loader = BriefLoader()
        briefs = loader.load_all_briefs()
        self.assertEqual(len(briefs), 4)
        updates = loader.load_follow_up_updates()
        self.assertEqual(len(updates), 1)

    def test_confidence_evaluator(self):
        evaluator = ConfidenceEvaluator()
        
        # Zero evidence
        self.assertEqual(evaluator.calculate_confidence([]), "unknown")
        self.assertEqual(evaluator.calculate_confidence([], is_profile_claim=True), "low")

        # Strong evidence
        ev_strong = [
            EvidenceItem(capability="c", source_file="s1", media_type="m", observation="o", evidence_strength="strong"),
            EvidenceItem(capability="c", source_file="s2", media_type="m", observation="o", evidence_strength="strong")
        ]
        self.assertEqual(evaluator.calculate_confidence(ev_strong), "high")

    def test_image_analyzer_missing_file(self):
        analyzer = ImageAnalyzer()
        res = analyzer.analyze_image("non_existent_file.jpg")
        self.assertEqual(res["status"], "failed")

if __name__ == "__main__":
    unittest.main()
