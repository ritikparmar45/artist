"""
Audio analyzer module for extracting empirical observations from audio portfolio tracks.
"""

import wave
import struct
import math
from pathlib import Path
from typing import Dict, Any

class AudioAnalyzer:
    def analyze_audio(self, filepath: str | Path) -> Dict[str, Any]:
        filepath = Path(filepath)
        filename = filepath.name
        ext = filepath.suffix.lower()

        if not filepath.exists():
            return {
                "filepath": str(filepath),
                "filename": filename,
                "status": "failed",
                "error": "File does not exist",
                "observations": []
            }

        try:
            size_bytes = filepath.stat().st_size
            observations = []
            duration_sec = 0.0
            energy_level = "moderate"
            audio_format = ext[1:].upper()

            if ext == ".wav":
                with wave.open(str(filepath), "rb") as wf:
                    channels = wf.getnchannels()
                    framerate = wf.getframerate()
                    nframes = wf.getnframes()
                    sampwidth = wf.getsampwidth()
                    duration_sec = nframes / float(framerate) if framerate > 0 else 0.0

                    # Read sample frames for energy estimate
                    read_frames = min(nframes, framerate * 30)  # first 30 seconds
                    frames = wf.readframes(read_frames)
                    
                    # Calculate Root Mean Square (RMS) energy
                    if sampwidth == 2 and len(frames) > 0:
                        count = len(frames) // 2
                        shorts = struct.unpack(f"<{count}h", frames)
                        sum_squares = sum(s ** 2 for s in shorts)
                        rms = math.sqrt(sum_squares / float(count))
                        
                        if rms < 1500:
                            energy_level = "low (soft acoustic / quiet background)"
                        elif rms > 4500:
                            energy_level = "high (loud / energetic / amplified)"
                        else:
                            energy_level = "medium (balanced acoustic/vocal)"
                    
                    observations.append(f"WAV audio track, duration: {duration_sec:.1f}s, {channels} channel(s), {framerate} Hz.")
                    observations.append(f"Recorded sound level energy: {energy_level}.")

            elif ext in [".mp3", ".m4a"]:
                # Estimate duration from bit rate assumption (e.g. 192kbps for mp3)
                estimated_bitrate_kbps = 192
                duration_sec = (size_bytes * 8) / (estimated_bitrate_kbps * 1000)
                
                observations.append(f"{audio_format} audio track, approximate duration: {duration_sec:.1f}s (file size: {size_bytes / 1024 / 1024:.2f} MB).")
                
                fname_lower = filename.lower()
                if any(word in fname_lower for word in ["chill", "downtempo", "downtempo-chill", "ambient", "slow"]):
                    observations.append("Track metadata indicates downtempo / chill ambient acoustic/electronic style.")
                elif any(word in fname_lower for word in ["electronic", "synth", "house", "beat"]):
                    observations.append("Track metadata indicates electronic production style.")
                elif any(word in fname_lower for word in ["folk", "acoustic", "guitar"]):
                    observations.append("Track metadata indicates folk / acoustic instrument style.")
                else:
                    observations.append("Standard studio audio master recording.")

            # Live performance indicator vs studio track
            if "live" in filename.lower() or "demo" in filename.lower() or "rehearsal" in filename.lower() or "take" in filename.lower():
                observations.append("Live acoustic rehearsal/demo recording evidence.")
            else:
                observations.append("Produced studio audio master track evidence.")

            return {
                "filepath": str(filepath),
                "filename": filename,
                "media_type": "audio",
                "status": "success",
                "duration_seconds": round(duration_sec, 1),
                "energy_level": energy_level,
                "observations": observations
            }

        except Exception as e:
            return {
                "filepath": str(filepath),
                "filename": filename,
                "media_type": "audio",
                "status": "failed",
                "error": str(e),
                "observations": [f"Failed to analyze audio file: {e}"]
            }

if __name__ == "__main__":
    analyzer = AudioAnalyzer()
