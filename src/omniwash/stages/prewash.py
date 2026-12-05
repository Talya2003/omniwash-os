"""Deterministic smart stain pre-treatment planning."""

from .models import GarmentInput, JetTarget, StainPlan, StainType


class PreWashPlanner:
    """Calculate bounded dosing and targeted spray coordinates."""

    def plan(self, garment: GarmentInput) -> StainPlan:
        if garment.weight_kg < 0.0:
            raise ValueError("Garment weight cannot be negative")

        multipliers = {
            StainType.NONE: (0.0, 0.0, 0.0, 20.0),
            StainType.OIL: (8.0, 25.0, 4.0, 35.0),
            StainType.BLOOD: (6.0, 12.0, 5.0, 20.0),
            StainType.WINE: (7.0, 18.0, 4.0, 30.0),
            StainType.GRASS: (7.0, 16.0, 4.0, 30.0),
            StainType.GENERAL: (5.0, 10.0, 3.0, 30.0),
        }
        detergent_per_kg, agent_per_kg, water_per_kg, temperature = multipliers[
            garment.stain
        ]

        delicate_factor = 0.75 if garment.delicate_probability >= 0.65 else 1.0
        weight_factor = max(1.0, garment.weight_kg)
        detergent_ml = round(detergent_per_kg * weight_factor * delicate_factor, 1)
        agent_ml = round(agent_per_kg * weight_factor * delicate_factor, 1)
        water_ml = round(water_per_kg * weight_factor, 1)

        if garment.stain is StainType.NONE:
            targets: tuple[JetTarget, ...] = ()
        else:
            x = garment.stain_x_mm if garment.stain_x_mm is not None else 500.0
            y = garment.stain_y_mm if garment.stain_y_mm is not None else 500.0
            if not (0.0 <= x <= 1000.0 and 0.0 <= y <= 1000.0):
                raise ValueError("Stain coordinates must be within 0–1000 mm")
            pressure = 1.2 if garment.delicate_probability >= 0.65 else 2.0
            targets = (
                JetTarget(x, y, pressure, 3.0),
                JetTarget(max(0.0, x - 40.0), y, pressure, 1.5),
                JetTarget(min(1000.0, x + 40.0), y, pressure, 1.5),
            )

        return StainPlan(
            garment.stain,
            detergent_ml,
            agent_ml,
            water_ml,
            temperature,
            targets,
        )
