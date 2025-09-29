# app/services/doctor_service.py
import os, json
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]   # .../app
DATA_PATH = APP_DIR / "data" / "doctors.json"

OSM_BASE = os.getenv("OSM_BASE_URL", "https://overpass-api.de/api/interpreter")
GOOGLE_MAPS_KEY = os.getenv("GOOGLE_MAPS_KEY")  # optional, unused here

def _normalize_doc(d: Dict[str, Any]) -> Dict[str, Any]:
    # accept either "specialization" or "specialty"
    specialization = d.get("specialization") or d.get("specialty") or "General"
    lat = d.get("lat")
    lon = d.get("lon") if "lon" in d else d.get("lng")
    try: lat = float(lat) if lat is not None else None
    except: lat = None
    try: lon = float(lon) if lon is not None else None
    except: lon = None

    return {
        "id": d.get("id"),
        "name": d.get("name") or "Unknown Doctor",
        "specialization": specialization,
        "address": d.get("address") or d.get("location") or "",
        "lat": lat,
        "lon": lon,
        "phone": d.get("phone") or "",
        "rating": float(d.get("rating", 4.6)),
        "availability": d.get("availability", "Today 4–6 PM"),
        "hospital": d.get("hospital") or "",
        "city": d.get("city") or "",
    }

class DoctorsDirectory:
    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = Path(data_path or DATA_PATH)
        self._docs = self._load_or_seed()

    # ---------- storage ----------
    def _load_or_seed(self) -> List[Dict[str, Any]]:
        if self.data_path.exists():
            with self.data_path.open("r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, list):
                return [_normalize_doc(x) for x in raw]

        # Seed if not present
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        seed = [
            {
                "id": 1,
                "name": "Dr. Asha",
                "specialization": "General Medicine",
                "address": "City Hospital, Bengaluru",
                "lat": 12.9716,
                "lon": 77.5946,
                "phone": "+91-90000-00001"
            }
        ]
        with self.data_path.open("w", encoding="utf-8") as f:
            json.dump(seed, f, ensure_ascii=False, indent=2)
        return [_normalize_doc(x) for x in seed]

    def _atomic_save(self, docs: List[Dict[str, Any]]) -> None:
        tmp = self.data_path.with_suffix(self.data_path.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(docs, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.data_path)

    # ---------- CRUD / queries ----------
    def list_doctors(self) -> List[Dict[str, Any]]:
        return list(self._docs)

    def get(self, doctor_id: int) -> Optional[Dict[str, Any]]:
        for d in self._docs:
            if int(d.get("id", 0)) == int(doctor_id):
                return d
        return None

    def add(self, doc: Dict[str, Any]) -> int:
        next_id = max([int(d.get("id", 0)) for d in self._docs] + [0]) + 1
        doc["id"] = next_id
        self._docs.append(_normalize_doc(doc))
        self._atomic_save(self._docs)
        return next_id

    def search(self, q: Optional[str] = None, specialty: Optional[str] = None) -> List[Dict[str, Any]]:
        res = self._docs
        if q:
            ql = q.lower()
            res = [d for d in res if ql in d["name"].lower()
                   or ql in d["specialization"].lower()
                   or ql in d["address"].lower()
                   or ql in d.get("hospital","").lower()
                   or ql in d.get("city","").lower()]
        if specialty:
            sl = specialty.lower()
            res = [d for d in res if sl in d["specialization"].lower()]
        return res

    # ---------- geospatial helpers (optional) ----------
    @staticmethod
    def _haversine_km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
        from math import radians, sin, cos, asin, sqrt
        lat1, lon1 = a; lat2, lon2 = b
        R = 6371.0088
        phi1 = radians(lat1); phi2 = radians(lat2)
        dphi = radians(lat2 - lat1); dl = radians(lon2 - lon1)
        h = sin(dphi/2)**2 + cos(phi1)*cos(phi2)*sin(dl/2)**2
        return 2 * R * asin(sqrt(h))
