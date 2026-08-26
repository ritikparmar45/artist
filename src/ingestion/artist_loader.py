"""
Artist loader module to discover and ingest profile docs and portfolio media files.
"""

import re
from pathlib import Path
from typing import List, Dict, Any
from src.config import ARTIST_PROFILES_DIR
from src.utils.file_utils import read_docx_text, discover_media_files

def parse_artist_folder_name(folder_name: str) -> tuple[str, str]:
    """
    Extract normalized artist_id and clean artist_name from folder name.
    Example: 'P01_Aanya_Rao' -> ('P01', 'Aanya Rao')
             'PO4_Drift' -> ('P04', 'Drift')
             'VO4_Shivam_media' -> ('V04', 'Shivam')
    """
    # Fix letter O used instead of zero 0 in folder names
    folder_normalized = re.sub(r'^([PMV])O(\d)', r'\1 0\2', folder_name, flags=re.IGNORECASE)
    parts = folder_name.split("_")
    
    # ID is usually the first part (e.g. M01, P01, PO4, VO4)
    raw_id = parts[0]
    norm_id = raw_id.upper().replace("PO", "P0").replace("VO", "V0").replace("MO", "M0")
    
    # Name from remaining parts
    name_parts = [p for p in parts[1:] if p.lower() not in ("media", "work", "profile")]
    if name_parts:
        name = " ".join(name_parts)
    else:
        name = norm_id
        
    return norm_id, name

class ArtistLoader:
    def __init__(self, profiles_dir: Path = ARTIST_PROFILES_DIR):
        self.profiles_dir = Path(profiles_dir)

    def load_all_artists(self) -> List[Dict[str, Any]]:
        artists = []
        if not self.profiles_dir.exists():
            print(f"[Warning] Profiles directory not found: {self.profiles_dir}")
            return artists

        categories = ["photographers", "musicians", "video_editors"]
        for cat in categories:
            cat_dir = self.profiles_dir / cat
            if not cat_dir.exists():
                continue
            
            # Category display name
            cat_singular = cat[:-1] if cat.endswith("s") else cat
            if cat_singular == "video_editor":
                cat_singular = "video_editor"

            for artist_folder in sorted(cat_dir.iterdir()):
                if not artist_folder.is_dir() or artist_folder.name.startswith("."):
                    continue

                artist_id, artist_name = parse_artist_folder_name(artist_folder.name)
                
                # Find profile docx
                docx_files = list(artist_folder.glob("*.docx"))
                profile_raw_text = ""
                if docx_files:
                    profile_raw_text = read_docx_text(docx_files[0])

                # Discover portfolio media (handles 'media' and 'Work' directories)
                media_files = discover_media_files(artist_folder)

                artists.append({
                    "artist_id": artist_id,
                    "folder_name": artist_folder.name,
                    "artist_name": artist_name,
                    "category": cat_singular,
                    "category_group": cat,
                    "profile_docx_path": str(docx_files[0]) if docx_files else None,
                    "profile_text": profile_raw_text,
                    "media_files": media_files
                })

        return sorted(artists, key=lambda x: x["artist_id"])

if __name__ == "__main__":
    loader = ArtistLoader()
    results = loader.load_all_artists()
    print(f"Loaded {len(results)} artists.")
    for a in results:
        print(f"[{a['artist_id']}] {a['artist_name']} ({a['category']}) - {len(a['media_files'])} media files")
