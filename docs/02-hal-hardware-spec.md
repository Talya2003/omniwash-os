# OmniWash OS — HAL & Hardware Specification

## Purpose

The HAL isolates stage algorithms from physical and simulated hardware. Every stage reads typed sensor values and commands typed actuators only through this boundary.

```mermaid
flowchart LR
    STAGE[Process Stage] --> PROTO[HAL Protocol]
    PROTO --> VIRTUAL[Virtual Device]
    PROTO --> REAL[Physical Driver]
    VIRTUAL --> STATE[Deterministic State]
    REAL --> HW[Motor / Valve / Sensor]
```

## Sensor Contracts

| Device | Unit | Range | Virtual implementation |
|---|---|---:|---|
| Weight scale | kg | 0–50 | `VirtualWeightSensor` |
| Turbidity sensor | NTU | 0–5000 | `VirtualTurbiditySensor` |
| Humidity sensor | % RH | 0–100 | `VirtualHumiditySensor` |
| Optical camera | structured result | confidence 0–1 | `VirtualOpticalCamera` |

Each sensor returns a `SensorReading[T]` containing:

- `device_id`
- typed `value`
- monotonic `timestamp_ns`
- quality from `0.0` to `1.0`

## Actuator Contracts

| Device | Unit | Range | Virtual implementation |
|---|---|---:|---|
| Drum motor | RPM | 0–1800 | `VirtualDrumMotor` |
| Steam valve | % open | 0–100 | `VirtualSteamValve` |
| Folder arm | mm / degrees | X/Y/Z 0–1000, wrist −180–180 | `VirtualFolderArm` |

Actuators expose target/current state and health through `ActuatorStatus`. Every implementation provides `stop()` for cancellation and emergency fallback behavior.

## Safety Semantics

- Targets outside device limits raise `ValueError` before state is changed.
- Stop operations return actuators to safe targets or poses.
- Sensor readings include quality metadata for future interlock decisions.
- A real implementation must map hardware faults to `DeviceHealth.FAULT` or `DEGRADED`.

## Telemetry Snapshot

Later orchestrator stages will assemble these readings and statuses into immutable machine telemetry. The HAL itself only exposes current device values and does not decide process transitions.
