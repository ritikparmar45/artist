"""
JSON / JSONL serialization and Pydantic models for structured data validation.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class EvidenceItem(BaseModel):
    capability: str
    source_file: str
    media_type: str
    location: str = "N/A"
    observation: str
    evidence_strength: str = Field(default="moderate", description="strong, moderate, weak")

class DemonstratedCapability(BaseModel):
    capability: str
    confidence: str = Field(default="medium", description="high, medium, low, unknown")
    evidence: List[EvidenceItem] = Field(default_factory=list)

class ArtistIntelligenceRecord(BaseModel):
    artist_id: str
    artist_name: str
    category: str
    profile_claims: List[str] = Field(default_factory=list)
    demonstrated_capabilities: List[DemonstratedCapability] = Field(default_factory=list)
    category_dimensions: Dict[str, Any] = Field(default_factory=dict)
    unknowns: List[str] = Field(default_factory=list)
    media_summary: Dict[str, Any] = Field(default_factory=dict)

class BriefAnalysis(BaseModel):
    brief_id: str
    title: str
    raw_text: str
    interpreted_intent: str
    explicit_constraints: List[str] = Field(default_factory=list)
    reasonable_assumptions: List[str] = Field(default_factory=list)
    contradictions: List[str] = Field(default_factory=list)
    unknowns: List[str] = Field(default_factory=list)
    required_capabilities: List[str] = Field(default_factory=list)

class RefinementQuestion(BaseModel):
    question: str
    why_it_matters: str
    possible_answer_changes: str
    expected_ranking_impact: str

class RecommendationItem(BaseModel):
    rank: int
    artist_id: str
    artist_name: str
    category: str
    score: float
    why_match: str
    matching_capabilities: List[str] = Field(default_factory=list)
    supporting_evidence: List[EvidenceItem] = Field(default_factory=list)
    tradeoffs: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    uncertainty: List[str] = Field(default_factory=list)

class BriefRecommendation(BaseModel):
    brief_id: str
    title: str
    interpreted_intent: str
    explicit_constraints: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    contradictions: List[str] = Field(default_factory=list)
    unknowns: List[str] = Field(default_factory=list)
    top_recommendations: List[RecommendationItem] = Field(default_factory=list)
    refinement_questions: List[RefinementQuestion] = Field(default_factory=list)

class RankChange(BaseModel):
    artist_id: str
    artist_name: str
    old_rank: Optional[int] = None
    new_rank: Optional[int] = None
    reason: str
    supporting_evidence: List[EvidenceItem] = Field(default_factory=list)

class UpdatedRecommendationRecord(BaseModel):
    brief_id: str
    follow_up_update: str
    previous_ranking: List[RecommendationItem] = Field(default_factory=list)
    updated_ranking: List[RecommendationItem] = Field(default_factory=list)
    changes: List[RankChange] = Field(default_factory=list)


def save_jsonl(records: List[BaseModel | Dict[str, Any]], filepath: str | Path) -> None:
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        for r in records:
            if isinstance(r, BaseModel):
                data = r.model_dump()
            else:
                data = r
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

def load_jsonl(filepath: str | Path) -> List[Dict[str, Any]]:
    filepath = Path(filepath)
    records = []
    if not filepath.exists():
        return records
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records

def save_json(data: BaseModel | Dict[str, Any] | List[Any], filepath: str | Path) -> None:
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, BaseModel):
        export_data = data.model_dump()
    elif isinstance(data, list):
        export_data = [item.model_dump() if isinstance(item, BaseModel) else item for item in data]
    else:
        export_data = data
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)

def load_json(filepath: str | Path) -> Any:
    filepath = Path(filepath)
    if not filepath.exists():
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
