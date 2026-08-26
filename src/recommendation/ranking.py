"""
Ranking module selecting top 2 candidates per brief and generating high-impact refinement questions.
"""

from typing import List, Dict, Any
from src.utils.json_utils import (
    ArtistIntelligenceRecord,
    BriefAnalysis,
    BriefRecommendation,
    RecommendationItem,
    RefinementQuestion
)
from src.recommendation.matcher import Matcher

class RankingEngine:
    def __init__(self):
        self.matcher = Matcher()

    def generate_recommendations_for_brief(
        self,
        brief: BriefAnalysis,
        artist_records: List[ArtistIntelligenceRecord]
    ) -> BriefRecommendation:
        
        scored_items: List[RecommendationItem] = []
        for artist in artist_records:
            rec_item = self.matcher.score_artist_for_brief(artist, brief)
            if rec_item.score > 0.0:
                scored_items.append(rec_item)

        # Sort by score descending
        scored_items.sort(key=lambda x: x.score, reverse=True)

        # Assign ranks to top 2
        top_2 = scored_items[:2]
        for idx, item in enumerate(top_2, start=1):
            item.rank = idx

        # Generate brief-specific high-impact refinement questions (max 2)
        questions = self._generate_refinement_questions(brief, top_2)

        return BriefRecommendation(
            brief_id=brief.brief_id,
            title=brief.title,
            interpreted_intent=brief.interpreted_intent,
            explicit_constraints=brief.explicit_constraints,
            assumptions=brief.reasonable_assumptions,
            contradictions=brief.contradictions,
            unknowns=brief.unknowns,
            top_recommendations=top_2,
            refinement_questions=questions
        )

    def _generate_refinement_questions(
        self, brief: BriefAnalysis, top_2: List[RecommendationItem]
    ) -> List[RefinementQuestion]:
        
        questions = []
        bid = brief.brief_id

        if bid == "BRIEF_01":
            questions.append(RefinementQuestion(
                question="Will the cafe sound system be available for the artist, or must the artist bring a complete standalone PA system?",
                why_it_matters="If a standalone PA system is required, duo acts with self-contained equipment move up in reliability.",
                possible_answer_changes="Cafe has no usable PA sound equipment.",
                expected_ranking_impact="Artists with verified compact PA setup evidence will maintain rank #1, while acts requiring venue PA will drop."
            ))
            questions.append(RefinementQuestion(
                question="Is a dedicated 45-minute headline performance set required, or is 3 hours of ambient background music the priority?",
                why_it_matters="A headline performance requires higher energy and stage presence compared to low-volume background lounge acoustic.",
                possible_answer_changes="Event requires a headline feature set.",
                expected_ranking_impact="Acts with demonstrated high-energy medley/headline set evidence move upward into top rank."
            ))

        elif bid == "BRIEF_02":
            questions.append(RefinementQuestion(
                question="Are props and backdrop materials provided by your team, or does the photographer need to supply a complete tabletop setup?",
                why_it_matters="Determines whether studio photography equipment and prop styling capabilities are required.",
                possible_answer_changes="Photographer must supply backdrops and props.",
                expected_ranking_impact="Photographers with demonstrated studio product and prop styling evidence move to top rank."
            ))
            questions.append(RefinementQuestion(
                question="Are commercial usage rights required beyond website and social media (e.g. print packaging or paid digital ad campaigns)?",
                why_it_matters="Expanded commercial licensing affects quote feasibility within the 18k budget.",
                possible_answer_changes="Full paid digital ad rights required.",
                expected_ranking_impact="Commercial studio specialists move upward due to standard licensing compliance."
            ))

        elif bid == "BRIEF_03":
            questions.append(RefinementQuestion(
                question="Does the client hold copyright usage rights for the background venue song, or should the editor select royalty-free music?",
                why_it_matters="Using copyrighted music without licensing risks Instagram audio muting or copyright strikes.",
                possible_answer_changes="Song cannot be licensed for social media.",
                expected_ranking_impact="Editors with demonstrated sound design and royalty-free music curation experience rank higher."
            ))
            questions.append(RefinementQuestion(
                question="Is a 15-second cutdown required as part of the initial delivery package alongside the 30-second main reel?",
                why_it_matters="Scope expansion affects delivery timeline for Friday deadline.",
                possible_answer_changes="15s cutdown needed by Friday.",
                expected_ranking_impact="Fast short-form reel editors with high-throughput portfolio evidence gain preference."
            ))

        elif bid == "BRIEF_04":
            questions.append(RefinementQuestion(
                question="Is a dedicated mobile lighting/backdrop studio setup available on-site for executive team headshots?",
                why_it_matters="10-15 executive headshots require dedicated studio lighting, whereas candid event photos require fast mobility.",
                possible_answer_changes="Headshots are mandatory during the off-site.",
                expected_ranking_impact="Photographers with dual portrait studio and event portfolio evidence move upward."
            ))
            questions.append(RefinementQuestion(
                question="Is flash photography permitted inside the venue during conference presentations and leadership exercises?",
                why_it_matters="Low-light indoor venues without flash require fast prime lenses and high-ISO sensor capability.",
                possible_answer_changes="Flash is strictly prohibited inside session rooms.",
                expected_ranking_impact="Photographers with low-light indoor event portfolio evidence move upward."
            ))

        return questions[:2]

if __name__ == "__main__":
    engine = RankingEngine()
