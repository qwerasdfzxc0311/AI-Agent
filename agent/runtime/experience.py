"""Persistent task experience and human-approved reusable lessons."""
from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


_SECRET_PATTERNS = (
    re.compile(r"(?i)\b(api[_-]?key|password|passwd|secret|token)\s*[:=]\s*\S+"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~-]+"),
)


class ExperienceStore:
    """Stores task outcomes; lessons remain candidates until explicitly approved."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS task_experience (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    goal TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS lessons (
                    lesson_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson TEXT NOT NULL,
                    evidence_refs TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('candidate','approved','rejected')),
                    approved_by TEXT,
                    created_at TEXT NOT NULL,
                    reviewed_at TEXT
                );
            """)

    def _connect(self):
        db = sqlite3.connect(self.database, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    @staticmethod
    def _safe_text(value: str, limit: int) -> str:
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            raise ValueError("Text must be non-empty and within the length limit")
        if any(pattern.search(value) for pattern in _SECRET_PATTERNS):
            raise ValueError("Potential secret detected; do not store credentials")
        return value.strip()

    def record_task(self, task_id: str, state: str, goal: str, summary: str) -> int:
        task_id = self._safe_text(task_id, 100)
        goal = self._safe_text(goal, 1000)
        summary = self._safe_text(summary, 2000)
        if state not in {"COMPLETE", "FAILED", "PAUSED"}:
            raise ValueError("Unsupported task state")
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO task_experience(task_id,state,goal,summary,created_at) VALUES(?,?,?,?,?)",
                (task_id, state, goal, summary, datetime.now(timezone.utc).isoformat()),
            )
            return int(cursor.lastrowid)

    def propose_lesson(self, lesson: str, evidence_refs: list[str]) -> int:
        lesson = self._safe_text(lesson, 1500)
        if not isinstance(evidence_refs, list) or not evidence_refs or len(evidence_refs) > 10:
            raise ValueError("Provide 1..10 evidence references")
        refs = [self._safe_text(item, 300) for item in evidence_refs]
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO lessons(lesson,evidence_refs,status,created_at) VALUES(?,?,?,?)",
                (lesson, "\n".join(refs), "candidate", datetime.now(timezone.utc).isoformat()),
            )
            return int(cursor.lastrowid)

    def review_lesson(self, lesson_id: int, *, approved: bool, reviewer: str) -> None:
        reviewer = self._safe_text(reviewer, 100)
        status = "approved" if approved else "rejected"
        with self._connect() as db:
            cursor = db.execute(
                "UPDATE lessons SET status=?, approved_by=?, reviewed_at=? "
                "WHERE lesson_id=? AND status='candidate'",
                (status, reviewer, datetime.now(timezone.utc).isoformat(), int(lesson_id)),
            )
            if cursor.rowcount != 1:
                raise KeyError("Candidate lesson not found or already reviewed")

    def search_approved(self, query: str, limit: int = 8) -> list[str]:
        query = self._safe_text(query, 300).lower()
        limit = max(1, min(int(limit), 20))
        terms = [term for term in re.findall(r"[a-zA-Z0-9_'-]{3,}", query)[:8]]
        if not terms:
            return []
        clauses = " OR ".join("lower(lesson) LIKE ?" for _ in terms)
        with self._connect() as db:
            rows = db.execute(
                f"SELECT lesson FROM lessons WHERE status='approved' AND ({clauses}) "
                "ORDER BY lesson_id DESC LIMIT ?",
                [f"%{term}%" for term in terms] + [limit],
            ).fetchall()
        return [row["lesson"] for row in rows]

    def candidates(self, limit: int = 50) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT lesson_id,lesson,evidence_refs,created_at FROM lessons "
                "WHERE status='candidate' ORDER BY lesson_id LIMIT ?",
                (max(1, min(int(limit), 100)),),
            ).fetchall()
        return [dict(row) for row in rows]
