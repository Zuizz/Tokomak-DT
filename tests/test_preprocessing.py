"""Real source shots and in-memory corruptions/subsets of those measurements only."""
from dataclasses import asdict, replace
import hashlib
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.data.schemas import Machine
from tokamak_twin.data.validation import DataValidationError
from tokamak_twin.preprocessing.cleaning import Policy, clean_signal, preprocess_shot
from tokamak_twin.preprocessing.alignment import align_exact, exact_grid_groups


class PreprocessingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        refs = {c.machine: discover_shots(c) for c in load_config(ROOT / "configs/project.toml")}
        cls.jtext = load_shot(refs[Machine.JTEXT][0])
        cls.hl2a = load_shot(next(r for r in refs[Machine.HL2A] if r.shot_id == "36065"))
        cls.cmod = load_shot(next(r for r in refs[Machine.CMOD] if r.source_partition == "CMod_evaluate_20_10_2023"))
        cls.signal = next(iter(cls.jtext.signals.values()))

    def test_identity_values_and_times_unchanged(self):
        for shot in (self.jtext, self.hl2a, self.cmod):
            result = preprocess_shot(shot)
            self.assertIs(result.source, shot)
            self.assertEqual(result.report["machine"], shot.reference.machine.value)
            self.assertEqual(result.report["shot_id"], shot.reference.shot_id)
            self.assertEqual(set(result.signals), set(shot.signals))
            for name, signal in result.signals.items():
                np.testing.assert_array_equal(signal.values, shot.signals[name].values)
                np.testing.assert_array_equal(signal.timestamps, shot.signals[name].timestamps)

    def test_stable_sort_keeps_measurement_timestamp_pairs(self):
        source = self.signal
        reversed_signal = replace(source, values=source.values[::-1], timestamps=source.timestamps[::-1])
        result = clean_signal(reversed_signal, Policy(timestamp_order="stable_sort"))
        np.testing.assert_array_equal(result.values, source.values)
        np.testing.assert_array_equal(result.timestamps, source.timestamps)
        np.testing.assert_array_equal(result.source_indices, np.arange(len(source.values))[::-1])
        self.assertTrue(result.report["sorted"])

    def test_nonmonotonic_default_rejected(self):
        source = self.signal
        with self.assertRaisesRegex(DataValidationError, "non-monotonic"):
            clean_signal(replace(source, values=source.values[::-1], timestamps=source.timestamps[::-1]), Policy())

    def test_duplicates_rejected_even_if_measurements_match(self):
        source = self.signal
        indices = np.r_[0, np.arange(len(source.values))]
        duplicate = replace(source, values=source.values[indices], timestamps=source.timestamps[indices])
        for order in ("reject", "stable_sort"):
            with self.assertRaisesRegex(DataValidationError, "duplicate"):
                clean_signal(duplicate, Policy(timestamp_order=order))

    def test_nan_inf_masked_without_replacement(self):
        found_nan = found_inf = False
        for shot in (self.hl2a, self.cmod):
            result = preprocess_shot(shot)
            for signal in result.signals.values():
                np.testing.assert_array_equal(signal.valid, np.isfinite(signal.source.values))
                np.testing.assert_array_equal(np.ma.getmaskarray(signal.masked_values()), ~signal.valid)
                np.testing.assert_array_equal(signal.values, signal.source.values)
                found_nan |= bool(signal.report["nan"])
                found_inf |= bool(signal.report["inf"])
        self.assertTrue(found_nan and found_inf)

    def test_missing_required_signal_is_not_filled(self):
        name = next(iter(self.jtext.signals))
        shot = replace(self.jtext, signals={n: s for n, s in self.jtext.signals.items() if n != name})
        result = preprocess_shot(shot, required_signals=frozenset({name}), observed_catalog=frozenset(self.jtext.signals))
        self.assertEqual(result.report["missing_required_signals"], [name])
        self.assertNotIn(name, result.signals)
        self.assertEqual(result.report["status"], "invalid_native_structure")

    def test_exact_alignment_uses_only_existing_samples(self):
        result = preprocess_shot(self.hl2a)
        names = next(group for group in exact_grid_groups(result) if len(group) > 1)
        aligned = align_exact(result, names)
        self.assertEqual(aligned.shot_key, self.hl2a.reference.key)
        for index, name in enumerate(names):
            np.testing.assert_array_equal(aligned.values[:, index], self.hl2a.signals[name].values)
            np.testing.assert_array_equal(aligned.timestamps, self.hl2a.signals[name].timestamps)

    def test_different_grids_are_not_resampled(self):
        result = preprocess_shot(self.jtext)
        groups = exact_grid_groups(result)
        self.assertGreater(len(groups), 1)
        with self.assertRaisesRegex(DataValidationError, "blocked"):
            align_exact(result, (groups[0][0], groups[1][0]))
        with self.assertRaises(DataValidationError):
            Policy(resampling="linear")

    def test_sampling_gap_detected_without_filling(self):
        source = self.signal
        indices = np.delete(np.arange(len(source.values)), len(source.values) // 2)
        subset = replace(source, values=source.values[indices], timestamps=source.timestamps[indices])
        result = clean_signal(subset, Policy())
        self.assertEqual(result.report["inconsistent_sampling_steps"], 1)
        self.assertEqual(len(result.values), len(source.values) - 1)

    def test_labels_and_future_values_do_not_affect_earlier_masks(self):
        shot = self.jtext
        baseline = preprocess_shot(shot)
        unknown = replace(shot, ground_truth=replace(shot.ground_truth, is_disruptive=None, downtime=None))
        changed = preprocess_shot(unknown)
        for name in baseline.signals:
            np.testing.assert_array_equal(baseline.signals[name].valid, changed.signals[name].valid)
        signal = self.hl2a.signals["RadiatedFraction"]
        end = len(signal.values) // 2
        # Permute real future measurements only, without inventing measurements.
        values = signal.values.copy()
        values[end:] = values[end:][::-1]
        before, after = clean_signal(signal, Policy()), clean_signal(replace(signal, values=values), Policy())
        np.testing.assert_array_equal(before.valid[:end], after.valid[:end])

    def test_cmod_cannot_fit_or_change_preprocessing(self):
        policy = Policy()
        configuration = asdict(policy)
        before = preprocess_shot(self.jtext, policy)
        cmod = preprocess_shot(self.cmod, policy)
        after = preprocess_shot(self.jtext, policy)
        self.assertEqual(configuration, asdict(policy))
        self.assertIsNone(cmod.source.ground_truth.is_disruptive)
        self.assertEqual(cmod.report["role"], "held_out")
        for name in before.signals:
            np.testing.assert_array_equal(before.signals[name].valid, after.signals[name].valid)
        self.assertFalse(hasattr(policy, "fit"))

    def test_catalog_changes_only_reporting_not_cleaning(self):
        baseline = preprocess_shot(self.hl2a)
        catalog = frozenset(self.hl2a.signals) | frozenset(self.jtext.signals)
        result = preprocess_shot(self.hl2a, observed_catalog=catalog)
        self.assertEqual(set(result.signals), set(baseline.signals))
        self.assertEqual(result.report["status"], baseline.report["status"])
        for name in result.signals:
            np.testing.assert_array_equal(result.signals[name].valid, baseline.signals[name].valid)

    def test_source_file_unchanged(self):
        path = self.hl2a.reference.path
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        preprocess_shot(self.hl2a)
        self.assertEqual(before, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
