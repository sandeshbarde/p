"""
PDF Ingestion & Digital-Native Classifier Module
Extracts per-page text & tables using pdfplumber, with page tagging and digital layer detection.
"""
import os
from dataclasses import dataclass, field
from typing import List, Dict, Any
import pdfplumber


@dataclass
class PageContent:
    page_number: int
    raw_text: str
    tables: List[List[List[str]]] = field(default_factory=list)
    flattened_content: str = ""


@dataclass
class IngestResult:
    file_path: str
    is_digital_native: bool
    avg_chars_per_page: float
    pages: List[PageContent] = field(default_factory=list)
    concatenated_text: str = ""
    warnings: List[str] = field(default_factory=list)


def flatten_table_to_pipe_text(table: List[List[Any]]) -> str:
    """Converts a 2D table grid into readable pipe-delimited text rows."""
    if not table:
        return ""
    lines = []
    for row in table:
        cleaned_cells = [str(cell).strip().replace("\n", " ") if cell is not None else "" for cell in row]
        if any(cleaned_cells):
            lines.append("| " + " | ".join(cleaned_cells) + " |")
    return "\n".join(lines)


def ingest_pdf(file_path: str, min_avg_chars_threshold: float = 40.0) -> IngestResult:
    """
    Opens PDF with pdfplumber, extracts per-page text and tables, computes avg chars/page,
    classifies digital-native status, and builds page-tagged concatenated text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    pages_content: List[PageContent] = []
    total_chars = 0
    warnings: List[str] = []
    tagged_text_blocks: List[str] = []

    try:
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            if total_pages == 0:
                return IngestResult(
                    file_path=file_path,
                    is_digital_native=False,
                    avg_chars_per_page=0.0,
                    warnings=["PDF has 0 pages."]
                )

            for idx, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text() or ""
                tables = page.extract_tables() or []

                # Flatten tables into pipe text
                flattened_tables = []
                for tbl in tables:
                    formatted_tbl = flatten_table_to_pipe_text(tbl)
                    if formatted_tbl:
                        flattened_tables.append(formatted_tbl)

                table_block = "\n\n".join(flattened_tables)
                combined_page_content = page_text.strip()
                if table_block:
                    combined_page_content += "\n\n[TABLES]\n" + table_block

                total_chars += len(page_text.strip())

                pages_content.append(PageContent(
                    page_number=idx,
                    raw_text=page_text,
                    tables=tables,
                    flattened_content=combined_page_content
                ))

                tagged_text_blocks.append(f"--- [PAGE {idx}] ---\n{combined_page_content}")

            avg_chars = total_chars / total_pages if total_pages > 0 else 0.0
            is_digital = avg_chars >= min_avg_chars_threshold

            if not is_digital:
                warnings.append(
                    f"Low character density ({avg_chars:.1f} chars/page < threshold {min_avg_chars_threshold}). "
                    "Scanned image PDF detected — flagged for Stage 3 VLM processing."
                )

            return IngestResult(
                file_path=file_path,
                is_digital_native=is_digital,
                avg_chars_per_page=round(avg_chars, 2),
                pages=pages_content,
                concatenated_text="\n\n".join(tagged_text_blocks),
                warnings=warnings
            )

    except Exception as e:
        return IngestResult(
            file_path=file_path,
            is_digital_native=False,
            avg_chars_per_page=0.0,
            warnings=[f"Failed to open or parse PDF with pdfplumber: {str(e)}"]
        )
