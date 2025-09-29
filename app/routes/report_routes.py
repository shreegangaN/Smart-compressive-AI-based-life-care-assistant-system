# app/routes/report.py
from flask import Blueprint, send_file, request, jsonify
from app.services.pdf_service import build_prescription_pdf
from zoneinfo import ZoneInfo
from datetime import datetime
import io

report_bp = Blueprint("report", __name__)

@report_bp.post("/api/report/prescription")
def report_prescription():
    data = request.get_json(silent=True) or {}
    # Accept both list and string for prescription/home_remedies
    def as_lines(x):
        if not x: return []
        if isinstance(x, list): return [str(i) for i in x]
        return [s.strip() for s in str(x).splitlines() if s.strip()]

    user_name    = data.get("user_name", "Patient")
    diagnosis    = data.get("diagnosis", "Diagnosis")
    prescription = "\n".join(as_lines(data.get("prescription")))
    remedies     = "\n".join(as_lines(data.get("home_remedies"))) or None

    # Optional: IST timestamp to include in filename
    ts = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y%m%d-%H%M")

    pdf_bytes = build_prescription_pdf(
        user_name=user_name,
        diagnosis=diagnosis,
        prescription=prescription,
        remedies=remedies
    )

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,  # set False to preview inline in browser
        download_name=f"prescription-{ts}.pdf"
    )
