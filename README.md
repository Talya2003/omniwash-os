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
src/omniwash/
  hal/              # Typed sensor/actuator protocols and virtual devices
  stages/           # Sorting, pre-wash, and finishing process engines
  core/             # Master async orchestrator and state machine
tests/              # Unit and integration tests
docs/               # Architecture and wiki documentation
```

## Development Roadmap

- [x] Step 1: repository, project skeleton, architecture, and build configuration
- [x] Step 2: HAL sensors, actuators, and virtual simulation devices
- [x] Step 3: garment sorting and smart stain pre-treatment
- [x] Step 4: adaptive wash/rinse and PID precision dryer
- [x] Step 5: steam ironing and folding kinematics
- [x] Step 6: master orchestrator, live dashboard, integration tests, and v1.0.0 release

## Live Demo

```powershell
python -m omniwash.demo --scenario silk-oil
python -m omniwash.demo --scenario heavy-denim
python -m omniwash.demo --scenario emergency-stop
```

The dashboard executes the complete pipeline or an immediate emergency override. It displays HAL telemetry, machine state progression, sort lane, fabric/stain profile, and final orchestration state.

## Getting Started

Python 3.12+ is required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
ruff check src tests
python -m omniwash.demo --scenario silk-oil
```

## Documentation

- [Project Board](docs/PROJECT_BOARD.md)
- [Architecture Overview](docs/01-architecture-overview.md)
- [HAL & Hardware Specification](docs/02-hal-hardware-spec.md)
- [Sorting & Pre-Wash](docs/03-sorting-and-prewash.md)
- [Steam Ironing & Folding](docs/05-ironing-and-folding.md)
- [Master Orchestrator](docs/06-master-orchestrator.md)
