# app/utils/video.py
import os, cv2, tempfile, subprocess

def extract_audio_from_video(video_path: str) -> str:
    """Extracts audio track from video into a wav file."""
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    cmd = ["ffmpeg", "-y", "-i", video_path, "-q:a", "0", "-map", "a", tmp.name]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return tmp.name
    except Exception as e:
        print("[video] ffmpeg extract audio error:", e)
        return ""

def extract_frames(video_path: str, every_n: int = 30, max_frames: int = 10):
    """Yields every_n-th frame from video, up to max_frames."""
    cap = cv2.VideoCapture(video_path)
    frames = []
    count = 0
    while cap.isOpened() and len(frames) < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        if count % every_n == 0:
            frames.append(frame)
        count += 1
    cap.release()
    return frames
