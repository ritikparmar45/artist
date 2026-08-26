"""
Selective media sampling and batch processing manager with robust failure handling.
"""

from typing import List, Dict, Any
from src.media.image_analyzer import ImageAnalyzer
from src.media.audio_analyzer import AudioAnalyzer
from src.media.video_analyzer import VideoAnalyzer

class MediaSelectorManager:
    def __init__(self):
        self.image_analyzer = ImageAnalyzer()
        self.audio_analyzer = AudioAnalyzer()
        self.video_analyzer = VideoAnalyzer()

    def process_artist_media(self, media_files: List[Dict[str, Any]], max_per_type: int = 8) -> Dict[str, Any]:
        """
        Selectively analyze artist media assets and return structured observations and media summary.
        """
        processed = []
        skipped = []
        failed = []

        # Group by type
        by_type = {"image": [], "audio": [], "video": []}
        for m in media_files:
            mtype = m.get("media_type", "unknown")
            if mtype in by_type:
                by_type[mtype].append(m)

        for mtype, files in by_type.items():
            # Select representative sample if count is large
            selected_files = files[:max_per_type]
            skipped_files = files[max_per_type:]
            
            for s in skipped_files:
                skipped.append({
                    "filename": s["filename"],
                    "reason": f"Exceeded max selective sample limit of {max_per_type} for {mtype}"
                })

            for f in selected_files:
                fp = f["filepath"]
                try:
                    if mtype == "image":
                        res = self.image_analyzer.analyze_image(fp)
                    elif mtype == "audio":
                        res = self.audio_analyzer.analyze_audio(fp)
                    elif mtype == "video":
                        res = self.video_analyzer.analyze_video(fp)
                    else:
                        res = {"status": "skipped", "reason": "Unknown media type"}

                    res["relative_path"] = f.get("relative_path", f["filename"])

                    if res.get("status") == "success":
                        processed.append(res)
                    else:
                        failed.append({
                            "filename": f["filename"],
                            "relative_path": f.get("relative_path", f["filename"]),
                            "error": res.get("error", "Unknown error")
                        })
                except Exception as e:
                    failed.append({
                        "filename": f["filename"],
                        "relative_path": f.get("relative_path", f["filename"]),
                        "error": str(e)
                    })

        return {
            "processed": processed,
            "media_summary": {
                "total_discovered": len(media_files),
                "processed_count": len(processed),
                "skipped_count": len(skipped),
                "failed_count": len(failed),
                "skipped": skipped,
                "failed": failed
            }
        }
