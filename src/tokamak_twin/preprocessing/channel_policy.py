"""Pre-alignment authorization checks only; no numeric transformations or fitting.

The audit supplies classifications, not an automatic feature-selection algorithm.
Unknown scientific evidence is a closed gate, independent of observed coverage.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping, Any

from tokamak_twin.data.schemas import Machine
from tokamak_twin.data.validation import DataValidationError

DECISIONS = frozenset({"SAFE_FOR_CROSS_MACHINE_USE", "SAFE_WITH_EXPLICIT_TRANSFORMATION",
                      "MACHINE_SPECIFIC", "UNRESOLVED", "EXCLUDE"})
SAFE = frozenset({"SAFE_FOR_CROSS_MACHINE_USE", "SAFE_WITH_EXPLICIT_TRANSFORMATION"})
FORBIDDEN = frozenset({"time_until_disrupt", "IsDisrupt", "DownTime", "alarm_tag"})
TIME_EVIDENCE = "jddb:0e83dcb09fbda5dccbb3071594e374f9d6acedac:processor/readme.md:19"
APPROVAL_FIELDS = ("physical_definition", "correspondence", "unit", "polarity", "calibration",
                   "timing", "causal_availability", "no_future_information", "not_target_derived")


def require_documented_signal_field(row: Mapping[str, Any], machine: Machine | str, field: str) -> None:
    """Require structured, referenced evidence; a name or classification cannot supply it."""
    machine = Machine(machine)
    if field not in APPROVAL_FIELDS:
        raise DataValidationError(f"Unsupported approval field: {field}")
    item = row.get("approval_evidence", {}).get(machine.value, {}).get(field, {})
    if (not isinstance(item, dict) or item.get("status") != "DOCUMENTED"
            or item.get("value") is None or "UNKNOWN" in str(item.get("value", "")).upper()
            or not str(item.get("value", "")).strip() or not item.get("references")):
        raise DataValidationError(f"Unresolved {field} evidence for {machine.value}: {row['canonical_signal']}")


def require_not_excluded(row: Mapping[str, Any]) -> None:
    """A policy cannot promote known targets or a signal with a documented conflict."""
    if row.get("decision") == "EXCLUDE" or row["canonical_signal"] in FORBIDDEN:
        raise DataValidationError(f"target-derived signal is excluded: {row['canonical_signal']}")
    for machine in Machine:
        for field, item in row.get("approval_evidence", {}).get(machine.value, {}).items():
            if item.get("status") in {"CONFLICT", "EXCLUDED"}:
                raise DataValidationError(f"Conflicting/excluded {field} evidence for {machine.value}: {row['canonical_signal']}")


def require_causal_signal(row: Mapping[str, Any]) -> None:
    """Derived presence and whole-shot metadata never substitute for causal evidence."""
    if row.get("causal_online_use") != "DOCUMENTED_SAFE":
        raise DataValidationError(f"Missing causal evidence: {row['canonical_signal']}")
    if "derived_review" in row and row["derived_review"].get("safe_for_causal_online_prediction") != "DOCUMENTED_SAFE":
        raise DataValidationError(f"Derived-channel causal approval unresolved: {row['canonical_signal']}")
    for machine in Machine:
        require_documented_signal_field(row, machine, "causal_availability")
        require_documented_signal_field(row, machine, "no_future_information")


def require_development_machines(machines: Iterable[Machine | str]) -> None:
    """Reject held-out/unknown machines before a future policy-fitting operation."""
    names = tuple(Machine(m) for m in machines)
    if not names or any(m not in (Machine.JTEXT, Machine.HL2A) for m in names):
        raise DataValidationError("Policy development accepts J-TEXT/HL-2A only; C-Mod is held out")


def validate_policy(policy: Mapping[str, Any], audit: Mapping[str, Any]) -> None:
    require_development_machines(policy["training_machines"])
    if policy["held_out_machines"] != ["cmod"]:
        raise DataValidationError("C-Mod must remain held out")
    if policy["missing_channels"] != "retain_shot_report_missing_no_imputation":
        raise DataValidationError("Unsupported missing-channel strategy")
    if not FORBIDDEN.issubset(policy["forbidden_predictor_names"]):
        raise DataValidationError("Target-derived channels must be excluded")
    timing = policy["timestamp_policy"]
    if (timing["source_time_unit"], timing["source_rate_unit"], timing["evidence"], timing["conversion"]) != (
            "s", "Hz", TIME_EVIDENCE, "none"):
        raise DataValidationError("Undocumented timestamp units/conversion")
    if timing["formula"] != "StartTime + arange(N) / SampleRate":
        raise DataValidationError("Undocumented timestamp formula")
    if set(timing) != {"source_time_unit", "source_rate_unit", "evidence", "formula", "conversion",
                       "physical_acquisition_origin", "per_channel_availability_latency"}:
        raise DataValidationError("Unsupported timestamp correction declaration")
    sampling = policy["sampling_policy"]
    if sampling != {"mode": "native", "target_rate": None, "interpolation": "none", "filter": "none", "approved_transformations": []}:
        raise DataValidationError("Resampling/interpolation/filtering is not approved in this policy version")
    rows = {row["canonical_signal"]: row for row in audit["channels"]}
    if len(rows) != len(audit["channels"]) or any(r["decision"] not in DECISIONS for r in rows.values()):
        raise DataValidationError("Audit needs unique canonical names and exactly one valid decision")
    for name, mapping in policy["approved_mapping"].items():
        row = rows.get(name)
        if row is not None:
            require_not_excluded(row)
        if row is None or row["decision"] not in SAFE:
            raise DataValidationError(f"Channel not approved: {name}")
        if row["decision"] == "SAFE_WITH_EXPLICIT_TRANSFORMATION":
            raise DataValidationError("No transformations approved in this policy version")
        if set(mapping) != {m.value for m in Machine}:
            raise DataValidationError("Approved mappings must cover all three machines")
        for machine, names in mapping.items():
            if not names or any(n.split("/")[-1] in FORBIDDEN or n.startswith("meta/") for n in names):
                raise DataValidationError("Empty or target-derived predictor mapping")
            if names != row[f"{machine}_source_channels"]:
                raise DataValidationError("Approved mapping differs from reviewed audit")
        require_causal_signal(row)
        for machine in Machine:
            for field in APPROVAL_FIELDS:
                require_documented_signal_field(row, machine, field)


def load_policy(path: Path, audit_path: Path) -> dict[str, Any]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    validate_policy(policy, audit)
    return policy


def approved_channels(policy: Mapping[str, Any], audit: Mapping[str, Any], machine: Machine | str,
                      available_names: Iterable[str]) -> dict[str, tuple[str, ...]]:
    """Check a proposed future mapping without accessing measurements or altering a shot."""
    validate_policy(policy, audit)
    machine = Machine(machine)
    if not policy["approved_mapping"]:
        raise DataValidationError("No approved common signal set; scientific eligibility unavailable")
    available = frozenset(available_names)
    result = {k: tuple(v[machine.value]) for k, v in policy["approved_mapping"].items()}
    missing = sorted({n for names in result.values() for n in names if n not in available})
    if missing:
        raise DataValidationError(f"Missing required channels; retain shot, report unavailable: {missing}")
    return result


def missing_channel_status(required: Iterable[str], available: Iterable[str]) -> dict[str, Any]:
    """Structural report, explicitly not a scientific eligibility decision."""
    missing = sorted(set(required) - set(available))
    return {"missing": missing, "all_required_present": not missing, "retain_shot": True,
            "imputation": None, "scientific_eligibility": None}


def require_native_operation(policy: Mapping[str, Any], *, source_time_unit: str | None,
                             rate_unit: str | None, evidence: str | None,
                             target_rate: float | None = None, interpolation: str = "none",
                             filtering: str = "none", time_offset: float = 0.0,
                             time_scale: float = 1.0) -> None:
    """Validate a request only. Does not reconstruct/convert/resample timestamps."""
    if (source_time_unit, rate_unit, evidence) != ("s", "Hz", TIME_EVIDENCE):
        raise DataValidationError("Timestamp convention lacks documented units/evidence")
    if time_offset != 0.0 or time_scale != 1.0 or policy["timestamp_policy"]["conversion"] != "none":
        raise DataValidationError("Timestamp correction is not approved")
    s = policy["sampling_policy"]
    if (target_rate is not None or interpolation != "none" or filtering != "none"
            or s != {"mode": "native", "target_rate": None, "interpolation": "none", "filter": "none", "approved_transformations": []}):
        raise DataValidationError("Unsupported resampling/interpolation/filtering request")
