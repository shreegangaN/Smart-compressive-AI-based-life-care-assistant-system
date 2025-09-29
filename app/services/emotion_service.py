# app/services/emotion_service.py
# app/services/emotion_service.py
from __future__ import annotations

import base64
import io
import logging
from typing import Any, Dict, Optional

# Keep logs quiet
for name in ["fer", "deepface"]:
    logging.getLogger(name).setLevel(logging.ERROR)

class EmotionAnalyzer:
    """
    Attempts FER first (lighter), then DeepFace if available.
    If neither is installed or anything fails, returns a neutral fallback.

    analyze(image_b64) -> { engine, emotion, confidence }
    """

    def __init__(self, prefer: str = "fer", use_mtcnn: bool = False) -> None:
        self._engine_name: Optional[str] = None
        self._fer = None
        self._deepface = None

        # Try preferred engine first
        if prefer.lower() == "deepface":
            self._try_init_deepface()
            if not self._deepface:
                self._try_init_fer(use_mtcnn=use_mtcnn)
        else:
            self._try_init_fer(use_mtcnn=use_mtcnn)
            if not self._fer:
                self._try_init_deepface()

        if self._fer:
            self._engine_name = "fer"
        elif self._deepface:
            self._engine_name = "deepface"

    # ------------------------ init helpers ------------------------

    def _try_init_fer(self, use_mtcnn: bool = False) -> None:
        """
        FER can pull 'moviepy' for video utils; we don't use video here.
        If 'moviepy' is missing, some FER versions still import fine.
        """
        try:
            from fer import FER  # type: ignore
            # mtcnn=True needs extra deps; keep it False for lightweight demo
            self._fer = FER(mtcnn=use_mtcnn)
        except Exception:
            self._fer = None  # silent; we'll fall back

    def _try_init_deepface(self) -> None:
        try:
            from deepface import DeepFace  # type: ignore
            self._deepface = DeepFace
        except Exception:
            self._deepface = None  # silent; we'll fall back

    # ------------------------ utils ------------------------

    @staticmethod
    def _decode_b64_image(image_b64: str):
        """
        Accepts data URLs or pure base64; returns raw bytes in a BytesIO.
        """
        if "," in image_b64:
            image_b64 = image_b64.split(",", 1)[1]
        raw = base64.b64decode(image_b64)
        return io.BytesIO(raw)

    @staticmethod
    def _bytes_to_cv2(bio: io.BytesIO):
        """
        Convert BytesIO -> OpenCV BGR ndarray safely.
        """
        try:
            import numpy as np  # type: ignore
            import cv2  # type: ignore
        except Exception:
            return None, None  # cv2/numpy not installed
        data = np.frombuffer(bio.read(), dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        return img, cv2

    # ------------------------ public API ------------------------

    def analyze(self, image_b64: str) -> Dict[str, Any]:
        """
        Returns: { engine: str, emotion: str, confidence: float }
        - engine: "fer" | "deepface" | "fallback"
        """
        # Decode once; if an engine fails we re-decode (fresh stream)
        try:
            # Try FER
            if self._fer:
                bio = self._decode_b64_image(image_b64)
                img, cv2 = self._bytes_to_cv2(bio)
                if img is not None:
                    try:
                        # FER returns list of detections: [{box, emotions:{...}}, ...]
                        dets = self._fer.detect_emotions(img)
                        if dets:
                            emotions = dets[0].get("emotions", {}) or {}
                            if emotions:
                                emo = max(emotions, key=emotions.get)
                                conf = float(emotions[emo])
                                return {"engine": "fer", "emotion": emo, "confidence": conf}
                    except Exception:
                        pass  # fall through to DeepFace/fallback

            # Try DeepFace
            if self._deepface:
                bio = self._decode_b64_image(image_b64)  # re-read fresh
                img, cv2 = self._bytes_to_cv2(bio)
                if img is not None:
                    try:
                        # DeepFace analyze accepts ndarray via img_path arg in recent versions
                        res = self._deepface.analyze(
                            img_path=img,
                            actions=["emotion"],
                            enforce_detection=False
                        )
                        # DeepFace sometimes returns list
                        if isinstance(res, list) and res:
                            res = res[0]
                        emotions = res.get("emotion", {}) or {}
                        if emotions:
                            emo = res.get("dominant_emotion") or max(emotions, key=emotions.get)
                            conf = float(emotions.get(emo, 0.0))
                            return {"engine": "deepface", "emotion": emo, "confidence": conf}
                    except Exception:
                        pass  # fall through to fallback

        except Exception:
            # Completely silent; we only return a safe fallback below
            pass

        # Final fallback: neutral
        return {"engine": "fallback", "emotion": "neutral", "confidence": 0.5}
