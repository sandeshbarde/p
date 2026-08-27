"""
Pipeline Orchestrator for Stage 1 Document Intelligence (NWIS)
CLI batch tool: processes single PDFs or directories of drilling reports.
"""
import os
import sys
import glob
import argparse
from typing import List

from schemas import (
    ExtractionResult,
    ExtractionMethod,
    ConfidenceLevel,
    WellHeader
)
from pdf_ingest import ingest_pdf
from llm_extractor import run_extraction, get_llm_client
from db import init_db, store_extraction_result, get_connection


def process_single_pdf(file_path: str, db_path: str = "nwis.db") -> ExtractionResult:
    """Processes a single PDF through ingest -> route -> extract -> validate -> store."""
    doc_name = os.path.basename(file_path)
    print(f"\n[INGESTING] {doc_name} ...")

    # 1. Ingestion & classification
    ingest_res = ingest_pdf(file_path)

    # 2. Routing
    if not ingest_res.is_digital_native:
        warning_msg = " | ".join(ingest_res.warnings) if ingest_res.warnings else "Non-digital scanned document."
        print(f"  ⚠️  [ROUTED TO MANUAL_FLAG] {warning_msg}")
        result = ExtractionResult(
            source_doc=doc_name,
            extraction_method=ExtractionMethod.MANUAL_FLAG,
            well_header=WellHeader(well_id="UNKNOWN"),
            events=[],
            overall_confidence=ConfidenceLevel.LOW,
            processing_notes=f"Scanned/image-based PDF. {warning_msg}"
        )
    else:
        print(f"  ✓  [DIGITAL-NATIVE DETECTED] ({ingest_res.avg_chars_per_page:.1f} avg chars/page across {len(ingest_res.pages)} pages)")
        # 3. LLM Extraction & Validation
        result = run_extraction(
            document_text=ingest_res.concatenated_text,
            source_doc=doc_name,
            extraction_method=ExtractionMethod.DIGITAL_PARSE
        )

    # 4. Storage
    store_extraction_result(result, db_path=db_path)

    # 5. Summary Log
    well_id = result.well_header.well_id
    evt_count = len(result.events)
    conf = result.overall_confidence.value.upper()
    needs_review = "YES ⚠️" if result.overall_confidence == ConfidenceLevel.LOW else "NO ✓"

    print(f"  ✓  [STORED] Well: {well_id} | Events: {evt_count} | Confidence: {conf} | Needs Review: {needs_review}")
    for idx, evt in enumerate(result.events, 1):
        print(f"      - Event {idx}: [{evt.event_type.value.upper()}] @ {evt.depth_m or 'N/A'}m (P.{evt.source_page or '?'}) -> {evt.description[:65]}...")

    return result


def main():
    parser = argparse.ArgumentParser(description="NWIS Stage 1: Document Intelligence Batch Pipeline")
    parser.add_argument("target", help="Path to a PDF file or folder containing PDFs")
    parser.add_argument("--db", default="nwis.db", help="Path to SQLite database file (default: nwis.db)")
    args = parser.parse_args()

    init_db(args.db)

    # Resolve files
    target_path = args.target
    if os.path.isfile(target_path):
        pdf_files = [target_path]
    elif os.path.isdir(target_path):
        pdf_files = sorted(glob.glob(os.path.join(target_path, "*.pdf")))
        if not pdf_files:
            print(f"No PDF files found in directory: {target_path}")
            sys.exit(1)
    else:
        print(f"Error: Target path does not exist: {target_path}")
        sys.exit(1)

    print("=" * 70)
    print(f"🚀 NWIS STAGE 1 BATCH EXTRACTION PIPELINE")
    print(f"Target: {target_path} ({len(pdf_files)} document{'s' if len(pdf_files) > 1 else ''})")
    print(f"Database: {args.db}")
    print("=" * 70)

    results: List[ExtractionResult] = []
    for pdf_file in pdf_files:
        res = process_single_pdf(pdf_file, db_path=args.db)
        results.append(res)

    # Print Final Batch Summary Table
    print("\n" + "=" * 70)
    print("📊 BATCH PROCESSING AUDIT SUMMARY")
    print("=" * 70)
    print(f"{'Source Document':<32} | {'Well ID':<20} | {'Events':<6} | {'Conf':<6} | {'Needs Review'}")
    print("-" * 70)
    for r in results:
        rev = "YES (Flagged)" if r.overall_confidence == ConfidenceLevel.LOW else "NO"
        print(f"{r.source_doc[:32]:<32} | {r.well_header.well_id[:20]:<20} | {len(r.events):<6} | {r.overall_confidence.value:<6} | {rev}")
    print("=" * 70)

    # Query DB stats
    with get_connection(args.db) as conn:
        wells_count = conn.execute("SELECT COUNT(*) FROM wells WHERE well_id != 'UNKNOWN';").fetchone()[0]
        events_count = conn.execute("SELECT COUNT(*) FROM events;").fetchone()[0]
        flagged_count = conn.execute("SELECT COUNT(*) FROM documents WHERE needs_review = 1;").fetchone()[0]

    print(f"Database Totals -> Valid Wells: {wells_count} | Total Events: {events_count} | Flagged Documents: {flagged_count}")
    print("Pipeline Execution Completed Successfully.")


if __name__ == "__main__":
    main()
