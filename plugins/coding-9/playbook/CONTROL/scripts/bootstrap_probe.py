#!/usr/bin/env python3
"""Untrusted/self-attested project setup record linter, NOT an authorisation gate."""
import argparse
import json
from pathlib import Path
import sys

COMMON = (
    "company_boundary", "authorised_mandate", "repo_scoped_access",
    "tech_profile", "agent_isolation", "spend_envelope", "base_reuse_assessed",
    "disk_budget",
)
STAGING = (
    "required_ci", "staging_release_separation", "staging_build_test",
    "staging_smoke", "billing_observer", "required_security_scans",
)
PRODUCTION = (
    "protected_production_mandate", "protected_critical_da_findings_gate",
    "independent_review_evidence_gate", "production_deploy_identity",
    "production_revision_readback", "rollback_exercised", "alerts_exercised",
    "restore_drill", "revocation_exercised",
    "scheduled_vulnerability_monitor", "security_alert_delivery",
)
IOS = ("ios_toolchain", "ios_company_signing", "ios_headless_signed_upload", "ios_testflight_install")
ANDROID = ("android_toolchain", "android_company_signing", "android_headless_internal_upload", "android_internal_install")
PLATFORMS = {"web", "ios", "android", "backend", "desktop", "iot", "config"}
STATUSES = {"verified", "pending", "blocked", "not_applicable"}
REQUIRE_VERIFIED = set(COMMON + STAGING + PRODUCTION + IOS + ANDROID) - {"base_reuse_assessed", "restore_drill"}
PLACEHOLDERS = ("CHANGE_ME", "TODO", "TBD", "YOUR_", "PLACEHOLDER", "[")


def evaluate(record, phase):
    if not isinstance(record, dict) or record.get("schema_version") != 1:
        raise ValueError("schema_version must equal integer 1")
    for name in ("project_id", "company_legal_entity", "repository", "authority_ref"):
        val = record.get(name)
        if not isinstance(val, str) or not val.strip() or any(t in val.upper() for t in PLACEHOLDERS):
            raise ValueError(f"missing or placeholder {name}")
    platforms = record.get("platforms")
    if (not isinstance(platforms, list) or not platforms or
            not all(isinstance(x, str) and x in PLATFORMS for x in platforms) or
            len(platforms) != len(set(platforms))):
        raise ValueError("platforms must be a nonempty distinct subset of allowed names")
    release_mode = record.get("release_mode", "protected_ci")
    if release_mode not in ("protected_ci", "lead_held_keys_accepted"):
        raise ValueError("release_mode must be protected_ci or lead_held_keys_accepted")
    controls = record.get("controls")
    if not isinstance(controls, dict):
        raise ValueError("controls must be an object")
    required = COMMON + (STAGING if phase in {"staging", "production"} else ()) + (PRODUCTION if phase == "production" else ())
    if phase in {"staging", "production"}:
        if "ios" in platforms:
            required += IOS
        if "android" in platforms:
            required += ANDROID
    incomplete = []
    for name in required:
        control = controls.get(name)
        if not isinstance(control, dict):
            incomplete.append({"control": name, "reason": "missing"})
            continue
        status = control.get("status")
        if status not in STATUSES:
            raise ValueError(f"invalid status for {name}")
        if status == "verified":
            proof = control.get("proof_ref")
            if (not isinstance(proof, str) or not proof.strip() or
                    any(t in proof.upper() for t in PLACEHOLDERS)):
                incomplete.append({"control": name, "reason": "verified_without_proof_reference"})
        elif status == "not_applicable" and name not in REQUIRE_VERIFIED:
            reason = control.get("reason")
            if not isinstance(reason, str) or len(reason.strip()) < 12:
                incomplete.append({"control": name, "reason": "not_applicable_without_explanation"})
        else:
            incomplete.append({"control": name, "reason": status})
    budget = record.get("temp_space_budget_gb")
    if type(budget) not in (int, float) or not 0 < budget < 100000:
        incomplete.append({"control": "disk_budget", "reason": "missing_temp_space_budget_gb"})
    if phase == "production" and release_mode == "lead_held_keys_accepted":
        ref = record.get("elevated_decision_ref")
        data_class = record.get("elevated_data_class")
        if not isinstance(ref, str) or len(ref.strip()) < 12 or any(t in ref.upper() for t in PLACEHOLDERS):
            incomplete.append({"control": "elevated_owner_decision", "reason": "missing_external_reference"})
        if data_class == "named_production_customer_data":
            # These are evidence REFERENCES only, not an authentication mechanism.
            # Excluded/regulated classes are not permitted via this exception.
            needed = (
                "elevated_named_data_class", "elevated_allowed_customers_ref",
                "elevated_excluded_customers_ref", "elevated_exclusion_enforcement_ref",
                "elevated_read_only_access_proof_ref", "elevated_offsite_backup_ref",
                "elevated_restore_proof_ref",
            )
            for field in needed:
                value = record.get(field)
                if (not isinstance(value, str) or len(value.strip()) < 12 or
                        any(token in value.upper() for token in PLACEHOLDERS)):
                    incomplete.append({"control": field, "reason": "missing_named_data_evidence"})
            named = record.get("elevated_named_data_class", "")
            forbidden = ("health", "medical", "cardholder", "payment_card", "child", "minor",
                         "critical_infrastructure", "regulated", "unrestricted", "all_customer")
            if isinstance(named, str) and any(x in named.casefold() for x in forbidden):
                incomplete.append({"control": "elevated_data_class", "reason": "excluded_data_class"})
        elif data_class != "low_sensitivity":
            incomplete.append({"control": "elevated_data_class", "reason": "ineligible_or_unverified"})
        # These fields are self-declared. An independent trusted release gate
        # must verify the owner's decision and eligible data before permitting release.
    return {"status": "READY_SELF_ATTESTED" if not incomplete else "INCOMPLETE",
            "release_mode": release_mode,
            "release_assurance": "RELEASE_NOT_ENFORCED" if release_mode == "lead_held_keys_accepted" else "NOT_ENFORCED",
            "phase": phase, "self_attested_only": True, "issues": incomplete,
            "warning": "This linter checks submitted fields, not protected authority, provider evidence or release security."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--phase", choices=("develop", "staging", "production"), default="develop")
    args = parser.parse_args(argv)
    try:
        obj = json.loads(args.record.read_text(encoding="utf-8"))
        result = evaluate(obj, args.phase)
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc), "self_attested_only": True}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if not result["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())
