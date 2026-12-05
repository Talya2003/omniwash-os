# OmniWash OS — Hardware Watchdog & Persistence

## Hardware Profiles

`config/hardware.yaml` separates `simulation` and `hardware` profiles. It contains GPIO pins, I2C addresses, and safety limits. The typed loader validates the active profile and rejects invalid values.

## Safety Watchdog

`SafetyWatchdog` polls temperature, steam pressure, and door state. Any configured safety limit violation invokes the master emergency callback, which stops the drum motor, steam valve, and folder arm.

```mermaid
flowchart LR
    SENSOR[Hardware Sensors] --> WD[Safety Watchdog]
    WD --> CHECK{Limit Violations?}
    CHECK -->|No| CONTINUE[Continue Cycle]
    CHECK -->|Yes| ESTOP[EMERGENCY_STOP]
    ESTOP --> DRUM[Stop Drum]
    ESTOP --> STEAM[Close Steam]
    ESTOP --> ARM[Home Folder Arm]
```

## SQLite Recovery

`CycleStorage` writes terminal and intermediate cycle records to `data/omniwash.sqlite3`. The `--resume` flag reads the latest incomplete cycle and reports its recovery state.

```powershell
python -m omniwash.demo --scenario silk-oil --resume
python -m omniwash.demo --scenario emergency-stop
```

## CI

GitHub Actions runs pytest and Ruff for every push and pull request.
