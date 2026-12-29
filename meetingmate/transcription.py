from pathlib import Path
import subprocess
import tempfile
import os

def _audio_for_transcription(path):
    path = Path(path)
    if path.suffix.lower() in {".wav", ".mp3", ".m4a", ".flac", ".ogg"}:
        return str(path), None
    # Video support requires FFmpeg installed and available on PATH.
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    cmd = ["ffmpeg", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", tmp.name]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return tmp.name, tmp.name
    except FileNotFoundError:
        raise RuntimeError("Video transcription needs FFmpeg. Install FFmpeg and add it to PATH.")
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("Could not extract audio from this video. Check that FFmpeg supports the file.") from exc

def transcribe(path, model_name="small", progress=None):
    audio_path, temp_path = _audio_for_transcription(path)
    try:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise RuntimeError("faster-whisper is not installed. Run: pip install faster-whisper") from exc
        if progress:
            progress("Loading speech recognition model… (first run may download model files)")
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        segments, info = model.transcribe(audio_path, beam_size=5, vad_filter=True)
        lines = []
        for segment in segments:
            text = segment.text.strip()
            if text:
                lines.append(f"[{segment.start:06.1f}s] {text}")
        return "\n".join(lines), getattr(info, "language", "unknown")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
