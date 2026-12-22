"""Deterministic, explainable graph risk analysis.

This is a rules-based intelligence engine, not a trained ML model. A risk score is
a prioritisation signal and must never be treated as proof of fraud.
"""
from __future__ import annotations
from collections import defaultdict, deque
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable
import math
import re
import unicodedata


@dataclass(frozen=True)
class EngineConfig:
    shared_device_watch_threshold: int = 3
    shared_device_high_threshold: int = 5
    high_velocity_threshold: int = 8
    high_value_threshold: float = 100_000.0
    max_score: int = 100


@dataclass
class Entity:
    entity_id: str
    entity_type: str
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class Relationship:
    source_id: str
    target_id: str
    kind: str
    amount: float | None = None
    occurred_at: datetime | None = None
    attributes: dict[str, Any] = field(default_factory=dict)


def normalize_identifier(value: str) -> str:
    """Conservative deterministic normalization; does not merge entities."""
    value = unicodedata.normalize("NFKC", str(value)).strip().casefold()
    return re.sub(r"[^a-z0-9]+", "", value)


def _iso(value: Any) -> datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


class FraudRiskEngine:
    def __init__(self, config: EngineConfig | None = None):
        self.config = config or EngineConfig()
        self.entities: dict[str, Entity] = {}
        self.relationships: list[Relationship] = []
        self._out: dict[str, list[Relationship]] = defaultdict(list)
        self._in: dict[str, list[Relationship]] = defaultdict(list)
        self._device_accounts: dict[str, set[str]] = defaultdict(set)
        self._account_devices: dict[str, set[str]] = defaultdict(set)

    def add_entity(self, entity_id: str, entity_type: str, **attributes: Any) -> None:
        if not entity_id or not entity_type:
            raise ValueError("entity_id and entity_type are required")
        entity_id = str(entity_id).strip()
        entity_type = str(entity_type).strip().lower()
        existing = self.entities.get(entity_id)
        if existing and existing.entity_type != entity_type:
            raise ValueError(f"Entity {entity_id!r} already exists as {existing.entity_type!r}")
        if existing:
            existing.attributes.update(attributes)
        else:
            self.entities[entity_id] = Entity(entity_id, entity_type, dict(attributes))

    def add_relationship(self, source_id: str, target_id: str, kind: str,
                         amount: float | None = None, occurred_at: Any = None,
                         **attributes: Any) -> None:
        if source_id not in self.entities or target_id not in self.entities:
            raise ValueError("Both relationship endpoints must exist before adding an edge")
        kind = str(kind).strip().upper()
        if not kind:
            raise ValueError("Relationship kind is required")
        if amount is not None and (not math.isfinite(float(amount)) or float(amount) < 0):
            raise ValueError("amount must be a finite non-negative number")
        edge = Relationship(str(source_id), str(target_id), kind,
                            None if amount is None else float(amount), _iso(occurred_at), dict(attributes))
        self.relationships.append(edge)
        self._out[edge.source_id].append(edge)
        self._in[edge.target_id].append(edge)
        if kind in {"SHARES_DEVICE", "USES_DEVICE"}:
            a, b = self.entities[edge.source_id], self.entities[edge.target_id]
            if a.entity_type == "account" and b.entity_type == "device":
                self._account_devices[a.entity_id].add(b.entity_id)
                self._device_accounts[b.entity_id].add(a.entity_id)
            elif b.entity_type == "account" and a.entity_type == "device":
                self._account_devices[b.entity_id].add(a.entity_id)
                self._device_accounts[a.entity_id].add(b.entity_id)

    def ingest_records(self, records: Iterable[dict[str, Any]]) -> None:
        """Atomically ingest a batch: invalid records leave the engine unchanged."""
        candidate = deepcopy(self)
        candidate._ingest_records(records)
        self.__dict__.update(candidate.__dict__)

    def _ingest_records(self, records: Iterable[dict[str, Any]]) -> None:
        rows = list(records)
        for row in rows:
            if row.get("record_type", "entity").lower() == "entity":
                attrs = dict(row.get("attributes") or {})
                for k, v in row.items():
                    if k not in {"record_type", "id", "entity_id", "entity_type", "type", "attributes"} and v not in (None, ""):
                        attrs[k] = v
                self.add_entity(row.get("entity_id", row.get("id")),
                                row.get("entity_type", row.get("type")), **attrs)
        for row in rows:
            if row.get("record_type", "").lower() == "relationship" or row.get("source_id"):
                self.add_relationship(
                    row.get("source_id"), row.get("target_id"),
                    row.get("relationship", row.get("kind")),
                    amount=(row.get("amount") or None), occurred_at=row.get("occurred_at", row.get("timestamp")),
                    **(row.get("attributes") or {}))

    def shared_device_groups(self) -> list[dict[str, Any]]:
        account_neighbors: dict[str, set[str]] = defaultdict(set)
        for device_id, accounts in self._device_accounts.items():
            for account in accounts:
                account_neighbors[account].update(accounts - {account})
        seen: set[str] = set()
        groups = []
        for account in sorted(account_neighbors):
            if account in seen:
                continue
            queue, component = deque([account]), set()
            while queue:
                current = queue.popleft()
                if current in seen:
                    continue
                seen.add(current)
                component.add(current)
                queue.extend(account_neighbors[current] - seen)
            if len(component) > 1:
                devices = sorted({d for a in component for d in self._account_devices[a]})
                groups.append({"accounts": sorted(component), "devices": devices,
                               "account_count": len(component)})
        return sorted(groups, key=lambda g: (-g["account_count"], g["accounts"]))

    def _features(self, account_id: str) -> dict[str, Any]:
        outgoing = self._out.get(account_id, [])
        incoming = self._in.get(account_id, [])
        devices = self._account_devices.get(account_id, set())
        counterparties = {e.target_id for e in outgoing if e.kind in {"TRANSACTED_WITH", "TRANSFERRED_TO"}}
        transactions = [e for e in outgoing + incoming if e.kind in {"TRANSACTED_WITH", "TRANSFERRED_TO", "RECEIVED_FROM"}]
        now = datetime.now(timezone.utc)
        recent = [e for e in transactions if e.occurred_at and 0 <= (now - e.occurred_at).total_seconds() <= 86400]
        values = [e.amount for e in transactions if e.amount is not None]
        return {
            "relationship_count": len(outgoing) + len(incoming),
            "device_count": len(devices),
            "counterparty_count": len(counterparties),
            "transaction_count_24h": len(recent),
            "transaction_value_total": round(sum(values), 2),
        }

    def analyze_account(self, account_id: str) -> dict[str, Any]:
        entity = self.entities.get(account_id)
        if not entity or entity.entity_type != "account":
            raise KeyError(f"Account {account_id!r} not found")
        features = self._features(account_id)
        score, signals = 0, []
        linked_devices = sorted(self._account_devices.get(account_id, set()))
        for device_id in linked_devices:
            count = len(self._device_accounts[device_id])
            if count >= self.config.shared_device_high_threshold:
                points, severity = 35, "high"
            elif count >= self.config.shared_device_watch_threshold:
                points, severity = 20, "medium"
            else:
                continue
            score += points
            signals.append({"code": "SHARED_DEVICE_CLUSTER", "severity": severity,
                            "points": points, "device_id": device_id,
                            "linked_account_count": count,
                            "description": f"Device is associated with {count} accounts."})
        velocity = features["transaction_count_24h"]
        if velocity >= self.config.high_velocity_threshold:
            points = min(25, 10 + (velocity - self.config.high_velocity_threshold) * 2)
            score += points
            signals.append({"code": "HIGH_TRANSACTION_VELOCITY", "severity": "medium",
                            "points": points, "observed": velocity,
                            "description": "Unusually high transaction relationship count in the last 24 hours."})
        value = features["transaction_value_total"]
        if value >= self.config.high_value_threshold:
            score += 15
            signals.append({"code": "HIGH_AGGREGATE_VALUE", "severity": "low", "points": 15,
                            "observed": value, "description": "Aggregate linked transaction value exceeds configured threshold."})
        score = min(self.config.max_score, score)
        level = "low" if score < 25 else "moderate" if score < 50 else "high" if score < 75 else "critical"
        return {"entity_id": account_id, "risk_score": score, "risk_level": level,
                "signals": signals, "features": features,
                "disclaimer": "Risk signals are investigative leads, not proof of fraud."}

    def analyze_all(self) -> list[dict[str, Any]]:
        return [self.analyze_account(eid) for eid, entity in sorted(self.entities.items())
                if entity.entity_type == "account"]

    def summary(self) -> dict[str, Any]:
        analyses = self.analyze_all()
        counts = {level: sum(a["risk_level"] == level for a in analyses)
                  for level in ("low", "moderate", "high", "critical")}
        return {"entity_count": len(self.entities), "relationship_count": len(self.relationships),
                "account_count": len(analyses), "risk_level_counts": counts,
                "shared_device_groups": self.shared_device_groups()}
