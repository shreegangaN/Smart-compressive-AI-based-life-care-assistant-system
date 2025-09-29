from flask import Blueprint, jsonify
import json, os

faq_bp = Blueprint("faq", __name__)

@faq_bp.get("/api/faq")
def get_faq():
  path = os.path.join(os.path.dirname(__file__), "..", "data", "faq.json")
  path = os.path.abspath(path)
  with open(path, "r", encoding="utf-8") as f:
    items = json.load(f)
  return jsonify(items)
