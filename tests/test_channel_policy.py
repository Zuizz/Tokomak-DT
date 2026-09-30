"""Policy guards and real-inventory regressions; no synthetic measurements."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tokamak_twin.preprocessing.channel_policy import (
    DECISIONS, TIME_EVIDENCE, approved_channels, load_policy, missing_channel_status,
    require_development_machines, require_native_operation, validate_policy,
)
from tokamak_twin.data.validation import DataValidationError


class ChannelPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit_path = ROOT / "artifacts/channel_policy/channel_audit.json"
        cls.audit = json.loads(cls.audit_path.read_text())
        cls.policy = load_policy(ROOT / "configs/channel_policy.json", cls.audit_path)
        cls.rows = {r["canonical_signal"]: r for r in cls.audit["channels"]}
        cls.coverage = json.loads((ROOT / "artifacts/channel_policy/coverage_scenarios.json").read_text())

    def test_every_candidate_has_one_decision_and_inventory_is_accounted_for(self):
        self.assertEqual(len(self.rows), 99)
        self.assertTrue(all(r["decision"] in DECISIONS for r in self.rows.values()))
        for machine, expected in (("jtext", 89), ("hl2a", 85), ("cmod", 198)):
            registered = self.audit["inventory_register"][machine]
            original = json.loads((ROOT / f"artifacts/inventory/{machine}_summary.json").read_text())
            self.assertEqual(len(registered), expected)
            self.assertEqual({r["source_channel"] for r in registered}, {n.removeprefix("data/") for n in original["channels"]})

    def test_unresolved_channel_cannot_enter_approved_mapping(self):
        p = deepcopy(self.policy)
        p["approved_mapping"] = {"plasma current": {m: self.rows["plasma current"][f"{m}_source_channels"] for m in ("jtext", "hl2a", "cmod")}}
        with self.assertRaisesRegex(DataValidationError, "not approved"):
            validate_policy(p, self.audit)

    def test_cmod_rejected_before_policy_development(self):
        require_development_machines(["jtext", "hl2a"])
        with self.assertRaisesRegex(DataValidationError, "held out"):
            require_development_machines(["jtext", "cmod"])
        p = deepcopy(self.policy)
        p["training_machines"].append("cmod")
        with self.assertRaisesRegex(DataValidationError, "held out"):
            validate_policy(p, {})

    def test_descriptive_cmod_coverage_cannot_promote_channels(self):
        a = deepcopy(self.audit)
        for row in a["channels"]:
            row["availability_by_machine"].pop("cmod", None)
            row["sampling_rates_observed"].pop("cmod", None)
        before = json.dumps(self.policy, sort_keys=True)
        validate_policy(self.policy, a)
        self.assertEqual(json.dumps(self.policy, sort_keys=True), before)
        self.assertEqual(self.policy["approved_mapping"], {})

    def test_targets_excluded_even_if_configuration_misclassifies_them(self):
        for tag in self.policy["forbidden_predictor_names"]:
            self.assertEqual(self.rows[tag]["decision"], "EXCLUDE")
            p, a = deepcopy(self.policy), deepcopy(self.audit)
            # Malformed policy metadata only; no fake shot or measurement is created.
            row = next(r for r in a["channels"] if r["canonical_signal"] == tag)
            row.update(decision="SAFE_FOR_CROSS_MACHINE_USE", causal_online_use="DOCUMENTED_SAFE")
            p["approved_mapping"] = {tag: {m: [tag] for m in ("jtext", "hl2a", "cmod")}}
            with self.assertRaisesRegex(DataValidationError, "target-derived"):
                validate_policy(p, a)

    def test_empty_approved_set_never_makes_every_shot_eligible(self):
        self.assertIsNone(self.audit["approved_set_eligibility"])
        with self.assertRaisesRegex(DataValidationError, "No approved common"):
            approved_channels(self.policy, self.audit, "jtext", ["ip"])

    def test_missing_channels_retain_real_shot_without_imputation(self):
        ids = self.coverage["basic_three"]["machines"]["hl2a"]["per_shot"]
        shot_id = next(k for k, v in ids.items() if v["missing"])
        with (ROOT / "artifacts/inventory/hl2a_shots.jsonl").open() as handle:
            record = next(r for r in map(json.loads, handle) if r["shot_id"] == shot_id)
        available = {n.removeprefix("data/") for n in record["datasets"] if n.startswith("data/")}
        required = ["CCO-LFB:LFEX-IP", "CCO-DF:DENSITY1", "DS-EMD-ROG:VL-FILTER"]
        state = missing_channel_status(required, available)
        self.assertEqual(state["missing"], ids[shot_id]["missing"])
        self.assertTrue(state["retain_shot"])
        self.assertIsNone(state["imputation"])
        self.assertIsNone(state["scientific_eligibility"])

    def test_no_unsupported_sampling_rate_assumptions(self):
        for target in (1000, 5000, 10000):
            with self.assertRaisesRegex(DataValidationError, "Unsupported resampling"):
                require_native_operation(self.policy, source_time_unit="s", rate_unit="Hz", evidence=TIME_EVIDENCE, target_rate=target)

    def test_unknown_or_different_units_never_convert_silently(self):
        for unit, rate, evidence in ((None, "Hz", TIME_EVIDENCE), ("ms", "Hz", TIME_EVIDENCE), ("s", "kHz", TIME_EVIDENCE), ("s", "Hz", None)):
            with self.assertRaisesRegex(DataValidationError, "documented units"):
                require_native_operation(self.policy, source_time_unit=unit, rate_unit=rate, evidence=evidence)

    def test_no_interpolation_or_filtering_implicitly_approved(self):
        for kwargs in ({"interpolation": "linear"}, {"interpolation": "forward_fill"}, {"filtering": "anti_alias"}):
            with self.assertRaisesRegex(DataValidationError, "Unsupported resampling"):
                require_native_operation(self.policy, source_time_unit="s", rate_unit="Hz", evidence=TIME_EVIDENCE, **kwargs)
        before = deepcopy(self.policy)
        require_native_operation(self.policy, source_time_unit="s", rate_unit="Hz", evidence=TIME_EVIDENCE)
        self.assertEqual(self.policy, before)

    def test_sampling_and_timestamp_config_bypass_rejected(self):
        for key, value in (("target_rate", 5000), ("approved_transformations", ["linear"])):
            p = deepcopy(self.policy)
            p["sampling_policy"][key] = value
            with self.assertRaises(DataValidationError):
                validate_policy(p, self.audit)
        p = deepcopy(self.policy)
        p["timestamp_policy"]["formula"] = "StartTime / 1000"
        with self.assertRaisesRegex(DataValidationError, "formula"):
            validate_policy(p, self.audit)

    def test_timestamp_offset_or_scaling_cannot_be_requested(self):
        for kwargs in ({"time_offset": 22.0}, {"time_scale": 0.001}):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(DataValidationError, "correction"):
                require_native_operation(self.policy, source_time_unit="s", rate_unit="Hz",
                                         evidence=TIME_EVIDENCE, **kwargs)

    def test_proposed_approval_requires_every_documented_science_field(self):
        fields = ("physical_definition", "correspondence", "unit", "polarity", "calibration",
                  "timing", "causal_availability", "no_future_information", "not_target_derived")
        for missing_field in fields:
            with self.subTest(field=missing_field):
                policy, audit = deepcopy(self.policy), deepcopy(self.audit)
                row = next(r for r in audit["channels"] if r["canonical_signal"] == "plasma current")
                row["decision"] = "SAFE_FOR_CROSS_MACHINE_USE"
                row["causal_online_use"] = "DOCUMENTED_SAFE"
                row["approval_evidence"] = {
                    machine: {field: {"status": "DOCUMENTED", "value": f"reviewed {field}",
                                      "references": ["test declaration only"]} for field in fields}
                    for machine in ("jtext", "hl2a", "cmod")
                }
                mapping = {machine: row[f"{machine}_source_channels"]
                           for machine in ("jtext", "hl2a", "cmod")}
                policy["approved_mapping"] = {"plasma current": mapping}
                row["approval_evidence"]["hl2a"][missing_field] = {
                    "status": "UNKNOWN", "value": None, "references": []}
                with self.assertRaisesRegex(DataValidationError, f"Unresolved {missing_field}"):
                    validate_policy(policy, audit)

    def test_q95_timing_conflict_cannot_be_promoted(self):
        policy, audit = deepcopy(self.policy), deepcopy(self.audit)
        row = next(r for r in audit["channels"] if r["canonical_signal"] == "q95 proxy")
        row["decision"] = "SAFE_FOR_CROSS_MACHINE_USE"
        policy["approved_mapping"] = {"q95 proxy": {
            machine: row[f"{machine}_source_channels"] for machine in ("jtext", "hl2a", "cmod")}}
        with self.assertRaisesRegex(DataValidationError, "Conflicting/excluded timing"):
            validate_policy(policy, audit)

    def test_derived_candidate_requires_explicit_causal_approval(self):
        policy, audit = deepcopy(self.policy), deepcopy(self.audit)
        row = next(r for r in audit["channels"] if r["canonical_signal"] == "Greenwald fraction")
        row["decision"] = "SAFE_FOR_CROSS_MACHINE_USE"
        row["causal_online_use"] = "DOCUMENTED_SAFE"
        for machine in ("jtext", "hl2a", "cmod"):
            for item in row["approval_evidence"][machine].values():
                item.update(status="DOCUMENTED", value="test declaration only", references=["test declaration"])
        policy["approved_mapping"] = {"Greenwald fraction": {
            machine: row[f"{machine}_source_channels"] for machine in ("jtext", "hl2a", "cmod")}}
        with self.assertRaisesRegex(DataValidationError, "Derived-channel causal approval unresolved"):
            validate_policy(policy, audit)

    def test_derived_presence_does_not_establish_causality(self):
        for row in self.rows.values():
            if "derived_review" in row:
                self.assertNotIn(row["decision"], ("SAFE_FOR_CROSS_MACHINE_USE", "SAFE_WITH_EXPLICIT_TRANSFORMATION"))
                self.assertEqual(row["derived_review"]["safe_for_causal_online_prediction"], "UNKNOWN")

    def test_real_hl2a_q95_timing_conflict_blocks_extent_overlap(self):
        evidence = self.rows["q95 proxy"]["approval_evidence"]
        self.assertEqual(evidence["hl2a"]["timing"]["status"], "CONFLICT")
        for machine in ("jtext", "cmod"):
            self.assertEqual(evidence[machine]["timing"]["status"], "UNKNOWN")
        s = self.rows["q95 proxy"]["timestamp_structure"]["hl2a"]["EFIT_q95"]
        self.assertEqual(s["start_range"], [22.0, 70.0])
        self.assertEqual(s["relative_to_plasma_current"]["nonoverlapping_native_extents"], 973)
        result = self.coverage["basic_three_plus_q95"]["machines"]["hl2a"]
        self.assertEqual(result["all_required_names_present"], 922)
        self.assertEqual(result["complete_and_native_extents_overlap"], 0)

    def test_aliases_not_silently_accepted(self):
        r = self.rows["Greenwald fraction"]
        self.assertEqual(r["availability_by_machine"]["cmod"]["member_present"]["Greenwald fraction"], 0)
        variant = next(v for v in r["source_name_variants"] if v.get("observed_variant") == "Greenwald_fraction")
        self.assertEqual(variant["observed_files"], 433)
        self.assertNotIn("Greenwald_fraction", r["cmod_source_channels"])


if __name__ == "__main__":
    unittest.main()
