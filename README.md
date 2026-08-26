# Sekeron Artist Intelligence & Recommendation System

An evidence-led, reproducible AI system built for the **Sekeron AI Intern Stage 3 Practical Assessment**.

The system evaluates 15 creative artists across Photographers, Musicians, and Video Editors by strictly separating unverified profile claims from empirical portfolio media evidence. It matches artists to incomplete client briefs, recommends the top 2 candidates per brief with evidence explanations, and algorithmically re-ranks candidates when client brief updates arrive.

---

## Architecture Overview

```
project/
├── Data set-20260824T115447Z-1-001/Data set/
│   ├── artist_profiles/      # 15 artist profile folders across 3 categories
│   ├── hirer_conversations/  # 4 client brief conversation text files
│   └── follow_up_update/     # 1 follow-up client update text file
├── src/
│   ├── config.py             # Global configuration & category taxonomies
│   ├── main.py               # Main CLI execution pipeline
│   ├── ingestion/            # Profile docx & media discovery loaders
│   ├── media/                # Image, Audio, Video selective analyzers
│   ├── intelligence/         # Claims vs evidence extractor & confidence evaluator
│   ├── recommendation/       # Brief parser, matcher, ranker, and re-ranker
│   ├── validation/           # Automated schema & integrity validation suite
│   └── utils/                # File I/O and Pydantic JSON/JSONL helpers
├── outputs/                  # Generated JSON/JSONL artifacts
├── tests/                    # Unit test suite
├── decision_note.md          # Architectural decisions & scope documentation
├── AI_USAGE.md               # Honest AI tool usage disclosure
├── requirements.txt          # Pinned project dependencies
├── .env.example              # API configuration template
└── README.md                 # Project documentation
```

---

## Key Features

1. **Empirical Evidence vs. Claims Separation**:
   Identifies self-declared bio claims in `.docx` files and verifies them against 104 portfolio images, audio tracks, and video clips.
2. **Selective Media Sampling**:
   - **Videos**: Samples 5 keyframes (10%, 30%, 50%, 70%, 90% timestamps) using OpenCV to measure aspect ratio (9:16 vertical vs 16:9 widescreen) and visual motion without heavy frame decoding.
   - **Audio**: Measures duration, sample rate, and RMS energy levels (low volume acoustic vs high energy band).
   - **Images**: Evaluates dimensions, color warmth, brightness, and background setup (studio vs outdoor/event).
3. **Transparent Confidence & Uncertainty**:
   Assigns explicit confidence ratings (`HIGH`, `MEDIUM`, `LOW`, `UNKNOWN`) based on evidence volume and directness. Unproven claims are flagged as `UNKNOWN`.
4. **Hybrid Evidence-Backed Matching & Scoring**:
   $$\text{Final Score} = \left( R_{\text{match}} \times 0.45 + E_{\text{strength}} \times 0.35 + C_{\text{conf}} \times 0.20 \right) \times (1 - P_{\text{penalty}})$$
5. **Algorithmic Re-ranking**:
   Processes follow-up updates (`01_cafe_music_update.txt`) dynamically, re-evaluating candidate fit and generating before/after ranking comparisons.
6. **Robust Error Handling**:
   Handles folder naming anomalies (`PO4_Drift`, `VO4_Shivam_media`) and corrupted/unreadable media gracefully without crashing.

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- Virtual environment (recommended)

### Environment Setup
```bash
# Clone or navigate to project directory
cd artist

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install pinned dependencies
pip install -r requirements.txt
```

---

## Reproducible Run Command

To execute the entire end-to-end pipeline, generate all required output artifacts, and run automated validation checks, execute:

```bash
python -m src.main
```

### Running Unit Tests
```bash
python -m unittest discover tests
```

---

## Generated Output Files

Running `python -m src.main` produces the following artifacts in `outputs/`:

1. `outputs/artist_intelligence.jsonl`
   Contains 15 JSON objects (one per artist) detailing profile claims, demonstrated capabilities, supporting evidence items, category dimensions, unknowns, and media processing summary.
2. `outputs/recommendations.json`
   Contains top 2 recommended artists for all 4 client briefs with scores, evidence links, trade-offs, uncertainty, and max 2 high-impact refinement questions.
3. `outputs/updated_recommendation.json`
   Contains before/after ranking comparison and change explanations for Brief 01 following the launch night update.

---

## Execution Summary & Results

- **Artists Processed**: 15 / 15
- **Briefs Processed**: 4 / 4
- **Media Assets Analyzed**: 104
- **Media Failures**: 0
- **Validation Status**: `PASSED`

### Key Recommendations Summary

| Brief | Target Category | Rank 1 Artist | Rank 2 Artist |
|---|---|---|---|
| **Brief 01** (Cafe Music) | Musician | `M01` Meera Arjun (0.815) | `M03` Raghav Sen (0.815) |
| **Brief 02** (Skincare Launch) | Photographer | `P02` Kabir Mehta (0.815) | `P01` Aanya Rao (0.582) |
| **Brief 03** (Food Pop-up Reel) | Video Editor | `V01` Nisha Kapoor (0.815) | `V04` Shivam (0.522) |
| **Brief 04** (Leadership Off-site) | Photographer | `P01` Aanya Rao (0.815) | `P03` Leena Thomas (0.611) |

### Re-ranking Results (Brief 01 Update: Cafe Launch Feature)
- **Rank 1**: `M01` Meera Arjun (Maintained Rank #1 — supported by `MA_upbeat_medley_rehearsal.wav` proving lively feature set capability).
- **Rank 2**: `M04` KillRush (Moved from unranked to Rank #2 — live band video evidence matches 45-min launch headline performance requirement within updated 15k budget).
- **Rank 3**: `M03` Raghav Sen (Dropped from Rank #2 to #3 — solo acoustic ballad format less suited for headline launch moment).

---

## Project Specifications & Effort

- **Approximate Actual Time Spent**: ~2.5 hours
- **Paid API Dependencies**: None required (runs fully offline deterministically)
- **External Web Scraping**: None
- **Model Training**: None
