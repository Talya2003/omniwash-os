# OmniWash OS — Web Dashboard & API

## Start the server

```powershell
python -m uvicorn omniwash.web.server:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000` in a browser.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/status` | Current machine, sensor, and arm telemetry |
| POST | `/api/scenarios/silk-oil` | Start the silk and oil-stain scenario |
| POST | `/api/scenarios/heavy-denim` | Start the heavy denim scenario |
| POST | `/api/scenarios/silk-oil?resume=true` | Start with SQLite resume metadata |
| POST | `/api/emergency-stop` | Immediately stop every actuator |
| GET | `/api/history` | Recent SQLite cycle history |

## WebSocket

Connect to `ws://127.0.0.1:8000/ws/telemetry` for live JSON snapshots every 500 ms.

## Dashboard

The browser UI shows live weight, temperature, humidity, and turbidity gauges; five pipeline stages; robotic arm pose; emergency stop; scenario controls; and SQLite cycle history.
