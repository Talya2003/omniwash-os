"""REST and WebSocket tests for the OmniWash web control platform."""

from fastapi.testclient import TestClient

from omniwash.web.server import app

client = TestClient(app)


def test_dashboard_and_status_endpoints() -> None:
    dashboard = client.get("/")
    status = client.get("/api/status")

    assert dashboard.status_code == 200
    assert "OMNIWASH" in dashboard.text
    assert status.status_code == 200
    assert "state" in status.json()
    assert "sensors" in status.json()


def test_scenario_and_emergency_endpoints() -> None:
    silk = client.post("/api/scenarios/silk-oil")
    unknown = client.post("/api/scenarios/unknown")
    emergency = client.post("/api/emergency-stop")

    assert silk.status_code == 200
    assert silk.json()["accepted"] is True
    assert unknown.status_code == 200
    assert "error" in unknown.json()
    assert emergency.status_code == 200
    assert emergency.json()["state"] == "EMERGENCY_STOP"


def test_history_endpoint_returns_cycle_list() -> None:
    response = client.get("/api/history")

    assert response.status_code == 200
    assert isinstance(response.json()["cycles"], list)


def test_websocket_streams_telemetry() -> None:
    with client.websocket_connect("/ws/telemetry") as websocket:
        payload = websocket.receive_json()

    assert "state" in payload
    assert "sensors" in payload
    assert "arm" in payload


def test_lost_sock_scenario_and_digital_twin_payload() -> None:
    scenario = client.post("/api/scenarios/lost-sock-keys")
    status = client.get("/api/status")

    assert scenario.status_code == 200
    assert scenario.json()["lane"] == "vision-extraction-hold"
    assert scenario.json()["emergency_stopped"] is True

    payload = status.json()
    assert "digital_twin" in payload
    assert payload["vision"]["alert"] is True
    assert payload["vision"]["foreign_object"] == "keys + coin"
    assert payload["maintenance"]["lint_filter_percent"] == 18.0
