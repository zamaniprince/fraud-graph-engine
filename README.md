# Zorryn Fraud & Risk Intelligence Engine

An explainable graph-based risk analysis service designed as a cross-cutting intelligence capability inside Zorryn and as an integration service for external systems.

## Implemented capabilities
- Typed entity graph and directed, typed relationships.
- Shared-device indexing and connected-component discovery.
- Deterministic feature extraction and explainable heuristic account-risk scoring.
- 24-hour transaction-relationship velocity and aggregate transaction-value signals.
- SQLite persistence, batch JSON ingestion, CSV ingestion, JSON reports and REST API.
- Docker packaging and automated Python tests.

**This is a working rules-based engine, not a trained ML model or a production-certified fraud decision system.** Scores are prioritisation signals, not probabilities or proof of fraud. Shared devices can be legitimate (family phones, agents, depot devices). Never automatically deny payments or services based only on these scores.

## Run locally
Requires Python 3.10+.
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
uvicorn risk_engine.api:app --reload
```
API docs: http://127.0.0.1:8000/docs; health: GET /health.

## REST endpoints
- POST /v1/ingest — batch JSON records; entities are processed before relationships.
- POST /v1/entities — create/update an entity.
- POST /v1/relationships — create a relationship.
- GET /v1/accounts/{id}/risk — explain one account's risk.
- GET /v1/accounts/risk — analyse all accounts.
- GET /v1/clusters/shared-devices — connected shared-device groups.
- GET /v1/summary — graph and risk summary.
- POST /v1/analyze — complete analysis snapshot.

Example batch:
```json
{"records":[{"record_type":"entity","entity_id":"farmer-001","entity_type":"account"},{"record_type":"entity","entity_id":"device-001","entity_type":"device"},{"record_type":"relationship","source_id":"farmer-001","target_id":"device-001","relationship":"USES_DEVICE"}]}
```

## CSV CLI
See examples/sample_graph.csv.
```bash
python -m risk_engine.cli examples/sample_graph.csv --db demo.db --output report.json
```
Entity rows use record_type=entity; relationship rows use record_type=relationship, source_id, target_id, and relationship. Optional fields include amount and occurred_at.

## Initial risk signals
The transparent starter model combines shared-device cluster membership (20 points at the watch threshold; 35 at the high threshold), high transaction relationship velocity in a rolling 24-hour window, and high aggregate linked transaction value. Scores are capped at 100 and labelled low, moderate, high, or critical. These thresholds are configurable and are not empirically calibrated probabilities.

## Zorryn integration
Zorryn remains the system of record for procurement and payment workflows. This service consumes permitted entity/relationship data and returns risk signals plus evidence. Zorryn's policy layer,not this engine, decides whether a workflow proceeds, requires review, or is escalated. The engine does not hold funds.

## Before production
1. Define canonical Zorryn entity/event schemas and tenant isolation.
2. Add authentication, authorization, rate limits, request validation, and append-only audit logging.
3. Add idempotency keys, event deduplication, robust event-time handling, and incremental graph updates.
4. Add calibrated thresholds and evaluation against labelled data (precision, recall, false-positive rate, drift).
5. Establish privacy, consent, retention, encryption, and deletion controls.
6. Load-test graph size, query latency, and concurrent writes.
7. Consider supervised ML or GraphSAGE only after sufficient representative labelled data exists.

The original C++/GraphSAGE files remain an experimental prototype; the current runnable service is the Python implementation in risk_engine/. The GNN is not active in the scoring path.

## License
No license has been added. All rights remain with the repository owner unless a license is selected.