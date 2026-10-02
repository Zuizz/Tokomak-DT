"""Reduced-order tokamak physics engine.

SCIENTIFIC DISCLAIMER
---------------------
This is a *simplified educational model*, NOT a validated reactor simulation.
The ODEs capture the *qualitative* relationships between tokamak quantities
(fuel → density, heating → temperature, confinement from B-field, D-T fusion
rate scaling, radiation losses, stability limits) but do NOT reproduce any
specific machine (J-TEXT, HL-2A, C-Mod, ITER, etc.).

The model is deliberately transparent so it can be inspected, tested and
extended.  All constants are tuneable via the ``Limits`` dataclass.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .state import MachineStage, SimulationState


# ---------------------------------------------------------------------------
# Machine limits & model constants
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Limits:
    """Tuneable machine envelope.  All SI unless noted."""

    # --- Density  (×1e20 m⁻³) ---
    max_density: float = 10.0         # Greenwald-like ceiling

    # --- Temperature  (keV) ---
    max_temperature: float = 30.0     # clamp

    # --- Magnetic field  (T) ---
    max_toroidal_field: float = 6.0
    max_plasma_current: float = 2e6   # 2 MA

    # --- Heating  (W) ---
    max_heating_power: float = 40e6   # 40 MW

    # --- Fuel  (×1e20 /s) ---
    max_fuel_rate: float = 20.0

    # --- Geometry ---
    major_radius: float = 1.7        # m  (fixed)
    minor_radius_base: float = 0.4   # m
    wall_clearance: float = 0.05     # m
    max_displacement: float = 0.10   # m  (horizontal / vertical)

    # --- Particle / energy balance time-scales ---
    tau_particle_base: float = 0.5   # s  particle confinement base
    tau_energy_base: float = 0.2     # s  energy confinement base
    current_ramp_tau: float = 0.3    # s  L/R time for current ramp

    # --- Fusion ---
    fusion_threshold_T: float = 4.0  # keV – below this, σv ≈ 0
    fusion_energy_per_reaction: float = 17.6e6 * 1.602e-19  # J (17.6 MeV)

    # --- Radiation ---
    bremsstrahlung_coeff: float = 5.35e3  # W·m³·keV⁻⁰·⁵  (simplified)

    # --- Stability ---
    beta_limit: float = 0.05         # simple β ceiling
    min_q: float = 2.0               # kink limit

    # --- Timestep ---
    dt: float = 0.01                  # s per physics tick


DEFAULT_LIMITS = Limits()


# ---------------------------------------------------------------------------
# Physics engine
# ---------------------------------------------------------------------------

class TokamakEngine:
    """Deterministic reduced-order tokamak simulation.

    Call ``step()`` to advance by one ``dt``.  The engine mutates the
    provided ``SimulationState`` in place and returns it.
    """

    def __init__(self, limits: Limits | None = None):
        self.limits = limits or DEFAULT_LIMITS

    # ---- helpers ----

    def _clamp(self, value: float, lo: float, hi: float) -> float:
        return max(lo, min(hi, value))

    def _safe_div(self, a: float, b: float, fallback: float = 0.0) -> float:
        return a / b if b != 0 else fallback

    # ---- fusion reactivity (simplified σv for D-T) ----

    def _sigma_v(self, T_keV: float) -> float:
        """Approximate D-T reactivity ⟨σv⟩ in m³/s.

        Uses a simplified Gaussian-peak fit:
          σv ≈ peak * exp(−((T − T_peak)/width)²)
        with a hard cutoff below ``fusion_threshold_T``.
        This is NOT the Bosch-Hale parametrisation.
        """
        if T_keV < self.limits.fusion_threshold_T:
            return 0.0
        peak = 3.68e-22   # m³/s  (approximate peak at ~65 keV)
        T_peak = 65.0     # keV
        width = 30.0      # keV
        return peak * math.exp(-((T_keV - T_peak) / width) ** 2)

    # ---- main advance ----

    def step(self, s: SimulationState) -> SimulationState:
        """Advance the simulation by one fixed timestep ``dt``."""
        L = self.limits
        dt = L.dt

        if not s.running or s.paused:
            self._derive(s)
            return s

        # ---- clamp user inputs ----
        s.fuel_rate = self._clamp(s.fuel_rate, 0.0, L.max_fuel_rate)
        s.heating_power = self._clamp(s.heating_power, 0.0, L.max_heating_power)
        s.toroidal_field_target = self._clamp(s.toroidal_field_target, 0.0, L.max_toroidal_field)
        s.plasma_current_target = self._clamp(s.plasma_current_target, 0.0, L.max_plasma_current)
        s.position_horizontal = self._clamp(s.position_horizontal, -L.max_displacement, L.max_displacement)
        s.position_vertical = self._clamp(s.position_vertical, -L.max_displacement, L.max_displacement)

        # ---- toroidal field ramps towards target (fast) ----
        field_ramp_tau = 0.05  # s
        s.toroidal_field += (s.toroidal_field_target - s.toroidal_field) * dt / field_ramp_tau
        s.toroidal_field = self._clamp(s.toroidal_field, 0.0, L.max_toroidal_field)

        # ---- plasma current ramps towards target (L/R time) ----
        dI = (s.plasma_current_target - s.plasma_current) * dt / L.current_ramp_tau
        s.plasma_current += dI
        s.plasma_current = self._clamp(s.plasma_current, 0.0, L.max_plasma_current)

        # ---- poloidal field from Ip  (B_θ ≈ μ₀ Ip / 2π a) ----
        mu0 = 4 * math.pi * 1e-7
        s.poloidal_field = mu0 * s.plasma_current / (2 * math.pi * L.minor_radius_base)

        # ---- confinement quality  (depends on Bt, Ip, displacement) ----
        bt_norm = self._safe_div(s.toroidal_field, L.max_toroidal_field, 0.0)
        ip_norm = self._safe_div(s.plasma_current, L.max_plasma_current, 0.0)
        displacement = math.hypot(s.position_horizontal, s.position_vertical)
        disp_penalty = 1.0 - self._clamp(displacement / L.max_displacement, 0.0, 1.0) ** 2
        s.confinement_quality = self._clamp(
            0.4 * bt_norm + 0.4 * ip_norm + 0.2 * disp_penalty, 0.0, 1.0
        )

        # ---- energy confinement time  (scales with confinement quality) ----
        s.energy_confinement_time = L.tau_energy_base * max(s.confinement_quality, 0.01)

        # ---- particle confinement ----
        tau_particle = L.tau_particle_base * max(s.confinement_quality, 0.01)

        # ---- neutral fuel vs ionized plasma density evolution ----
        if s.plasma_current < 10e3:
            # Pre-breakdown: fuel injection builds neutral gas density
            s.neutral_density += (s.fuel_rate - s.neutral_density * 0.5) * dt
            s.neutral_density = self._clamp(s.neutral_density, 0.0, L.max_density)
            ionization_rate = 0.0
        else:
            # Post-breakdown: ionise neutral gas into electron density
            ionization_rate = min(s.neutral_density, s.plasma_current / 1e5 * dt * 5.0)
            s.neutral_density = max(0.0, s.neutral_density - ionization_rate)

        particle_loss = self._safe_div(s.density, tau_particle)
        s.density += (ionization_rate + (s.fuel_rate if s.plasma_current >= 10e3 else 0.0) - particle_loss) * dt
        s.density = self._clamp(s.density, 0.0, L.max_density)

        # Vacuum quality indicator
        s.vacuum_quality = 1.0 - self._clamp((s.density + s.neutral_density) / L.max_density, 0.0, 1.0)

        # ---- power terms ----
        # Fusion power
        n_m3 = s.density * 1e20  # actual number density in m⁻³
        volume = 2 * math.pi ** 2 * L.major_radius * L.minor_radius_base ** 2
        sv = self._sigma_v(s.temperature)
        # P_fus = 0.25 * n² * <σv> * E_fus * V  (equal mix D-T)
        s.fusion_rate = 0.25 * n_m3 ** 2 * sv * volume / 1e17  # stored in ×1e17
        s.fusion_power = 0.25 * n_m3 ** 2 * sv * L.fusion_energy_per_reaction * volume

        # Radiation  (Bremsstrahlung P_rad ≈ C * n² * √T * V)
        T_safe = max(s.temperature, 1e-6)
        s.radiated_power = L.bremsstrahlung_coeff * (n_m3 / 1e20) ** 2 * math.sqrt(T_safe) * volume

        # Transport losses
        plasma_energy = 1.5 * n_m3 * s.temperature * 1e3 * 1.602e-19 * volume  # J
        s.transport_losses = self._safe_div(plasma_energy, s.energy_confinement_time)

        # ---- temperature evolution ----
        # dE/dt = P_heat + P_fus_alpha − P_rad − P_transport
        alpha_fraction = 0.2  # 20% of fusion energy heats the plasma (α particles)
        net_heating = (s.heating_power
                       + alpha_fraction * s.fusion_power
                       - s.radiated_power
                       - s.transport_losses)

        # dT/dt ≈ (2/3) * net_heating / (n * V * k_B)  [very simplified]
        denom = n_m3 * volume * 1.602e-19 * 1e3  # n V in keV-compatible energy units
        if denom > 0:
            dT = (2.0 / 3.0) * net_heating / denom * dt
        else:
            dT = 0.0
        s.temperature += dT
        s.temperature = self._clamp(s.temperature, 0.0, L.max_temperature)

        # ---- β  (plasma pressure / magnetic pressure) ----
        pressure = n_m3 * s.temperature * 1e3 * 1.602e-19  # Pa
        B_total = math.hypot(s.toroidal_field, s.poloidal_field) or 1e-6
        s.beta = self._safe_div(2 * mu0 * pressure, B_total ** 2)

        # ---- safety factor  q ≈ (r Bt) / (R Bθ)  ----
        if s.poloidal_field > 1e-8:
            s.safety_factor_q = abs(
                L.minor_radius_base * s.toroidal_field
                / (L.major_radius * s.poloidal_field)
            )
        else:
            s.safety_factor_q = float('inf')

        # ---- stability  ----
        instability = 0.0
        # β limit
        if s.beta > L.beta_limit:
            instability += (s.beta - L.beta_limit) / L.beta_limit
        # q limit (kink instability below q=2)
        if s.safety_factor_q < L.min_q and math.isfinite(s.safety_factor_q):
            instability += (L.min_q - s.safety_factor_q) / L.min_q
        # density limit (Greenwald-like)
        if s.density > L.max_density * 0.85:
            instability += (s.density - L.max_density * 0.85) / (L.max_density * 0.15)
        # displacement
        if displacement > L.max_displacement * 0.8:
            instability += (displacement - L.max_displacement * 0.8) / (L.max_displacement * 0.2)

        s.stability = self._clamp(1.0 - instability, 0.0, 1.0)

        # ---- instability-driven enhanced losses ----
        if s.stability < 0.5:
            loss_enhancement = 1.0 + 3.0 * (0.5 - s.stability) / 0.5
            s.energy_confinement_time /= loss_enhancement
            s.transport_losses *= loss_enhancement

        # ---- plasma disruption (total instability → temperature crash) ----
        if s.stability <= 0.0:
            s.temperature *= 0.5  # rapid thermal quench
            s.density *= 0.7
            s.plasma_current *= 0.8

        # ---- minor radius response to confinement ----
        target_a = L.minor_radius_base * (0.6 + 0.4 * s.confinement_quality)
        s.minor_radius += (target_a - s.minor_radius) * dt / 0.1
        s.minor_radius = self._clamp(s.minor_radius, 0.1, L.minor_radius_base)

        # ---- advance clock ----
        s.time += dt

        # ---- derive stage ----
        self._derive(s)

        # ---- final validation ----
        s.validate()

        return s

    def _derive(self, s: SimulationState) -> None:
        """Set derived fields (stage, major_radius) without advancing physics."""
        s.major_radius = self.limits.major_radius

        if not s.running:
            s.stage = MachineStage.STOPPED if s.time > 0 else MachineStage.IDLE
            return

        if s.paused:
            return  # keep current stage

        # Priority 1: Deteriorating stability triggers UNSTABLE
        if s.stability < 0.3:
            s.stage = MachineStage.UNSTABLE
            return

        # Stage ladder based on continuous quantities
        if s.plasma_current < 10e3 and s.density < 0.05:
            if s.fuel_rate > 0:
                s.stage = MachineStage.FUEL_INJECTION
            elif s.toroidal_field > 0.1:
                s.stage = MachineStage.VACUUM
            else:
                s.stage = MachineStage.IDLE if s.time == 0 else MachineStage.VACUUM
        elif s.temperature < 0.1:
            s.stage = MachineStage.PLASMA_FORMATION
        elif s.fusion_power >= 1e3 and s.temperature >= 4.0:
            s.stage = MachineStage.FUSION
        elif s.confinement_quality >= 0.2 and s.temperature >= 0.1:
            s.stage = MachineStage.CONFINED_PLASMA
        elif s.heating_power > 0 or (0.1 <= s.temperature < 1.0):
            s.stage = MachineStage.HEATING
        else:
            s.stage = MachineStage.PLASMA_FORMATION

    def reset(self) -> SimulationState:
        """Return a fresh initial state."""
        return SimulationState(major_radius=self.limits.major_radius)
