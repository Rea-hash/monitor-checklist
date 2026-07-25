from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, PageBreak,
)

from .models import Agency, ComplianceReport


class NumberedCanvasMixin:
    pass


def _agency_table(title: str, agencies: tuple[Agency, ...], accent: colors.Color) -> list:
    styles = getSampleStyleSheet()
    elements: list = [
        Paragraph(title, ParagraphStyle(
            "section", parent=styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=12, leading=15, textColor=accent, spaceAfter=7,
        ))
    ]
    if not agencies:
        elements.append(Paragraph("Ninguna", styles["BodyText"]))
        return elements
    rows = [["Código", "Agencia"]] + [[a.code, a.name] for a in agencies]
    table = Table(rows, colWidths=[28 * mm, 140 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C8CDD3")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6F8")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)
    return elements


def _draw_header_footer(canvas, doc, title: str) -> None:
    canvas.saveState()
    width, height = letter
    canvas.setFillColor(colors.HexColor("#1F2937"))
    canvas.rect(0, height - 14 * mm, width, 14 * mm, fill=True, stroke=False)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(18 * mm, height - 9 * mm, title)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm, 10 * mm, "Sistema de Monitoreo Operativo")
    canvas.drawRightString(width - 18 * mm, 10 * mm, f"Página {doc.page}")
    canvas.restoreState()


def generate_pdf(report: ComplianceReport, output_dir: Path, title: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"reporte_operativo_D1_{report.report_date.isoformat()}.pdf"

    doc = BaseDocTemplate(
        str(output_path), pagesize=letter,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=18 * mm,
        title=title,
        author="Monitor Checklist D1",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(
        id="main", frames=frame,
        onPage=lambda canvas, d: _draw_header_footer(canvas, d, title),
    )])

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "title_d1", parent=styles["Title"], alignment=TA_CENTER,
        fontName="Helvetica-Bold", fontSize=19, leading=23,
        textColor=colors.HexColor("#111827"), spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "subtitle", parent=styles["Normal"], alignment=TA_CENTER,
        fontSize=10, textColor=colors.HexColor("#6B7280"), spaceAfter=14,
    )

    story: list = [
        Paragraph(title, title_style),
        Paragraph(
            f"Fecha operativa: {report.report_date.strftime('%d/%m/%Y')} &nbsp;|&nbsp; "
            f"Generado: {report.generated_at.strftime('%d/%m/%Y %H:%M')}",
            subtitle_style,
        ),
    ]

    kpis = [
        ["Total de agencias", "Reportaron", "Faltantes", "Cumplimiento"],
        [
            str(report.total_agencies), str(report.received_count),
            str(report.missing_count), f"{report.compliance_rate:.1f}%",
        ],
    ]
    kpi_table = Table(kpis, colWidths=[42 * mm] * 4)
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5E7EB")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#374151")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTSIZE", (0, 1), (-1, 1), 18),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.extend([kpi_table, Spacer(1, 10 * mm)])

    story.extend(_agency_table("Agencias faltantes", report.missing_agencies, colors.HexColor("#B91C1C")))
    story.append(Spacer(1, 8 * mm))
    story.extend(_agency_table("Agencias que reportaron", report.submitted_agencies, colors.HexColor("#047857")))

    doc.build(story)
    return output_path
