# app/services/remedy_service.py
from typing import Dict, List

_REMEDIES_EN: Dict[str, List[str]] = {
    "flu": [
        "Rest and stay hydrated",
        "Warm fluids (soup, tea with honey)",
        "Paracetamol for fever/pain (per label)",
    ],
    "migraine": [
        "Dark, quiet room rest",
        "Cold pack on forehead",
        "Hydrate; avoid triggers (strong smells, bright lights)",
    ],
    "general checkup": [
        "Balanced diet and regular sleep",
        "30 minutes light exercise daily",
        "Drink safe, clean water",
    ],
}

# very lightweight Kannada (can be expanded)
_REMEDIES_KN: Dict[str, List[str]] = {
    "flu": [
        "ವಿಶ್ರಾಂತಿ ತೆಗೆದುಕೊಳ್ಳಿ ಮತ್ತು ದೇಹದ ನೀರಿನ ಮಟ್ಟ ಕಾಯ್ದುಕೊಳ್ಳಿ",
        "ಬಿಸಿ ಸೂಪ್/ಟಿ ಕುಡಿಯಿರಿ",
        "ಜ್ವರಕ್ಕೆ ಪ್ಯಾರಾಸಿಟಮಾಲ್ (ಲೇಬಲ್ ಪ್ರಕಾರ)",
    ],
    "migraine": [
        "ಕತ್ತಲೆ, ಶಾಂತ ಕೊಠಡಿಯಲ್ಲಿ ವಿಶ್ರಾಂತಿ",
        "ತುಂಡು ಹಿಮದ ಪ್ಯಾಕ್ ನೆತ್ತಿಯ ಮೇಲೆ",
        "ಜಲಾಪೂರ್ತಿ; ಪ್ರಕಾಶಮಾನ ಬೆಳಕುಗಳನ್ನು ತಪ್ಪಿಸಿ",
    ],
    "general checkup": [
        "ಸಮತೋಲನದ ಆಹಾರ ಮತ್ತು ಸರಿಯಾದ ನಿದ್ದೆ",
        "ಪ್ರತಿದಿನ 30 ನಿಮಿಷ ವ್ಯಾಯಾಮ",
        "ಶುದ್ಧ ನೀರು ಕುಡಿಯಿರಿ",
    ],
}

def get_remedies(disease: str, lang: str = "en"):
    d = (disease or "").lower()
    bank = _REMEDIES_KN if lang.lower().startswith("kn") else _REMEDIES_EN
    return bank.get(d, bank.get("general checkup"))
