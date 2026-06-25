from dataclasses import asdict
from pathlib import Path
from pprint import pprint
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_ingestion_agent import DataIngestionAgent


raw_events = [
    {
        "timestamp": "2026-04-22T10:30:00+05:30",
        "device_id": "sensor_12",
        "event_type": "temperature_reading",
        "temperature": 92.4,
        "unit": "celsius",
    },
    {
        "device_id": "sensor_13",
        "event_type": "temperature_reading",
        "temperature": 38.1,
        "unit": "celsius",
    },
]

agent = DataIngestionAgent(
    source_name="plant_sensor_gateway",
    required_payload_fields=["device_id", "temperature"],
)

batch = agent.ingest(raw_events, input_format="dict")
pprint(asdict(batch))
