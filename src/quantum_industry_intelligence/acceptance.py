from __future__ import annotations

import hashlib
import json
from pathlib import Path

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.validation.pipeline import run_validation


REQUIRED_DOCUMENTS = (
    "README.md",
    "docs/data_dictionary.md",
    "docs/dashboard_architecture.md",
    "docs/expert_review_readiness.md",
    "implementation_docs/milestone_tracker.md",
)


def run_acceptance_audit() -> dict[str, object]:
    validation = run_validation()
    analytical_directory = PROJECT_PATHS.root / "data" / "analytical"
    manifest_path = analytical_directory / "pipeline_manifest.json"
    issues: list[str] = []

    for relative_path in REQUIRED_DOCUMENTS:
        if not (PROJECT_PATHS.root / relative_path).is_file():
            issues.append(f"missing document: {relative_path}")

    if not manifest_path.is_file():
        issues.append("missing pipeline manifest")
        manifest = None
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("status") != "success":
            issues.append("pipeline manifest status is not success")

        for file_name, expected_hash in manifest.get(
            "output_files", {}
        ).items():
            path = analytical_directory / file_name
            if not path.is_file():
                issues.append(f"missing analytical output: {file_name}")
                continue
            actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual_hash != expected_hash:
                issues.append(f"hash mismatch: {file_name}")

    if not validation.is_valid:
        issues.append(
            f"validation failed: {len(validation.critical)} critical issues"
        )

    report = {
        "status": "pass" if not issues else "fail",
        "validation": {
            "is_valid": validation.is_valid,
            "critical": len(validation.critical),
            "warnings": len(validation.warnings),
            "informational": len(validation.informational),
        },
        "required_documents_checked": len(REQUIRED_DOCUMENTS),
        "issues": issues,
        "metrics": (
            manifest.get("metrics", {}) if manifest is not None else {}
        ),
    }

    output_path = PROJECT_PATHS.root / "reports" / "acceptance_report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    report = run_acceptance_audit()
    print(
        f"Acceptance {'PASS' if report['status'] == 'pass' else 'FAIL'}"
    )
    print(PROJECT_PATHS.root / "reports" / "acceptance_report.json")
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
