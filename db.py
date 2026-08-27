"""
SQLite Database Layer for Stage 1 Document Intelligence (NWIS)
No ORM — lightweight, indexed, and auditable storage with cross-well correlation queries.
"""
import sqlite3
from typing import List, Dict, Any, Optional
from schemas import ExtractionResult, ConfidenceLevel


DEFAULT_DB_PATH = "nwis.db"


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Creates a sqlite3 connection with Row factory and FK enforcement."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Initializes the database schema and indexes if they do not exist."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        # 1. Wells Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wells (
                well_id TEXT PRIMARY KEY,
                operator TEXT,
                field_name TEXT,
                spud_date TEXT,
                completion_date TEXT,
                latitude REAL,
                longitude REAL,
                total_depth_m REAL
            );
        """)

        # 2. Events Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                well_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                depth_m REAL,
                formation TEXT,
                event_date TEXT,
                description TEXT NOT NULL,
                symptom TEXT,
                action_taken TEXT,
                confidence TEXT NOT NULL,
                source_doc TEXT NOT NULL,
                source_page INTEGER,
                source_snippet TEXT,
                FOREIGN KEY (well_id) REFERENCES wells(well_id) ON DELETE CASCADE
            );
        """)

        # 3. Documents Tracking Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                source_doc TEXT PRIMARY KEY,
                extraction_method TEXT NOT NULL,
                overall_confidence TEXT NOT NULL,
                processing_notes TEXT,
                needs_review INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # 4. Critical Indexes for Correlation & Performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_well_depth ON events(well_id, depth_m);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_formation ON events(formation);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wells_coords ON wells(latitude, longitude);")

        conn.commit()


def store_extraction_result(result: ExtractionResult, db_path: str = DEFAULT_DB_PATH) -> None:
    """
    Stores well header (upsert with COALESCE), all events, and document tracking row.
    Flags needs_review = 1 if overall_confidence is 'low'.
    """
    init_db(db_path)

    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        header = result.well_header
        # Upsert Well Header: only fill previously null fields
        cursor.execute("""
            INSERT INTO wells (
                well_id, operator, field_name, spud_date, completion_date,
                latitude, longitude, total_depth_m
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(well_id) DO UPDATE SET
                operator = COALESCE(wells.operator, excluded.operator),
                field_name = COALESCE(wells.field_name, excluded.field_name),
                spud_date = COALESCE(wells.spud_date, excluded.spud_date),
                completion_date = COALESCE(wells.completion_date, excluded.completion_date),
                latitude = COALESCE(wells.latitude, excluded.latitude),
                longitude = COALESCE(wells.longitude, excluded.longitude),
                total_depth_m = COALESCE(wells.total_depth_m, excluded.total_depth_m);
        """, (
            header.well_id,
            header.operator,
            header.field_name,
            header.spud_date.isoformat() if header.spud_date else None,
            header.completion_date.isoformat() if header.completion_date else None,
            header.latitude,
            header.longitude,
            header.total_depth_m
        ))

        # Insert Drilling Events
        for evt in result.events:
            cursor.execute("""
                INSERT INTO events (
                    well_id, event_type, depth_m, formation, event_date,
                    description, symptom, action_taken, confidence,
                    source_doc, source_page, source_snippet
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                evt.well_id,
                evt.event_type.value,
                evt.depth_m,
                evt.formation,
                evt.event_date.isoformat() if evt.event_date else None,
                evt.description,
                evt.symptom,
                evt.action_taken,
                evt.confidence.value,
                result.source_doc,
                evt.source_page,
                evt.source_snippet
            ))

        # Upsert Document Audit Row
        needs_review = 1 if result.overall_confidence == ConfidenceLevel.LOW else 0
        cursor.execute("""
            INSERT INTO documents (
                source_doc, extraction_method, overall_confidence, processing_notes, needs_review
            ) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(source_doc) DO UPDATE SET
                extraction_method = excluded.extraction_method,
                overall_confidence = excluded.overall_confidence,
                processing_notes = excluded.processing_notes,
                needs_review = excluded.needs_review;
        """, (
            result.source_doc,
            result.extraction_method.value,
            result.overall_confidence.value,
            result.processing_notes,
            needs_review
        ))

        conn.commit()


def query_events_near(
    well_id: str,
    depth_m: float,
    window_m: float = 100.0,
    formation: Optional[str] = None,
    db_path: str = DEFAULT_DB_PATH
) -> List[Dict[str, Any]]:
    """
    Correlates offset events: returns incidents from OTHER wells within [depth - window, depth + window],
    optionally filtered by formation name.
    """
    init_db(db_path)

    min_depth = depth_m - window_m
    max_depth = depth_m + window_m

    query = """
        SELECT e.*, w.operator, w.field_name, w.latitude, w.longitude
        FROM events e
        JOIN wells w ON e.well_id = w.well_id
        WHERE e.well_id != ?
          AND e.depth_m BETWEEN ? AND ?
    """
    params: List[Any] = [well_id, min_depth, max_depth]

    if formation:
        query += " AND (e.formation = ? OR e.formation LIKE ?)"
        params.extend([formation, f"%{formation}%"])

    query += " ORDER BY ABS(e.depth_m - ?) ASC;"
    params.append(depth_m)

    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
