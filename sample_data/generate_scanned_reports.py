"""
Stage 3 Synthetic Scanned Reports Generator
Renders documents as pure raster images (0 extractable text characters) to accurately
simulate real-world scanned WCRs and degraded handwritten/low-contrast field logs.
"""
import os
from PIL import Image, ImageDraw, ImageFont
import pypdfium2 as pdfium


def generate_clean_scanned_pdf(output_path: str):
    """Generates a real scanned image PDF (rendered as pure bitmap image, 0 selectable text characters)."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create 300 DPI canvas image (1700 x 2200 px)
    width, height = 1700, 2200
    img = Image.new("RGB", (width, height), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Draw header banner
    draw.rectangle([(80, 80), (1620, 220)], fill="#0B1322", outline="#D4AF37", width=4)
    draw.text((120, 110), "ONGC OFFSHORE OPERATIONS — WELL COMPLETION REPORT", fill="#FFFFFF")
    draw.text((120, 160), "WELL: ONGC-KG-15-KRISHNA | BLOCK: KG-DWN-98/2 | RIG: DEEPWATER VALIANT", fill="#D4AF37")

    # Draw table borders & gridlines
    draw.rectangle([(80, 260), (1620, 600)], outline="#334155", width=3)
    for y in [340, 420, 500]:
        draw.line([(80, y), (1620, y)], fill="#94A3B8", width=2)
    draw.line([(550, 260), (550, 600)], fill="#94A3B8", width=2)
    draw.line([(1100, 260), (1100, 600)], fill="#94A3B8", width=2)

    # Draw incident section
    draw.rectangle([(80, 640), (1620, 1200)], fill="#F1F5F9", outline="#64748B", width=2)
    draw.text((110, 670), "FORMATION PRESSURE & INFLUX LOG — GAS KICK @ 3,310m MD", fill="#8B181B")
    draw.text((110, 740), "• At 3,310m MD in Krishna Sand-B Lower Gas Member, observed rapid 18 bbl active pit gain.", fill="#0F172A")
    draw.text((110, 800), "• SIDPP rose to 420 psi with SICP at 580 psi. Connection gas spiked to 38%.", fill="#0F172A")
    draw.text((110, 860), "• Remediation: Shut in well on Annular BOP and circulated kill mud at 12.2 ppg (Driller's Method).", fill="#0F172A")
    draw.text((110, 920), "• Successfully degassed through Mud Gas Separator (MGS) with zero flare downtime.", fill="#0F172A")

    # Add simulated stamp
    draw.rectangle([(1150, 1000), (1580, 1150)], outline="#DC2626", width=6)
    draw.text((1200, 1060), "VERIFIED OFFICIAL WCR", fill="#DC2626")

    # Save as pure image PDF
    img.save(output_path, "PDF", resolution=150.0)
    print(f"Generated True Scanned Image PDF (0 chars text layer): {output_path}")


def generate_degraded_scan_pdf(output_path: str):
    """Generates a degraded, blurred, low-contrast simulated scan to test confidence degradation."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    width, height = 1200, 1600
    img = Image.new("RGB", (width, height), color="#1C1917")
    draw = ImageDraw.Draw(img)

    # Draw heavy smudge & noise streaks
    for y in range(40, height, 40):
        draw.line([(20, y), (width - 20, y + 20)], fill="#292524", width=8)

    draw.text((80, 700), "~~ illegible handwritten driller margin notes ~~ ...mud loss... 3190m...", fill="#44403C")
    draw.text((80, 760), "~~ heavy ink smudge and grease stain ~~", fill="#44403C")

    # Save as pure image PDF
    img.save(output_path, "PDF", resolution=100.0)
    print(f"Generated Degraded Scanned PDF: {output_path}")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    clean_path = os.path.join(base_dir, "data", "wcr_scanned_clean", "ONGC_SCANNED_CLEAN_KG15.pdf")
    bad_path = os.path.join(base_dir, "data", "wcr_scanned_bad", "DEGRADED_UNREADABLE_SCAN.pdf")

    generate_clean_scanned_pdf(clean_path)
    generate_degraded_scan_pdf(bad_path)
