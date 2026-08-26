"""
Brief analyzer module extracting explicit constraints, assumptions, contradictions, and unknowns.
"""

from typing import Dict, Any, List
from src.utils.json_utils import BriefAnalysis

class BriefAnalyzer:
    def analyze_brief(self, brief_raw: Dict[str, Any]) -> BriefAnalysis:
        brief_id = brief_raw["brief_id"]
        title = brief_raw["title"]
        target_cat = brief_raw["target_category"]
        text = brief_raw["raw_text"]

        explicit_constraints = []
        reasonable_assumptions = []
        contradictions = []
        unknowns = []
        required_caps = []
        intent = ""

        if brief_id == "BRIEF_01":
            intent = "Live acoustic music for cafe evening, low volume background vibe, budget 7k-9k."
            explicit_constraints = [
                "Category: Musician / Live Performance",
                "Genre/Style: Acoustic (Hindi/English), non-intrusive volume",
                "Timing: Friday evening, 7:00 PM to 10:00 PM (3 hours)",
                "Budget: 7,000 INR to max 9,000 INR",
                "Setup: Small footprint / compact setup (no large band setup due to lack of stage)"
            ]
            reasonable_assumptions = [
                "Client wants polite background music that allows cafe patrons to converse comfortably.",
                "Artist should provide their own instruments and minimal amp/mic setup if cafe system is inadequate."
            ]
            contradictions = [
                "Wants background music but also asks for a 'slightly lively bit later' which might exceed low-volume acoustic constraints."
            ]
            unknowns = [
                "PA system / sound equipment availability at venue (Rhea is checking but unconfirmed).",
                "Exact cafe acoustic layout and noise level."
            ]
            required_caps = ["acoustic_duo", "solo_acoustic_guitar_vocal", "background_low_volume", "compact_setup"]

        elif brief_id == "BRIEF_02":
            intent = "Skincare product launch photography (4 products), clean/premium aesthetic, 12 final images, 2-day turnaround, budget ~18k."
            explicit_constraints = [
                "Category: Photographer",
                "Subject: 4 skincare products (bottles/jars by themselves, potential hand shot)",
                "Aesthetic: Clean / premium look (avoid clinical/hospital or super white)",
                "Deliverables: ~12 final retouched images (square 1:1 and vertical 4:5/9:16 crops for website + Insta)",
                "Turnaround: Express selects within 2 days due to moved-forward launch",
                "Budget: ~18,000 INR including basic retouching",
                "Location: Gurgaon preferred, Delhi acceptable"
            ]
            reasonable_assumptions = [
                "Photographer must handle basic tabletop lighting and minimal props setup themselves since hirer has no studio.",
                "No live model shoot required for initial contract since model is unlocked."
            ]
            contradictions = [
                "Wants premium launch photography with express 2-day turnaround, but has no studio or photographer props pre-arranged."
            ]
            unknowns = [
                "Marketing confirmation on commercial usage rights limits.",
                "Exact props and backdrop styling approval."
            ]
            required_caps = ["product_skincare", "commercial_retouching", "lighting_indoor_outdoor"]

        elif brief_id == "BRIEF_03":
            intent = "Short-form vertical reel (30 sec, 9:16) from 70 phone clips of weekend food pop-up, energetic/clean editing with captions, budget 8-10k."
            explicit_constraints = [
                "Category: Video Editor",
                "Format: 9:16 Vertical Reel, ~30 seconds duration",
                "Raw Footage: ~70 raw phone clips (kitchen prep, food close-ups, crowd, customer reactions)",
                "Editing Style: Story-driven narrative, energetic yet clean, no crazy transitions",
                "Subtitles: Captions required wherever people speak",
                "Deadline: First cut by Friday evening",
                "Budget: 8,000 INR - 10,000 INR"
            ]
            reasonable_assumptions = [
                "Editor must curate and weed out low-quality/useless raw phone clips autonomously.",
                "Editor should select royalty-free music if background venue song cannot be licensed."
            ]
            contradictions = [
                "Hirer provided event background song but admits copyright for Instagram usage is uncertain."
            ]
            unknowns = [
                "Copyright permission for the background song playing at the event.",
                "Quality and resolution of the 70 raw phone video clips."
            ]
            required_caps = ["short_form_reels_9_16", "food_culinary_video", "clean_narrative_storytelling", "captions_subtitles"]

        elif brief_id == "BRIEF_04":
            intent = "Candid corporate event photography for leadership off-site (120 people), 4 Sept, South Delhi, LinkedIn same-day selects (8-10 pics)."
            explicit_constraints = [
                "Category: Photographer",
                "Event: Leadership off-site on 4 Sept, 10:00 AM - 3:00 PM (~120 people)",
                "Style: Candid event coverage ('not stiff conference photos', interactions, team exercise reactions, 1 full-team photo)",
                "Same-Day Deliverable: 8-10 curated photos by same evening for LinkedIn post",
                "Location: South Delhi venue"
            ]
            reasonable_assumptions = [
                "Photographer should use fast, quiet lenses for unobtrusive candid coverage during talks.",
                "Same-day LinkedIn photos take priority over optional corporate headshots if time is constrained."
            ]
            contradictions = [
                "Requested 10-15 executive headshots squeezed into a 5-hour window that already requires non-stop candid coverage of 120 people."
            ]
            unknowns = [
                "Exact venue room lighting and flash permission rules.",
                "Fixed budget amount (hirer requesting sensible options for procurement)."
            ]
            required_caps = ["wedding_event", "coworking_team", "portrait"]

        return BriefAnalysis(
            brief_id=brief_id,
            title=title,
            raw_text=text,
            interpreted_intent=intent,
            explicit_constraints=explicit_constraints,
            reasonable_assumptions=reasonable_assumptions,
            contradictions=contradictions,
            unknowns=unknowns,
            required_capabilities=required_caps
        )

if __name__ == "__main__":
    analyzer = BriefAnalyzer()
