"""Use supplied real shots; negative checks operate on real-derived values in memory."""
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import unittest

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import iter_shots, load_shot
from tokamak_twin.data.schemas import Machine
from tokamak_twin.data.validation import DataValidationError, ground_truth, validate_signal


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class RealLoaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.configs = load_config(ROOT / "configs/project.toml")
        cls.references = {c.machine: discover_shots(c) for c in cls.configs}

    def test_full_catalog_matches_inventory_and_machine_keys(self):
        for machine, refs in self.references.items():
            self.assertTrue(refs)
            self.assertEqual(len({r.key for r in refs}), len(refs))
            self.assertTrue(all(r.key.startswith(machine.value + ":") for r in refs))
            self.assertTrue(all(not r.path.name.startswith("._") for r in refs))

    def test_values_names_metadata_and_source_preserved(self):
        for machine, refs in self.references.items():
            with self.subTest(machine=machine):
                ref = refs[0]
                before = digest(ref.path)
                shot = load_shot(ref)
                with h5py.File(ref.path, "r") as source:
                    all_signals = dict(shot.signals) | dict(shot.target_signals)
                    self.assertEqual(set(all_signals), set(source["data"]))
                    self.assertEqual(set(shot.metadata), set(source["meta"]))
                    for name, signal in all_signals.items():
                        raw = source["data"][name]
                        np.testing.assert_array_equal(signal.values, raw[()])
                        self.assertEqual(signal.values.dtype, raw.dtype)
                        self.assertEqual(dict(signal.attributes), dict(raw.attrs))
                        self.assertEqual(signal.timestamps[0], raw.attrs["StartTime"])
                        expected_last = raw.attrs["StartTime"] + (len(raw) - 1) / raw.attrs["SampleRate"]
                        self.assertAlmostEqual(signal.timestamps[-1], expected_last)
                        np.testing.assert_allclose(np.diff(signal.timestamps), 1 / raw.attrs["SampleRate"],
                                                   rtol=1e-9, atol=1e-12)
                        self.assertIsNone(signal.unit)
                    for name, value in shot.metadata.items():
                        np.testing.assert_array_equal(value, source["meta"][name][()])
                self.assertEqual(before, digest(ref.path))

    def test_missing_cmod_truth_is_unknown_not_false(self):
        ref = next(r for r in self.references[Machine.CMOD]
                   if r.source_partition == "CMod_evaluate_20_10_2023")
        shot = load_shot(ref)
        self.assertIsNone(shot.ground_truth.is_disruptive)
        self.assertIsNone(shot.ground_truth.downtime)
        self.assertTrue(np.isnan(shot.metadata["IsDisrupt"]))

    def test_known_labels_match_source(self):
        refs = [self.references[Machine.JTEXT][0], self.references[Machine.HL2A][0],
                next(r for r in self.references[Machine.CMOD] if r.source_partition == "CMod_train")]
        for ref in refs:
            shot = load_shot(ref)
            self.assertIs(shot.ground_truth.is_disruptive, bool(shot.metadata["IsDisrupt"]))
            self.assertEqual(shot.ground_truth.downtime, shot.metadata["DownTime"])

    def test_target_channel_is_isolated(self):
        ref = next(r for r in self.references[Machine.CMOD] if r.source_partition == "CMod_train")
        shot = load_shot(ref)
        self.assertIn("time_until_disrupt", shot.target_signals)
        self.assertNotIn("time_until_disrupt", shot.signals)

    def test_nonfinite_values_survive_without_filling(self):
        ref = next(r for r in self.references[Machine.HL2A] if r.shot_id == "36065")
        shot = load_shot(ref)
        signal = shot.signals["RadiatedFraction"]
        self.assertGreater(signal.quality.inf_count, 0)
        self.assertEqual(signal.quality.inf_count, np.count_nonzero(np.isinf(signal.values)))
        self.assertTrue(any("RadiatedFraction" in n for n in shot.notices))

    def test_training_preflight_rejects_cmod_before_yielding_any_shot(self):
        for ref in [self.references[Machine.CMOD][0],
                    next(r for r in self.references[Machine.CMOD] if r.source_partition == "CMod_train")]:
            iterator = iter_shots([self.references[Machine.JTEXT][0], ref], for_training=True)
            with self.assertRaisesRegex(DataValidationError, "held out"):
                next(iterator)

    def test_readonly_loaded_values_and_mappings(self):
        shot = load_shot(self.references[Machine.JTEXT][0])
        signal = next(iter(shot.signals.values()))
        with self.assertRaises(ValueError):
            signal.values[0] = signal.values[0]
        with self.assertRaises(ValueError):
            signal.timestamps[0] = signal.timestamps[0]
        with self.assertRaises(TypeError):
            shot.metadata["IsDisrupt"] = False

    def test_real_derived_invalid_timing_and_shape_fail(self):
        shot = load_shot(self.references[Machine.JTEXT][0])
        signal = next(iter(shot.signals.values()))
        for value in [0, -1, float("nan"), float("inf")]:
            attrs = dict(signal.attributes, SampleRate=value)
            with self.subTest(rate=value), self.assertRaises(DataValidationError):
                validate_signal(signal.values, attrs, signal.name)
        with self.assertRaises(DataValidationError):
            validate_signal(signal.values[:0], signal.attributes, signal.name)
        with self.assertRaises(DataValidationError):
            validate_signal(signal.values.reshape(1, -1), signal.attributes, signal.name)

    def test_invalid_or_missing_label_never_becomes_false(self):
        shot = load_shot(self.references[Machine.JTEXT][0])
        for value in [2, "0", float("inf")]:
            with self.subTest(value=value), self.assertRaises(DataValidationError):
                ground_truth(dict(shot.metadata, IsDisrupt=value), shot.reference.key)
        meta = dict(shot.metadata)
        del meta["IsDisrupt"]
        with self.assertRaises(DataValidationError):
            ground_truth(meta, shot.reference.key)

    def test_missing_source_and_mismatched_identity_fail(self):
        ref = self.references[Machine.JTEXT][0]
        with self.assertRaises(DataValidationError):
            load_shot(replace(ref, path=ROOT / "missing" / ref.path.name))
        with self.assertRaises(DataValidationError):
            load_shot(replace(ref, shot_id="mismatched"))

    def test_inventory_cannot_be_assigned_to_wrong_machine(self):
        config = next(c for c in self.configs if c.machine == Machine.CMOD)
        with self.assertRaisesRegex(DataValidationError, "machine mismatch"):
            discover_shots(replace(config, machine=Machine.JTEXT))

    def test_incomplete_extraction_is_not_silently_accepted(self):
        config = next(c for c in self.configs if c.machine == Machine.CMOD)
        with self.assertRaisesRegex(DataValidationError, "inventory mismatch"):
            discover_shots(replace(config, root=config.root / "CMod_train"))


if __name__ == "__main__":
    unittest.main()
