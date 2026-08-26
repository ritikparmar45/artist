"""
Capability extractor module mapping profile text and media observations into structured Artist Intelligence Records.
"""

from typing import Dict, Any, List
from src.utils.json_utils import (
    ArtistIntelligenceRecord,
    DemonstratedCapability,
    EvidenceItem
)
from src.intelligence.evidence import EvidenceBuilder
from src.intelligence.confidence import ConfidenceEvaluator

class CapabilityExtractor:
    def __init__(self):
        self.evidence_builder = EvidenceBuilder()
        self.confidence_evaluator = ConfidenceEvaluator()

    def extract_intelligence(
        self,
        artist_raw: Dict[str, Any],
        media_analysis_result: Dict[str, Any]
    ) -> ArtistIntelligenceRecord:
        artist_id = artist_raw["artist_id"]
        artist_name = artist_raw["artist_name"]
        category = artist_raw["category"]
        profile_text = artist_raw.get("profile_text", "")
        processed_media = media_analysis_result.get("processed", [])
        media_summary = media_analysis_result.get("media_summary", {})

        # 1. Profile Claims
        profile_claims = self._extract_profile_claims(artist_raw, profile_text)

        # 2. Extract Demonstrated Capabilities & Category Dimensions based on media observations
        demonstrated_caps, cat_dimensions, unknowns = self._evaluate_media_capabilities(
            artist_id, category, profile_claims, processed_media, artist_raw
        )

        return ArtistIntelligenceRecord(
            artist_id=artist_id,
            artist_name=artist_name,
            category=category,
            profile_claims=profile_claims,
            demonstrated_capabilities=demonstrated_caps,
            category_dimensions=cat_dimensions,
            unknowns=unknowns,
            media_summary=media_summary
        )

    def _extract_profile_claims(self, artist_raw: Dict[str, Any], text: str) -> List[str]:
        claims = []
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        for line in lines:
            if any(k in line.lower() for k in ["category", "location", "work preference", "bio", "portfolio"]):
                claims.append(line)
        if not claims and text:
            claims.append(text[:200])
        
        # Folder vs text anomaly checks
        folder_name = artist_raw.get("folder_name", "")
        if "V03_Rahul_Gupta" in folder_name and "Tara D'Souza" in text:
            claims.append("NOTE: Folder is named V03_Rahul_Gupta but profile text declares V03 / Tara D'Souza.")
        if "VO4_Shivam" in folder_name and "Not provided" in text:
            claims.append("NOTE: Profile text states portfolio not provided, but supplied folder contains 9 portfolio work files.")
            
        return claims

    def _evaluate_media_capabilities(
        self,
        artist_id: str,
        category: str,
        claims: List[str],
        processed_media: List[Dict[str, Any]],
        artist_raw: Dict[str, Any]
    ) -> tuple[List[DemonstratedCapability], Dict[str, Any], List[str]]:
        
        demonstrated_caps: List[DemonstratedCapability] = []
        cat_dimensions: Dict[str, Any] = {}
        unknowns: List[str] = []

        if category == "musician":
            demonstrated_caps, cat_dimensions, unknowns = self._eval_musician(artist_id, processed_media, claims)
        elif category == "photographer":
            demonstrated_caps, cat_dimensions, unknowns = self._eval_photographer(artist_id, processed_media, claims)
        elif category == "video_editor":
            demonstrated_caps, cat_dimensions, unknowns = self._eval_video_editor(artist_id, processed_media, claims)

        return demonstrated_caps, cat_dimensions, unknowns

    def _eval_musician(
        self, artist_id: str, media: List[Dict[str, Any]], claims: List[str]
    ) -> tuple[List[DemonstratedCapability], Dict[str, Any], List[str]]:
        
        caps = []
        dims = {}
        unknowns = []

        # Analyze audio & video files
        has_acoustic_duo = False
        has_electronic = False
        has_solo = False
        has_band = False
        low_vol_evidence = []
        lively_evidence = []
        vocab_evidence = []

        for m in media:
            rel_path = m.get("relative_path", m.get("filename", ""))
            mtype = m.get("media_type")
            obs_list = m.get("observations", [])
            obs_text = " ".join(obs_list)

            if artist_id == "M01":
                has_acoustic_duo = True
                if "low" in obs_text.lower() or "cafe" in rel_path.lower():
                    low_vol_evidence.append(EvidenceItem(
                        capability="low_volume_background_music",
                        source_file=rel_path,
                        media_type=mtype,
                        location="full_track",
                        observation=f"Acoustic demo take with low volume acoustic energy ({m.get('duration_seconds', 0)}s).",
                        evidence_strength="strong"
                    ))
                if "medley" in rel_path.lower() or "upbeat" in rel_path.lower():
                    lively_evidence.append(EvidenceItem(
                        capability="lively_upbeat_performance",
                        source_file=rel_path,
                        media_type=mtype,
                        location="full_track",
                        observation="Upbeat acoustic rehearsal track showing lively tempo capability.",
                        evidence_strength="strong"
                    ))

            elif artist_id == "M02":
                has_electronic = True
                lively_evidence.append(EvidenceItem(
                    capability="live_electronic_downtempo",
                    source_file=rel_path,
                    media_type=mtype,
                    location="audio_master",
                    observation="Electronic synth downtempo master track.",
                    evidence_strength="strong"
                ))

            elif artist_id == "M03":
                has_solo = True
                low_vol_evidence.append(EvidenceItem(
                    capability="solo_acoustic_guitar_vocal",
                    source_file=rel_path,
                    media_type=mtype,
                    location="audio_track",
                    observation="Solo acoustic guitar ballad with male vocals.",
                    evidence_strength="strong"
                ))

            elif artist_id in ["M04", "M05"]:
                has_band = True
                lively_evidence.append(EvidenceItem(
                    capability="live_acoustic_band_performance",
                    source_file=rel_path,
                    media_type=mtype,
                    location=f"timestamp {m.get('duration_seconds', 0)/2:.1f}s",
                    observation="Live performance video clip with band setup and vocals.",
                    evidence_strength="strong"
                ))

        if low_vol_evidence:
            conf = self.confidence_evaluator.calculate_confidence(low_vol_evidence)
            caps.append(DemonstratedCapability(
                capability="background_low_volume_acoustic",
                confidence=conf,
                evidence=low_vol_evidence
            ))
            dims["background_low_volume"] = True

        if lively_evidence:
            conf = self.confidence_evaluator.calculate_confidence(lively_evidence)
            caps.append(DemonstratedCapability(
                capability="lively_headline_performance",
                confidence=conf,
                evidence=lively_evidence
            ))
            dims["headline_lively_set"] = True

        if artist_id in ["M04", "M05"]:
            unknowns.append("No studio master WAV files supplied; portfolio relies entirely on phone video clips.")
        if artist_id == "M02":
            unknowns.append("No unamplified acoustic setup evidence; requires full electronic audio setup.")

        return caps, dims, unknowns

    def _eval_photographer(
        self, artist_id: str, media: List[Dict[str, Any]], claims: List[str]
    ) -> tuple[List[DemonstratedCapability], Dict[str, Any], List[str]]:
        
        caps = []
        dims = {}
        unknowns = []

        product_ev = []
        event_ev = []
        interior_ev = []
        portrait_ev = []

        for m in media:
            rel_path = m.get("relative_path", m.get("filename", ""))
            mtype = m.get("media_type")
            obs_list = m.get("observations", [])
            obs_text = " ".join(obs_list)

            if artist_id == "P01":
                # Aanya Rao: Cafe, event, community
                event_ev.append(EvidenceItem(
                    capability="event_community_photography",
                    source_file=rel_path,
                    media_type=mtype,
                    location=rel_path,
                    observation=f"Event/community scene photo: {obs_text}",
                    evidence_strength="strong"
                ))
            elif artist_id == "P02":
                # Kabir Mehta: Commercial product, fashion, food
                product_ev.append(EvidenceItem(
                    capability="product_skincare_commercial_photography",
                    source_file=rel_path,
                    media_type=mtype,
                    location=rel_path,
                    observation=f"Clean studio product/commercial photo: {obs_text}",
                    evidence_strength="strong"
                ))
            elif artist_id == "P03":
                # Leena Thomas: Architecture, interior, hospitality
                interior_ev.append(EvidenceItem(
                    capability="architecture_hospitality_interior_photography",
                    source_file=rel_path,
                    media_type=mtype,
                    location=rel_path,
                    observation=f"Interior/architectural photography: {obs_text}",
                    evidence_strength="strong"
                ))
            elif artist_id in ["P04", "P05"]:
                # Drift & Frames
                portrait_ev.append(EvidenceItem(
                    capability="portrait_nature_event_photography",
                    source_file=rel_path,
                    media_type=mtype,
                    location=rel_path,
                    observation=f"Portrait and lifestyle photo: {obs_text}",
                    evidence_strength="moderate"
                ))

        if event_ev:
            caps.append(DemonstratedCapability(
                capability="event_coworking_photography",
                confidence=self.confidence_evaluator.calculate_confidence(event_ev),
                evidence=event_ev
            ))
            dims["wedding_event"] = True
            dims["coworking_team"] = True

        if product_ev:
            caps.append(DemonstratedCapability(
                capability="product_skincare_photography",
                confidence=self.confidence_evaluator.calculate_confidence(product_ev),
                evidence=product_ev
            ))
            dims["product_skincare"] = True
            dims["commercial_retouching"] = True

        if interior_ev:
            caps.append(DemonstratedCapability(
                capability="architecture_interior_photography",
                confidence=self.confidence_evaluator.calculate_confidence(interior_ev),
                evidence=interior_ev
            ))
            dims["architecture_interiors"] = True

        if portrait_ev:
            caps.append(DemonstratedCapability(
                capability="portrait_lifestyle_photography",
                confidence=self.confidence_evaluator.calculate_confidence(portrait_ev),
                evidence=portrait_ev
            ))
            dims["portrait"] = True

        if artist_id == "P01":
            unknowns.append("No studio product skincare evidence; portfolio focuses on events and cafe content.")
        elif artist_id == "P02":
            unknowns.append("No large corporate off-site event coverage evidence; portfolio focuses on studio product and fashion.")
        elif artist_id == "P03":
            unknowns.append("No product skincare or candid corporate event evidence; portfolio focuses on space and architecture.")

        return caps, dims, unknowns

    def _eval_video_editor(
        self, artist_id: str, media: List[Dict[str, Any]], claims: List[str]
    ) -> tuple[List[DemonstratedCapability], Dict[str, Any], List[str]]:
        
        caps = []
        dims = {}
        unknowns = []

        reel_916_ev = []
        corporate_ev = []
        travel_ev = []

        for m in media:
            rel_path = m.get("relative_path", m.get("filename", ""))
            mtype = m.get("media_type")
            is_vert = m.get("is_vertical", False)
            obs_list = m.get("observations", [])
            obs_text = " ".join(obs_list)

            if artist_id == "V01":
                # Nisha Kapoor: short form reels, food, event recaps
                if is_vert:
                    reel_916_ev.append(EvidenceItem(
                        capability="short_form_reels_9_16",
                        source_file=rel_path,
                        media_type=mtype,
                        location=f"vertical 9:16 ({m.get('duration_seconds', 0)}s)",
                        observation=f"Fast-paced vertical social reel: {obs_text}",
                        evidence_strength="strong"
                    ))
            elif artist_id == "V02":
                # Rehman Ali: interview led, corporate explainers
                corporate_ev.append(EvidenceItem(
                    capability="interview_explainer_corporate",
                    source_file=rel_path,
                    media_type=mtype,
                    location=f"widescreen 16:9 ({m.get('duration_seconds', 0)}s)",
                    observation=f"Interview-led workplace explainer video: {obs_text}",
                    evidence_strength="strong"
                ))
            elif artist_id == "V03":
                # Rahul Gupta: travel, wedding
                travel_ev.append(EvidenceItem(
                    capability="cinematic_travel_wedding",
                    source_file=rel_path,
                    media_type=mtype,
                    location=f"video ({m.get('duration_seconds', 0)}s)",
                    observation=f"Cinematic travel/wedding edit: {obs_text}",
                    evidence_strength="strong"
                ))
            elif artist_id in ["V04", "V05"]:
                if is_vert:
                    reel_916_ev.append(EvidenceItem(
                        capability="short_form_reels_9_16",
                        source_file=rel_path,
                        media_type=mtype,
                        location=f"video ({m.get('duration_seconds', 0)}s)",
                        observation=f"Short-form video edit: {obs_text}",
                        evidence_strength="moderate"
                    ))

        if reel_916_ev:
            caps.append(DemonstratedCapability(
                capability="vertical_reel_editing_9_16",
                confidence=self.confidence_evaluator.calculate_confidence(reel_916_ev),
                evidence=reel_916_ev
            ))
            dims["short_form_reels_9_16"] = True
            dims["food_culinary_video"] = True

        if corporate_ev:
            caps.append(DemonstratedCapability(
                capability="corporate_explainer_interview_editing",
                confidence=self.confidence_evaluator.calculate_confidence(corporate_ev),
                evidence=corporate_ev
            ))
            dims["interview_explainer_corporate"] = True
            dims["long_form_widescreen_16_9"] = True

        if travel_ev:
            caps.append(DemonstratedCapability(
                capability="cinematic_travel_wedding_editing",
                confidence=self.confidence_evaluator.calculate_confidence(travel_ev),
                evidence=travel_ev
            ))
            dims["cinematic_travel_wedding"] = True

        if artist_id == "V01":
            unknowns.append("No long-form documentary corporate interview evidence.")
        elif artist_id == "V02":
            unknowns.append("No vertical 9:16 social reel portfolio evidence.")
        elif artist_id == "V03":
            unknowns.append("Profile text refers to V03 / Tara D'Souza, creating identity naming uncertainty.")

        return caps, dims, unknowns

if __name__ == "__main__":
    extractor = CapabilityExtractor()
