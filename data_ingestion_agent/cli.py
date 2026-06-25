from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .agent import DataIngestionAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Data Ingestion Agent.")
    parser.add_argument("input", help="Raw input value or path to a JSON/CSV/text file.")
    parser.add_argument("--format", default="json", choices=["dict", "json", "csv", "text"])
    parser.add_argument("--source", default="external_source")
    parser.add_argument("--event-type", default="raw_event")
    parser.add_argument("--required", nargs="*", default=[])
    args = parser.parse_args()

    raw_input = Path(args.input) if Path(args.input).exists() else args.input
    agent = DataIngestionAgent(
        source_name=args.source,
        default_event_type=args.event_type,
        required_payload_fields=args.required,
    )
    batch = agent.ingest(raw_input, input_format=args.format)

    print(json.dumps(asdict(batch), indent=2))


if __name__ == "__main__":
    main()
