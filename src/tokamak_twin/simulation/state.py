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
