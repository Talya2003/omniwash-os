# OmniWash OS — Vision Guards & Predictive Maintenance

## Pre-Wash Foreign Object Scanner

The vision guard detects keys, coins, tissue, and related prohibited pocket objects. Objects above the confidence threshold trigger an extraction hold and prevent normal actuator progression.

```mermaid
flowchart LR
    CAM[Pocket / Drum Camera] --> DET[Vision Detection]
    DET --> CONF{Confidence >= 60%?}
    CONF -->|No| CONTINUE[Continue Cycle]
    CONF -->|Yes| HAZ{Prohibited Object?}
    HAZ -->|No| CONTINUE
    HAZ -->|Yes| HOLD[Extraction Hold]
    HOLD --> ESTOP[Emergency Safe State]
```

## Post-Fold Reconciliation

Incoming item IDs are compared with folded item IDs. Missing garments or unmatched socks produce a reconciliation alert. Single-sock alerts identify which sock is unaccounted for.

## Predictive Maintenance

The maintenance tracker monitors:

- detergent reserve;
- softener reserve;
- lint-filter remaining capacity;
- drum-bearing wear percentage.

Low consumables, dirty filters, and bearing wear thresholds generate warning or critical alerts for fleet operations.
