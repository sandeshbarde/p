# eRTMAC-NWIS (Nearby Wells Intelligence System)
### AI-Powered Offset Well Knowledge & Decision Support Platform for Drilling Operations

Full working model implementing all 8 architectural layers from the system design specification:

---

## 🏛️ Architectural Mapping & Features

| Architectural Layer | Implementation Component | Functionality |
|---|---|---|
| **1. Data Sources** | `backend/data_store.py` | Structured WCRs, Daily Drilling Reports (DDRs), Mud Logging DBs, Trajectory Surveys, Casing schemes, Historical Operational Incidents (Mud Loss, Stuck Pipe, Kick, NPT). |
| **2. Ingestion Layer** | `backend/ingestion_pipeline.py` & `frontend/js/ingestion.js` | Simulated multi-stage document ingestion: OCR text extraction (LayoutLM), NLP Named Entity Recognition (NER), Schema Normalization (TVD/EMW), and Data Quality Validation. |
| **3. Central Data Platform** | `backend/data_store.py` (Structured, Unstructured, Knowledge Graph, Time-Series, Geospatial, Vector Store) | Relational well repository, JSON unstructured storage, graph nodes & links, geospatial coordinates, and vector embeddings. |
| **4. AI/ML & Analytics Engine** | `backend/ml_engine.py` & `backend/rag_engine.py` | • **Nearby Wells Finder**: Geospatial radius query engine<br>• **Depth & Formation Correlation Engine**: Multi-well cross-track lithology alignment<br>• **Risk Prediction Models**: Real-time multi-hazard ML scores (Mud Loss, Stuck Pipe, Kick) with SHAP feature drivers<br>• **Recommendation Engine**: Actionable mitigation checklists<br>• **Semantic Search & RAG**: Vector similarity search with citations. |
| **5. Application Services Layer** | `backend/server.py` | FastAPI REST API Gateway, WebSocket 10Hz streaming, RBAC audit control, and alert broadcasting. |
| **6. Presentation Layer** | `frontend/index.html`, `styles.css`, `app.js` | **Interactive Modern RTOC Dashboard**:<br>1. **Interactive Map View**: Leaflet geospatial map with active/offset wells and radius controller<br>2. **Well Summary Panel**: Key well metrics, bit details, casing program<br>3. **Events & Lessons Timeline**: Depth-correlated historical incident cards<br>4. **Risk & Prediction Panel**: Semi-circular animated risk gauge meter (0.82 High Risk), probabilities, and SHAP key drivers<br>5. **Real-time Drilling Panel**: Live streaming multi-track telemetry charts (ROP, WOB, RPM, SPP, Flow Out/In delta, Gas)<br>6. **Recommendation Panel**: Proactive alerts and step-by-step mitigation workflows. |
| **7. Outputs & Actions** | `backend/server.py` (`/api/reports/advisory-sheet`) & `frontend/js/advisory.js` | Proactive risk alerts, decision support advisory sheet, 1-click printable PDF / JSON export. |
| **8. Foundation Layer** | Python 3.14 + FastAPI + WebSocket + Tailwind CSS + Chart.js + Leaflet.js | Scalable, high-availability async backend and reactive frontend. |

---

## 🚀 Quick Start Guide

### 1. Launch the Server
```bash
python start_app.py
```
Or with Uvicorn:
```bash
uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

### 2. Open the Web Application
Open your web browser and navigate to:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 🧪 Running Automated Tests
```bash
python test_server.py
```
All 8 core end-to-end integration tests will execute and validate the complete operational pipeline.

---

## 🕹️ Interactive Scenarios
Use the top-bar **Sim Scenario** selector to test dynamic well responses:
1. **⚠️ Approaching Mud Loss Zone (3,180m)**: Triggers high-risk alert (0.82) matching the diagram, showing flow deficit and loss mitigation recommendations.
2. **🟢 Normal Drilling Operations**: Stable drilling envelope with nominal parameters.
3. **🚨 Gas Kick Influx @ 3,310m**: Pit gain (+12 bbl), flow out surge, and Driller's Method kill procedures.
4. **🛑 Differential Stuck Pipe @ 3,240m**: Torque spike, ROP stall, and soaking pill jarring workflow.
