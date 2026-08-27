"""
eRTMAC-NWIS Central Application Server & API Gateway
FastAPI Server providing REST APIs, WebSockets, and Frontend Static Hosting
"""
import os
import sys
import json
import asyncio
from typing import Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add current path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.data_store import (
    WELLS_DATABASE,
    GEOLOGICAL_FORMATIONS,
    HISTORICAL_OPERATIONAL_EVENTS,
    RAG_KNOWLEDGE_DOCUMENTS,
    KNOWLEDGE_GRAPH
)
from backend.ml_engine import AnalyticsEngine
from backend.rag_engine import RAGEngine
from backend.telemetry_simulator import TelemetrySimulator
from backend.ingestion_pipeline import DocumentIngestionPipeline
import backend.data_store as data_store_module

app = FastAPI(
    title="eRTMAC-NWIS Platform",
    description="AI-Powered Offset Well Knowledge & Decision Support Platform for Drilling Operations",
    version="2.4.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
analytics_engine = AnalyticsEngine()
rag_engine = RAGEngine()
telemetry_sim = TelemetrySimulator()
ingestion_pipe = DocumentIngestionPipeline(data_store_module)

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3

class ScenarioRequest(BaseModel):
    scenario: str

class IngestionRequest(BaseModel):
    filename: str
    doc_type: str
    raw_text: Optional[str] = None

# --- REST API Endpoints (Layer 5: Application Services) ---

@app.get("/api/health")
def get_health():
    return {
        "status": "ONLINE",
        "system": "eRTMAC-NWIS Central Platform",
        "version": "2.4.0",
        "telemetry_stream_hz": 10,
        "active_rig": "Deepwater Valiant (Rig-04)",
        "target_well": "KG-D6-TARGET-09"
    }

@app.get("/api/wells")
def get_wells():
    """Returns all active and offset wells with coordinate data, formations, and historical stats"""
    return {
        "active_well": WELLS_DATABASE["TARGET-09"],
        "offset_wells": [v for k, v in WELLS_DATABASE.items() if not v.get("is_active_target", False)],
        "all_wells": list(WELLS_DATABASE.values())
    }

@app.get("/api/nearby-wells")
def get_nearby_wells(lat: float = 16.2450, lng: float = 82.3520, radius_km: float = 10.0):
    """Layer 4: Nearby Wells Finder within user-defined radius"""
    results = []
    for k, well in WELLS_DATABASE.items():
        if well.get("is_active_target"):
            continue
        dist = well.get("distance_km", 0.0)
        if dist <= radius_km:
            results.append({
                **well,
                "in_radius": True
            })
    results.sort(key=lambda x: x["distance_km"])
    return {
        "query_center": {"lat": lat, "lng": lng},
        "radius_km": radius_km,
        "count": len(results),
        "wells": results
    }

@app.get("/api/formations")
def get_formations():
    """Returns stratigraphic formations column"""
    return {
        "formations": GEOLOGICAL_FORMATIONS
    }

@app.get("/api/formation-correlation")
def get_formation_correlation(depth_m: Optional[float] = None):
    """Layer 4: Depth & Formation Correlation Engine across target and offset wells"""
    target_depth = depth_m if depth_m is not None else telemetry_sim.depth_m
    return analytics_engine.compute_offset_correlations(active_depth_m=target_depth)

@app.get("/api/historical-events")
def get_historical_events(well_id: Optional[str] = None, severity: Optional[str] = None):
    """Returns historical operational events (Mud Loss, Kick, Stuck Pipe, NPT)"""
    events = HISTORICAL_OPERATIONAL_EVENTS
    if well_id:
        events = [e for e in events if e["well_id"] == well_id]
    if severity:
        events = [e for e in events if e["severity"].upper() == severity.upper()]
    return {
        "total": len(events),
        "events": events
    }

@app.get("/api/knowledge-graph")
def get_knowledge_graph():
    """Layer 3: Knowledge Graph / Event Store network schema"""
    return KNOWLEDGE_GRAPH

@app.get("/api/risk-prediction")
def get_risk_prediction():
    """Layer 4: Real-time ML Risk Prediction Models & Key Drivers"""
    current_telemetry = telemetry_sim.next_frame()
    prediction = analytics_engine.predict_realtime_risks(current_telemetry)
    return {
        "telemetry": current_telemetry,
        "prediction": prediction
    }

@app.post("/api/semantic-search")
def semantic_search(req: SearchRequest):
    """Layer 4: Semantic Search (RAG based search across reports & knowledge base)"""
    return rag_engine.search(req.query, top_k=req.top_k or 3)

@app.post("/api/scenario")
def set_telemetry_scenario(req: ScenarioRequest):
    """Sets the operational scenario for live telemetry & alert demonstrations"""
    telemetry_sim.set_scenario(req.scenario)
    return {
        "status": "SCENARIO_UPDATED",
        "current_scenario": telemetry_sim.mode
    }

@app.post("/api/ingest-document")
def ingest_document(req: IngestionRequest):
    """Layer 2: Document Ingestion, OCR, NLP Named Entity Extraction, & Indexing Pipeline"""
    result = ingestion_pipe.process_document(req.filename, req.doc_type, req.raw_text)
    return result

@app.get("/api/reports/advisory-sheet")
def get_advisory_sheet():
    """Layer 7: Outputs & Actions - Drilling Advisory Report Sheet"""
    current_telemetry = telemetry_sim.next_frame()
    risk = analytics_engine.predict_realtime_risks(current_telemetry)
    correlation = analytics_engine.compute_offset_correlations(current_telemetry["depth_m"])
    
    return {
        "report_id": f"ADV-KG-D6-09-{int(current_telemetry['timestamp'])}",
        "title": "NWIS AI Drilling Hazard & Offset Well Advisory Briefing",
        "well_name": "KG-D6-TARGET-09",
        "rig_name": "Deepwater Valiant (Rig-04)",
        "current_depth_m": current_telemetry["depth_m"],
        "current_formation": correlation["active_formation"]["name"],
        "composite_risk_score": risk["composite_risk_score"],
        "risk_level": risk["risk_level"],
        "key_drivers": risk["key_drivers"],
        "offset_incidents_nearby": correlation["nearby_incidents"],
        "actionable_recommendations": risk["recommendations"],
        "recommended_mud_weight_window": "10.7 - 10.9 ppg (Max ECD <= 11.10 ppg)",
        "max_recommended_flow_rate": "620 gpm",
        "max_connection_static_time": "10 minutes"
    }

# --- WebSocket Streaming (10Hz / 1-sec Real-time Telemetry Stream) ---

@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            frame = telemetry_sim.next_frame()
            risk = analytics_engine.predict_realtime_risks(frame)
            payload = {
                "telemetry": frame,
                "risk": risk
            }
            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass

# Mount frontend static files
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def serve_index():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse("<h1>eRTMAC-NWIS Backend Online</h1><p>Frontend loading...</p>")

if __name__ == "__main__":
    import uvicorn
    print("Starting eRTMAC-NWIS Platform on http://127.0.0.1:8000 ...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
