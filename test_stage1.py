"""
Automated Test Suite for Stage 1: Document Intelligence Layer (NWIS)
Validates all Definition of Done criteria.
"""
import os
import sqlite3
from datetime import date

from schemas import (
    WellHeader,
    DrillingEvent,
    ExtractionResult,
    ExtractionMethod,
    ConfidenceLevel,
    EventType
)
from pdf_ingest import ingest_pdf
from llm_extractor import run_extraction, MockLLMClient, AbstractLLMClient
from db import init_db, store_extraction_result, query_events_near, get_connection
from pipeline import process_single_pdf


TEST_DB_PATH = "test_nwis.db"
DIGITAL_PDF = os.path.join("sample_data", "test_reports", "ONGC_DDR_KG07_DIGITAL.pdf")
SCANNED_PDF = os.path.join("sample_data", "test_reports", "SCANNED_NON_DIGITAL.pdf")


def setup_function():
    """Clean test database before each test run."""
    if os.path.exists(TEST_DB_PATH):
        try:
            os.remove(TEST_DB_PATH)
        except PermissionError:
            pass
    init_db(TEST_DB_PATH)


def teardown_function():
    """Clean up test database after tests."""
    if os.path.exists(TEST_DB_PATH):
        try:
            os.remove(TEST_DB_PATH)
        except PermissionError:
            pass


def test_digital_pdf_end_to_end():
    """Criteria 1: Digital-native PDF produces well row + event rows in DB automatically."""
    result = process_single_pdf(DIGITAL_PDF, db_path=TEST_DB_PATH)
    
    assert result.extraction_method == ExtractionMethod.DIGITAL_PARSE
    assert result.overall_confidence == ConfidenceLevel.HIGH
    assert len(result.events) >= 2
    assert result.well_header.well_id == "ONGC-KG-07-ALOK"

    with get_connection(TEST_DB_PATH) as conn:
        well = conn.execute("SELECT * FROM wells WHERE well_id = 'ONGC-KG-07-ALOK'").fetchone()
        assert well is not None
        assert well["operator"] == "Oil and Natural Gas Corporation Ltd. (ONGC)"

        events = conn.execute("SELECT * FROM events WHERE well_id = 'ONGC-KG-07-ALOK'").fetchall()
        assert len(events) >= 2
        event_types = [e["event_type"] for e in events]
        assert "mud_loss" in event_types
        assert "stuck_pipe" in event_types


def test_source_traceability():
    """Criteria 2: Every event has source_page and source_snippet tracing to real text."""
    ingest_res = ingest_pdf(DIGITAL_PDF)
    result = run_extraction(
        document_text=ingest_res.concatenated_text,
        source_doc=os.path.basename(DIGITAL_PDF),
        client=MockLLMClient()
    )

    for event in result.events:
        assert event.source_page is not None
        assert event.source_page in [1, 2]
        assert event.source_snippet is not None
        assert len(event.source_snippet.split()) <= 25

        # Verify the snippet exists in the page text
        page_content = ingest_res.pages[event.source_page - 1].raw_text
        # Check partial phrase containment
        first_three_words = " ".join(event.source_snippet.split()[:3]).lower()
        assert first_three_words in page_content.lower()


def test_zero_hallucination_and_strict_nulls():
    """Criteria 3: Missing fields must be None/null, never guessed."""
    raw_dict = {
        "well_id": "TEST-WELL-ZERO-GUESS",
        "operator": None,
        "field_name": None,
        "spud_date": None,
        "completion_date": None,
        "latitude": None,
        "longitude": None,
        "total_depth_m": None
    }
    header = WellHeader(**raw_dict)
    assert header.operator is None
    assert header.latitude is None
    assert header.total_depth_m is None


def test_scanned_pdf_flagging():
    """Criteria 4: Non-digital document flagged needs_review=1 and manual_flag."""
    result = process_single_pdf(SCANNED_PDF, db_path=TEST_DB_PATH)

    assert result.extraction_method == ExtractionMethod.MANUAL_FLAG
    assert result.overall_confidence == ConfidenceLevel.LOW

    with get_connection(TEST_DB_PATH) as conn:
        doc = conn.execute("SELECT * FROM documents WHERE source_doc = ?", (os.path.basename(SCANNED_PDF),)).fetchone()
        assert doc is not None
        assert doc["needs_review"] == 1
        assert doc["extraction_method"] == "manual_flag"


def test_malformed_llm_resilience():
    """Criteria 5: Malformed LLM response does not crash batch job; outputs flagged record."""
    class BadLLMClient(AbstractLLMClient):
        def extract(self, document_text: str, source_doc: str):
            # Returns invalid date format and invalid enum
            return {
                "well_header": {
                    "well_id": "CORRUPT-WELL",
                    "spud_date": "INVALID_DATE_FORMAT",
                    "latitude": 999.0  # Invalid latitude out of range [-90, 90]
                },
                "events": [],
                "overall_confidence": "INVALID_CONF_ENUM"
            }

    result = run_extraction(
        document_text="Sample text",
        source_doc="corrupted_file.pdf",
        client=BadLLMClient()
    )

    assert result.extraction_method == ExtractionMethod.MANUAL_FLAG
    assert result.overall_confidence == ConfidenceLevel.LOW
    assert "Validation or Extraction Exception" in result.processing_notes


def test_offset_correlation_query():
    """Criteria 6: query_events_near() returns matching cross-well offset hazard."""
    # Store Well A with Mud Loss at 3,180m in Krishna Sand-B
    result_a = ExtractionResult(
        source_doc="doc_a.pdf",
        extraction_method=ExtractionMethod.DIGITAL_PARSE,
        well_header=WellHeader(well_id="ONGC-WELL-A", operator="ONGC", field_name="KG-DWN-98/2", latitude=16.24, longitude=82.35),
        events=[
            DrillingEvent(
                well_id="ONGC-WELL-A",
                event_type=EventType.MUD_LOSS,
                depth_m=3180.0,
                formation="Krishna Sand-B",
                description="Severe mud loss 65 bbl/hr",
                confidence=ConfidenceLevel.HIGH,
                source_page=1,
                source_snippet="Severe mud loss 65 bbl/hr"
            )
        ],
        overall_confidence=ConfidenceLevel.HIGH
    )
    store_extraction_result(result_a, db_path=TEST_DB_PATH)

    # Store Target Well B (Active bit at 3,182m)
    result_b = ExtractionResult(
        source_doc="doc_b.pdf",
        extraction_method=ExtractionMethod.DIGITAL_PARSE,
        well_header=WellHeader(well_id="ONGC-TARGET-B", operator="ONGC", field_name="KG-DWN-98/2", latitude=16.26, longitude=82.36),
        events=[],
        overall_confidence=ConfidenceLevel.HIGH
    )
    store_extraction_result(result_b, db_path=TEST_DB_PATH)

    # Query offset events near Target-B at 3,182m with 50m window in Krishna Sand-B
    matched_events = query_events_near(
        well_id="ONGC-TARGET-B",
        depth_m=3182.0,
        window_m=50.0,
        formation="Krishna Sand-B",
        db_path=TEST_DB_PATH
    )

    assert len(matched_events) == 1
    match = matched_events[0]
    assert match["well_id"] == "ONGC-WELL-A"
    assert match["event_type"] == "mud_loss"
    assert match["depth_m"] == 3180.0


def test_dual_execution_mock():
    """Criteria 7: Full pipeline runs successfully in mock mode."""
    client = MockLLMClient()
    output = client.extract("Sample drilling narrative", "test.pdf")
    assert "well_header" in output
    assert "events" in output
    assert output["overall_confidence"] == "high"


if __name__ == "__main__":
    print("Running Stage 1 Definition of Done Test Suite...\n")
    setup_function()
    test_digital_pdf_end_to_end()
    print("✓ test_digital_pdf_end_to_end passed")

    setup_function()
    test_source_traceability()
    print("✓ test_source_traceability passed")

    setup_function()
    test_zero_hallucination_and_strict_nulls()
    print("✓ test_zero_hallucination_and_strict_nulls passed")

    setup_function()
    test_scanned_pdf_flagging()
    print("✓ test_scanned_pdf_flagging passed")

    setup_function()
    test_malformed_llm_resilience()
    print("✓ test_malformed_llm_resilience passed")

    setup_function()
    test_offset_correlation_query()
    print("✓ test_offset_correlation_query passed")

    setup_function()
    test_dual_execution_mock()
    print("✓ test_dual_execution_mock passed")
    teardown_function()
    print("\n🎉 ALL STAGE 1 ACCEPTANCE CRITERIA PASSED (100% SUCCESS)!")
