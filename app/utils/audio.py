# app/utils/audio.py
import tempfile, subprocess

def extract_wav_from_file(input_path: str) -> str:
    """Converts audio/video to 16kHz mono wav using ffmpeg, returns temp file path."""
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-ac", "1", "-ar", "16000",
        tmp.name
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return tmp.name
    except subprocess.CalledProcessError as e:
        print("[audio] ffmpeg error:", e.stderr.decode())
        return input_path
