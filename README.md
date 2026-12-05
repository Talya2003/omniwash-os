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
  stages/           # Sorting and pre-wash process engines
  core/             # State machine and telemetry (next steps)
tests/              # Unit and integration tests
docs/               # Architecture and wiki documentation
```

## Development Roadmap

- [x] Step 1: repository, project skeleton, architecture, and build configuration
- [x] Step 2: HAL sensors, actuators, and virtual simulation devices
- [x] Step 3: garment sorting and smart stain pre-treatment
- [ ] Step 4: adaptive wash/rinse and PID precision dryer
- [ ] Step 5: steam ironing and folding kinematics
- [ ] Step 6: master state machine, live CLI dashboard, tests, and final docs

## Live Demo

Run the complete Stage 2 and Stage 3 demonstration:

```powershell
python -m omniwash.demo
```

The demo prints virtual weight, turbidity, humidity, optical, drum, and steam-valve readings. It then displays RFID/optical sorting, the selected lane, stain dosing, temperature, and three robotic jet targets, before returning actuators to a safe stopped state.

## HAL Simulation

The HAL includes typed virtual sensors for weight, turbidity, humidity, and optical inspection, plus virtual drum, steam valve, and folding-arm actuators. Device methods are asynchronous and constrained to safe ranges.

```python
from omniwash.hal import VirtualDrumMotor, VirtualWeightSensor

weight = VirtualWeightSensor(kilograms=4.25)
drum = VirtualDrumMotor()

reading = await weight.read()
await drum.set_target(1200.0)
status = await drum.read_status()
```

## Getting Started

Python 3.12+ is required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
python -m omniwash.demo
```

## Documentation

- [Project Board](docs/PROJECT_BOARD.md)
- [Architecture Overview](docs/01-architecture-overview.md)
- [HAL & Hardware Specification](docs/02-hal-hardware-spec.md)
- [Sorting & Pre-Wash](docs/03-sorting-and-prewash.md)
