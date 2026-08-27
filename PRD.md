# Product Requirements Document (PRD)
## Nearby Wells Intelligence System (NWIS)
### AI-Powered Offset-Well Knowledge & Decision Support Platform for Drilling Operations

---

## 1. Executive Summary & Problem Statement
In oil & gas drilling operations (such as ONGC offshore & onshore campaigns), drilling into unpredicted subsurface hazards—such as **severe mud loss**, **differential pipe sticking**, **gas kicks**, and **overpressure zones**—causes catastrophic **Non-Productive Time (NPT)**, equipment losses, and multi-crore operational delays.

While extensive legacy drilling data exists in **Well Completion Reports (WCRs)**, **Daily Drilling Reports (DDRs)**, and **Mud Logs**, these documents are unstructured, siloed in PDFs, and inaccessible to drillers in real time.

**NWIS** bridges this gap by creating an end-to-end automated pipeline:
$$\text{Raw Drilling Documents (PDFs)} \xrightarrow{\text{Doc Intelligence}} \text{Structured SQL + Vector Graph DB} \xrightarrow{\text{Offset Correlation}} \text{Real-Time Risk Alerts \& Decision Support}$$

---

## 2. 5-Layer AI Pipeline Architecture

```mermaid
graph TD
    subgraph L1["Layer 1: Document Intelligence Layer (OCR + NLP)"]
        D1["Digital PDFs / WCRs / DDRs"] --> P1["pdfplumber / Docling Structure Parser"]
        D2["Scanned / Degraded PDFs"] --> P2["VLM / Vision OCR Routing"]
        P1 --> LLM_EXT["LLM Tool-Use Structured Extractor (JSON Schema Guaranteed)"]
        P2 --> LLM_EXT
        LLM_EXT --> VAL["Pydantic Strict Validation & Guardrails"]
    end

    subgraph L3_DB["Storage & Data Platform"]
        VAL --> SQL_DB[("SQLite Relational DB: wells, events, documents")]
        VAL --> VEC_DB[("Vector Store / Embeddings")]
    end

    subgraph L2["Layer 2: Knowledge Retrieval Layer (Search / RAG)"]
        SQL_DB --> RAG_ENG["RAG Semantic Retrieval Engine"]
        VEC_DB --> RAG_ENG
        Q["Driller Query"] --> RAG_ENG
        RAG_ENG --> ANS["Grounded Answer + Verbatim Snippet & Page Citations"]
    end

    subgraph L3_Corr["Layer 3: Correlation & Analytics Layer"]
        SQL_DB --> CORR["Geospatial (Haversine) + Depth Window (±100m) + Stratigraphic Formation Matcher"]
    end

    subgraph L4["Layer 4: Predictive Risk Models"]
        CORR --> ML_RISK["Multi-Hazard ML Models: Mud Loss, Stuck Pipe, Kick Probabilities"]
    end

    subgraph L5["Layer 5: Alerting & Recommendation Layer"]
        ML_RISK --> ALERTS["Proactive Real-Time Hazard Alerts + Actionable Mitigation Protocols"]
    end
```

---

## 3. Project Directory & Dataset Organization

```
/p
├── PRD.md                       # Product Requirements Document & Architecture
├── schemas.py                   # Pydantic v2 strict schemas (WellHeader, DrillingEvent, ExtractionResult)
├── pdf_ingest.py                # PDF Ingestion & Structure Extractor (pdfplumber, table flattening, page tagging)
├── llm_extractor.py             # Schema-guaranteed LLM tool-use extractor (Anthropic SDK + Mock Client fallback)
├── db.py                        # SQLite layer (wells, events, documents tables, indexing & correlation queries)
├── pipeline.py                  # CLI Batch Orchestrator (Single file & Directory batching)
├── test_stage1.py               # Complete Stage 1 Definition of Done Test Suite
├── sample_data/                 # Synthetic & test reports generator
│   ├── generate_sample_report.py
│   └── test_reports/
├── data/                        # Dataset Organization Directory
│   ├── wcr_digital/             # Digital-native PDFs (with searchable text layer)
│   ├── wcr_scanned_clean/       # Clean scanned PDFs
│   ├── wcr_scanned_bad/         # Degraded / blurry scans (flagged for review)
│   ├── well_metadata/           # Well coordinates, spud dates, TD
│   ├── trajectory_survey/       # Directional surveys (MD, Inc, Azi, TVD)
│   ├── glossary/                # Petroleum drilling terminology & abbreviations
│   └── mock_incidents/          # Synthetic incident records for testing
├── backend/                     # Multi-asset FastAPI server & decision support APIs
└── frontend/                    # Executive & Engineering RTOC Dashboard UI
```

---

## 4. 6-Stage Implementation Roadmap

| Stage | Focus Area | Core Technologies | Deliverables |
|---|---|---|---|
| **Stage 1 (Current)** | **Document Intelligence Layer (Happy Path)** | `pdfplumber`, `pydantic v2`, `anthropic`, `sqlite3` | Digital PDF parsing $\rightarrow$ strict JSON tool extraction $\rightarrow$ schema validation $\rightarrow$ SQLite insertion with traceability. |
| **Stage 2** | **Knowledge Retrieval & Semantic Search** | Vector Store (Chroma / FAISS), Embeddings, RAG | Natural language drilling Q&A with grounded source citations (`well_id` + page + snippet). |
| **Stage 3** | **Scanned & Degraded Documents** | VLM / Vision Routing, OCR Quality Tagging | Routing layer for non-digital scans, tagging `"confidence": "low"` and `needs_review=1`. |
| **Stage 4** | **Correlation Logic (Geospatial + Depth + Formation)** | Haversine distance, Depth window ($\pm 100\text{m}$) SQL queries | Cross-well offset hazard correlation without heavy ML infra. |
| **Stage 5** | **Predictive Risk Modeling & Alerting** | Anomaly detection, Real-time Stream matching | Real-time risk probability gauge (Mud Loss, Stuck Pipe, Kick) and automated mitigation checklists. |
| **Stage 6** | **Hackathon Live Demo Polish** | End-to-End Live Workflow & Live Audio Readout | Before/after live document ingestion demo + real-time rig hazard alert walkthrough. |

---

## 5. Stage 1 Technical Contract & Non-Negotiables

1. **Zero Hallucination Guarantee**: Any field not explicitly stated in the source text must be stored as `None` (`null`), never guessed or inferred.
2. **Full Source Traceability**: Every extracted drilling event must retain `source_page` and a verbatim `<25` words `source_snippet`.
3. **Graceful Failure Isolation**: Malformed inputs or LLM validation errors must never crash batch jobs; they are flagged as `manual_flag` with `needs_review=1`.
4. **Dual Execution Mode**: Supports both `AnthropicLLMClient` (when `ANTHROPIC_API_KEY` is present) and `MockLLMClient` (for zero-cost deterministic offline testing).
