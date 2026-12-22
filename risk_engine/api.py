"""HTTP interface. Install requirements and run: uvicorn risk_engine.api:app."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any
import os
from .engine import FraudRiskEngine
from .storage import SQLiteStore

app = FastAPI(title="Zorryn Fraud & Risk Intelligence Engine", version="1.0.0",
              description="Explainable graph-based risk signals. Not an automated fraud verdict.")
store = SQLiteStore(os.getenv("RISK_ENGINE_DB", "risk_engine.db"))
engine = store.load()


class EntityInput(BaseModel):
    entity_id: str
    entity_type: str
    attributes: dict[str, Any] = Field(default_factory=dict)


class RelationshipInput(BaseModel):
    source_id: str
    target_id: str
    kind: str
    amount: float | None = None
    occurred_at: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


@app.get("/health")
def health():
    return {"status": "ok", "service": "zorryn-risk-engine", "version": "1.0.0"}


@app.get("/v1/summary")
def summary():
    return engine.summary()


@app.post("/v1/ingest", status_code=202)
def ingest(payload: dict[str, Any]):
    """Bulk-ingest a batch with entities first, then relationships."""
    records = payload.get("records")
    if not isinstance(records, list):
        raise HTTPException(400, "records must be an array")
    try:
        engine.ingest_records(records)
        store.save(engine)
        return {"accepted": len(records), "summary": engine.summary()}
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(400, str(exc))


@app.post("/v1/entities", status_code=201)
def create_entity(item: EntityInput):
    try:
        engine.add_entity(item.entity_id, item.entity_type, **item.attributes)
        store.save(engine)
        return {"created": True, "entity_id": item.entity_id}
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@app.post("/v1/relationships", status_code=201)
def create_relationship(item: RelationshipInput):
    try:
        engine.add_relationship(item.source_id, item.target_id, item.kind,
                                item.amount, item.occurred_at, **item.attributes)
        store.save(engine)
        return {"created": True}
    except (ValueError, TypeError) as exc:
        raise HTTPException(400, str(exc))


@app.get("/v1/accounts/{account_id}/risk")
def account_risk(account_id: str):
    try:
        return engine.analyze_account(account_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc))


@app.get("/v1/accounts/risk")
def all_account_risk():
    return engine.analyze_all()


@app.get("/v1/clusters/shared-devices")
def shared_device_clusters():
    return engine.shared_device_groups()


@app.post("/v1/analyze")
def analyze():
    return {"summary": engine.summary(), "accounts": engine.analyze_all()}
