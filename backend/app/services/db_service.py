"""SQLite persistence repository for TalentLens AI analysis history."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.config.settings import settings


class DatabaseService:
    """Zero-server SQLite wrapper using context-managed connections."""

    def __init__(self, db_path: Path = settings.db_path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_label TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    filename TEXT,
                    target_role TEXT NOT NULL,
                    predicted_role TEXT NOT NULL,
                    prediction_confidence REAL NOT NULL,
                    ats_score REAL NOT NULL,
                    jd_similarity REAL,
                    skill_coverage REAL NOT NULL,
                    word_count INTEGER NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at DESC)"
            )
            conn.commit()

    def is_ready(self) -> bool:
        try:
            with self._connect() as conn:
                conn.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False

    def save_analysis(self, payload: dict[str, Any]) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses (
                    candidate_label, source_type, filename, target_role,
                    predicted_role, prediction_confidence, ats_score,
                    jd_similarity, skill_coverage, word_count,
                    result_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["candidate_label"],
                    payload["source_type"],
                    payload.get("filename"),
                    payload["effective_target_role"],
                    payload["predicted_role"],
                    payload["prediction_confidence"],
                    payload["ats_score"],
                    payload.get("jd_similarity_score"),
                    payload["skill_coverage_score"],
                    payload["signals"]["word_count"],
                    json.dumps(payload),
                    payload["created_at"],
                ),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def update_analysis_id_in_json(self, analysis_id: int, payload: dict[str, Any]) -> None:
        payload["analysis_id"] = analysis_id
        with self._connect() as conn:
            conn.execute(
                "UPDATE analyses SET result_json = ? WHERE id = ?",
                (json.dumps(payload), analysis_id),
            )
            conn.commit()

    def list_history(self, limit: int = 25) -> list[dict[str, Any]]:
        safe_limit = max(1, min(100, int(limit)))
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, candidate_label, source_type, filename, target_role,
                       predicted_role, prediction_confidence, ats_score,
                       jd_similarity, skill_coverage, word_count, created_at
                FROM analyses
                ORDER BY id DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_history_detail(self, analysis_id: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM analyses WHERE id = ?", (analysis_id,)
            ).fetchone()
        if not row:
            return None
        record = dict(row)
        record["result"] = json.loads(record.pop("result_json"))
        return record

    def delete_history(self, analysis_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_stats(self) -> dict[str, Any]:
        with self._connect() as conn:
            agg = conn.execute(
                """
                SELECT COUNT(*) AS total,
                       COALESCE(AVG(ats_score), 0) AS avg_ats,
                       COALESCE(MAX(ats_score), 0) AS max_ats,
                       COALESCE(AVG(skill_coverage), 0) AS avg_skill
                FROM analyses
                """
            ).fetchone()
            top_row = conn.execute(
                """
                SELECT predicted_role, COUNT(*) AS cnt
                FROM analyses
                GROUP BY predicted_role
                ORDER BY cnt DESC
                LIMIT 1
                """
            ).fetchone()
        return {
            "total_analyses": int(agg["total"]),
            "avg_ats_score": round(float(agg["avg_ats"]), 1),
            "highest_ats_score": round(float(agg["max_ats"]), 1),
            "avg_skill_coverage": round(float(agg["avg_skill"]), 1),
            "top_predicted_role": top_row["predicted_role"] if top_row else None,
        }


db_service = DatabaseService()
