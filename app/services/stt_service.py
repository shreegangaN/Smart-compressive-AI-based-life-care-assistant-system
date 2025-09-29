# import os, tempfile, logging
# from typing import Optional, Tuple
# from faster_whisper import WhisperModel
# from pydub import AudioSegment
# from config import AppConfig

# # Silence noisy logs
# for lg in ["ctranslate2", "huggingface_hub", "faster_whisper", "urllib3"]:
#     logging.getLogger(lg).setLevel(logging.ERROR)

# class SpeechToText:
#     def __init__(self, cfg: Optional[AppConfig] = None):
#         self.cfg = cfg or AppConfig()
#         model_name = self.cfg.WHISPER_MODEL or "base"
#         self.model = WhisperModel(
#             model_name,
#             device="cpu",
#             compute_type="int8_float32",  # CPU-friendly
#         )

#     def _ensure_wav_16k_mono(self, in_path: str) -> str:
#         ffmpeg_bin = os.getenv("FFMPEG_BIN")
#         if ffmpeg_bin:
#             AudioSegment.converter = ffmpeg_bin
#         audio = AudioSegment.from_file(in_path)
#         audio = audio.set_channels(1).set_frame_rate(16000)
#         fd, wav_path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
#         audio.export(wav_path, format="wav")
#         return wav_path

#     def transcribe(self, media_path: str, lang_hint: Optional[str] = None) -> Tuple[str, str]:
#         wav_path = self._ensure_wav_16k_mono(media_path)
#         try:
#             segments, info = self.model.transcribe(
#                 wav_path,
#                 language=lang_hint or None,  # None = auto-detect
#                 vad_filter=True,
#                 beam_size=5,
#                 best_of=5,
#             )
#             text = " ".join(seg.text.strip() for seg in segments).strip()
#             lang = (info.language or (lang_hint or "en")).lower()
#             return text, lang
#         finally:
#             try: os.remove(wav_path)
#             except Exception: pass
# app/services/stt_service.py
import os, tempfile, logging
from typing import Optional, Tuple
from faster_whisper import WhisperModel
from pydub import AudioSegment
from config import AppConfig

for lg in ["ctranslate2", "huggingface_hub", "faster_whisper", "urllib3"]:
    logging.getLogger(lg).setLevel(logging.ERROR)

class SpeechToText:
    def __init__(self, cfg: Optional[AppConfig] = None):
        self.cfg = cfg or AppConfig()
        model_name = self.cfg.WHISPER_MODEL or "base"  # "base" is lighter; "small" if your CPU/GPU can handle
        self.model = WhisperModel(model_name, device="cpu", compute_type="int8_float32")

    def _ensure_wav_16k_mono(self, in_path: str) -> str:
        ffmpeg_bin = os.getenv("FFMPEG_BIN")
        if ffmpeg_bin:
            AudioSegment.converter = ffmpeg_bin
        audio = AudioSegment.from_file(in_path)
        audio = audio.set_channels(1).set_frame_rate(16000)
        fd, wav_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        audio.export(wav_path, format="wav")
        return wav_path

    def transcribe(self, media_path: str, lang_hint: Optional[str] = None) -> Tuple[str, str]:
        wav_path = self._ensure_wav_16k_mono(media_path)
        try:
            segments, info = self.model.transcribe(
                wav_path,
                language=lang_hint or None,  # None = auto-detect; pass "kn" to bias Kannada
                vad_filter=True,
                beam_size=5,
                best_of=5,
            )
            text = " ".join(seg.text.strip() for seg in segments).strip()
            lang = (info.language or (lang_hint or "en")).lower()
            return text, lang
        finally:
            try: os.remove(wav_path)
            except Exception: pass
