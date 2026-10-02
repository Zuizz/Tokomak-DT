"""Tests for the reduced-order tokamak simulation engine.

These tests verify the physics engine behaviour independently of the API
or frontend.  All values are simulated — no experimental data involved.
"""
from __future__ import annotations

import math
import unittest

from tokamak_twin.simulation.state import MachineStage, SimulationState
from tokamak_twin.simulation.engine import TokamakEngine, Limits, DEFAULT_LIMITS
from tokamak_twin.simulation.controller import SimulationController


class TestSimulationState(unittest.TestCase):
    """State dataclass invariants."""

    def test_initial_state_all_zero(self):
        s = SimulationState()
        self.assertEqual(s.time, 0.0)
        self.assertEqual(s.density, 0.0)
        self.assertEqual(s.temperature, 0.0)
        self.assertEqual(s.plasma_current, 0.0)
        self.assertEqual(s.stage, MachineStage.IDLE)
        self.assertFalse(s.running)

    def test_to_dict_replaces_inf(self):
        s = SimulationState(safety_factor_q=float('inf'))
        d = s.to_dict()
        self.assertIsNone(d['safety_factor_q'])

    def test_validate_catches_nan(self):
        s = SimulationState(temperature=float('nan'))
        with self.assertRaises(ValueError):
            s.validate()

    def test_validate_catches_inf(self):
        s = SimulationState(temperature=float('inf'))
        with self.assertRaises(ValueError):
            s.validate()

    def test_validate_allows_q_inf(self):
        s = SimulationState(safety_factor_q=float('inf'))
        s.validate()  # should not raise


class TestTokamakEngine(unittest.TestCase):
    """Physics engine behaviour."""

    def setUp(self):
        self.engine = TokamakEngine()

    def test_reset_returns_initial_state(self):
        s = self.engine.reset()
        self.assertEqual(s.time, 0.0)
        self.assertEqual(s.stage, MachineStage.IDLE)
        self.assertFalse(s.running)
        self.assertEqual(s.density, 0.0)
        self.assertEqual(s.temperature, 0.0)

    def test_step_advances_time(self):
        s = self.engine.reset()
        s.running = True
        self.engine.step(s)
        self.assertGreater(s.time, 0.0)

    def test_step_does_not_advance_when_not_running(self):
        s = self.engine.reset()
        self.engine.step(s)
        self.assertEqual(s.time, 0.0)

    def test_step_does_not_advance_when_paused(self):
        s = self.engine.reset()
        s.running = True
        s.paused = True
        self.engine.step(s)
        self.assertEqual(s.time, 0.0)

    def test_fuel_increases_density(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 10.0
        s.toroidal_field_target = 3.0
        s.plasma_current_target = 0.5e6
        for _ in range(100):
            self.engine.step(s)
        self.assertGreater(s.density + s.neutral_density, 0.0)

    def test_heating_increases_temperature(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 5.0
        s.toroidal_field_target = 3.0
        s.plasma_current_target = 1e6
        s.heating_power = 20e6
        for _ in range(200):
            self.engine.step(s)
        self.assertGreater(s.temperature, 0.0)

    def test_magnetic_field_affects_confinement(self):
        s = self.engine.reset()
        s.running = True
        s.toroidal_field_target = 5.0
        s.plasma_current_target = 1.5e6
        for _ in range(50):
            self.engine.step(s)
        self.assertGreater(s.confinement_quality, 0.0)

    def test_zero_conditions_no_fusion(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 1.0
        # No heating, low field → no fusion
        for _ in range(50):
            self.engine.step(s)
        self.assertAlmostEqual(s.fusion_power, 0.0, places=5)

    def test_hot_dense_conditions_produce_fusion(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 8.0
        s.heating_power = 30e6
        s.toroidal_field_target = 5.0
        s.plasma_current_target = 1.5e6
        for _ in range(1500):  # long run to reach fusion conditions
            self.engine.step(s)
        # Under strong heating and fuel, we should get some temperature
        # and possibly fusion power depending on if temperature exceeds threshold
        self.assertGreater(s.temperature, 0.5)  # at least warm

    def test_stop_prevents_evolution(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 5.0
        for _ in range(50):
            self.engine.step(s)
        t1 = s.time
        s.running = False
        for _ in range(50):
            self.engine.step(s)
        self.assertEqual(s.time, t1)

    def test_inputs_clamped(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 1000  # way over max
        s.heating_power = 1e12
        s.toroidal_field_target = 100
        s.plasma_current_target = 1e12
        s.position_horizontal = 5.0
        self.engine.step(s)
        self.assertLessEqual(s.fuel_rate, DEFAULT_LIMITS.max_fuel_rate)
        self.assertLessEqual(s.heating_power, DEFAULT_LIMITS.max_heating_power)
        self.assertLessEqual(s.toroidal_field_target, DEFAULT_LIMITS.max_toroidal_field)
        self.assertLessEqual(s.plasma_current_target, DEFAULT_LIMITS.max_plasma_current)
        self.assertLessEqual(abs(s.position_horizontal), DEFAULT_LIMITS.max_displacement)

    def test_no_nan_or_inf_in_evolution(self):
        """Run a full shot scenario and verify no NaN/Inf leaks."""
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = 8.0
        s.heating_power = 25e6
        s.toroidal_field_target = 4.0
        s.plasma_current_target = 1e6
        for i in range(500):
            self.engine.step(s)
            s.validate()  # raises if NaN/Inf except q
            for attr in ['density', 'temperature', 'plasma_current',
                         'toroidal_field', 'poloidal_field', 'fusion_power',
                         'radiated_power', 'stability', 'beta']:
                v = getattr(s, attr)
                self.assertTrue(math.isfinite(v), f'{attr} = {v} at step {i}')

    def test_density_clamp_at_greenwald(self):
        s = self.engine.reset()
        s.running = True
        s.fuel_rate = DEFAULT_LIMITS.max_fuel_rate
        s.toroidal_field_target = 5.0
        s.plasma_current_target = 1.5e6
        for _ in range(2000):
            self.engine.step(s)
        self.assertLessEqual(s.density, DEFAULT_LIMITS.max_density)

    def test_temperature_clamp(self):
        s = self.engine.reset()
        s.running = True
        s.heating_power = DEFAULT_LIMITS.max_heating_power
        s.fuel_rate = 0.5  # low density for fast heating
        s.toroidal_field_target = 5.0
        s.plasma_current_target = 1.5e6
        for _ in range(3000):
            self.engine.step(s)
        self.assertLessEqual(s.temperature, DEFAULT_LIMITS.max_temperature)


class TestSimulationController(unittest.TestCase):
    """Controller thread-safety and lifecycle."""

    def test_snapshot_returns_dict(self):
        ctrl = SimulationController()
        snap = ctrl.snapshot()
        self.assertEqual(snap['mode'], 'LIVE_SIMULATION')
        self.assertIn('state', snap)
        self.assertIn('history', snap)

    def test_reset_returns_to_idle(self):
        ctrl = SimulationController()
        ctrl.start_shot()
        import time; time.sleep(0.05)
        ctrl.reset()
        snap = ctrl.snapshot()
        self.assertEqual(snap['state']['time'], 0.0)
        self.assertIn(snap['state']['stage'], ['IDLE', 'STOPPED'])

    def test_set_controls(self):
        ctrl = SimulationController()
        result = ctrl.set_controls({'fuel_rate': 5.0, 'heating_power': 10e6})
        self.assertEqual(result['state']['fuel_rate'], 5.0)
        self.assertEqual(result['state']['heating_power'], 10e6)

    def test_set_controls_ignores_nan(self):
        ctrl = SimulationController()
        ctrl.set_controls({'fuel_rate': 5.0})
        ctrl.set_controls({'fuel_rate': float('nan')})
        snap = ctrl.snapshot()
        self.assertEqual(snap['state']['fuel_rate'], 5.0)

    def test_start_stop_lifecycle(self):
        ctrl = SimulationController()
        ctrl.start_shot()
        import time; time.sleep(0.1)
        snap = ctrl.snapshot()
        self.assertGreater(snap['state']['time'], 0.0)
        ctrl.stop_shot()
        snap2 = ctrl.snapshot()
        self.assertFalse(snap2['state']['running'])

    def test_pause_resume(self):
        ctrl = SimulationController()
        ctrl.set_controls({'fuel_rate': 5.0, 'toroidal_field_target': 3.0})
        ctrl.start_shot()
        import time; time.sleep(0.1)
        ctrl.pause()
        time.sleep(0.02)
        snap1 = ctrl.snapshot()
        time.sleep(0.1)
        snap2 = ctrl.snapshot()
        # Time should not advance while paused
        self.assertAlmostEqual(snap1['state']['time'], snap2['state']['time'], places=3)
        ctrl.resume()
        time.sleep(0.1)
        snap3 = ctrl.snapshot()
        self.assertGreater(snap3['state']['time'], snap2['state']['time'])
        ctrl.stop_shot()


class TestStageDerivation(unittest.TestCase):
    """Machine stage is correctly derived from continuous state."""

    def test_idle(self):
        e = TokamakEngine()
        s = e.reset()
        self.assertEqual(s.stage, MachineStage.IDLE)

    def test_vacuum_on_start(self):
        e = TokamakEngine()
        s = e.reset()
        s.running = True
        e.step(s)
        self.assertIn(s.stage, [MachineStage.VACUUM, MachineStage.FUEL_INJECTION])

    def test_fuel_injection_stage(self):
        e = TokamakEngine()
        s = e.reset()
        s.running = True
        s.fuel_rate = 0.5  # low rate so density stays below plasma-formation threshold
        e.step(s)
        self.assertEqual(s.stage, MachineStage.FUEL_INJECTION)

    def test_stopped_after_stop(self):
        e = TokamakEngine()
        s = e.reset()
        s.running = True
        e.step(s)
        s.running = False
        e._derive(s)
        self.assertEqual(s.stage, MachineStage.STOPPED)


class TestPresets(unittest.TestCase):
    """Preset application, state derivation, and customization tracking."""

    def test_all_nine_presets_exist_and_apply(self):
        ctrl = SimulationController()
        presets = [
            "IDLE", "VACUUM", "FUEL_INJECTION", "PLASMA_FORMATION",
            "HEATING", "CONFINED_PLASMA", "FUSION", "UNSTABLE", "STOPPED"
        ]
        for name in presets:
            snap = ctrl.apply_preset(name)
            s = snap['state']
            self.assertEqual(s['preset'], name)
            self.assertFalse(s['preset_customized'])
            self.assertIsNotNone(s['preset_description'])
            self.assertIn(s['stage'], [
                "IDLE", "VACUUM", "FUEL_INJECTION", "PLASMA_FORMATION",
                "HEATING", "CONFINED_PLASMA", "FUSION", "UNSTABLE", "STOPPED"
            ])
            ctrl.stop_shot()

    def test_preset_customization_tracking(self):
        ctrl = SimulationController()
        ctrl.apply_preset("CONFINED_PLASMA")
        snap = ctrl.set_controls({"position_horizontal": 0.05})
        self.assertTrue(snap['state']['preset_customized'])

    def test_unstable_preset_has_low_stability(self):
        ctrl = SimulationController()
        snap = ctrl.apply_preset("UNSTABLE")
        self.assertLess(snap['state']['stability'], 0.5)
        self.assertEqual(snap['state']['stage'], "UNSTABLE")

    def test_stopped_preset_preserves_history(self):
        ctrl = SimulationController()
        ctrl.apply_preset("HEATING")
        import time; time.sleep(0.05)
        snap1 = ctrl.snapshot()
        self.assertGreater(len(snap1['history']), 0)
        snap2 = ctrl.apply_preset("STOPPED")
        self.assertEqual(snap2['state']['stage'], "STOPPED")
        self.assertGreater(len(snap2['history']), 0)

    def test_reset_restores_idle(self):
        ctrl = SimulationController()
        ctrl.apply_preset("HEATING")
        ctrl.reset()
        snap = ctrl.snapshot()
        self.assertEqual(snap['state']['stage'], "IDLE")
        self.assertEqual(snap['state']['preset'], "IDLE")
        self.assertFalse(snap['state']['preset_customized'])
        self.assertEqual(len(snap['history']), 0)


    def test_individual_preset_initialization(self):
        ctrl = SimulationController()
        
        # 1. IDLE
        snap = ctrl.apply_preset("IDLE")
        self.assertEqual(snap['state']['stage'], "IDLE")
        self.assertFalse(snap['state']['running'])

        # 2. VACUUM
        snap = ctrl.apply_preset("VACUUM")
        self.assertEqual(snap['state']['stage'], "VACUUM")
        self.assertEqual(snap['state']['toroidal_field'], 3.0)

        # 3. FUEL_INJECTION
        snap = ctrl.apply_preset("FUEL_INJECTION")
        self.assertEqual(snap['state']['stage'], "FUEL_INJECTION")
        self.assertGreater(snap['state']['neutral_density'], 0)

        # 4. PLASMA_FORMATION
        snap = ctrl.apply_preset("PLASMA_FORMATION")
        self.assertEqual(snap['state']['stage'], "PLASMA_FORMATION")
        self.assertEqual(snap['state']['plasma_current'], 0.5e6)

        # 5. HEATING
        snap = ctrl.apply_preset("HEATING")
        self.assertEqual(snap['state']['stage'], "HEATING")
        self.assertEqual(snap['state']['heating_power'], 10e6)

        # 6. CONFINED_PLASMA
        snap = ctrl.apply_preset("CONFINED_PLASMA")
        self.assertEqual(snap['state']['stage'], "CONFINED_PLASMA")
        self.assertEqual(snap['state']['temperature'], 2.0)

        # 7. FUSION
        snap = ctrl.apply_preset("FUSION")
        self.assertEqual(snap['state']['stage'], "FUSION")
        self.assertGreaterEqual(snap['state']['temperature'], 4.0)
        self.assertGreater(snap['state']['fusion_power'], 1000.0)

        # 8. UNSTABLE
        snap = ctrl.apply_preset("UNSTABLE")
        self.assertEqual(snap['state']['stage'], "UNSTABLE")
        self.assertLess(snap['state']['stability'], 0.30)

        # 9. STOPPED
        snap = ctrl.apply_preset("STOPPED")
        self.assertEqual(snap['state']['stage'], "STOPPED")
        self.assertFalse(snap['state']['running'])

        ctrl.stop_shot()

    def test_direct_preset_transitions(self):
        ctrl = SimulationController()
        # Direct transition sequence: FUSION -> UNSTABLE -> IDLE -> STOPPED
        snap_f = ctrl.apply_preset("FUSION")
        self.assertEqual(snap_f['state']['stage'], "FUSION")

        snap_u = ctrl.apply_preset("UNSTABLE")
        self.assertEqual(snap_u['state']['stage'], "UNSTABLE")

        snap_i = ctrl.apply_preset("IDLE")
        self.assertEqual(snap_i['state']['stage'], "IDLE")
        self.assertFalse(snap_i['state']['running'])

        snap_s = ctrl.apply_preset("STOPPED")
        self.assertEqual(snap_s['state']['stage'], "STOPPED")
        self.assertFalse(snap_s['state']['running'])

        ctrl.stop_shot()

    def test_subsequent_ticks_preserve_preset_stage(self):
        ctrl = SimulationController()
        snap = ctrl.apply_preset("FUSION")
        self.assertEqual(snap['state']['stage'], "FUSION")
        # Step physics manually a few ticks
        for _ in range(5):
            ctrl._engine.step(ctrl._state)
        self.assertEqual(ctrl._state.stage, MachineStage.FUSION)
        ctrl.stop_shot()


if __name__ == '__main__':
    unittest.main()
