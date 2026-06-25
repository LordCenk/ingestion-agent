# Cognitive Agent Framework

This project starts with a Data Ingestion Agent. Its job is to convert raw external inputs into one consistent event format that the next agent, the Event Understanding Agent, can consume.

## Data Ingestion Agent

Accepted raw inputs:

- `dict`: Python dictionary or list of dictionaries
- `json`: JSON string or `.json` file
- `csv`: CSV string or `.csv` file
- `text`: raw logs or plain text, one event per line

Normalized event format:

```json
{
  "event_id": "evt_...",
  "source": "plant_sensor_gateway",
  "event_type": "temperature_reading",
  "timestamp": "2026-04-22T05:00:00+00:00",
  "entity_id": "sensor_12",
  "payload": {},
  "metadata": {
    "ingested_at": "2026-04-22T05:00:01+00:00",
    "original_keys": []
  }
}
```

Run the example:

```powershell
python .\examples\run_data_ingestion.py
```

Run from CLI:

```powershell
python -m data_ingestion_agent.cli .\input.json --format json --source plant_sensor_gateway --required device_id temperature
```
