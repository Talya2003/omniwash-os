# OmniWash OS — Project Board

> GitHub Issues cannot be created or closed automatically because `gh` is currently not authenticated. Run `gh auth login`, then use `gh issue create` for each stage.

## Kanban

| Backlog | In Progress | Review | Done |
|---|---|---|---|
| Step 6: orchestrator, CLI, integration tests | — | — | — |
| Step 5: ironing and folding kinematics | — | — | — |
| Step 4: adaptive washing and PID drying | — | — | — |
| Step 3: sorting and stain pre-treatment | — | — | — |
| — | — | — | Step 2: HAL and virtual devices (`7bb468b`) |
| — | — | — | Step 1: repository foundation (`3e6d4b8`) |

## Work Items

| ID | Step | Title | Status | Linked commit / merge |
|---|---:|---|---|---|
| OW-1 | 1 | Repository, structure, build configuration, architecture | Done | `3e6d4b8` |
| OW-2 | 2 | HAL contracts and virtual devices | Done | `7bb468b` |
| OW-3 | 3 | Garment sorter and stain pre-treatment | In Progress | `feat/sorting-and-prewash` |
| OW-4 | 4 | Adaptive washing/rinse and precision dryer | Backlog | — |
| OW-5 | 5 | Steam ironing and robotic folding | Backlog | — |
| OW-6 | 6 | Orchestrator, CLI dashboard, tests, docs | Backlog | — |

## Issue Workflow

For every future GitHub Issue:

1. Create the issue at branch start.
2. Reference the issue in commits with `Refs #<number>` where useful.
3. Close it with `Closes #<number>` in the merge commit or PR description.
4. Push `main` after the merge.

## Enable GitHub Automation

```powershell
gh auth login
```

After authentication, verify access with:

```powershell
gh auth status
```
