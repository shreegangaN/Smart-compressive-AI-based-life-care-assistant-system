# # app/routes/emergency_routes.py
# from flask import Blueprint, request, jsonify
# import uuid
# from datetime import datetime
# from app.services import EmergencyRules, AlertDispatcher
# rules = EmergencyRules()
# alerts = AlertDispatcher()
# # if rules.is_emergency(text): alerts.send_email(...); alerts.send_sms(...)

# emergency_bp = Blueprint("emergency", __name__)

# EMERGENCIES = {}  # in-memory demo store

# @emergency_bp.post("/api/emergency/trigger")
# def trigger_emergency():
#     data = request.get_json(silent=True) or {}
#     ticket = str(uuid.uuid4())
#     EMERGENCIES[ticket] = {
#         "userId": data.get("userId"),
#         "location": data.get("location"),
#         "diagnosis": data.get("diagnosis"),
#         "status": "alerted",
#         "created_at": datetime.utcnow().isoformat(),
#     }
#     return jsonify({"ticketId": ticket, "status": "alerted"})

# @emergency_bp.get("/api/emergency/<ticket_id>")
# def get_emergency(ticket_id):
#     rec = EMERGENCIES.get(ticket_id)
#     if not rec:
#         return {"error": "not found"}, 404
#     return jsonify(rec)
# app/routes/emergency_routes.py
import os
import uuid
import math
import requests
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app

emergency_bp = Blueprint("emergency", __name__)

# In-memory demo store (replace with DB in prod)
EMERGENCIES = {}

# Overpass and Nominatim endpoints (public)
OVERPASS_URL = os.getenv("OVERPASS_URL", "https://overpass-api.de/api/interpreter")
NOMINATIM_REVERSE = os.getenv("NOMINATIM_REVERSE", "https://nominatim.openstreetmap.org/reverse")

def haversine_km(a_lat, a_lon, b_lat, b_lon):
    """Return distance in kilometers."""
    R = 6371.0088
    from math import radians, sin, cos, asin, sqrt
    phi1 = radians(a_lat); phi2 = radians(b_lat)
    dphi = radians(b_lat - a_lat); dl = radians(b_lon - a_lon)
    h = sin(dphi/2)**2 + cos(phi1)*cos(phi2)*sin(dl/2)**2
    return 2 * R * asin(sqrt(h))

def find_nearby_hospitals(lat, lon, radius_m=5000, max_results=10):
    """
    Query Overpass for amenity=hospital within radius_m of lat,lon.
    Returns list of dicts with (name, lat, lon, phone, distance_km).
    """
    try:
        # Overpass query: nodes/ways/relations with amenity=hospital
        q = f"""
        [out:json][timeout:20];
        (
          node(around:{radius_m},{lat},{lon})[amenity=hospital];
          way(around:{radius_m},{lat},{lon})[amenity=hospital];
          relation(around:{radius_m},{lat},{lon})[amenity=hospital];
        );
        out center {max_results};
        """
        r = requests.post(OVERPASS_URL, data={"data": q}, timeout=20)
        r.raise_for_status()
        js = r.json()
        out = []
        for el in js.get("elements", []):
            tags = el.get("tags") or {}
            # center fallback for ways/relation
            if el.get("type") in ("way", "relation"):
                center = el.get("center") or {}
                hlat = center.get("lat") or el.get("lat")
                hlon = center.get("lon") or el.get("lon")
            else:
                hlat = el.get("lat")
                hlon = el.get("lon")
            if hlat is None or hlon is None:
                continue
            phone = tags.get("phone") or tags.get("contact:phone") or tags.get("tel") or None
            name = tags.get("name") or "Hospital"
            dist = haversine_km(lat, lon, float(hlat), float(hlon))
            out.append({
                "name": name,
                "lat": float(hlat),
                "lon": float(hlon),
                "phone": phone,
                "distance_km": round(dist, 3),
                "tags": tags,
            })
        # sort by distance
        out = sorted(out, key=lambda x: x["distance_km"])
        return out
    except Exception as e:
        current_app.logger.error("Overpass error: %s", e)
        return []

def reverse_geocode(lat, lon):
    """Return address dict (display_name, city/town/village) using Nominatim."""
    try:
        params = {"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 10, "addressdetails": 1}
        r = requests.get(NOMINATIM_REVERSE, params=params, headers={"User-Agent": "smart-life-care/1.0"}, timeout=10)
        r.raise_for_status()
        js = r.json()
        address = js.get("address") or {}
        display = js.get("display_name", "")
        city = address.get("city") or address.get("town") or address.get("village") or address.get("state") or ""
        return {"display_name": display, "city": city, "raw": js}
    except Exception as e:
        current_app.logger.error("Nominatim error: %s", e)
        return {"display_name": "", "city": ""}

@emergency_bp.post("/api/emergency/trigger")
def trigger_emergency():
    """
    Body: { userId?, location?: { lat, lng }, diagnosis? }
    Returns: { ticketId, status, maps_link, nearest_hospital?(name, phone, distance_km), city? }
    """
    data = request.get_json(silent=True) or {}
    user_id = data.get("userId")
    loc = data.get("location")
    diagnosis = data.get("diagnosis")
    ticket = str(uuid.uuid4())

    rec = {
        "userId": user_id,
        "location": loc,
        "diagnosis": diagnosis,
        "status": "alerted",
        "created_at": datetime.utcnow().isoformat(),
        "ticketId": ticket,
    }

    maps_link = None
    nearest = None
    city = None

    if isinstance(loc, dict) and "lat" in loc and ("lng" in loc or "lon" in loc):
        lat = float(loc.get("lat"))
        lon = float(loc.get("lng") or loc.get("lon"))
        # reverse geocode to get city
        rg = reverse_geocode(lat, lon)
        city = rg.get("city", "")
        maps_link = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}"
        # find nearby hospitals via Overpass
        hospitals = find_nearby_hospitals(lat, lon, radius_m=8000, max_results=20)
        if hospitals:
            h = hospitals[0]
            nearest = {
                "name": h.get("name"),
                "phone": h.get("phone"),
                "distance_km": h.get("distance_km"),
                "lat": h.get("lat"),
                "lon": h.get("lon"),
                "maps_link": f"https://www.openstreetmap.org/?mlat={h.get('lat')}&mlon={h.get('lon')}#map=16/{h.get('lat')}/{h.get('lon')}"
            }

    # persist in in-memory store
    rec["maps_link"] = maps_link
    rec["nearest_hospital"] = nearest
    rec["city"] = city
    EMERGENCIES[ticket] = rec

    # In production: dispatch SMS / calls / alarms using AlertDispatcher here. (No-op in demo.)

    response = {
        "ticketId": ticket,
        "status": rec["status"],
        "maps_link": maps_link,
        "city": city,
        "nearest_hospital": nearest
    }
    return jsonify(response), 200

@emergency_bp.get("/api/emergency/<ticket_id>")
def get_emergency(ticket_id):
    rec = EMERGENCIES.get(ticket_id)
    if not rec:
        return jsonify({"error": "not found"}), 404
    return jsonify(rec), 200
