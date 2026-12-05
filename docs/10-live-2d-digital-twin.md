# OmniWash OS — Live 2D Digital Twin

## Overview

The browser dashboard receives 500 ms WebSocket telemetry snapshots and maps machine state, sensors, arm coordinates, and maintenance values onto an animated 2D digital twin.

```mermaid
flowchart LR
    API[FastAPI REST] --> ORCH[Master Orchestrator]
    ORCH --> WS[WebSocket Telemetry]
    WS --> TWIN[2D Digital Twin]
    TWIN --> DRUM[Rotating Drum]
    TWIN --> JETS[Pre-Wash Jets]
    TWIN --> STEAM[Steam Animation]
    TWIN --> ARM[Origami Folder Arm]
    TWIN --> ALERTS[Vision & Maintenance]
```

## Animated elements

- Drum RPM from the current machine state.
- Water level and turbidity feedback during washing/rinsing.
- Pre-wash jet activation during pre-treatment.
- Steam vapor during ironing/folding.
- X/Y/Z and wrist motion for the virtual folding arm.
- Foreign-object and single-sock alerts from vision scenarios.
- Detergent, softener, lint-filter, and bearing-wear meters.

## Launch

```powershell
python -m omniwash.web
```

Open `http://127.0.0.1:8000` and use the Lost Sock / Keys control for the vision extraction hold scenario.
