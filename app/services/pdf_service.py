# app/services/pdf_service.py
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def build_prescription_pdf(user_name: str, diagnosis: str, prescription: str, remedies: str | None = None) -> bytes:
    """Returns raw PDF bytes."""
    buff = io.BytesIO()
    c = canvas.Canvas(buff, pagesize=A4)
    w, h = A4

    y = h - 72
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, y, "Smart Life Care - Prescription")
    c.setFont("Helvetica", 12)
    y -= 30
    c.drawString(72, y, f"Patient: {user_name}")
    y -= 20
    c.drawString(72, y, f"Diagnosis: {diagnosis}")
    y -= 20
    c.drawString(72, y, "Prescription:")
    y -= 18
    for line in (prescription or "").split("\n"):
        c.drawString(90, y, f"- {line}")
        y -= 16
    if remedies:
        y -= 10
        c.drawString(72, y, "Home Remedies:")
        y -= 18
        for line in remedies.split("\n"):
            c.drawString(90, y, f"- {line}")
            y -= 16
    c.showPage()
    c.save()
    buff.seek(0)
    return buff.read()
