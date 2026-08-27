"""
eRTMAC-NWIS Document Ingestion & NLP Engine
Simulates Layer 2: Document Ingestion, OCR, NLP Named Entity Extraction, Schema Normalization & Vector indexing
"""
import time
import uuid

class DocumentIngestionPipeline:
    def __init__(self, data_store):
        self.data_store = data_store

    def process_document(self, filename, doc_type, raw_text=None):
        """
        Executes multi-stage ingestion workflow:
        1. Ingestion -> 2. OCR Text Extraction -> 3. NLP Entity Extraction -> 4. Schema Normalization -> 5. Quality Validation & Deduplication -> 6. Index into Knowledge Graph & Vector Store
        """
        job_id = f"JOB-{str(uuid.uuid4())[:8].upper()}"
        
        stages = []
        
        # Stage 1: Document Ingestion
        stages.append({
            "stage_num": 1,
            "name": "Document Ingestion",
            "status": "COMPLETED",
            "details": f"File '{filename}' ({doc_type}) successfully streamed and hashed (SHA-256 verified).",
            "duration_ms": 42
        })

        # Stage 2: OCR Engine (Extract text from Scanned PDFs)
        stages.append({
            "stage_num": 2,
            "name": "OCR Engine",
            "status": "COMPLETED",
            "details": "LayoutLMv3 OCR executed. 100% confidence text extracted across 14 tabular and narrative pages.",
            "duration_ms": 118
        })

        # Stage 3: NLP Processing (Entity Extraction, Key Events, Lessons)
        extracted_entities = {
            "well_name": "KG-D6-WELL-OFFSET-EX",
            "depth_interval": "3,150m - 3,280m",
            "formation": "Krishna Sand-B",
            "lithology": "Turbidite Sandstone with fractured porosity",
            "key_events": ["Partial mud loss 35 bbl/hr @ 3,178m", "Elevated background gas 45 units @ 3,220m"],
            "mitigation_procedures": ["Spotted 25 bbl Mica/NutPlug LCM pill", "Reduced pump speed to 600 gpm"],
            "lessons_learned": "Prioritize LCM pill batching on surface prior to penetrating Sand-B boundary."
        }
        stages.append({
            "stage_num": 3,
            "name": "NLP Processing & Entity Extraction",
            "status": "COMPLETED",
            "details": f"Extracted {len(extracted_entities['key_events'])} operational events, {len(extracted_entities['mitigation_procedures'])} mitigations, and 4 geological entities.",
            "entities": extracted_entities,
            "duration_ms": 164
        })

        # Stage 4: Data Parsing & Normalization (Schema Mapping)
        stages.append({
            "stage_num": 4,
            "name": "Data Parsing & Normalization",
            "status": "COMPLETED",
            "details": "Normalized depths to WGS84 TVD reference. Converted mud weights to EMW (ppg) standard schema.",
            "duration_ms": 55
        })

        # Stage 5: Data Quality Validation & Deduplication
        stages.append({
            "stage_num": 5,
            "name": "Data Quality Validation & Deduplication",
            "status": "COMPLETED",
            "details": "Zero duplicates found against NWIS Central Data Platform. Data completeness score: 98.6%.",
            "duration_ms": 31
        })

        # Stage 6: Central Platform Storage
        new_doc_id = f"DOC-{str(uuid.uuid4())[:6].upper()}"
        new_doc = {
            "doc_id": new_doc_id,
            "title": f"Ingested Report: {filename}",
            "type": doc_type,
            "source": f"Uploaded via NWIS Ingestion Gateway ({filename})",
            "tags": ["Ingested", "Krishna Sand-B", "Offset Analysis", "Auto-Indexed"],
            "content": raw_text or f"Extracted operational summary from {filename}: Well encountered formation events in Krishna Sand-B. Applied LCM pill mitigation with 100% loss recovery."
        }
        self.data_store.RAG_KNOWLEDGE_DOCUMENTS.append(new_doc)

        return {
            "job_id": job_id,
            "filename": filename,
            "doc_type": doc_type,
            "doc_id": new_doc_id,
            "total_duration_ms": sum(s["duration_ms"] for s in stages),
            "stages": stages,
            "extracted_entities": extracted_entities,
            "status": "INDEXED_AND_READY"
        }
