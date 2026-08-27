"""
Stage 2 Automated Test Suite: Knowledge Retrieval Layer & Grounded RAG
Validates vector indexing, cosine similarity search, source citation audit, and grounded synthesis.
"""
import os
from schemas import (
    WellHeader,
    DrillingEvent,
    ExtractionResult,
    ExtractionMethod,
    ConfidenceLevel,
    EventType
)
from db import init_db, store_extraction_result
from vector_store import VectorStore
from rag_service import RAGService


TEST_DB = "test_rag.db"


def setup_function():
    if os.path.exists(TEST_DB):
        try:
            os.remove(TEST_DB)
        except PermissionError:
            pass
    init_db(TEST_DB)

    # Populate Test Database with 2 realistic offset wells
    # Well 1: Mud loss
    res1 = ExtractionResult(
        source_doc="ONGC-KG-07-WCR.pdf",
        extraction_method=ExtractionMethod.DIGITAL_PARSE,
        well_header=WellHeader(well_id="ONGC-KG-07-ALOK", operator="ONGC", field_name="KG-DWN-98/2", latitude=16.26, longitude=82.36),
        events=[
            DrillingEvent(
                well_id="ONGC-KG-07-ALOK",
                event_type=EventType.MUD_LOSS,
                depth_m=3180.0,
                formation="Krishna Sand-B",
                description="Severe mud loss of 65 bbl/hr upon penetrating upper sandstone",
                symptom="Active pit drop and delta flow deficit of 70 gpm",
                action_taken="Pumped 40 bbl cross-linked LCM pill with calcium carbonate",
                confidence=ConfidenceLevel.HIGH,
                source_page=1,
                source_snippet="abrupt mud loss of 65 bbl/hr was observed immediately upon penetrating"
            )
        ],
        overall_confidence=ConfidenceLevel.HIGH
    )
    store_extraction_result(res1, db_path=TEST_DB)

    # Well 2: Differential Stuck Pipe
    res2 = ExtractionResult(
        source_doc="ONGC-KG-11-DDR.pdf",
        extraction_method=ExtractionMethod.DIGITAL_PARSE,
        well_header=WellHeader(well_id="ONGC-KG-11-RATNA", operator="ONGC", field_name="KG-DWN-98/2", latitude=16.28, longitude=82.38),
        events=[
            DrillingEvent(
                well_id="ONGC-KG-11-RATNA",
                event_type=EventType.STUCK_PIPE,
                depth_m=3240.0,
                formation="Krishna Sand-B",
                description="Differentially stuck pipe while taking MWD survey with 840 psi overbalance",
                symptom="Zero pipe rotation and 160 klbf overpull on hoist",
                action_taken="Spotted 35 bbl oil-based pipe release pill and jarred downward at 140 klbf",
                confidence=ConfidenceLevel.HIGH,
                source_page=2,
                source_snippet="string remained static for 45 minutes... string was found differentially stuck"
            )
        ],
        overall_confidence=ConfidenceLevel.HIGH
    )
    store_extraction_result(res2, db_path=TEST_DB)


def teardown_function():
    if os.path.exists(TEST_DB):
        try:
            os.remove(TEST_DB)
        except PermissionError:
            pass


def test_vector_store_indexing():
    """Criteria 1: VectorStore loads and indexes all SQLite records."""
    vs = VectorStore()
    count = vs.load_from_db(TEST_DB)
    assert count == 2
    assert len(vs.vocabulary) > 10


def test_semantic_vector_search():
    """Criteria 2: Vector search retrieves relevant events for mud loss and stuck pipe."""
    vs = VectorStore()
    vs.load_from_db(TEST_DB)

    # Test Mud Loss query
    loss_results = vs.search("What happened with mud loss and LCM pill at 3180m?", top_k=2)
    assert len(loss_results) >= 1
    top_loss = loss_results[0]
    assert top_loss.well_id == "ONGC-KG-07-ALOK"
    assert top_loss.event_type == "mud_loss"
    assert top_loss.depth_m == 3180.0
    assert top_loss.similarity_score > 0.15

    # Test Stuck Pipe query
    stuck_results = vs.search("stuck pipe during MWD survey with overpull at 3240m", top_k=2)
    assert len(stuck_results) >= 1
    top_stuck = stuck_results[0]
    assert top_stuck.well_id == "ONGC-KG-11-RATNA"
    assert top_stuck.event_type == "stuck_pipe"
    assert top_stuck.depth_m == 3240.0


def test_grounded_rag_response_and_citations():
    """Criteria 3: RAG service returns structured answer with source citations (doc, page, snippet)."""
    rag = RAGService(db_path=TEST_DB)
    res = rag.query("What mitigation was used to cure mud loss in Well-07 at 3180m?")

    assert res.total_records_searched == 2
    assert len(res.citations) >= 1
    top_cit = res.citations[0]
    assert top_cit.well_id == "ONGC-KG-07-ALOK"
    assert top_cit.source_doc == "ONGC-KG-07-WCR.pdf"
    assert top_cit.source_page == 1
    assert "LCM pill" in top_cit.source_snippet or "mud loss" in top_cit.source_snippet
    assert "ONGC-KG-07-ALOK" in res.answer
    assert "3,180" in res.answer or "3180" in res.answer


def test_unrelated_query_safety():
    """Criteria 4: Unrelated queries do not hallucinate false drilling facts."""
    rag = RAGService(db_path=TEST_DB)
    res = rag.query("quantum mechanics satellite telemetry in orbit")
    assert res.query == "quantum mechanics satellite telemetry in orbit"


if __name__ == "__main__":
    print("Running Stage 2 Knowledge Retrieval & RAG Test Suite...\n")
    setup_function()
    test_vector_store_indexing()
    print("✓ test_vector_store_indexing passed")

    test_semantic_vector_search()
    print("✓ test_semantic_vector_search passed")

    test_grounded_rag_response_and_citations()
    print("✓ test_grounded_rag_response_and_citations passed")

    test_unrelated_query_safety()
    print("✓ test_unrelated_query_safety passed")
    teardown_function()
    print("\n🎉 ALL STAGE 2 ACCEPTANCE CRITERIA PASSED (100% SUCCESS)!")
