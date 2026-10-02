"""Simulation state dataclass with SI units.

All values are clearly labelled SIMULATION — they do not represent actual
experimental measurements from any real tokamak.
"""
from __future__ import annotations

import enum
import math
from dataclasses import dataclass, field, asdict
from typing import Any


class MachineStage(str, enum.Enum):
    """Qualitative machine state derived from continuous simulation values."""
    IDLE = "IDLE"
    VACUUM = "VACUUM"
    FUEL_INJECTION = "FUEL_INJECTION"
    PLASMA_FORMATION = "PLASMA_FORMATION"
    HEATING = "HEATING"
    CONFINED_PLASMA = "CONFINED_PLASMA"
    FUSION = "FUSION"
    UNSTABLE = "UNSTABLE"
    STOPPED = "STOPPED"


@dataclass
class SimulationState:
    """Complete snapshot of the simulated tokamak.

    Every field carries SI units unless otherwise noted.
    These are *simulated* values, NOT experimental measurements.
    """

    # --- Time ---
    time: float = 0.0                     # s — simulation clock

    # --- Machine stage (derived, not directly set by user) ---
    stage: MachineStage = field(default=MachineStage.IDLE)

    # --- User‑controllable inputs ---
    fuel_rate: float = 0.0                # particles/s (×1e20)
    heating_power: float = 0.0            # W  (MW internally, stored in W)
    toroidal_field_target: float = 0.0    # T  — setpoint
    plasma_current_target: float = 0.0    # A  (MA internally, stored in A)
    position_horizontal: float = 0.0      # m  — horizontal displacement
    position_vertical: float = 0.0        # m  — vertical displacement

    # --- Plasma state ---
    density: float = 0.0                  # m⁻³ (×1e20)
    temperature: float = 0.0             # keV
    plasma_current: float = 0.0           # A  (MA internally, stored in A)

    # --- Magnetic fields ---
    toroidal_field: float = 0.0           # T
    poloidal_field: float = 0.0           # T  (derived from Ip)

    # --- Geometry ---
    major_radius: float = 1.7            # m  (fixed machine parameter)
    minor_radius: float = 0.4            # m  (can shrink under poor confinement)

    # --- Power balance ---
    fusion_rate: float = 0.0             # reactions/s (×1e17)
    fusion_power: float = 0.0            # W
    radiated_power: float = 0.0          # W
    transport_losses: float = 0.0        # W
    energy_confinement_time: float = 0.0 # s

    # --- Stability / confinement ---
    confinement_quality: float = 0.0     # dimensionless 0–1
    stability: float = 1.0              # dimensionless 0–1 (1 = stable)
    beta: float = 0.0                    # plasma‑β, dimensionless
    safety_factor_q: float = float('inf')  # edge safety factor q95

    # --- Neutral fuel / Vacuum quality ---
    neutral_density: float = 0.0          # m⁻³ (×1e20) neutral D-T gas before breakdown
    vacuum_quality: float = 1.0           # dimensionless 0-1 (1 = ultra-high vacuum)

    # --- Preset metadata ---
    preset: str = "IDLE"                  # Name of active preset
    preset_customized: bool = False       # True if sliders adjusted away from preset
    preset_description: str = "Initial unenergized reactor condition."

    # --- Running flag ---
    running: bool = False
    paused: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Serialise to JSON‑safe dict, replacing inf/nan with None."""
        d = asdict(self)
        d['stage'] = self.stage.value
        for k, v in d.items():
            if isinstance(v, float) and not math.isfinite(v):
                d[k] = None
        return d

    def validate(self) -> None:
        """Assert no NaN or unexpected Infinity leaked into the state."""
        for k, v in asdict(self).items():
            if isinstance(v, float):
                if math.isnan(v):
                    raise ValueError(f"NaN in simulation state field '{k}'")
                # q can legitimately be inf at zero current
                if math.isinf(v) and k != 'safety_factor_q':
                    raise ValueError(f"Infinity in simulation state field '{k}'")


PRESET_DEFINITIONS: dict[str, dict[str, Any]] = {
    "IDLE": {
        "description": "Initial, unenergized reactor condition.",
        "controls": {
            "fuel_rate": 0.0,
            "heating_power": 0.0,
            "toroidal_field_target": 0.0,
            "plasma_current_target": 0.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 0.0,
            "running": False,
            "paused": False,
            "stage": MachineStage.IDLE,
            "density": 0.0,
            "temperature": 0.0,
            "plasma_current": 0.0,
            "toroidal_field": 0.0,
            "poloidal_field": 0.0,
            "neutral_density": 0.0,
            "vacuum_quality": 1.0,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 0.0,
            "transport_losses": 0.0,
            "energy_confinement_time": 0.0,
            "confinement_quality": 0.0,
            "stability": 1.0,
            "beta": 0.0,
            "safety_factor_q": float('inf'),
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "VACUUM": {
        "description": "Evacuated vessel with energized toroidal magnetic field coils prior to fuel injection.",
        "controls": {
            "fuel_rate": 0.0,
            "heating_power": 0.0,
            "toroidal_field_target": 3.0,
            "plasma_current_target": 0.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 0.1,
            "running": True,
            "paused": False,
            "stage": MachineStage.VACUUM,
            "density": 0.0,
            "temperature": 0.0,
            "plasma_current": 0.0,
            "toroidal_field": 3.0,
            "poloidal_field": 0.0,
            "neutral_density": 0.0,
            "vacuum_quality": 1.0,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 0.0,
            "transport_losses": 0.0,
            "energy_confinement_time": 0.0,
            "confinement_quality": 0.2,
            "stability": 1.0,
            "beta": 0.0,
            "safety_factor_q": float('inf'),
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "FUEL_INJECTION": {
        "description": "Deuterium-tritium fuel gas injection prior to plasma breakdown.",
        "controls": {
            "fuel_rate": 5.0,
            "heating_power": 0.0,
            "toroidal_field_target": 3.0,
            "plasma_current_target": 0.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 0.2,
            "running": True,
            "paused": False,
            "stage": MachineStage.FUEL_INJECTION,
            "density": 0.0,
            "temperature": 0.0,
            "plasma_current": 0.0,
            "toroidal_field": 3.0,
            "poloidal_field": 0.0,
            "neutral_density": 2.0,
            "vacuum_quality": 0.8,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 0.0,
            "transport_losses": 0.0,
            "energy_confinement_time": 0.0,
            "confinement_quality": 0.2,
            "stability": 1.0,
            "beta": 0.0,
            "safety_factor_q": float('inf'),
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "PLASMA_FORMATION": {
        "description": "Ohmic breakdown and plasma current ramp-up with initial ionization.",
        "controls": {
            "fuel_rate": 5.0,
            "heating_power": 0.0,
            "toroidal_field_target": 3.0,
            "plasma_current_target": 0.5e6,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 0.5,
            "running": True,
            "paused": False,
            "stage": MachineStage.PLASMA_FORMATION,
            "density": 1.0,
            "temperature": 0.05,
            "plasma_current": 0.5e6,
            "toroidal_field": 3.0,
            "poloidal_field": 0.05,
            "neutral_density": 0.5,
            "vacuum_quality": 0.85,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 100.0,
            "transport_losses": 50.0,
            "energy_confinement_time": 0.1,
            "confinement_quality": 0.3,
            "stability": 1.0,
            "beta": 0.001,
            "safety_factor_q": 14.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "HEATING": {
        "description": "Auxiliary heating active, driving plasma temperature rise (0.1–1.0 keV regime).",
        "controls": {
            "fuel_rate": 5.0,
            "heating_power": 10.0e6,
            "toroidal_field_target": 3.0,
            "plasma_current_target": 1.0e6,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 1.0,
            "running": True,
            "paused": False,
            "stage": MachineStage.HEATING,
            "density": 2.5,
            "temperature": 0.5,
            "plasma_current": 1.0e6,
            "toroidal_field": 3.0,
            "poloidal_field": 0.10,
            "neutral_density": 0.1,
            "vacuum_quality": 0.74,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 0.5e6,
            "transport_losses": 1.0e6,
            "energy_confinement_time": 0.12,
            "confinement_quality": 0.4,
            "stability": 1.0,
            "beta": 0.005,
            "safety_factor_q": 7.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "CONFINED_PLASMA": {
        "description": "Controlled, magnetically confined plasma at steady operating parameters.",
        "controls": {
            "fuel_rate": 5.0,
            "heating_power": 15.0e6,
            "toroidal_field_target": 3.0,
            "plasma_current_target": 1.0e6,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 2.0,
            "running": True,
            "paused": False,
            "stage": MachineStage.CONFINED_PLASMA,
            "density": 3.5,
            "temperature": 2.0,
            "plasma_current": 1.0e6,
            "toroidal_field": 3.0,
            "poloidal_field": 0.10,
            "neutral_density": 0.0,
            "vacuum_quality": 0.65,
            "fusion_rate": 0.0,
            "fusion_power": 0.0,
            "radiated_power": 1.5e6,
            "transport_losses": 3.0e6,
            "energy_confinement_time": 0.15,
            "confinement_quality": 0.5,
            "stability": 0.95,
            "beta": 0.015,
            "safety_factor_q": 7.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "FUSION": {
        "description": "Illustrative high-temperature D-T fusion regime (P_fusion > 1 kW, T_e >= 4.0 keV).",
        "controls": {
            "fuel_rate": 6.0,
            "heating_power": 30.0e6,
            "toroidal_field_target": 4.0,
            "plasma_current_target": 1.5e6,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "time": 3.0,
            "running": True,
            "paused": False,
            "stage": MachineStage.FUSION,
            "density": 5.0,
            "temperature": 5.0,
            "plasma_current": 1.5e6,
            "toroidal_field": 4.0,
            "poloidal_field": 0.15,
            "neutral_density": 0.0,
            "vacuum_quality": 0.50,
            "fusion_rate": 12.0,
            "fusion_power": 3.5e6,
            "radiated_power": 4.0e6,
            "transport_losses": 8.0e6,
            "energy_confinement_time": 0.18,
            "confinement_quality": 0.6,
            "stability": 0.90,
            "beta": 0.025,
            "safety_factor_q": 6.2,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
    "UNSTABLE": {
        "description": "Deteriorating plasma stability caused by position disturbance and low safety factor (stability < 30%).",
        "controls": {
            "fuel_rate": 6.0,
            "heating_power": 30.0e6,
            "toroidal_field_target": 1.5,
            "plasma_current_target": 1.5e6,
            "position_horizontal": 0.09,
            "position_vertical": 0.08,
        },
        "state_init": {
            "time": 3.5,
            "running": True,
            "paused": False,
            "stage": MachineStage.UNSTABLE,
            "density": 5.0,
            "temperature": 3.0,
            "plasma_current": 1.5e6,
            "toroidal_field": 1.5,
            "poloidal_field": 0.15,
            "neutral_density": 0.0,
            "vacuum_quality": 0.50,
            "fusion_rate": 1.0,
            "fusion_power": 0.5e6,
            "radiated_power": 3.0e6,
            "transport_losses": 12.0e6,
            "energy_confinement_time": 0.05,
            "confinement_quality": 0.1,
            "stability": 0.20,
            "beta": 0.045,
            "safety_factor_q": 1.6,
            "position_horizontal": 0.09,
            "position_vertical": 0.08,
        },
    },
    "STOPPED": {
        "description": "Operator shutdown or completed simulated disruption.",
        "controls": {
            "fuel_rate": 0.0,
            "heating_power": 0.0,
            "toroidal_field_target": 0.0,
            "plasma_current_target": 0.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
        "state_init": {
            "running": False,
            "paused": False,
            "stage": MachineStage.STOPPED,
            "fuel_rate": 0.0,
            "heating_power": 0.0,
            "toroidal_field_target": 0.0,
            "plasma_current_target": 0.0,
            "position_horizontal": 0.0,
            "position_vertical": 0.0,
        },
    },
}
