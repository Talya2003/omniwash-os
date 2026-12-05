# OmniWash OS — Architecture Overview

## Vision

OmniWash OS separates machine orchestration, stage algorithms, and physical hardware through strict interfaces. This allows the complete laundry workflow to run against virtual devices before deployment on real PLCs, motors, valves, and robotic subsystems.

## Target Data Flow

```mermaid
flowchart LR
    UI[CLI / API Client] --> ORCH[Master Async State Machine]
    ORCH --> SORT[Sorting Engine]
    ORCH --> PRE[Pre-Wash Engine]
    ORCH --> WASH[Wash & Rinse Engine]
    ORCH --> DRY[Precision Dryer PID]
    ORCH --> ROBOT[Ironing & Folding Kinematics]

    SORT --> HAL[Hardware Abstraction Layer]
    PRE --> HAL
    WASH --> HAL
    DRY --> HAL
    ROBOT --> HAL

    HAL --> SENSOR[Virtual / Real Sensors]
    HAL --> ACT[Virtual / Real Actuators]
    HAL --> TEL[Telemetry Channel]
    TEL --> UI

    subgraph Safety[Safety Boundary]
        INT[Interlocks]
        LIM[Limits & Timeouts]
        EST[Emergency Stop]
    end

    ORCH --> INT
    INT --> ACT
```

## Architectural Boundaries

- **Core:** async orchestration, lifecycle states, events, safety interlocks, and telemetry contracts.
- **HAL:** typed sensor and actuator interfaces with virtual implementations for deterministic simulation.
- **Stages:** isolated algorithms for sorting, dosing, washing, drying, ironing, and folding.
- **Adapters:** CLI/API and future hardware transports; adapters must not contain process decisions.
- **Telemetry:** snapshots and event streams should remain serializable and versionable.

## State Flow

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> SORTING
    SORTING --> PRE_TREATMENT
    PRE_TREATMENT --> WASHING
    WASHING --> DRYING
    DRYING --> IRONING_FOLDING
    IRONING_FOLDING --> COMPLETED

    SORTING --> EMERGENCY_STOP: Fault or emergency
    PRE_TREATMENT --> EMERGENCY_STOP: Fault or emergency
    WASHING --> EMERGENCY_STOP: Fault or emergency
    DRYING --> EMERGENCY_STOP: Fault or emergency
    IRONING_FOLDING --> EMERGENCY_STOP: Fault or emergency
```

The master orchestrator owns every normal transition and overrides actuator activity during `EMERGENCY_STOP`. Faults are converted to the safe-stop path and all drum, steam, and arm devices return to safe states.

## Strict Typing Strategy

The implementation will use Python type hints throughout, `Protocol`-based HAL interfaces, immutable telemetry dataclasses, and strict mypy configuration. Public APIs should expose explicit value and state types rather than raw dictionaries.

## Safety Principles

Every physical operation is bounded by timeouts and limits. Actuation ends in a safe state on cancellation or fault. State transitions require sensor evidence and interlock validation, and emergency stop is treated as an immediately overriding state.
