"""
Stage 3: Unified Document Routing Engine for NWIS
Automatically detects document format (Digital vs Scanned) and routes to the optimal extractor:
- Digital Native PDFs -> Docling / pdfplumber + Text LLM Tool-Use (Stage 1)
- Scanned / Degraded PDFs -> Multimodal Vision VLM OCR Engine (Stage 3)
"""
import os
from typing import Tuple

from schemas import (
    ExtractionResult,
    ExtractionMethod,
    ConfidenceLevel
)
from pdf_ingest import ingest_pdf
from llm_extractor import run_extraction
from vlm_extractor import VLMExtractor
from db import store_extraction_result, init_db


class DocumentRouter:
    def __init__(self, db_path: str = "nwis.db"):
        self.db_path = db_path
        self.vlm_extractor = VLMExtractor()
        init_db(self.db_path)

    def route_and_extract(self, file_path: str) -> Tuple[ExtractionResult, str]:
        """
        Inspects PDF, routes to appropriate extraction pipeline, stores results, and returns (result, route_name).
        """
        source_doc = os.path.basename(file_path)

        # 1. Inspect document text layer
        ingest_res = ingest_pdf(file_path)

        if ingest_res.is_digital_native:
            route_name = "DIGITAL_PARSE (pdfplumber + Schema-Guaranteed LLM)"
            result = run_extraction(
                document_text=ingest_res.concatenated_text,
                source_doc=source_doc,
                extraction_method=ExtractionMethod.DIGITAL_PARSE
            )
        else:
            route_name = "VLM_OCR (pypdfium2 Page Rendering + Multimodal Vision)"
            result = self.vlm_extractor.extract_from_scanned_pdf(file_path)

        # 2. Store in SQLite Database with automatic needs_review audit flags
        store_extraction_result(result, db_path=self.db_path)

        return result, route_name
