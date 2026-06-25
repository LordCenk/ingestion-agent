from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

from .schemas import RawRecord


class SourceReader:
    def read(self, raw_input: Any) -> list[RawRecord]:
        raise NotImplementedError


class DictReader(SourceReader):
    def read(self, raw_input: Any) -> list[RawRecord]:
        if isinstance(raw_input, dict):
            return [raw_input]

        if isinstance(raw_input, list) and all(isinstance(item, dict) for item in raw_input):
            return raw_input

        raise ValueError("Expected a dictionary or a list of dictionaries.")


class JsonReader(SourceReader):
    def read(self, raw_input: Any) -> list[RawRecord]:
        text = _read_text(raw_input)
        parsed = json.loads(text)

        if isinstance(parsed, dict):
            return [parsed]

        if isinstance(parsed, list) and all(isinstance(item, dict) for item in parsed):
            return parsed

        raise ValueError("JSON input must be an object or an array of objects.")


class CsvReader(SourceReader):
    def read(self, raw_input: Any) -> list[RawRecord]:
        text = _read_text(raw_input)
        rows = csv.DictReader(text.splitlines())
        return [dict(row) for row in rows]


class TextLogReader(SourceReader):
    def read(self, raw_input: Any) -> list[RawRecord]:
        text = _read_text(raw_input)
        records: list[RawRecord] = []

        for line_number, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            records.append(
                {
                    "message": stripped,
                    "line_number": line_number,
                }
            )

        return records


def _read_text(raw_input: Any) -> str:
    if isinstance(raw_input, Path):
        return raw_input.read_text(encoding="utf-8")

    if isinstance(raw_input, str):
        possible_path = Path(raw_input)
        if possible_path.exists() and possible_path.is_file():
            return possible_path.read_text(encoding="utf-8")
        return raw_input

    if isinstance(raw_input, bytes):
        return raw_input.decode("utf-8")

    if isinstance(raw_input, Iterable):
        return "\n".join(str(item) for item in raw_input)

    raise ValueError("Expected text, bytes, iterable text, or a file path.")
