# OmniWash OS — Project Board

## GitHub Milestones

| GitHub Issue | Step | Status |
|---|---|---|
| [#1](https://github.com/Talya2003/omniwash-os/issues/1) | Repository Initialization, Architecture & CI Setup | Closed |
| [#2](https://github.com/Talya2003/omniwash-os/issues/2) | HAL & Virtual Device Simulators | Closed |
| [#3](https://github.com/Talya2003/omniwash-os/issues/3) | Optical/RFID Sorting & Pre-Treatment | Closed |
| [#4](https://github.com/Talya2003/omniwash-os/issues/4) | Adaptive Wash/Rinse & PID Heat-Pump Dryer | Closed |
| [#5](https://github.com/Talya2003/omniwash-os/issues/5) | Steam Ironing & Origami Folding Kinematics | Open until merged |
| #6 | Master Orchestrator, CLI & Final Tests | Backlog |

## Kanban

| Backlog | In Progress | Review | Done |
|---|---|---|---|
| Step 6: orchestrator, CLI, integration tests | — | — | [#5 Step 5: ironing and folding](https://github.com/Talya2003/omniwash-os/issues/5) |
| — | — | — | [#4 Step 4: wash/rinse and PID drying](https://github.com/Talya2003/omniwash-os/issues/4) |
| — | — | — | [#3 Step 3: sorting and pre-treatment](https://github.com/Talya2003/omniwash-os/issues/3) |
| — | — | — | [#2 Step 2: HAL and virtual devices](https://github.com/Talya2003/omniwash-os/issues/2) |
| — | — | — | [#1 Step 1: repository foundation](https://github.com/Talya2003/omniwash-os/issues/1) |

## Work Items

| ID | GitHub Issue | Title | Status |
|---|---|---|---|
| OW-1 | #1 | Repository, structure, build, architecture | Done |
| OW-2 | #2 | HAL contracts and virtual devices | Done |
| OW-3 | #3 | Garment sorter and stain pre-treatment | Done |
| OW-4 | #4 | Adaptive washing/rinse and precision dryer | Done |
| OW-5 | #5 | Steam ironing and robotic folding | In Review |
| OW-6 | #6 | Orchestrator, CLI dashboard, tests, docs | Backlog |

## Issue Workflow

1. Open the issue at feature-branch start.
2. Reference it in commits with `Refs #<number>` where useful.
3. Merge `main` with `Closes #<number>` for automatic closure.
4. Push `main` after the no-fast-forward merge.
