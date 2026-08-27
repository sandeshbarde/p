"""
Synthetic PDF Generator for Stage 1 Testing
Generates realistic digital-native Daily Drilling Reports (DDR) and non-digital test PDFs using ReportLab.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas


def generate_digital_drilling_report(output_path: str):
    """Generates a realistic 2-page digital-native Daily Drilling Report (DDR)."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#8B181B'),
        spaceAfter=8
    )
    section_style = ParagraphStyle(
        'DocSection',
        parent=styles['Heading2'],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#070C16'),
        spaceBefore=10,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=8
    )

    story = []

    # Title & Header
    story.append(Paragraph("OIL AND NATURAL GAS CORPORATION LIMITED (ONGC)", title_style))
    story.append(Paragraph("DAILY DRILLING REPORT (DDR) — REPORT NO: DDR-KG07-042", section_style))
    story.append(Spacer(1, 10))

    # Well Header Table
    header_data = [
        ["Well Name / UWI:", "ONGC-KG-07-ALOK", "Operator:", "ONGC Ltd."],
        ["Field / Basin:", "KG-DWN-98/2 Block", "Spud Date:", "2025-09-10"],
        ["Rig Name:", "Deepwater Valiant", "Current Depth:", "3,850.0 m MD"],
        ["Surface Latitude:", "16.2610° N", "Surface Longitude:", "82.3680° E"]
    ]

    header_table = Table(header_data, colWidths=[120, 160, 100, 160])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 15))

    # Incident Narrative 1 (Page 1)
    story.append(Paragraph("OPERATIONAL SUMMARY & DRILLING LOG (06:00 - 18:00)", section_style))
    narrative_1 = (
        "While drilling 12-1/4 inch section from 3,170m to 3,185m in Krishna Sand-B formation, "
        "abrupt mud loss of 65 bbl/hr was observed immediately upon penetrating the upper sandstone boundary at depth 3,180.0m on 2025-10-14. "
        "Active pit volume decreased rapidly by 25 bbl with a 70 gpm delta between flow-in and flow-out meters. "
        "Drilling was immediately halted and pumps throttled back. Pumped 40 bbl high-viscosity cross-linked LCM pill with calcium carbonate. "
        "Waited 1.5 hours on pill reaction; circulation successfully restored at 620 gpm with zero residual seepage."
    )
    story.append(Paragraph(narrative_1, body_style))
    story.append(Spacer(1, 15))

    # Casing & Mud Parameters Table
    mud_data = [
        ["Parameter", "Observed Value", "Standard Limit"],
        ["Mud Weight", "11.58 ppg", "11.20 - 11.60 ppg"],
        ["ECD at Bit", "11.92 ppg", "Max 12.10 ppg"],
        ["PV / YP", "24 cP / 18 lb/100ft²", "20-28 cP / 15-22 lb/100ft²"],
        ["Flow Rate", "720 gpm", "650 - 750 gpm"]
    ]
    mud_table = Table(mud_data, colWidths=[180, 180, 180])
    mud_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#94A3B8')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(mud_table)

    # Page Break for Page 2
    story.append(PageBreak())

    # Incident Narrative 2 (Page 2)
    story.append(Paragraph("UNSCHEDULED EVENTS & NPT LOG (18:00 - 06:00)", section_style))
    narrative_2 = (
        "Continued drilling ahead to 3,240.0m in Krishna Sand-B. While stopping pumps to take an MWD directional survey at 3,240m MD on 2024-12-02, "
        "drill string remained static for 45 minutes. Upon attempting to resume rotation, string was found differentially stuck with zero pipe rotation "
        "and an overpull of 160 klbf above normal string weight. "
        "Circulation was unobstructed at 3,100 psi indicating non-mechanical pack-off. "
        "Spotted 35 bbl oil-based pipe release pill and jarred downward at 140 klbf for 2 hours until drill string came completely free."
    )
    story.append(Paragraph(narrative_2, body_style))

    doc.build(story)
    print(f"Generated Digital DDR: {output_path}")


def generate_scanned_image_pdf(output_path: str):
    """Generates a test PDF with vector graphics / zero text layer to test failure routing."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    c = canvas.Canvas(output_path, pagesize=letter)
    
    # Draw non-text graphics / simulated scanned rectangles
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.setFillColorRGB(0.9, 0.9, 0.9)
    c.rect(50, 50, 500, 700, fill=1, stroke=1)
    c.line(50, 400, 550, 400)
    c.circle(300, 500, 40, stroke=1, fill=0)
    c.showPage()
    c.save()
    print(f"Generated Non-Digital / Scanned Test PDF: {output_path}")


if __name__ == "__main__":
    test_dir = os.path.join(os.path.dirname(__file__), "test_reports")
    generate_digital_drilling_report(os.path.join(test_dir, "ONGC_DDR_KG07_DIGITAL.pdf"))
    generate_scanned_image_pdf(os.path.join(test_dir, "SCANNED_NON_DIGITAL.pdf"))
