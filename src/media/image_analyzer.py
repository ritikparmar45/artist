"""
Image analyzer module for extracting empirical observations from image portfolio assets.
"""

from pathlib import Path
from typing import Dict, Any
from PIL import Image, ImageStat

class ImageAnalyzer:
    def analyze_image(self, filepath: str | Path) -> Dict[str, Any]:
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
            with Image.open(filepath) as img:
                width, height = img.size
                format_str = img.format
                mode = img.mode

                # Aspect ratio classification
                aspect_ratio = width / height if height > 0 else 1.0
                if 0.75 <= aspect_ratio <= 1.25:
                    ratio_label = "square (1:1 approx)"
                elif aspect_ratio < 0.75:
                    ratio_label = "vertical (portrait orientation)"
                else:
                    ratio_label = "horizontal (landscape orientation)"

                # Color & Brightness stats
                img_rgb = img.convert("RGB")
                stat = ImageStat.Stat(img_rgb)
                mean_r, mean_g, mean_b = stat.mean[:3]
                brightness = (mean_r + mean_g + mean_b) / 3.0

                # Warmth / Warm tone estimate
                warmth = mean_r - mean_b

                # Saturation estimate (stddev of color channels)
                stddev = stat.stddev[:3]
                color_var = sum(stddev) / 3.0

                observations = []
                observations.append(f"Image dimensions: {width}x{height} pixels ({ratio_label}).")
                
                if brightness > 180:
                    lighting_obs = "High brightness lighting, clean bright background."
                elif brightness < 80:
                    lighting_obs = "Low-light / moody indoor lighting."
                else:
                    lighting_obs = "Balanced natural / studio lighting."
                observations.append(lighting_obs)

                if warmth > 15:
                    observations.append("Warm color temperature palette.")
                elif warmth < -10:
                    observations.append("Cool color temperature palette.")

                # Studio vs Outdoor/Event heuristic
                if color_var < 35 and brightness > 170:
                    observations.append("Minimalist studio setup background detected.")
                elif color_var > 60:
                    observations.append("Complex visual scene with varied color distribution (event/lifestyle/outdoor scene).")

                return {
                    "filepath": str(filepath),
                    "filename": filename,
                    "media_type": "image",
                    "status": "success",
                    "width": width,
                    "height": height,
                    "aspect_ratio": round(aspect_ratio, 2),
                    "ratio_label": ratio_label,
                    "brightness": round(brightness, 1),
                    "warmth": round(warmth, 1),
                    "color_variation": round(color_var, 1),
                    "observations": observations
                }

        except Exception as e:
            return {
                "filepath": str(filepath),
                "filename": filename,
                "media_type": "image",
                "status": "failed",
                "error": str(e),
                "observations": [f"Failed to analyze image file: {e}"]
            }

if __name__ == "__main__":
    analyzer = ImageAnalyzer()

