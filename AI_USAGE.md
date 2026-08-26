# AI Usage Disclosure — Sekeron Artist Intelligence & Recommendation System

## Overview
This document honestly outlines the utilization of AI tools, coding assistants, models, and personal verification throughout the development of the **Sekeron AI Intern Stage 3 Practical Assessment**.

## AI Tools & Models Used
- **AI Coding Assistant**: Antigravity AI Assistant (powered by Google Gemini 3.6 Flash / 2.5 models) for pair-programming, module generation, and test suite creation.
- **Local Deterministic Analysis**: OpenCV (cv2) keyframe extractor, Pillow image analysis, Wave audio sample parser, and ElementTree WordprocessingML reader.

## What AI Generated
1. **Module Scaffolding**: Initial draft boilerplate for dataset ingestion, Pydantic schemas, and media analyzers.
2. **Taxonomy & Schema Mapping**: Structuring category-specific capability dimensions for Photographers, Musicians, and Video Editors based on dataset inspection.
3. **Refinement Questions Generator**: Framing high-impact clarification questions and documenting their expected ranking impact.
4. **Documentation**: First drafts of `decision_note.md`, `README.md`, and unit tests.

## What AI Analyzed
- Extracted profile self-claims from `.docx` profile documents.
- Processed text transcripts of the 4 hirer brief conversations (`01_cafe_music_whatsapp.txt`, `02_skincare_photography_chat.txt`, `03_vertical_video_email.txt`, `04_leadership_event_photos.txt`) and follow-up update (`01_cafe_music_update.txt`).

## What Was Personally Verified & Modified
- **Dataset Structure & Anomalies**:
  - Handled folder naming inconsistencies (`PO4_Drift`, `VO4_Shivam_media` using letter 'O' instead of digit '0').
  - Resolved `VO4_Shivam_media` profile claiming "Portfolio: Not provided" while the directory actually contained 9 portfolio work files in `Work/`.
  - Identified `V03_Rahul_Gupta` folder naming vs. docx profile declaring `V03 / Tara D'Souza`.
- **Selective Media Strategy**:
  - Implemented 5-keyframe sampling for videos to avoid unnecessary frame decoding.
  - Implemented RMS energy analysis for WAV audio tracks.
- **Scoring & Ranking Formula**:
  - Designed the hybrid scoring equation $Score = (R_{match} \times 0.45 + E_{strength} \times 0.35 + C_{conf} \times 0.20) \times (1 - P_{penalty})$ to ensure deterministic, evidence-backed rankings.
- **Re-Ranking Logic**:
  - Verified that Brief 01 follow-up update correctly elevates `M01` (backed by `MA_upbeat_medley_rehearsal.wav`) and `M04` (backed by live video clips) over `M03` (solo acoustic ballad).

## Important Limitations
- Audio feature extraction uses standard WAV sample frame analysis and duration metadata; complex genre classification relies on acoustic energy profiles and metadata.
- Video analysis uses keyframe visual sampling and aspect ratio classification; full object detection models are omitted to maintain sub-second execution without paid GPU overhead.
