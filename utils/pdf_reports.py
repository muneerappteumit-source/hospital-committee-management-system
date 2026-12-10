from datetime import date, datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def _format_value(value):
    if value is None:
        return "—"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, (date, datetime)):
        return value.strftime("%d %b %Y")

    return str(value)


def generate_report_pdf(
    title: str,
    columns: list[tuple[str, str]],
    rows: list[dict],
    detailed: bool = False,
) -> BytesIO:
    """
    Generate a PDF report from stored-procedure results.

    Each column is a tuple containing:
    (dictionary_key, display_heading)
    """

    buffer = BytesIO()

    page_size = landscape(A3) if detailed else A4

    document = SimpleDocTemplate(
        buffer,
        pagesize=page_size,
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=title,
        author="Hospital Committee Management System",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=17,
        leading=22,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=6,
    )

    info_style = ParagraphStyle(
        "ReportInfo",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#555555"),
    )

    header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontSize=7 if detailed else 8,
        leading=9,
        textColor=colors.white,
        alignment=TA_CENTER,
    )

    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontSize=6.5 if detailed else 8,
        leading=8 if detailed else 10,
        wordWrap="CJK",
    )

    story = [
        Paragraph(escape(title), title_style),
        Paragraph(
            "Generated: " + datetime.now().strftime("%d %b %Y, %I:%M %p"),
            info_style,
        ),
        Paragraph("Total records: " + str(len(rows)), info_style),
        Spacer(1, 8 * mm),
    ]

    table_data = [
        [
            Paragraph(escape(heading), header_style)
            for _, heading in columns
        ]
    ]

    for row in rows:
        table_data.append([
            Paragraph(
                escape(_format_value(row.get(key))),
                cell_style,
            )
            for key, _ in columns
        ])

    if len(table_data) == 1:
        table_data.append([
            Paragraph("No records found.", cell_style)
            if index == 0 else ""
            for index in range(len(columns))
        ])

    available_width = (
        page_size[0] - document.leftMargin - document.rightMargin
    )

    column_widths = [available_width / len(columns)] * len(columns)

    if detailed:
        weights = [
            0.7, 0.9, 1.5, 1.7, 1.0, 0.7,
            1.2, 1.1, 1.0, 0.7, 0.7, 1.2,
        ]

        if len(weights) == len(columns):
            total_weight = sum(weights)
            column_widths = [
                available_width * weight / total_weight
                for weight in weights
            ]

    report_table = Table(
        table_data,
        colWidths=column_widths,
        repeatRows=1,
        hAlign="LEFT",
    )

    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DDE5")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F2F5F9"),
        ]),
    ]))

    story.append(report_table)

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawRightString(
            page_size[0] - document.rightMargin,
            9 * mm,
            f"Page {doc.page}",
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    buffer.seek(0)
    return buffer
