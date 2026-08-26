"""
Utility functions for file handling, docx parsing, and media discovery.
"""

import os
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Any, Tuple

IGNORE_FILES = {".ds_store", "desktop.ini", "thumbs.db", ".gitignore"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}

def read_docx_text(filepath: str | Path) -> str:
    """
    Extract clean plain text from a .docx file without requiring external C libraries.
    """
    filepath = Path(filepath)
    if not filepath.exists():
        return ""
    try:
        with zipfile.ZipFile(filepath) as z:
            xml_content = z.read("word/document.xml")
            tree = ET.fromstring(xml_content)
            # WordprocessingML namespace
            namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            paragraphs = []
            for p in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
                texts = [node.text for node in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text]
                if texts:
                    paragraphs.append("".join(texts))
            return "\n".join(paragraphs)
    except Exception as e:
        return f"[Error reading docx: {e}]"

def discover_media_files(media_dir: str | Path) -> List[Dict[str, Any]]:
    """
    Recursively discover all portfolio media files in a directory.
    Returns list of metadata dicts.
    """
    media_dir = Path(media_dir)
    if not media_dir.exists():
        return []

    media_files = []
    for root, _, files in os.walk(media_dir):
        for f in sorted(files):
            if f.lower() in IGNORE_FILES or f.startswith("."):
                continue
            fp = Path(root) / f
            ext = fp.suffix.lower()
            media_type = "unknown"
            if ext in IMAGE_EXTENSIONS:
                media_type = "image"
            elif ext in VIDEO_EXTENSIONS:
                media_type = "video"
            elif ext in AUDIO_EXTENSIONS:
                media_type = "audio"
            
            if media_type != "unknown":
                media_files.append({
                    "filename": f,
                    "filepath": str(fp),
                    "relative_path": os.path.relpath(fp, media_dir.parent),
                    "media_type": media_type,
                    "extension": ext,
                    "size_bytes": fp.stat().st_size
                })
    return media_files

def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
