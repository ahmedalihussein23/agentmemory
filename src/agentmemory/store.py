"""Small local SQLite store for explicitly managed project memories."""
from __future__ import annotations
import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, path: str | Path):
        self.path = str(path)
        self._initialize()

    def _connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def _initialize(self):
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project TEXT NOT NULL,
                content TEXT NOT NULL,
                tags_json TEXT NOT NULL DEFAULT '[]',
                created_at INTEGER NOT NULL,
                expires_at INTEGER
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS memories_project ON memories(project)")

    def add(self, project: str, content: str, *, tags: list[str] | None = None,
            ttl_seconds: int | None = None, now: int | None = None) -> int:
        project, content = project.strip(), content.strip()
        if not project or not content:
            raise ValueError("project and content must be non-empty")
        if tags is None: tags = []
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            raise ValueError("tags must be a list of strings")
        if ttl_seconds is not None and (not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or ttl_seconds < 1):
            raise ValueError("ttl_seconds must be a positive integer")
        created = int(time.time()) if now is None else int(now)
        expires = created + ttl_seconds if ttl_seconds is not None else None
        with self._connect() as db:
            cursor = db.execute("INSERT INTO memories(project,content,tags_json,created_at,expires_at) VALUES(?,?,?,?,?)",
                                (project, content, json.dumps(tags, ensure_ascii=False), created, expires))
            return int(cursor.lastrowid)

    def search(self, project: str, query: str, *, now: int | None = None, limit: int = 50) -> list[dict[str, Any]]:
        project, query = project.strip(), query.strip().casefold()
        if not project or not query:
            raise ValueError("project and query must be non-empty")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        moment = int(time.time()) if now is None else int(now)
        terms = [term for term in query.split() if term]
        with self._connect() as db:
            rows = db.execute("SELECT * FROM memories WHERE project=? AND (expires_at IS NULL OR expires_at>?) ORDER BY created_at DESC,id DESC",
                              (project, moment)).fetchall()
        scored = []
        for row in rows:
            content = row["content"].casefold()
            tags = json.loads(row["tags_json"])
            tag_text = " ".join(tags).casefold()
            score = sum(content.count(term) + tag_text.count(term) * 2 for term in terms)
            if score:
                scored.append((score, row))
        scored.sort(key=lambda item: (-item[0], -item[1]["created_at"], -item[1]["id"]))
        return [self._public(row, score) for score, row in scored[:limit]]

    def list(self, project: str, *, now: int | None = None, limit: int = 100) -> list[dict[str, Any]]:
        moment = int(time.time()) if now is None else int(now)
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        with self._connect() as db:
            rows = db.execute("SELECT * FROM memories WHERE project=? AND (expires_at IS NULL OR expires_at>?) ORDER BY created_at DESC,id DESC LIMIT ?",
                              (project.strip(), moment, limit)).fetchall()
        return [self._public(row) for row in rows]

    def delete(self, memory_id: int) -> bool:
        if not isinstance(memory_id, int) or isinstance(memory_id, bool) or memory_id < 1:
            raise ValueError("memory_id must be a positive integer")
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories WHERE id=?", (memory_id,))
            return cursor.rowcount == 1

    def delete_project(self, project: str) -> int:
        project = project.strip()
        if not project:
            raise ValueError("project must be non-empty")
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories WHERE project=?", (project,))
            return cursor.rowcount

    def purge_expired(self, *, now: int | None = None) -> int:
        moment = int(time.time()) if now is None else int(now)
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories WHERE expires_at IS NOT NULL AND expires_at<=?", (moment,))
            return cursor.rowcount

    @staticmethod
    def _public(row, score: int | None = None) -> dict[str, Any]:
        result = {"id": row["id"], "project": row["project"], "content": row["content"],
                  "tags": json.loads(row["tags_json"]), "created_at": row["created_at"], "expires_at": row["expires_at"]}
        if score is not None: result["lexical_score"] = score
        return result
