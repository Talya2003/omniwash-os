# OmniWash OS

OmniWash OS is a modular, hardware-abstracted automation platform for an all-in-one autonomous laundry machine. It combines strict typed Python, async state machines, and HAL simulators to coordinate sorting, treatment, washing, drying, ironing, and folding.

## System Vision

- Separate machine logic from physical devices through a typed Hardware Abstraction Layer.
- Use deterministic virtual devices for repeatable development and integration testing.
- Progress through observable, resumable machine states rather than monolithic control scripts.
- Expose machine telemetry and control APIs suitable for CLI dashboards and future web/mobile clients.
- Keep safety interlocks and sensor evidence outside the UI layer.

## Machine Pipeline

1. **Optical & RFID Sorting** — identify color, fabric type, weight, and delicate items.
2. **Pre-Wash & Stain Treatment** — calculate dosing and target stain jet positions.
3. **Adaptive Washing & Rinsing** — control drum, temperature, water, and turbidity feedback.
4. **Heat-Pump Precision Drying** — regulate humidity and fabric temperature with PID control.
5. **Steam Ironing & Folding** — move the robotic arm and tension rollers into completion poses.

## Project Structure

```text
src/omniwash/       # Production package
  hal/              # Hardware abstractions and virtual devices (later step)
  stages/           # Sorting and process engines (later steps)
  core/             # State machine and telemetry (later step)
tests/              # Unit and integration tests
docs/               # Architecture and wiki documentation
```

## Development Roadmap

- [ ] Step 1: repository, project skeleton, architecture, and build configuration
- [ ] Step 2: HAL sensors, actuators, and virtual simulation devices
- [ ] Step 3: garment sorting and smart stain pre-treatment
- [ ] Step 4: adaptive wash/rinse and PID precision dryer
- [ ] Step 5: steam ironing and folding kinematics
- [ ] Step 6: master state machine, live CLI dashboard, tests, and final docs

## Getting Started

Python 3.12+ is required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
```

## Documentation

- [Architecture Overview](docs/01-architecture-overview.md)
