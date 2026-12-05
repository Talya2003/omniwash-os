# OmniWash OS — Steam Ironing & Folding

## Fabric Finishing Profiles

The finishing planner derives steam temperature, roller tension, and roller pressure from the garment fabric classification.

| Fabric | Steam temperature | Roller tension | Roller pressure |
|---|---:|---:|---:|
| Cotton | 180 °C | 70 N | 65% |
| Linen | 210 °C | 80 N | 75% |
| Synthetic | 130 °C | 45 N | 35% |
| Silk | 110 °C | 25 N | 20% |
| Wool | 140 °C | 35 N | 30% |
| Mixed / unknown | 150 / 140 °C | 55 / 40 N | 50 / 35% |

## Folding Kinematics

The virtual folder arm receives `ArmPose` values containing Cartesian X/Y/Z coordinates, wrist angle, and gripper state. All poses are validated against the 1000 mm work envelope and wrist limits enforced by the virtual arm.

```mermaid
flowchart LR
    FABRIC[Fabric Type] --> PROFILE[Steam / Roller Profile]
    GARMENT[Garment Geometry] --> FOLD[Fold Sequence]
    PROFILE --> IRON[Steam Ironing]
    IRON --> FOLD
    FOLD --> POSES[Bounded Arm Poses]
    POSES --> ARM[Virtual Folder Arm]
    ARM --> SAFE[Safe Home / Stop]
```

## Safety

- Steam pressure and temperature profiles are selected only from validated fabric values.
- Cartesian and wrist poses are bounds-checked before actuator movement.
- Delicate folds use lower steam temperature and roller pressure.
- The demo always calls steam and folder-arm stop operations after completion.
