"""
Video analyzer module for extracting empirical observations from video assets using keyframe sampling.
"""

import cv2
from pathlib import Path
from typing import Dict, Any, List
from PIL import Image
import numpy as np

class VideoAnalyzer:
    def analyze_video(self, filepath: str | Path, sample_count: int = 5) -> Dict[str, Any]:
        filepath = Path(filepath)
        filename = filepath.name

        if not filepath.exists():
            return {
                "filepath": str(filepath),
                "filename": filename,
                "status": "failed",
                "error": "File does not exist",
                "observations": []
            }

        try:
            cap = cv2.VideoCapture(str(filepath))
            if not cap.isOpened():
                return {
                    "filepath": str(filepath),
                    "filename": filename,
                    "media_type": "video",
                    "status": "failed",
                    "error": "OpenCV failed to open video container",
                    "observations": ["Failed to open video container."]
                }

            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration_sec = total_frames / fps if (fps and fps > 0) else 0.0

            aspect_ratio = width / height if height > 0 else 1.0
            if aspect_ratio < 0.75:
                ratio_label = "vertical (9:16 social reel format)"
                is_vertical = True
            elif 0.75 <= aspect_ratio <= 1.25:
                ratio_label = "square (1:1 aspect ratio)"
                is_vertical = False
            else:
                ratio_label = "widescreen (16:9 cinematic format)"
                is_vertical = False

            # Representative keyframe selection
            selected_keyframes = []
            frame_indices = []
            if total_frames > 0:
                percentages = [0.10, 0.30, 0.50, 0.70, 0.90]
                frame_indices = [max(0, min(int(total_frames * p), total_frames - 1)) for p in percentages]
            
            sampled_frames_data = []
            prev_frame_gray = None
            diff_scores = []

            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret and frame is not None:
                    timestamp = idx / fps if (fps and fps > 0) else 0.0
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    mean_val = float(np.mean(gray))

                    if prev_frame_gray is not None and prev_frame_gray.shape == gray.shape:
                        diff = cv2.absdiff(gray, prev_frame_gray)
                        diff_scores.append(float(np.mean(diff)))
                    prev_frame_gray = gray

                    sampled_frames_data.append({
                        "frame_index": idx,
                        "timestamp_seconds": round(timestamp, 2),
                        "mean_brightness": round(mean_val, 1)
                    })

            cap.release()

            # Pacing estimate
            avg_diff = float(np.mean(diff_scores)) if diff_scores else 0.0
            if avg_diff > 25.0:
                pacing_label = "fast-paced (high visual motion / quick cuts)"
            elif avg_diff > 10.0:
                pacing_label = "moderate pacing (balanced cuts)"
            else:
                pacing_label = "steady / long-take pacing"

            observations = []
            observations.append(f"Video resolution: {width}x{height} pixels ({ratio_label}), duration: {duration_sec:.1f}s.")
            observations.append(f"Pacing & Motion: {pacing_label}.")
            
            if is_vertical:
                observations.append("Optimized vertical 9:16 layout suitable for mobile reels and social content.")
            else:
                observations.append("Horizontal 16:9 layout suitable for widescreen film and broadcast content.")

            sampling_rationale = (
                f"Sampled {len(sampled_frames_data)} keyframes across video duration "
                f"(timestamps: {[f['timestamp_seconds'] for f in sampled_frames_data]}s) "
                f"to evaluate pacing, framing, and aspect ratio."
            )

            return {
                "filepath": str(filepath),
                "filename": filename,
                "media_type": "video",
                "status": "success",
                "width": width,
                "height": height,
                "duration_seconds": round(duration_sec, 1),
                "aspect_ratio": round(aspect_ratio, 2),
                "ratio_label": ratio_label,
                "is_vertical": is_vertical,
                "pacing_label": pacing_label,
                "sampling_rationale": sampling_rationale,
                "sampled_keyframes": sampled_frames_data,
                "observations": observations
            }

        except Exception as e:
            return {
                "filepath": str(filepath),
                "filename": filename,
                "media_type": "video",
                "status": "failed",
                "error": str(e),
                "observations": [f"Failed to analyze video file: {e}"]
            }

if __name__ == "__main__":
    analyzer = VideoAnalyzer()
