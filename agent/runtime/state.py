"""SQLite-backed task checkpoints and append-only runtime events."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


TASK_STATES = {
    "RECEIVED", "UNDERSTAND", "PLAN", "AUTHORIZE", "EXECUTE",
    "VERIFY", "REVIEW", "COMPLETE", "NEEDS_INPUT", "PAUSED",
    "CANCELLED", "FAILED",
}
_ALLOWED = {
    "RECEIVED": {"UNDERSTAND", "NEEDS_INPUT", "CANCELLED", "FAILED"},
    "UNDERSTAND": {"PLAN", "NEEDS_INPUT", "FAILED", "CANCELLED"},
    "PLAN": {"AUTHORIZE", "NEEDS_INPUT", "FAILED", "CANCELLED"},
    "AUTHORIZE": {"EXECUTE", "PAUSED", "CANCELLED", "NEEDS_INPUT"},
    "EXECUTE": {"VERIFY", "PAUSED", "FAILED", "CANCELLED", "NEEDS_INPUT"},
    "VERIFY": {"REVIEW", "EXECUTE", "FAILED", "PAUSED"},
    "REVIEW": {"COMPLETE", "EXECUTE", "NEEDS_INPUT", "FAILED"},
    "NEEDS_INPUT": {"UNDERSTAND", "PLAN", "CANCELLED"},
    "PAUSED": {"EXECUTE", "VERIFY", "CANCELLED"},
    "FAILED": set(), "COMPLETE": set(), "CANCELLED": set(),
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class InvalidTransition(ValueError):
    pass


class TaskStore:
    """Persistent task state; each transition also records an audit event."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    goal TEXT NOT NULL,
                    state TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(task_id) REFERENCES tasks(task_id)
                );
                CREATE INDEX IF NOT EXISTS idx_events_task ON events(task_id, event_id);
            """)

    def _connect(self):
        db = sqlite3.connect(self.database, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def create(self, goal: str, payload: dict[str, Any] | None = None) -> str:
        if not goal or not goal.strip():
            raise ValueError("Task goal cannot be empty")
        task_id = str(uuid.uuid4())
        now = _now()
        data = json.dumps(payload or {}, ensure_ascii=False)
        with self._connect() as db:
            db.execute(
                "INSERT INTO tasks VALUES (?, ?, 'RECEIVED', ?, ?, ?)",
                (task_id, goal.strip(), data, now, now),
            )
            self._event(db, task_id, "TASK_CREATED", {"goal": goal.strip()})
        return task_id

    def transition(self, task_id: str, new_state: str,
                   payload: dict[str, Any] | None = None) -> None:
        if new_state not in TASK_STATES:
            raise ValueError("Unknown task state: " + new_state)
        with self._connect() as db:
            row = db.execute("SELECT state, payload FROM tasks WHERE task_id=?",
                             (task_id,)).fetchone()
            if row is None:
                raise KeyError(task_id)
            old_state = row["state"]
            if new_state not in _ALLOWED[old_state]:
                raise InvalidTransition(f"{old_state} -> {new_state} is not allowed")
            merged = json.loads(row["payload"])
            if payload:
                merged.update(payload)
            db.execute(
                "UPDATE tasks SET state=?, payload=?, updated_at=? WHERE task_id=?",
                (new_state, json.dumps(merged, ensure_ascii=False), _now(), task_id),
            )
            self._event(db, task_id, "STATE_CHANGED",
                        {"from": old_state, "to": new_state, "payload": payload or {}})

    def get(self, task_id: str) -> dict[str, Any] | None:
        with self._connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if row is None:
            return None
        result = dict(row)
        result["payload"] = json.loads(result["payload"])
        return result

    def events(self, task_id: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT event_id, event_type, payload, created_at FROM events "
                "WHERE task_id=? ORDER BY event_id", (task_id,)
            ).fetchall()
        return [{**dict(row), "payload": json.loads(row["payload"])} for row in rows]

    @staticmethod
    def _event(db, task_id: str, event_type: str, payload: dict[str, Any]) -> None:
        db.execute(
            "INSERT INTO events(task_id,event_type,payload,created_at) VALUES(?,?,?,?)",
            (task_id, event_type, json.dumps(payload, ensure_ascii=False), _now()),
        )
