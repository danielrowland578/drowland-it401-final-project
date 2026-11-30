"""Local SQLite snapshots and append-only human reviews, separate from asset MySQL."""
import json
import sqlite3
from contextlib import contextmanager
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class DecisionStore:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection, connection:
            connection.row_factory = sqlite3.Row
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS comparisons (
                    id TEXT PRIMARY KEY, created_at TEXT NOT NULL, threat_id TEXT NOT NULL,
                    snapshot TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reviews (
                    id INTEGER PRIMARY KEY, comparison_id TEXT NOT NULL,
                    created_at TEXT NOT NULL, choice TEXT NOT NULL, reason TEXT NOT NULL,
                    usefulness INTEGER NOT NULL, issue TEXT NOT NULL, outcome TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS review_comparison ON reviews(comparison_id);
            """)
            yield connection

    @staticmethod
    def now():
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def save(self, snapshot):
        identifier = uuid4().hex
        snapshot = {**snapshot, "id": identifier, "created_at": self.now()}
        with self.connect() as db:
            db.execute("INSERT INTO comparisons VALUES (?, ?, ?, ?)",
                       (identifier, snapshot["created_at"], snapshot["threat"]["id"], json.dumps(snapshot)))
        return identifier

    def get(self, identifier):
        with self.connect() as db:
            row = db.execute("SELECT snapshot FROM comparisons WHERE id = ?", (identifier,)).fetchone()
        return json.loads(row[0]) if row else None

    def history(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                "SELECT id, created_at, threat_id FROM comparisons ORDER BY created_at DESC, rowid DESC LIMIT 20")]

    def reviews(self, identifier):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM reviews WHERE comparison_id = ? ORDER BY id DESC", (identifier,))]

    def feedback(self, threat_id):
        with self.connect() as db:
            return [dict(row) for row in db.execute("""
                SELECT r.choice, r.reason, r.usefulness, r.issue, r.outcome FROM reviews r
                JOIN comparisons c ON c.id = r.comparison_id WHERE c.threat_id = ?
                ORDER BY r.id DESC LIMIT 3
            """, (threat_id,))]

    def review(self, identifier, form):
        snapshot = self.get(identifier)
        if snapshot is None:
            raise ValueError("Comparison not found.")
        choice, reason = form.get("choice", ""), form.get("reason", "").strip()
        issue, outcome = form.get("issue", ""), form.get("outcome", "")
        try:
            usefulness = int(form.get("usefulness", ""))
        except (ValueError, TypeError) as exc:
            raise ValueError("Rate usefulness from 1 to 5.") from exc
        if choice not in ("verify", "contain", "monitor", "defer", "reject"):
            raise ValueError("Choose a response, defer, or reject all options.")
        if not 1 <= len(reason) <= 1500 or not 1 <= usefulness <= 5:
            raise ValueError("Provide a reason (1–1,500 characters) and usefulness rating (1–5).")
        if issue not in ("none", "unsupported", "unclear", "unsafe", "missing-context"):
            raise ValueError("Choose a valid recommendation concern.")
        if outcome not in ("not-assessed", "helped", "no-change", "worsened"):
            raise ValueError("Choose a valid observed outcome.")
        with self.connect() as db:
            db.execute("INSERT INTO reviews (comparison_id, created_at, choice, reason, usefulness, issue, outcome) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (identifier, self.now(), choice, reason, usefulness, issue, outcome))

    def metrics(self):
        # Latest review per comparison prevents repeated feedback inflating evaluation.
        with self.connect() as db:
            total = db.execute("SELECT COUNT(*) FROM comparisons").fetchone()[0]
            rows = db.execute("""SELECT r.*, c.snapshot FROM reviews r JOIN comparisons c
                ON c.id = r.comparison_id WHERE r.id IN
                (SELECT MAX(id) FROM reviews GROUP BY comparison_id)""").fetchall()
        reviewed = len(rows)
        agreement = sum(row["choice"] in json.loads(row["snapshot"])["top_ids"] for row in rows)
        return {"total": total, "reviewed": reviewed,
                "usefulness": round(sum(row["usefulness"] for row in rows) / reviewed, 2) if reviewed else None,
                "agreement": round(100 * agreement / reviewed) if reviewed else None,
                "concerns": sum(row["issue"] != "none" for row in rows),
                "outcomes": {key: sum(row["outcome"] == key for row in rows)
                             for key in ("not-assessed", "helped", "no-change", "worsened")}}
