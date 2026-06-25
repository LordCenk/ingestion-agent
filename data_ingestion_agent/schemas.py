from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


RawRecord = dict[str, Any]


@dataclass(slots=True)
class IngestionError:
    source: str
    message: str
    raw_record: Any | None = None


@dataclass(slots=True)
class IngestedEvent:
    event_id: str
    source: str
    event_type: str
    timestamp: str
    entity_id: str | None
    payload: RawRecord
    metadata: RawRecord = field(default_factory=dict)


@dataclass(slots=True)
class IngestionBatch:
    batch_id: str
    created_at: str
    events: list[IngestedEvent]
    errors: list[IngestionError]
    source_count: int

    @property
    def accepted_count(self) -> int:
        return len(self.events)

    @property
    def rejected_count(self) -> int:
        return len(self.errors)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"
