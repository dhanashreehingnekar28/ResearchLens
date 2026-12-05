import io
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_report_pdf(title: str, content: dict[str, Any], version: int, approval_status: str) -> bytes:
    """Generate a clean, executive one-page/compact PDF research brief using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "BriefTitle",
        parent=styles["Heading1"],
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4,
    )
    meta_style = ParagraphStyle(
        "BriefMeta",
        parent=styles["Normal"],
        fontSize=8.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "BriefH2",
        parent=styles["Heading2"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=8,
        spaceAfter=3,
    )
    body_style = ParagraphStyle(
        "BriefBody",
        parent=styles["Normal"],
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "BriefBullet",
        parent=body_style,
        leftIndent=12,
        spaceAfter=2,
    )

    story = []
    story.append(Paragraph(title, title_style))
    scope = content.get("research_scope", "")
    story.append(
        Paragraph(
            f"{scope} &nbsp;|&nbsp; Version {version} &nbsp;|&nbsp; Status: {approval_status.upper()}",
            meta_style,
        )
    )

    if content.get("executive_summary"):
        story.append(Paragraph("Executive Summary", h2_style))
        story.append(Paragraph(str(content["executive_summary"]), body_style))

    if content.get("market_overview"):
        story.append(Paragraph("Market Overview", h2_style))
        story.append(Paragraph(str(content["market_overview"]), body_style))

    stats = content.get("key_statistics") or []
    if stats:
        story.append(Paragraph("Key Market Statistics", h2_style))
        table_data = [["Metric / Claim", "Value", "Period", "Source", "Status"]]
        for st in stats[:8]:
            table_data.append(
                [
                    Paragraph(str(st.get("label", ""))[:90], body_style),
                    str(st.get("value", "-")),
                    str(st.get("period", "-")),
                    f"[S{st.get('source_id', '?')}]",
                    str(st.get("verification_status", "")),
                ]
            )
        t = Table(table_data, colWidths=[3.1 * inch, 1.0 * inch, 0.9 * inch, 0.7 * inch, 1.0 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eff6ff")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 4))

    for section_key, section_title in [
        ("trends", "Major Market Trends"),
        ("opportunities", "Opportunities"),
        ("challenges", "Challenges & Risks"),
    ]:
        items = content.get(section_key) or []
        if items:
            story.append(Paragraph(section_title, h2_style))
            for item in items:
                story.append(Paragraph(f"• {item}", bullet_style))

    if content.get("outlook"):
        story.append(Paragraph("Future Outlook (AI-Generated Projection)", h2_style))
        story.append(Paragraph(str(content["outlook"]), body_style))

    if content.get("conclusion"):
        story.append(Paragraph("Conclusion", h2_style))
        story.append(Paragraph(str(content["conclusion"]), body_style))

    refs = content.get("references") or []
    if refs:
        story.append(Paragraph("References", h2_style))
        for ref in refs[:12]:
            sid = ref.get("source_id", "?")
            rtitle = ref.get("title", "Source")
            pub = ref.get("publisher", "")
            url = ref.get("url", "")
            story.append(
                Paragraph(
                    f"[S{sid}] {rtitle} ({pub}) — <font color='#2563eb'>{url}</font>",
                    ParagraphStyle("RefStyle", parent=body_style, fontSize=7.5, leading=10),
                )
            )

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
