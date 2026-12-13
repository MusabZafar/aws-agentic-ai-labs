"""Rebuild the fictional handbook with uv run --with reportlab make_sample.py."""

from pathlib import Path

from reportlab.pdfgen.canvas import Canvas

pdf = Canvas(str(Path(__file__).with_name("handbook.pdf")), pagesize=(500, 390), invariant=True)
pdf.setTitle("Northwind operations handbook")
for page, (title, body, note) in enumerate(
    [
        (
            "Access requests",
            "Team leads approve new access requests within two business days.",
            "Reviewers record the business reason and an expiry date.",
        ),
        (
            "Data recovery",
            "Backups are retained for 35 days.",
            "The operations team tests a full restore every month.",
        ),
        (
            "Incident updates",
            "The on-call lead sends incident updates every 20 minutes.",
            "Post a final update when service returns to normal.",
        ),
    ],
    1,
):
    pdf.setFillColorRGB(0.06, 0.15, 0.23)
    pdf.rect(0, 300, 500, 90, fill=1, stroke=0)
    pdf.setFillColorRGB(0.53, 0.92, 0.80)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(34, 350, "NORTHWIND    /    OPERATIONS HANDBOOK")
    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(34, 318, "Team policies")
    pdf.setFillColorRGB(0.06, 0.15, 0.23)
    pdf.setFont("Helvetica-Bold", 25)
    pdf.drawString(34, 227, title)
    pdf.setFont("Helvetica", 13)
    pdf.drawString(34, 184, body)
    pdf.drawString(34, 151, note)
    pdf.setStrokeColorRGB(0.1, 0.58, 0.51)
    pdf.line(34, 65, 466, 65)
    pdf.setFont("Helvetica", 10)
    pdf.drawString(34, 39, "Fictional example for Lab 03")
    pdf.drawRightString(466, 39, f"{page}  /  3")
    pdf.showPage()
pdf.save()
