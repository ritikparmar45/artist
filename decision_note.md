# Decision Note — Sekeron Artist Intelligence & Recommendation System

## Decision Supported
This system supports creative hirers and talent managers in evaluating, matching, and ranking 15 creative artists (Photographers, Musicians, Video Editors) against incomplete project briefs based strictly on **empirical media evidence** vs. **unverified profile claims**. It also automates transparent re-ranking when client brief requirements evolve.

## First-Version Scope
1. **Dataset Ingestion**: Automated ingestion of 15 artist profile documents (`.docx`) and 120 portfolio media assets (images, audio tracks, video clips).
2. **Artist Intelligence Pipeline**: Separation of profile claims, observable evidence, demonstrated capabilities, and unknowns with transparent evidence references and confidence levels.
3. **Category-Specific Taxonomies**: Tailored capability dimensions for Photographers, Musicians, and Video Editors based on actual dataset inspection.
4. **Selective Media Analysis**: Frame sampling for videos, audio metadata/duration analysis, visual feature analysis for images, with robust exception handling for damaged media.
5. **Hirer Brief Analysis**: Structural extraction of explicit constraints, reasonable assumptions, contradictions, and unknowns for 4 client brief conversations.
6. **Hybrid Matching & Recommendation Engine**: Evidence-backed scoring connecting client constraints $\rightarrow$ demonstrated capabilities $\rightarrow$ evidence strength $\rightarrow$ confidence $\rightarrow$ match score $\rightarrow$ top 2 ranking.
7. **Refinement Questions**: Generation of maximum 2 high-impact questions per brief with documented expected ranking impact.
8. **Follow-Up Processing & Re-ranking**: Algorithmic re-evaluation of client update (`01_cafe_music_update.txt`) producing before/after ranking comparisons and change explanations.
9. **Evidence-Led Outputs**: Generation of `outputs/artist_intelligence.jsonl`, `outputs/recommendations.json`, and `outputs/updated_recommendation.json`.
10. **Validation & Reproducibility**: Suite of automated validation checks and tests executable via a single command (`python -m src.main`).

## Non-Goals
* Frontend user interface or web application.
* Web scraping or external profile enrichment.
* Custom machine learning model training or fine-tuning.
* Cloud deployment, serverless functions, or microservice infrastructure.
* Inference of subjective personal traits (trustworthiness, character, punctuality, reliability, popularity).

## Photographer Dimensions (Empirically Selected)
* **Genre/Subject**: Events/Community, Co-working/Team, Cafe/Hospitality, Product/Skincare, Food, Fashion, Portraits, Architecture/Interiors, Travel, Nature.
* **Environment**: Indoor Studio, Outdoor Natural Lighting, Cafe/Commercial Space.
* **Composition**: Macro/Close-up, Group/Event Framing, Architectural Wide.
* **Aesthetic/Style**: Clean/Minimal, Commercial/Retouched, Atmospheric/Candid.

## Musician Dimensions (Empirically Selected)
* **Performance Format**: Acoustic Duo, 3-Piece Electronic Live Act, Solo Acoustic Singer-Guitarist, Live Acoustic Band.
* **Genre**: Acoustic Folk, Downtempo/Chill Electronic, Pop/Indie Ballad, Live Rock/Acoustic.
* **Sound Level & Energy**: Low-Volume Background (Cafe-friendly), Medium Lounge, High-Energy Headline Set.
* **Vocal & Instrumental**: Acoustic Guitar + Dual Vocals, Electronic Synth + Vocals, Solo Male Vocal + Guitar.

## Video Editor Dimensions (Empirically Selected)
* **Format & Aspect Ratio**: Short-Form Vertical Reels (9:16), Long-Form Widescreen (16:9), Mini Vlogs, BTS Content.
* **Content Focus**: Food & Culinary, Product/Skincare, Interview/Explainer/Corporate, Cinematic Travel/Wedding, Event Recaps.
* **Pacing & Editing Style**: High-Energy Fast-Cut Reel, Clean Storyline/Narrative, Music-Led Pacing, Sound Design & Direction.
* **Technical Attributes**: Captions/Subtitles, Color Grading, Motion Graphics.

## Assumptions
1. Profile `.docx` documents record artist self-claims, while media files constitute empirical proof of capability.
2. Single artist folder represents a single artist entity even if profile body text contains naming discrepancies (e.g. folder `V03_Rahul_Gupta` containing profile text for "Tara D'Souza").
3. Hirer conversations contain incomplete requirements requiring clear separation between explicit facts and reasonable assumptions.
4. Deterministic local feature extractors paired with structured LLM APIs provide 100% reproducible execution.

## Risks & Mitigations
* **Sparse Evidence**: Certain artists have limited portfolio files $\rightarrow$ Mitigated by marking unproven areas as `UNKNOWN` and capping confidence at `LOW`/`MEDIUM`.
* **Damaged / Unreadable Media**: Potential codec errors $\rightarrow$ Mitigated by wrapping media reads in try-catch blocks and tracking skipped/failed media.
* **Incomplete Client Briefs**: Ambiguous parameters $\rightarrow$ Mitigated by identifying `unknowns` and generating high-impact refinement questions.
* **API Failures / Capping**: Network issues or quota limits $\rightarrow$ Mitigated by a fully functional deterministic offline fallback pipeline.
