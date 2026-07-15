import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

NAVY = colors.HexColor("#0F172A")
SKY_BLUE = colors.HexColor("#7EC8FF")
ICE_BLUE = colors.HexColor("#D9F4FF")


def build_prediction_report(user, history_records, output_path: str) -> str:
    """
    Builds a styled PDF summarizing a user's prediction history.
    Returns the path the file was written to.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm,
        leftMargin=18 * mm, rightMargin=18 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleNavy", parent=styles["Title"], textColor=NAVY, fontSize=20
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"], textColor=colors.grey, fontSize=10
    )

    elements = []
    elements.append(Paragraph("Smart Energy Forecasting Platform", title_style))
    elements.append(Paragraph("AI-Powered Household Electricity Consumption Report", subtitle_style))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(f"<b>User:</b> {user.name} ({user.email})", styles["Normal"]))
    elements.append(Paragraph(
        f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]
    ))
    elements.append(Spacer(1, 16))

    table_data = [["Date", "Predicted (kWh)", "Confidence (%)", "Est. Monthly Bill", "Recommendation"]]
    for record in history_records:
        table_data.append([
            record.created_at.strftime("%Y-%m-%d"),
            f"{record.predicted_kwh:.2f}",
            f"{record.confidence_score:.1f}",
            f"{record.estimated_monthly_bill:.2f}" if record.estimated_monthly_bill else "-",
            (record.recommendation or "-")[:40],
        ])

    table = Table(table_data, repeatRows=1, colWidths=[70, 90, 80, 100, 150])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ICE_BLUE]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)

    doc.build(elements)
    return output_path


def build_summary_report(summary: dict, output_path: str) -> str:
    """
    Builds a PDF summarizing aggregate analytics (averages, totals,
    model performance) rather than a per-record table.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleNavy", parent=styles["Title"], textColor=NAVY, fontSize=18)

    elements = [Paragraph("Energy Consumption Summary Report", title_style), Spacer(1, 14)]

    rows = [["Metric", "Value"]] + [[k.replace("_", " ").title(), str(v)] for k, v in summary.items()]
    table = Table(rows, colWidths=[220, 220])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SKY_BLUE),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)

    doc.build(elements)
    return output_path
