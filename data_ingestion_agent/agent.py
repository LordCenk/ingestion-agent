from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .schemas import IngestedEvent, IngestionBatch, IngestionError, RawRecord, new_id, utc_now_iso
from .sources import CsvReader, DictReader, JsonReader, SourceReader, TextLogReader


class DataIngestionAgent:
    """Turns raw external input into validated event records for downstream agents."""

    def __init__(
        self,
        source_name: str,
        default_event_type: str = "raw_event",
        required_payload_fields: list[str] | None = None,
    ) -> None:
        self.source_name = source_name
        self.default_event_type = default_event_type
        self.required_payload_fields = required_payload_fields or []
        self._readers: dict[str, SourceReader] = {
            "dict": DictReader(),
            "json": JsonReader(),
            "csv": CsvReader(),
            "text": TextLogReader(),
        }

    def ingest(self, raw_input: Any, input_format: str = "dict") -> IngestionBatch:
        reader = self._get_reader(input_format)
        errors: list[IngestionError] = []

        try:
            raw_records = reader.read(raw_input)
        except Exception as exc:
            return IngestionBatch(
                batch_id=new_id("batch"),
                created_at=utc_now_iso(),
                events=[],
                errors=[
                    IngestionError(
                        source=self.source_name,
                        message=f"Could not read {input_format} input: {exc}",
                        raw_record=raw_input,
                    )
                ],
                source_count=0,
            )

        events: list[IngestedEvent] = []
        for raw_record in raw_records:
            try:
                events.append(self._normalize_record(raw_record))
            except ValueError as exc:
                errors.append(
                    IngestionError(
                        source=self.source_name,
                        message=str(exc),
                        raw_record=raw_record,
                    )
                )

        return IngestionBatch(
            batch_id=new_id("batch"),
            created_at=utc_now_iso(),
            events=events,
            errors=errors,
            source_count=len(raw_records),
        )

    def register_reader(self, name: str, reader: SourceReader) -> None:
        self._readers[name.lower()] = reader

    def _get_reader(self, input_format: str) -> SourceReader:
        reader = self._readers.get(input_format.lower())
        if reader is None:
            available = ", ".join(sorted(self._readers))
            raise ValueError(f"Unsupported input format '{input_format}'. Available: {available}.")
        return reader

    def _normalize_record(self, raw_record: RawRecord) -> IngestedEvent:
        missing_fields = [field for field in self.required_payload_fields if not raw_record.get(field)]
        if missing_fields:
            raise ValueError(f"Missing required payload fields: {', '.join(missing_fields)}.")

        timestamp = self._extract_timestamp(raw_record)
        event_type = str(raw_record.get("event_type") or raw_record.get("type") or self.default_event_type)
        entity_id = raw_record.get("entity_id") or raw_record.get("device_id") or raw_record.get("user_id")

        payload = dict(raw_record)
        metadata = {
            "ingested_at": utc_now_iso(),
            "original_keys": sorted(payload.keys()),
        }

        return IngestedEvent(
            event_id=str(raw_record.get("event_id") or raw_record.get("id") or new_id("evt")),
            source=str(raw_record.get("source") or self.source_name),
            event_type=event_type,
            timestamp=timestamp,
            entity_id=str(entity_id) if entity_id is not None else None,
            payload=payload,
            metadata=metadata,
        )

    @staticmethod
    def _extract_timestamp(raw_record: RawRecord) -> str:
        raw_timestamp = raw_record.get("timestamp") or raw_record.get("time") or raw_record.get("created_at")
        if raw_timestamp is None or raw_timestamp == "":
            return utc_now_iso()

        if isinstance(raw_timestamp, datetime):
            timestamp = raw_timestamp
        else:
            timestamp = datetime.fromisoformat(str(raw_timestamp).replace("Z", "+00:00"))

        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        return timestamp.astimezone(timezone.utc).isoformat()
