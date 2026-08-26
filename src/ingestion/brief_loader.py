"""
Brief loader module to discover and ingest client brief conversations and follow-up updates.
"""

from pathlib import Path
from typing import List, Dict, Any
from src.config import HIRER_CONVERSATIONS_DIR, FOLLOW_UP_UPDATE_DIR

BRIEF_METADATA = {
    "01_cafe_music_whatsapp.txt": {
        "brief_id": "BRIEF_01",
        "title": "Cafe Live Acoustic Music",
        "target_category": "musician"
    },
    "02_skincare_photography_chat.txt": {
        "brief_id": "BRIEF_02",
        "title": "Skincare Product Launch Photography",
        "target_category": "photographer"
    },
    "03_vertical_video_email.txt": {
        "brief_id": "BRIEF_03",
        "title": "Food Pop-up Vertical Reel Editing",
        "target_category": "video_editor"
    },
    "04_leadership_event_photos.txt": {
        "brief_id": "BRIEF_04",
        "title": "Corporate Leadership Off-site Photography",
        "target_category": "photographer"
    }
}

class BriefLoader:
    def __init__(self, conversations_dir: Path = HIRER_CONVERSATIONS_DIR, follow_up_dir: Path = FOLLOW_UP_UPDATE_DIR):
        self.conversations_dir = Path(conversations_dir)
        self.follow_up_dir = Path(follow_up_dir)

    def load_all_briefs(self) -> List[Dict[str, Any]]:
        briefs = []
        if not self.conversations_dir.exists():
            print(f"[Warning] Conversations directory not found: {self.conversations_dir}")
            return briefs

        for txt_file in sorted(self.conversations_dir.glob("*.txt")):
            filename = txt_file.name
            meta = BRIEF_METADATA.get(filename, {
                "brief_id": filename.split("_")[0],
                "title": filename.replace(".txt", "").replace("_", " ").title(),
                "target_category": "unknown"
            })
            
            with open(txt_file, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()

            briefs.append({
                "brief_id": meta["brief_id"],
                "filename": filename,
                "title": meta["title"],
                "target_category": meta["target_category"],
                "filepath": str(txt_file),
                "raw_text": content
            })

        return sorted(briefs, key=lambda x: x["brief_id"])

    def load_follow_up_updates(self) -> List[Dict[str, Any]]:
        updates = []
        if not self.follow_up_dir.exists():
            print(f"[Warning] Follow-up directory not found: {self.follow_up_dir}")
            return updates

        for txt_file in sorted(self.follow_up_dir.glob("*.txt")):
            filename = txt_file.name
            brief_id = "BRIEF_01" if "01" in filename else filename.split("_")[0]
            
            with open(txt_file, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()

            updates.append({
                "brief_id": brief_id,
                "filename": filename,
                "filepath": str(txt_file),
                "raw_text": content
            })

        return updates

if __name__ == "__main__":
    loader = BriefLoader()
    briefs = loader.load_all_briefs()
    updates = loader.load_follow_up_updates()
    print(f"Loaded {len(briefs)} briefs and {len(updates)} follow-up updates.")
    for b in briefs:
        print(f"[{b['brief_id']}] {b['title']} ({b['target_category']})")
    for u in updates:
        print(f"Update for [{u['brief_id']}]: {u['filename']}")
