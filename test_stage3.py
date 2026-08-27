"""
Stage 3 Automated Test Suite: Scanned & Degraded Documents (VLM Vision Routing)
Validates image rendering, digital vs scanned routing, VLM OCR extraction,
confidence degradation on bad scans, and end-to-end RAG retrieval of scanned records.
"""
import os
from schemas import (
    ExtractionMethod,
    ConfidenceLevel
)
from db import init_db, get_connection
from doc_router import DocumentRouter
from rag_service import RAGService


TEST_DB = "test_stage3.db"
DIGITAL_PDF = os.path.join("sample_data", "test_reports", "ONGC_DDR_KG07_DIGITAL.pdf")
CLEAN_SCANNED_PDF = os.path.join("data", "wcr_scanned_clean", "ONGC_SCANNED_CLEAN_KG15.pdf")
DEGRADED_SCANNED_PDF = os.path.join("data", "wcr_scanned_bad", "DEGRADED_UNREADABLE_SCAN.pdf")


def setup_function():
    if os.path.exists(TEST_DB):
        try:
            os.remove(TEST_DB)
        except PermissionError:
            pass
    init_db(TEST_DB)


def teardown_function():
    if os.path.exists(TEST_DB):
        try:
            os.remove(TEST_DB)
        except PermissionError:
            pass


def test_digital_vs_scanned_routing():
    """Criteria 1: DocumentRouter accurately distinguishes digital vs scanned documents."""
    router = DocumentRouter(db_path=TEST_DB)

    # Route digital PDF
    res_dig, route_dig = router.route_and_extract(DIGITAL_PDF)
    assert res_dig.extraction_method == ExtractionMethod.DIGITAL_PARSE
    assert "DIGITAL_PARSE" in route_dig

    # Route clean scanned PDF
    res_scan, route_scan = router.route_and_extract(CLEAN_SCANNED_PDF)
    assert res_scan.extraction_method == ExtractionMethod.VLM_OCR
    assert "VLM_OCR" in route_scan


def test_clean_scanned_vlm_extraction():
    """Criteria 2: Clean scanned PDF extracts well header and gas kick event via VLM."""
    router = DocumentRouter(db_path=TEST_DB)
    result, _ = router.route_and_extract(CLEAN_SCANNED_PDF)

    assert result.extraction_method == ExtractionMethod.VLM_OCR
    assert result.overall_confidence == ConfidenceLevel.HIGH
    assert result.well_header.well_id == "ONGC-KG-15-KRISHNA"
    assert len(result.events) >= 1

    event = result.events[0]
    assert event.event_type.value == "kick"
    assert event.depth_m == 3310.0
    assert "annular BOP" in event.action_taken or "kill mud" in event.action_taken
    assert event.confidence == ConfidenceLevel.HIGH

    with get_connection(TEST_DB) as conn:
        doc_row = conn.execute("SELECT * FROM documents WHERE source_doc = ?", (os.path.basename(CLEAN_SCANNED_PDF),)).fetchone()
        assert doc_row is not None
        assert doc_row["needs_review"] == 0
        assert doc_row["extraction_method"] == "vlm_ocr"


def test_degraded_scan_graceful_degradation():
    """Criteria 3: Degraded unreadable scan flags overall_confidence='low' and needs_review=1."""
    router = DocumentRouter(db_path=TEST_DB)
    result, _ = router.route_and_extract(DEGRADED_SCANNED_PDF)

    assert result.overall_confidence == ConfidenceLevel.LOW

    with get_connection(TEST_DB) as conn:
        doc_row = conn.execute("SELECT * FROM documents WHERE source_doc = ?", (os.path.basename(DEGRADED_SCANNED_PDF),)).fetchone()
        assert doc_row is not None
        assert doc_row["needs_review"] == 1
        assert doc_row["overall_confidence"] == "low"
        assert "Degraded" in doc_row["processing_notes"] or "Warning" in doc_row["processing_notes"]


def test_scanned_vlm_event_retrieval_in_rag():
    """Criteria 4: VLM-extracted events from scanned PDFs are immediately searchable in RAG."""
    router = DocumentRouter(db_path=TEST_DB)
    router.route_and_extract(CLEAN_SCANNED_PDF)

    rag = RAGService(db_path=TEST_DB)
    response = rag.query("What gas kick influx happened at 3310m in Well-15 and how was it killed?")

    assert len(response.citations) >= 1
    top_cit = response.citations[0]
    assert top_cit.well_id == "ONGC-KG-15-KRISHNA"
    assert top_cit.event_type == "kick"
    assert top_cit.depth_m == 3310.0
    assert "ONGC-KG-15-KRISHNA" in response.answer


if __name__ == "__main__":
    print("Running Stage 3 VLM Vision & Scanned Document Test Suite...\n")
    setup_function()
    test_digital_vs_scanned_routing()
    print("✓ test_digital_vs_scanned_routing passed")

    setup_function()
    test_clean_scanned_vlm_extraction()
    print("✓ test_clean_scanned_vlm_extraction passed")

    setup_function()
    test_degraded_scan_graceful_degradation()
    print("✓ test_degraded_scan_graceful_degradation passed")

    setup_function()
    test_scanned_vlm_event_retrieval_in_rag()
    print("✓ test_scanned_vlm_event_retrieval_in_rag passed")
    teardown_function()
    print("\n🎉 ALL STAGE 3 ACCEPTANCE CRITERIA PASSED (100% SUCCESS)!")
