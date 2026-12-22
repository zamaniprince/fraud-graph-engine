"""SQLite snapshot persistence for engine inputs."""
import json
import sqlite3
from contextlib import contextmanager

from .engine import FraudRiskEngine


class SQLiteStore:
    def __init__(self, path: str = "risk_engine.db"):
        self.path = str(path)
        self._init()

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path)
        try:
            db.execute("PRAGMA foreign_keys=ON")
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def _init(self):
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS entities (
                    entity_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, attributes TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_id TEXT NOT NULL REFERENCES entities(entity_id),
                    target_id TEXT NOT NULL REFERENCES entities(entity_id),
                    kind TEXT NOT NULL, amount REAL, occurred_at TEXT, attributes TEXT NOT NULL
                );
            """)

    def save(self, engine: FraudRiskEngine) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM relationships")
            db.execute("DELETE FROM entities")
            db.executemany(
                "INSERT INTO entities VALUES (?, ?, ?)",
                [
                    (e.entity_id, e.entity_type, json.dumps(e.attributes))
                    for e in engine.entities.values()
                ],
            )
            db.executemany(
                """INSERT INTO relationships
                (source_id, target_id, kind, amount, occurred_at, attributes)
                VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    (
                        r.source_id,
                        r.target_id,
                        r.kind,
                        r.amount,
                        r.occurred_at.isoformat() if r.occurred_at else None,
                        json.dumps(r.attributes),
                    )
                    for r in engine.relationships
                ],
            )

    def load(self) -> FraudRiskEngine:
        engine = FraudRiskEngine()
        with self._connect() as db:
            for eid, etype, attrs in db.execute(
                "SELECT entity_id, entity_type, attributes FROM entities"
            ):
                engine.add_entity(eid, etype, **json.loads(attrs))
            for src, dst, kind, amount, occurred, attrs in db.execute(
                """SELECT source_id, target_id, kind, amount, occurred_at, attributes
                FROM relationships ORDER BY id"""
            ):
                engine.add_relationship(src, dst, kind, amount, occurred, **json.loads(attrs))
        return engine
