from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable
)

from schemas import ProjectBrief


def safe_text(value):
    """Safely escape text before adding it to a ReportLab Paragraph."""
    if value is None or value == "":
        return "Not provided"
    return escape(str(value)).replace("\n", "<br/>")


def generate_pdf(brief: ProjectBrief) -> bytes:

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="BrieflyAI - Project Requirements Brief",
        author="BrieflyAI"
    )

    styles = getSampleStyleSheet()

    # --------------------------------
    # STYLES
    # --------------------------------

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=16,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#555555"),
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=16,
        spaceAfter=9
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#333333"),
        spaceAfter=5
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=body_style,
        fontSize=8,
        leading=11
    )

    # White text for dark blue table headers
    header_style = ParagraphStyle(
        "TableHeader",
        parent=small_style,
        fontName="Helvetica-Bold",
        textColor=colors.white
    )

    label_style = ParagraphStyle(
        "LabelStyle",
        parent=body_style,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#17365D")
    )

    story = []

    # --------------------------------
    # TITLE
    # --------------------------------

    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph("BRIEFLYAI", title_style)
    )

    story.append(
        Paragraph(
            "PROJECT REQUIREMENTS BRIEF",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="70%",
            thickness=1.5,
            color=colors.HexColor("#17365D"),
            hAlign="CENTER",
            spaceBefore=5,
            spaceAfter=15
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated on:</b> "
            f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            body_style
        )
    )

    # --------------------------------
    # 1. PROJECT OVERVIEW
    # --------------------------------

    story.append(
        Paragraph("1. Project Overview", heading_style)
    )

    overview_data = [
        [
            Paragraph("Domain", label_style),
            Paragraph(safe_text(brief.domain), body_style)
        ],
        [
            Paragraph("Objective", label_style),
            Paragraph(safe_text(brief.objective), body_style)
        ],
        [
            Paragraph("Target Users", label_style),
            Paragraph(
                safe_text(", ".join(brief.target_users)),
                body_style
            )
        ]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[38 * mm, 130 * mm]
    )

    overview_table.setStyle(TableStyle([
        (
            "BACKGROUND",
            (0, 0),
            (0, -1),
            colors.HexColor("#EAF0F8")
        ),
        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.5,
            colors.HexColor("#CCCCCC")
        ),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(overview_table)

    # --------------------------------
    # 2. REQUIREMENTS ANALYSIS
    # --------------------------------

    story.append(
        Paragraph("2. Requirements Analysis", heading_style)
    )

    status_labels = {
        "confirmed": "Confirmed",
        "needs_confirmation": "Needs Confirmation",
        "missing": "Missing"
    }

    requirement_data = [[
        Paragraph("Requirement", header_style),
        Paragraph("Category", header_style),
        Paragraph("Status", header_style),
        Paragraph("Evidence / Reason", header_style)
    ]]

    for req in brief.requirements:

        evidence = req.evidence or req.reason or "Not provided"

        requirement_data.append([
            Paragraph(safe_text(req.title), small_style),
            Paragraph(
                safe_text(req.category.replace("_", " ").title()),
                small_style
            ),
            Paragraph(
                status_labels.get(req.status, req.status),
                small_style
            ),
            Paragraph(safe_text(evidence), small_style)
        ])

    requirement_table = Table(
        requirement_data,
        colWidths=[
            43 * mm,
            29 * mm,
            31 * mm,
            65 * mm
        ],
        repeatRows=1
    )

    requirement_table.setStyle(TableStyle([
        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            colors.HexColor("#17365D")
        ),
        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            colors.white
        ),
        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.5,
            colors.HexColor("#CCCCCC")
        ),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [
                colors.white,
                colors.HexColor("#F1F5FA")
            ]
        )
    ]))

    story.append(requirement_table)

    # --------------------------------
    # 3. CLIENT CLARIFICATION QUESTIONS
    # --------------------------------

    story.append(
        Paragraph(
            "3. Client Clarification Questions",
            heading_style
        )
    )

    if brief.questions:

        for index, question in enumerate(
            brief.questions,
            start=1
        ):

            answer = (
                question.answer_text
                if question.answered and question.answer_text
                else "Not answered yet"
            )

            question_content = [

                Paragraph(
                    f"<b>Q{index}. "
                    f"{safe_text(question.question)}</b>",
                    body_style
                ),

                Paragraph(
                    f"<b>Priority:</b> "
                    f"{safe_text(question.priority.title())}",
                    small_style
                ),

                Paragraph(
                    f"<b>Why it matters:</b> "
                    f"{safe_text(question.why_it_matters)}",
                    small_style
                ),

                Paragraph(
                    f"<b>Client answer:</b> "
                    f"{safe_text(answer)}",
                    small_style
                ),

                Spacer(1, 5)
            ]

            story.append(
                KeepTogether(question_content)
            )

    else:

        story.append(
            Paragraph(
                "No clarification questions generated.",
                body_style
            )
        )

    # --------------------------------
    # 4. ASSUMPTIONS
    # --------------------------------

    story.append(
        Paragraph("4. Assumptions", heading_style)
    )

    if brief.assumptions:

        for item in brief.assumptions:

            story.append(
                Paragraph(
                    f"&bull; {safe_text(item)}",
                    body_style
                )
            )

    else:

        story.append(
            Paragraph(
                "No assumptions recorded.",
                body_style
            )
        )

    # --------------------------------
    # 5. IDENTIFIED RISKS
    # --------------------------------

    story.append(
        Paragraph("5. Identified Risks", heading_style)
    )

    if brief.risks:

        for item in brief.risks:

            story.append(
                Paragraph(
                    f"&bull; {safe_text(item)}",
                    body_style
                )
            )

    else:

        story.append(
            Paragraph(
                "No risks recorded.",
                body_style
            )
        )

    # --------------------------------
    # FOOTER
    # --------------------------------

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#777777"))

        canvas.drawString(
            18 * mm,
            10 * mm,
            "Generated by BrieflyAI"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # --------------------------------
    # BUILD PDF
    # --------------------------------

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes
