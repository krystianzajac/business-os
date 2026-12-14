#!/usr/bin/env python3
"""Offline evidence-record linter. Self-attestation only; never a release gate by itself."""
import argparse
import json
from pathlib import Path
import sys

BASE = ("audit_events", "independent_audit_custody", "log_redaction",
        "log_collection_failure_alert", "error_event_and_owner",
        "incident_alert_delivery", "offsite_backup_isolation", "isolated_restore_proof",
        "rpo_rto_measured")
PRIVACY = ("privacy_owner_roles", "processing_lawful_basis", "vendor_ai_transfer_review",
           "rights_request_drill", "retention_erasure_restore_drill", "dpia_screen",
           "breach_escalation_drill")
PLACEHOLDERS = ("CHANGE_ME", "TODO", "TBD", "PLACEHOLDER", "YOUR_")

def meaningful(value):
    return isinstance(value, str) and len(value.strip()) >= 12 and not any(x in value.upper() for x in PLACEHOLDERS)

def evaluate(record):
    if not isinstance(record, dict) or type(record.get("schema_version")) is not int or record["schema_version"] != 1:
        raise ValueError("schema_version must equal integer 1")
    if not meaningful(record.get("project_id")) or not meaningful(record.get("release_sha")):
        raise ValueError("project_id and release_sha require non-placeholder references")
    if type(record.get("personal_data")) is not bool:
        raise ValueError("personal_data must be boolean; unknown must be assessed before release")
    controls = record.get("controls")
    if not isinstance(controls, dict):
        raise ValueError("controls must be an object")
    issues = []
    for name in BASE + (PRIVACY if record["personal_data"] else ()):
        item = controls.get(name)
        if not isinstance(item, dict) or item.get("status") != "verified" or not meaningful(item.get("proof_ref")):
            issues.append({"control": name, "reason": "missing_verified_evidence_reference"})
    return {"status": "READY_SELF_ATTESTED" if not issues else "INCOMPLETE",
            "self_attested_only": True, "externally_enforced": False,
            "warning": "No signature, evidence freshness, trusted source or real-world control validated; never use this record alone to permit release.",
            "issues": issues}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args(argv)
    try:
        result = evaluate(json.loads(args.record.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc), "self_attested_only": True}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if not result["issues"] else 1

if __name__ == "__main__":
    sys.exit(main())
