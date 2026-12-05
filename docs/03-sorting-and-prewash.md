# OmniWash OS — Sorting & Pre-Wash

## Garment Sorting

The rule-based sorter combines optical evidence, RFID identity, fabric class, color family, weight, and delicate probability.

```mermaid
flowchart LR
    RFID[RFID Tag] --> FUSE[Evidence Fusion]
    CAMERA[Optical Camera] --> FUSE
    WEIGHT[Weight Sensor] --> FUSE
    FUSE --> CONF{Confidence >= 55%?}
    CONF -->|No| REVIEW[Review Lane]
    CONF -->|Yes| FABRIC{Wool / Silk / Delicate}
    FABRIC -->|Yes| SPECIAL[Delicates / Wool Lane]
    FABRIC -->|No| COLOR{Color Family}
    COLOR --> WHITE[White-Light Lane]
    COLOR --> DARK[Dark Lane]
    COLOR --> RED[Color Lane]
```

## Pre-Treatment Planner

The planner calculates detergent, stain agent, water, target temperature, and three bounded spray targets around the detected stain location. Delicate garments receive lower spray pressure and 25% reduced dosing.

| Stain | Temperature | Pressure strategy |
|---|---:|---|
| Oil | 35 °C | targeted three-point spray |
| Blood | 20 °C | targeted three-point spray |
| Wine | 30 °C | targeted three-point spray |
| Grass | 30 °C | targeted three-point spray |
| General | 30 °C | targeted three-point spray |

All stain coordinates must be within the 0–1000 mm robotic work area. Invalid garment weights, probabilities, and coordinates raise `ValueError` before an actuator is commanded.

## Safety Boundary

Sorting decisions never actuate hardware directly. Pre-wash plans remain pure data until the future stage orchestrator validates interlocks and maps jet targets to actuators.
