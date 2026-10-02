"""Simulation controller — manages the physics loop and exposes an API-friendly
interface.  The controller owns the engine and state, runs on a background
thread with a fixed physics timestep, and provides thread-safe read access.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from .engine import TokamakEngine, Limits
from .state import MachineStage, SimulationState

# Maximum number of history samples kept for live graphs.
MAX_HISTORY = 3000  # at dt=0.01 s → 30 s of data


@dataclass
class HistoryPoint:
    time: float
    temperature: float
    density: float
    plasma_current: float
    fusion_power: float
    stability: float
    toroidal_field: float
    radiated_power: float


class SimulationController:
    """Thread-safe simulation controller.

    ``start()`` begins physics evolution on a background thread.
    ``snapshot()`` returns the latest state + recent history for the UI.
    """

    def __init__(self, limits: Limits | None = None):
        self._engine = TokamakEngine(limits)
        self._state = self._engine.reset()
        self._history: deque[HistoryPoint] = deque(maxlen=MAX_HISTORY)
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    # ---------- control interface ----------

    def start_shot(self) -> None:
        """Begin or resume physics evolution."""
        with self._lock:
            if self._state.running and not self._state.paused:
                return
            self._state.running = True
            self._state.paused = False
        if self._thread is None or not self._thread.is_alive():
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()

    def pause(self) -> None:
        with self._lock:
            self._state.paused = True

    def resume(self) -> None:
        with self._lock:
            if self._state.running:
                self._state.paused = False

    def stop_shot(self) -> None:
        """Stop physics; keep state and history for inspection."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        with self._lock:
            self._state.running = False
            self._state.paused = False
            self._state.fuel_rate = 0.0
            self._state.heating_power = 0.0
            self._state.toroidal_field_target = 0.0
            self._state.plasma_current_target = 0.0
            self._state.position_horizontal = 0.0
            self._state.position_vertical = 0.0
            self._state.stage = MachineStage.STOPPED
            self._state.preset = "STOPPED"
            from .state import PRESET_DEFINITIONS
            self._state.preset_description = PRESET_DEFINITIONS["STOPPED"]["description"]

    def reset(self) -> None:
        """Full reset to IDLE."""
        self.stop_shot()
        with self._lock:
            self._state = self._engine.reset()
            self._state.stage = MachineStage.IDLE
            self._state.preset = "IDLE"
            self._state.preset_customized = False
            from .state import PRESET_DEFINITIONS
            self._state.preset_description = PRESET_DEFINITIONS["IDLE"]["description"]
            self._history.clear()

    # ---------- presets & controls ----------

    def apply_preset(self, preset_name: str) -> dict[str, Any]:
        """Apply a named operating-state preset and evolve physics."""
        from .state import PRESET_DEFINITIONS
        if preset_name not in PRESET_DEFINITIONS:
            raise ValueError(f"Unknown preset '{preset_name}'")

        info = PRESET_DEFINITIONS[preset_name]

        if preset_name == "IDLE":
            self.reset()
            with self._lock:
                return self._snapshot_unlocked()

        if preset_name == "STOPPED":
            self.stop_shot()
            with self._lock:
                return self._snapshot_unlocked()

        with self._lock:
            for k, v in info["controls"].items():
                setattr(self._state, k, v)
            if "state_init" in info:
                for k, v in info["state_init"].items():
                    setattr(self._state, k, v)
            self._state.preset = preset_name
            self._state.preset_customized = False
            self._state.preset_description = info["description"]

            # Re-derive derived fields on state to ensure immediate consistency
            self._engine._derive(self._state)

            # Insert initial history point matching preset starting state
            self._history.append(HistoryPoint(
                time=self._state.time,
                temperature=self._state.temperature,
                density=self._state.density,
                plasma_current=self._state.plasma_current,
                fusion_power=self._state.fusion_power,
                stability=self._state.stability,
                toroidal_field=self._state.toroidal_field,
                radiated_power=self._state.radiated_power,
            ))

        self.start_shot()
        with self._lock:
            return self._snapshot_unlocked()

    def set_controls(self, controls: dict[str, float]) -> dict[str, Any]:
        """Apply user control changes. Returns the clamped values."""
        with self._lock:
            for key, value in controls.items():
                if not isinstance(value, (int, float)) or not _is_finite(value):
                    continue
                if hasattr(self._state, key):
                    setattr(self._state, key, float(value))
            self._state.preset_customized = True
            return self._snapshot_unlocked()

    # ---------- read ----------

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return self._snapshot_unlocked()

    def _snapshot_unlocked(self) -> dict[str, Any]:
        state_dict = self._state.to_dict()
        history = [
            {'t': h.time, 'T': h.temperature, 'n': h.density,
             'Ip': h.plasma_current, 'Pfus': h.fusion_power,
             'stab': h.stability, 'Bt': h.toroidal_field,
             'Prad': h.radiated_power}
            for h in self._history
        ]
        return {
            'mode': 'LIVE_SIMULATION',
            'disclaimer': 'Reduced-order educational model — NOT experimental data',
            'state': state_dict,
            'history': history,
        }

    # ---------- physics loop ----------

    def _run_loop(self) -> None:
        dt = self._engine.limits.dt
        while not self._stop_event.is_set():
            with self._lock:
                if not self._state.running:
                    break
                if not self._state.paused:
                    self._engine.step(self._state)
                    self._history.append(HistoryPoint(
                        time=self._state.time,
                        temperature=self._state.temperature,
                        density=self._state.density,
                        plasma_current=self._state.plasma_current,
                        fusion_power=self._state.fusion_power,
                        stability=self._state.stability,
                        toroidal_field=self._state.toroidal_field,
                        radiated_power=self._state.radiated_power,
                    ))
            time.sleep(dt)


def _is_finite(v: float) -> bool:
    import math
    return isinstance(v, (int, float)) and math.isfinite(v)
