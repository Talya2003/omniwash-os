# OmniWash OS — Master Orchestrator

## State Machine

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

## Normal Flow

The `MasterOrchestrator` processes one garment through explicit states: sorting, pre-treatment, washing, drying, and ironing/folding. A completed run ends in `COMPLETED`; invalid planning or runtime exceptions enter the emergency-safe path.

## Emergency Stop

`emergency_stop()` immediately changes the state to `EMERGENCY_STOP`, then stops:

- the drum motor;
- the steam valve;
- the folding arm.

The dashboard's `emergency-stop` scenario exercises this override before normal stage execution.

## CLI Scenarios

```powershell
python -m omniwash.demo --scenario silk-oil
python -m omniwash.demo --scenario heavy-denim
python -m omniwash.demo --scenario emergency-stop
```

## Integration Contract

Stage engines remain pure planning or bounded control components. The orchestrator owns ordering, actuator lifecycle, exception handling, and terminal machine state.
