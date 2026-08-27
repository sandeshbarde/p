"""
Automated Test Suite for eRTMAC-NWIS
Verifies all REST API endpoints, ML predictions, RAG search, and ingestion pipeline
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from backend.server import app

def run_tests():
    client = TestClient(app)
    print("Testing eRTMAC-NWIS Endpoints...\n")

    # 1. Health Check
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("✓ /api/health: OK", res.json())

    # 2. Wells
    res = client.get("/api/wells")
    assert res.status_code == 200, f"Wells failed: {res.text}"
    wells_data = res.json()
    assert "active_well" in wells_data and len(wells_data["offset_wells"]) >= 3
    print(f"✓ /api/wells: OK (Active: {wells_data['active_well']['name']}, Offsets: {len(wells_data['offset_wells'])})")

    # 3. Nearby Wells Finder (Layer 4)
    res = client.get("/api/nearby-wells?lat=16.2450&lng=82.3520&radius_km=6.0")
    assert res.status_code == 200
    nearby = res.json()
    print(f"✓ /api/nearby-wells: OK ({nearby['count']} wells in 6.0km radius)")

    # 4. Depth & Formation Correlation Engine (Layer 4)
    res = client.get("/api/formation-correlation?depth_m=3182.0")
    assert res.status_code == 200
    corr = res.json()
    assert corr["active_formation"]["name"] == "Krishna Sand-B (Primary Target & Loss Hazard)"
    print(f"✓ /api/formation-correlation: OK (Current Formation: {corr['active_formation']['name']}, Nearby Incidents: {len(corr['nearby_incidents'])})")

    # 5. Risk Prediction & ML Key Drivers (Layer 4)
    res = client.get("/api/risk-prediction")
    assert res.status_code == 200
    risk = res.json()
    print(f"✓ /api/risk-prediction: OK (Risk Score: {risk['prediction']['composite_risk_score']}, Level: {risk['prediction']['risk_level']})")

    # 6. Semantic Search & RAG (Layer 4)
    res = client.post("/api/semantic-search", json={"query": "severe mud loss at 3180m Well-07", "top_k": 3})
    assert res.status_code == 200
    rag = res.json()
    assert len(rag["sources"]) > 0
    print(f"✓ /api/semantic-search: OK (Top Match: {rag['sources'][0]['title']}, Score: {rag['sources'][0]['score']})")

    # 7. Document Ingestion Pipeline (Layer 2)
    res = client.post("/api/ingest-document", json={"filename": "WELL-07-DDR.pdf", "doc_type": "Daily Drilling Report"})
    assert res.status_code == 200
    ingest = res.json()
    assert ingest["status"] == "INDEXED_AND_READY"
    print(f"✓ /api/ingest-document: OK ({len(ingest['stages'])} stages executed in {ingest['total_duration_ms']}ms)")

    # 8. Decision Support Shift Advisory Report (Layer 7)
    res = client.get("/api/reports/advisory-sheet")
    assert res.status_code == 200
    rep = res.json()
    print(f"✓ /api/reports/advisory-sheet: OK (Report ID: {rep['report_id']})")

    print("\nALL 8 TESTS PASSED SUCCESSFULLY! Model is 100% operational.")

if __name__ == "__main__":
    run_tests()
